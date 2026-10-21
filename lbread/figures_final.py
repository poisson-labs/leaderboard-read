"""The four post figures, final (added 2026-10-21 for publication), built from results/ only.

Post order: 1 adjacent separability, 2 resolution, 3 rank ranges on SWE-bench Verified Mini
(exploratory), 4 scaffold-swap churn against the rerun baseline. The draft figures in figures/
are left as they are; these go to figures/final/.

House rule: no headline or sentence on a figure. Every string drawn is a benchmark or system
name, a count, an n or K, a rate, an axis unit, or a quantity's name as the results tables
print it (`6/n`, `paired MDE`, `(a)+(b)`). The strings are written to figures_final.json and
checked by tests/test_figures_final.py. One ink and neutral greys on white; no hue.

Each figure is laid out on a canvas measured in points (x right, y down) at a fixed width of
5 in, so the 8 pt type reads at about 8 px when the figure is shown 360 px wide on a phone.
SVG text is converted to outlines so the figure renders the same in any browser and in print.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402
from matplotlib.text import Text  # noqa: E402
import pandas as pd  # noqa: E402

from lbread import BENCHMARKS, FIGURES, HARBOR, HARBOR_LABEL, RESULTS  # noqa: E402

OUT = FIGURES / "final"
W_IN = 5.0  # figure width, inches
W = W_IN * 72  # canvas width, points
MARGIN = 6.0
WEB_PX = 1440  # web PNG width in pixels (2x a 720 px column)
PRINT_DPI = 600

# Site tokens (Design System G): ink, muted, faint; two neutral greys for fills.
INK, MUTED, FAINT = "#141414", "#6A6A70", "#9A9AA0"
EMPTY, BAND, GRID = "#DEDEE1", "#EBEBED", "#E4E4E6"

SANS, MONO = "DejaVu Sans", "DejaVu Sans Mono"  # ship with matplotlib, so the build is the same on any machine
plt.rcParams.update({"svg.fonttype": "path", "svg.hashsalt": "figures-final", "font.family": SANS,
                     "pdf.fonttype": 42, "path.simplify": False})

LABELS = {b: l for b, (l, _) in BENCHMARKS.items()}
LABELS[HARBOR] = HARBOR_LABEL
ROWS = [(b, "primary") for b in BENCHMARKS] + [(HARBOR, "harbor")]

NAMES = {
    1: "fig1_adjacent_separability",
    2: "fig2_resolution",
    3: "fig3_rank_ranges_swebench_verified_mini",
    4: "fig4_scaffold_churn",
}


class Canvas:
    """One axes over the whole figure, in points, y downwards."""

    def __init__(self, height: float):
        self.h = height
        self.fig = plt.figure(figsize=(W_IN, height / 72))
        self.ax = self.fig.add_axes((0, 0, 1, 1))
        self.ax.set_xlim(0, W)
        self.ax.set_ylim(height, 0)
        self.ax.axis("off")

    def text(self, x, y, s, size=8.0, color=INK, ha="left", va="baseline", mono=False, weight="normal"):
        self.ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, family=MONO if mono else SANS,
                     fontweight=weight)

    def rect(self, x, y, w, h, color, hatch=None, edge=None, lw=0.0, z=1):
        self.ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=edge or "none", hatch=hatch,
                                    linewidth=lw, zorder=z))

    def line(self, x0, y0, x1, y1, color=INK, lw=0.6, z=2, dash=None):
        self.ax.plot([x0, x1], [y0, y1], color=color, lw=lw, zorder=z, solid_capstyle="butt",
                     linestyle=(0, dash) if dash else "-")

    def dot(self, x, y, r, face=INK, edge=None, lw=0.0, z=3):
        self.ax.add_patch(Circle((x, y), r, facecolor=face, edgecolor=edge or "none", linewidth=lw, zorder=z))

    def strings(self) -> list[str]:
        return [t.get_text() for t in self.fig.findobj(Text) if t.get_visible() and t.get_text()]


def _save(c: Canvas, number: int, title: str) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    name = NAMES[number]
    strings = c.strings()
    c.fig.savefig(OUT / f"{name}.svg", metadata={"Title": title, "Date": None, "Creator": None})
    c.fig.savefig(OUT / f"{name}_web.png", dpi=WEB_PX / W_IN, metadata={"Title": title, "Software": None})
    c.fig.savefig(OUT / f"{name}_print.png", dpi=PRINT_DPI, metadata={"Title": title, "Software": None})
    plt.close(c.fig)
    return {"number": number, "name": name, "title": title, "width_in": W_IN, "height_in": round(c.h / 72, 3),
            "files": [f"{name}.svg", f"{name}_web.png", f"{name}_print.png"], "strings": strings}


def _pairs(v: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / v / "q1_adjacent.csv")


# --------------------------------------------------------------------------------------------
# Figure 1: one square per adjacent pair (r, r+1), in rank order from the top of the board.
# Ink: BH q < 0.05 over the K-1 adjacent pairs (the primary count). Mid grey: exact McNemar
# p <= 0.05 uncorrected only. Light grey: neither. Count printed is the primary count.

def fig1() -> dict:
    pitch, side = 6.2, 5.0
    head, block, gap_harbor = 11.0, 21.0, 9.0
    top = 4.0
    h = top + len(ROWS) * (head + block) + gap_harbor + 4.0
    c = Canvas(h)
    y = top
    for b, v in ROWS:
        if b == HARBOR:
            y += gap_harbor
        d = _pairs(v)
        d = d[d["benchmark"] == b].sort_values("rank_hi")
        n_i = int(pd.read_csv(RESULTS / v / "q1_summary.csv").set_index("benchmark").loc[b, "n_i"])
        k = int(d["sep_bh_adjacent"].sum())
        c.text(MARGIN, y + 8.5, LABELS[b], size=8.0)
        c.text(W - MARGIN, y + 8.5, f"{k} / {len(d)}    n = {n_i}", size=7.6, color=INK, ha="right", mono=True)
        yy = y + head + 3.0
        for i, r in enumerate(d.itertuples(index=False)):
            color = INK if r.sep_bh_adjacent else (FAINT if r.sep_uncorrected else EMPTY)
            c.rect(MARGIN + i * pitch, yy, side, side, color)
        y += head + block
    return _save(c, 1, "Adjacent-pair separability per benchmark")


# --------------------------------------------------------------------------------------------
# Figure 2: every adjacent gap (dots, stacked where equal) against the floor 6/n (solid line)
# and the paired McNemar MDE at the median adjacent discordance (dashed line). A stack of more
# than CAP equal gaps is drawn CAP dots high with its count printed above it.

def fig2() -> dict:
    x0, x1, xmax = MARGIN + 2.0, W - MARGIN - 4.0, 24.0
    sx = lambda pp: x0 + (x1 - x0) * pp / xmax  # noqa: E731
    r, step, cap = 1.55, 3.25, 8  # dot radius, vertical step of a stack, most dots drawn per stack
    head, gap_harbor, top = 11.0, 9.0, 16.0
    q2 = {v: pd.read_csv(RESULTS / v / "q2_summary.csv").set_index("benchmark") for v in ("primary", "harbor")}
    stacks = {}
    for b, v in ROWS:
        d = _pairs(v)
        gaps = (d.loc[d["benchmark"] == b, "gap"] * 100).round(6)
        stacks[b] = Counter(gaps)
    heights = {b: max(14.0, min(max(s.values()), cap) * step + (9.0 if max(s.values()) > cap else 4.0))
               for b, s in stacks.items()}
    h = top + sum(head + heights[b] + 6.0 for b, _ in ROWS) + gap_harbor + 26.0
    c = Canvas(h)
    # direct labels for the two lines, once, above the first row that has both
    y = top
    labelled = False
    for b, v in ROWS:
        if b == HARBOR:
            y += gap_harbor
        s = q2[v].loc[b]
        hb = heights[b]
        c.text(MARGIN, y + 8.5, LABELS[b], size=8.0)
        c.text(W - MARGIN, y + 8.5, f"n = {int(s['n_i'])}", size=7.6, ha="right", mono=True)
        base = y + head + hb  # baseline of the dot stacks
        floor = s["floor_6_over_n"] * 100
        mde = s["mde_paired_at_median_psi"] * 100 if pd.notna(s["mde_paired_at_median_psi"]) else None
        c.line(sx(floor), base - hb + 1.0, sx(floor), base + 2.0, color=INK, lw=0.9, z=4)
        if mde is not None:
            c.line(sx(mde), base - hb + 1.0, sx(mde), base + 2.0, color=INK, lw=0.9, z=4, dash=(2.2, 1.6))
        else:
            c.text(x1, base - 2.0, "paired MDE n/a", size=7.2, color=MUTED, ha="right")
        if mde is not None and not labelled:
            c.text(sx(floor) + 2.0, base - hb + 6.5, "6/n", size=7.2, color=MUTED)
            c.text(sx(mde) + 2.0, base - hb + 6.5, "paired MDE", size=7.2, color=MUTED)
            labelled = True
        for g, count in sorted(stacks[b].items()):
            for j in range(min(count, cap)):
                c.dot(sx(g), base - r - j * step, r, face=MUTED)
            if count > cap:
                c.text(sx(g), base - cap * step - 2.5, f"{count}", size=6.8, color=MUTED, ha="center", mono=True)
        c.line(x0, base + 2.0, x1, base + 2.0, color=GRID, lw=0.5, z=0)
        y = base + 6.0
    # x axis at the bottom
    ya = y + 2.0
    for t in range(0, int(xmax) + 1, 4):
        c.line(sx(t), ya, sx(t), ya + 2.5, color=MUTED, lw=0.5)
        c.text(sx(t), ya + 11.0, f"{t}", size=7.6, color=MUTED, ha="center", mono=True)
    c.line(x0, ya, x1, ya, color=MUTED, lw=0.5)
    c.text((x0 + x1) / 2, ya + 22.0, "percentage points", size=7.6, color=MUTED, ha="center")
    # vertical guides at the ticks, behind everything
    for t in range(0, int(xmax) + 1, 4):
        c.line(sx(t), top + 2.0, sx(t), ya, color=GRID, lw=0.4, z=0)
    return _save(c, 2, "Paired detection limit and 6/n floor against adjacent gaps")


# --------------------------------------------------------------------------------------------
# Figure 3 (EXPLORATORY): SWE-bench Verified Mini rank ranges. Each system's label sits above
# its bar; the bar runs from best to worst rank; the dot is the printed rank.

def fig3(board: str = "swebench_verified_mini") -> dict:
    rr = pd.read_csv(RESULTS / "rank_ranges" / "primary" / f"{board}.csv").sort_values("printed_rank")
    K, n = int(rr["K"].iloc[0]), int(rr["n_i"].iloc[0])
    x0, x1 = MARGIN + 4.0, W - MARGIN - 4.0
    pitch = (x1 - x0) / K
    sx = lambda rank: x0 + (rank - 0.5) * pitch  # noqa: E731  centre of rank cell
    row, bar_h, top = 21.5, 6.0, 30.0
    h = top + K * row + 30.0
    c = Canvas(h)
    c.text(W - MARGIN, 10.0, f"n = {n}    K = {K}", size=7.6, ha="right", mono=True)

    def axis(ya: float, below: bool) -> None:
        c.line(x0, ya, x1, ya, color=MUTED, lw=0.5)
        for t in range(1, K + 1):
            c.line(sx(t), ya, sx(t), ya + (2.5 if below else -2.5), color=MUTED, lw=0.5)
            c.text(sx(t), ya + (10.5 if below else -4.5), f"{t}", size=6.8, color=MUTED, ha="center", mono=True)

    axis(top - 6.0, below=False)
    for t in range(1, K + 1):
        c.line(sx(t), top - 6.0, sx(t), top + K * row, color=GRID, lw=0.4, z=0)
    for i, r in enumerate(rr.itertuples(index=False)):
        y = top + i * row
        c.text(x0, y + 8.0, f"{int(r.printed_rank)}  {r.slug}", size=8.0)
        yb = y + 10.5
        c.rect(sx(r.best_rank) - pitch * 0.42, yb, (r.worst_rank - r.best_rank) * pitch + pitch * 0.84, bar_h,
               "#C6C6CA", z=2)
        c.dot(sx(r.printed_rank), yb + bar_h / 2, 2.3, face=INK, z=3)
    ya = top + K * row + 2.0
    axis(ya, below=True)
    c.text((x0 + x1) / 2, ya + 22.0, "rank", size=7.6, color=MUTED, ha="center")
    return _save(c, 3, "Rank ranges, SWE-bench Verified Mini (exploratory, not pre-registered)")


# --------------------------------------------------------------------------------------------
# Figure 4: every within-model scaffold swap, one line each (95% Wilson interval on the flip
# rate, dot at the rate), sorted by flip rate within benchmark, against the rerun flip-rate
# interval rule (c) uses (benchmark's own reruns where they exist, else pooled; hatched).
# Filled ink: (a)+(b)+(c). Open ink: (a)+(b) only. Grey: neither.

def fig4() -> dict:
    swaps = {"primary": pd.read_csv(RESULTS / "primary" / "q3a_swaps.csv"),
             "harbor": pd.read_csv(RESULTS / "harbor" / "q3a_swaps.csv")}
    base = pd.read_csv(RESULTS / "rerun_baseline.csv").set_index("benchmark")
    cols = [W - MARGIN - 92.0, W - MARGIN - 46.0, W - MARGIN]  # right edges of swaps, (a)+(b), (a)+(b)+(c)
    x0, x1, xmax = MARGIN + 2.0, cols[0] - 26.0, 70.0
    sx = lambda pct: x0 + (x1 - x0) * pct / xmax  # noqa: E731
    head, step, pad, top, gap_harbor = 11.0, 3.1, 4.0, 22.0, 9.0
    n_rows = {b: int((swaps[v]["benchmark"] == b).sum()) for b, v in ROWS}
    h = top + sum(head + max(n_rows[b], 1) * step + pad + 3.0 for b, _ in ROWS) + 13.0 + gap_harbor + 30.0
    c = Canvas(h)
    for x, s in zip(cols, ("swaps", "(a)+(b)", "(a)+(b)+(c)"), strict=True):
        c.text(x, 12.0, s, size=7.0, color=MUTED, ha="right")
    y = top
    totals = [0, 0, 0]
    for b, v in ROWS:
        if b == HARBOR:
            # HAL total row, then Harbor set apart
            c.line(cols[0] - 22.0, y, W - MARGIN, y, color=MUTED, lw=0.5)
            c.text(cols[0] - 30.0, y + 9.0, "HAL", size=7.6, color=INK, ha="right")
            for x, t in zip(cols, totals, strict=True):
                c.text(x, y + 9.0, f"{t}", size=7.6, ha="right", mono=True)
            y += 13.0 + gap_harbor
        d = swaps[v][swaps[v]["benchmark"] == b].sort_values(["flip_rate", "flip_wilson_lo", "model"])
        src = b if b in base.index else "pooled"
        br = base.loc[src]
        ab, abc = int(d["compensating_ab"].sum()), int(d["compensating_abc"].sum())
        if b != HARBOR:
            totals = [totals[0] + len(d), totals[1] + ab, totals[2] + abc]
        c.text(MARGIN, y + 8.5, LABELS[b], size=8.0)
        for x, t in zip(cols, (len(d), ab, abc), strict=True):
            c.text(x, y + 8.5, f"{t}", size=7.6, ha="right", mono=True)
        yb = y + head
        hb = max(len(d), 1) * step + pad
        c.rect(sx(br["wilson_lo"] * 100), yb, sx(br["wilson_hi"] * 100) - sx(br["wilson_lo"] * 100), hb, BAND,
               hatch=None if src == b else "//////", edge="#C8C8CC" if src != b else None, lw=0.0, z=0)
        for j, r in enumerate(d.itertuples(index=False)):
            yy = yb + pad / 2 + (j + 0.5) * step
            if r.compensating_abc:
                col, face = INK, INK
            elif r.compensating_ab:
                col, face = INK, "white"
            else:
                col, face = FAINT, FAINT
            c.line(sx(r.flip_wilson_lo * 100), yy, sx(r.flip_wilson_hi * 100), yy, color=col, lw=0.55, z=2)
            c.dot(sx(r.flip_rate * 100), yy, 1.35, face=face, edge=col, lw=0.6, z=3)
        y = yb + hb + 3.0
    ya = y + 2.0
    for t in range(0, int(xmax) + 1, 10):
        c.line(sx(t), ya, sx(t), ya + 2.5, color=MUTED, lw=0.5)
        c.text(sx(t), ya + 11.0, f"{t}", size=7.6, color=MUTED, ha="center", mono=True)
        c.line(sx(t), top, sx(t), ya, color=GRID, lw=0.4, z=0)
    c.line(x0, ya, x1, ya, color=MUTED, lw=0.5)
    c.text((x0 + x1) / 2, ya + 22.0, "flip rate, % of shared tasks", size=7.6, color=MUTED, ha="center")
    return _save(c, 4, "Scaffold-swap task churn against the rerun baseline")


def main() -> int:
    figs = [fig1(), fig2(), fig3(), fig4()]
    meta = {"source": "results/ (primary, harbor, rank_ranges/primary, rerun_baseline.csv)",
            "status": {"3": "exploratory (not pre-registered)"},
            "palette": {"ink": INK, "muted": MUTED, "faint": FAINT, "empty": EMPTY, "band": BAND, "grid": GRID},
            "fonts": [SANS, MONO], "web_png_px": WEB_PX, "print_png_dpi": PRINT_DPI, "figures": figs}
    (OUT / "figures_final.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
