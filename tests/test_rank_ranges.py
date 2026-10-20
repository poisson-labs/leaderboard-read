"""Checks on the EXPLORATORY rank ranges (added 2026-10-20; results/rank_ranges/, figures/fig4_*).

They read results/ only, so run `make all` (or `make ranges`) first. The recomputation below is written
from the pair table alone and shares no code with lbread.rank_ranges:

  * best <= worst for every system, on every board and variant;
  * a system clearly better than every other system gets best = worst = 1;
  * every range recomputes from q1_pairs.csv (p from n10 / n01, BH from p, direction from n10 / n01) and
    the printed ranking;
  * a printed rank can leave its own range only where a separable pair's winner is printed below its loser
    (necessary, not sufficient). Whether any such case exists is reported by
    results/rank_ranges/printed_outside_range.csv and inversions.csv, not asserted;
  * the sensitivities nest: uncorrected ranges sit inside the BH ranges;
  * the figures carry no text but system names, ranks and n.
"""

from __future__ import annotations

import re
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from lbread import FIGURES, RESULTS
from lbread.rank_ranges import BOARDS, VARIANTS, rank_ranges

RR = RESULTS / "rank_ranges"
CASES = [(v, b) for v in VARIANTS for b in BOARDS]


def _src(variant: str, board: str):
    d = "harbor" if board == "harbor" else VARIANTS[variant][0]
    pairs = pd.read_csv(RESULTS / d / "q1_pairs.csv")
    rk = pd.read_csv(RESULTS / d / "q1_ranking.csv")
    return pairs[pairs["benchmark"] == board].reset_index(drop=True), rk[rk["benchmark"] == board].sort_values("rank").reset_index(drop=True)


def _bh(p: np.ndarray, q: float = 0.05) -> np.ndarray:
    """Benjamini-Hochberg adjusted p, written out: sort, p * m / rank, running minimum from the largest."""
    m = len(p)
    order = np.argsort(p, kind="stable")
    adj = np.empty(m)
    run = 1.0
    for rank_from_top, i in enumerate(order[::-1]):
        run = min(run, p[i] * m / (m - rank_from_top))
        adj[i] = run
    return adj


def _recompute(variant: str, board: str) -> dict:
    """K x K 'row i clearly better than column j' matrix in printed order, from the pair table alone."""
    pairs, rk = _src(variant, board)
    K = len(rk)
    idx = {s: i for i, s in enumerate(rk["slug"])}
    n10, n01 = pairs["n10"].to_numpy(), pairs["n01"].to_numpy()
    nd = n10 + n01
    p = np.array([1.0 if d == 0 else stats.binomtest(int(min(x, y)), int(d), 0.5).pvalue for x, y, d in zip(n10, n01, nd, strict=True)])
    assert np.allclose(p, pairs["p"].to_numpy(), atol=1e-12, rtol=0), "the pair table's p is not the exact McNemar p of its own n10 / n01"
    live = ~pairs["excluded"].to_numpy()
    if VARIANTS[variant][1] == "sep_bh_allpairs":
        sep = np.zeros(len(pairs), dtype=bool)
        sep[live] = _bh(p[live]) < 0.05
    else:
        sep = live & (p <= 0.05)
    M = np.zeros((K, K), dtype=bool)
    for a, b, s, x, y in zip(pairs["a"], pairs["b"], sep, n10, n01, strict=True):
        if not s:
            continue
        assert x != y
        w, l = (a, b) if x > y else (b, a)  # n10 = solved by a only
        M[idx[w], idx[l]] = True
    assert not (M & M.T).any()
    return {"M": M, "K": K, "rk": rk, "sep": sep, "pairs": pairs}


@pytest.fixture(scope="module", params=CASES, ids=[f"{v}-{b}" for v, b in CASES])
def case(request):
    v, b = request.param
    return v, b, pd.read_csv(RR / v / f"{b}.csv"), _recompute(v, b)


def test_best_not_above_worst(case):
    _, _, rr, _ = case
    K = int(rr["K"].iloc[0])
    assert (rr["best_rank"] <= rr["worst_rank"]).all()
    assert (rr["best_rank"] >= 1).all() and (rr["worst_rank"] <= K).all()
    assert (rr["range_width"] == rr["worst_rank"] - rr["best_rank"]).all() and (rr["range_width"] >= 0).all()
    assert rr["n_clearly_better"].add(rr["n_clearly_beaten"]).le(K - 1).all()


