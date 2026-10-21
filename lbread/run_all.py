"""One command: rebuild every Prove store, run the pre-registered read and the
sensitivities, and write results/. `python -m lbread.run_all` (or `make all`, which also
draws the figures and writes CHECK.md)."""

from __future__ import annotations

import json
import platform
import subprocess
import sys
import time
from importlib.metadata import distribution, version
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

import pandas as pd

from lbread import (
    BENCHMARKS,
    ROOT,
    BOOTSTRAP_B,
    BOOTSTRAP_SEED,
    FREEZE_COMMIT,
    HARBOR,
    PROVE_COMMIT,
    RESULTS,
    SOURCE_REV,
)
from lbread.analysis import (
    Q1Result,
    noise_rate_for,
    all_pairs,
    harbor_groupings,
    q1,
    q1_outcome,
    q2,
    q3_summary,
    q3a,
    q3b,
    ranking,
    rerun_baseline,
)
from lbread.data import (
    Panel,
    alias_groups,
    collapse_hal,
    harbor_panel,
    load_hal_raw,
    load_harbor_raw,
    rerun_pairs,
)
from lbread.prove_io import Runs, build_store
from lbread.stats import PairedPower


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def prove_state() -> dict[str, Any]:
    """The commit the installed Prove was built from, read from pip's direct_url.json (PEP 610). An install
    from git (`make venv`) records the commit it checked out; an install from a local checkout records the
    checkout's path, which is then read with git."""
    head = dirty = None
    info = json.loads(distribution("proofload").read_text("direct_url.json") or "null")
    if info and "vcs_info" in info:
        head, dirty = info["vcs_info"].get("commit_id"), False
    elif info and info.get("url", "").startswith("file://"):
        repo = Path(unquote(urlparse(info["url"]).path))
        if (repo / ".git").exists():
            head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
            dirty = bool(subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True).stdout.strip())
    return {"installed_version": version("proofload"), "checkout_head": head, "checkout_dirty": dirty,
            "expected_head": PROVE_COMMIT}


def _tag(df: pd.DataFrame, benchmark: str) -> pd.DataFrame:
    df = df.copy()
    if "benchmark" in df.columns:
        df = df.drop(columns="benchmark")
    df.insert(0, "benchmark", benchmark)
    return df


