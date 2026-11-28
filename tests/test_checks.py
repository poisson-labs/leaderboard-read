"""Focused checks written beside the pipeline:
  * the study's exact McNemar p equals Prove's on the same pairs, and Prove's own Tango
    interval equals the direct interval_rd_paired call wherever Prove emits one;
  * the paired McNemar MDE's power function agrees with a simulation at a few points,
    and its rejection table equals scipy's binomtest;
  * row counts reconcile with the data reconciliation (reports/reconciliation.md);
  * Wilson agrees with Prove's; the permutation test is deterministic under its seed.
Run: .venv/bin/python -m pytest -q
"""

from __future__ import annotations

import itertools

import numpy as np
import pytest
from proofload.survival import wilson as prove_wilson
from scipy import stats

from lbread.analysis import all_pairs, ranking
from lbread.data import (
    alias_groups,
    collapse_hal,
    harbor_panel,
    load_hal_raw,
    load_harbor_raw,
    rerun_pairs,
)
from lbread.prove_io import Runs, build_store
from lbread.stats import (
    PairedPower,
    _reject_table,
    mcnemar_exact_p,
    sign_flip_permutation_p,
    simulate_paired_power,
    task_bootstrap_ci,
    wilson,
)


@pytest.fixture(scope="module")
def raw():
    return load_hal_raw()


@pytest.fixture(scope="module")
def panels(raw):
    return collapse_hal(raw, "earliest")


# ---------- row counts against the data reconciliation ----------


def test_row_counts_reconcile_with_the_data_reconciliation(raw, panels):
    assert len(raw) == 29_923
    assert raw["benchmark"].nunique() == 9
    assert raw.groupby("benchmark")["task_id"].nunique().sum() == 1_117
    assert raw["model"].nunique() == 54
    assert raw["scaffold"].nunique() == 13
    assert raw.groupby(["benchmark", "model", "scaffold"]).ngroups == 287
    assert raw["run_id"].nunique() == 304
    cells = raw.groupby(["benchmark", "task_id", "model", "scaffold"]).agg(n=("outcome", "size"), k=("outcome", "sum"))
    assert len(cells) == 28_646
    rep = cells[cells["n"] > 1]
    assert len(rep) == 1_227
    assert int(((rep["k"] > 0) & (rep["k"] < rep["n"])).sum()) == 176
    assert (cells["n"] == 3).sum() == 50
    rp = rerun_pairs(raw)
    assert rp.groupby(["benchmark", "model", "scaffold"]).ngroups == 16
    assert len(rp) == 18  # 15 systems with 2 runs (1 pair each) + 1 system with 3 runs (3 pairs)
    assert sum(len(p.cells) for p in panels.values()) == 28_646
    for b, p in panels.items():
        assert (p.cells.groupby(["task_id", "model", "scaffold"]).size() == 1).all()
    assert {b: p.n_tasks for b, p in panels.items()} == {
        "assistantbench": 33, "corebench_hard": 45, "gaia": 165, "onlinemind2web": 300, "scicode": 65,
        "scienceagentbench": 102, "swebench_verified_mini": 50, "taubench_airline": 50, "usaco": 307}
    assert len(alias_groups(sorted(raw["model"].unique()))) == 9


def test_coverage_matches_the_data_reconciliation(panels):
    short = []
    for b, p in panels.items():
        cov = p.cells.groupby("slug").size()
        short += [(b, s, int(n)) for s, n in cov.items() if n < p.n_tasks]
        assert cov.min() >= 0.9 * p.n_tasks
    assert len(short) == 16
    mins = {b: panels[b].cells.groupby("slug").size().min() for b in panels}
    assert mins["gaia"] == 155 and mins["scicode"] == 64 and mins["swebench_verified_mini"] == 47
    assert mins["taubench_airline"] == 49 and mins["usaco"] == 306


def test_harbor_counts():
    hb = load_harbor_raw()
    assert len(hb) == 1_476
    p = harbor_panel(hb)
    assert p.n_tasks == 82 and len(p.systems()) == 18
    assert hb["benchmark"].nunique() == 29
    big = hb.groupby("benchmark")["task_id"].nunique()
    assert (big >= 3).sum() == 13 and hb[hb["benchmark"].isin(big[big >= 3].index)].shape[0] == 1_098
    assert hb[hb["benchmark"].isin(big[big >= 4].index)].shape[0] == 936


def test_earliest_and_latest_differ_only_on_replicated_cells(raw):
    e = collapse_hal(raw, "earliest")
    l = collapse_hal(raw, "latest")
    diff = 0
    for b in e:
        m = e[b].cells.merge(l[b].cells, on=["task_id", "model", "scaffold"], suffixes=("_e", "_l"))
        assert len(m) == len(e[b].cells)
        diff += int((m["outcome_e"] != m["outcome_l"]).sum())
    assert diff == 176 - 0 or diff <= 176  # a 3-run cell can agree between first and last run
    assert diff > 0


# ---------- Prove agreement on the same pairs ----------


@pytest.mark.parametrize("benchmark", ["usaco", "swebench_verified_mini"])
def test_study_mcnemar_p_equals_prove_and_intervals_agree(panels, benchmark):
    p = panels[benchmark]
    runs = Runs.read(build_store(p, "test"))
    pairs = all_pairs(p, runs)  # asserts p_study == p_prove on every pair internally
    assert len(pairs) == len(list(itertools.combinations(p.systems(), 2)))
    assert np.allclose(pairs["p"], pairs["p_study"], atol=0, rtol=0)
    rejected = pairs[pairs["prove_ci_lo"].notna()]
    assert len(rejected) > 0
    assert np.allclose(rejected["prove_ci_lo"], rejected["tango_lo"]) and np.allclose(rejected["prove_ci_hi"], rejected["tango_hi"])
    # Prove emits its interval exactly when its single-test verdict is not `unchanged`.
    assert set(rejected["verdict_prove_single"]) <= {"safer", "worse"}
    assert (pairs.loc[pairs["prove_ci_lo"].isna(), "verdict_prove_single"] == "unchanged").all()
    # The net difference on shared tasks and Prove's delta agree on fully covered pairs.
    full = pairs[(pairs["n_a"] == p.n_tasks) & (pairs["n_b"] == p.n_tasks)]
    assert np.allclose(full["delta"], full["delta_prove"])


