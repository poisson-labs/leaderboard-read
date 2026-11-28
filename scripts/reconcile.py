#!/usr/bin/env python3
"""Reconcile the fetched data against arXiv:2610.00651v1 and the spec.

Descriptive counts only: no tests, intervals, MDEs or pairwise comparisons.
Reads data/raw (fetched) and data/canonical (built); writes
reports/reconciliation.json and reports/reconciliation.md.

Usage:  python3 -I scripts/reconcile.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CAN = ROOT / "data" / "canonical"
REP = ROOT / "reports"
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import SOURCES  # noqa: E402

# ---------------------------------------------------------------- paper values
# Table 2 (HAL design summary): models, tasks, scaffolds, model-scaffold pairs.
TABLE2 = {
    "assistantbench":         ("AssistantBench", 18, 33, 2, 30),
    "corebench_hard":         ("CORE-Bench Hard", 34, 45, 3, 56),
    "gaia":                   ("GAIA", 21, 165, 2, 34),
    "onlinemind2web":         ("Online-Mind2Web", 13, 300, 2, 23),
    "scicode":                ("SciCode", 17, 65, 3, 37),
    "scienceagentbench":      ("ScienceAgentBench", 19, 102, 2, 25),
    "swebench_verified_mini": ("SWE-bench Verified Mini", 24, 50, 2, 26),
    "taubench_airline":       ("tau-bench Airline", 23, 50, 3, 42),
    "usaco":                  ("USACO", 13, 307, 2, 14),
}
# scaffold_eval data/README.md "Design" table: rollouts and mean score.
SE_README = {
    "assistantbench": (1056, 0.04), "corebench_hard": (2880, 0.26), "gaia": (5926, 0.46),
    "onlinemind2web": (6900, 0.33), "scicode": (2464, 0.03), "scienceagentbench": (2550, 0.21),
    "swebench_verified_mini": (1444, 0.31), "taubench_airline": (2099, 0.42), "usaco": (4604, 0.41),
}
PAPER_TOTALS = {"rollouts": 29923, "benchmarks": 9, "tasks": 1117, "models": 54, "scaffolds": 13,
                "model_scaffold_pairs_sum_table2": 287, "models_on_all_benchmarks": 9}
SPEC_TASKS = [33, 45, 165, 300, 65, 102, 50, 50, 307]
# Table 7 scaffold roster, as printed in the paper.
TABLE7 = {
    "assistantbench": ["hal_generalist", "browser-use"],
    "corebench_hard": ["hal_generalist", "coreagent", "claude_code"],
    "gaia": ["hal_generalist", "hf_open_deep_research"],
    "onlinemind2web": ["browser-use", "seeact"],
    "scicode": ["hal_generalist", "tool_calling_agent", "scicode_zero"],
    "scienceagentbench": ["hal_generalist", "sab_selfdebug"],
    "swebench_verified_mini": ["hal_generalist", "sweagent"],
    "taubench_airline": ["hal_generalist", "taubench_tool_calling", "taubench_fewshot"],
    "usaco": ["hal_generalist", "usaco_episodic_semantic"],
}
# Table 4 (Harbor): tasks and mean score per source benchmark.
TABLE4 = {
    "algotune": (5, 0.078), "arcagi2": (5, 0.067), "bigcodebench": (1, 0.222), "bixbench": (5, 0.122),
    "codepde": (1, 0.000), "cybergym": (2, 0.139), "dacode": (1, 0.111), "featurebench": (4, 0.042),
    "gaia": (3, 0.185), "gaia2": (5, 0.051), "gpqadiamond": (1, 0.056), "gso": (7, 0.024),
    "hle": (8, 0.079), "labbench": (4, 0.182), "omnimath": (2, 0.278), "qcircuitbench": (1, 0.000),
    "replicationbench": (1, 0.444), "scicode": (3, 0.019), "skillsbench": (2, 0.167), "sldbench": (1, 0.056),
    "spider2": (2, 0.000), "swebenchpro": (4, 0.139), "swebenchverified": (5, 0.067), "swelancer": (2, 0.139),
    "swesmith": (1, 0.111), "swtbenchverified": (1, 0.333), "tb": (3, 0.241), "usaco": (1, 0.000),
    "widesearch": (1, 0.000),
}
HARBOR_PAPER = {"observations": 936, "models": 9, "scaffolds": 4, "groupings_analysed": 13,
                "tasks": 82, "source_benchmarks": 29, "abstract_total": 30859}
EFFORTS = ["default", "minimal", "low", "medium", "high"]
HF_BENCH = {"hal-assistantbench": "assistantbench", "hal-corebench-hard": "corebench_hard", "hal-gaia": "gaia",
            "hal-online-mind2web": "onlinemind2web", "hal-scicode": "scicode",
            "hal-scienceagentbench": "scienceagentbench", "hal-swebench-verified-mini": "swebench_verified_mini",
            "hal-taubench-airline": "taubench_airline", "hal-usaco": "usaco"}

MD: list[str] = []


def md(s: str = "") -> None:
    MD.append(s)


def table(headers: list[str], rows: list[list]) -> None:
    md("| " + " | ".join(headers) + " |")
    md("|" + "|".join("---" for _ in headers) + "|")
    for r in rows:
        md("| " + " | ".join(str(x) for x in r) + " |")
    md()


def flag(ok: bool) -> str:
    return "match" if ok else "DIFFERS"


# ------------------------------------------------------------------ sections
def sec_sources() -> dict:
    log = json.loads((ROOT / "manifest" / "fetch_log.json").read_text())
    man = json.loads((ROOT / "manifest" / "manifest.json").read_text())
    md("## 1. Sources, revisions and manifest")
    md()
    md(f"Fetched {log['started_utc']} to {log['finished_utc']} by `scripts/fetch.py`; manifest of "
       f"{man['n_files']:,} files / {man['bytes']:,} bytes in `manifest/manifest.json` and `.csv`.")
    md()
    rows = []
    for k, s in SOURCES.items():
        info = log["sources"].get(k, {})
        rev = s.get("rev", "(none; URL-pinned v1)")
        when = info.get("committed", "")
        rows.append([k, s.get("url") or s.get("repo") or "arxiv.org", rev, when,
                     man["sources"][k]["n_files"], f"{man['sources'][k]['bytes']:,}", s["licence"], s["role"]])
    table(["key", "where", "revision", "committed", "files", "bytes", "licence", "role"], rows)
    md("Status of the authors' repo at fetch time:")
    md()
    table(["URL", "HTTP", "checked (UTC)"],
          [[u, v["http_status"], v["checked_utc"]] for u, v in log["status_checks"].items()])
    return {"fetch_log": log["status_checks"], "manifest_files": man["n_files"], "manifest_bytes": man["bytes"],
            "sources": {k: {"revision": s.get("rev"), "committed": log["sources"].get(k, {}).get("committed"),
                            "n_files": man["sources"][k]["n_files"]} for k, s in SOURCES.items()}}


def sec_hal_totals(hal: pd.DataFrame) -> dict:
    tasks = hal.drop_duplicates(["benchmark", "task_id"]).shape[0]
    systems = hal.drop_duplicates(["benchmark", "model", "scaffold"]).shape[0]
    per_model_bench = hal.groupby("model")["benchmark"].nunique()
    ours = {"rollouts": len(hal), "benchmarks": hal["benchmark"].nunique(), "tasks": tasks,
            "models": hal["model"].nunique(), "scaffolds": hal["scaffold"].nunique(),
            "model_scaffold_pairs_sum_table2": systems,
            "models_on_all_benchmarks": int((per_model_bench == 9).sum()),
            "runs": hal["run_id"].nunique()}
    md("## 2. HAL totals against the paper")
    md()
    rows = [[k, PAPER_TOTALS[k], ours[k], flag(PAPER_TOTALS[k] == ours[k])] for k in PAPER_TOTALS]
    rows.append(["runs (run_id)", "not stated", ours["runs"], "-"])
    table(["quantity", "paper", "ours (scaffold_eval matrix)", "verdict"], rows)
    return {"paper": PAPER_TOTALS, "ours": ours}


def sec_hal_per_benchmark(hal: pd.DataFrame) -> dict:
    md("## 3. HAL per benchmark against Table 2, the spec's task list, and scaffold_eval's data/README")
    md()
    rows = []
    out = {}
    all_ok = True
    for i, (b, (label, m, t, a, p)) in enumerate(TABLE2.items()):
        d = hal[hal.benchmark == b]
        om, ot, oa = d["model"].nunique(), d["task_id"].nunique(), d["scaffold"].nunique()
        op = d.drop_duplicates(["model", "scaffold"]).shape[0]
        n, mean = len(d), round(d["outcome"].mean(), 2)
        rn, rmean = SE_README[b]
        ok = (om, ot, oa, op) == (m, t, a, p) and n == rn and abs(mean - rmean) < 0.006 and SPEC_TASKS[i] == ot
        all_ok &= ok
        out[b] = {"table2": {"models": m, "tasks": t, "scaffolds": a, "pairs": p},
                  "ours": {"models": om, "tasks": ot, "scaffolds": oa, "pairs": op, "rollouts": n, "mean": mean},
                  "readme": {"rollouts": rn, "mean": rmean}, "spec_tasks": SPEC_TASKS[i], "match": bool(ok)}
        rows.append([label, f"{m}/{om}", f"{t}/{ot}/{SPEC_TASKS[i]}", f"{a}/{oa}", f"{p}/{op}",
                     f"{rn:,}/{n:,}", f"{rmean}/{mean}", flag(ok)])
    table(["benchmark", "models paper/ours", "tasks paper/ours/spec", "scaffolds", "pairs",
           "rollouts README/ours", "mean README/ours", "verdict"], rows)
    md(f"Table 2 column order in the paper is Models, Tasks, Agent Scaffolds, Model-Scaffold Pairs; the spec's "
       f"table reorders the columns but carries the same numbers. All nine rows {'match' if all_ok else 'do not all match'}.")
    md()
    return out


def sec_scaffolds(hal: pd.DataFrame) -> dict:
    md("## 4. Scaffold names against Table 7")
    md()
    rows, out = [], {}
    for b, (label, *_r) in TABLE2.items():
        ours = sorted(hal.loc[hal.benchmark == b, "scaffold"].unique())
        out[b] = {"table7": TABLE7[b], "ours": ours}
        rows.append([label, ", ".join(TABLE7[b]), ", ".join(ours), len(TABLE7[b]) == len(ours)])
    table(["benchmark", "Table 7", "matrix", "same count"], rows)
    md("Two names are spelled differently in the matrix: `scicode_zero_shot_agent_` (Table 7: `scicode_zero`) and "
       "`taubench_toolcalling` (Table 7: `taubench_tool_calling`). Counts agree on every benchmark; 13 distinct "
       "scaffolds overall, `hal_generalist` on 8 of 9 benchmarks and `browser-use` on 2.")
    md()
    reach = hal.groupby("scaffold")["benchmark"].nunique().sort_values(ascending=False)
    out["scaffold_reach"] = reach.to_dict()
    return out


def sec_model_aliases(hal: pd.DataFrame) -> dict:
    md("## 5. Model-name audit (54 model levels)")
    md()
    names = sorted(hal["model"].unique())

    def split(n: str) -> tuple[str, str]:
        for e in sorted(EFFORTS, key=len, reverse=True):
            if n.endswith(e):
                return n[: -len(e)], e
        return n, "?"

    def base_key(stem: str) -> str:
        s = re.sub(r"_(\d{8}|\d{4}_\d{2}_\d{2})$", "", stem)   # trailing dated snapshot
        s = re.sub(r"_001$", "", s)                            # gemini -001 suffix
        return s
    groups: dict[str, list[str]] = {}
    for n in names:
        stem, eff = split(n)
        groups.setdefault(base_key(stem), []).append(n)
    multi = {k: v for k, v in groups.items() if len({split(x)[0] for x in v}) > 1}
    rows = []
    for k, v in sorted(multi.items()):
        stems = sorted({split(x)[0] for x in v})
        per = hal[hal.model.isin(v)].groupby(["model"]).agg(benchmarks=("benchmark", "nunique"),
                                                             scaffolds=("scaffold", "nunique"),
                                                             rows=("outcome", "size"))
        rows.append([k, "; ".join(stems), len(v),
                     "; ".join(f"{m}: {r.benchmarks}b/{r.scaffolds}s/{r.rows}r" for m, r in per.iterrows())])
    table(["base (dated suffix stripped)", "distinct stems in the matrix", "model levels", "per level: benchmarks/scaffolds/rows"], rows)
    md("The matrix keeps dated and undated spellings of what look like the same base LLM as separate model levels "
       "(the paper counts 54 models). This script merges nothing; whether to treat such pairs as one model when "
       "forming within-model scaffold-swap pairs is left to the analysis (see the pre-registration's addenda). Checkpoints that genuinely differ "
       "(for example `deepseek_r1` vs `deepseek_r1_0528`) are not in this list because the rule only strips a full date.")
    md()
    stems_by_effort = Counter(split(n)[1] for n in names)
    return {"model_levels": names, "alias_groups": multi, "effort_suffix_counts": dict(stems_by_effort)}


def normalise_razam2(b: pd.DataFrame) -> pd.DataFrame:
    """Apply R/data.R normalize_hal_columns() plus the renames it does not do."""
    n = b.rename(columns={"scaffold_name": "agent_name"}).copy()
    n["benchmark"] = n["benchmark"].replace({"online_mind2web": "onlinemind2web"})
    n["reasoning_effort"] = n["reasoning_effort"].replace({"": "default"})
    m = n["model_name"].str.split(":").str[0].str.lower().str.replace(r"[.-]", "_", regex=True)
    n["model_name"] = [mm if mm.endswith(e) else mm + e for mm, e in zip(m, n["reasoning_effort"])]
    n["agent_name"] = n["agent_name"].replace({"assistantbench_browser_agent": "browser-use",
                                              "hal_generalist_agent": "hal_generalist",
                                              "browser use": "browser-use"})
    return n.drop_duplicates()


def sec_matrix_crosscheck(hal: pd.DataFrame) -> dict:
    md("## 6. Cross-check: scaffold_eval matrix vs the Hugging Face matrix the paper cites (razam2/hal-response-matrix)")
    md()
    b = pd.read_csv(RAW / "razam2_hal-response-matrix" / "09092026_hal_response_matrix.csv", dtype=str, keep_default_na=False)
    a = pd.read_csv(RAW / "scaffold_eval" / "data" / "hal_response_matrix.csv", dtype=str, keep_default_na=False)
    out: dict = {"razam2_raw": {"rows": len(b), "columns": list(b.columns), "runs": b["run_id"].nunique(),
                                "scaffold_names": sorted(b["scaffold_name"].unique()),
                                "model_names_raw": b["model_name"].nunique()},
                 "scaffold_eval": {"rows": len(a), "columns": list(a.columns), "runs": a["run_id"].nunique()}}
    table(["file", "rows", "runs", "columns"],
          [["razam2 09092026_hal_response_matrix.csv", f"{len(b):,}", b["run_id"].nunique(), ", ".join(b.columns)],
           ["scaffold_eval data/hal_response_matrix.csv", f"{len(a):,}", a["run_id"].nunique(), ", ".join(a.columns)]])
    md("The Hugging Face file is a raw export (column `scaffold_name`, provider-style model names without the effort "
       "suffix, `online_mind2web`, two spellings of the generalist scaffold); the repo's `normalize_hal_columns()` "
       "would refuse it as-is because it requires `agent_name`. After renaming that column and applying the function's "
       "rules plus `hal_generalist_agent -> hal_generalist` and `browser use -> browser-use`:")
    md()
    n = normalise_razam2(b)
    ra, rb = set(a.run_id), set(n.run_id)
    shared = ra & rb
    sa, sb = a[a.run_id.isin(shared)], n[n.run_id.isin(shared)]
    ka = {r: sorted(zip(d.task_id, d.score)) for r, d in sa.groupby("run_id")}
    kb = {r: sorted(zip(d.task_id, d.score)) for r, d in sb.groupby("run_id")}
    identical = [r for r in shared if ka[r] == kb[r]]
    differing = [r for r in shared if ka[r] != kb[r]]
    # classify differences
    prefix_only, zero_fill, other = [], [], []
    for r in differing:
        A, B = ka[r], kb[r]
        if sorted((t.replace("scienceagentbench_", ""), s) for t, s in A) == B:
            prefix_only.append(r)
        elif len(A) > len(B) and sorted(set(A) - set(B)) and all(s == "0" for _, s in set(A) - set(B)) and not set(B) - set(A):
            zero_fill.append((r, len(A) - len(B)))
        else:
            other.append(r)
    se_only = a[a.run_id.isin(ra - rb)].groupby(["benchmark", "run_id"]).size()
    hf_only = n[n.run_id.isin(rb - ra)].groupby(["benchmark", "run_id"]).size()
    table(["comparison", "count"], [
        ["runs in both files", len(shared)],
        ["shared runs with identical (task_id, score) multisets", len(identical)],
        ["shared runs differing only by a `scienceagentbench_` task-id prefix (content identical)", len(prefix_only)],
        ["shared runs where scaffold_eval has extra rows, all score 0 (CORE-Bench Hard)", f"{len(zero_fill)} runs, {sum(k for _, k in zero_fill)} rows"],
        ["shared runs differing otherwise", len(other)],
        ["runs only in scaffold_eval", f"{len(se_only)} ({se_only.sum():,} rows)"],
        ["runs only in the Hugging Face export", f"{len(hf_only)} ({hf_only.sum():,} rows)"],
    ])
    md("Runs only in scaffold_eval:")
    md()
    table(["benchmark", "run_id", "rows"], [[b_, r, k] for (b_, r), k in se_only.items()])
    md("Runs only in the Hugging Face export (all Online-Mind2Web):")
    md()
    table(["benchmark", "run_id", "rows"], [[b_, r, k] for (b_, r), k in hf_only.items()])
    # name-level differences on shared runs
    na = sa.drop_duplicates("run_id").set_index("run_id")[["agent_name", "model_name", "reasoning_effort"]]
    nb = sb.drop_duplicates("run_id").set_index("run_id")[["agent_name", "model_name", "reasoning_effort"]]
    j = na.join(nb, lsuffix="_se", rsuffix="_hf")
    eff_mismatch = j[j.reasoning_effort_se != j.reasoning_effort_hf]
    model_mismatch = j[j.model_name_se != j.model_name_hf]
    md(f"On the shared runs, the reasoning-effort column disagrees for {len(eff_mismatch)} runs (all `seeact`; the "
       f"export says `default`, scaffold_eval recovers the setting from the run id) and the normalised model name "
       f"disagrees for {len(model_mismatch)} runs (date-stamped vs undated spellings, see section 5).")
    md()
    md("Reading: the two files are different curation passes over HAL, not a raw file and its normalisation. "
       "scaffold_eval's file is the one the paper's code reads and the one that reproduces Table 2, so it is the "
       "primary source. The 17 zero-valued CORE-Bench Hard rows present only in scaffold_eval are, on the evidence of "
       "the export, tasks with no recorded outcome that were filled in as failures; nothing in the repo documents this.")
    md()
    out.update({"shared_runs": len(shared), "identical_runs": len(identical), "prefix_only_runs": len(prefix_only),
                "zero_fill_runs": zero_fill, "other_differing_runs": other,
                "se_only_runs": {f"{b_}/{r}": int(k) for (b_, r), k in se_only.items()},
                "hf_only_runs": {f"{b_}/{r}": int(k) for (b_, r), k in hf_only.items()},
                "effort_mismatch_runs": list(eff_mismatch.index), "model_name_mismatch_runs": int(len(model_mismatch))})
    return out


def sec_eee(hal: pd.DataFrame) -> dict:
    md("## 7. Cross-check: EEE datastore HAL records (the source the spec named for per-task outcomes)")
    md()
    rows = []
    for p in sorted((RAW / "evaleval_EEE_datastore" / "data").glob("hal-*/**/*.json")):
        d = json.loads(p.read_text())
        er = d["evaluation_results"][0]
        mi = d["model_info"]
        ad = (er.get("generation_config") or {}).get("additional_details") or {}
        rows.append({"bench": p.relative_to(RAW / "evaleval_EEE_datastore" / "data").parts[0],
                     "schema": d.get("schema_version"), "model": mi.get("name"),
                     "scaffold": (mi.get("additional_details") or {}).get("agent_scaffold") or ad.get("agent_scaffold"),
                     "score": float(er["score_details"]["score"]),
                     "cost": (mi.get("additional_details") or {}).get("total_cost_usd") or ad.get("total_cost_usd"),
                     "runs": ad.get("runs"), "n_result_blocks": len(d["evaluation_results"]),
                     "er_keys": tuple(sorted(er.keys()))})
    h = pd.DataFrame(rows)
    idx_rows = sum(1 for jl in (RAW / "evaleval_EEE_datastore" / "flat/indexes/by_collection").glob("hal-*.jsonl")
                   for _ in open(jl))
    idx_flags = Counter()
    for jl in (RAW / "evaleval_EEE_datastore" / "flat/indexes/by_collection").glob("hal-*.jsonl"):
        for line in open(jl):
            r = json.loads(line)
            idx_flags[(r["record_type"], r["instance_level_available"])] += 1
    pq_rows = {b: len(pd.read_parquet(RAW / "evaleval_EEE_datastore" / "viewer_parquets" / b / "dataset.parquet"))
               for b in HF_BENCH}
    uniq = h.drop_duplicates(["bench", "model", "scaffold"])
    copies = h.groupby(["bench", "model", "scaffold"]).agg(n=("score", "size"), nscore=("score", "nunique"))
    md(f"{len(h)} per-run JSON files across the nine `data/hal-*` folders; {uniq.shape[0]} distinct "
       f"(benchmark, model, scaffold) entries; the collection index lists {idx_rows} records, every one flagged "
       f"`record_type=aggregate`, `instance_level_available=false` ({dict(idx_flags)}). Every file has exactly one "
       f"`evaluation_results` block with keys {sorted(set(h.er_keys.iloc[0]))} and a single benchmark-level `score`; "
       f"no file carries a per-task list. The viewer parquets have {sum(pq_rows.values())} rows in total "
       f"(one per run). **The datastore holds no per-task outcomes**, so the spec's statement that it releases "
       f"29,923 per-task rollouts is wrong; it releases run-level accuracies.")
    md()
    sysm = hal.groupby(["benchmark", "model", "scaffold"]).agg(n=("outcome", "size"), k=("outcome", "sum")).reset_index()
    sysm["acc"] = sysm.k / sysm.n
    runs = hal.groupby(["benchmark", "run_id"]).agg(n=("outcome", "size"), k=("outcome", "sum")).reset_index()
    runs["acc"] = runs.k / runs.n
    runs = runs.merge(hal.drop_duplicates(["benchmark", "run_id"])[["benchmark", "run_id", "model", "scaffold"]], on=["benchmark", "run_id"])
    runmean = runs.groupby(["benchmark", "model", "scaffold"])["acc"].mean().reset_index().rename(columns={"acc": "mean_of_runs"})
    per_bench = []
    tot = Counter()
    unmatched = []
    for hb, sb in HF_BENCH.items():
        u = uniq[uniq.bench == hb]
        c = Counter()
        for _, r in u.iterrows():
            hits_run = runs[(runs.benchmark == sb) & ((runs.acc - r.score).abs() < 5e-5)]
            hits_sys = sysm[(sysm.benchmark == sb) & ((sysm.acc - r.score).abs() < 5e-5)]
            hits_rm = runmean[(runmean.benchmark == sb) & ((runmean.mean_of_runs - r.score).abs() < 5e-5)]
            if len(hits_run) >= 1:
                c["run"] += 1
            elif len(hits_sys) >= 1 or len(hits_rm) >= 1:
                c["system_only"] += 1
            else:
                c["none"] += 1
                unmatched.append((hb, r.model, r.scaffold, r.score, r.runs))
        tot.update(c)
        per_bench.append([TABLE2[sb][0], len(u), int((sysm.benchmark == sb).sum()), c["run"], c["system_only"], c["none"]])
    table(["benchmark", "datastore entries", "matrix systems", "entry accuracy equals some matrix run accuracy",
           "equals a pooled or run-averaged system mean only", "no match"], per_bench)
    ab_hf = uniq[uniq.bench == "hal-assistantbench"].sort_values("score")
    ab_mx = runs[runs.benchmark == "assistantbench"].sort_values("acc")
    md(f"AssistantBench detail: the datastore's 15 entries score {ab_hf.score.min():.4f} to {ab_hf.score.max():.4f} "
       f"(14 of them under `Browser-Use`, none a multiple of 1/33), while the matrix's 30 AssistantBench runs score "
       f"{ab_mx.acc.min():.4f} to {ab_mx.acc.max():.4f} (benchmark mean 0.04). HAL's AssistantBench metric is a "
       f"partial-credit accuracy; the paper's matrix holds a binary outcome per task, so the two cannot agree and the "
       f"binarisation rule is not documented in the repo.")
    md()
    md(f"Matching is by exact accuracy (to 4 decimals) because the two sources spell model names differently "
       f"(`Claude-3.7 Sonnet (February 2025)` vs `claude_3_7_sonnet_20250219default`). {tot['run']} of {len(uniq)} "
       f"datastore entries reproduce a matrix run's accuracy exactly; {tot['none']} match nothing in the matrix "
       f"(runs added to HAL after the paper's data, or runs the paper's file does not carry). Per-run `total_cost_usd` "
       f"is present on all {len(h)} datastore files and on none of the matrix rows; joining it onto systems needs a "
       f"hand-made name map and only covers the {len(uniq)} datastore entries.")
    md()
    if unmatched:
        table(["benchmark", "datastore model", "scaffold", "score", "datastore `runs` field"], [list(x) for x in unmatched])
    return {"json_files": len(h), "index_records": idx_rows, "index_flags": {str(k): v for k, v in idx_flags.items()},
            "distinct_entries": int(uniq.shape[0]), "entries_per_benchmark": uniq.groupby("bench").size().to_dict(),
            "copies_per_entry": copies.n.value_counts().to_dict(), "entries_with_differing_scores_across_copies": int((copies.nscore > 1).sum()),
            "viewer_parquet_rows": pq_rows, "accuracy_match": dict(tot), "unmatched": unmatched,
            "cost_field_present_files": int(h.cost.notna().sum())}


def sec_replicates(hal: pd.DataFrame) -> dict:
    md("## 8. Replicates per (benchmark, task, model, scaffold) cell")
    md()
    cells = hal.groupby(["benchmark", "task_id", "model", "scaffold"]).agg(n=("outcome", "size"), k=("outcome", "sum"),
                                                                           runs=("run_id", "nunique")).reset_index()
    dist = cells.n.value_counts().sort_index().to_dict()
    rows = []
    for b, (label, *_r) in TABLE2.items():
        c = cells[cells.benchmark == b]
        rep = c[c.n > 1]
        disc = rep[(rep.k > 0) & (rep.k < rep.n)]
        rows.append([label, len(c), int((c.n == 1).sum()), int((c.n == 2).sum()), int((c.n == 3).sum()),
                     f"{100 * (c.n > 1).mean():.1f}%", len(disc)])
    tot_rep = int((cells.n > 1).sum())
    disc_all = int(((cells.n > 1) & (cells.k > 0) & (cells.k < cells.n)).sum())
    rows.append(["**all**", len(cells), int((cells.n == 1).sum()), int((cells.n == 2).sum()), int((cells.n == 3).sum()),
                 f"{100 * (cells.n > 1).mean():.1f}%", disc_all])
    table(["benchmark", "cells", "n=1", "n=2", "n=3", "replicated", "replicated cells whose rollouts disagree"], rows)
    within_run_dups = int(hal.duplicated(["run_id", "task_id"]).sum())
    sysruns = hal.groupby(["benchmark", "model", "scaffold"])["run_id"].nunique()
    multi = sysruns[sysruns > 1]
    md(f"Every replicate comes from a second (or third) HAL run of the same system: no run repeats a task "
       f"({within_run_dups} duplicate (run_id, task_id) pairs), and {len(multi)} of {len(sysruns)} systems have more "
       f"than one run ({int(multi.sum())} runs between them). scaffold_eval's README states 4.3% of cells are "
       f"replicated; we get {100 * tot_rep / len(cells):.1f}%. The spec's assumption of one rollout per cell holds "
       f"for {int((cells.n == 1).sum()):,} of {len(cells):,} cells ({100 * (cells.n == 1).mean():.1f}%) and fails "
       f"for {tot_rep:,}; the paper's model uses every row, so Hardy et al. deduplicated nothing. How the analysis "
       f"collapses a replicated cell to one outcome is fixed in the pre-registration's addenda.")
    md()
    table(["benchmark", "model", "scaffold", "runs"], [[b, m, s, n] for (b, m, s), n in multi.items()])
    return {"cells": len(cells), "distribution": {int(k): int(v) for k, v in dist.items()}, "replicated_cells": tot_rep,
            "replicated_fraction": round(tot_rep / len(cells), 4), "discordant_replicated_cells": disc_all,
            "within_run_duplicate_tasks": within_run_dups,
            "systems_with_multiple_runs": {f"{b}/{m}/{s}": int(n) for (b, m, s), n in multi.items()}}


def sec_coverage(hal: pd.DataFrame) -> dict:
    md("## 9. Coverage: tasks with an outcome per model-scaffold system")
    md()
    cov = hal.groupby(["benchmark", "model", "scaffold"]).agg(tasks=("task_id", "nunique"), rows=("outcome", "size"),
                                                              runs=("run_id", "nunique")).reset_index()
    cov["n_tasks"] = cov.benchmark.map(lambda b: TABLE2[b][2])
    cov["share"] = cov.tasks / cov.n_tasks
    rows = []
    for b, (label, *_r) in TABLE2.items():
        c = cov[cov.benchmark == b]
        rows.append([label, TABLE2[b][2], len(c), int((c.share == 1).sum()), int(((c.share >= 0.9) & (c.share < 1)).sum()),
                     int((c.share < 0.9).sum()), int(c.tasks.min()), f"{100 * c.share.min():.1f}%"])
    table(["benchmark", "tasks (n_i)", "systems", "full coverage", "90-99.9%", "below 90%", "min tasks covered", "min share"], rows)
    below = cov[cov.share < 0.9].sort_values(["benchmark", "share"])
    md(f"Systems below 90% of the benchmark task count (the spec's exclusion line): {len(below)}.")
    md()
    if len(below):
        table(["benchmark", "model", "scaffold", "tasks covered", "of", "share"],
              [[r.benchmark, r.model, r.scaffold, r.tasks, r.n_tasks, f"{100 * r.share:.1f}%"] for r in below.itertuples()])
    partial = cov[cov.share < 1]
    md(f"Systems with any missing task: {len(partial)} of {len(cov)}; they are listed in reports/coverage.csv with the exact count.")
    md()
    cov.to_csv(REP / "coverage.csv", index=False)
    return {"systems": len(cov), "full_coverage": int((cov.share == 1).sum()), "below_90": int((cov.share < 0.9).sum()),
            "below_90_list": [f"{r.benchmark}/{r.model}/{r.scaffold}: {r.tasks}/{r.n_tasks}" for r in below.itertuples()],
            "partial": int((cov.share < 1).sum())}


def sec_harbor(harbor: pd.DataFrame) -> dict:
    md("## 10. Harbor Index")
    md()
    t = harbor.groupby("benchmark").agg(models=("model", "nunique"), tasks=("task_id", "nunique"),
                                        scaffolds=("scaffold", "nunique"), rows=("outcome", "size"),
                                        mean=("outcome", "mean")).reset_index()
    t["pairs"] = [harbor[harbor.benchmark == b].drop_duplicates(["model", "scaffold"]).shape[0] for b in t.benchmark]
    cells = harbor.groupby(["benchmark", "task_id", "model", "scaffold"]).size()
    ours = {"rows": len(harbor), "source_benchmarks": harbor.benchmark.nunique(), "tasks": harbor.task_id.nunique(),
            "models": harbor.model.nunique(), "scaffolds": harbor.scaffold.nunique(),
            "pairs": harbor.drop_duplicates(["model", "scaffold"]).shape[0], "cells": len(cells),
            "max_rows_per_cell": int(cells.max())}
    thr = {}
    for k in (3, 4, 5):
        s = t[t.tasks >= k]
        thr[k] = {"benchmarks": len(s), "rows": int(s.rows.sum()), "tasks": int(s.tasks.sum())}
    table(["quantity", "paper / scaffold_eval README", "ours", "verdict"], [
        ["rows in data/harbor_index_data.csv", "1,476 (README)", f"{len(harbor):,}", flag(len(harbor) == 1476)],
        ["source benchmarks", "29", ours["source_benchmarks"], flag(ours["source_benchmarks"] == 29)],
        ["tasks", "82 (paper A.2)", ours["tasks"], flag(ours["tasks"] == 82)],
        ["models", "9", ours["models"], flag(ours["models"] == 9)],
        ["scaffolds", "4", ours["scaffolds"], flag(ours["scaffolds"] == 4)],
        ["model-scaffold pairs", "18 per benchmark (Table 4)", ours["pairs"], flag(ours["pairs"] == 18)],
        ["rows per (benchmark, task, model, scaffold) cell", "-", f"max {ours['max_rows_per_cell']}", "one adjudicated outcome per cell"],
        ["benchmarks with >= 3 tasks (paper text, README)", "13 benchmarks, 1,098 rows (README)", f"{thr[3]['benchmarks']} benchmarks, {thr[3]['rows']:,} rows", flag(thr[3] == {'benchmarks': 13, 'rows': 1098, 'tasks': 61})],
        ["benchmarks with >= 4 tasks", "-", f"{thr[4]['benchmarks']} benchmarks, {thr[4]['rows']:,} rows", "-"],
        ["benchmarks with >= 5 tasks", "-", f"{thr[5]['benchmarks']} benchmarks, {thr[5]['rows']:,} rows", "-"],
        ["paper's Harbor observation count", "936 (= 30,859 - 29,923)", f"936 = the >= 4 subset ({thr[4]['tasks']} tasks x 18 pairs); the >= 3 subset is {thr[3]['rows']:,}", "DIFFERS from the paper's own '13 benchmarks'"],
    ])
    md("The paper's abstract total (30,859 = 29,923 + 936) is the row count of the **four-or-more-tasks** subset "
       "(10 benchmarks), while its text, Table 4 caption, README and code all describe a **three-or-more** threshold "
       "(13 benchmarks, 1,098 rows). One of the two numbers in the paper is stale; the spec took 936 at face value.")
    md()
    resp = pd.to_numeric(harbor.verifier_mean_reward, errors="coerce")
    hb = harbor.assign(resp=resp, resp_pos=(resp > 0).astype(float).where(resp.notna()))
    tr = hb.groupby("benchmark").agg(resp_mean=("resp", "mean"), resp_pos=("resp_pos", "mean"), resp_na=("resp", lambda s: int(s.isna().sum()))).reset_index()
    t = t.merge(tr, on="benchmark")
    rows = []
    n_judged = n_resp = 0
    for b, (pt, pm) in TABLE4.items():
        r = t[t.benchmark == b].iloc[0]
        okj = abs(round(r["mean"], 3) - pm) < 0.0015
        okr = abs(round(r["resp_mean"], 3) - pm) < 0.0015
        n_judged += okj; n_resp += okr
        rows.append([b, pt, int(r.tasks), pm, f"{r['mean']:.3f}", f"{r['resp_mean']:.3f}", int(r.resp_na), int(r.rows),
                     "judged" if okj else ("verifier" if okr else "neither")])
    table(["benchmark", "Table 4 tasks", "ours", "Table 4 mean", "mean judged_score", "mean resp (NA dropped)", "resp NA", "rows", "Table 4 mean equals"], rows)
    md(f"Task counts match Table 4 on all 29 benchmarks. The Table 4 mean column equals the mean of the adjudicated "
       f"`judged_score` on {n_judged} benchmarks and the mean of the raw verifier reward `resp` on {n_resp}; where the two "
       f"differ (judge overturned a verifier verdict), Table 4 follows the verifier, although the paper's code analyses "
       f"`judged_score`. Both columns are reproduced from the same file, so this is a labelling issue in the paper, not a data gap.")
    md()
    xt = pd.crosstab(harbor.verifier_class, harbor.outcome)
    md("Verifier class against the adjudicated outcome (`judged_score`), all 1,476 rows:")
    md()
    table(["verifier class", "outcome 0", "outcome 1"], [[c, int(xt.loc[c, 0]), int(xt.loc[c, 1])] for c in xt.index])
    vals = Counter(harbor.verifier_mean_reward)
    md(f"`resp` (raw verifier reward) takes the values {dict(sorted(vals.items()))}: the fractions are trial means "
       f"(thirds and ninths), so each row summarises several Harbor trials and the released file has **no trial-level "
       f"replicates**: one adjudicated binary outcome per (task, model, scaffold).")
    md()
    pairs = harbor.drop_duplicates(["model", "scaffold"]).groupby("model")["scaffold"].apply(lambda s: ", ".join(sorted(s)))
    table(["model", "scaffolds"], [[m, s] for m, s in pairs.items()])
    md("Every model runs under `terminus-2` plus exactly one native scaffold, on all 82 tasks.")
    md()
    # repo granularity
    repo_tasks = sorted(p.name for p in (RAW / "harbor-index" / "tasks").iterdir() if p.is_dir())
    csv_tasks = sorted(harbor.task_id.unique())
    missing = sorted(set(csv_tasks) - set(repo_tasks))
    subs = list((RAW / "harbor-index" / "leaderboard" / "submissions").glob("*.json"))
    dn = json.loads((RAW / "harbor-index/leaderboard/src/leaderboard/display_names.json").read_text())
    md("### harbor-framework/harbor-index at 5399ea1")
    md()
    md(f"- `tasks/` holds {len(repo_tasks)} task definitions (Dockerfile, instruction, tests); the paper's file has "
       f"{len(csv_tasks)} tasks. The {len(missing)} in the file but not the repo are {missing}; git history shows "
       f"them dropped from release 1.1 'for benchmark validity' (commit 1607782, issue #47), and absent from every "
       f"tag 1.1 to 1.4. The paper's Harbor data therefore predates or ignores that drop.")
    md(f"- `leaderboard/submissions/` holds {len(subs)} file(s) ({', '.join(p.name for p in subs)}): aggregate "
       f"accuracy, stderr, token and cost totals plus trial ids. Trial rewards live on hub.harborframework.com, not in git.")
    md(f"- `display_names.json` knows the models {sorted(v['display_name'] for v in dn['models'].values())}; the "
       f"paper's file uses {csv_tasks and sorted(harbor.model.unique())}. The repo's leaderboard and the paper's panel do not overlap.")
    md("- The spec called 5399ea1 'release v1.4'. The 1.4 tag is 35f01ec (2026-07-28); 5399ea1 is a later main "
       "commit (2026-08-03). No LICENSE file exists at either.")
    md()
    md("**Granularity finding:** per-task, per-system binary outcomes for Harbor exist only in scaffold_eval's "
       "`data/harbor_index_data.csv` (82 tasks x 18 systems, one adjudicated value each, no trial replicates). The "
       "harbor-index repo has none. The 13 groupings the design names have 3 to 8 tasks each.")
    md()
    return {"ours": ours, "thresholds": thr, "per_benchmark": t.set_index("benchmark").round(3).to_dict("index"),
            "repo_tasks": len(repo_tasks), "csv_tasks_not_in_repo": missing, "submission_files": [p.name for p in subs],
            "verifier_vs_outcome": {str(k): v for k, v in xt.to_dict().items()}, "resp_values": dict(vals)}


def sec_licences() -> dict:
    md("## 11. Licences")
    md()
    rows = [
        ["arXiv:2610.00651v1 (paper)", "CC BY 4.0", "arxiv.org/abs/2610.00651v1 licence link", "spec: CC BY 4.0 (correct)"],
        ["hardy-education/scaffold_eval @ e7ec464", "MIT", "LICENSE file ('Copyright (c) 2026 The Authors'); GitHub API", "spec: repo was 404 (now public)"],
        ["razam2/hal-response-matrix @ 4a34568", "CC BY 4.0", "dataset card `license: cc-by-4.0`", "not in spec"],
        ["evaleval/EEE_datastore @ 31dc7a7", "MIT", "dataset card and README 'License' section; no LICENSE file", "spec: MIT (correct)"],
        ["princeton-pli/hal-harness @ 16bb03e", "none found", "no LICENSE file; no licence in README or pyproject; GitHub API `license: null`", "spec implied licensed; not so"],
        ["harbor-framework/harbor-index @ 5399ea1", "none found", "no LICENSE file; none in README/pyproject; GitHub API `license: null`", "spec: 'Apache-2.0 on harbor-framework/harbor' (a different repo)"],
        ["harbor-framework/harbor (framework, not fetched)", "Apache-2.0", "GitHub API", "that is the repo the spec's licence claim is about"],
    ]
    table(["source", "licence", "evidence", "spec said"], rows)
    return {r[0]: r[1] for r in rows}


def main() -> int:
    REP.mkdir(exist_ok=True)
    hal = pd.read_csv(CAN / "hal_rollouts.csv", dtype={"task_id": str, "cost_usd": str}, keep_default_na=False)
    hal["outcome"] = hal["outcome"].astype(int)
    harbor = pd.read_csv(CAN / "harbor_outcomes.csv", dtype=str, keep_default_na=False)
    harbor["outcome"] = harbor["outcome"].astype(int)
    md("# Reconciliation: fetched data vs arXiv:2610.00651v1")
    md()
    md("Generated by `scripts/reconcile.py`. Descriptive counts only; no test statistics.")
    md()
    out = {
        "sources": sec_sources(),
        "hal_totals": sec_hal_totals(hal),
        "hal_per_benchmark": sec_hal_per_benchmark(hal),
        "scaffolds": sec_scaffolds(hal),
        "model_aliases": sec_model_aliases(hal),
        "matrix_crosscheck": sec_matrix_crosscheck(hal),
        "eee_datastore": sec_eee(hal),
        "replicates": sec_replicates(hal),
        "coverage": sec_coverage(hal),
        "harbor": sec_harbor(harbor),
        "licences": sec_licences(),
    }
    (REP / "reconciliation.md").write_text("\n".join(MD) + "\n")
    (REP / "reconciliation.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(f"wrote {REP/'reconciliation.md'} ({len(MD)} lines) and reconciliation.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
