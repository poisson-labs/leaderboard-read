# Canonical tables

Built by `scripts/build_canonical.py` from `data/raw/scaffold_eval` at
`e7ec46439b68badb3f87e55230bcf128c76a992a` (the authors' repo for arXiv:2610.00651v1). One row per source row;
nothing deduplicated, filtered, renamed or padded. `source_row` is the 0-based
data-row index in the named CSV (add 2 for the 1-based line number including
the header).

## hal_rollouts.csv (29,923 rows)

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
| cell_n | number of rollouts in that cell (1 for 95.7% of cells) |

## harbor_outcomes.csv (1,476 rows)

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
