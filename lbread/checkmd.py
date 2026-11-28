"""CHECK.md: every headline number with the exact input rows, filters, formula and value,
so the independent checker can recompute each from data/canonical/ without Prove."""

from __future__ import annotations

import json

import pandas as pd

from lbread import BENCHMARKS, BOOTSTRAP_B, BOOTSTRAP_SEED, FREEZE_COMMIT, HARBOR, PROVE_COMMIT, RESULTS, SOURCE_REV

LABEL = {b: l for b, (l, _) in BENCHMARKS.items()}
LABEL[HARBOR] = "Harbor Index"


def _t(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


PREAMBLE = f"""# CHECK.md: recompute every headline number without Prove

For the independent check. Inputs are `data/canonical/hal_rollouts.csv` (29,923 rows)
and `data/canonical/harbor_outcomes.csv` (1,476 rows), both committed. Pre-registration freeze
`{FREEZE_COMMIT}` (see prereg/). Prove at `{PROVE_COMMIT}` produced the p-values and Tango intervals; every
one of them is also reproduced below by a formula a few lines of Python can run. Seed {BOOTSTRAP_SEED},
B = {BOOTSTRAP_B}. Source rows: `source_row` is the 0-based data row of scaffold_eval `{SOURCE_REV[:7]}`
`data/hal_response_matrix.csv` (HAL) or `data/harbor_index_data.csv` (Harbor).

## 0. Data rules

* **Collapse (S1-1, primary).** Group `hal_rollouts.csv` by (benchmark, task_id, model, scaffold). Where
  a group has more than one row, keep the row whose `run_id` ends in the smallest 10-digit unix stamp
  (the earliest run); the sensitivity keeps the largest. Result: 28,646 rows, one per cell.
* **System** = `model` + `__` + `scaffold`. **Shared tasks** of two systems = task ids with a row in both.
* **2×2 on shared tasks**: n11 both solved (`outcome` = 1), n10 first only, n01 second only, n00 neither.
  The first system is the one whose slug sorts first (`a`), except where a table says otherwise.
* **Exact McNemar p** = `scipy.stats.binomtest(min(n10, n01), n10 + n01, 0.5).pvalue`; p = 1 when n10 + n01 = 0.
* **BH** over a family of m p-values: sort ascending, adjusted_i = min over j ≥ i of (p_j · m / j), capped at 1.
  Separable means adjusted < 0.05 (Prove's convention; an exact binomial p is never exactly 0.05).
* **Wilson 95%** with z = 1.96: centre = (p + z²/2n)/(1 + z²/n), half = z·sqrt(p(1−p)/n + z²/4n²)/(1 + z²/n).
* **Tango 95% interval** on Δ = (n01 − n10)/n: the set of δ where the Tango score test
  (Tango 1998; constrained-MLE variance) has two-sided p > 0.05. Reproducing it needs the score test;
  `statsmodels` has no exact twin. The interval and the exact McNemar p do NOT always agree on whether
  0 is excluded: the asymptotic score interval can exclude 0 where the exact test's p is above 0.05
  (ScienceAgentBench adjacent rank 24, 7 vs 1, p = 0.0703, Tango [0.010, 0.247]). Each Q1 section
  below names every pair on which they disagree. Verdicts never use the interval. (Corrected
  2026-10-19 after the independent check; the first version of this sheet said they agreed everywhere.)
* **Twin pairs**: two systems whose model stem (the level with its effort suffix removed) is the same,
  at two efforts or two scaffolds.
* **Execution-noise SE on Δ** (descriptive): sqrt(2 r (1 − r) / n_shared) with r the benchmark's rerun
  flip rate (§1), or the pooled rate where the benchmark has none. Each cell is treated as flipping on
  a rerun independently with probability r, so each arm's rate carries variance r(1 − r)/n and the
  difference about twice that.
* **Tier 3, two gates**: BH within benchmark over the permutation p (as pre-registered in CHECK.md's first
  version) and BH within benchmark over the exact sign test p; each gate also needs the bootstrap interval
  to exclude 0. The spec allowed either test; both are reported.
* **Ranking**: pass rate = solved / tasks covered by that system (not / n_i; deviation D1 shows the
  spec's literal k / n_i changes nothing); descending; ties broken by slug ascending.
* **Paired McNemar MDE at discordance ψ** (Prove gap): each of n tasks is discordant with probability ψ;
  a discordant task is 0→1 with probability π. Power(π) = Σ_nd Binom(nd; n, ψ) · Σ_x Binom(x; nd, π) · [p(x, nd) < 0.05]
  with p(x, nd) the exact two-sided binomial p at 0.5. MDE = ψ(2π* − 1) for the smallest π* with power ≥ 0.8;
  "none" if power(π = 1) < 0.8.
* **Unpaired MDE** (Prove's `mde_two_proportion(p, n, n)`): smallest δ with normal-approximation two-sided power
  ≥ 0.8 at α = 0.05 for p vs p + δ with n per arm (pooled SE under the null, separate SEs under the alternative).
  For AssistantBench n = 33 at p = 0.5 this is 0.3208.
* **Q3b Tier 3**: on the tasks all four cells cover, D_i = (y_m1a1 − y_m2a1) − (y_m1a2 − y_m2a2). Sign-flip permutation
  test on Σ D_i: B = 10,000 random ±1 vectors, p = (1 + #{{|Σ s_i D_i| ≥ |Σ D_i|}})/(B + 1); BH within benchmark.
  Task bootstrap: B = 10,000 resamples of the D_i with replacement, 2.5 and 97.5 percentiles of the mean.
  Both use `numpy.random.default_rng(SeedSequence([20261019, int.from_bytes(sha256("perm|<key>")[:8])]))` where
  key = benchmark|s_m1a1|s_m2a1|s_m1a2|s_m2a2 (and "boot|..." for the bootstrap); a checker without the exact
  stream should expect the same verdicts and p within Monte-Carlo error (±0.01), and may use the exact sign
  test on the nonzero D_i (`p_sign` column) which agrees at 0.05 on the counts given in §4.

"""


def check_md() -> str:
    out = [PREAMBLE]
    meta = json.loads((RESULTS / "meta.json").read_text())
    rp = pd.read_csv(RESULTS / "rerun_pairs.csv")
    base = pd.read_csv(RESULTS / "rerun_baseline.csv")

    # ---- 1. rerun baseline
    out.append("## 1. Same-agent rerun baseline\n\nInput: all 29,923 rows (no collapse). For each (benchmark, model, scaffold) with more "
               "than one `run_id`, and each pair of its runs, count shared task ids and those whose `outcome` differs. "
               "Rate = Σ discordant / Σ shared, Wilson 95%.\n\n")
    out.append(_t(["benchmark", "run_a", "run_b", "shared", "n10", "n01", "discordant"],
                  [[r.benchmark, r.run_a, r.run_b, r.n_shared, r.n10, r.n01, r.discordant] for r in rp.itertuples(index=False)]))
    out.append("\n" + _t(["benchmark", "discordant", "shared", "rate", "Wilson lo", "Wilson hi"],
                         [[r.benchmark, r.discordant, r.shared, f"{r.rate:.6f}", f"{r.wilson_lo:.6f}", f"{r.wilson_hi:.6f}"] for r in base.itertuples(index=False)]))
    rep = meta["replicates"]
    out.append(f"\nCell view (from the data reconciliation): {rep['replicated_cells']} replicated cells, {rep['discordant_replicated_cells']} with disagreeing rollouts.\n")
    out.append("\n### 1b. Run-id token audit (second pass)\n\nStrip the trailing `_<10 digits>` from each run id. `class` per `data/canonical/rerun_pairs_hal_entries.csv` "
               "(built by `scripts/rerun_hal_entries.py` from the EEE datastore export; the reason column there says why).\n\n")
    out.append(_t(["benchmark", "run a", "run b", "discordant / shared", "class"],
                  [[r.benchmark, r.run_a, r.run_b, f"{r.discordant} / {r.n_shared}", r[rp.columns.get_loc("class")]] for r in rp.itertuples(index=False)]))
    for suf, label in (("_excl_config", "excluding config_change and ambiguous pairs"), ("_clean_id", "clean_id pairs only")):
        b2 = pd.read_csv(RESULTS / f"rerun_baseline{suf}.csv")
        out.append(f"\nBaseline {label}:\n\n" + _t(["benchmark", "run pairs", "discordant", "shared", "rate", "Wilson lo", "Wilson hi"],
                   [[r.benchmark, r.run_pairs, r.discordant, r.shared, f"{r.rate:.6f}", f"{r.wilson_lo:.6f}", f"{r.wilson_hi:.6f}"] for r in b2.itertuples(index=False)]))

    # ---- 2. Q1
    for v in ("primary", "latest", "harbor"):
        s = pd.read_csv(RESULTS / v / "q1_summary.csv")
        adj = pd.read_csv(RESULTS / v / "q1_adjacent.csv")
        oc = json.loads((RESULTS / v / "q1_outcome.json").read_text())
        out.append(f"\n## 2{'abc'['primary latest harbor'.split().index(v)]}. Q1 ({v})\n\n"
                   "Rank the collapsed systems per benchmark (§0), form the K−1 adjacent pairs, compute each pair's 2×2 on shared tasks and its exact "
                   "McNemar p. Family A = these K−1 p-values (BH); family B = all K(K−1)/2 pairs' p-values (BH). Counts below are adjacent pairs with "
                   "p ≤ 0.05, with BH-A adjusted < 0.05, and with BH-B adjusted < 0.05. Horizon d*(r) = smallest d ≥ 1 with pair (r, r+d) BH-B separable; "
                   "median over ranks r ≤ K//2 with censored ranks as +∞.\n\n")
        out.append(_t(["benchmark", "K", "adjacent", "p ≤ 0.05", "BH adjacent", "BH all pairs", "all pairs separable", "median d*", "censored"],
                      [[r.benchmark, r.K, r.n_adjacent_live, r.sep_uncorrected, r.sep_bh_adjacent, r.sep_bh_allpairs_adjacent,
                        r.allpairs_separable, "beyond" if r.horizon_median_beyond_table else r.horizon_median, f"{r.horizon_censored}/{r.horizon_top_half_ranks}"]
                       for r in s.itertuples(index=False)]))
        out.append(f"\nPooled: BH-adjacent {oc['sep_bh_adjacent']} / {oc['n_adjacent']} = {oc['share_bh_adjacent']:.6f}; uncorrected "
                   f"{oc['sep_uncorrected']} / {oc['n_adjacent']} = {oc['share_uncorrected']:.6f}; outcome {oc['outcome']} "
                   "(Q1-A iff BH-adjacent share < 0.10 and uncorrected share < 0.20; Q1-B iff 0.10 ≤ BH share ≤ 0.50; Q1-C above).\n\n"
                   "Every adjacent pair with its 2×2 and p (upper = better-ranked system):\n\n")
        out.append(_t(["benchmark", "r", "upper", "lower", "n_shared", "n11", "n_upper_only", "n_lower_only", "n00", "p", "q adjacent", "q all pairs"],
                      [[r.benchmark, r.rank_hi, r.a if r.rank_a == r.rank_hi else r.b, r.b if r.rank_a == r.rank_hi else r.a, r.n_shared, r.n11,
                        r.n10 if r.rank_a == r.rank_hi else r.n01, r.n01 if r.rank_a == r.rank_hi else r.n10, r.n00,
                        f"{r.p:.6g}", f"{r.q_adjacent:.6g}", f"{r.q_allpairs:.6g}"] for r in adj.itertuples(index=False)]))
        pairs = pd.read_csv(RESULTS / v / "q1_pairs.csv")
        dis = pairs[(pairs["tango_excludes_zero"]) != (pairs["p"] <= 0.05)]
        out.append(f"\nTango 95% excludes 0 iff uncorrected p ≤ 0.05 on {len(pairs) - len(dis)} of {len(pairs)} pairs in this variant; "
                   f"excluded pairs (n_shared < 0.9 n_i): {int(pairs['excluded'].sum())}.\n")
        if len(dis):
            out.append("\nPairs where they disagree:\n\n" + _t(["benchmark", "a", "b", "n_shared", "n10", "n01", "p", "Tango lo", "Tango hi", "adjacent"],
                       [[r.benchmark, r.a, r.b, r.n_shared, r.n10, r.n01, f"{r.p:.6g}", f"{r.tango_lo:.4f}", f"{r.tango_hi:.4f}", bool(r.adjacent)] for r in dis.itertuples(index=False)]))
        out.append(f"\nExcluding USACO: {oc['sep_bh_adjacent_excluding_usaco']} of {oc['n_adjacent_excluding_usaco']} adjacent pairs BH-adjacent, "
                   f"{oc['sep_uncorrected_excluding_usaco']} uncorrected. Twin pairs: {oc['adjacent_twins']} of {oc['n_adjacent']}; "
                   f"{oc['adjacent_twins_sep_uncorrected']} separate uncorrected.\n")
        sep = adj[adj["sep_uncorrected"] | adj["sep_bh_adjacent"] | adj["sep_bh_allpairs"]]
        out.append("\nSeparable adjacent pairs with the execution-noise SE (§0):\n\n" + _t(
            ["benchmark", "r", "upper", "lower", "n_shared", "|n10 − n01|", "|Δ|", "p", "q adjacent", "exec SE", "r used", "source", "systems"],
            [[r.benchmark, r.rank_hi, r.a if r.rank_a == r.rank_hi else r.b, r.b if r.rank_a == r.rank_hi else r.a, r.n_shared, abs(r.n10 - r.n01),
              f"{abs(r.delta):.6f}", f"{r.p:.6g}", f"{r.q_adjacent:.6g}", f"{r.exec_noise_se:.6f}", f"{r.exec_noise_rate:.6f}", r.exec_noise_source, int(r.exec_noise_systems)]
             for r in sep.itertuples(index=False)]))

    # ---- 3. Q2
    for v in ("primary", "latest", "harbor"):
        s = pd.read_csv(RESULTS / v / "q2_summary.csv")
        out.append(f"\n## 3{'abc'['primary latest harbor'.split().index(v)]}. Q2 ({v})\n\n"
                   "ψ of an adjacent pair = (n10 + n01)/n_shared; median over the K−1 adjacent pairs. Paired MDE per §0 at n = n_i and ψ = median "
                   "(also at min and max ψ). Floor = 6/n_i. Unpaired MDE per §0 at p = 0.50 and at the median system pass rate. Gap = upper rate − lower rate "
                   "from the ranking table. Shares count adjacent gaps strictly below each limit.\n\n")
        out.append(_t(["benchmark", "n_i", "ψ min", "ψ median", "ψ max", "paired MDE @median ψ", "@min ψ", "@max ψ", "floor", "unpaired @0.50", "median rate",
                       "unpaired @median rate", "gaps < paired", "gaps < floor", "gaps < unpaired", "adjacent"],
                      [[r.benchmark, r.n_i, f"{r.psi_min:.6f}", f"{r.psi_median:.6f}", f"{r.psi_max:.6f}",
                        "none" if pd.isna(r.mde_paired_at_median_psi) else f"{r.mde_paired_at_median_psi:.6f}",
                        "none" if pd.isna(r.mde_paired_at_min_psi) else f"{r.mde_paired_at_min_psi:.6f}",
                        "none" if pd.isna(r.mde_paired_at_max_psi) else f"{r.mde_paired_at_max_psi:.6f}",
                        f"{r.floor_6_over_n:.6f}", f"{r[s.columns.get_loc('mde_unpaired_at_0.50')]:.6f}", f"{r.median_rate:.6f}",
                        f"{r.mde_unpaired_at_median_rate:.6f}",
                        "n/a" if pd.isna(r.n_gaps_below_mde_paired_median_psi) else int(r.n_gaps_below_mde_paired_median_psi),
                        r.n_gaps_below_floor, r[s.columns.get_loc('n_gaps_below_mde_unpaired_0.50')], r.n_adjacent] for r in s.itertuples(index=False)]))

    # ---- 4. Q3
    for v, label in (("primary", "primary"), ("latest", "latest"), ("primary/alias_merged", "primary, alias groups merged"), ("harbor", "harbor")):
        a = pd.read_csv(RESULTS / v / "q3a_swaps.csv")
        b = pd.read_csv(RESULTS / v / "q3b_quartets.csv")
        s = pd.read_csv(RESULTS / v / "q3_summary.csv")
        out.append(f"\n## 4. Q3 ({label})\n\n### Q3a swaps\n\nEvery pair of systems with the same `model`"
                   + (" after stripping a trailing `_YYYYMMDD` / `_YYYY_MM_DD` / `_001` from the stem before the effort suffix" if "alias" in v else "")
                   + " and different `scaffold`, 2×2 on shared tasks, a = scaffold sorting first. Flip rate = (n10 + n01)/n with Wilson 95%; "
                   "Δ = (n01 − n10)/n; p exact McNemar; BH over all swaps in the benchmark. Rule (a): BH q ≥ 0.05; (b): Wilson lower bound of the flip rate > 0.10; "
                   "(c): that lower bound > the rerun Wilson upper bound (benchmark's own in §1 where it exists, else pooled).\n\n")
        out.append(_t(["benchmark", "model", "a", "b", "n", "n11", "n10", "n01", "n00", "flip", "flip lo", "flip hi", "Δ", "p", "q", "a", "b", "c", "baseline hi"],
                      [[r.benchmark, r.model, r.scaffold_a, r.scaffold_b, r.n_shared, r.n11, r.n10, r.n01, r.n00, f"{r.flip_rate:.4f}", f"{r.flip_wilson_lo:.4f}",
                        f"{r.flip_wilson_hi:.4f}", f"{r.delta:.4f}", f"{r.p:.4g}", f"{r.q_swaps:.4g}", int(r.rule_a_unchanged),
                        int(r[a.columns.get_loc('rule_b_flip_lb_above_0.10')]), int(r.rule_c_flip_lb_above_rerun_ub), f"{r.baseline_wilson_hi:.4f}"]
                       for r in a.itertuples(index=False)]))
        if "compensating_abc_on_pooled_bound" in s.columns:
            out.append("\nCounts: " + "; ".join(f"{r.benchmark}: (a)+(b) = {r.compensating_ab}, (a)+(b)+(c) = {r.compensating_abc} of {r.swaps_live} "
                                                f"({r.compensating_abc_on_pooled_bound} on the pooled bound; {r.compensating_abc_excl_config} with the "
                                                f"baseline excluding config-change pairs; {r.compensating_abc_clean_id} with clean-id pairs only)"
                                                for r in s.itertuples(index=False)) + "\n")
        else:
            out.append("\nCounts: " + "; ".join(f"{r.benchmark}: (a)+(b) = {r.compensating_ab}, (a)+(b)+(c) = {r.compensating_abc} of {r.swaps_live}"
                                                for r in s.itertuples(index=False)) + "\n")
        out.append("\n### Q3b quartets\n\nFor every scaffold pair (a1 < a2) and every pair of models (m1 < m2) run under both: Δ_a = mean over the four-way shared "
                   "tasks of (y_m1a − y_m2a). Tier 1: Δ_a1 · Δ_a2 < 0. Tier 2: the BH-all-pairs verdict of (m1a1 vs m2a1) differs from that of (m1a2 vs m2a2) "
                   "in {m1 higher, m2 higher, unchanged}. Tier 3: permutation BH q < 0.05 and bootstrap interval excludes 0 (§0).\n\n")
        out.append(_t(["benchmark", "quartets", "Tier 1", "ties", "Tier 2", "sig→unch", "unch→sig", "opposite", "Tier 3 perm gate", "Tier 3 sign gate", "both",
                       "perm BH only", "sign BH only", "boot only", "perm=sign @0.05"],
                      [[r.benchmark, r.quartets_live, r.tier1_sign_reversal, r.tier1_tie_at_zero, r.tier2_shift, r.tier2_significant_to_unchanged,
                        r.tier2_unchanged_to_significant, r.tier2_opposite, r.tier3_interaction, r.tier3_sign_gate, r.tier3_both_gates,
                        r.tier3_perm_bh_only, r.tier3_sign_bh_only, r.tier3_boot_only,
                        r[s.columns.get_loc('perm_sign_agree_at_0.05')]] for r in s.itertuples(index=False)]))
        if len(b):
            d = b[b["tier3_interaction"] != b["tier3_sign_gate"]]
            if len(d):
                out.append("\nQuartets on which the two gates disagree:\n\n" + _t(
                    ["benchmark", "m1", "m2", "a1", "a2", "n", "D>0", "D<0", "p perm", "q perm", "p sign", "q sign", "boot lo", "boot hi", "passes"],
                    [[r.benchmark, r.m1, r.m2, r.a1, r.a2, r.n_shared, r.D_pos, r.D_neg, f"{r.p_perm:.4g}", f"{r.q_perm:.4g}", f"{r.p_sign:.4g}", f"{r.q_sign:.4g}",
                      f"{r.boot_lo:.4f}", f"{r.boot_hi:.4f}", "perm only" if r.tier3_interaction else "sign only"] for r in d.itertuples(index=False)]))
        if len(b):
            t3 = b[b["tier3_interaction"] | b["tier3_sign_gate"]]
            out.append(f"\nTier 3 quartets under either gate ({len(t3)}), with D sums so the sign test can be checked by hand:\n\n")
            out.append(_t(["benchmark", "m1", "m2", "a1", "a2", "n", "Δ_a1", "Δ_a2", "ΣD", "D>0", "D<0", "p perm", "q perm", "p sign", "q sign", "boot lo", "boot hi", "gates"],
                          [[r.benchmark, r.m1, r.m2, r.a1, r.a2, r.n_shared, f"{r.delta_a1:.4f}", f"{r.delta_a2:.4f}", int(round(r.D_mean * r.n_shared)),
                            r.D_pos, r.D_neg, f"{r.p_perm:.4g}", f"{r.q_perm:.4g}", f"{r.p_sign:.4g}", f"{r.q_sign:.4g}", f"{r.boot_lo:.4f}", f"{r.boot_hi:.4f}",
                            "both" if r.tier3_both_gates else ("perm" if r.tier3_interaction else "sign")]
                           for r in t3.itertuples(index=False)]))
            out.append(f"\nFull quartet table: `results/{v}/q3b_quartets.csv`.\n")

    # ---- 5. harbor groupings
    g = pd.read_csv(RESULTS / "harbor" / "harbor_groupings.csv")
    gg = g.groupby(["grouping", "tasks"])[["n11", "n10", "n01", "n00"]].sum().reset_index()
    out.append("\n## 5. Harbor 13-grouping table\n\nFor each Harbor `benchmark` with ≥ 3 distinct `task_id`, sum the 2×2 of the nine within-model swaps "
               "(terminus-2 vs the model's native scaffold) over that grouping's tasks. No test.\n\n")
    out.append(_t(["grouping", "tasks", "n11", "n10", "n01", "n00"], [[r.grouping, r.tasks, r.n11, r.n10, r.n01, r.n00] for r in gg.itertuples(index=False)]))

    # ---- 6. rank ranges (exploratory addition, 2026-10-20; appended, nothing above it changes)
    from lbread.rank_ranges import check_section
    out.append(check_section())
    return "\n".join(out)
