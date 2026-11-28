# Data

Every number in this repo comes from one file pair released by the paper's authors. This page says where it
comes from, what is committed here, what is fetched, and under which licence each is used.
[NOTICE](NOTICE) quotes the licence grant or terms of every third-party item the repository ships,
derives from, fetches or installs, each with its source URL, and says where no terms were found.

## Source

The task-level outcomes are the authors' own release for arXiv:2610.00651v1 (Hardy, Azam, Reuel, Kochenderfer
and Koyejo, *Agent Evaluation Reliability: More Tasks Won't (Always) Fix An Agent Leaderboard*, 2026):

| | |
|---|---|
| Repository | [github.com/hardy-education/scaffold_eval](https://github.com/hardy-education/scaffold_eval) |
| Revision | `e7ec46439b68badb3f87e55230bcf128c76a992a` (main, 2026-09-29) |
| Files read | `data/hal_response_matrix.csv` (29,923 HAL rollouts), `data/harbor_index_data.csv` (1,476 Harbor Index outcomes) |
| Licence | MIT, "Copyright (c) 2026 The Authors" (full text below) |

The authors' data README says the HAL outcomes come from the public HAL release (Kapoor et al.) and that their
repository redistributes only the parsed outcome matrix, task identifiers and binary scores, not the rollout
traces. The same holds here.

## What is committed

`data/canonical/` holds the two files above as one row per source row, with nothing deduplicated, filtered,
renamed or padded, and a pointer back to the source row (`source`, `source_row`). Its README documents every
column.

| File | Rows | Built from |
|---|---|---|
| `data/canonical/hal_rollouts.csv` | 29,923 | `hal_response_matrix.csv` at `e7ec464` |
| `data/canonical/harbor_outcomes.csv` | 1,476 | `harbor_index_data.csv` at `e7ec464` |
| `data/canonical/rerun_pairs_hal_entries.csv` | 18 | the run-id audit of the 18 HAL rerun pairs (DEVIATIONS.md D15): `scripts/rerun_hal_entries.py` matches each run's accuracy in the matrix against HAL's leaderboard entries in the EEE datastore below (MIT) |

`make all` reads only `data/canonical/`, so the analysis needs no download.

`manifest/` records every file the fetch below wrote, with its size and sha256, and `reports/` holds the
reconciliation of these files against the paper's own counts (every HAL count matches; `reports/reconciliation.md`).

## What is fetched, not committed

`scripts/fetch.py` downloads every source at an exact revision into `data/raw/` (git-ignored, about 200 MB). It
uses only the Python standard library and git.

```bash
python3 -I scripts/fetch.py
```

| Source | Revision | Licence | Used for |
|---|---|---|---|
| github.com/hardy-education/scaffold_eval | `e7ec464` | MIT | the data: both matrices above |
| huggingface.co/datasets/razam2/hal-response-matrix | `4a34568` | CC BY 4.0 | cross-check: the HAL matrix the paper's Appendix A.1 points to |
| huggingface.co/datasets/evaleval/EEE_datastore | `31dc7a7` | MIT | cross-check: HAL run-level aggregates (no per-task outcomes) |
| github.com/princeton-pli/hal-harness | `16bb03e` | none found at this revision | read only: the HAL harness code |
| github.com/harbor-framework/harbor-index | `5399ea1` | none found at this revision | read only: Harbor Index task definitions |
| arxiv.org/abs/2610.00651v1 | v1 | CC BY 4.0 | the paper, for the reconciliation |

Nothing from the last five is redistributed here; `reports/reconciliation.md` §11 records how each licence was
established. To rebuild `data/canonical/` from the fetch and confirm it matches what is committed:

```bash
.venv/bin/python -I scripts/build_canonical.py
git diff --stat data/canonical
```

The fetch rewrites `manifest/fetch_log.json` and `manifest/manifest.json` with the new fetch times; the file
hashes in `manifest/manifest.csv` should come back unchanged.

## Licence of the upstream data

`data/canonical/` is a derivative of scaffold_eval and is redistributed under its licence, reproduced here as it
appears at `e7ec464`:

```
MIT License

Copyright (c) 2026 The Authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

The code, results, figures and paper in this repo are under the repo's own MIT licence (`LICENSE`). If you use
the data, cite the authors' paper and release as well as this study.
