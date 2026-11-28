"""Render results/ into results/RESULTS.md (every result table as markdown)
and CHECK.md (the independent checker's sheet: every headline number, its input rows,
filter, formula and value, recomputable from data/canonical/ without Prove)."""

from __future__ import annotations

import json

import pandas as pd

from lbread import BENCHMARKS, FREEZE_COMMIT, HARBOR, PROVE_COMMIT, RESULTS, ROOT, SOURCE_REV

LABEL = {b: l for b, (l, _) in BENCHMARKS.items()}
LABEL[HARBOR] = "Harbor Index (pooled 82-task panel)"
AB_NOTE = ("AssistantBench: HAL's metric is partial credit; the binary outcome is the paper's "
           "undocumented thresholding (S1-6).")
UNIT = "on n_shared shared tasks, 1 rollout per task-system cell (task sampling and single-run execution variance combined)"


def pct(x: float | None, d: int = 1) -> str:
    return "n/a" if x is None or pd.isna(x) else f"{100 * x:.{d}f} pp"


def num(x: float | None, d: int = 3) -> str:
    return "n/a" if x is None or pd.isna(x) else f"{x:.{d}f}"


def table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def load(variant: str, name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / variant / f"{name}.csv")


def q1_table(variant: str) -> str:
    s = load(variant, "q1_summary")
    rows = []
    for r in s.itertuples(index=False):
        med = "beyond table" if r.horizon_median_beyond_table else num(r.horizon_median, 1)
        rows.append([LABEL[r.benchmark], r.n_i, r.K, r.n_adjacent_live, r.sep_uncorrected, r.sep_bh_adjacent,
                     r.sep_bh_allpairs_adjacent, r.adjacent_tango_excludes_zero,
                     f"{r.allpairs_separable} / {r.allpairs_live}", f"{med} ({r.horizon_censored} of {r.horizon_top_half_ranks} censored)",
                     f"{r.adjacent_twins} ({r.adjacent_twins_sep_uncorrected} sep.)", f"{pct(r.floor_6_over_n)} / {pct(r.adjacent_gap_max)}"])
    return table(["benchmark", "n_i", "K", "adjacent pairs", "uncorrected p ≤ 0.05", "BH adjacent (primary)",
                  "BH all pairs", "Tango 95% excludes 0", "all pairs separable (BH)", "median d* top half",
                  "twin pairs (separable)", "floor 6/n / max adjacent gap"], rows)


def q1_framing(variant: str) -> str:
    """Second pass: the per-benchmark framing the independent check asked for."""
    oc = json.loads((RESULTS / variant / "q1_outcome.json").read_text())
    s = load(variant, "q1_summary").set_index("benchmark")
    parts = [f"Excluding USACO: {oc['sep_bh_adjacent_excluding_usaco']} of {oc['n_adjacent_excluding_usaco']} adjacent pairs clear BH-adjacent "
             f"and {oc['sep_uncorrected_excluding_usaco']} clear uncorrected p ≤ 0.05."]
    for b in ("assistantbench", "scicode"):
        if b in s.index:
            r = s.loc[b]
            parts.append(f"{LABEL[b]}: floor 6/n = {pct(r['floor_6_over_n'])} against a maximum adjacent gap of {pct(r['adjacent_gap_max'])}"
                         + (" (partial-credit metric thresholded by the paper, S1-6)" if b == "assistantbench" else " (low base rate, not a thresholding artefact)") + ".")
    parts.append(f"Twin pairs (same model stem at two efforts or two scaffolds, distinct systems in the paper's definition): "
                 f"{oc['adjacent_twins']} of {oc['n_adjacent']} adjacent pairs; {oc['adjacent_twins_sep_uncorrected']} of them separate uncorrected, "
                 f"{oc['adjacent_twins_sep_bh_adjacent']} under BH-adjacent.")
    return "\n" + " ".join(parts) + "\n"


