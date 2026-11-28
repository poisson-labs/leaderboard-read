"""Rank ranges: an EXPLORATORY re-display of the pre-registered all-pairs tests (added 2026-10-20).

Not pre-registered, not a new test: every input is a column of results/<variant>/q1_pairs.csv or
q1_ranking.csv, written by the pre-registered read. Nothing here feeds back into any existing table.

Definition (chosen 2026-10-20, after the pre-registered results). For one board with K systems, the printed
ranking is the read's own (pass rate over the tasks a system has an outcome for, exact ties
alphabetical by slug). System X is *clearly better* than system Y when the pair (X, Y) is separable
under the board's all-pairs family and X is the higher of the two on their shared tasks
(`higher`, the sign of n01 - n10). Then, for each system:

    best rank  = 1 + (number of systems clearly better than it)
    worst rank = K - (number of systems it is clearly better than)
    range width = worst - best           (0 = the range is a single rank)

Primary: "separable" = BH q < 0.05 over all K(K-1)/2 pairs (`sep_bh_allpairs`, the read's family and
cutoff, Prove's strict q < 0.05). Sensitivities: the latest run per replicated cell in place of the
earliest; uncorrected exact McNemar p <= 0.05 (`sep_uncorrected`) in place of BH.

Pairs excluded from the read's headline counts (n_shared < 0.90 n_i, spec 5.1) carry no q and
count as "not clearly better" in either direction, as everywhere else in the read.
"""

from __future__ import annotations

import pandas as pd

from lbread import BENCHMARKS, HARBOR, RESULTS

OUT = RESULTS / "rank_ranges"
STATUS = "exploratory (not pre-registered)"
LABEL = {b: l for b, (l, _) in BENCHMARKS.items()}
LABEL[HARBOR] = "Harbor Index (pooled 82-task panel)"

# variant -> (results dir of the nine HAL boards, separability column, rule wording)
VARIANTS: dict[str, tuple[str, str, str]] = {
    "primary": ("primary", "sep_bh_allpairs", "BH q < 0.05 over all pairs"),
    "latest": ("latest", "sep_bh_allpairs", "BH q < 0.05 over all pairs"),
    "uncorrected": ("primary", "sep_uncorrected", "exact McNemar p <= 0.05, uncorrected"),
}
BOARDS = [*BENCHMARKS, HARBOR]  # the nine HAL boards in Table 2 order, then Harbor

COLUMNS = ["status", "benchmark", "variant", "rule", "K", "n_i", "printed_rank", "slug", "model", "scaffold", "k",
           "n_covered", "pass_rate", "n_clearly_better", "n_clearly_beaten", "best_rank", "worst_rank",
           "range_width", "covers_top_rank", "printed_in_range"]


def source_dir(variant: str, board: str) -> str:
    """Where a board's tables live: Harbor has one variant (no replicated cells) for all three."""
    return "harbor" if board == HARBOR else VARIANTS[variant][0]


