"""What the study computes itself. Each function here is either a check on Prove's number
(exact McNemar p, Wilson) or something Prove cannot do today (paired McNemar MDE,
sign-flip permutation test, task bootstrap). The latter are the Prove gaps."""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass

import numpy as np
from scipy import stats

from lbread import ALPHA, BOOTSTRAP_B, BOOTSTRAP_SEED, POWER


def mcnemar_exact_p(n10: int, n01: int) -> float:
    """Two-sided exact McNemar p: the binomial test of min(n10, n01) out of n10 + n01 at
    0.5. Same construction as proofload.diff._mcnemar; p = 1 when nothing is discordant."""
    if n10 + n01 == 0:
        return 1.0
    return float(stats.binomtest(min(n10, n01), n10 + n01, 0.5).pvalue)


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval, same formula as proofload.survival.wilson (which uses z=1.96)."""
    if n <= 0:
        raise ValueError("n must be positive")
    p = k / n
    z2 = z * z
    denom = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denom
    lo = 0.0 if k == 0 else max(0.0, centre - half)
    hi = 1.0 if k == n else min(1.0, centre + half)
    return lo, hi


# ---------- paired McNemar MDE (Prove gap 1) ----------


def _reject_table(n: int, alpha: float) -> list[np.ndarray]:
    """reject[nd][x] = True iff the two-sided exact binomial test of x out of nd at 0.5 has
    p < alpha. Strict, as proofload's BH verdict is (adjusted q < q); an exact binomial p
    can never equal 0.05 exactly, so strict and non-strict agree."""
    out = []
    for nd in range(n + 1):
        if nd == 0:
            out.append(np.zeros(1, dtype=bool))
            continue
        x = np.arange(nd + 1)
        # Two-sided exact p at 0.5 is min(1, 2 P(X <= min(x, nd - x))); the test in
        # tests/test_stats.py pins this against scipy.stats.binomtest for every nd <= 60.
        p = np.minimum(1.0, 2.0 * stats.binom.cdf(np.minimum(x, nd - x), nd, 0.5))
        out.append(p < alpha)
    return out


@dataclass(frozen=True)
class PairedPower:
    n: int
    alpha: float
    _reject: list[np.ndarray]

    @classmethod
    def build(cls, n: int, alpha: float = ALPHA) -> PairedPower:
        return cls(n, alpha, _reject_table(n, alpha))

    def power(self, psi: float, pi: float) -> float:
        """Power of the exact two-sided McNemar test when each of n tasks is discordant
        with probability psi and a discordant task is a 0->1 flip with probability pi
        (so the expected net swing is delta = psi * (2 pi - 1)). The discordant count is
        Binomial(n, psi) and, given it, the 0->1 count is Binomial(nd, pi)."""
        total = 0.0
        nd_pmf = stats.binom.pmf(np.arange(self.n + 1), self.n, psi)
        for nd in range(self.n + 1):
            w = nd_pmf[nd]
            if w < 1e-16:
                continue
            x_pmf = stats.binom.pmf(np.arange(nd + 1), nd, pi)
            total += w * float(x_pmf[self._reject[nd]].sum())
        return total

    def mde(self, psi: float, power: float = POWER) -> float | None:
        """Smallest net swing delta = psi (2 pi - 1) with power >= `power`, by bisection on
        pi in [0.5, 1]; None when even pi = 1 (every discordant task flips the same way)
        falls short, i.e. the gap is not detectable at this discordance rate."""
        if psi <= 0.0:
            return None
        if self.power(psi, 1.0) < power:
            return None
        lo, hi = 0.5, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if self.power(psi, mid) >= power:
                hi = mid
            else:
                lo = mid
        return psi * (2.0 * hi - 1.0)


def simulate_paired_power(n: int, psi: float, pi: float, sims: int, seed: int, alpha: float = ALPHA) -> float:
    """Monte-Carlo twin of PairedPower.power for the checks."""
    rng = np.random.default_rng(seed)
    disc = rng.random((sims, n)) < psi
    up = rng.random((sims, n)) < pi
    n01 = (disc & up).sum(axis=1)
    n10 = (disc & ~up).sum(axis=1)
    rej = np.fromiter((mcnemar_exact_p(int(a), int(b)) < alpha for a, b in zip(n10, n01, strict=True)),
                      dtype=bool, count=sims)
    return float(rej.mean())


# ---------- Q3b Tier 3: sign-flip permutation and task bootstrap (Prove gap 4) ----------


def derived_seed(*key: str) -> np.random.SeedSequence:
    """A SeedSequence from the study seed and a stable hash of the key, so each quartet's
    draws do not depend on the order quartets are visited."""
    h = hashlib.sha256("|".join(key).encode()).digest()
    return np.random.SeedSequence([BOOTSTRAP_SEED, int.from_bytes(h[:8], "big")])


def sign_flip_permutation_p(d: np.ndarray, *, key: tuple[str, ...], B: int = BOOTSTRAP_B) -> float:
    """Two-sided sign-flip permutation test of mean(D) = 0. Monte-Carlo with B draws from the
    quartet's derived seed; p = (1 + #{|T*| >= |T|}) / (B + 1). D is integer-valued."""
    d = np.asarray(d, dtype=np.int64)
    n = d.size
    if n == 0 or not np.any(d):
        return 1.0
    t = abs(int(d.sum()))
    rng = np.random.default_rng(derived_seed("perm", *key))
    signs = rng.integers(0, 2, size=(B, n), dtype=np.int8) * 2 - 1
    tstar = np.abs(signs @ d)
    return float((1 + int((tstar >= t).sum())) / (B + 1))


def sign_test_p(d: np.ndarray) -> float:
    """Exact sign test on the nonzero D_i, beside the permutation p as a check."""
    d = np.asarray(d, dtype=np.int64)
    nz = d[d != 0]
    if nz.size == 0:
        return 1.0
    return float(stats.binomtest(int((nz > 0).sum()), int(nz.size), 0.5).pvalue)


def task_bootstrap_ci(d: np.ndarray, *, key: tuple[str, ...], B: int = BOOTSTRAP_B) -> tuple[float, float]:
    """95% percentile interval of mean(D) over B resamples of tasks with replacement."""
    d = np.asarray(d, dtype=np.float64)
    n = d.size
    rng = np.random.default_rng(derived_seed("boot", *key))
    idx = rng.integers(0, n, size=(B, n))
    means = d[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo), float(hi)