def separable_noise_table(variant: str) -> str:
    """Every adjacent pair that separates under any family, with a rough execution-noise SE."""
    a = load(variant, "q1_adjacent")
    a = a[a["sep_uncorrected"] | a["sep_bh_adjacent"] | a["sep_bh_allpairs"]]
    rows = []
    for r in a.itertuples(index=False):
        up, lo = (r.a, r.b) if r.rank_a == r.rank_hi else (r.b, r.a)
        src = r.exec_noise_source if not str(r.exec_noise_source).startswith("pooled") else "pooled"
        rows.append([LABEL[r.benchmark], f"{r.rank_hi}–{r.rank_lo}", up, lo, r.n_shared, abs(r.n10 - r.n01), pct(abs(r.delta), 2),
                     num(r.p, 4), num(r.q_adjacent, 4), num(r.q_allpairs, 4), pct(r.exec_noise_se, 2),
                     f"{pct(r.exec_noise_rate)} ({src}, {int(r.exec_noise_systems)} system{'s' if int(r.exec_noise_systems) != 1 else ''})"])
    return table(["benchmark", "ranks", "upper", "lower", "n_shared", "|net|", "|Δ| on shared", "p", "q adjacent", "q all pairs",
                  "exec-noise SE on Δ", "rerun flip rate used (source, systems)"], rows)


def rerun_audit_table() -> str:
    rp = pd.read_csv(RESULTS / "rerun_pairs.csv")
    rows = []
    for r in rp.itertuples(index=False):
        rows.append([LABEL.get(r.benchmark, r.benchmark), f"`{r.run_a}`", f"`{r.run_b}`", f"{r.discordant} / {r.n_shared}",
                     f"{r.k_a} / {r.k_b}", r[rp.columns.get_loc("class")], r.hal_entry_a, r.hal_entry_b, r.reason])
    return table(["benchmark", "run a (earlier)", "run b", "discordant / shared", "solved a / b", "class",
                  "HAL export entries at run a's accuracy", "at run b's accuracy", "reason"], rows)


def baseline_variants_table() -> str:
    names = {"": "all 18 run pairs (pre-registered rule)", "_excl_config": "excluding the 3 config-change and 1 ambiguous pairs",
             "_clean_id": "clean-by-id pairs only (ids differ only by timestamp)"}
    rows = []
    for suf, label in names.items():
        b = pd.read_csv(RESULTS / f"rerun_baseline{suf}.csv")
        for r in b.itertuples(index=False):
            rows.append([label, LABEL.get(r.benchmark, r.benchmark), r.run_pairs, r.systems, f"{r.discordant} / {r.shared}", pct(r.rate),
                         f"[{pct(r.wilson_lo)}, {pct(r.wilson_hi)}]"])
    return table(["baseline", "benchmark", "run pairs", "systems", "discordant / shared", "flip rate", "Wilson 95%"], rows)


def q2_table(variant: str) -> str:
    s = load(variant, "q2_summary")
    rows = []
    for r in s.itertuples(index=False):
        rows.append([LABEL[r.benchmark], r.n_i, f"{num(r.psi_min)} / {num(r.psi_median)} / {num(r.psi_max)}",
                     pct(r.mde_paired_at_median_psi), f"{pct(r.mde_paired_at_min_psi)} to {pct(r.mde_paired_at_max_psi)}",
                     pct(r.mde_paired_conditional_at_median_psi), pct(r.floor_6_over_n), pct(r[s.columns.get_loc("mde_unpaired_at_0.50")]),
                     f"{pct(r.mde_unpaired_at_median_rate)} (p = {num(r.median_rate)})",
                     f"{pct(r.mde_unpaired_at_min_rate)} to {pct(r.mde_unpaired_at_max_rate)}",
                     f"{num(r.gap_min, 4)} / {num(r.gap_median, 4)} / {num(r.gap_max, 4)}",
                     f"{r.n_gaps_below_mde_paired_median_psi if pd.notna(r.n_gaps_below_mde_paired_median_psi) else 'n/a'} / {r.n_adjacent}",
                     f"{r.n_gaps_below_floor} / {r.n_adjacent}",
                     f"{r[s.columns.get_loc('n_gaps_below_mde_unpaired_0.50')]} / {r.n_adjacent}"])
    return table(["benchmark", "n_i", "adjacent ψ min / median / max", "paired MDE at median ψ",
                  "paired MDE over observed ψ range", "paired MDE, n_d fixed at round(ψ n)", "floor 6/n",
                  "unpaired MDE at p = 0.50", "unpaired MDE at median system rate", "unpaired MDE over observed rates",
                  "adjacent gap min / median / max", "gaps < paired MDE", "gaps < floor", "gaps < unpaired MDE (0.50)"], rows)