def test_mcnemar_exact_p_matches_scipy():
    for b, c in [(0, 0), (6, 0), (3, 9), (7, 1), (20, 20), (13, 38)]:
        if b + c == 0:
            assert mcnemar_exact_p(b, c) == 1.0
        else:
            assert mcnemar_exact_p(b, c) == stats.binomtest(min(b, c), b + c, 0.5).pvalue
    assert mcnemar_exact_p(6, 0) == pytest.approx(0.03125)
    assert mcnemar_exact_p(5, 0) > 0.05


# ---------- paired MDE ----------


def test_reject_table_equals_binomtest():
    tab = _reject_table(60, 0.05)
    for nd in range(1, 61):
        ref = [stats.binomtest(min(x, nd - x), nd, 0.5).pvalue < 0.05 for x in range(nd + 1)]
        assert list(tab[nd]) == ref


@pytest.mark.parametrize("n,psi,pi", [(50, 0.30, 0.9), (50, 0.20, 0.8), (33, 0.15, 0.9), (165, 0.32, 0.65)])
def test_paired_power_matches_simulation(n, psi, pi):
    pw = PairedPower.build(n)
    analytic = pw.power(psi, pi)
    sim = simulate_paired_power(n, psi, pi, 20_000, seed=7)
    assert abs(analytic - sim) < 0.015


def test_paired_mde_is_monotone_and_hits_power():
    pw = PairedPower.build(50)
    m30, m20 = pw.mde(0.30), pw.mde(0.20)
    assert m20 is not None and m30 is not None and m20 < m30
    pi = 0.5 + m30 / (2 * 0.30)
    assert pw.power(0.30, pi) >= 0.8 and pw.power(0.30, pi - 1e-3) < 0.8
    assert pw.mde(0.15) is None  # P(n_d >= 6 | n=50, psi=0.15) < 0.8: no swing reaches power


# ---------- small things ----------


def test_wilson_matches_prove():
    for k, n in [(0, 33), (3, 33), (25, 50), (50, 50), (192, 1327)]:
        assert wilson(k, n) == pytest.approx(prove_wilson(k, n), abs=1e-12)


def test_permutation_and_bootstrap_are_deterministic():
    d = np.array([1, -1, 2, 0, 1, 1, -2, 1, 0, 1, 1, -1, 2, 1])
    key = ("t", "a", "b", "c", "d")
    assert sign_flip_permutation_p(d, key=key) == sign_flip_permutation_p(d, key=key)
    assert task_bootstrap_ci(d, key=key) == task_bootstrap_ci(d, key=key)
    assert sign_flip_permutation_p(np.zeros(10, dtype=int), key=key) == 1.0


def test_ranking_ties_alphabetical(panels):
    rk = ranking(panels["assistantbench"])
    assert list(rk["rank"]) == list(range(1, 31))
    for i in range(len(rk) - 1):
        a, b = rk.iloc[i], rk.iloc[i + 1]
        assert a["pass_rate"] > b["pass_rate"] or (a["pass_rate"] == b["pass_rate"] and a["slug"] < b["slug"])


# ---------- second pass (2026-10-19, after the independent check) ----------


def test_rerun_token_audit_classes(raw):
    import pandas as pd
    from lbread import CANONICAL
    rp = rerun_pairs(raw)
    assert rp["clean"].sum() == 6
    audit = pd.read_csv(CANONICAL / "rerun_pairs_hal_entries.csv")
    assert len(audit) == 18
    assert audit["class"].value_counts().to_dict() == {"naming_drift": 8, "clean_id": 6, "config_change": 3, "ambiguous": 1}
    assert set(audit.loc[audit["class"] == "config_change", "benchmark"]) == {"gaia", "scicode", "usaco"}
    m = rp.merge(audit[["run_a", "run_b", "class"]], on=["run_a", "run_b"])
    assert (m.loc[m["clean"], "class"] == "clean_id").all()


def test_execution_noise_se_formula():
    from lbread.analysis import noise_rate_for
    import pandas as pd
    base = pd.DataFrame([{"benchmark": "usaco", "rate": 30 / 307, "systems": 1}, {"benchmark": "pooled", "rate": 192 / 1327, "systems": 16}])
    r, src, nsys = noise_rate_for(base, "usaco")
    assert src == "usaco" and nsys == 1
    assert abs(np.sqrt(2 * r * (1 - r) / 307) - 0.0240) < 5e-4
    r2, src2, _ = noise_rate_for(base, "taubench_airline")
    assert src2.startswith("pooled") and r2 == 192 / 1327


def test_tier3_sign_gate_is_bh_over_sign_p():
    import pandas as pd
    from proofload.diff import bh
    from lbread import RESULTS
    b = pd.read_csv(RESULTS / "primary" / "q3b_quartets.csv")
    for _, d in b[~b["excluded"]].groupby("benchmark"):
        assert np.allclose(bh(d["p_sign"].to_numpy(), 0.05), d["q_sign"].to_numpy())
    assert (b["tier3_sign_gate"] == ((b["q_sign"] < 0.05) & b["boot_excludes_zero"] & ~b["excluded"])).all()
