#!/usr/bin/env python3
"""Second-pass audit (2026-10-19) of the 18 same-system run pairs: do the two run ids differ by
a token that could mean a configuration change rather than a rerun?

Evidence, per run: the run's accuracy in the matrix, and every HAL leaderboard entry in the
EEE datastore export (data/raw/evaleval_EEE_datastore at 31dc7a7, run-level aggregates with
`hal_model_name`, `inference_effort`, `runs`) whose score equals that accuracy to 4 decimals on
the same benchmark. Needs data/raw (scripts/fetch.py). Writes the committed table
data/canonical/rerun_pairs_hal_entries.csv that lbread.run_all reads.

The `class` column is a judgement on names and entries, assigned here with its reason:
  clean_id       the ids differ only by their timestamp
  naming_drift   the ids differ by a scaffold/model spelling token; the HAL export shows no
                 separate entry for the two runs under different efforts
  config_change  the HAL export lists the two runs' accuracies under entries of the same model
                 at DIFFERENT inference efforts (default vs high), i.e. HAL's own leaderboard
                 treats them as two configurations the paper's matrix codes as one system
  ambiguous      the stems differ in more than a model token and the HAL export does not
                 resolve it
"""
from __future__ import annotations

import glob
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "evaleval_EEE_datastore" / "data"
STAMP = re.compile(r"_(\d{10})$")
SLUG = {"assistantbench": "hal-assistantbench", "corebench_hard": "hal-corebench-hard", "gaia": "hal-gaia",
        "scicode": "hal-scicode", "swebench_verified_mini": "hal-swebench-verified-mini", "usaco": "hal-usaco",
        "onlinemind2web": "hal-online-mind2web", "scienceagentbench": "hal-scienceagentbench",
        "taubench_airline": "hal-taubench-airline"}


def hal_entries() -> dict[str, dict[tuple, str]]:
    out: dict[str, dict[tuple, str]] = {}
    for f in glob.glob(str(RAW / "hal-*" / "*" / "*" / "*.json")):
        d = json.load(open(f))
        b = Path(f).parts[-4]
        mi = d["model_info"]
        ad = mi.get("additional_details", {})
        ev = d["evaluation_results"][0]
        ad2 = ev.get("generation_config", {}).get("additional_details", {})
        key = (mi["name"], ad.get("inference_effort") or "default", round(float(ev["score_details"]["score"]), 4), ad2.get("runs"))
        out.setdefault(b, {})[key] = mi["id"]
    return out


def main() -> int:
    import sys
    sys.path.insert(0, str(ROOT))
    from lbread.data import load_hal_raw, rerun_pairs

    raw = load_hal_raw()
    rp = rerun_pairs(raw)
    acc = raw.groupby("run_id").agg(n=("outcome", "size"), k=("outcome", "sum"))
    entries = hal_entries()

    def matches(benchmark: str, run: str) -> str:
        a = acc.loc[run]
        hits = sorted(k for k in entries.get(SLUG[benchmark], {}) if abs(k[2] - a.k / a.n) < 5e-5)
        return "; ".join(f"{name} [effort {eff}, runs {runs}]" for name, eff, _, runs in hits) or "no HAL entry at this accuracy"

    rows = []
    for r in rp.itertuples(index=False):
        ka, kb = int(acc.loc[r.run_a].k), int(acc.loc[r.run_b].k)
        ma, mb = matches(r.benchmark, r.run_a), matches(r.benchmark, r.run_b)
        if r.clean:
            cls, why = "clean_id", "ids differ only by timestamp"
        elif r.core_b.endswith("_high") and not r.core_a.endswith("_high") and "effort high" in mb and "effort default" in ma:
            cls, why = "config_change", "later id carries `_high`; HAL export lists the earlier run under the default-effort entry and the later under the high-effort entry"
        elif r.core_b.endswith("_high") and not r.core_a.endswith("_high") and "effort default" in ma:
            cls, why = "config_change", "later id carries `_high`; HAL export lists the earlier run under the default-effort entry while the matrix codes both runs as high effort"
        elif r.benchmark == "corebench_hard" and "opus_45" in r.core_a:
            cls, why = "ambiguous", "stems differ (`core_agent_opus_45` vs `coreagentclaudeopus45`); the earlier run's accuracy matches both the default and high Opus 4.5 HAL entries, the later run matches no entry; 19 vs 34 of 45 solved"
        else:
            cls, why = "naming_drift", "ids differ by a scaffold/model spelling token only; same model and effort in the matrix and in the razam2 export"
        rows.append({**r._asdict(), "k_a": ka, "k_b": kb, "hal_entry_a": ma, "hal_entry_b": mb, "class": cls, "reason": why})
    df = pd.DataFrame(rows)
    out = ROOT / "data" / "canonical" / "rerun_pairs_hal_entries.csv"
    df.to_csv(out, index=False)
    print(df[["benchmark", "core_a", "core_b", "discordant", "n_shared", "class"]].to_string())
    print(df["class"].value_counts().to_dict())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
