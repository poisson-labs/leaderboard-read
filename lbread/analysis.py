"""Q1, Q2, Q3 on one panel, exactly as spec section 5.3 and the 2026-10-19 addenda define.

Vocabulary used in every output frame:
  * `a`, `b`: system slugs (`<model>__<scaffold>`), `a` sorted before `b`.
  * `n_shared`: tasks with an outcome in both systems (the exact intersection).
  * `n10`: solved by `a` only; `n01`: solved by `b` only; `n11`, `n00` the concordant counts.
  * `delta`: (n01 - n10) / n_shared, the net difference b minus a on shared tasks.
  * `p`: Prove's exact two-sided McNemar p for the pair.
  * `q_*`: Benjamini-Hochberg adjusted value over the named family, via proofload.diff.bh.
  * `sep_*`: q < 0.05 (Prove's own strictness for mcnemar_bh); `sep_uncorrected`: p <= 0.05
    (the spec's wording for the uncorrected count; an exact binomial p is never 0.05).
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd
from proofload.diff import bh, mde_two_proportion
from proofload.survival import wilson

from lbread import ALPHA, POWER, Q
from lbread.data import Panel, merged_model
from lbread.prove_io import Runs, pair_record, prove_pair
from lbread.stats import (
    PairedPower,
    mcnemar_exact_p,
    sign_flip_permutation_p,
    sign_test_p,
    task_bootstrap_ci,
)

SHARE_FLOOR = 0.90  # spec 5.1: a pair with n_shared < 0.90 n_i leaves the headline counts


# ---------- every pair, through Prove ----------


def all_pairs(panel: Panel, runs: Runs) -> pd.DataFrame:
    """One row per unordered pair of systems. Prove's numbers plus the full 2x2 and a
    study-side recomputation of the discordant counts and p (asserted equal)."""
    outcomes = {s: panel.outcomes(s) for s in panel.systems()}
    rows = []
    for a, b in itertools.combinations(panel.systems(), 2):
        pp = prove_pair(runs, a, b)
        oa, ob = outcomes[a], outcomes[b]
        shared = sorted(set(oa) & set(ob))
        n11 = sum(1 for t in shared if oa[t] == 1 and ob[t] == 1)
        n10 = sum(1 for t in shared if oa[t] == 1 and ob[t] == 0)
        n01 = sum(1 for t in shared if oa[t] == 0 and ob[t] == 1)
        n00 = sum(1 for t in shared if oa[t] == 0 and ob[t] == 0)
        if (n10, n01, len(shared)) != (pp.n10, pp.n01, pp.n_pairs):
            raise RuntimeError(f"study 2x2 disagrees with Prove's pairing for {a} vs {b}")
        p_study = mcnemar_exact_p(n10, n01)
        if abs(p_study - pp.p) > 1e-12:
            raise RuntimeError(f"study p {p_study} != Prove p {pp.p} for {a} vs {b}")
        rec = pair_record(pp)
        rec.update({"n11": n11, "n00": n00, "p": pp.p, "p_study": p_study,
                    "delta": pp.delta_shared, "excluded": pp.n_pairs < SHARE_FLOOR * panel.n_tasks})
        rows.append(rec)
    return pd.DataFrame(rows)


# ---------- ranking (Q1) ----------


def ranking(panel: Panel, rate_basis: str = "covered") -> pd.DataFrame:
    """Rank systems by observed pass rate, ties alphabetical by slug (S1-4).

    `rate_basis` = 'covered': k over the tasks the system has an outcome for (primary; the
    spec's k / n_i would zero-pad the 16 systems with missing tasks, which section 5.1
    forbids). 'n_i': the spec's literal k / n_i, run as a sensitivity (deviation D1)."""
    g = panel.cells.groupby("slug", sort=True)
    df = pd.DataFrame({"k": g["outcome"].sum(), "n_covered": g["outcome"].size(),
                       "model": g["model"].first(), "scaffold": g["scaffold"].first()}).reset_index()
    denom = df["n_covered"] if rate_basis == "covered" else panel.n_tasks
    df["pass_rate"] = df["k"] / denom
    lo_hi = [wilson(int(k), int(n)) for k, n in zip(df["k"], df["n_covered"], strict=True)]
    df["wilson_lo"] = [x[0] for x in lo_hi]
    df["wilson_hi"] = [x[1] for x in lo_hi]
    df = df.sort_values(["pass_rate", "slug"], ascending=[False, True], kind="stable").reset_index(drop=True)
    df.insert(0, "rank", np.arange(1, len(df) + 1))
    df["n_i"] = panel.n_tasks
    df["rate_basis"] = rate_basis
    return df