def load_board(variant: str, board: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(pair table, printed ranking) of one board in one variant, straight from results/."""
    d = RESULTS / source_dir(variant, board)
    pairs = pd.read_csv(d / "q1_pairs.csv")
    ranking = pd.read_csv(d / "q1_ranking.csv")
    return pairs[pairs["benchmark"] == board].reset_index(drop=True), ranking[ranking["benchmark"] == board].reset_index(drop=True)


def clearly_better(pairs: pd.DataFrame, flag: str) -> pd.DataFrame:
    """The separable pairs (flag true), each with `winner` (the higher system on the shared tasks) and `loser`."""
    if pairs[flag].dtype != bool or pairs["excluded"].dtype != bool:
        raise RuntimeError(f"{flag} / excluded did not load as booleans")
    sep = pairs[pairs[flag]].copy()
    if sep["higher"].isna().any():
        raise RuntimeError("a separable pair has a zero shared-task difference")
    sep["winner"] = sep["higher"].astype(str)
    if not ((sep["a"] == sep["winner"]) | (sep["b"] == sep["winner"])).all():
        raise RuntimeError("`higher` names a system outside its own pair")
    sep["loser"] = sep["b"].where(sep["a"] == sep["winner"], sep["a"])
    return sep.reset_index(drop=True)


def rank_ranges(pairs: pd.DataFrame, ranking: pd.DataFrame, flag: str, *, board: str, variant: str, rule: str) -> pd.DataFrame:
    """The table behind one board's rank-range figure, ordered by printed rank."""
    K = len(ranking)
    w = clearly_better(pairs, flag)
    beaten = w["winner"].value_counts()   # times a system is the winner = systems it is clearly better than
    better = w["loser"].value_counts()    # times a system is the loser  = systems clearly better than it
    df = ranking.sort_values("rank").reset_index(drop=True)
    out = pd.DataFrame({
        "status": STATUS, "benchmark": board, "variant": variant, "rule": rule, "K": K, "n_i": df["n_i"],
        "printed_rank": df["rank"], "slug": df["slug"], "model": df["model"], "scaffold": df["scaffold"],
        "k": df["k"], "n_covered": df["n_covered"], "pass_rate": df["pass_rate"],
        "n_clearly_better": df["slug"].map(better).fillna(0).astype(int),
        "n_clearly_beaten": df["slug"].map(beaten).fillna(0).astype(int),
    })
    out["best_rank"] = 1 + out["n_clearly_better"]
    out["worst_rank"] = K - out["n_clearly_beaten"]
    out["range_width"] = out["worst_rank"] - out["best_rank"]
    out["covers_top_rank"] = out["best_rank"] == 1
    out["printed_in_range"] = (out["best_rank"] <= out["printed_rank"]) & (out["printed_rank"] <= out["worst_rank"])
    if (out["best_rank"] > out["worst_rank"]).any():
        raise RuntimeError(f"{variant}/{board}: best rank above worst rank")
    return out[COLUMNS]


def inversions(pairs: pd.DataFrame, ranking: pd.DataFrame, flag: str, *, board: str, variant: str) -> pd.DataFrame:
    """Separable pairs whose winner is printed BELOW its loser. One of these is necessary (not sufficient) for a
    printed rank to leave its own range: printed < best needs more clearly-better systems than systems printed
    above, so one is printed below. The printed ranking uses each system's pass rate over its own covered tasks;
    the test uses the shared tasks alone."""
    pos = dict(zip(ranking["slug"], ranking["rank"], strict=True))
    n_cov = dict(zip(ranking["slug"], ranking["n_covered"], strict=True))
    rate = dict(zip(ranking["slug"], ranking["pass_rate"], strict=True))
    w = clearly_better(pairs, flag)
    rows = []
    for _, r in w.iterrows():
        if pos[r["winner"]] <= pos[r["loser"]]:
            continue
        win_is_a = r["winner"] == r["a"]
        w_only, l_only = (r["n10"], r["n01"]) if win_is_a else (r["n01"], r["n10"])
        rows.append({"status": STATUS, "benchmark": board, "variant": variant, "winner": r["winner"], "loser": r["loser"],
                     "winner_printed_rank": pos[r["winner"]], "loser_printed_rank": pos[r["loser"]],
                     "winner_n_covered": n_cov[r["winner"]], "loser_n_covered": n_cov[r["loser"]],
                     "winner_pass_rate_covered": rate[r["winner"]], "loser_pass_rate_covered": rate[r["loser"]],
                     "n_shared": r["n_shared"], "winner_only": int(w_only), "loser_only": int(l_only),
                     "winner_rate_shared": (r["n11"] + w_only) / r["n_shared"], "loser_rate_shared": (r["n11"] + l_only) / r["n_shared"],
                     "p": r["p"], "q_allpairs": r["q_allpairs"]})
    return pd.DataFrame(rows, columns=INVERSION_COLUMNS)


INVERSION_COLUMNS = ["status", "benchmark", "variant", "winner", "loser", "winner_printed_rank", "loser_printed_rank",
                     "winner_n_covered", "loser_n_covered", "winner_pass_rate_covered", "loser_pass_rate_covered",
                     "n_shared", "winner_only", "loser_only", "winner_rate_shared", "loser_rate_shared", "p", "q_allpairs"]


def summarize(rr: pd.DataFrame, pairs: pd.DataFrame, flag: str) -> dict:
    return {"status": STATUS, "variant": rr["variant"].iloc[0], "rule": rr["rule"].iloc[0], "benchmark": rr["benchmark"].iloc[0],
            "label": LABEL[rr["benchmark"].iloc[0]], "n_i": int(rr["n_i"].iloc[0]), "K": int(rr["K"].iloc[0]),
            "n_pairs": int(len(pairs)), "n_pairs_excluded": int(pairs["excluded"].sum()),
            "n_separable_pairs": int(pairs[flag].sum()),
            "median_width": float(rr["range_width"].median()), "max_width": int(rr["range_width"].max()),
            "single_rank_systems": int((rr["range_width"] == 0).sum()),
            "covers_top_systems": int(rr["covers_top_rank"].sum()), "share_covers_top": float(rr["covers_top_rank"].mean()),
            "outside_range_systems": int((~rr["printed_in_range"]).sum())}


def build() -> dict[str, dict[str, pd.DataFrame]]:
    """Every variant x board: the rank-range table, written to results/rank_ranges/<variant>/<board>.csv,
    plus the summary, the printed-outside-range list and the inversion pairs behind it."""
    tables: dict[str, dict[str, pd.DataFrame]] = {}
    summaries, outside, invs = [], [], []
    for variant, (_, flag, rule) in VARIANTS.items():
        tables[variant] = {}
        for board in BOARDS:
            pairs, ranking = load_board(variant, board)
            rr = rank_ranges(pairs, ranking, flag, board=board, variant=variant, rule=rule)
            tables[variant][board] = rr
            (OUT / variant).mkdir(parents=True, exist_ok=True)
            rr.to_csv(OUT / variant / f"{board}.csv", index=False)
            summaries.append(summarize(rr, pairs, flag))
            outside.append(rr[~rr["printed_in_range"]])
            invs.append(inversions(pairs, ranking, flag, board=board, variant=variant))
    pd.DataFrame(summaries).to_csv(OUT / "summary.csv", index=False)
    pd.concat(outside, ignore_index=True).to_csv(OUT / "printed_outside_range.csv", index=False)
    pd.concat(invs, ignore_index=True).to_csv(OUT / "inversions.csv", index=False)
    return tables


def _table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def _num(x: float) -> str:
    return f"{x:g}"


def summary_table(variant: str) -> str:
    s = pd.read_csv(OUT / "summary.csv")
    s = s[s["variant"] == variant]
    rows = [[r.label, r.n_i, r.K, r.n_separable_pairs, _num(r.median_width), r.max_width, f"{r.single_rank_systems} of {r.K}",
             f"{r.covers_top_systems} of {r.K} ({100 * r.share_covers_top:.1f}%)", r.outside_range_systems] for r in s.itertuples(index=False)]
    return _table(["board", "n_i", "K", "separable pairs", "median width", "max width", "single-rank ranges", "ranges covering rank 1",
                   "printed rank outside own range"], rows)


def board_table(board: str, variant: str = "primary") -> str:
    """Every system of one board: printed rank, counts, best, worst, width; the other two variants' ranges beside."""
    rr = {v: pd.read_csv(OUT / v / f"{board}.csv") for v in VARIANTS}
    base = rr[variant]
    other = {v: rr[v].set_index("slug") for v in VARIANTS if v != variant}
    rows = []
    for r in base.itertuples(index=False):
        extra = []
        for v in other:
            o = other[v].loc[r.slug]
            extra.append(f"{o.best_rank}–{o.worst_rank} (printed {o.printed_rank})")
        rows.append([r.printed_rank, f"`{r.slug}`", f"{r.k} / {r.n_covered}", f"{100 * r.pass_rate:.1f}%", r.n_clearly_better, r.n_clearly_beaten,
                     r.best_rank, r.worst_rank, r.range_width, *extra])
    return _table(["printed rank", "system", "solved / covered", "pass rate", "clearly better than it", "it is clearly better than",
                   "best", "worst", "width", *[f"{v}: best–worst" for v in other]], rows)


def outside_text() -> str:
    """Every (variant, system) whose printed rank is outside its own range, and the separable pairs that explain it.
    A printed rank can only leave its range where a winner is printed below its loser (the printed ranking uses each
    system's pass rate over the tasks it has an outcome for; the test uses only the tasks both systems cover)."""
    o = pd.read_csv(OUT / "printed_outside_range.csv")
    inv = pd.read_csv(OUT / "inversions.csv")
    if len(o) == 0:
        return (f"No system's printed rank falls outside its own range, in any variant on any board. The separable pairs whose winner is "
                f"printed below its loser (printed order against paired order) number {len(inv)} in all "
                f"({', '.join(f'{v}: {int((inv.variant == v).sum())}' for v in VARIANTS)}); none moves a printed rank out of its range.\n")
    rows = [[r.variant, LABEL[r.benchmark], r.printed_rank, f"`{r.slug}`", f"{r.best_rank}–{r.worst_rank}", f"{r.k} / {r.n_covered}"]
            for r in o.itertuples(index=False)]
    text = (f"{len(o)} (system, variant) cases have a printed rank outside their own range:\n\n"
            + _table(["variant", "board", "printed rank", "system", "best–worst", "solved / covered"], rows))
    rows = []
    for r in o.itertuples(index=False):
        low = r.printed_rank < r.best_rank
        sub = inv[(inv.variant == r.variant) & (inv.benchmark == r.benchmark) & ((inv.loser == r.slug) if low else (inv.winner == r.slug))]
        for q in sub.itertuples(index=False):
            rows.append([r.variant, LABEL[r.benchmark], f"`{r.slug}` ({r.printed_rank})", "below its best" if low else "below its worst",
                         f"`{q.winner}` ({q.winner_printed_rank})", f"`{q.loser}` ({q.loser_printed_rank})",
                         f"{q.winner_n_covered} / {q.loser_n_covered}", q.n_shared, f"{q.winner_only} / {q.loser_only}",
                         f"{100 * q.winner_pass_rate_covered:.1f}% / {100 * q.loser_pass_rate_covered:.1f}%",
                         f"{100 * q.winner_rate_shared:.1f}% / {100 * q.loser_rate_shared:.1f}%", f"{q.p:.4g}", f"{q.q_allpairs:.4g}"])
    return text + ("\nThe separable pairs behind each case, a winner printed below its loser:\n\n"
                   + _table(["variant", "board", "system (printed rank)", "printed rank is", "winner (printed rank)", "loser (printed rank)",
                             "covered tasks, winner / loser", "shared tasks", "solved by only winner / only loser",
                             "pass rate on own covered tasks, winner / loser", "pass rate on shared tasks, winner / loser", "p", "q (all pairs)"], rows))


DEFINITION = (
    "**Exploratory. Not pre-registered.** This is a new view of the pre-registered all-pairs tests, not a new result: no test is rerun, "
    "no existing verdict, table or figure changes (DEVIATIONS.md E1 to E7). For each board, the printed ranking is the read's own "
    "(pass rate over the tasks a system has an outcome for, exact ties alphabetical by slug). System X is *clearly better* than Y when the "
    "pair is separable in the board's all-pairs family and X is the higher of the two on their shared tasks. Then for each system: "
    "best rank = 1 + the number of systems clearly better than it; worst rank = K − the number of systems it is clearly better than; "
    "width = worst − best (0 means the range is a single rank). Primary: separable = BH q < 0.05 over all K(K−1)/2 pairs, earliest run per "
    "replicated cell. Sensitivities: the latest run per replicated cell; uncorrected exact McNemar p ≤ 0.05 in place of BH (the loosest "
    "reading, so its ranges are the narrowest, not a better one: about one in twenty pairs of equally good systems would clear it "
    "by chance).")


def results_section() -> str:
    """The section appended to results/RESULTS.md."""
    out = ["\n## Rank ranges (exploratory, not pre-registered)\n\n" + DEFINITION + "\n"]
    for v, title in (("primary", "Primary: BH over all pairs, earliest run per replicated cell"),
                     ("latest", "Sensitivity: BH over all pairs, latest run per replicated cell"),
                     ("uncorrected", "Sensitivity: uncorrected exact McNemar p ≤ 0.05, earliest run per replicated cell")):
        out.append(f"\n### {title}\n\n" + summary_table(v))
    out.append("\nHarbor Index has no replicated cells, so its latest-run table is its primary table.\n")
    out.append("\n### Printed rank outside its own range\n\n" + outside_text())
    out.append("\n### SWE-bench Verified Mini, every system (primary, with the sensitivities beside)\n\n" + board_table("swebench_verified_mini"))
    out.append("\nOne CSV per board and variant: `results/rank_ranges/<variant>/<board>.csv`; summary `results/rank_ranges/summary.csv`; "
               "figures `figures/fig4_rank_ranges_<board>.svg` and `.png`.\n")
    return "".join(out)


def check_section() -> str:
    """The section appended to CHECK.md: definition, formula, inputs, and every new headline number."""
    s = pd.read_csv(OUT / "summary.csv")
    out = ["\n## 6. Rank ranges (exploratory, not pre-registered; added 2026-10-20)\n\n" + DEFINITION + "\n\n"
           "**Inputs.** `results/<variant>/q1_pairs.csv` (one row per unordered pair of systems on the board: `a`, `b` with `a` the slug that sorts "
           "first, `n_shared`, `n10` = solved by `a` only, `n01` = solved by `b` only, `n11`, `n00`, `p` = exact McNemar p, `q_allpairs`, "
           "`sep_bh_allpairs`, `sep_uncorrected`, `excluded`, `higher`) and `results/<variant>/q1_ranking.csv` (`rank`, `slug`, `pass_rate`). "
           "Variants: `primary` and `latest` (HAL, earliest / latest run per replicated cell) and `harbor` (one table for all three, no replicated cells). "
           "Nothing else is read, so a checker needs only §0 (to rebuild the pair table) and the formulas below.\n\n"
           "**Formulas, per board and variant, K = number of systems.**\n\n"
           "1. Separable(a, b) = BH-adjusted q < 0.05 over all K(K−1)/2 exact McNemar p-values of the board (§0; pairs with n_shared < 0.9 n_i get no q "
           "and are never separable), or, in the `uncorrected` sensitivity, p ≤ 0.05 (same exclusion).\n"
           "2. Direction: `a` is the higher system if n10 > n01, `b` if n01 > n10. A separable pair always has n10 ≠ n01 (an exact McNemar p of 1 "
           "needs n10 = n01).\n"
           "3. clearly_better(X, Y) = Separable(X, Y) and X is the higher system.\n"
           "4. best(X) = 1 + #{Y : clearly_better(Y, X)}; worst(X) = K − #{Y : clearly_better(X, Y)}; width(X) = worst(X) − best(X). "
           "Since each pair has one direction at most, #better + #beaten ≤ K − 1, hence best ≤ worst always.\n"
           "5. Printed rank = `rank` in `q1_ranking.csv` of the same variant (the `uncorrected` sensitivity uses the primary ranking). A system's printed "
           "rank is outside its range iff best > printed or printed > worst.\n"
           "6. Summary columns: median and maximum of width over the K systems; single-rank = #{width = 0}; covers rank 1 = #{best = 1}, "
           "share = that / K.\n\n"]
    for v in VARIANTS:
        sv = s[s["variant"] == v]
        out.append(f"### 6{'abc'[list(VARIANTS).index(v)]}. Summary ({v}: {VARIANTS[v][2]})\n\n" + _t(
            ["board", "K", "separable pairs", "excluded pairs", "median width", "max width", "single-rank", "covers rank 1", "share covers rank 1", "printed outside range"],
            [[r.benchmark, r.K, r.n_separable_pairs, r.n_pairs_excluded, _num(r.median_width), r.max_width, r.single_rank_systems, r.covers_top_systems,
              f"{r.share_covers_top:.6f}", r.outside_range_systems] for r in sv.itertuples(index=False)]) + "\n")
    out.append("### 6d. Every system's counts, all three variants\n\nPer system: `better` = #{Y : clearly_better(Y, X)}, `beaten` = #{Y : clearly_better(X, Y)}, "
               "from the formulas above on that board's `q1_pairs.csv`; every number in 6a to 6c is a count, median or maximum over these rows. "
               "Printed rank is the variant's own ranking (the `uncorrected` rows use the primary ranking).\n\n")
    rows = []
    for v in VARIANTS:
        for b in BOARDS:
            r_ = pd.read_csv(OUT / v / f"{b}.csv")
            rows += [[v, b, r.printed_rank, r.slug, r.n_clearly_better, r.n_clearly_beaten, r.best_rank, r.worst_rank, r.range_width] for r in r_.itertuples(index=False)]
    out.append(_t(["variant", "board", "printed rank", "system", "better", "beaten", "best", "worst", "width"], rows))
    pairs, ranking = load_board("primary", "swebench_verified_mini")
    w = clearly_better(pairs, "sep_bh_allpairs")
    out.append(f"\n### 6e. SWE-bench Verified Mini: every separable pair (primary), so the counts in 6d can be checked by hand\n\n"
               f"`winner` is the higher system on the shared tasks; p is the exact McNemar p of the pair; q is BH over the board's {len(pairs)} pairs "
               f"(K = {len(ranking)}). {len(w)} pairs are separable.\n\n")
    rows = []
    for _, r in w.iterrows():
        win_a = r["winner"] == r["a"]
        rows.append([r["winner"], r["loser"], r["n_shared"], int(r["n10"] if win_a else r["n01"]), int(r["n01"] if win_a else r["n10"]),
                     f"{r['p']:.6g}", f"{r['q_allpairs']:.6g}"])
    out.append(_t(["winner", "loser", "n_shared", "winner only", "loser only", "p", "q"], rows))
    out.append("\n### 6f. Printed rank outside its own range\n\n" + outside_text())
    return "".join(out)


def _t(headers: list[str], rows: list[list]) -> str:
    return _table(headers, rows)


def main() -> int:
    build()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