def q3_table(variant: str) -> str:
    s = load(variant, "q3_summary")
    for c in ("compensating_abc_on_pooled_bound", "compensating_abc_excl_config", "compensating_abc_clean_id",
              "baseline_wilson_hi_excl_config", "baseline_wilson_hi_clean_id"):
        if c not in s.columns:
            s[c] = float("nan")  # the alias-merged sensitivity carries the primary rule only
    rows = []
    for r in s.itertuples(index=False):
        src = "own" if not str(r.baseline_source).startswith("pooled") else "pooled"
        rows.append([LABEL[r.benchmark], r.swaps_live, r.swaps_unchanged, r[s.columns.get_loc("swaps_flip_lb_above_0.10")],
                     r.compensating_ab, f"{r.compensating_abc}" + ("" if pd.isna(r.compensating_abc_on_pooled_bound) else f" ({int(r.compensating_abc_on_pooled_bound)} on pooled)"),
                     f"{pct(r.baseline_wilson_hi)} ({src})",
                     "–" if pd.isna(r.compensating_abc_excl_config) else f"{int(r.compensating_abc_excl_config)} (UB {pct(r.baseline_wilson_hi_excl_config)})",
                     "–" if pd.isna(r.compensating_abc_clean_id) else f"{int(r.compensating_abc_clean_id)} (UB {pct(r.baseline_wilson_hi_clean_id)})",
                     f"{pct(r.flip_rate_min)} / {pct(r.flip_rate_median)} / {pct(r.flip_rate_max)}",
                     r.narrative_flat_and_churning])
    return table(["benchmark", "swaps", "(a) BH unchanged", "(b) flip LB > 0.10", "(a)+(b)", "(a)+(b)+(c)",
                  "rerun flip-rate Wilson UB used by (c)", "(a)+(b)+(c), baseline excl. config-change pairs",
                  "(a)+(b)+(c), clean-id baseline", "flip rate min / median / max", "|Δ| ≤ 5 pp and flip ≥ 15% (§3 descriptive)"], rows)


def q3b_table(variant: str) -> str:
    s = load(variant, "q3_summary")
    rows = []
    for r in s.itertuples(index=False):
        rows.append([LABEL[r.benchmark], r.quartets_live, r.tier1_sign_reversal, r.tier1_tie_at_zero, r.tier2_shift,
                     f"{r.tier2_significant_to_unchanged} / {r.tier2_unchanged_to_significant} / {r.tier2_opposite}",
                     r.tier2_shift_uncorrected, r.tier3_interaction, r.tier3_sign_gate, r.tier3_both_gates,
                     f"{r.tier3_perm_bh_only} / {r.tier3_sign_bh_only} / {r.tier3_boot_only}",
                     r.tier3_or_opposite, f"{r[s.columns.get_loc('perm_sign_agree_at_0.05')]} / {r.quartets_live}"])
    return table(["benchmark", "quartets", "Tier 1 sign reversal", "ties at 0", "Tier 2 shift (BH all pairs)",
                  "sig→unch / unch→sig / opposite", "Tier 2 shift (uncorrected)", "Tier 3, permutation gate",
                  "Tier 3, sign-test gate", "both gates",
                  "perm BH only / sign BH only / bootstrap only", "Tier 3 (perm) or opposite double rejection", "perm = sign test at 0.05"], rows)


def tier3_gate_differences(variant: str) -> str:
    b = load(variant, "q3b_quartets")
    d = b[b["tier3_interaction"] != b["tier3_sign_gate"]]
    if len(d) == 0:
        return "\nThe two gates agree on every quartet.\n"
    rows = [[LABEL[r.benchmark], r.m1, r.m2, r.a1, r.a2, r.n_shared, r.D_pos, r.D_neg, num(r.p_perm, 4), num(r.q_perm, 4), num(r.p_sign, 4),
             num(r.q_sign, 4), f"[{num(r.boot_lo, 3)}, {num(r.boot_hi, 3)}]", "perm only" if r.tier3_interaction else "sign only"]
            for r in d.itertuples(index=False)]
    return "\nQuartets on which the two gates disagree:\n\n" + table(["benchmark", "m1", "m2", "a1", "a2", "n", "D > 0", "D < 0", "p perm", "q perm",
                                                                       "p sign", "q sign", "bootstrap 95%", "passes"], rows)


