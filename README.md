# leaderboard-read

The analysis behind the Poisson Labs study **"Can agent leaderboards tell neighbors apart? A paired reanalysis of
the HAL rollouts"** (Taylor Kolasinski, 2026): a pre-registered paired reanalysis of the public HAL rollouts
released with Hardy, Azam, Reuel, Kochenderfer and Koyejo, *Agent Evaluation Reliability: More Tasks Won't
(Always) Fix An Agent Leaderboard* ([arXiv:2610.00651](https://arxiv.org/abs/2610.00651)).

> A leaderboard can be reliable as a whole and still unable to tell rank four from rank five. On eight of nine HAL
> benchmarks no neighboring pair of agents shows a detectable difference on the tasks they share, and on most of
> them the gaps are smaller than anything the benchmark could detect. Read the board in ranges, not ranks.

- The post: [poissonlabs.ai/research/can-leaderboards-tell-neighbors-apart](https://poissonlabs.ai/research/can-leaderboards-tell-neighbors-apart/)
- The paper-format copy of the post: [`paper/kolasinski-2026-leaderboard-neighbors.pdf`](paper/kolasinski-2026-leaderboard-neighbors.pdf)
- The data: the authors' own release, [hardy-education/scaffold_eval](https://github.com/hardy-education/scaffold_eval) at `e7ec464` (MIT); see [DATA.md](DATA.md) and [NOTICE](NOTICE)

One command rebuilds every table and number in the post from the committed data, and the draft figures. The
post's four figures are drawn from those tables by the site that publishes the post; the paper's copies of
them, exported from the published page, are in `paper/figures/` with a manifest that ties them to the result
files here (see "Where each figure and number in the post comes from").

## What was measured

The authors' released outcome matrices: 29,923 HAL rollouts on nine benchmarks (1,117 tasks, 54 models, 13
scaffolds, 287 model-scaffold systems) and a Harbor Index panel of 18 systems on 82 shared tasks
(`data/canonical/`, `reports/reconciliation.md`). Every comparison pairs two systems on the tasks both ran:

- **Neighbor pairs.** For each pair of systems at neighboring printed ranks, an exact two-sided McNemar test on
  the shared tasks, with Benjamini–Hochberg correction across the benchmark's neighbor pairs (the primary
  count), uncorrected and corrected across all pairs as the two other counts.
- **Detection limits.** The 6/n floor below which no exact paired test can reject, and the paired detection
  limit (80% power) at each board's median discordance between neighbors.
- **Rerun noise.** The flip rate between two runs of the same system on the same tasks, from the 16 systems HAL
  ran more than once.
- **Scaffolds.** Within-model scaffold swaps: task churn under a flat net score, judged against the rerun
  noise, and the model-by-scaffold interaction test on task-level differences.
- **Rank ranges (exploratory).** Each board redrawn as the range of ranks its pairwise tests cannot rule out.

The tests run through [Poisson Prove](https://github.com/poisson-labs/prove) at a pinned commit; what Prove
does not do is computed in `lbread/stats.py` and listed in `results/prove_gaps.md`. The design was
pre-registered before any outcome was analyzed ([prereg/](prereg/)).

## What was found

Each number is in the committed file beside it, and `CHECK.md` recomputes it in a few lines without Prove.

- 3 of 278 neighbor pairs on the nine HAL boards separate, all on USACO; 0 of 265 on the other eight
  (`results/primary/q1_summary.csv`, CHECK.md §2a). 5 clear p ≤ 0.05 uncorrected and 3 under correction across all
  pairs (same file); with each system's latest run instead of its earliest, 1 of 278 (`results/latest/q1_summary.csv`).
- Harbor Index: 0 of 17 neighbor pairs separate (`results/harbor/q1_summary.csv`, CHECK.md §2c).
- 262 of the 278 neighbor gaps are below the 6/n floor (`results/primary/q2_summary.csv`, CHECK.md §3a). On
  AssistantBench and SciCode no pair at any distance separates, 0 of 435 and 0 of 666 (`results/primary/q1_summary.csv`).
- Rerunning the same system flips 14.5% of task outcomes (95% Wilson 12.7% to 16.5%), pooled over 18 run pairs
  from 16 systems (`results/rerun_baseline.csv`, CHECK.md §1); 18.1% on the 6 run pairs whose ids differ only by
  a timestamp (`results/rerun_baseline_clean_id.csv`, CHECK.md §1b).
- Of 122 within-model scaffold swaps, 42 show churn under a flat net score and 22 still do beyond rerun noise,
  the pre-registered count; 25 and 13 under the two alternative rerun baselines (`results/primary/q3_summary.csv`,
  `results/primary/q3a_swaps.csv`, CHECK.md §4).
- 72 model-by-scaffold interactions under the permutation gate and 71 under the exact sign test, on GAIA,
  Online-Mind2Web and SWE-bench Verified Mini only (`results/primary/q3_summary.csv`, `results/primary/q3b_quartets.csv`).
- Exploratory: on SWE-bench Verified Mini 3 of 26 systems' rank ranges include rank 1 (6 with the latest run), and
  on τ-bench Airline 24 of 42 (`results/rank_ranges/summary.csv`, CHECK.md §6).
- The data reproduces every HAL count in the paper (`reports/reconciliation.md`).

## What the study could not detect

Not detecting a difference is not evidence that two systems are equal: on most boards the gaps between neighbors
are smaller than any test on that many tasks could detect, so these results bound what the boards can show and
say nothing about whether the systems truly differ. Each comparison uses one rollout per task and system, so it
cannot separate which tasks were sampled from how a single run happened to go. The rerun noise comes from 16
systems, and three of its 18 run pairs are default-effort and high-effort runs that the matrix codes as one system.
AssistantBench's outcomes threshold a partial-credit metric. The typical distance before systems separate is a
description of the boards, not a tested quantity, and the rank ranges re-display the pre-registered tests rather
than adding a new one. The study ran no new evaluations and checked nothing about the agents beyond the released
outcomes. The results were built and checked on macOS on Apple silicon only. "Limits" below gives the post's own
wording.

## Reproduce it

**1. Get it.** You need Python 3.11, git and make, and a network connection for the install. The results were
built and checked on macOS on Apple silicon; Linux should run the same commands but has not been checked byte for
byte.

```bash
git clone https://github.com/poisson-labs/leaderboard-read.git
cd leaderboard-read
```

**2. Install.** `make venv` creates `.venv/` with the exact package versions the results were built with
(`requirements.txt`) and installs Poisson Prove, the paired-comparison library the tests run through, from
[poisson-labs/prove](https://github.com/poisson-labs/prove) at commit `79d7469`. The pre-registration names that version
as `98dc6af`, its id in Prove's repository at the time; the public repository replays that history, and `79d7469` is its
copy of the commit, with the package byte for byte the same (DEVIATIONS.md, "Provenance"). If `python3.11` is not on your path, pass the interpreter: `make venv PYTHON=/path/to/python3.11`.

```bash
make venv
```

**3. Rebuild everything.** `make all` reads `data/canonical/` and rewrites `results/`, `figures/` and `CHECK.md`.
It takes about three minutes on an Apple-silicon laptop and needs no download. It refuses to run if the installed Prove is
not the pinned commit.

```bash
make all
```

**4. Run the checks.** 184 checks, about 20 seconds.

```bash
make test
```

**5. Compare with what is committed.**

```bash
git status --short
```

Everything comes back byte for byte except three kinds of file that change on every run and carry no result:
`results/meta.json` (the run time, its length, and the Python and platform it ran on), the `written` time in the
first lines of `results/RESULTS.md`, and the three draft SVGs `figures/fig1_resolution.svg`,
`figures/fig2_adjacent_separability.svg` and `figures/fig3_scaffold_churn.svg` (matplotlib's date and its random
element ids; their PNGs come back identical). `git diff results/RESULTS.md` shows the one line. The seed is fixed
(20261019, B = 10,000 for the bootstrap and permutation tests), so the Monte Carlo values reproduce exactly.

## What is in each folder

| Path | What it holds |
|---|---|
| `data/canonical/` | The authors' two outcome tables as committed inputs, one row per source row (DATA.md) |
| `lbread/` | The analysis: collapse rules, the Prove calls, the statistics Prove does not do, the figures, the write-ups |
| `results/` | Every table as CSV, `RESULTS.md` (all of them as markdown), `meta.json`, `prove_gaps.md` |
| `figures/` | Draft figures from the read (`fig1` to `fig3`) and the rank-range figure for every board (`fig4_rank_ranges_*`) |
| `CHECK.md` | Every headline number with its inputs, filters, formula and value, recomputable without Prove |
| `DEVIATIONS.md` | Every change after the data was loaded, dated, with its reason and its effect on the verdicts |
| `prereg/` | The pre-registration as frozen before the analysis, with its checksum and a checker |
| `tests/` | The checks `make test` runs: Prove against an independent computation, the power calculation against simulation, row counts, rank ranges, figure text |
| `scripts/` | The pinned fetch, the build of `data/canonical/`, the reconciliation against the paper, the run-id audit, and the paper PDF build |
| `manifest/`, `reports/` | What the fetch downloaded (sizes and sha256), and the reconciliation of the data against every count in the paper |
| `paper/` | The paper-format PDF of the post, its source text and references, and under `figures/` the post's four figures as exported from the published page, with their manifest |
| `NOTICE`, `DATA.md` | The terms of every third-party item the repository ships, derives from, fetches or installs; where the data comes from |

## Where each figure and number in the post comes from

`CHECK.md` gives every headline number its inputs, filters, formula and value, so each can be recomputed in a few
lines without Prove. The post's figures are drawn from the files below by the site that publishes the post
(components that read the rows of these tables at build time), not by this repository. `paper/figures/` holds
the paper's copies: each figure's window exported from the published page's production build as SVG with every
glyph a path, plus a 600 dpi PNG, and `manifest.json`, which records the site commit that drew them, the commit
of this repository and the sha256 of every result file the site read, and a sha256 per exported file. Before
the export, the site's own check read every mark, count and table cell of the figures back against these
result tables directly; `make test` checks here that the manifest's result files are byte for byte the ones
committed, that every exported file hashes as the manifest says, and that the SVGs carry no live text.

| In the post | Results files | CHECK.md |
|---|---|---|
| Figure 1, neighbor pairs: 3 of 278 separate, all on USACO (0 of 265 elsewhere); 5 uncorrected; 3 correcting across all pairs; 1 of 278 with the latest run | `results/primary/q1_summary.csv`, `q1_adjacent.csv`; `results/latest/` | §2a, §2b |
| Harbor Index: 0 of 17 neighbor pairs | `results/harbor/q1_summary.csv` | §2c |
| Far-apart pairs (GAIA 373 of 561, CORE-Bench Hard 521 of 1,540) and the typical distance before systems separate | `results/primary/q1_summary.csv`, `q1_pairs.csv`, `q1_horizon.csv` | §2a |
| Figure 2, resolution: 262 of 278 gaps below 6/n; the paired detection limits | `results/primary/q2_summary.csv`, `q1_adjacent.csv` | §3a |
| Figure 3 and the redrawn boards (exploratory): 3 of 26 can claim rank 1 on SWE-bench Verified Mini (6 with the latest run), 24 of 42 on τ-bench Airline | `results/rank_ranges/summary.csv`, `results/rank_ranges/primary/` | §6 |
| Rerun flip rate: 14.5% (12.7% to 16.5%) over 18 run pairs from 16 systems; 18.1% on timestamp-only reruns | `results/rerun_baseline.csv`, `rerun_baseline_clean_id.csv`, `rerun_pairs.csv` | §1, §1b |
| Figure 4, scaffold swaps: 42 of 122 with churn under a flat score, 22 beyond rerun noise (25 and 13 under the other baselines) | `results/primary/q3a_swaps.csv` and its two `_baseline_` variants, `q3_summary.csv` | §4 Q3 (primary), Q3a |
| Scaffold interactions: 71 or 72 confirmed, on GAIA, Online-Mind2Web and SWE-bench Verified Mini | `results/primary/q3b_quartets.csv`, `q3_summary.csv` | §4 Q3 (primary), Q3b |
| The data reproduces every HAL count in the paper | `reports/reconciliation.md` | §0 |

`results/RESULTS.md` prints every one of these tables, and the latest-run, alias-merged and Harbor variants
beside them.

## Pre-registration and deviations

The questions, the tests, the corrections and the verdict rules were written down and frozen in a signed commit
(`99ecf0b0`) on 2026-10-19, before any outcome was analyzed. [prereg/](prereg/) holds that spec as it stood at
the freeze, with the sha256 of the full file and a script that checks the excerpt against it; it leaves out only
the post outlines, the outreach draft and the open design questions, and its README says why. Changes made after the data was reconciled but before any test ran are the dated addenda at the
bottom of the spec, and they are the rules that ran. Everything decided after outcome data was
loaded is in [DEVIATIONS.md](DEVIATIONS.md) (D1 to D18 for the read, E1 to E7 for the exploratory rank ranges),
each with its reason and its effect on the verdicts; none changes a pre-registered verdict. The rank ranges are
exploratory: they re-display the pre-registered all-pairs tests and are labelled that way wherever they appear.

## The paper PDF

`paper/kolasinski-2026-leaderboard-neighbors.pdf` is the post typeset as a paper, built from `paper/post.md` (the
post's text, byte for byte), the four figures in `paper/figures/`, `paper/references.md` and the appendix tables
in `results/RESULTS.md`. Each figure is set at the text block's width, where its smallest type prints at 7.5 pt or
more (the build refuses otherwise); a figure taller than a page is continued over pages, cut only between
boards or rows. Rebuilding it is optional and not part of `make all`: `make paper` needs a Python with playwright
and pypdf (`PAPER_PY`) and a Chromium binary (`CHROMIUM`; the default is the newest of playwright's cached headless
shells on an Apple-silicon Mac).

```bash
make paper PAPER_PY=python3.11 CHROMIUM=/path/to/chrome-headless-shell
```

## Limits

From the post: The quantity tested is the difference between two systems on the tasks they both ran. Carrying it
to a wider population of similar tasks takes the usual assumption that the benchmark's tasks are a fair sample of
that population. Each comparison is on the shared tasks of two systems, one rollout per task and system, so it
mixes which tasks were sampled with how a single run happened to go. It cannot separate the two. The rerun figure
comes from 16 systems, and three of those 18 run pairs are default-effort and high-effort runs that the paper's
matrix codes as one system. AssistantBench's metric is partial credit, and the pass/fail outcomes are the paper's
thresholding of it. 39 of the 278 neighbor pairs are the same model at two effort levels or two scaffolds,
distinct systems by the paper's definition, and none of them separates. The typical distance before systems
separate is a description of the boards, not a tested quantity.

## Cite

Cite the post. GitHub's "Cite this repository" reads [CITATION.cff](CITATION.cff), which gives the same entry. If you
use the data, cite Hardy et al. (2026) and their scaffold_eval release as well.

```bibtex
@misc{kolasinski2026neighbors,
  author       = {Kolasinski, Taylor},
  title        = {Can Agent Leaderboards Tell Neighbors Apart? A Paired Reanalysis of the {HAL} Rollouts},
  year         = {2026},
  month        = oct,
  organization = {Poisson Labs},
  howpublished = {\url{https://poissonlabs.ai/research/can-leaderboards-tell-neighbors-apart/}},
  note         = {Pre-registered paired reanalysis of the HAL rollouts released with Hardy et al. (2026), arXiv:2610.00651}
}
```

The code is at [github.com/poisson-labs/leaderboard-read](https://github.com/poisson-labs/leaderboard-read), release
tag `v1.0.2`.

## Licence

MIT, see [LICENSE](LICENSE). `data/canonical/` is derived from scaffold_eval and carries its MIT notice
("Copyright (c) 2026 The Authors"), reproduced in [DATA.md](DATA.md). [NOTICE](NOTICE) quotes the terms of every
third-party item, with its source, and says where none were found.
