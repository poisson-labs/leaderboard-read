"""Load the canonical tables and apply the pre-registered data rules.

Rules applied here (all from the spec's 2026-10-19 pre-data addenda):
  * S1-1: a replicated (benchmark, task, model, scaffold) cell takes the outcome of the
    system's earliest run by run-id timestamp (primary) or latest run (sensitivity).
  * S1-2: the 54 model levels are kept; `alias_groups` gives the nine groups for the
    merged sensitivity, built with the same rule scripts/reconcile.py uses.
  * S1-3: Harbor is one pooled 82-task panel of 18 systems.
  * S1-4: no cost tie-break; system slug is `<model>__<scaffold>`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd

from lbread import BENCHMARKS, CANONICAL, HARBOR

EFFORTS = ("default", "low", "medium", "high", "minimal")
STAMP = re.compile(r"_(\d{10})$")


def slug(model: str, scaffold: str) -> str:
    return f"{model}__{scaffold}"


def load_hal_raw() -> pd.DataFrame:
    df = pd.read_csv(CANONICAL / "hal_rollouts.csv", dtype=str, keep_default_na=False)
    df["outcome"] = df["outcome"].astype(int)
    df["source_row"] = df["source_row"].astype(int)
    df["cell_n"] = df["cell_n"].astype(int)
    df["stamp"] = df["run_id"].str.extract(STAMP)[0].astype("Int64")
    return df


def load_harbor_raw() -> pd.DataFrame:
    df = pd.read_csv(CANONICAL / "harbor_outcomes.csv", dtype=str, keep_default_na=False)
    df["outcome"] = df["outcome"].astype(int)
    df["source_row"] = df["source_row"].astype(int)
    return df


@dataclass(frozen=True)
class Panel:
    """One benchmark's collapsed outcomes: exactly one row per (task, model, scaffold)."""

    benchmark: str
    label: str
    n_tasks: int  # the paper's n_i
    tasks: tuple[str, ...]  # canonical sorted task ids
    cells: pd.DataFrame  # columns: task_id, model, scaffold, outcome, run_id, source_row, slug

    def systems(self) -> list[str]:
        return sorted(self.cells["slug"].unique())

    def outcomes(self, system: str) -> dict[str, int]:
        d = self.cells[self.cells["slug"] == system]
        return dict(zip(d["task_id"], d["outcome"], strict=True))


def collapse_hal(raw: pd.DataFrame, rule: str = "earliest") -> dict[str, Panel]:
    """One outcome per cell. `rule` is 'earliest' (primary) or 'latest' (sensitivity).

    Every replicated cell comes from a second or third run of the same system, and every
    such run id ends in a unix timestamp; the rule picks per cell, so a cell that only one
    of the runs covers keeps that run's outcome.
    """
    if rule not in ("earliest", "latest"):
        raise ValueError(rule)
    df = raw.copy()
    rep = df[df["cell_n"] > 1]
    if rep["stamp"].isna().any():
        raise ValueError("a replicated cell has a run id without a timestamp")
    key = ["benchmark", "task_id", "model", "scaffold"]
    # Stable sort by stamp (ascending for earliest, descending for latest) then source row,
    # keep the first per cell.
    df = df.sort_values(key + ["stamp", "source_row"], ascending=[True] * 4 + [rule == "earliest", True],
                        kind="stable")
    one = df.drop_duplicates(key, keep="first").copy()
    one["slug"] = [slug(m, s) for m, s in zip(one["model"], one["scaffold"], strict=True)]
    panels: dict[str, Panel] = {}
    for b, (label, n_i) in BENCHMARKS.items():
        d = one[one["benchmark"] == b]
        tasks = tuple(sorted(d["task_id"].unique()))
        if len(tasks) != n_i:
            raise ValueError(f"{b}: {len(tasks)} tasks, paper says {n_i}")
        panels[b] = Panel(b, label, n_i, tasks,
                          d[["task_id", "model", "scaffold", "outcome", "run_id", "source_row", "slug"]]
                          .reset_index(drop=True))
    return panels


