#!/usr/bin/env python3
"""Build the canonical rollout tables from the fetched sources.

Primary source for both tables is the authors' repo (scaffold_eval at the
pinned revision), because it is the file the paper's own code reads. Nothing is
deduplicated, filtered, renamed or padded here: every source row becomes one
canonical row with a pointer back to it. Collapsing replicated cells is left
to the analysis (lbread.data), not done here.

Outputs (committed):
  data/canonical/hal_rollouts.csv      29,923 rows expected
  data/canonical/harbor_outcomes.csv    1,476 rows expected
  data/canonical/README.md              column documentation

Usage:  python3 -I scripts/build_canonical.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "canonical"

sys.path.insert(0, str(ROOT / "scripts"))
from fetch import SOURCES  # noqa: E402

SE_REV = SOURCES["scaffold_eval"]["rev"]
HAL_CSV = RAW / "scaffold_eval" / "data" / "hal_response_matrix.csv"
HARBOR_CSV = RAW / "scaffold_eval" / "data" / "harbor_index_data.csv"

# Paper display names (Table 2) and task counts, keyed by the slug the matrix uses.
BENCHMARKS = {
    "assistantbench":         ("AssistantBench", 33),
    "corebench_hard":         ("CORE-Bench Hard", 45),
    "gaia":                   ("GAIA", 165),
    "onlinemind2web":         ("Online-Mind2Web", 300),
    "scicode":                ("SciCode", 65),
    "scienceagentbench":      ("ScienceAgentBench", 102),
    "swebench_verified_mini": ("SWE-bench Verified Mini", 50),
    "taubench_airline":       ("tau-bench Airline", 50),
    "usaco":                  ("USACO", 307),
}


def build_hal() -> pd.DataFrame:
    df = pd.read_csv(HAL_CSV, dtype=str, keep_default_na=False)
    df.insert(0, "source_row", range(len(df)))  # 0-based data row in the CSV
    unknown = set(df["benchmark"]) - set(BENCHMARKS)
    if unknown:
        raise SystemExit(f"unexpected benchmark slug(s): {sorted(unknown)}")
    if not set(df["score"]) <= {"0", "1"}:
        raise SystemExit("non-binary score in HAL matrix")
    out = pd.DataFrame({
        "benchmark": df["benchmark"],
        "benchmark_label": df["benchmark"].map(lambda b: BENCHMARKS[b][0]),
        "task_id": df["task_id"],
        "model": df["model_name"],
        "scaffold": df["agent_name"],
        "reasoning_effort": df["reasoning_effort"],
        "outcome": df["score"].astype(int),
        "run_id": df["run_id"],
        "cost_usd": "",  # no per-rollout cost in any released source; see reports/
        "source": f"scaffold_eval@{SE_REV[:12]}:data/hal_response_matrix.csv",
        "source_row": df["source_row"],
    })
    cell = ["benchmark", "task_id", "model", "scaffold"]
    out["cell_replicate"] = out.groupby(cell, sort=False).cumcount()
    out["cell_n"] = out.groupby(cell, sort=False)["outcome"].transform("size")
    return out


def build_harbor() -> pd.DataFrame:
    df = pd.read_csv(HARBOR_CSV, dtype=str, keep_default_na=False)
    df.insert(0, "source_row", range(len(df)))
    if not set(df["judged_score"]) <= {"0", "1"}:
        raise SystemExit("non-binary judged_score in Harbor file")
    out = pd.DataFrame({
        "benchmark": df["benchmark"],
        "task_id": df["task_id"],
        "model": df["model"],
        "scaffold": df["agent"],
        "outcome": df["judged_score"].astype(int),
        "verifier_class": df["outcome"],
        "verifier_mean_reward": df["resp"],
        "domain": df["domain"],
        "cost_usd": "",
        "source": f"scaffold_eval@{SE_REV[:12]}:data/harbor_index_data.csv",
        "source_row": df["source_row"],
    })
    cell = ["benchmark", "task_id", "model", "scaffold"]
    out["cell_replicate"] = out.groupby(cell, sort=False).cumcount()
    out["cell_n"] = out.groupby(cell, sort=False)["outcome"].transform("size")
    return out


README = """# Canonical tables

Built by `scripts/build_canonical.py` from `data/raw/scaffold_eval` at
`{rev}` (the authors' repo for arXiv:2610.00651v1). One row per source row;
nothing deduplicated, filtered, renamed or padded. `source_row` is the 0-based
data-row index in the named CSV (add 2 for the 1-based line number including
the header).

## hal_rollouts.csv ({n_hal} rows)

| column | meaning |
|---|---|
| benchmark | slug as used in the matrix (`assistantbench`, `corebench_hard`, ...) |
| benchmark_label | display name as in the paper's Table 2 |
| task_id | task id, unique within a benchmark only |
| model | base LLM with reasoning effort appended, exactly as in the matrix (the paper's model facet) |
| scaffold | agent scaffold, exactly as in the matrix (`agent_name`) |
| reasoning_effort | the effort setting the matrix carries (`default`, `low`, `medium`, `high`, `minimal`) |
| outcome | 1 = task solved, 0 = not solved (`score`) |
| run_id | HAL run the rollout came from |
| cost_usd | empty: no released source carries per-rollout cost (run-level totals exist in the EEE datastore aggregates; see reports/) |
| source | `scaffold_eval@<rev>:<file>` |
| source_row | 0-based row in that file |
| cell_replicate | 0-based order of this rollout within its (benchmark, task, model, scaffold) cell, by source_row |
| cell_n | number of rollouts in that cell (1 for {pct1}% of cells) |

## harbor_outcomes.csv ({n_harbor} rows)

| column | meaning |
|---|---|
| benchmark | Harbor source benchmark (grouping) |
| task_id | Harbor task name |
| model | LLM display name as in the file |
| scaffold | agent (`terminus-2`, `claude-code`, `codex`, `gemini-cli`) |
| outcome | adjudicated binary outcome (`judged_score`), the paper's measure of success |
| verifier_class | verifier-vs-judge class (`TP`, `TN`, `FP`, `FN`) |
| verifier_mean_reward | raw verifier reward (`resp`), fractional where it averages trials; `NA` as in the file |
| domain | Harbor domain |
| cost_usd | empty |
| source, source_row, cell_replicate, cell_n | as above |
"""


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    hal = build_hal()
    harbor = build_harbor()
    hal.to_csv(OUT / "hal_rollouts.csv", index=False)
    harbor.to_csv(OUT / "harbor_outcomes.csv", index=False)
    pct1 = round(100 * (hal.drop_duplicates(["benchmark", "task_id", "model", "scaffold"])["cell_n"] == 1).mean(), 1)
    (OUT / "README.md").write_text(README.format(rev=SE_REV, n_hal=f"{len(hal):,}",
                                                 n_harbor=f"{len(harbor):,}", pct1=pct1))
    summary = {"hal_rows": len(hal), "harbor_rows": len(harbor),
               "hal_cells": int(hal.drop_duplicates(["benchmark", "task_id", "model", "scaffold"]).shape[0]),
               "source_rev": SE_REV}
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