def write(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def read_variant(panels: dict[str, Panel], variant: str, baseline: pd.DataFrame, out: Path,
                 *, alias_merged: bool, rank_sensitivity: bool, groupings: bool = False,
                 alt_baselines: dict[str, pd.DataFrame] | None = None) -> dict[str, Any]:
    """Q1 to Q3 on every panel of a variant. Returns the summary dicts. `alt_baselines` are the
    clean-rerun baselines for the rule (c) sensitivity (second pass, 2026-10-19)."""
    alt_baselines = alt_baselines or {}
    q1s: list[dict] = []
    q1s_ni: list[dict] = []
    q2s: list[dict] = []
    q3s: list[dict] = []
    q3s_merged: list[dict] = []
    frames: dict[str, list[pd.DataFrame]] = {k: [] for k in
                                            ("ranking", "pairs", "adjacent", "horizon", "q3a", "q3b",
                                             "q3a_merged", "q3b_merged", "ranking_ni", "adjacent_ni", "groupings")}
    for b, panel in panels.items():
        log(f"{variant}: {panel.label}: building store and running Prove on every pair")
        runs = Runs.read(build_store(panel, variant))
        pairs = all_pairs(panel, runs)
        rk = ranking(panel, "covered")
        r1 = q1(panel, pairs, rk, noise_rate=noise_rate_for(baseline, b))
        q1s.append(r1.summary)
        pw = PairedPower.build(panel.n_tasks)
        q2s.append(q2(panel, r1, pw))
        a = q3a(panel, pairs, baseline)
        bq = q3b(panel, r1)
        summ = q3_summary(a, bq, b)
        live_a = a[~a["excluded"]] if len(a) else a
        summ["compensating_abc_on_pooled_bound"] = int((live_a["compensating_abc"] & live_a["baseline_source"].str.startswith("pooled")).sum()) if len(live_a) else 0
        for name, alt in alt_baselines.items():
            alt_a = q3a(panel, pairs, alt)
            live_alt = alt_a[~alt_a["excluded"]] if len(alt_a) else alt_a
            summ[f"compensating_abc_{name}"] = int(live_alt["compensating_abc"].sum()) if len(live_alt) else 0
            summ[f"baseline_wilson_hi_{name}"] = float(live_alt["baseline_wilson_hi"].iloc[0]) if len(live_alt) else None
            summ[f"baseline_source_{name}"] = live_alt["baseline_source"].iloc[0] if len(live_alt) else None
            if len(alt_a):
                frames.setdefault(f"q3a_{name}", []).append(_tag(alt_a, b))
        q3s.append(summ)
        for k, v in (("ranking", rk), ("pairs", r1.pairs), ("adjacent", r1.adjacent), ("horizon", r1.horizon),
                     ("q3a", a), ("q3b", bq)):
            frames[k].append(_tag(v, b))
        if alias_merged:
            am = q3a(panel, pairs, baseline, merge_aliases=True)
            bm = q3b(panel, r1, merge_aliases=True)
            q3s_merged.append(q3_summary(am, bm, b))
            for k, v in (("q3a_merged", am), ("q3b_merged", bm)):
                frames[k].append(_tag(v, b))
        if rank_sensitivity:
            rk2 = ranking(panel, "n_i")
            r1b = q1(panel, pairs, rk2)
            q1s_ni.append(r1b.summary)
            for k, v in (("ranking_ni", rk2), ("adjacent_ni", r1b.adjacent)):
                frames[k].append(_tag(v, b))
        if groupings:
            frames["groupings"].append(harbor_groupings(panel, a))
    names = {"ranking": "q1_ranking", "pairs": "q1_pairs", "adjacent": "q1_adjacent", "horizon": "q1_horizon",
             "q3a": "q3a_swaps", "q3b": "q3b_quartets", "groupings": "harbor_groupings",
             "q3a_excl_config": "q3a_swaps_baseline_excl_config_change", "q3a_clean_id": "q3a_swaps_baseline_clean_id_only"}
    for k, lst in frames.items():
        if lst:
            sub = out
            name = k
            if k.endswith("_merged"):
                sub, name = out / "alias_merged", k[: -len("_merged")]
            elif k.endswith("_ni"):
                sub, name = out / "rank_k_over_n_i", k[: -len("_ni")]
            lst = [f for f in lst if len(f)]
            if lst:
                write(pd.concat(lst, ignore_index=True), sub / f"{names[name]}.csv")
    write(pd.DataFrame(q1s), out / "q1_summary.csv")
    write(pd.DataFrame(q2s), out / "q2_summary.csv")
    write(pd.DataFrame(q3s), out / "q3_summary.csv")
    summary: dict[str, Any] = {"q1": q1s, "q2": q2s, "q3": q3s, "q1_outcome": q1_outcome(q1s)}
    (out / "q1_outcome.json").write_text(json.dumps(summary["q1_outcome"], indent=2) + "\n")
    if alias_merged:
        write(pd.DataFrame(q3s_merged), out / "alias_merged" / "q3_summary.csv")
        summary["q3_alias_merged"] = q3s_merged
    if rank_sensitivity:
        write(pd.DataFrame(q1s_ni), out / "rank_k_over_n_i" / "q1_summary.csv")
        oc = q1_outcome(q1s_ni)
        (out / "rank_k_over_n_i" / "q1_outcome.json").write_text(json.dumps(oc, indent=2) + "\n")
        summary["q1_rank_k_over_n_i"] = q1s_ni
        summary["q1_outcome_rank_k_over_n_i"] = oc
    return summary


def main() -> int:
    t0 = time.time()
    RESULTS.mkdir(exist_ok=True)
    state = prove_state()
    if state["checkout_head"] != PROVE_COMMIT:
        raise SystemExit(f"the installed Prove is from {state['checkout_head'] or 'an unknown commit'}; the "
                         f"pre-registration names {PROVE_COMMIT}. `make venv` installs it at that commit.")
    raw = load_hal_raw()
    harbor_raw = load_harbor_raw()
    rp = rerun_pairs(raw)
    # Second pass: the run-id token audit (scripts/rerun_hal_entries.py, committed table).
    audit = pd.read_csv(ROOT / "data" / "canonical" / "rerun_pairs_hal_entries.csv")
    rp = rp.merge(audit[["run_a", "run_b", "k_a", "k_b", "hal_entry_a", "hal_entry_b", "class", "reason"]], on=["run_a", "run_b"], how="left")
    if rp["class"].isna().any():
        raise SystemExit("a run pair is missing from data/canonical/rerun_pairs_hal_entries.csv")
    baseline = rerun_baseline(rp)
    baselines_alt = {
        "excl_config": rerun_baseline(rp[~rp["class"].isin(["config_change", "ambiguous"])]),
        "clean_id": rerun_baseline(rp[rp["class"] == "clean_id"]),
    }
    write(rp, RESULTS / "rerun_pairs.csv")
    write(baseline, RESULTS / "rerun_baseline.csv")
    for name, alt in baselines_alt.items():
        write(alt, RESULTS / f"rerun_baseline_{name}.csv")
    groups = alias_groups(sorted(raw["model"].unique()))
    (RESULTS / "alias_groups.json").write_text(json.dumps(groups, indent=2) + "\n")

    # Replicate accounting (S1-1), reported as a limit.
    cells = raw.groupby(["benchmark", "task_id", "model", "scaffold"]).agg(n=("outcome", "size"), k=("outcome", "sum"))
    rep = cells[cells["n"] > 1]
    replicates = {"cells": int(len(cells)), "replicated_cells": int(len(rep)),
                  "discordant_replicated_cells": int(((rep["k"] > 0) & (rep["k"] < rep["n"])).sum()),
                  "systems_with_reruns": int(rp.groupby(["benchmark", "model", "scaffold"]).ngroups),
                  "run_pairs": int(len(rp)), "run_pair_task_pairs": int(rp["n_shared"].sum()),
                  "run_pair_discordant": int(rp["discordant"].sum())}

    summaries: dict[str, Any] = {}
    panels_primary = collapse_hal(raw, "earliest")
    summaries["primary"] = read_variant(panels_primary, "primary", baseline, RESULTS / "primary",
                                        alias_merged=True, rank_sensitivity=True, alt_baselines=baselines_alt)
    panels_latest = collapse_hal(raw, "latest")
    summaries["latest"] = read_variant(panels_latest, "latest", baseline, RESULTS / "latest",
                                       alias_merged=False, rank_sensitivity=False, alt_baselines=baselines_alt)
    hp = harbor_panel(harbor_raw)
    summaries["harbor"] = read_variant({HARBOR: hp}, "harbor", baseline, RESULTS / "harbor",
                                       alias_merged=False, rank_sensitivity=False, groupings=True, alt_baselines=baselines_alt)

    meta = {
        "written": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "freeze_commit": FREEZE_COMMIT, "source_rev": SOURCE_REV, "prove": state,
        "seed": BOOTSTRAP_SEED, "B": BOOTSTRAP_B,
        "python": sys.version.split()[0], "platform": platform.platform(),
        "packages": {p: version(p) for p in ("numpy", "pandas", "scipy", "pyarrow", "proofload", "matplotlib")},
        "replicates": replicates, "alias_groups": len(groups),
        "benchmarks": {b: {"label": l, "n_i": n} for b, (l, n) in BENCHMARKS.items()},
        "seconds": round(time.time() - t0, 1),
    }
    (RESULTS / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    (RESULTS / "summary.json").write_text(json.dumps(summaries, indent=2, default=str) + "\n")
    log(f"done in {meta['seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
