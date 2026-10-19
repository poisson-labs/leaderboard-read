"""Draft figures from results/. No headline text: every string on a figure is a name, a
count, an n or a rate that exists in the results tables. Plain matplotlib, neutral
greys plus three validated categorical hues; SVG and PNG of each."""

from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from lbread import BENCHMARKS, FIGURES, HARBOR, RESULTS  # noqa: E402

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, GRID, FILL = "#0b0b0b", "#52514e", "#d9d8d3", "#b5b4ae"
plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "svg.fonttype": "none",
})
LABELS = {b: l for b, (l, _) in BENCHMARKS.items()}
LABELS[HARBOR] = "Harbor Index (82-task panel)"


def _rows() -> list[tuple[str, str]]:
    """(benchmark, variant dir) for the nine HAL benchmarks then Harbor."""
    return [(b, "primary") for b in BENCHMARKS] + [(HARBOR, "harbor")]


def _save(fig: plt.Figure, name: str) -> None:
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES / f"{name}.svg", bbox_inches="tight")
    fig.savefig(FIGURES / f"{name}.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


def fig_resolution() -> None:
    """Per benchmark: every adjacent leaderboard gap (points) against the three detection
    limits (floor 6/n, paired MDE at the median adjacent discordance, unpaired MDE at 0.50)."""
    q2 = {v: pd.read_csv(RESULTS / v / "q2_summary.csv").set_index("benchmark") for v in ("primary", "harbor")}
    adj = {v: pd.read_csv(RESULTS / v / "q1_adjacent.csv") for v in ("primary", "harbor")}
    rows = _rows()
    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    rng = np.random.default_rng(0)  # vertical jitter only; no effect on any value
    for i, (b, v) in enumerate(rows):
        y = len(rows) - 1 - i
        s = q2[v].loc[b]
        gaps = adj[v].loc[adj[v]["benchmark"] == b, "gap"].to_numpy() * 100
        ax.scatter(gaps, y + rng.uniform(-0.18, 0.18, len(gaps)), s=12, color=FILL, edgecolor="white",
                   linewidth=0.4, zorder=2)
        ax.plot([s["floor_6_over_n"] * 100] * 2, [y - 0.3, y + 0.3], color=INK2, lw=1.2, zorder=3)
        if pd.notna(s["mde_paired_at_median_psi"]):
            ax.plot([s["mde_paired_at_median_psi"] * 100] * 2, [y - 0.3, y + 0.3], color=BLUE, lw=2, zorder=4)
        else:
            ax.text(0.45, y + 0.3, f"paired MDE: none reaches 80% power at median ψ = {s['psi_median']:.3f}",
                    color=BLUE, fontsize=7, va="bottom", ha="left", transform=ax.get_yaxis_transform(), clip_on=False)
        ax.plot([s["mde_unpaired_at_0.50"] * 100] * 2, [y - 0.3, y + 0.3], color=ORANGE, lw=2, zorder=4)
        ax.text(1.005, y, f"n = {int(s['n_i'])}, K = {int(s['K'])}", color=INK2, fontsize=7.5, va="center",
                transform=ax.get_yaxis_transform())
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([LABELS[b] for b, _ in rows][::-1])
    ax.set_xlabel("percentage points of tasks solved")
    ax.set_xlim(0, 36)
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.scatter([], [], s=12, color=FILL, label="adjacent leaderboard gap")
    ax.plot([], [], color=INK2, lw=1.2, label="floor 6 / n")
    ax.plot([], [], color=BLUE, lw=2, label="paired McNemar MDE at median adjacent ψ")
    ax.plot([], [], color=ORANGE, lw=2, label="unpaired MDE at p = 0.50 (Prove preflight)")
    ax.legend(loc="lower right", frameon=False, fontsize=7.5)
    _save(fig, "fig1_resolution")


def fig_separability() -> None:
    """Per benchmark: separable adjacent pairs out of K-1 under the three families."""
    q1 = {v: pd.read_csv(RESULTS / v / "q1_summary.csv").set_index("benchmark") for v in ("primary", "harbor")}
    rows = _rows()
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    h = 0.24
    for i, (b, v) in enumerate(rows):
        y = len(rows) - 1 - i
        s = q1[v].loc[b]
        total = int(s["n_adjacent_live"])
        for j, (col, color) in enumerate((("sep_uncorrected", FILL), ("sep_bh_adjacent", BLUE), ("sep_bh_allpairs_adjacent", AQUA))):
            yy = y + (1 - j) * h
            ax.barh(yy, total, height=h - 0.03, color="#f1f0ec", zorder=1)
            ax.barh(yy, int(s[col]), height=h - 0.03, color=color, zorder=2)
            ax.text(total + 0.6, yy, f"{int(s[col])} / {total}", va="center", fontsize=7.2, color=INK2)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([LABELS[b] for b, _ in rows][::-1])
    ax.set_xlabel("adjacent pairs (r, r+1)")
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.legend(handles=[Patch(color=FILL, label="exact McNemar p ≤ 0.05, uncorrected"),
                       Patch(color=BLUE, label="BH q < 0.05 over the K−1 adjacent pairs"),
                       Patch(color=AQUA, label="BH q < 0.05 over all K(K−1)/2 pairs")],
              loc="lower right", frameon=False, fontsize=7.5)
    _save(fig, "fig2_adjacent_separability")


def fig_churn() -> None:
    """Every within-model scaffold swap: task-flip rate with its Wilson interval, against the
    same-system rerun flip rate (benchmark's own where reruns exist, else pooled)."""
    swaps = pd.concat([pd.read_csv(RESULTS / "primary" / "q3a_swaps.csv"), pd.read_csv(RESULTS / "harbor" / "q3a_swaps.csv")],
                      ignore_index=True)
    base = pd.read_csv(RESULTS / "rerun_baseline.csv").set_index("benchmark")
    rows = _rows()
    fig, ax = plt.subplots(figsize=(8.2, 6.0))
    rng = np.random.default_rng(1)
    for i, (b, v) in enumerate(rows):
        y = len(rows) - 1 - i
        src = b if b in base.index else "pooled"
        br = base.loc[src]
        ax.add_patch(plt.Rectangle((br["wilson_lo"] * 100, y - 0.42), (br["wilson_hi"] - br["wilson_lo"]) * 100, 0.84,
                                   color="#ece9df" if src == b else "#f3f3f0", zorder=0, hatch=None if src == b else "///",
                                   linewidth=0))
        d = swaps[swaps["benchmark"] == b]
        for r in d.itertuples(index=False):
            yy = y + rng.uniform(-0.3, 0.3)
            color = BLUE if r.compensating_abc else (AQUA if r.compensating_ab else FILL)
            ax.plot([r.flip_wilson_lo * 100, r.flip_wilson_hi * 100], [yy, yy], color=color, lw=0.9, alpha=0.8, zorder=2)
            ax.scatter([r.flip_rate * 100], [yy], s=14, color=color, edgecolor="white", linewidth=0.4, zorder=3)
        ax.text(1.005, y, f"{len(d)} swaps; rerun {int(br['discordant'])} / {int(br['shared'])}"
                + ("" if src == b else " (pooled)"), color=INK2, fontsize=7.2, va="center",
                transform=ax.get_yaxis_transform())
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([LABELS[b] for b, _ in rows][::-1])
    ax.set_xlabel("tasks whose outcome flipped, % of shared tasks (95% Wilson)")
    ax.set_xlim(0, 75)
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.scatter([], [], s=14, color=FILL, label="scaffold swap")
    ax.scatter([], [], s=14, color=AQUA, label="net unchanged (BH) and flip lower bound > 0.10")
    ax.scatter([], [], s=14, color=BLUE, label="… and above the rerun upper bound")
    handles, labels = ax.get_legend_handles_labels()
    handles.append(Patch(color="#ece9df", label="same-system rerun flip rate, 95% Wilson (hatched: pooled)"))
    ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=7.5)
    _save(fig, "fig3_scaffold_churn")


def main() -> int:
    fig_resolution()
    fig_separability()
    fig_churn()
    meta = {"figures": ["fig1_resolution", "fig2_adjacent_separability", "fig3_scaffold_churn"],
            "palette": {"blue": BLUE, "orange": ORANGE, "aqua": AQUA, "ink": INK, "fill": FILL}}
    (FIGURES / "figures.json").write_text(json.dumps(meta, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