def tier3_contrasts(variant: str) -> str:
    b = load(variant, "q3b_quartets")
    g = b.groupby(["benchmark", "a1", "a2"]).agg(quartets=("tier3_interaction", "size"), perm=("tier3_interaction", "sum"),
                                                sign=("tier3_sign_gate", "sum")).reset_index()
    g = g[(g["perm"] > 0) | (g["sign"] > 0)]
    rows = [[LABEL[r.benchmark], f"{r.a1} vs {r.a2}", r.quartets, r.perm, r.sign] for r in g.itertuples(index=False)]
    return "\nScaffold contrasts behind every Tier 3 quartet:\n\n" + table(["benchmark", "scaffold contrast", "quartets", "Tier 3 (perm)", "Tier 3 (sign)"], rows)


def swaps_2x2(variant: str) -> str:
    a = load(variant, "q3a_swaps")
    rows = []
    for r in a.sort_values(["benchmark", "model", "scaffold_a", "scaffold_b"]).itertuples(index=False):
        flags = "".join(x for x, f in (("a", r.rule_a_unchanged), ("b", r[a.columns.get_loc("rule_b_flip_lb_above_0.10")]), ("c", r.rule_c_flip_lb_above_rerun_ub)) if f)
        rows.append([LABEL[r.benchmark], r.model, r.scaffold_a, r.scaffold_b, r.n_shared, r.n11, r.n10, r.n01, r.n00,
                     f"{pct(r.flip_rate)} [{pct(r.flip_wilson_lo)}, {pct(r.flip_wilson_hi)}]",
                     f"{pct(r.delta)} [{pct(r.tango_lo)}, {pct(r.tango_hi)}]", num(r.p, 4), num(r.q_swaps, 4), r.verdict, flags or "–"])
    return table(["benchmark", "model", "scaffold a", "scaffold b", "n_shared", "n11", "n10", "n01", "n00",
                  "flip rate [Wilson 95%]", "Δ = b − a [Tango 95%]", "p", "q (BH over swaps)", "verdict", "rules met"], rows)


def adjacent_table(variant: str) -> str:
    a = load(variant, "q1_adjacent")
    rows = []
    for r in a.itertuples(index=False):
        rows.append([LABEL[r.benchmark], f"{r.rank_hi}–{r.rank_lo}", r.a if r.rank_a == r.rank_hi else r.b, r.b if r.rank_a == r.rank_hi else r.a,
                     r.n_shared, r.n10, r.n01, pct(r.gap, 2), num(r.p, 4), num(r.q_adjacent, 4), num(r.q_allpairs, 4),
                     f"[{pct(r.tango_lo)}, {pct(r.tango_hi)}]", "yes" if r.sep_bh_adjacent else ""])
    return table(["benchmark", "ranks", "upper", "lower", "n_shared", "n10 (upper only)", "n01 (lower only)", "gap", "p",
                  "q adjacent", "q all pairs", "Tango 95% (lower − upper)", "separable (primary)"], rows)