def test_ranges_recompute_from_the_pair_table_alone(case):
    _, _, rr, rc = case
    M, rk = rc["M"], rc["rk"]
    assert list(rr["slug"]) == list(rk["slug"]) and list(rr["printed_rank"]) == list(rk["rank"])
    assert list(rr["best_rank"]) == list(1 + M.sum(axis=0))        # column i: systems clearly better than i
    assert list(rr["worst_rank"]) == list(rc["K"] - M.sum(axis=1))  # row i: systems that i is clearly better than
    assert list(rr["n_clearly_better"]) == list(M.sum(axis=0)) and list(rr["n_clearly_beaten"]) == list(M.sum(axis=1))
    # the stored separability flags are the ones recomputed here
    flag = VARIANTS[case[0]][1]
    assert (rc["pairs"][flag].to_numpy() == rc["sep"]).all()


def test_a_system_clearly_better_than_every_other_is_rank_one_only(case):
    _, _, rr, rc = case
    top = rr[rr["n_clearly_beaten"] == rc["K"] - 1]
    assert (top["best_rank"] == 1).all() and (top["worst_rank"] == 1).all()
    bottom = rr[rr["n_clearly_better"] == rc["K"] - 1]
    assert (bottom["best_rank"] == rc["K"]).all() and (bottom["worst_rank"] == rc["K"]).all()


def test_dominance_on_a_constructed_table():
    slugs = ["a__s", "b__s", "c__s", "d__s"]
    ranking = pd.DataFrame({"rank": [1, 2, 3, 4], "slug": slugs, "model": ["a", "b", "c", "d"], "scaffold": "s", "k": 1, "n_covered": 10,
                            "pass_rate": [0.4, 0.3, 0.2, 0.1], "n_i": 10})
    wins = {("a__s", "b__s"), ("a__s", "c__s"), ("a__s", "d__s"), ("b__s", "c__s")}
    rows = []
    for i, x in enumerate(slugs):
        for y in slugs[i + 1:]:
            rows.append({"a": x, "b": y, "higher": x if (x, y) in wins else None, "sep": (x, y) in wins, "excluded": False})
    out = rank_ranges(pd.DataFrame(rows), ranking, "sep", board="t", variant="t", rule="t").set_index("slug")
    assert (out.loc["a__s", "best_rank"], out.loc["a__s", "worst_rank"]) == (1, 1)
    assert (out.loc["b__s", "best_rank"], out.loc["b__s", "worst_rank"]) == (2, 3)
    assert (out.loc["c__s", "best_rank"], out.loc["c__s", "worst_rank"]) == (3, 4)
    assert (out.loc["d__s", "best_rank"], out.loc["d__s", "worst_rank"]) == (2, 4)
    assert out["printed_in_range"].all()


def test_printed_rank_outside_range_is_flagged_on_a_constructed_table():
    """The real data has no such case, so build one: A is printed first, but B and C (printed below it) are both clearly better than it."""
    from lbread.rank_ranges import inversions
    slugs = ["a__s", "b__s", "c__s"]
    ranking = pd.DataFrame({"rank": [1, 2, 3], "slug": slugs, "model": ["a", "b", "c"], "scaffold": "s", "k": 1, "n_covered": [10, 10, 10],
                            "pass_rate": [0.5, 0.4, 0.3], "n_i": 10})
    pairs = pd.DataFrame([
        {"a": "a__s", "b": "b__s", "higher": "b__s", "sep": True, "excluded": False, "n10": 0, "n01": 8, "n11": 1, "n00": 1, "n_shared": 10, "p": 0.0078, "q_allpairs": 0.02},
        {"a": "a__s", "b": "c__s", "higher": "c__s", "sep": True, "excluded": False, "n10": 0, "n01": 9, "n11": 1, "n00": 0, "n_shared": 10, "p": 0.0039, "q_allpairs": 0.01},
        {"a": "b__s", "b": "c__s", "higher": None, "sep": False, "excluded": False, "n10": 2, "n01": 2, "n11": 3, "n00": 3, "n_shared": 10, "p": 1.0, "q_allpairs": 1.0},
    ])
    out = rank_ranges(pairs, ranking, "sep", board="t", variant="t", rule="t").set_index("slug")
    assert (out.loc["a__s", "best_rank"], out.loc["a__s", "worst_rank"], bool(out.loc["a__s", "printed_in_range"])) == (3, 3, False)
    # B is clearly better than A only: range 1 to 2, printed 2, inside. C likewise beats A only, so its worst rank is 2 and its printed 3 is outside.
    assert (out.loc["b__s", "best_rank"], out.loc["b__s", "worst_rank"], bool(out.loc["b__s", "printed_in_range"])) == (1, 2, True)
    assert (out.loc["c__s", "best_rank"], out.loc["c__s", "worst_rank"], bool(out.loc["c__s", "printed_in_range"])) == (1, 2, False)
    inv = inversions(pairs, ranking, "sep", board="t", variant="t")
    assert sorted(zip(inv["winner"], inv["loser"])) == [("b__s", "a__s"), ("c__s", "a__s")]