def harbor_panel(raw: pd.DataFrame) -> Panel:
    """The pooled 82-task panel (S1-3). The file has exactly one row per cell already."""
    d = raw.copy()
    if (d.groupby(["task_id", "model", "scaffold"]).size() != 1).any():
        raise ValueError("Harbor file has a replicated (task, model, scaffold) cell")
    d["slug"] = [slug(m, s) for m, s in zip(d["model"], d["scaffold"], strict=True)]
    d["run_id"] = ""
    tasks = tuple(sorted(d["task_id"].unique()))
    return Panel(HARBOR, "Harbor Index", len(tasks), tasks,
                 d[["task_id", "model", "scaffold", "outcome", "run_id", "source_row", "slug", "benchmark"]]
                 .reset_index(drop=True))


# ---------- aliases (S1-2) ----------


def split_effort(name: str) -> tuple[str, str]:
    for e in sorted(EFFORTS, key=len, reverse=True):
        if name.endswith(e):
            return name[: -len(e)], e
    return name, "?"


def base_key(stem: str) -> str:
    s = re.sub(r"_(\d{8}|\d{4}_\d{2}_\d{2})$", "", stem)  # trailing dated snapshot
    s = re.sub(r"_001$", "", s)  # gemini -001 suffix
    return s


def alias_groups(models: list[str]) -> dict[str, list[str]]:
    """The data reconciliation's rule (scripts/reconcile.py): strip a trailing full date (or gemini `_001`) from the stem; a group
    is a base with more than one distinct stem. Returns {base: [model levels]} for the groups
    that merge something."""
    groups: dict[str, list[str]] = {}
    for n in sorted(models):
        stem, _ = split_effort(n)
        groups.setdefault(base_key(stem), []).append(n)
    return {k: v for k, v in groups.items() if len({split_effort(x)[0] for x in v}) > 1}


def merged_model(name: str) -> str:
    """The model level with the dated snapshot stripped and the effort kept: the merged
    facet for the S1-2 sensitivity. Two levels merge iff they share base and effort."""
    stem, eff = split_effort(name)
    return base_key(stem) + eff


# ---------- same-agent rerun baseline (S1-1 addendum) ----------


def rerun_pairs(raw: pd.DataFrame) -> pd.DataFrame:
    """One row per pair of runs of the same system: discordant tasks over shared tasks."""
    rows = []
    for (b, m, s), d in raw.groupby(["benchmark", "model", "scaffold"], sort=True):
        if d["run_id"].nunique() < 2:
            continue
        runs = sorted(d["run_id"].unique(), key=lambda r: (int(STAMP.search(r).group(1)), r))
        per = {r: dict(zip(g["task_id"], g["outcome"], strict=True)) for r, g in d.groupby("run_id")}
        for i in range(len(runs)):
            for j in range(i + 1, len(runs)):
                a, c = per[runs[i]], per[runs[j]]
                shared = sorted(set(a) & set(c))
                n10 = sum(1 for t in shared if a[t] == 1 and c[t] == 0)
                n01 = sum(1 for t in shared if a[t] == 0 and c[t] == 1)
                core_a, core_b = STAMP.sub("", runs[i]), STAMP.sub("", runs[j])
                rows.append({"benchmark": b, "model": m, "scaffold": s, "run_a": runs[i], "run_b": runs[j],
                             "n_shared": len(shared), "n10": n10, "n01": n01, "discordant": n10 + n01,
                             "core_a": core_a, "core_b": core_b, "clean": core_a == core_b,
                             "token_note": token_note(core_a, core_b)})
    return pd.DataFrame(rows)


def token_note(core_a: str, core_b: str) -> str:
    """How two run ids differ once their timestamps are stripped (second-pass audit, 2026-10-19).
    Empty when they are identical: the two runs are a clean rerun by name."""
    if core_a == core_b:
        return ""
    notes = []
    if core_b.endswith("_high") and not core_a.endswith("_high"):
        notes.append("later id carries `_high`")
    if "20250514" in core_a and "20250514" not in core_b:
        notes.append("earlier id carries a `20250514` model suffix the later lacks")
    if "20250514" in core_b and "20250514" not in core_a:
        notes.append("later id carries a `20250514` model suffix the earlier lacks")
    import os
    common = os.path.commonprefix([core_a, core_b])
    if not notes or (core_a[len(common):], core_b[len(common):]) not in ((" ", " "),):
        notes.append(f"stems `{core_a}` vs `{core_b}`")
    return "; ".join(notes)
