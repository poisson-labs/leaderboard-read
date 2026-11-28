# Prove gaps hit in this read (proofload 0.0.1 at 98dc6af, the commit the public repository holds as 79d7469; unmodified)

Recorded for Prove's maintainers; this study does not change Prove. The four in spec §5.4 were
all hit, and two more were observed.

| # | Gap | Where it bit | What the study did instead |
|---|---|---|---|
| G1 | No paired McNemar MDE (`mde_paired_mcnemar(n, psi, alpha, power)`): `preflight_mde` and `mde_two_proportion` are unpaired | Q2, every benchmark | `lbread.stats.PairedPower` (exact binomial power, discordant count Binomial(n, ψ)); verified against simulation in `tests/test_checks.py` |
| G2 | `multi_diff` emits a Tango interval only on rejected cells, at α* = q·R/m | Q1 every adjacent pair, Q3a every swap | `proofload.diff.interval_rd_paired(n10, n01, n, alpha=0.05)` called directly on every pair; equals Prove's own interval on every rejected pair (test) |
| G3 | No all-pairs K × K comparison over a store's runs: `diff` takes two runs | Q1 on 5,032 HAL pairs + 153 Harbor pairs, twice (earliest / latest) | Loop over run pairs calling `multi_diff`, then `proofload.diff.bh` over the family's p-values |
| G4 | No four-arm paired interaction contrast (model × scaffold) | Q3b Tier 3, 639 HAL quartets + 21 Harbor | Sign-flip permutation test and task bootstrap on D_i in `lbread.stats` |
| G5 (observed) | `delta` = rate_b − rate_a over each arm's own rows, not over the matched pairs; with unequal coverage it differs from the shared-task net difference (476 of 5,032 HAL pairs have unequal coverage; on 14 the shared-task Δ is exactly 0 while Prove's delta is not; none separable) | Every pair involving one of the 16 systems with missing tasks | Report Δ = (n01 − n10)/n_shared from the discordant counts; keep Prove's delta beside it as `delta_prove` |
| G6 (observed) | Verdict words `safer` / `worse` assume the event is a failure; for a success event (`solved`) they invert, and the docstring says so | Every verdict | Translated to `a_higher` / `b_higher` / `unchanged` in the study tables |
| G7 (known) | `wilson(k, n)` carries no `level` field and is unrendered on CLI surfaces | Every Wilson interval | Called from the library; level 0.95 stated in the tables |