def test_printed_rank_outside_range_needs_a_winner_printed_below_its_loser(case):
    """printed < best needs more clearly-better systems than systems printed above, so one of them is printed below;
    printed > worst needs more clearly-beaten systems than systems printed below, so one is printed above."""
    v, b, rr, rc = case
    M, K = rc["M"], rc["K"]
    printed = np.arange(1, K + 1)
    best, worst = 1 + M.sum(axis=0), K - M.sum(axis=1)
    outside = (printed < best) | (printed > worst)
    assert list(~rr["printed_in_range"]) == list(outside)
    inv_pairs = M & np.tril(np.ones((K, K), dtype=bool), -1)  # M[w, l] with the winner printed below the loser
    low = printed < best    # needs an inverted pair in which this system is the loser
    high = printed > worst  # needs an inverted pair in which this system is the winner
    assert (~low | inv_pairs.any(axis=0)).all() and (~high | inv_pairs.any(axis=1)).all()
    listed = pd.read_csv(RR / "printed_outside_range.csv")
    listed = listed[(listed["variant"] == v) & (listed["benchmark"] == b)]
    assert set(listed["slug"]) == set(rr.loc[outside, "slug"])
    inv = pd.read_csv(RR / "inversions.csv")
    inv = inv[(inv["variant"] == v) & (inv["benchmark"] == b)]
    assert len(inv) == int(inv_pairs.sum())  # inversions.csv lists every such pair, with or without a range leaving its printed rank


def test_summary_recomputes_from_the_board_tables():
    s = pd.read_csv(RR / "summary.csv")
    assert len(s) == len(CASES)
    for r in s.itertuples(index=False):
        rr = pd.read_csv(RR / r.variant / f"{r.benchmark}.csv")
        w = rr["worst_rank"] - rr["best_rank"]
        assert r.K == len(rr)
        assert r.median_width == float(np.median(w)) and r.max_width == w.max()
        assert r.single_rank_systems == int((w == 0).sum())
        assert r.covers_top_systems == int((rr["best_rank"] == 1).sum())
        assert r.share_covers_top == pytest.approx((rr["best_rank"] == 1).sum() / len(rr), rel=1e-12)  # the CSV round trip may drop the last digit
        assert r.outside_range_systems == int((~rr["printed_in_range"]).sum())


@pytest.mark.parametrize("board", BOARDS)
def test_uncorrected_ranges_sit_inside_the_bh_ranges(board):
    bh = pd.read_csv(RR / "primary" / f"{board}.csv").set_index("slug")
    un = pd.read_csv(RR / "uncorrected" / f"{board}.csv").set_index("slug")
    assert (un["printed_rank"] == bh["printed_rank"]).all()  # same ranking
    assert (un["best_rank"] >= bh["best_rank"]).all() and (un["worst_rank"] <= bh["worst_rank"]).all()


def test_harbor_has_one_table_for_all_variants():
    h = {v: pd.read_csv(RR / v / "harbor.csv") for v in ("primary", "latest")}
    cols = [c for c in h["primary"].columns if c not in ("variant",)]
    pd.testing.assert_frame_equal(h["primary"][cols], h["latest"][cols])


def test_every_csv_is_labelled_exploratory():
    for v, b in CASES:
        assert (pd.read_csv(RR / v / f"{b}.csv")["status"] == "exploratory (not pre-registered)").all()
    for f in ("summary", "printed_outside_range", "inversions"):
        d = pd.read_csv(RR / f"{f}.csv")
        assert (d["status"] == "exploratory (not pre-registered)").all()


@pytest.mark.parametrize("board", BOARDS)
def test_figure_text_is_names_ranks_and_n_only(board):
    rr = pd.read_csv(RR / "primary" / f"{board}.csv")
    assert (FIGURES / f"fig4_rank_ranges_{board}.png").stat().st_size > 0
    root = ET.parse(FIGURES / f"fig4_rank_ranges_{board}.svg").getroot()
    ns = "{http://www.w3.org/2000/svg}"
    texts = ["".join(t.itertext()).strip() for t in root.iter(f"{ns}text")]
    allowed = {f"{r}  {s}" for r, s in zip(rr["printed_rank"], rr["slug"], strict=True)}
    allowed |= {re.sub(r"\s+", " ", a) for a in allowed}
    n = int(rr["n_i"].iloc[0])
    for t in texts:
        t2 = re.sub(r"\s+", " ", t)
        assert t2 in allowed or re.fullmatch(r"\d+", t2) or t2 == f"n = {n}", f"unexpected text on the {board} figure: {t!r}"
    assert f"n = {n}" in [re.sub(r"\s+", " ", t) for t in texts]
