"""Rank-range figures (EXPLORATORY, added 2026-10-20), one per board, SVG + PNG under figures/.

Each system is a horizontal interval from its best rank to its worst rank (results/rank_ranges/primary/),
ordered by printed rank, with its printed rank marked. The only text on a figure is text that exists in the
data: system names, ranks and n. No title, no sentence, no legend; one neutral grey and one ink.
The files carry an invisible title in their metadata saying the view is exploratory.
"""

from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from lbread import FIGURES  # noqa: E402
from lbread.figures import GRID, INK, INK2  # noqa: E402
from lbread.rank_ranges import BOARDS, LABEL, OUT  # noqa: E402

BAR = "#c9c8c2"  # a neutral grey a step lighter than the read's FILL, so the ink marker reads on top
plt.rcParams["svg.hashsalt"] = "rank-ranges"  # the figure files are reproducible byte for byte


def name(board: str) -> str:
    return f"fig4_rank_ranges_{board}"


def draw(board: str) -> plt.Figure:
    rr = pd.read_csv(OUT / "primary" / f"{board}.csv")
    K, n = int(rr["K"].iloc[0]), int(rr["n_i"].iloc[0])
    fig, ax = plt.subplots(figsize=(8.4, max(2.4, 0.19 * K + 0.9)))
    y = rr["printed_rank"].to_numpy()
    ax.barh(y, rr["worst_rank"] - rr["best_rank"] + 0.8, left=rr["best_rank"] - 0.4, height=0.58, color=BAR, linewidth=0, zorder=2)
    ax.scatter(rr["printed_rank"], y, s=15, color=INK, zorder=3, linewidth=0)
    ax.set_ylim(K + 0.6, 0.4)
    ax.set_xlim(0.4, K + 0.6)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r}  {s}" for r, s in zip(rr["printed_rank"], rr["slug"], strict=True)], fontsize=7)
    ticks = list(range(1, K + 1)) if K <= 31 else sorted({1, K, *(t for t in range(5, K, 5) if K - t >= 3)})  # no tick pair closer than 3 ranks
    ax.set_xticks(ticks)
    ax.tick_params(axis="x", labelsize=7.5, length=0)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=0.5, zorder=0)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.text(1.0, 1.0, f"n = {n}", transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color=INK2)
    return fig


def save(fig: plt.Figure, board: str) -> None:
    FIGURES.mkdir(exist_ok=True)
    title = f"Rank ranges, {LABEL[board]} (exploratory, not pre-registered)"
    fig.savefig(FIGURES / f"{name(board)}.svg", bbox_inches="tight", metadata={"Title": title, "Date": None})
    fig.savefig(FIGURES / f"{name(board)}.png", bbox_inches="tight", dpi=200, metadata={"Title": title})
    plt.close(fig)


def main() -> int:
    for board in BOARDS:
        save(draw(board), board)
    meta = {"status": "exploratory (not pre-registered)", "figures": [name(b) for b in BOARDS],
            "source": "results/rank_ranges/primary/<board>.csv", "palette": {"bar": BAR, "ink": INK, "grid": GRID, "text": INK2}}
    (FIGURES / "rank_ranges_figures.json").write_text(json.dumps(meta, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
