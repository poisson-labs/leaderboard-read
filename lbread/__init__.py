"""The pre-registered analysis of the HAL and Harbor Index outcome matrices.

Everything here reads data/canonical/ and writes results/, figures/ and CHECK.md.
Prove (proofload 0.0.1 at 79d7469, the public repository's copy of the commit the pre-registration
names as 98dc6af; same package bytes) is imported, never modified; what it cannot do is
computed in lbread.stats and listed in results/prove_gaps.md.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "data" / "canonical"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
STORE = ROOT / "store"

# Fixed before any test ran; the seed is the pre-registration's (spec section 5.3, Q3b Tier 3).
BOOTSTRAP_SEED = 20261019
BOOTSTRAP_B = 10_000
Q = 0.05
ALPHA = 0.05
POWER = 0.8

# The pre-registration freeze: the signed commit that carries every pre-data addendum (prereg/).
FREEZE_COMMIT = "99ecf0b0ce85d54998cefb08560d793a4fc150e5"
# The pre-registration names 98dc6af0e8b66f733c98d3867035e21bba5c219d in Prove's repository as it was then; the public
# repository replays that history, and this is its copy of that commit (src/ and pyproject.toml byte for byte the
# same; the results reproduce byte for byte, DEVIATIONS.md "Provenance").
PROVE_COMMIT = "79d7469b3454a00f1c2382e57aac4fb962810a9b"
SOURCE_REV = "e7ec46439b68badb3f87e55230bcf128c76a992a"

# Paper Table 2 task counts, keyed by matrix slug, in Table 2 order.
BENCHMARKS: dict[str, tuple[str, int]] = {
    "assistantbench": ("AssistantBench", 33),
    "corebench_hard": ("CORE-Bench Hard", 45),
    "gaia": ("GAIA", 165),
    "onlinemind2web": ("Online-Mind2Web", 300),
    "scicode": ("SciCode", 65),
    "scienceagentbench": ("ScienceAgentBench", 102),
    "swebench_verified_mini": ("SWE-bench Verified Mini", 50),
    "taubench_airline": ("tau-bench Airline", 50),
    "usaco": ("USACO", 307),
}
HARBOR = "harbor"
HARBOR_LABEL = "Harbor Index (pooled 82-task panel)"
