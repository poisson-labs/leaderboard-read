"""Encode each panel as Prove runs and call Prove's unmodified primitives.

Spec section 5.2: one store per benchmark; one run per model-scaffold system; one cell
{"benchmark": b}; replicate index = canonical sorted task index; one fixed run_salt per
benchmark (first 16 hex chars of sha256("leaderboard-read-2026-10-19:" + b)), so
derive_seed gives task k the same seed in every run and mcnemar_bh can pair them.
"""

from __future__ import annotations

import hashlib
import shutil
import warnings
from dataclasses import dataclass
from typing import Any

import pandas as pd
from proofload.diff import MultiDiffResult, interval_rd_paired, multi_diff
from proofload.executor import derive_seed
from proofload.store import EpisodeRecord, RunManifest, Store, config_hash

from lbread import ALPHA, PROVE_COMMIT, Q, SOURCE_REV, STORE
from lbread.data import Panel

EVENT = "solved"
NON_EVENT = "unsolved"


def run_salt(benchmark: str) -> str:
    return hashlib.sha256(f"leaderboard-read-2026-10-19:{benchmark}".encode()).hexdigest()[:16]


def build_store(panel: Panel, variant: str) -> Store:
    """Write every system of the panel as a Prove run. Idempotent: the store is rebuilt."""
    root = STORE / variant / panel.benchmark
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    store = Store(root)
    salt = run_salt(panel.benchmark)
    cfg = {"benchmark": panel.benchmark}
    chash = config_hash(cfg)
    index = {t: k for k, t in enumerate(panel.tasks)}
    for system, d in panel.cells.groupby("slug", sort=True):
        manifest = RunManifest(
            run_id=str(system), target_id="leaderboard-read", t_unit="task", run_salt=salt,
            axis_types={"benchmark": "categorical"}, backend="ingest",
            environment={"source": f"scaffold_eval@{SOURCE_REV}", "collapse": variant,
                         "proofload": PROVE_COMMIT},
        )
        store.create_run(manifest)
        records = []
        for row in d.sort_values("task_id").itertuples(index=False):
            k = index[row.task_id]
            records.append(EpisodeRecord(
                run_id=str(system), config_hash=chash, config=cfg, seed=derive_seed(salt, chash, k),
                replicate_index=k, outcome=EVENT if row.outcome == 1 else NON_EVENT,
                t=1.0, horizon=1.0, confidence=None,
                meta={"task_id": row.task_id, "model": row.model, "scaffold": row.scaffold,
                      "cost_usd": None, "hal_run_id": row.run_id, "source_row": int(row.source_row)},
                error=None, wall_time=0.0, backend_meta={},
            ))
        store.append(str(system), records)
        store.mark_complete(str(system))
    return store


@dataclass
class Runs:
    """Every run of a store read once: frames and manifests keyed by system slug."""

    store: Store
    frames: dict[str, pd.DataFrame]
    manifests: dict[str, RunManifest]

    @classmethod
    def read(cls, store: Store) -> Runs:
        frames, manifests = {}, {}
        for r in store.runs():
            frames[r] = store.read(r, meta=False)
            manifests[r] = store.manifest(r)
        return cls(store, frames, manifests)


@dataclass(frozen=True)
class ProvePair:
    """What Prove returned for one pair of runs (a, b), event `solved`, method mcnemar_bh."""

    a: str
    b: str
    n_a: int
    n_b: int
    events_a: int
    events_b: int
    n_pairs: int  # tasks matched by replicate index (the shared tasks)
    n10: int  # solved in a only (Prove's `b` discordant)
    n01: int  # solved in b only (Prove's `c` discordant)
    delta_prove: float  # rate_b - rate_a over each arm's own tasks
    p: float
    verdict_prove: str  # Prove's word on this single test (safer/worse/unchanged)
    mde_prove: float  # Prove's unpaired MDE for this cell, from rate_a
    ci_prove: tuple[float, float] | None  # Prove's own Tango interval when it rejected
    ci_tango: tuple[float, float]  # interval_rd_paired(n10, n01, n_pairs, alpha=0.05)

    @property
    def delta_shared(self) -> float:
        return (self.n01 - self.n10) / self.n_pairs if self.n_pairs else float("nan")


def _discordant_counts(fa: pd.DataFrame, fb: pd.DataFrame) -> tuple[int, int, int]:
    j = pd.merge(fa[["replicate_index", "outcome"]], fb[["replicate_index", "outcome"]],
                 on="replicate_index", suffixes=("_a", "_b"))
    sa = j["outcome_a"] == EVENT
    sb = j["outcome_b"] == EVENT
    return int((sa & ~sb).sum()), int((~sa & sb).sum()), int(len(j))


def prove_pair(runs: Runs, a: str, b: str) -> ProvePair:
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # any Prove warning here is a defect in our encoding
        res: MultiDiffResult = multi_diff(
            runs.frames[a], runs.frames[b], events=[EVENT], method="mcnemar_bh", q=Q,
            manifest_a=runs.manifests[a], manifest_b=runs.manifests[b],
        )
    if not res.seed_identity_match or res.unpaired_analysis or res.n_tests != 1:
        raise RuntimeError(f"unexpected Prove pairing state for {a} vs {b}")
    cell = res.by_event[EVENT].cells.iloc[0]
    n10, n01, n_pairs = _discordant_counts(runs.frames[a], runs.frames[b])
    if int(cell["stat"]) != n10 - n01:
        raise RuntimeError(f"Prove's statistic disagrees with the discordant counts for {a} vs {b}")
    ci_prove = None
    if res.intervals is not None and len(res.intervals):
        row = res.intervals.iloc[0]
        if row["basis"] != "score_rd_paired":
            raise RuntimeError(f"unexpected interval basis {row['basis']!r}")
        ci_prove = (float(row["ci_lo"]), float(row["ci_hi"]))
    ci = interval_rd_paired(n10, n01, n_pairs, alpha=ALPHA) if n_pairs else (-1.0, 1.0)
    return ProvePair(
        a=a, b=b, n_a=int(cell["n_a"]), n_b=int(cell["n_b"]), events_a=int(cell["events_a"]),
        events_b=int(cell["events_b"]), n_pairs=n_pairs, n10=n10, n01=n01,
        delta_prove=float(cell["delta"]), p=float(cell["p"]), verdict_prove=str(cell["verdict"]),
        mde_prove=float(cell["mde"]), ci_prove=ci_prove, ci_tango=(float(ci[0]), float(ci[1])),
    )


def pair_record(pp: ProvePair) -> dict[str, Any]:
    return {
        "a": pp.a, "b": pp.b, "n_a": pp.n_a, "n_b": pp.n_b, "events_a": pp.events_a,
        "events_b": pp.events_b, "n_shared": pp.n_pairs, "n10": pp.n10, "n01": pp.n01,
        "n11": None, "n00": None, "delta_shared": pp.delta_shared, "delta_prove": pp.delta_prove,
        "p_prove": pp.p, "verdict_prove_single": pp.verdict_prove, "mde_unpaired_prove": pp.mde_prove,
        "tango_lo": pp.ci_tango[0], "tango_hi": pp.ci_tango[1],
        "prove_ci_lo": None if pp.ci_prove is None else pp.ci_prove[0],
        "prove_ci_hi": None if pp.ci_prove is None else pp.ci_prove[1],
    }