def results_md() -> str:
    meta = json.loads((RESULTS / "meta.json").read_text())
    oc = {v: json.loads((RESULTS / v / "q1_outcome.json").read_text()) for v in ("primary", "latest", "harbor")}
    oc["rank_k_over_n_i"] = json.loads((RESULTS / "primary" / "rank_k_over_n_i" / "q1_outcome.json").read_text())
    base = pd.read_csv(RESULTS / "rerun_baseline.csv")
    out = [f"# Results\n\nPre-registration freeze `{FREEZE_COMMIT}`; Prove `{PROVE_COMMIT}` (proofload {meta['prove']['installed_version']}); "
           f"source scaffold_eval `{SOURCE_REV}`; seed {meta['seed']}, B = {meta['B']}; written {meta['written']}.\n\n"
           f"Every number: {UNIT}. {AB_NOTE}\n"]
    out.append("\n## Same-agent rerun baseline (S1-1)\n\n" + table(
        ["benchmark", "run pairs", "systems", "discordant", "shared task pairs", "flip rate", "Wilson 95%"],
        [[LABEL.get(r.benchmark, r.benchmark), r.run_pairs, r.systems, r.discordant, r.shared, pct(r.rate), f"[{pct(r.wilson_lo)}, {pct(r.wilson_hi)}]"]
         for r in base.itertuples(index=False)]))
    rep = meta["replicates"]
    out.append(f"\nReplicated cells: {rep['replicated_cells']} of {rep['cells']}; {rep['discordant_replicated_cells']} disagree across their rollouts "
               f"(the data reconciliation's count). Run-pair view: {rep['run_pairs']} run pairs from {rep['systems_with_reruns']} systems, "
               f"{rep['run_pair_discordant']} discordant of {rep['run_pair_task_pairs']} shared task pairs.\n")
    out.append("\n### Run-id token audit of the 18 run pairs (second pass, 2026-10-19)\n\n"
               "Evidence: the two run ids with their timestamps stripped, and every HAL leaderboard entry in the EEE datastore export "
               "(run-level aggregates, 31dc7a7) whose score equals the run's accuracy on that benchmark, with its inference effort. "
               "`class` is a judgement on names and entries; the reason column says why. Built by `scripts/rerun_hal_entries.py` into "
               "`data/canonical/rerun_pairs_hal_entries.csv`.\n\n" + rerun_audit_table())
    out.append("\n### Rerun flip rate under three baselines\n\n" + baseline_variants_table())
    for v, title in (("primary", "Primary (earliest run per replicated cell)"), ("latest", "Sensitivity S1-1: latest run per replicated cell"),
                     ("harbor", "Harbor Index, pooled 82-task panel (S1-3)")):
        o = oc[v]
        out.append(f"\n## {title}\n\n### Q1 adjacent-pair separability\n\n" + q1_table(v))
        out.append(f"\nPooled: {o['sep_bh_adjacent']} of {o['n_adjacent']} adjacent pairs clear BH over adjacent pairs "
                   f"({100 * o['share_bh_adjacent']:.1f}%); {o['sep_uncorrected']} clear uncorrected p ≤ 0.05 ({100 * o['share_uncorrected']:.1f}%); "
                   f"{o['sep_bh_allpairs']} clear BH over all pairs. **Pre-registered outcome: {o['outcome']}.**\n")
        out.append(q1_framing(v))
        out.append("\nSeparable adjacent pairs with a rough execution-noise standard error on Δ, sqrt(2 r (1 − r) / n_shared) with r the rerun flip "
                   "rate (descriptive; the pair is not gated on it):\n\n" + separable_noise_table(v))
        out.append("\n### Q2 detection limits against observed adjacent gaps\n\n" + q2_table(v))
        out.append("\n### Q3a within-model scaffold swaps\n\n" + q3_table(v))
        out.append("\n### Q3b cross-scaffold model-pair verdicts\n\n" + q3b_table(v) + tier3_contrasts(v) + tier3_gate_differences(v))
        if v == "primary":
            out.append("\n### Sensitivity S1-2: Q3 with the nine alias groups merged\n\n" + q3_table("primary/alias_merged") + "\n" + q3b_table("primary/alias_merged"))
            o2 = oc["rank_k_over_n_i"]
            out.append("\n### Sensitivity D1: ranking by k / n_i instead of k / n_covered\n\n" + q1_table("primary/rank_k_over_n_i") +
                       f"\nPooled: {o2['sep_bh_adjacent']} of {o2['n_adjacent']} BH adjacent; {o2['sep_uncorrected']} uncorrected; outcome {o2['outcome']}.\n")
    out.append("\n## Harbor 13-grouping table (descriptive, S1-3)\n\n")
    g = pd.read_csv(RESULTS / "harbor" / "harbor_groupings.csv")
    gg = g.groupby(["grouping", "tasks"])[["n11", "n10", "n01", "n00"]].sum().reset_index().sort_values("grouping")
    out.append(table(["grouping", "tasks", "n11", "n10", "n01", "n00", "flips / (9 swaps × tasks)"],
                     [[r.grouping, r.tasks, r.n11, r.n10, r.n01, r.n00, f"{r.n10 + r.n01} / {9 * r.tasks}"] for r in gg.itertuples(index=False)]))
    out.append("\n## Every within-model scaffold swap (primary), full 2×2\n\n" + swaps_2x2("primary"))
    out.append("\n## Every within-model scaffold swap (Harbor), full 2×2\n\n" + swaps_2x2("harbor"))
    out.append("\n## Every adjacent pair (primary)\n\n" + adjacent_table("primary"))
    out.append("\n## Every adjacent pair (Harbor)\n\n" + adjacent_table("harbor"))
    from lbread.rank_ranges import results_section  # exploratory addition, 2026-10-20; appended, nothing above it changes
    out.append(results_section())
    return "\n".join(out)


def main() -> int:
    (RESULTS / "RESULTS.md").write_text(results_md())
    from lbread.checkmd import check_md
    (ROOT / "CHECK.md").write_text(check_md())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
