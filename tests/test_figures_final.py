"""Checks on the four final post figures (added 2026-10-21; figures/final/, lbread.figures_final).

They read figures/final/figures_final.json and results/ only, so run `make figures-final` first:

  * every string on a figure is a name, count, n, K, rate, axis unit or a quantity's name as the
    results tables print it (the house rule: no headline, no sentence);
  * the counts printed on Figures 1 and 4 equal the results tables (3 of 278 adjacent pairs; 122 swaps,
    42 under (a)+(b), 22 under (a)+(b)+(c); Harbor 0 of 17 and 9 / 4 / 0);
  * Figure 3 names every SWE-bench Verified Mini system once, with its printed rank;
  * the SVGs carry no live text (outlines only), no date, and each file listed exists;
  * at the size the paper sets them, Figures 3 and 4 print their smallest type at 7.5 pt or more.
"""

from __future__ import annotations

import json
import re

import pandas as pd
import pytest

from lbread import BENCHMARKS, FIGURES, HARBOR_LABEL, RESULTS

FINAL = FIGURES / "final"
META = json.loads((FINAL / "figures_final.json").read_text())
FIGS = {f["number"]: f for f in META["figures"]}
BENCH = ({l for b, (l, _) in BENCHMARKS.items() if b != "taubench_airline"}
         | {"\u03c4-bench Airline", HARBOR_LABEL})  # τ as the post writes it (2026-10-21)
QUANTITY_NAMES = {"6/n", "paired MDE", "paired MDE n/a", "swaps", "(a)+(b)", "(a)+(b)+(c)", "HAL"}
AXIS_UNITS = {"percentage points", "rank", "flip rate, % of shared tasks"}
NUMERIC = [re.compile(p) for p in (r"\d+", r"\d+ / \d+    n = \d+", r"n = \d+", r"n = \d+    K = \d+")]


def _allowed(s: str, slugs: set[str]) -> bool:
    if s in BENCH or s in QUANTITY_NAMES or s in AXIS_UNITS:
        return True
    if any(p.fullmatch(s) for p in NUMERIC):
        return True
    m = re.fullmatch(r"(\d+)  (\S+)", s)
    return bool(m) and m.group(2) in slugs


def test_four_figures_in_post_order():
    assert sorted(FIGS) == [1, 2, 3, 4]
    for f in FIGS.values():
        for name in f["files"]:
            assert (FINAL / name).stat().st_size > 0


@pytest.mark.parametrize("number", [1, 2, 3, 4])
def test_only_data_text(number):
    rr = pd.read_csv(RESULTS / "rank_ranges" / "primary" / "swebench_verified_mini.csv")
    bad = [s for s in FIGS[number]["strings"] if not _allowed(s, set(rr["slug"]))]
    assert bad == []


@pytest.mark.parametrize("number", [1, 2, 3, 4])
def test_svg_outlines_no_date(number):
    svg = (FINAL / f"{FIGS[number]['name']}.svg").read_text()
    assert "<text" not in svg and "<dc:date>" not in svg


def test_fig1_counts_match_q1():
    s = FIGS[1]["strings"]
    counts = [tuple(map(int, re.match(r"(\d+) / (\d+)", x).groups())) for x in s if re.fullmatch(r"\d+ / \d+    n = \d+", x)]
    q1 = pd.read_csv(RESULTS / "primary" / "q1_summary.csv")
    hb = pd.read_csv(RESULTS / "harbor" / "q1_summary.csv")
    want = list(zip(q1["sep_bh_adjacent"], q1["n_adjacent_live"], strict=True)) + list(
        zip(hb["sep_bh_adjacent"], hb["n_adjacent_live"], strict=True))
    assert counts == want
    assert sum(k for k, _ in counts[:9]) == 3 and sum(n for _, n in counts[:9]) == 278
    assert counts[9] == (0, 17)


def test_fig4_totals_42_and_22():
    s = FIGS[4]["strings"]
    i = s.index("HAL")
    assert s[i + 1:i + 4] == ["122", "42", "22"]
    sw = pd.read_csv(RESULTS / "primary" / "q3a_swaps.csv")
    assert (len(sw), int(sw["compensating_ab"].sum()), int(sw["compensating_abc"].sum())) == (122, 42, 22)
    j = s.index(HARBOR_LABEL)
    assert s[j + 1:j + 4] == ["9", "4", "0"]


def test_fig3_every_system_once():
    rr = pd.read_csv(RESULTS / "rank_ranges" / "primary" / "swebench_verified_mini.csv")
    labels = [x for x in FIGS[3]["strings"] if re.fullmatch(r"\d+  \S+", x)]
    assert labels == [f"{r}  {s}" for r, s in zip(rr["printed_rank"], rr["slug"], strict=True)]
    assert "exploratory" in FIGS[3]["title"]


def test_fig3_fig4_print_at_least_7_5_pt():
    from lbread.paper import FIG_DISPLAY, MIN_PRINT_PT, figure_print_sizes
    sizes = figure_print_sizes()
    assert set(MIN_PRINT_PT) == {3, 4} and set(FIG_DISPLAY) == {1, 2, 3, 4}
    for n, floor in MIN_PRINT_PT.items():
        assert sizes[n] >= floor, (n, sizes[n])


def test_tau_label_matches_the_post():
    for n in (1, 2, 4):
        assert "\u03c4-bench Airline" in FIGS[n]["strings"] and "tau-bench Airline" not in FIGS[n]["strings"]