@dataclass
class Q1Result:
    ranking: pd.DataFrame
    pairs: pd.DataFrame  # all pairs with rank columns, three q columns and sep flags
    adjacent: pd.DataFrame  # the K-1 adjacent pairs in rank order
    horizon: pd.DataFrame  # d*(r) per rank under the all-pairs family
    summary: dict[str, Any] = field(default_factory=dict)


def _stem(slug_: str) -> str:
    from lbread.data import split_effort
    return split_effort(slug_.rsplit("__", 1)[0])[0]


def noise_rate_for(baseline: pd.DataFrame, benchmark: str) -> tuple[float, str, int]:
    """(rerun flip rate, source, systems it comes from): the benchmark's own where it has
    reruns, else the pooled rate, flagged."""
    own = baseline[baseline["benchmark"] == benchmark]
    if len(own):
        r = own.iloc[0]
        return float(r["rate"]), benchmark, int(r["systems"])
    r = baseline[baseline["benchmark"] == "pooled"].iloc[0]
    return float(r["rate"]), "pooled (benchmark has no reruns)", int(r["systems"])


def q1(panel: Panel, pairs: pd.DataFrame, rank: pd.DataFrame,
       noise_rate: tuple[float, str, int] | None = None) -> Q1Result:
    pos = dict(zip(rank["slug"], rank["rank"], strict=True))
    df = pairs.copy()
    df["rank_a"] = df["a"].map(pos)
    df["rank_b"] = df["b"].map(pos)
    df["rank_hi"] = df[["rank_a", "rank_b"]].min(axis=1)  # the better-ranked of the two
    df["rank_lo"] = df[["rank_a", "rank_b"]].max(axis=1)
    df["d"] = df["rank_lo"] - df["rank_hi"]
    df["adjacent"] = df["d"] == 1
    # The leaderboard gap, upper minus lower rank, from the ranking's pass rates.
    rate = dict(zip(rank["slug"], rank["pass_rate"], strict=True))
    df["gap"] = [abs(rate[a] - rate[b]) for a, b in zip(df["a"], df["b"], strict=True)]
    df["psi"] = (df["n10"] + df["n01"]) / df["n_shared"]
    live = ~df["excluded"]
    # Three families (R3 addendum). Excluded pairs get no q and count nowhere.
    df["q_allpairs"] = np.nan
    df.loc[live, "q_allpairs"] = bh(df.loc[live, "p"].to_numpy(), Q)
    adj = live & df["adjacent"]
    df["q_adjacent"] = np.nan
    df.loc[adj, "q_adjacent"] = bh(df.loc[adj, "p"].to_numpy(), Q)
    df["sep_uncorrected"] = live & (df["p"] <= ALPHA)
    df["sep_bh_adjacent"] = adj & (df["q_adjacent"] < Q)
    df["sep_bh_allpairs"] = live & (df["q_allpairs"] < Q)
    # Direction of a separable pair, in leaderboard terms.
    df["higher"] = np.where(df["delta"] > 0, df["b"], np.where(df["delta"] < 0, df["a"], ""))
    # Second pass: twins are two systems of the same model stem (effort suffix stripped) at two
    # efforts or two scaffolds; the paper's system definition keeps them distinct.
    df["twin_same_stem"] = [_stem(a) == _stem(b) for a, b in zip(df["a"], df["b"], strict=True)]
    if noise_rate is not None:
        r, src, nsys = noise_rate
        # A rough execution-noise standard error on the paired difference: each cell flips on a
        # rerun with probability r independently, so each arm's rate carries variance r(1-r)/n
        # and the difference about twice that. Descriptive only; r comes from `src`.
        df["exec_noise_se"] = np.sqrt(2.0 * r * (1.0 - r) / df["n_shared"])
        df["exec_noise_rate"] = r
        df["exec_noise_source"] = src
        df["exec_noise_systems"] = nsys
    df["tango_excludes_zero"] = (df["tango_lo"] > 0) | (df["tango_hi"] < 0)
    adjacent = df[df["adjacent"]].sort_values("rank_hi").reset_index(drop=True)

    # Separation horizon on the all-pairs family: smallest d with (r, r+d) separable.
    K = len(rank)
    sep = {(int(r1), int(r2)) for r1, r2, s in zip(df["rank_hi"], df["rank_lo"], df["sep_bh_allpairs"], strict=True) if s}
    hrows = []
    for r in range(1, K + 1):
        ds = [d for d in range(1, K - r + 1) if (r, r + d) in sep]
        hrows.append({"rank": r, "slug": rank.loc[rank["rank"] == r, "slug"].iloc[0],
                      "d_star": ds[0] if ds else None, "censored": not ds, "max_d": K - r})
    horizon = pd.DataFrame(hrows)
    top = horizon[horizon["rank"] <= K // 2]
    vals = np.array([math.inf if c else d for d, c in zip(top["d_star"], top["censored"], strict=True)], dtype=float)
    med = float(np.median(vals)) if len(vals) else math.nan
    n_excluded = int(df["excluded"].sum())
    n_adj_live = int(adj.sum())
    summary = {
        "benchmark": panel.benchmark, "label": panel.label, "n_i": panel.n_tasks, "K": K,
        "n_pairs": int(len(df)), "n_pairs_excluded": n_excluded,
        "n_adjacent": int(df["adjacent"].sum()), "n_adjacent_live": n_adj_live,
        "sep_uncorrected": int(adjacent["sep_uncorrected"].sum()),
        "sep_bh_adjacent": int(adjacent["sep_bh_adjacent"].sum()),
        "sep_bh_allpairs_adjacent": int(adjacent["sep_bh_allpairs"].sum()),
        "allpairs_separable": int(df["sep_bh_allpairs"].sum()),
        "allpairs_live": int(live.sum()),
        "adjacent_tango_excludes_zero": int(adjacent["tango_excludes_zero"].sum()),
        "adjacent_twins": int(adjacent["twin_same_stem"].sum()),
        "adjacent_twins_sep_uncorrected": int((adjacent["twin_same_stem"] & adjacent["sep_uncorrected"]).sum()),
        "adjacent_twins_sep_bh_adjacent": int((adjacent["twin_same_stem"] & adjacent["sep_bh_adjacent"]).sum()),
        "adjacent_gap_max": float(adjacent["gap"].max()) if len(adjacent) else math.nan,
        "floor_6_over_n": 6 / panel.n_tasks,
        "horizon_top_half_ranks": int(len(top)),
        "horizon_censored": int(top["censored"].sum()),
        "horizon_median": None if math.isinf(med) else med,
        "horizon_median_beyond_table": bool(math.isinf(med)),
    }
    return Q1Result(rank, df, adjacent, horizon, summary)


def q1_outcome(summaries: list[dict[str, Any]]) -> dict[str, Any]:
    """Pre-registered Q1-A/B/C on the pooled adjacent pairs, the adjacent-family BH count
    being primary (R3 addendum); the uncorrected share is the second condition of Q1-A."""
    n = sum(s["n_adjacent_live"] for s in summaries)
    bh_adj = sum(s["sep_bh_adjacent"] for s in summaries)
    unc = sum(s["sep_uncorrected"] for s in summaries)
    allp = sum(s["sep_bh_allpairs_adjacent"] for s in summaries)
    share = bh_adj / n
    share_unc = unc / n
    excl = [s for s in summaries if s["benchmark"] != "usaco"]
    n_excl = sum(s["n_adjacent_live"] for s in excl)
    twins = sum(s["adjacent_twins"] for s in summaries)
    if share < 0.10:
        outcome = "Q1-A" if share_unc < 0.20 else "Q1-A (BH count) but the uncorrected share is not below 20%"
    elif share <= 0.50:
        outcome = "Q1-B"
    else:
        outcome = "Q1-C"
    return {"n_adjacent": n, "sep_bh_adjacent": bh_adj, "share_bh_adjacent": share,
            "sep_uncorrected": unc, "share_uncorrected": share_unc,
            "sep_bh_allpairs": allp, "share_bh_allpairs": allp / n, "outcome": outcome,
            "n_adjacent_excluding_usaco": n_excl,
            "sep_bh_adjacent_excluding_usaco": sum(s["sep_bh_adjacent"] for s in excl),
            "sep_uncorrected_excluding_usaco": sum(s["sep_uncorrected"] for s in excl),
            "adjacent_twins": twins,
            "adjacent_twins_sep_uncorrected": sum(s["adjacent_twins_sep_uncorrected"] for s in summaries),
            "adjacent_twins_sep_bh_adjacent": sum(s["adjacent_twins_sep_bh_adjacent"] for s in summaries)}


# ---------- Q2 ----------


def q2(panel: Panel, q1r: Q1Result, power_table: PairedPower) -> dict[str, Any]:
    adjacent = q1r.adjacent[~q1r.adjacent["excluded"]]
    n = panel.n_tasks
    psi = adjacent["psi"].to_numpy()
    psi_med, psi_min, psi_max = float(np.median(psi)), float(psi.min()), float(psi.max())
    gaps = adjacent["gap"].to_numpy()
    rates = q1r.ranking["pass_rate"].to_numpy()

    def paired(p: float) -> float | None:
        return power_table.mde(p, POWER)

    def paired_conditional(p: float) -> float | None:
        """At a fixed discordant count n_d = round(psi n): the smallest net swing with
        exact-binomial power >= 0.8, beside the primary for the check of the pre-data power estimate."""
        nd = int(round(p * n))
        if nd == 0:
            return None
        rej = power_table._reject[nd]
        from scipy import stats as _st
        def pw(pi: float) -> float:
            return float(_st.binom.pmf(np.arange(nd + 1), nd, pi)[rej].sum())
        if pw(1.0) < POWER:
            return None
        lo, hi = 0.5, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if pw(mid) >= POWER:
                hi = mid
            else:
                lo = mid
        return (nd * (2 * hi - 1)) / n

    mde_med, mde_min, mde_max = paired(psi_med), paired(psi_min), paired(psi_max)
    own = np.array([paired(float(p)) if p > 0 else None for p in psi], dtype=object)
    floor = 6 / n
    unp_50 = mde_two_proportion(0.5, n, n, alpha=ALPHA, power=POWER)
    unp_med_rate = mde_two_proportion(float(np.median(rates)), n, n, alpha=ALPHA, power=POWER)
    unp_rates = [mde_two_proportion(float(r), n, n, alpha=ALPHA, power=POWER) for r in rates]
    # Per adjacent pair: the unpaired MDE from the lower-ranked system's rate (an increase from it).
    lower_rate = {s: r for s, r in zip(q1r.ranking["slug"], q1r.ranking["pass_rate"], strict=True)}
    unp_adj = np.array([mde_two_proportion(min(lower_rate[a], lower_rate[b]), n, n, alpha=ALPHA, power=POWER)
                        for a, b in zip(adjacent["a"], adjacent["b"], strict=True)])

    def share_below(th: float | None) -> float | None:
        return None if th is None else float((gaps < th).mean())

    own_below = [None if m is None else bool(g < m) for g, m in zip(gaps, own, strict=True)]
    n_own = sum(1 for v in own_below if v is not None)
    return {
        "benchmark": panel.benchmark, "label": panel.label, "n_i": n, "K": len(q1r.ranking),
        "n_adjacent": int(len(adjacent)),
        "psi_min": psi_min, "psi_median": psi_med, "psi_max": psi_max,
        "mde_paired_at_median_psi": mde_med, "mde_paired_at_min_psi": mde_min, "mde_paired_at_max_psi": mde_max,
        "mde_paired_conditional_at_median_psi": paired_conditional(psi_med),
        "mde_paired_own_psi_attainable": n_own,
        "floor_6_over_n": floor,
        "mde_unpaired_at_0.50": unp_50,
        "mde_unpaired_at_median_rate": unp_med_rate,
        "median_rate": float(np.median(rates)),
        "mde_unpaired_at_min_rate": float(min(unp_rates)), "mde_unpaired_at_max_rate": float(max(unp_rates)),
        "rate_min": float(rates.min()), "rate_max": float(rates.max()),
        "mde_unpaired_adjacent_median": float(np.median(unp_adj)),
        "gap_min": float(gaps.min()), "gap_median": float(np.median(gaps)), "gap_max": float(gaps.max()),
        "share_gaps_below_mde_paired_median_psi": share_below(mde_med),
        "share_gaps_below_floor": share_below(floor),
        "share_gaps_below_mde_unpaired_0.50": share_below(unp_50),
        "share_gaps_below_own_psi_mde": None if n_own == 0 else sum(1 for v in own_below if v) / n_own,
        "n_gaps_below_floor": int((gaps < floor).sum()),
        "n_gaps_below_mde_paired_median_psi": None if mde_med is None else int((gaps < mde_med).sum()),
        "n_gaps_below_mde_unpaired_0.50": int((gaps < unp_50).sum()),
    }


# ---------- rerun baseline (S1-1 addendum) ----------


def rerun_baseline(rp: pd.DataFrame) -> pd.DataFrame:
    """Per benchmark with reruns, and pooled. Pass a subset of run pairs for the clean-rerun
    sensitivities; a benchmark absent from the subset falls back to pooled in q3a."""
    rows = []
    if len(rp) == 0:
        return pd.DataFrame(columns=["benchmark", "run_pairs", "systems", "discordant", "shared", "rate", "wilson_lo", "wilson_hi"])
    for b, d in rp.groupby("benchmark", sort=True):
        k, n = int(d["discordant"].sum()), int(d["n_shared"].sum())
        lo, hi = wilson(k, n)
        rows.append({"benchmark": b, "run_pairs": int(len(d)), "systems": int(d.groupby(["model", "scaffold"]).ngroups),
                     "discordant": k, "shared": n, "rate": k / n, "wilson_lo": lo, "wilson_hi": hi})
    k, n = int(rp["discordant"].sum()), int(rp["n_shared"].sum())
    lo, hi = wilson(k, n)
    rows.append({"benchmark": "pooled", "run_pairs": int(len(rp)), "systems": int(rp.groupby(["benchmark", "model", "scaffold"]).ngroups),
                 "discordant": k, "shared": n, "rate": k / n, "wilson_lo": lo, "wilson_hi": hi})
    return pd.DataFrame(rows)


# ---------- Q3a ----------


def q3a(panel: Panel, pairs: pd.DataFrame, baseline: pd.DataFrame, *, merge_aliases: bool = False) -> pd.DataFrame:
    """Every pair of systems of the same model (or merged model) under two scaffolds."""
    sysinfo = panel.cells.drop_duplicates("slug").set_index("slug")[["model", "scaffold"]]
    model_of = (sysinfo["model"].map(merged_model) if merge_aliases else sysinfo["model"]).to_dict()
    scaffold_of = sysinfo["scaffold"].to_dict()
    idx = pairs.set_index(["a", "b"])
    base_row = baseline[baseline["benchmark"] == panel.benchmark]
    if len(base_row):
        base_hi, base_src = float(base_row["wilson_hi"].iloc[0]), panel.benchmark
    else:
        pooled = baseline[baseline["benchmark"] == "pooled"].iloc[0]
        base_hi, base_src = float(pooled["wilson_hi"]), "pooled (benchmark has no reruns)"
    rows = []
    for (a, b), r in idx.iterrows():
        if model_of[a] != model_of[b] or scaffold_of[a] == scaffold_of[b]:
            continue
        n = int(r["n_shared"])
        flips = int(r["n10"] + r["n01"])
        lo, hi = wilson(flips, n)
        rows.append({
            "benchmark": panel.benchmark, "model": model_of[a],
            "model_a": sysinfo.loc[a, "model"], "model_b": sysinfo.loc[b, "model"],
            "scaffold_a": scaffold_of[a], "scaffold_b": scaffold_of[b], "a": a, "b": b,
            "n_shared": n, "n11": int(r["n11"]), "n10": int(r["n10"]), "n01": int(r["n01"]), "n00": int(r["n00"]),
            "rate_a": (r["n11"] + r["n10"]) / n, "rate_b": (r["n11"] + r["n01"]) / n,
            "flip_rate": flips / n, "flip_wilson_lo": lo, "flip_wilson_hi": hi,
            "delta": float(r["delta"]), "tango_lo": float(r["tango_lo"]), "tango_hi": float(r["tango_hi"]),
            "p": float(r["p"]), "excluded": bool(r["excluded"]),
            "baseline_source": base_src, "baseline_wilson_hi": base_hi,
        })
    df = pd.DataFrame(rows)
    if len(df) == 0:
        return df
    live = ~df["excluded"]
    df["q_swaps"] = np.nan
    df.loc[live, "q_swaps"] = bh(df.loc[live, "p"].to_numpy(), Q)
    df["verdict"] = np.where(df["q_swaps"] < Q, np.where(df["delta"] > 0, "b_higher", "a_higher"), "unchanged")
    df.loc[~live, "verdict"] = "excluded"
    df["rule_a_unchanged"] = live & (df["verdict"] == "unchanged")
    df["rule_b_flip_lb_above_0.10"] = df["flip_wilson_lo"] > 0.10
    df["rule_c_flip_lb_above_rerun_ub"] = df["flip_wilson_lo"] > df["baseline_wilson_hi"]
    df["compensating_ab"] = df["rule_a_unchanged"] & df["rule_b_flip_lb_above_0.10"]
    df["compensating_abc"] = df["compensating_ab"] & df["rule_c_flip_lb_above_rerun_ub"]
    # Section 3's narrative version, descriptive only.
    df["narrative_flat_and_churning"] = live & (df["delta"].abs() <= 0.05) & (df["flip_rate"] >= 0.15)
    return df


# ---------- Q3b ----------


def q3b(panel: Panel, q1r: Q1Result, *, merge_aliases: bool = False) -> pd.DataFrame:
    """Every quartet (m1, m2) x (a1, a2) on the tasks all four cells cover."""
    cells = panel.cells.copy()
    cells["model_key"] = cells["model"].map(merged_model) if merge_aliases else cells["model"]
    # system slugs per (model_key, scaffold); more than one only under alias merging
    systems: dict[tuple[str, str], list[str]] = {}
    for (mk, s), d in cells.groupby(["model_key", "scaffold"], sort=True):
        systems[(mk, s)] = sorted(d["slug"].unique())
    outcomes = {s: panel.outcomes(s) for s in panel.systems()}
    scaffolds = sorted(cells["scaffold"].unique())
    # Q1 verdicts (all-pairs BH family, and uncorrected) for Tier 2.
    pr = q1r.pairs.set_index(["a", "b"])

    def verdict(x: str, y: str, family: str) -> str:
        """Direction of (x vs y): 'first', 'second' or 'unchanged'; x, y any order."""
        a, b = (x, y) if x < y else (y, x)
        r = pr.loc[(a, b)]
        sep = bool(r["sep_bh_allpairs"]) if family == "bh" else bool(r["sep_uncorrected"])
        if not sep or r["delta"] == 0:
            return "unchanged"
        higher = b if r["delta"] > 0 else a
        return "first" if higher == x else "second"

    rows = []
    for a1, a2 in itertools.combinations(scaffolds, 2):
        models = sorted({mk for (mk, s) in systems if s == a1} & {mk for (mk, s) in systems if s == a2})
        for m1, m2 in itertools.combinations(models, 2):
            for s11 in systems[(m1, a1)]:
                for s21 in systems[(m2, a1)]:
                    for s12 in systems[(m1, a2)]:
                        for s22 in systems[(m2, a2)]:
                            o = [outcomes[s] for s in (s11, s21, s12, s22)]
                            shared = sorted(set(o[0]) & set(o[1]) & set(o[2]) & set(o[3]))
                            n = len(shared)
                            y11 = np.array([o[0][t] for t in shared]); y21 = np.array([o[1][t] for t in shared])
                            y12 = np.array([o[2][t] for t in shared]); y22 = np.array([o[3][t] for t in shared])
                            d1 = float((y11 - y21).mean()); d2 = float((y12 - y22).mean())
                            D = (y11 - y21) - (y12 - y22)
                            key = (panel.benchmark, s11, s21, s12, s22)
                            p_perm = sign_flip_permutation_p(D, key=key)
                            lo, hi = task_bootstrap_ci(D, key=key)
                            v1, v2 = verdict(s11, s21, "bh"), verdict(s12, s22, "bh")
                            u1, u2 = verdict(s11, s21, "uncorrected"), verdict(s12, s22, "uncorrected")
                            rows.append({
                                "benchmark": panel.benchmark, "m1": m1, "m2": m2, "a1": a1, "a2": a2,
                                "s_m1a1": s11, "s_m2a1": s21, "s_m1a2": s12, "s_m2a2": s22,
                                "n_shared": n, "excluded": n < SHARE_FLOOR * panel.n_tasks,
                                "delta_a1": d1, "delta_a2": d2,
                                "tier1_sign_reversal": d1 * d2 < 0, "tier1_tie_at_zero": d1 == 0 or d2 == 0,
                                "verdict_a1": v1, "verdict_a2": v2, "tier2_shift": v1 != v2,
                                "tier2_kind": _shift_kind(v1, v2),
                                "verdict_a1_uncorrected": u1, "verdict_a2_uncorrected": u2,
                                "tier2_shift_uncorrected": u1 != u2,
                                "D_mean": float(D.mean()), "D_nonzero": int((D != 0).sum()),
                                "D_pos": int((D > 0).sum()), "D_neg": int((D < 0).sum()),
                                "p_perm": p_perm, "p_sign": sign_test_p(D), "boot_lo": lo, "boot_hi": hi,
                            })
    df = pd.DataFrame(rows)
    if len(df) == 0:
        return df
    live = ~df["excluded"]
    df["q_perm"] = np.nan
    df.loc[live, "q_perm"] = bh(df.loc[live, "p_perm"].to_numpy(), Q)
    # Second pass (2026-10-19, after the independent check): the exact sign test is a second
    # gate, BH within benchmark like the permutation one. The spec allowed either test.
    df["q_sign"] = np.nan
    df.loc[live, "q_sign"] = bh(df.loc[live, "p_sign"].to_numpy(), Q)
    df["boot_excludes_zero"] = (df["boot_lo"] > 0) | (df["boot_hi"] < 0)
    df["tier3_interaction"] = live & (df["q_perm"] < Q) & df["boot_excludes_zero"]
    df["tier3_sign_gate"] = live & (df["q_sign"] < Q) & df["boot_excludes_zero"]
    df["tier3_both_gates"] = df["tier3_interaction"] & df["tier3_sign_gate"]
    df["opposite_double_rejection"] = df["tier2_kind"] == "opposite"
    df["tier3_or_opposite"] = df["tier3_interaction"] | df["opposite_double_rejection"]
    return df


def _shift_kind(v1: str, v2: str) -> str:
    if v1 == v2:
        return "none"
    if v1 == "unchanged":
        return "unchanged_to_significant"
    if v2 == "unchanged":
        return "significant_to_unchanged"
    return "opposite"


def q3_summary(a: pd.DataFrame, b: pd.DataFrame, benchmark: str) -> dict[str, Any]:
    la = a[~a["excluded"]] if len(a) else a
    lb = b[~b["excluded"]] if len(b) else b
    out = {"benchmark": benchmark,
           "swaps": int(len(a)), "swaps_live": int(len(la)),
           "swaps_unchanged": int(la["rule_a_unchanged"].sum()) if len(la) else 0,
           "swaps_flip_lb_above_0.10": int(la["rule_b_flip_lb_above_0.10"].sum()) if len(la) else 0,
           "compensating_ab": int(la["compensating_ab"].sum()) if len(la) else 0,
           "compensating_abc": int(la["compensating_abc"].sum()) if len(la) else 0,
           "narrative_flat_and_churning": int(la["narrative_flat_and_churning"].sum()) if len(la) else 0,
           "flip_rate_min": float(la["flip_rate"].min()) if len(la) else None,
           "flip_rate_median": float(la["flip_rate"].median()) if len(la) else None,
           "flip_rate_max": float(la["flip_rate"].max()) if len(la) else None,
           "baseline_source": la["baseline_source"].iloc[0] if len(la) else None,
           "baseline_wilson_hi": float(la["baseline_wilson_hi"].iloc[0]) if len(la) else None,
           "quartets": int(len(b)), "quartets_live": int(len(lb)),
           "tier1_sign_reversal": int(lb["tier1_sign_reversal"].sum()) if len(lb) else 0,
           "tier1_tie_at_zero": int(lb["tier1_tie_at_zero"].sum()) if len(lb) else 0,
           "tier2_shift": int(lb["tier2_shift"].sum()) if len(lb) else 0,
           "tier2_significant_to_unchanged": int((lb["tier2_kind"] == "significant_to_unchanged").sum()) if len(lb) else 0,
           "tier2_unchanged_to_significant": int((lb["tier2_kind"] == "unchanged_to_significant").sum()) if len(lb) else 0,
           "tier2_opposite": int((lb["tier2_kind"] == "opposite").sum()) if len(lb) else 0,
           "tier2_shift_uncorrected": int(lb["tier2_shift_uncorrected"].sum()) if len(lb) else 0,
           "tier3_interaction": int(lb["tier3_interaction"].sum()) if len(lb) else 0,
           "tier3_sign_gate": int(lb["tier3_sign_gate"].sum()) if len(lb) else 0,
           "tier3_both_gates": int(lb["tier3_both_gates"].sum()) if len(lb) else 0,
           "tier3_sign_bh_only": int((lb["q_sign"] < Q).sum()) if len(lb) else 0,
           "tier3_perm_bh_only": int((lb["q_perm"] < Q).sum()) if len(lb) else 0,
           "tier3_boot_only": int(lb["boot_excludes_zero"].sum()) if len(lb) else 0,
           "tier3_or_opposite": int(lb["tier3_or_opposite"].sum()) if len(lb) else 0,
           "perm_sign_agree_at_0.05": int(((lb["p_perm"] <= 0.05) == (lb["p_sign"] <= 0.05)).sum()) if len(lb) else 0,
           }
    return out


# ---------- Harbor 13-grouping descriptive table ----------


def harbor_groupings(panel: Panel, swaps: pd.DataFrame) -> pd.DataFrame:
    """Per Harbor source benchmark with >= 3 tasks: the 2x2 totals of the within-model
    scaffold swaps restricted to that grouping's tasks. Counts only, no test (S1-3)."""
    outcomes = {s: panel.outcomes(s) for s in panel.systems()}
    group_tasks = panel.cells.groupby("benchmark")["task_id"].apply(lambda s: sorted(set(s)))
    rows = []
    for g, tasks in group_tasks.items():
        if len(tasks) < 3:
            continue
        for r in swaps.itertuples(index=False):
            oa, ob = outcomes[r.a], outcomes[r.b]
            rows.append({"grouping": g, "tasks": len(tasks), "model": r.model, "scaffold_a": r.scaffold_a,
                         "scaffold_b": r.scaffold_b,
                         "n11": sum(1 for t in tasks if oa[t] == 1 and ob[t] == 1),
                         "n10": sum(1 for t in tasks if oa[t] == 1 and ob[t] == 0),
                         "n01": sum(1 for t in tasks if oa[t] == 0 and ob[t] == 1),
                         "n00": sum(1 for t in tasks if oa[t] == 0 and ob[t] == 0)})
    return pd.DataFrame(rows)
