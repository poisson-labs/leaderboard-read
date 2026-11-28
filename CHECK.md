# CHECK.md: recompute every headline number without Prove

For the independent check. Inputs are `data/canonical/hal_rollouts.csv` (29,923 rows)
and `data/canonical/harbor_outcomes.csv` (1,476 rows), both committed. Pre-registration freeze
`99ecf0b0ce85d54998cefb08560d793a4fc150e5` (see prereg/). Prove at `79d7469b3454a00f1c2382e57aac4fb962810a9b` produced the p-values and Tango intervals; every
one of them is also reproduced below by a formula a few lines of Python can run. Seed 20261019,
B = 10000. Source rows: `source_row` is the 0-based data row of scaffold_eval `e7ec464`
`data/hal_response_matrix.csv` (HAL) or `data/harbor_index_data.csv` (Harbor).

## 0. Data rules

* **Collapse (S1-1, primary).** Group `hal_rollouts.csv` by (benchmark, task_id, model, scaffold). Where
  a group has more than one row, keep the row whose `run_id` ends in the smallest 10-digit unix stamp
  (the earliest run); the sensitivity keeps the largest. Result: 28,646 rows, one per cell.
* **System** = `model` + `__` + `scaffold`. **Shared tasks** of two systems = task ids with a row in both.
* **2×2 on shared tasks**: n11 both solved (`outcome` = 1), n10 first only, n01 second only, n00 neither.
  The first system is the one whose slug sorts first (`a`), except where a table says otherwise.
* **Exact McNemar p** = `scipy.stats.binomtest(min(n10, n01), n10 + n01, 0.5).pvalue`; p = 1 when n10 + n01 = 0.
* **BH** over a family of m p-values: sort ascending, adjusted_i = min over j ≥ i of (p_j · m / j), capped at 1.
  Separable means adjusted < 0.05 (Prove's convention; an exact binomial p is never exactly 0.05).
* **Wilson 95%** with z = 1.96: centre = (p + z²/2n)/(1 + z²/n), half = z·sqrt(p(1−p)/n + z²/4n²)/(1 + z²/n).
* **Tango 95% interval** on Δ = (n01 − n10)/n: the set of δ where the Tango score test
  (Tango 1998; constrained-MLE variance) has two-sided p > 0.05. Reproducing it needs the score test;
  `statsmodels` has no exact twin. The interval and the exact McNemar p do NOT always agree on whether
  0 is excluded: the asymptotic score interval can exclude 0 where the exact test's p is above 0.05
  (ScienceAgentBench adjacent rank 24, 7 vs 1, p = 0.0703, Tango [0.010, 0.247]). Each Q1 section
  below names every pair on which they disagree. Verdicts never use the interval. (Corrected
  2026-10-19 after the independent check; the first version of this sheet said they agreed everywhere.)
* **Twin pairs**: two systems whose model stem (the level with its effort suffix removed) is the same,
  at two efforts or two scaffolds.
* **Execution-noise SE on Δ** (descriptive): sqrt(2 r (1 − r) / n_shared) with r the benchmark's rerun
  flip rate (§1), or the pooled rate where the benchmark has none. Each cell is treated as flipping on
  a rerun independently with probability r, so each arm's rate carries variance r(1 − r)/n and the
  difference about twice that.
* **Tier 3, two gates**: BH within benchmark over the permutation p (as pre-registered in CHECK.md's first
  version) and BH within benchmark over the exact sign test p; each gate also needs the bootstrap interval
  to exclude 0. The spec allowed either test; both are reported.
* **Ranking**: pass rate = solved / tasks covered by that system (not / n_i; deviation D1 shows the
  spec's literal k / n_i changes nothing); descending; ties broken by slug ascending.
* **Paired McNemar MDE at discordance ψ** (Prove gap): each of n tasks is discordant with probability ψ;
  a discordant task is 0→1 with probability π. Power(π) = Σ_nd Binom(nd; n, ψ) · Σ_x Binom(x; nd, π) · [p(x, nd) < 0.05]
  with p(x, nd) the exact two-sided binomial p at 0.5. MDE = ψ(2π* − 1) for the smallest π* with power ≥ 0.8;
  "none" if power(π = 1) < 0.8.
* **Unpaired MDE** (Prove's `mde_two_proportion(p, n, n)`): smallest δ with normal-approximation two-sided power
  ≥ 0.8 at α = 0.05 for p vs p + δ with n per arm (pooled SE under the null, separate SEs under the alternative).
  For AssistantBench n = 33 at p = 0.5 this is 0.3208.
* **Q3b Tier 3**: on the tasks all four cells cover, D_i = (y_m1a1 − y_m2a1) − (y_m1a2 − y_m2a2). Sign-flip permutation
  test on Σ D_i: B = 10,000 random ±1 vectors, p = (1 + #{|Σ s_i D_i| ≥ |Σ D_i|})/(B + 1); BH within benchmark.
  Task bootstrap: B = 10,000 resamples of the D_i with replacement, 2.5 and 97.5 percentiles of the mean.
  Both use `numpy.random.default_rng(SeedSequence([20261019, int.from_bytes(sha256("perm|<key>")[:8])]))` where
  key = benchmark|s_m1a1|s_m2a1|s_m1a2|s_m2a2 (and "boot|..." for the bootstrap); a checker without the exact
  stream should expect the same verdicts and p within Monte-Carlo error (±0.01), and may use the exact sign
  test on the nonzero D_i (`p_sign` column) which agrees at 0.05 on the counts given in §4.


## 1. Same-agent rerun baseline

Input: all 29,923 rows (no collapse). For each (benchmark, model, scaffold) with more than one `run_id`, and each pair of its runs, count shared task ids and those whose `outcome` differs. Rate = Σ discordant / Σ shared, Wilson 95%.


| benchmark | run_a | run_b | shared | n10 | n01 | discordant |
|---|---|---|---|---|---|---|
| assistantbench | assistantbench_hal_generalist_agent_claudeopus4120250514_high_1754543029 | assistantbench_hal_generalist_agent_claudeopus41_high_1754936482 | 33 | 1 | 4 | 5 |
| assistantbench | assistantbench_assistantbench_browser_agent_deepseekaideepseekr1_1748894163 | assistantbench_assistantbench_browser_agent_deepseekr1_1755121049 | 33 | 0 | 0 | 0 |
| corebench_hard | corebench_hard_hal_generalist_agent_1748734902 | corebench_hard_hal_generalist_agent_1748793241 | 45 | 1 | 7 | 8 |
| corebench_hard | corebench_hard_core_agent_opus_45_1764027531 | corebench_hard_coreagentclaudeopus45_1765822018 | 45 | 0 | 15 | 15 |
| corebench_hard | corebench_hard_coreagent_1744922373 | corebench_hard_coreagentdeepseekr1_1757604883 | 45 | 3 | 1 | 4 |
| corebench_hard | corebench_hard_hal_generalist_agent_1747247500 | corebench_hard_hal_generalist_agentdeepseekr1_1757615687 | 45 | 3 | 1 | 4 |
| corebench_hard | corebench_hard_hal_generalist_agent_1747201030 | corebench_hard_hal_generalist_agentgemini20flash_1755839828 | 45 | 2 | 1 | 3 |
| corebench_hard | corebench_hard_hal_generalist_agent_1747200929 | corebench_hard_hal_generalist_agentgpt41_1755644685 | 45 | 2 | 6 | 8 |
| corebench_hard | corebench_hard_hal_generalist_agent_1747285818 | corebench_hard_hal_generalist_agento4minihigh_1755580383 | 45 | 1 | 6 | 7 |
| corebench_hard | corebench_hard_hal_generalist_agent_1747247482 | corebench_hard_hal_generalist_agento4minilow_1755608756 | 45 | 4 | 4 | 8 |
| gaia | gaia_hf_open_deep_research_claudeopus41_1755030930 | gaia_hf_open_deep_research_claudeopus41_high_1755092997 | 165 | 17 | 12 | 29 |
| gaia | gaia_hal_generalist_agent_claudesonnet45_1759276006 | gaia_hal_generalist_agent_claudesonnet45_1760447287 | 165 | 15 | 15 | 30 |
| scicode | scicode_scicode_tool_calling_agent_claudeopus4120250514_1754678715 | scicode_scicode_tool_calling_agent_claudeopus41_high_1755107101 | 65 | 3 | 2 | 5 |
| swebench_verified_mini | swebench_verified_mini_sweagentclaudeopus4120250805_1754580585 | swebench_verified_mini_sweagentclaudeopus4120250805_1754598086 | 50 | 10 | 4 | 14 |
| swebench_verified_mini | swebench_verified_mini_sweagentclaudeopus4120250805_1754580585 | swebench_verified_mini_sweagentclaudeopus4120250805_1759715672 | 50 | 3 | 4 | 7 |
| swebench_verified_mini | swebench_verified_mini_sweagentclaudeopus4120250805_1754598086 | swebench_verified_mini_sweagentclaudeopus4120250805_1759715672 | 50 | 2 | 9 | 11 |
| swebench_verified_mini | swebench_verified_mini_sweagentclaudesonnet4520250929_1761962167 | swebench_verified_mini_sweagentclaudesonnet4520250929_1762053095 | 49 | 3 | 1 | 4 |
| usaco | usaco_usaco_episodic__semantic_claudeopus4120250514_1756127006 | usaco_usaco_episodic__semantic_claudeopus4120250514_high_1756132384 | 307 | 10 | 20 | 30 |


| benchmark | discordant | shared | rate | Wilson lo | Wilson hi |
|---|---|---|---|---|---|
| assistantbench | 5 | 66 | 0.075758 | 0.032792 | 0.165394 |
| corebench_hard | 57 | 360 | 0.158333 | 0.124257 | 0.199625 |
| gaia | 59 | 330 | 0.178788 | 0.141214 | 0.223754 |
| scicode | 5 | 65 | 0.076923 | 0.033303 | 0.167761 |
| swebench_verified_mini | 36 | 199 | 0.180905 | 0.133629 | 0.240266 |
| usaco | 30 | 307 | 0.097720 | 0.069309 | 0.136074 |
| pooled | 192 | 1327 | 0.144687 | 0.126785 | 0.164641 |


Cell view (from the data reconciliation): 1227 replicated cells, 176 with disagreeing rollouts.


### 1b. Run-id token audit (second pass)

Strip the trailing `_<10 digits>` from each run id. `class` per `data/canonical/rerun_pairs_hal_entries.csv` (built by `scripts/rerun_hal_entries.py` from the EEE datastore export; the reason column there says why).


| benchmark | run a | run b | discordant / shared | class |
|---|---|---|---|---|
| assistantbench | assistantbench_hal_generalist_agent_claudeopus4120250514_high_1754543029 | assistantbench_hal_generalist_agent_claudeopus41_high_1754936482 | 5 / 33 | naming_drift |
| assistantbench | assistantbench_assistantbench_browser_agent_deepseekaideepseekr1_1748894163 | assistantbench_assistantbench_browser_agent_deepseekr1_1755121049 | 0 / 33 | naming_drift |
| corebench_hard | corebench_hard_hal_generalist_agent_1748734902 | corebench_hard_hal_generalist_agent_1748793241 | 8 / 45 | clean_id |
| corebench_hard | corebench_hard_core_agent_opus_45_1764027531 | corebench_hard_coreagentclaudeopus45_1765822018 | 15 / 45 | ambiguous |
| corebench_hard | corebench_hard_coreagent_1744922373 | corebench_hard_coreagentdeepseekr1_1757604883 | 4 / 45 | naming_drift |
| corebench_hard | corebench_hard_hal_generalist_agent_1747247500 | corebench_hard_hal_generalist_agentdeepseekr1_1757615687 | 4 / 45 | naming_drift |
| corebench_hard | corebench_hard_hal_generalist_agent_1747201030 | corebench_hard_hal_generalist_agentgemini20flash_1755839828 | 3 / 45 | naming_drift |
| corebench_hard | corebench_hard_hal_generalist_agent_1747200929 | corebench_hard_hal_generalist_agentgpt41_1755644685 | 8 / 45 | naming_drift |
| corebench_hard | corebench_hard_hal_generalist_agent_1747285818 | corebench_hard_hal_generalist_agento4minihigh_1755580383 | 7 / 45 | naming_drift |
| corebench_hard | corebench_hard_hal_generalist_agent_1747247482 | corebench_hard_hal_generalist_agento4minilow_1755608756 | 8 / 45 | naming_drift |
| gaia | gaia_hf_open_deep_research_claudeopus41_1755030930 | gaia_hf_open_deep_research_claudeopus41_high_1755092997 | 29 / 165 | config_change |
| gaia | gaia_hal_generalist_agent_claudesonnet45_1759276006 | gaia_hal_generalist_agent_claudesonnet45_1760447287 | 30 / 165 | clean_id |
| scicode | scicode_scicode_tool_calling_agent_claudeopus4120250514_1754678715 | scicode_scicode_tool_calling_agent_claudeopus41_high_1755107101 | 5 / 65 | config_change |
| swebench_verified_mini | swebench_verified_mini_sweagentclaudeopus4120250805_1754580585 | swebench_verified_mini_sweagentclaudeopus4120250805_1754598086 | 14 / 50 | clean_id |
| swebench_verified_mini | swebench_verified_mini_sweagentclaudeopus4120250805_1754580585 | swebench_verified_mini_sweagentclaudeopus4120250805_1759715672 | 7 / 50 | clean_id |
| swebench_verified_mini | swebench_verified_mini_sweagentclaudeopus4120250805_1754598086 | swebench_verified_mini_sweagentclaudeopus4120250805_1759715672 | 11 / 50 | clean_id |
| swebench_verified_mini | swebench_verified_mini_sweagentclaudesonnet4520250929_1761962167 | swebench_verified_mini_sweagentclaudesonnet4520250929_1762053095 | 4 / 49 | clean_id |
| usaco | usaco_usaco_episodic__semantic_claudeopus4120250514_1756127006 | usaco_usaco_episodic__semantic_claudeopus4120250514_high_1756132384 | 30 / 307 | config_change |


Baseline excluding config_change and ambiguous pairs:

| benchmark | run pairs | discordant | shared | rate | Wilson lo | Wilson hi |
|---|---|---|---|---|---|---|
| assistantbench | 2 | 5 | 66 | 0.075758 | 0.032792 | 0.165394 |
| corebench_hard | 7 | 42 | 315 | 0.133333 | 0.100177 | 0.175325 |
| gaia | 1 | 30 | 165 | 0.181818 | 0.130431 | 0.247685 |
| swebench_verified_mini | 4 | 36 | 199 | 0.180905 | 0.133629 | 0.240266 |
| pooled | 14 | 113 | 745 | 0.151678 | 0.127710 | 0.179219 |


Baseline clean_id pairs only:

| benchmark | run pairs | discordant | shared | rate | Wilson lo | Wilson hi |
|---|---|---|---|---|---|---|
| corebench_hard | 1 | 8 | 45 | 0.177778 | 0.092943 | 0.313301 |
| gaia | 1 | 30 | 165 | 0.181818 | 0.130431 | 0.247685 |
| swebench_verified_mini | 4 | 36 | 199 | 0.180905 | 0.133629 | 0.240266 |
| pooled | 6 | 74 | 409 | 0.180929 | 0.146645 | 0.221151 |


## 2a. Q1 (primary)

Rank the collapsed systems per benchmark (§0), form the K−1 adjacent pairs, compute each pair's 2×2 on shared tasks and its exact McNemar p. Family A = these K−1 p-values (BH); family B = all K(K−1)/2 pairs' p-values (BH). Counts below are adjacent pairs with p ≤ 0.05, with BH-A adjusted < 0.05, and with BH-B adjusted < 0.05. Horizon d*(r) = smallest d ≥ 1 with pair (r, r+d) BH-B separable; median over ranks r ≤ K//2 with censored ranks as +∞.


| benchmark | K | adjacent | p ≤ 0.05 | BH adjacent | BH all pairs | all pairs separable | median d* | censored |
|---|---|---|---|---|---|---|---|---|
| assistantbench | 30 | 29 | 0 | 0 | 0 | 0 | beyond | 15/15 |
| corebench_hard | 56 | 55 | 1 | 0 | 0 | 521 | 24.0 | 0/28 |
| gaia | 34 | 33 | 0 | 0 | 0 | 373 | 7.0 | 0/17 |
| onlinemind2web | 23 | 22 | 0 | 0 | 0 | 119 | 8.0 | 0/11 |
| scicode | 37 | 36 | 0 | 0 | 0 | 0 | beyond | 18/18 |
| scienceagentbench | 25 | 24 | 0 | 0 | 0 | 92 | 13.5 | 0/12 |
| swebench_verified_mini | 26 | 25 | 0 | 0 | 0 | 211 | 5.0 | 0/13 |
| taubench_airline | 42 | 41 | 0 | 0 | 0 | 204 | 23.0 | 0/21 |
| usaco | 14 | 13 | 4 | 3 | 3 | 71 | 2.0 | 0/7 |


Pooled: BH-adjacent 3 / 278 = 0.010791; uncorrected 5 / 278 = 0.017986; outcome Q1-A (Q1-A iff BH-adjacent share < 0.10 and uncorrected share < 0.20; Q1-B iff 0.10 ≤ BH share ≤ 0.50; Q1-C above).

Every adjacent pair with its 2×2 and p (upper = better-ranked system):


| benchmark | r | upper | lower | n_shared | n11 | n_upper_only | n_lower_only | n00 | p | q adjacent | q all pairs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| assistantbench | 1 | deepseek_v3default__hal_generalist | claude_3_7_sonnet_20250219low__browser-use | 33 | 1 | 3 | 2 | 27 | 1 | 1 | 1 |
| assistantbench | 2 | claude_3_7_sonnet_20250219low__browser-use | gpt_4_1_2025_04_14default__hal_generalist | 33 | 1 | 2 | 2 | 28 | 1 | 1 | 1 |
| assistantbench | 3 | gpt_4_1_2025_04_14default__hal_generalist | claude_opus_4_1default__hal_generalist | 33 | 1 | 2 | 1 | 29 | 1 | 1 | 1 |
| assistantbench | 4 | claude_opus_4_1default__hal_generalist | claude_opus_4_1high__hal_generalist | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 5 | claude_opus_4_1high__hal_generalist | claude_sonnet_4_5high__browser-use | 33 | 0 | 2 | 2 | 29 | 1 | 1 | 1 |
| assistantbench | 6 | claude_sonnet_4_5high__browser-use | gpt_4_1_2025_04_14default__browser-use | 33 | 0 | 2 | 2 | 29 | 1 | 1 | 1 |
| assistantbench | 7 | gpt_4_1_2025_04_14default__browser-use | o3_2025_04_16medium__browser-use | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 8 | o3_2025_04_16medium__browser-use | o4_mini_2025_04_16default__browser-use | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 9 | o4_mini_2025_04_16default__browser-use | o4_mini_2025_04_16high__browser-use | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 10 | o4_mini_2025_04_16high__browser-use | o4_mini_2025_04_16high__hal_generalist | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 11 | o4_mini_2025_04_16high__hal_generalist | o4_mini_2025_04_16low__browser-use | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 12 | o4_mini_2025_04_16low__browser-use | claude_3_7_sonnet_20250219default__browser-use | 33 | 0 | 2 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 13 | claude_3_7_sonnet_20250219default__browser-use | claude_3_7_sonnet_20250219high__hal_generalist | 33 | 0 | 1 | 1 | 31 | 1 | 1 | 1 |
| assistantbench | 14 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnet_20250219low__hal_generalist | 33 | 0 | 1 | 1 | 31 | 1 | 1 | 1 |
| assistantbench | 15 | claude_3_7_sonnet_20250219low__hal_generalist | claude_opus_4_1default__browser-use | 33 | 0 | 1 | 1 | 31 | 1 | 1 | 1 |
| assistantbench | 16 | claude_opus_4_1default__browser-use | claude_sonnet_4_5_20250929default__browser-use | 33 | 0 | 1 | 1 | 31 | 1 | 1 | 1 |
| assistantbench | 17 | claude_sonnet_4_5_20250929default__browser-use | gemini_2_0_flashdefault__hal_generalist | 33 | 0 | 1 | 1 | 31 | 1 | 1 | 1 |
| assistantbench | 18 | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16default__hal_generalist | 33 | 1 | 0 | 0 | 32 | 1 | 1 | 1 |
| assistantbench | 19 | o4_mini_2025_04_16default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 33 | 1 | 0 | 0 | 32 | 1 | 1 | 1 |
| assistantbench | 20 | o4_mini_2025_04_16low__hal_generalist | claude_3_7_sonnet_20250219default__hal_generalist | 33 | 0 | 1 | 0 | 32 | 1 | 1 | 1 |
| assistantbench | 21 | claude_3_7_sonnet_20250219default__hal_generalist | claude_3_7_sonnet_20250219high__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 22 | claude_3_7_sonnet_20250219high__browser-use | claude_opus_4_1high__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 23 | claude_opus_4_1high__browser-use | deepseek_r1default__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 24 | deepseek_r1default__browser-use | deepseek_r1default__hal_generalist | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 25 | deepseek_r1default__hal_generalist | deepseek_v3default__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 26 | deepseek_v3default__browser-use | gemini_2_0_flashdefault__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 27 | gemini_2_0_flashdefault__browser-use | gpt_5default__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 28 | gpt_5default__browser-use | gpt_5minimal__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 29 | gpt_5minimal__browser-use | o3_2025_04_16default__hal_generalist | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| corebench_hard | 1 | claude_opus_4_5default__claude_code | claude_sonnet_4_5_20250929default__claude_code | 45 | 27 | 8 | 1 | 9 | 0.0390625 | 1 | 0.091982 |
| corebench_hard | 2 | claude_sonnet_4_5_20250929default__claude_code | claude_opus_4_1default__coreagent | 45 | 22 | 6 | 1 | 16 | 0.125 | 1 | 0.235907 |
| corebench_hard | 3 | claude_opus_4_1default__coreagent | claude_sonnet_4_20250514default__claude_code | 45 | 17 | 6 | 4 | 18 | 0.753906 | 1 | 0.91635 |
| corebench_hard | 4 | claude_sonnet_4_20250514default__claude_code | claude_sonnet_4_5high__coreagent | 45 | 14 | 7 | 6 | 18 | 1 | 1 | 1 |
| corebench_hard | 5 | claude_sonnet_4_5high__coreagent | claude_opus_4_1default__claude_code | 45 | 14 | 6 | 5 | 20 | 1 | 1 | 1 |
| corebench_hard | 6 | claude_opus_4_1default__claude_code | claude_opus_4_1high__coreagent | 45 | 16 | 3 | 3 | 23 | 1 | 1 | 1 |
| corebench_hard | 7 | claude_opus_4_1high__coreagent | claude_opus_4_5_20251101default__coreagent | 45 | 12 | 7 | 7 | 19 | 1 | 1 | 1 |
| corebench_hard | 8 | claude_opus_4_5_20251101default__coreagent | claude_opus_4_5_20251101high__coreagent | 45 | 14 | 5 | 5 | 21 | 1 | 1 | 1 |
| corebench_hard | 9 | claude_opus_4_5_20251101high__coreagent | gemini_3_pro_previewdefault__coreagent | 45 | 9 | 10 | 9 | 17 | 1 | 1 | 1 |
| corebench_hard | 10 | gemini_3_pro_previewdefault__coreagent | claude_3_7_sonnethigh__hal_generalist | 45 | 9 | 9 | 8 | 19 | 1 | 1 | 1 |
| corebench_hard | 11 | claude_3_7_sonnethigh__hal_generalist | claude_sonnet_4_5default__coreagent | 45 | 7 | 10 | 10 | 18 | 1 | 1 | 1 |
| corebench_hard | 12 | claude_sonnet_4_5default__coreagent | claude_3_7_sonnet_20250219default__coreagent | 45 | 8 | 9 | 8 | 20 | 1 | 1 | 1 |
| corebench_hard | 13 | claude_3_7_sonnet_20250219default__coreagent | claude_opus_4_1default__hal_generalist | 45 | 11 | 5 | 5 | 24 | 1 | 1 | 1 |
| corebench_hard | 14 | claude_opus_4_1default__hal_generalist | gemini_3_pro_previewdefault__hal_generalist | 45 | 9 | 7 | 7 | 22 | 1 | 1 | 1 |
| corebench_hard | 15 | gemini_3_pro_previewdefault__hal_generalist | claude_3_7_sonnet_20250219low__coreagent | 45 | 8 | 8 | 7 | 22 | 1 | 1 | 1 |
| corebench_hard | 16 | claude_3_7_sonnet_20250219low__coreagent | claude_opus_4_1high__hal_generalist | 45 | 7 | 8 | 8 | 22 | 1 | 1 | 1 |
| corebench_hard | 17 | claude_opus_4_1high__hal_generalist | claude_opus_4_5_20251101default__hal_generalist | 45 | 9 | 6 | 6 | 24 | 1 | 1 | 1 |
| corebench_hard | 18 | claude_opus_4_5_20251101default__hal_generalist | claude_sonnet_4_20250514high__coreagent | 45 | 7 | 8 | 8 | 22 | 1 | 1 | 1 |
| corebench_hard | 19 | claude_sonnet_4_20250514high__coreagent | claude_sonnet_4_5default__hal_generalist | 45 | 11 | 4 | 4 | 26 | 1 | 1 | 1 |
| corebench_hard | 20 | claude_sonnet_4_5default__hal_generalist | gpt_4_1_2025_04_14default__coreagent | 45 | 9 | 6 | 6 | 24 | 1 | 1 | 1 |
| corebench_hard | 21 | gpt_4_1_2025_04_14default__coreagent | claude_3_7_sonnet_20250219high__hal_generalist | 45 | 10 | 5 | 4 | 26 | 1 | 1 | 1 |
| corebench_hard | 22 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnetdefault__hal_generalist | 45 | 8 | 6 | 6 | 25 | 1 | 1 | 1 |
| corebench_hard | 23 | claude_3_7_sonnetdefault__hal_generalist | claude_opus_4_5_20251101high__hal_generalist | 45 | 6 | 8 | 8 | 23 | 1 | 1 | 1 |
| corebench_hard | 24 | claude_opus_4_5_20251101high__hal_generalist | claude_sonnet_4_20250514default__coreagent | 45 | 4 | 10 | 9 | 22 | 1 | 1 | 1 |
| corebench_hard | 25 | claude_sonnet_4_20250514default__coreagent | claude_sonnet_4_5high__hal_generalist | 45 | 6 | 7 | 7 | 25 | 1 | 1 | 1 |
| corebench_hard | 26 | claude_sonnet_4_5high__hal_generalist | claude_3_7_sonnet_20250219low__hal_generalist | 45 | 6 | 7 | 6 | 26 | 1 | 1 | 1 |
| corebench_hard | 27 | claude_3_7_sonnet_20250219low__hal_generalist | o4_mini_2025_04_16high__coreagent | 45 | 7 | 5 | 5 | 28 | 1 | 1 | 1 |
| corebench_hard | 28 | o4_mini_2025_04_16high__coreagent | claude_3_7_sonnet_20250219high__coreagent | 45 | 7 | 5 | 4 | 29 | 1 | 1 | 1 |
| corebench_hard | 29 | claude_3_7_sonnet_20250219high__coreagent | o3_2025_04_16default__coreagent | 45 | 5 | 6 | 6 | 28 | 1 | 1 | 1 |
| corebench_hard | 30 | o3_2025_04_16default__coreagent | o4_mini_2025_04_16high__hal_generalist | 45 | 7 | 4 | 4 | 30 | 1 | 1 | 1 |
| corebench_hard | 31 | o4_mini_2025_04_16high__hal_generalist | gemini_2_5_pro_preview_03_25default__coreagent | 45 | 5 | 6 | 5 | 29 | 1 | 1 | 1 |
| corebench_hard | 32 | gemini_2_5_pro_preview_03_25default__coreagent | o3_2025_04_16medium__hal_generalist | 45 | 3 | 7 | 7 | 28 | 1 | 1 | 1 |
| corebench_hard | 33 | o3_2025_04_16medium__hal_generalist | deepseek_chat_v3_1default__coreagent | 45 | 3 | 7 | 6 | 29 | 1 | 1 | 1 |
| corebench_hard | 34 | deepseek_chat_v3_1default__coreagent | o3_mini_2025_01_31low__coreagent | 45 | 4 | 5 | 5 | 31 | 1 | 1 | 1 |
| corebench_hard | 35 | o3_mini_2025_01_31low__coreagent | deepseek_v3default__coreagent | 45 | 5 | 4 | 3 | 33 | 1 | 1 | 1 |
| corebench_hard | 36 | deepseek_v3default__coreagent | o4_mini_2025_04_16low__coreagent | 45 | 4 | 4 | 4 | 33 | 1 | 1 | 1 |
| corebench_hard | 37 | o4_mini_2025_04_16low__coreagent | o3_2025_04_16default__hal_generalist | 45 | 4 | 4 | 3 | 34 | 1 | 1 | 1 |
| corebench_hard | 38 | o3_2025_04_16default__hal_generalist | o3_mini_2025_01_31medium__coreagent | 45 | 3 | 4 | 4 | 34 | 1 | 1 | 1 |
| corebench_hard | 39 | o3_mini_2025_01_31medium__coreagent | o4_mini_2025_04_16low__hal_generalist | 45 | 2 | 5 | 5 | 33 | 1 | 1 | 1 |
| corebench_hard | 40 | o4_mini_2025_04_16low__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 45 | 2 | 5 | 4 | 34 | 1 | 1 | 1 |
| corebench_hard | 41 | gpt_4_1_2025_04_14default__hal_generalist | claude_haiku_4_5default__coreagent | 45 | 1 | 5 | 4 | 35 | 1 | 1 | 1 |
| corebench_hard | 42 | claude_haiku_4_5default__coreagent | gemini_2_0_flashdefault__coreagent | 45 | 1 | 4 | 4 | 36 | 1 | 1 | 1 |
| corebench_hard | 43 | gemini_2_0_flashdefault__coreagent | gpt_5medium__hal_generalist | 45 | 1 | 4 | 4 | 36 | 1 | 1 | 1 |
| corebench_hard | 44 | gpt_5medium__hal_generalist | gpt_oss_120bdefault__coreagent | 45 | 2 | 3 | 3 | 37 | 1 | 1 | 1 |
| corebench_hard | 45 | gpt_oss_120bdefault__coreagent | gpt_oss_120bhigh__coreagent | 45 | 2 | 3 | 3 | 37 | 1 | 1 | 1 |
| corebench_hard | 46 | gpt_oss_120bhigh__coreagent | claude_3_7_sonnet_20250219default__hal_generalist | 45 | 1 | 4 | 3 | 37 | 1 | 1 | 1 |
| corebench_hard | 47 | claude_3_7_sonnet_20250219default__hal_generalist | deepseek_chat_v3_0324default__hal_generalist | 45 | 1 | 3 | 3 | 38 | 1 | 1 | 1 |
| corebench_hard | 48 | deepseek_chat_v3_0324default__hal_generalist | deepseek_r1_0528default__hal_generalist | 45 | 2 | 2 | 2 | 39 | 1 | 1 | 1 |
| corebench_hard | 49 | deepseek_r1_0528default__hal_generalist | deepseek_r1default__coreagent | 45 | 0 | 4 | 4 | 37 | 1 | 1 | 1 |
| corebench_hard | 50 | deepseek_r1default__coreagent | deepseek_v3default__hal_generalist | 45 | 1 | 3 | 3 | 38 | 1 | 1 | 1 |
| corebench_hard | 51 | deepseek_v3default__hal_generalist | gpt_oss_120bdefault__hal_generalist | 45 | 2 | 2 | 2 | 39 | 1 | 1 | 1 |
| corebench_hard | 52 | gpt_oss_120bdefault__hal_generalist | gpt_oss_120bhigh__hal_generalist | 45 | 1 | 3 | 3 | 38 | 1 | 1 | 1 |
| corebench_hard | 53 | gpt_oss_120bhigh__hal_generalist | deepseek_r1default__hal_generalist | 45 | 1 | 3 | 2 | 39 | 1 | 1 | 1 |
| corebench_hard | 54 | deepseek_r1default__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 45 | 1 | 2 | 2 | 40 | 1 | 1 | 1 |
| corebench_hard | 55 | gemini_2_0_flashdefault__hal_generalist | gemini_2_5_pro_preview_03_25default__hal_generalist | 45 | 1 | 2 | 1 | 41 | 1 | 1 | 1 |
| gaia | 1 | claude_sonnet_4_5default__hal_generalist | claude_sonnet_4_5high__hal_generalist | 165 | 106 | 17 | 11 | 31 | 0.344928 | 1 | 0.415246 |
| gaia | 2 | claude_sonnet_4_5high__hal_generalist | claude_opus_4_1high__hal_generalist | 165 | 96 | 21 | 17 | 31 | 0.627103 | 1 | 0.696643 |
| gaia | 3 | claude_opus_4_1high__hal_generalist | claude_opus_4_20250514high__hal_generalist | 165 | 92 | 21 | 15 | 37 | 0.405032 | 1 | 0.475362 |
| gaia | 4 | claude_opus_4_20250514high__hal_generalist | claude_3_7_sonnet_20250219high__hal_generalist | 165 | 80 | 27 | 26 | 32 | 1 | 1 | 1 |
| gaia | 5 | claude_3_7_sonnet_20250219high__hal_generalist | claude_opus_4_1default__hal_generalist | 165 | 74 | 32 | 32 | 27 | 1 | 1 | 1 |
| gaia | 6 | claude_opus_4_1default__hal_generalist | gpt_5_2025_08_07default__hf_open_deep_research | 164 | 85 | 21 | 18 | 40 | 0.749259 | 1 | 0.805238 |
| gaia | 7 | gpt_5_2025_08_07default__hf_open_deep_research | claude_haiku_4_5default__hal_generalist | 154 | 73 | 24 | 20 | 37 | 0.651588 | 1 | 0.715344 |
| gaia | 8 | claude_haiku_4_5default__hal_generalist | gpt_5_2025_08_07default__hal_generalist | 155 | 62 | 31 | 28 | 34 | 0.794844 | 1 | 0.836599 |
| gaia | 9 | gpt_5_2025_08_07default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 165 | 69 | 29 | 27 | 40 | 0.893853 | 1 | 0.921979 |
| gaia | 10 | o4_mini_2025_04_16low__hal_generalist | claude_opus_4default__hf_open_deep_research | 165 | 62 | 34 | 33 | 36 | 1 | 1 | 1 |
| gaia | 11 | claude_opus_4default__hf_open_deep_research | claude_3_7_sonnet_20250219default__hal_generalist | 165 | 69 | 26 | 24 | 46 | 0.887725 | 1 | 0.921979 |
| gaia | 12 | claude_3_7_sonnet_20250219default__hal_generalist | o4_mini_2025_04_16high__hf_open_deep_research | 165 | 63 | 30 | 29 | 43 | 1 | 1 | 1 |
| gaia | 13 | o4_mini_2025_04_16high__hf_open_deep_research | o4_mini_2025_04_16high__hal_generalist | 165 | 62 | 30 | 28 | 45 | 0.895683 | 1 | 0.921979 |
| gaia | 14 | o4_mini_2025_04_16high__hal_generalist | gpt_4_1_2025_04_14default__hf_open_deep_research | 164 | 52 | 37 | 31 | 44 | 0.544612 | 1 | 0.622256 |
| gaia | 15 | gpt_4_1_2025_04_14default__hf_open_deep_research | gpt_4_1_2025_04_14default__hal_generalist | 164 | 58 | 25 | 23 | 58 | 0.885433 | 1 | 0.921979 |
| gaia | 16 | gpt_4_1_2025_04_14default__hal_generalist | o4_mini_2025_04_16low__hf_open_deep_research | 164 | 49 | 32 | 30 | 53 | 0.899076 | 1 | 0.923776 |
| gaia | 17 | o4_mini_2025_04_16low__hf_open_deep_research | o3_mini_2025_01_31high__hal_generalist | 164 | 49 | 30 | 28 | 57 | 0.895683 | 1 | 0.921979 |
| gaia | 18 | o3_mini_2025_01_31high__hal_generalist | claude_3_7_sonnet_20250219default__hf_open_deep_research | 165 | 29 | 48 | 32 | 56 | 0.0929119 | 1 | 0.128068 |
| gaia | 19 | claude_3_7_sonnet_20250219default__hf_open_deep_research | deepseek_v3default__hal_generalist | 165 | 32 | 29 | 28 | 76 | 1 | 1 | 1 |
| gaia | 20 | deepseek_v3default__hal_generalist | claude_3_7_sonnet_20250219high__hf_open_deep_research | 165 | 32 | 28 | 27 | 78 | 1 | 1 | 1 |
| gaia | 21 | claude_3_7_sonnet_20250219high__hf_open_deep_research | o3_mini_2025_01_31low__hal_generalist | 165 | 24 | 35 | 32 | 74 | 0.807195 | 1 | 0.844844 |
| gaia | 22 | o3_mini_2025_01_31low__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 165 | 29 | 27 | 25 | 84 | 0.889884 | 1 | 0.921979 |
| gaia | 23 | gemini_2_0_flashdefault__hal_generalist | o3_2025_04_16default__hf_open_deep_research | 165 | 24 | 30 | 30 | 81 | 1 | 1 | 1 |
| gaia | 24 | o3_2025_04_16default__hf_open_deep_research | claude_sonnet_4_5default__hf_open_deep_research | 165 | 28 | 26 | 23 | 88 | 0.77545 | 1 | 0.827048 |
| gaia | 25 | claude_sonnet_4_5default__hf_open_deep_research | claude_sonnet_4_5high__hf_open_deep_research | 165 | 37 | 14 | 14 | 100 | 1 | 1 | 1 |
| gaia | 26 | claude_sonnet_4_5high__hf_open_deep_research | claude_opus_4_20250514default__hal_generalist | 165 | 19 | 32 | 31 | 83 | 1 | 1 | 1 |
| gaia | 27 | claude_opus_4_20250514default__hal_generalist | deepseek_r1default__hal_generalist | 165 | 20 | 30 | 30 | 85 | 1 | 1 | 1 |
| gaia | 28 | deepseek_r1default__hal_generalist | claude_opus_4_1default__hf_open_deep_research | 165 | 27 | 23 | 20 | 95 | 0.760792 | 1 | 0.816069 |
| gaia | 29 | claude_opus_4_1default__hf_open_deep_research | deepseek_v3default__hf_open_deep_research | 165 | 25 | 22 | 22 | 96 | 1 | 1 | 1 |
| gaia | 30 | deepseek_v3default__hf_open_deep_research | deepseek_r1default__hf_open_deep_research | 165 | 24 | 23 | 17 | 101 | 0.429591 | 1 | 0.498965 |
| gaia | 31 | deepseek_r1default__hf_open_deep_research | deepseek_chat_v3_0324default__hal_generalist | 165 | 23 | 18 | 14 | 110 | 0.596615 | 1 | 0.673443 |
| gaia | 32 | deepseek_chat_v3_0324default__hal_generalist | gemini_2_0_flashdefault__hf_open_deep_research | 165 | 13 | 24 | 19 | 109 | 0.542384 | 1 | 0.622244 |
| gaia | 33 | gemini_2_0_flashdefault__hf_open_deep_research | o3_mini_2025_01_31high__hf_open_deep_research | 164 | 15 | 17 | 15 | 117 | 0.86005 | 1 | 0.898488 |
| onlinemind2web | 1 | gpt_5_2025_08_07medium__seeact | gemini_2_5_pro_preview_03_25default__browser-use | 300 | 74 | 53 | 49 | 124 | 0.766604 | 1 | 0.843265 |
| onlinemind2web | 2 | gemini_2_5_pro_preview_03_25default__browser-use | claude_sonnet_4_20250514default__browser-use | 300 | 87 | 36 | 33 | 144 | 0.809949 | 1 | 0.883263 |
| onlinemind2web | 3 | claude_sonnet_4_20250514default__browser-use | claude_3_7_sonnet_20250219high__browser-use | 300 | 81 | 39 | 37 | 143 | 0.908777 | 1 | 0.970266 |
| onlinemind2web | 4 | claude_3_7_sonnet_20250219high__browser-use | claude_sonnet_4_20250514high__browser-use | 300 | 78 | 40 | 40 | 142 | 1 | 1 | 1 |
| onlinemind2web | 5 | claude_sonnet_4_20250514high__browser-use | o3_2025_04_16default__seeact | 300 | 74 | 44 | 43 | 139 | 1 | 1 | 1 |
| onlinemind2web | 6 | o3_2025_04_16default__seeact | claude_3_7_sonnet_20250219default__browser-use | 300 | 67 | 50 | 48 | 135 | 0.919607 | 1 | 0.970266 |
| onlinemind2web | 7 | claude_3_7_sonnet_20250219default__browser-use | claude_sonnet_4_20250514default__seeact | 300 | 65 | 50 | 45 | 140 | 0.681743 | 1 | 0.784004 |
| onlinemind2web | 8 | claude_sonnet_4_20250514default__seeact | claude_sonnet_4_20250514high__seeact | 300 | 76 | 34 | 34 | 156 | 1 | 1 | 1 |
| onlinemind2web | 9 | claude_sonnet_4_20250514high__seeact | gpt_4_1_2025_04_14default__browser-use | 300 | 60 | 50 | 49 | 141 | 1 | 1 | 1 |
| onlinemind2web | 10 | gpt_4_1_2025_04_14default__browser-use | deepseek_v3default__browser-use | 300 | 71 | 38 | 26 | 165 | 0.168643 | 1 | 0.268344 |
| onlinemind2web | 11 | deepseek_v3default__browser-use | gpt_5_2025_08_07medium__browser-use | 300 | 54 | 43 | 42 | 161 | 1 | 1 | 1 |
| onlinemind2web | 12 | gpt_5_2025_08_07medium__browser-use | o4_mini_2025_04_16high__seeact | 300 | 43 | 53 | 53 | 151 | 1 | 1 | 1 |
| onlinemind2web | 13 | o4_mini_2025_04_16high__seeact | o4_mini_2025_04_16low__seeact | 300 | 65 | 31 | 30 | 174 | 1 | 1 | 1 |
| onlinemind2web | 14 | o4_mini_2025_04_16low__seeact | claude_3_7_sonnet_20250219high__seeact | 300 | 59 | 36 | 32 | 173 | 0.716301 | 1 | 0.812664 |
| onlinemind2web | 15 | claude_3_7_sonnet_20250219high__seeact | gpt_4_1_2025_04_14default__seeact | 300 | 54 | 37 | 37 | 172 | 1 | 1 | 1 |
| onlinemind2web | 16 | gpt_4_1_2025_04_14default__seeact | gemini_2_0_flashdefault__browser-use | 300 | 48 | 43 | 39 | 170 | 0.740653 | 1 | 0.832823 |
| onlinemind2web | 17 | gemini_2_0_flashdefault__browser-use | o3_2025_04_16default__browser-use | 300 | 52 | 35 | 35 | 178 | 1 | 1 | 1 |
| onlinemind2web | 18 | o3_2025_04_16default__browser-use | claude_3_7_sonnet_20250219default__seeact | 300 | 36 | 51 | 49 | 164 | 0.920411 | 1 | 0.970266 |
| onlinemind2web | 19 | claude_3_7_sonnet_20250219default__seeact | gemini_2_0_flashdefault__seeact | 300 | 48 | 37 | 32 | 183 | 0.630456 | 1 | 0.744133 |
| onlinemind2web | 20 | gemini_2_0_flashdefault__seeact | deepseek_r1default__browser-use | 300 | 35 | 45 | 41 | 179 | 0.746534 | 1 | 0.835722 |
| onlinemind2web | 21 | deepseek_r1default__browser-use | o4_mini_2025_04_16high__browser-use | 300 | 32 | 44 | 28 | 196 | 0.0763692 | 1 | 0.131438 |
| onlinemind2web | 22 | o4_mini_2025_04_16high__browser-use | o4_mini_2025_04_16low__browser-use | 300 | 36 | 24 | 19 | 221 | 0.542384 | 1 | 0.666132 |
| scicode | 1 | o3_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 4 | 2 | 2 | 57 | 1 | 1 | 1 |
| scicode | 2 | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | claude_opus_4_1default__tool_calling_agent | 65 | 4 | 2 | 1 | 58 | 1 | 1 | 1 |
| scicode | 3 | claude_opus_4_1default__tool_calling_agent | claude_opus_4_1high__tool_calling_agent | 65 | 2 | 3 | 3 | 57 | 1 | 1 | 1 |
| scicode | 4 | claude_opus_4_1high__tool_calling_agent | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 3 | 2 | 1 | 58 | 1 | 1 | 1 |
| scicode | 5 | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 64 | 1 | 3 | 3 | 57 | 1 | 1 | 1 |
| scicode | 6 | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | gpt_5default__tool_calling_agent | 65 | 2 | 2 | 2 | 59 | 1 | 1 | 1 |
| scicode | 7 | gpt_5default__tool_calling_agent | o3_2025_04_16low__hal_generalist | 65 | 3 | 1 | 1 | 60 | 1 | 1 | 1 |
| scicode | 8 | o3_2025_04_16low__hal_generalist | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 3 | 1 | 1 | 60 | 1 | 1 | 1 |
| scicode | 9 | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__hal_generalist | 65 | 2 | 2 | 2 | 59 | 1 | 1 | 1 |
| scicode | 10 | o4_mini_2025_04_16low__hal_generalist | claude_3_7_sonnet_20250219high__tool_calling_agent | 65 | 1 | 3 | 2 | 59 | 1 | 1 | 1 |
| scicode | 11 | claude_3_7_sonnet_20250219high__tool_calling_agent | o3_2025_04_16default__scicode_zero_shot_agent_ | 65 | 1 | 2 | 2 | 60 | 1 | 1 | 1 |
| scicode | 12 | o3_2025_04_16default__scicode_zero_shot_agent_ | o4_mini_2025_04_16high__tool_calling_agent | 65 | 0 | 3 | 3 | 59 | 1 | 1 | 1 |
| scicode | 13 | o4_mini_2025_04_16high__tool_calling_agent | o4_mini_2025_04_16low__tool_calling_agent | 65 | 3 | 0 | 0 | 62 | 1 | 1 | 1 |
| scicode | 14 | o4_mini_2025_04_16low__tool_calling_agent | claude_3_7_sonnet_20250219default__hal_generalist | 64 | 1 | 2 | 1 | 60 | 1 | 1 | 1 |
| scicode | 15 | claude_3_7_sonnet_20250219default__hal_generalist | claude_3_7_sonnet_20250219default__tool_calling_agent | 64 | 1 | 1 | 1 | 61 | 1 | 1 | 1 |
| scicode | 16 | claude_3_7_sonnet_20250219default__tool_calling_agent | claude_3_7_sonnet_20250219high__hal_generalist | 65 | 0 | 2 | 2 | 61 | 1 | 1 | 1 |
| scicode | 17 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | 65 | 0 | 2 | 2 | 61 | 1 | 1 | 1 |
| scicode | 18 | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | claude_sonnet_4_5_20250929default__tool_calling_agent | 65 | 1 | 1 | 1 | 62 | 1 | 1 | 1 |
| scicode | 19 | claude_sonnet_4_5_20250929default__tool_calling_agent | deepseek_v3default__scicode_zero_shot_agent_ | 65 | 0 | 2 | 2 | 61 | 1 | 1 | 1 |
| scicode | 20 | deepseek_v3default__scicode_zero_shot_agent_ | o3_2025_04_16default__hal_generalist | 65 | 0 | 2 | 2 | 61 | 1 | 1 | 1 |
| scicode | 21 | o3_2025_04_16default__hal_generalist | o4_mini_2025_04_16default__tool_calling_agent | 65 | 0 | 2 | 2 | 61 | 1 | 1 | 1 |
| scicode | 22 | o4_mini_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16high__hal_generalist | 64 | 1 | 1 | 0 | 62 | 1 | 1 | 1 |
| scicode | 23 | o4_mini_2025_04_16high__hal_generalist | claude_sonnet_4_5high__tool_calling_agent | 64 | 0 | 1 | 1 | 62 | 1 | 1 | 1 |
| scicode | 24 | claude_sonnet_4_5high__tool_calling_agent | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | 65 | 0 | 1 | 1 | 63 | 1 | 1 | 1 |
| scicode | 25 | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | gemini_2_0_flashdefault__tool_calling_agent | 65 | 1 | 0 | 0 | 64 | 1 | 1 | 1 |
| scicode | 26 | gemini_2_0_flashdefault__tool_calling_agent | gpt_4_1_2025_04_14default__hal_generalist | 65 | 0 | 1 | 1 | 63 | 1 | 1 | 1 |
| scicode | 27 | gpt_4_1_2025_04_14default__hal_generalist | gpt_4_1_2025_04_14default__tool_calling_agent | 65 | 0 | 1 | 1 | 63 | 1 | 1 | 1 |
| scicode | 28 | gpt_4_1_2025_04_14default__tool_calling_agent | o4_mini_2025_04_16default__hal_generalist | 65 | 0 | 1 | 1 | 63 | 1 | 1 | 1 |
| scicode | 29 | o4_mini_2025_04_16default__hal_generalist | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | 65 | 0 | 1 | 0 | 64 | 1 | 1 | 1 |
| scicode | 30 | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | claude_haiku_4_5default__tool_calling_agent | 65 | 0 | 0 | 0 | 65 | 1 | 1 | 1 |
| scicode | 31 | claude_haiku_4_5default__tool_calling_agent | deepseek_r1default__hal_generalist | 65 | 0 | 0 | 0 | 65 | 1 | 1 | 1 |
| scicode | 32 | deepseek_r1default__hal_generalist | deepseek_r1default__scicode_zero_shot_agent_ | 64 | 0 | 0 | 0 | 64 | 1 | 1 | 1 |
| scicode | 33 | deepseek_r1default__scicode_zero_shot_agent_ | deepseek_r1default__tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 1 | 1 | 1 |
| scicode | 34 | deepseek_r1default__tool_calling_agent | deepseek_v3default__hal_generalist | 64 | 0 | 0 | 0 | 64 | 1 | 1 | 1 |
| scicode | 35 | deepseek_v3default__hal_generalist | deepseek_v3default__tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 1 | 1 | 1 |
| scicode | 36 | deepseek_v3default__tool_calling_agent | gemini_2_0_flashdefault__hal_generalist | 64 | 0 | 0 | 0 | 64 | 1 | 1 | 1 |
| scienceagentbench | 1 | o3_2025_04_16medium__sab_selfdebug | claude_3_7_sonnet_20250219high__sab_selfdebug | 102 | 24 | 10 | 7 | 61 | 0.629059 | 1 | 0.792931 |
| scienceagentbench | 2 | claude_3_7_sonnet_20250219high__sab_selfdebug | claude_sonnet_4_5_20250929high__sab_selfdebug | 102 | 19 | 12 | 12 | 59 | 1 | 1 | 1 |
| scienceagentbench | 3 | claude_sonnet_4_5_20250929high__sab_selfdebug | gpt_5_2025_08_07medium__sab_selfdebug | 102 | 19 | 12 | 12 | 59 | 1 | 1 | 1 |
| scienceagentbench | 4 | gpt_5_2025_08_07medium__sab_selfdebug | claude_sonnet_4_5_20250929default__sab_selfdebug | 102 | 18 | 13 | 12 | 59 | 1 | 1 | 1 |
| scienceagentbench | 5 | claude_sonnet_4_5_20250929default__sab_selfdebug | claude_opus_4_1_20250805default__sab_selfdebug | 102 | 19 | 11 | 9 | 63 | 0.823803 | 1 | 0.924235 |
| scienceagentbench | 6 | claude_opus_4_1_20250805default__sab_selfdebug | o4_mini_2025_04_16high__sab_selfdebug | 102 | 14 | 14 | 14 | 60 | 1 | 1 | 1 |
| scienceagentbench | 7 | o4_mini_2025_04_16high__sab_selfdebug | o4_mini_2025_04_16low__sab_selfdebug | 102 | 16 | 12 | 12 | 62 | 1 | 1 | 1 |
| scienceagentbench | 8 | o4_mini_2025_04_16low__sab_selfdebug | claude_opus_4_1_20250805high__sab_selfdebug | 102 | 14 | 14 | 13 | 61 | 1 | 1 | 1 |
| scienceagentbench | 9 | claude_opus_4_1_20250805high__sab_selfdebug | claude_3_7_sonnet_20250219low__sab_selfdebug | 102 | 13 | 14 | 13 | 62 | 1 | 1 | 1 |
| scienceagentbench | 10 | claude_3_7_sonnet_20250219low__sab_selfdebug | gpt_4_1_2025_04_14default__sab_selfdebug | 102 | 14 | 12 | 11 | 65 | 1 | 1 | 1 |
| scienceagentbench | 11 | gpt_4_1_2025_04_14default__sab_selfdebug | claude_haiku_4_5_20251001high__sab_selfdebug | 102 | 15 | 10 | 9 | 68 | 1 | 1 | 1 |
| scienceagentbench | 12 | claude_haiku_4_5_20251001high__sab_selfdebug | deepseek_r1default__sab_selfdebug | 102 | 14 | 10 | 10 | 68 | 1 | 1 | 1 |
| scienceagentbench | 13 | deepseek_r1default__sab_selfdebug | claude_3_7_sonnet_20250219default__sab_selfdebug | 102 | 9 | 15 | 14 | 64 | 1 | 1 | 1 |
| scienceagentbench | 14 | claude_3_7_sonnet_20250219default__sab_selfdebug | o4_mini_2025_04_16high__hal_generalist | 102 | 7 | 16 | 15 | 64 | 1 | 1 | 1 |
| scienceagentbench | 15 | o4_mini_2025_04_16high__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 102 | 12 | 10 | 8 | 72 | 0.814529 | 1 | 0.924235 |
| scienceagentbench | 16 | o4_mini_2025_04_16low__hal_generalist | claude_haiku_4_5_20251001default__sab_selfdebug | 102 | 8 | 12 | 11 | 71 | 1 | 1 | 1 |
| scienceagentbench | 17 | claude_haiku_4_5_20251001default__sab_selfdebug | gemini_2_5_pro_preview_03_25default__sab_selfdebug | 102 | 8 | 11 | 11 | 72 | 1 | 1 | 1 |
| scienceagentbench | 18 | gemini_2_5_pro_preview_03_25default__sab_selfdebug | claude_3_7_sonnet_20250219high__hal_generalist | 102 | 7 | 12 | 11 | 72 | 1 | 1 | 1 |
| scienceagentbench | 19 | claude_3_7_sonnet_20250219high__hal_generalist | deepseek_v3default__sab_selfdebug | 102 | 6 | 12 | 10 | 74 | 0.831812 | 1 | 0.924235 |
| scienceagentbench | 20 | deepseek_v3default__sab_selfdebug | gemini_2_0_flashdefault__sab_selfdebug | 102 | 10 | 6 | 3 | 83 | 0.507812 | 1 | 0.707388 |
| scienceagentbench | 21 | gemini_2_0_flashdefault__sab_selfdebug | claude_3_7_sonnet_20250219default__hal_generalist | 102 | 5 | 8 | 6 | 83 | 0.790527 | 1 | 0.915669 |
| scienceagentbench | 22 | claude_3_7_sonnet_20250219default__hal_generalist | o3_2025_04_16default__hal_generalist | 102 | 3 | 8 | 7 | 84 | 1 | 1 | 1 |
| scienceagentbench | 23 | o3_2025_04_16default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 102 | 3 | 7 | 4 | 88 | 0.548828 | 1 | 0.722142 |
| scienceagentbench | 24 | gpt_4_1_2025_04_14default__hal_generalist | deepseek_v3default__hal_generalist | 102 | 0 | 7 | 1 | 94 | 0.0703125 | 1 | 0.164795 |
| swebench_verified_mini | 1 | claude_sonnet_4_5_20250929default__sweagent | claude_opus_4_1_20250805default__sweagent | 50 | 29 | 7 | 4 | 10 | 0.548828 | 1 | 0.653367 |
| swebench_verified_mini | 2 | claude_opus_4_1_20250805default__sweagent | gpt_5_2025_08_07default__sweagent | 50 | 28 | 5 | 4 | 13 | 1 | 1 | 1 |
| swebench_verified_mini | 3 | gpt_5_2025_08_07default__sweagent | claude_opus_4_1_20250805high__hal_generalist | 50 | 25 | 7 | 3 | 15 | 0.34375 | 1 | 0.423177 |
| swebench_verified_mini | 4 | claude_opus_4_1_20250805high__hal_generalist | o3_2025_04_16default__sweagent | 47 | 21 | 7 | 5 | 14 | 0.774414 | 1 | 0.85607 |
| swebench_verified_mini | 5 | o3_2025_04_16default__sweagent | claude_opus_4_1_20250805default__hal_generalist | 47 | 18 | 8 | 8 | 13 | 1 | 1 | 1 |
| swebench_verified_mini | 6 | claude_opus_4_1_20250805default__hal_generalist | claude_haiku_4_5_20251001high__hal_generalist | 50 | 17 | 9 | 5 | 19 | 0.42395 | 1 | 0.508427 |
| swebench_verified_mini | 7 | claude_haiku_4_5_20251001high__hal_generalist | claude_sonnet_4_5_20250929high__hal_generalist | 50 | 13 | 9 | 7 | 21 | 0.803619 | 1 | 0.882352 |
| swebench_verified_mini | 8 | claude_sonnet_4_5_20250929high__hal_generalist | claude_3_7_sonnet_20250219high__hal_generalist | 50 | 12 | 8 | 7 | 23 | 1 | 1 | 1 |
| swebench_verified_mini | 9 | claude_3_7_sonnet_20250219high__hal_generalist | claude_opus_4_20250514default__hal_generalist | 50 | 12 | 7 | 5 | 26 | 0.774414 | 1 | 0.85607 |
| swebench_verified_mini | 10 | claude_opus_4_20250514default__hal_generalist | claude_sonnet_4_5_20250929default__hal_generalist | 50 | 11 | 6 | 6 | 27 | 1 | 1 | 1 |
| swebench_verified_mini | 11 | claude_sonnet_4_5_20250929default__hal_generalist | claude_opus_4_20250514high__hal_generalist | 50 | 9 | 8 | 6 | 27 | 0.790527 | 1 | 0.87092 |
| swebench_verified_mini | 12 | claude_opus_4_20250514high__hal_generalist | claude_3_7_sonnet_20250219default__hal_generalist | 49 | 8 | 7 | 5 | 29 | 0.774414 | 1 | 0.85607 |
| swebench_verified_mini | 13 | claude_3_7_sonnet_20250219default__hal_generalist | claude_haiku_4_5_20251001default__hal_generalist | 48 | 6 | 7 | 6 | 29 | 1 | 1 | 1 |
| swebench_verified_mini | 14 | claude_haiku_4_5_20251001default__hal_generalist | claude_haiku_4_5default__hal_generalist | 49 | 5 | 7 | 7 | 30 | 1 | 1 | 1 |
| swebench_verified_mini | 15 | claude_haiku_4_5default__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 5 | 7 | 2 | 36 | 0.179688 | 1 | 0.243327 |
| swebench_verified_mini | 16 | gpt_5_2025_08_07medium__hal_generalist | deepseek_v3default__hal_generalist | 50 | 2 | 5 | 3 | 40 | 0.726562 | 1 | 0.819906 |
| swebench_verified_mini | 17 | deepseek_v3default__hal_generalist | deepseek_r1default__hal_generalist | 50 | 1 | 4 | 2 | 43 | 0.6875 | 1 | 0.778528 |
| swebench_verified_mini | 18 | deepseek_r1default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 0 | 3 | 3 | 44 | 1 | 1 | 1 |
| swebench_verified_mini | 19 | o4_mini_2025_04_16low__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 0 | 3 | 1 | 46 | 0.625 | 1 | 0.712719 |
| swebench_verified_mini | 20 | gemini_2_0_flashdefault__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 0 | 1 | 1 | 48 | 1 | 1 | 1 |
| swebench_verified_mini | 21 | gpt_4_1_2025_04_14default__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 0 | 1 | 1 | 48 | 1 | 1 | 1 |
| swebench_verified_mini | 22 | gpt_4o_2024_11_20default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 0 | 1 | 1 | 48 | 1 | 1 | 1 |
| swebench_verified_mini | 23 | o4_mini_2025_04_16high__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 0 | 1 | 0 | 49 | 1 | 1 | 1 |
| swebench_verified_mini | 24 | o3_2025_04_16medium__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 0 | 0 | 0 | 50 | 1 | 1 | 1 |
| swebench_verified_mini | 25 | o3_mini_2025_01_31high__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 0 | 0 | 0 | 50 | 1 | 1 | 1 |
| taubench_airline | 1 | claude_opus_4_20250514high__taubench_fewshot | claude_opus_4_1high__taubench_fewshot | 50 | 25 | 8 | 6 | 11 | 0.790527 | 1 | 0.951116 |
| taubench_airline | 2 | claude_opus_4_1high__taubench_fewshot | o4_mini_2025_04_16high__taubench_fewshot | 50 | 25 | 6 | 5 | 14 | 1 | 1 | 1 |
| taubench_airline | 3 | o4_mini_2025_04_16high__taubench_fewshot | claude_3_7_sonnet_20250219default__hal_generalist | 50 | 20 | 10 | 8 | 12 | 0.814529 | 1 | 0.951116 |
| taubench_airline | 4 | claude_3_7_sonnet_20250219default__hal_generalist | claude_opus_4_20250514default__taubench_fewshot | 50 | 16 | 12 | 12 | 10 | 1 | 1 | 1 |
| taubench_airline | 5 | claude_opus_4_20250514default__taubench_fewshot | gpt_4_1_2025_04_14default__taubench_fewshot | 50 | 20 | 8 | 8 | 14 | 1 | 1 | 1 |
| taubench_airline | 6 | gpt_4_1_2025_04_14default__taubench_fewshot | o4_mini_2025_04_16high__taubench_toolcalling | 50 | 21 | 7 | 7 | 15 | 1 | 1 | 1 |
| taubench_airline | 7 | o4_mini_2025_04_16high__taubench_toolcalling | claude_opus_4_1default__hal_generalist | 50 | 19 | 9 | 8 | 14 | 1 | 1 | 1 |
| taubench_airline | 8 | claude_opus_4_1default__hal_generalist | claude_opus_4_1default__taubench_fewshot | 50 | 14 | 13 | 13 | 10 | 1 | 1 | 1 |
| taubench_airline | 9 | claude_opus_4_1default__taubench_fewshot | o3_2025_04_16medium__taubench_toolcalling | 50 | 19 | 8 | 8 | 15 | 1 | 1 | 1 |
| taubench_airline | 10 | o3_2025_04_16medium__taubench_toolcalling | claude_3_7_sonnethigh__taubench_toolcalling | 50 | 17 | 10 | 9 | 14 | 1 | 1 | 1 |
| taubench_airline | 11 | claude_3_7_sonnethigh__taubench_toolcalling | claude_opus_4_1high__taubench_toolcalling | 50 | 17 | 9 | 9 | 15 | 1 | 1 | 1 |
| taubench_airline | 12 | claude_opus_4_1high__taubench_toolcalling | gpt_5high__taubench_fewshot | 50 | 22 | 4 | 4 | 20 | 1 | 1 | 1 |
| taubench_airline | 13 | gpt_5high__taubench_fewshot | claude_opus_4_1default__taubench_toolcalling | 50 | 19 | 7 | 6 | 18 | 1 | 1 | 1 |
| taubench_airline | 14 | claude_opus_4_1default__taubench_toolcalling | gpt_5minimal__taubench_fewshot | 50 | 18 | 7 | 7 | 18 | 1 | 1 | 1 |
| taubench_airline | 15 | gpt_5minimal__taubench_fewshot | gpt_5_2025_08_07medium__taubench_toolcalling | 50 | 16 | 9 | 8 | 17 | 1 | 1 | 1 |
| taubench_airline | 16 | gpt_5_2025_08_07medium__taubench_toolcalling | o3_2025_04_16default__taubench_fewshot | 50 | 18 | 6 | 6 | 20 | 1 | 1 | 1 |
| taubench_airline | 17 | o3_2025_04_16default__taubench_fewshot | o4_mini_2025_04_16low__taubench_fewshot | 50 | 17 | 7 | 7 | 19 | 1 | 1 | 1 |
| taubench_airline | 18 | o4_mini_2025_04_16low__taubench_fewshot | deepseek_chatdefault__taubench_toolcalling | 49 | 16 | 7 | 6 | 20 | 1 | 1 | 1 |
| taubench_airline | 19 | deepseek_chatdefault__taubench_toolcalling | claude_3_7_sonnet_20250219high__hal_generalist | 49 | 12 | 10 | 9 | 18 | 1 | 1 | 1 |
| taubench_airline | 20 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnetdefault__taubench_toolcalling | 50 | 12 | 10 | 10 | 18 | 1 | 1 | 1 |
| taubench_airline | 21 | claude_3_7_sonnetdefault__taubench_toolcalling | claude_opus_4_20250514default__hal_generalist | 50 | 11 | 11 | 11 | 17 | 1 | 1 | 1 |
| taubench_airline | 22 | claude_opus_4_20250514default__hal_generalist | claude_opus_4_20250514high__hal_generalist | 50 | 11 | 11 | 11 | 17 | 1 | 1 | 1 |
| taubench_airline | 23 | claude_opus_4_20250514high__hal_generalist | gemini_2_0_flashdefault__taubench_fewshot | 50 | 11 | 11 | 11 | 17 | 1 | 1 | 1 |
| taubench_airline | 24 | gemini_2_0_flashdefault__taubench_fewshot | o3_2025_04_03default__taubench_fewshot | 50 | 10 | 12 | 12 | 16 | 1 | 1 | 1 |
| taubench_airline | 25 | o3_2025_04_03default__taubench_fewshot | o3_mini_2025_01_31high__taubench_fewshot | 50 | 9 | 13 | 11 | 17 | 0.83882 | 1 | 0.95406 |
| taubench_airline | 26 | o3_mini_2025_01_31high__taubench_fewshot | gpt_5minimal__hal_generalist | 50 | 10 | 10 | 9 | 21 | 1 | 1 | 1 |
| taubench_airline | 27 | gpt_5minimal__hal_generalist | deepseek_r1default__taubench_fewshot | 50 | 8 | 11 | 10 | 21 | 1 | 1 | 1 |
| taubench_airline | 28 | deepseek_r1default__taubench_fewshot | deepseek_r1default__taubench_toolcalling | 50 | 12 | 6 | 6 | 26 | 1 | 1 | 1 |
| taubench_airline | 29 | deepseek_r1default__taubench_toolcalling | gpt_4_1_2025_04_14default__taubench_toolcalling | 50 | 10 | 8 | 8 | 24 | 1 | 1 | 1 |
| taubench_airline | 30 | gpt_4_1_2025_04_14default__taubench_toolcalling | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 11 | 7 | 7 | 25 | 1 | 1 | 1 |
| taubench_airline | 31 | o4_mini_2025_04_16low__taubench_toolcalling | deepseek_v3default__taubench_fewshot | 50 | 10 | 8 | 7 | 25 | 1 | 1 | 1 |
| taubench_airline | 32 | deepseek_v3default__taubench_fewshot | claude_opus_4_1high__hal_generalist | 50 | 10 | 7 | 6 | 27 | 1 | 1 | 1 |
| taubench_airline | 33 | claude_opus_4_1high__hal_generalist | gpt_5high__hal_generalist | 50 | 7 | 9 | 8 | 26 | 1 | 1 | 1 |
| taubench_airline | 34 | gpt_5high__hal_generalist | gemini_2_0_flash_001high__taubench_toolcalling | 50 | 6 | 9 | 8 | 27 | 1 | 1 | 1 |
| taubench_airline | 35 | gemini_2_0_flash_001high__taubench_toolcalling | gemini_2_0_flashdefault__hal_generalist | 50 | 2 | 12 | 9 | 27 | 0.663624 | 1 | 0.842744 |
| taubench_airline | 36 | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 5 | 6 | 6 | 33 | 1 | 1 | 1 |
| taubench_airline | 37 | o4_mini_2025_04_16low__hal_generalist | o3_2025_04_16default__hal_generalist | 50 | 4 | 7 | 6 | 33 | 1 | 1 | 1 |
| taubench_airline | 38 | o3_2025_04_16default__hal_generalist | deepseek_v3default__hal_generalist | 50 | 2 | 8 | 7 | 33 | 1 | 1 | 1 |
| taubench_airline | 39 | deepseek_v3default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 2 | 7 | 7 | 34 | 1 | 1 | 1 |
| taubench_airline | 40 | o4_mini_2025_04_16high__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 3 | 6 | 5 | 36 | 1 | 1 | 1 |
| taubench_airline | 41 | gpt_4_1_2025_04_14default__hal_generalist | deepseek_r1default__hal_generalist | 50 | 2 | 6 | 3 | 39 | 0.507812 | 1 | 0.720307 |
| usaco | 1 | gpt_5_2025_08_07default__usaco_episodic_semantic | o4_mini_2025_04_16high__usaco_episodic_semantic | 307 | 165 | 49 | 13 | 80 | 4.81752e-06 | 6.26278e-05 | 9.53032e-06 |
| usaco | 2 | o4_mini_2025_04_16high__usaco_episodic_semantic | o3_mini_2025_01_31high__usaco_episodic_semantic | 307 | 140 | 38 | 13 | 116 | 0.000621043 | 0.00403678 | 0.000941916 |
| usaco | 3 | o3_mini_2025_01_31high__usaco_episodic_semantic | claude_opus_4_1default__usaco_episodic_semantic | 307 | 121 | 32 | 27 | 127 | 0.602923 | 0.870889 | 0.637977 |
| usaco | 4 | claude_opus_4_1default__usaco_episodic_semantic | o3_2025_04_16default__usaco_episodic_semantic | 307 | 103 | 45 | 39 | 120 | 0.585647 | 0.870889 | 0.626987 |
| usaco | 5 | o3_2025_04_16default__usaco_episodic_semantic | gpt_4_1_2025_04_14default__usaco_episodic_semantic | 307 | 107 | 35 | 31 | 134 | 0.712231 | 0.888767 | 0.736511 |
| usaco | 6 | gpt_4_1_2025_04_14default__usaco_episodic_semantic | deepseek_v3default__usaco_episodic_semantic | 307 | 107 | 31 | 13 | 156 | 0.00955988 | 0.0414261 | 0.012608 |
| usaco | 7 | deepseek_v3default__usaco_episodic_semantic | deepseek_r1default__usaco_episodic_semantic | 306 | 93 | 26 | 24 | 163 | 0.887725 | 0.961702 | 0.897588 |
| usaco | 8 | deepseek_r1default__usaco_episodic_semantic | o3_mini_2025_01_31low__usaco_episodic_semantic | 306 | 86 | 31 | 22 | 167 | 0.271679 | 0.706366 | 0.30522 |
| usaco | 9 | o3_mini_2025_01_31low__usaco_episodic_semantic | o4_mini_2025_04_16low__usaco_episodic_semantic | 307 | 84 | 24 | 11 | 188 | 0.0409596 | 0.133119 | 0.0517684 |
| usaco | 10 | o4_mini_2025_04_16low__usaco_episodic_semantic | claude_3_7_sonnet_20250219default__usaco_episodic_semantic | 307 | 66 | 29 | 24 | 188 | 0.583132 | 0.870889 | 0.626987 |
| usaco | 11 | claude_3_7_sonnet_20250219default__usaco_episodic_semantic | gemini_2_0_flashdefault__usaco_episodic_semantic | 307 | 55 | 35 | 28 | 189 | 0.449963 | 0.870889 | 0.493332 |
| usaco | 12 | gemini_2_0_flashdefault__usaco_episodic_semantic | claude_3_7_sonnet_20250219high__usaco_episodic_semantic | 307 | 45 | 38 | 37 | 187 | 1 | 1 | 1 |
| usaco | 13 | claude_3_7_sonnet_20250219high__usaco_episodic_semantic | gpt_4_1_2025_04_14default__hal_generalist | 307 | 35 | 47 | 43 | 182 | 0.752033 | 0.888767 | 0.768933 |


Tango 95% excludes 0 iff uncorrected p ≤ 0.05 on 4769 of 5032 pairs in this variant; excluded pairs (n_shared < 0.9 n_i): 0.


Pairs where they disagree:

| benchmark | a | b | n_shared | n10 | n01 | p | Tango lo | Tango hi | adjacent |
|---|---|---|---|---|---|---|---|---|---|
| assistantbench | claude_3_7_sonnet_20250219default__hal_generalist | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | claude_3_7_sonnet_20250219high__browser-use | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | claude_opus_4_1high__browser-use | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | deepseek_r1default__browser-use | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | deepseek_r1default__hal_generalist | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | deepseek_v3default__browser-use | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | deepseek_v3default__hal_generalist | gemini_2_0_flashdefault__browser-use | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| assistantbench | deepseek_v3default__hal_generalist | gpt_5default__browser-use | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| assistantbench | deepseek_v3default__hal_generalist | gpt_5minimal__browser-use | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| assistantbench | deepseek_v3default__hal_generalist | o3_2025_04_16default__hal_generalist | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| corebench_hard | claude_3_7_sonnet_20250219default__coreagent | o4_mini_2025_04_16low__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_3_7_sonnet_20250219default__hal_generalist | claude_3_7_sonnet_20250219high__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | claude_3_7_sonnet_20250219default__hal_generalist | gemini_2_5_pro_preview_03_25default__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | claude_3_7_sonnet_20250219high__coreagent | claude_opus_4_5_20251101default__coreagent | 45 | 3 | 11 | 0.057373 | 0.0165 | 0.3383 | False |
| corebench_hard | claude_3_7_sonnet_20250219high__coreagent | claude_opus_4_5_20251101high__coreagent | 45 | 4 | 12 | 0.0768127 | 0.0039 | 0.3461 | False |
| corebench_hard | claude_3_7_sonnet_20250219high__coreagent | gpt_oss_120bhigh__coreagent | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_3_7_sonnet_20250219high__hal_generalist | o3_2025_04_16default__hal_generalist | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__coreagent | claude_opus_4_1default__coreagent | 45 | 4 | 12 | 0.0768127 | 0.0039 | 0.3461 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__coreagent | o3_2025_04_16default__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__coreagent | o3_mini_2025_01_31low__coreagent | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__coreagent | o4_mini_2025_04_16low__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | claude_opus_4_1high__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | claude_sonnet_4_5high__coreagent | 45 | 3 | 11 | 0.057373 | 0.0165 | 0.3383 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | gemini_2_0_flashdefault__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | gpt_5medium__hal_generalist | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | gpt_oss_120bhigh__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_3_7_sonnetdefault__hal_generalist | deepseek_v3default__coreagent | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_3_7_sonnetdefault__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_3_7_sonnethigh__hal_generalist | deepseek_chat_v3_1default__coreagent | 45 | 12 | 4 | 0.0768127 | -0.3461 | -0.0039 | False |
| corebench_hard | claude_haiku_4_5default__coreagent | claude_sonnet_4_5high__hal_generalist | 45 | 4 | 12 | 0.0768127 | 0.0039 | 0.3461 | False |
| corebench_hard | claude_opus_4_1default__claude_code | o3_2025_04_16default__coreagent | 45 | 12 | 4 | 0.0768127 | -0.3461 | -0.0039 | False |
| corebench_hard | claude_opus_4_1default__claude_code | o4_mini_2025_04_16high__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_opus_4_1default__coreagent | claude_opus_4_5_20251101default__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_1default__coreagent | claude_sonnet_4_5default__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_1default__coreagent | gemini_3_pro_previewdefault__hal_generalist | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_opus_4_1default__hal_generalist | deepseek_chat_v3_1default__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_opus_4_1default__hal_generalist | o3_mini_2025_01_31low__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_opus_4_1default__hal_generalist | o4_mini_2025_04_16low__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_1high__coreagent | o4_mini_2025_04_16high__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_1high__hal_generalist | o3_2025_04_16default__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_1high__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_5_20251101default__coreagent | o3_2025_04_16medium__hal_generalist | 45 | 14 | 5 | 0.0635681 | -0.3774 | -0.0108 | False |
| corebench_hard | claude_opus_4_5_20251101default__coreagent | o4_mini_2025_04_16high__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_5_20251101default__hal_generalist | deepseek_v3default__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_opus_4_5_20251101default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_5_20251101high__coreagent | o3_2025_04_16default__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_5_20251101high__coreagent | o4_mini_2025_04_16high__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_sonnet_4_20250514default__claude_code | claude_sonnet_4_20250514default__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_sonnet_4_20250514default__claude_code | claude_sonnet_4_5_20250929default__claude_code | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | claude_sonnet_4_20250514default__claude_code | o3_2025_04_16default__coreagent | 45 | 16 | 6 | 0.0524788 | -0.4078 | -0.0189 | False |
| corebench_hard | claude_sonnet_4_20250514high__coreagent | deepseek_chat_v3_1default__coreagent | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_sonnet_4_20250514high__coreagent | o3_mini_2025_01_31low__coreagent | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_sonnet_4_5_20250929default__claude_code | claude_sonnet_4_5high__coreagent | 45 | 12 | 4 | 0.0768127 | -0.3461 | -0.0039 | False |
| corebench_hard | claude_sonnet_4_5default__coreagent | o3_mini_2025_01_31low__coreagent | 45 | 12 | 4 | 0.0768127 | -0.3461 | -0.0039 | False |
| corebench_hard | claude_sonnet_4_5default__hal_generalist | deepseek_v3default__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_sonnet_4_5default__hal_generalist | o3_2025_04_16default__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_sonnet_4_5default__hal_generalist | o3_mini_2025_01_31medium__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_sonnet_4_5high__coreagent | o3_2025_04_16default__coreagent | 45 | 14 | 5 | 0.0635681 | -0.3774 | -0.0108 | False |
| corebench_hard | claude_sonnet_4_5high__coreagent | o4_mini_2025_04_16high__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_sonnet_4_5high__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | deepseek_chat_v3_0324default__hal_generalist | o3_2025_04_16medium__hal_generalist | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_chat_v3_0324default__hal_generalist | o4_mini_2025_04_16high__coreagent | 45 | 3 | 11 | 0.057373 | 0.0165 | 0.3383 | False |
| corebench_hard | deepseek_chat_v3_0324default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | deepseek_chat_v3_1default__coreagent | gemini_3_pro_previewdefault__coreagent | 45 | 5 | 14 | 0.0635681 | 0.0108 | 0.3774 | False |
| corebench_hard | deepseek_r1_0528default__hal_generalist | gemini_2_5_pro_preview_03_25default__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_r1_0528default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | deepseek_r1default__coreagent | o3_2025_04_16default__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | deepseek_r1default__coreagent | o3_2025_04_16medium__hal_generalist | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_r1default__hal_generalist | o3_2025_04_16default__hal_generalist | 45 | 0 | 4 | 0.125 | 0.0032 | 0.2073 | False |
| corebench_hard | deepseek_r1default__hal_generalist | o3_2025_04_16medium__hal_generalist | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | deepseek_v3default__coreagent | gemini_2_5_pro_preview_03_25default__hal_generalist | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | deepseek_v3default__hal_generalist | gemini_2_5_pro_preview_03_25default__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_v3default__hal_generalist | o3_2025_04_16default__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | gemini_2_0_flashdefault__coreagent | o4_mini_2025_04_16high__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | gemini_2_0_flashdefault__hal_generalist | gemini_2_5_pro_preview_03_25default__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | gemini_2_0_flashdefault__hal_generalist | o3_mini_2025_01_31low__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | gemini_2_5_pro_preview_03_25default__coreagent | gpt_oss_120bhigh__hal_generalist | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | gemini_2_5_pro_preview_03_25default__hal_generalist | o4_mini_2025_04_16low__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | gemini_2_5_pro_preview_03_25default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 45 | 0 | 5 | 0.0625 | 0.0237 | 0.2350 | False |
| corebench_hard | gemini_3_pro_previewdefault__coreagent | o4_mini_2025_04_16low__coreagent | 45 | 16 | 6 | 0.0524788 | -0.4078 | -0.0189 | False |
| corebench_hard | gemini_3_pro_previewdefault__hal_generalist | o4_mini_2025_04_16low__coreagent | 45 | 12 | 4 | 0.0768127 | -0.3461 | -0.0039 | False |
| corebench_hard | gemini_3_pro_previewdefault__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 45 | 15 | 6 | 0.0783539 | -0.3846 | -0.0004 | False |
| corebench_hard | gpt_oss_120bdefault__coreagent | o4_mini_2025_04_16high__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | gpt_oss_120bdefault__hal_generalist | o3_2025_04_16medium__hal_generalist | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | gpt_oss_120bhigh__coreagent | o3_2025_04_16default__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | gpt_oss_120bhigh__coreagent | o4_mini_2025_04_16high__hal_generalist | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| gaia | claude_3_7_sonnet_20250219default__hf_open_deep_research | deepseek_v3default__hf_open_deep_research | 165 | 31 | 17 | 0.0594634 | -0.1677 | -0.0026 | False |
| gaia | claude_3_7_sonnet_20250219high__hf_open_deep_research | o3_mini_2025_01_31high__hal_generalist | 165 | 29 | 47 | 0.0504524 | 0.0056 | 0.2104 | False |
| gaia | claude_opus_4_1default__hal_generalist | o4_mini_2025_04_16high__hf_open_deep_research | 165 | 32 | 18 | 0.0649086 | -0.1692 | -0.0009 | False |
| gaia | claude_opus_4_1high__hal_generalist | gpt_5_2025_08_07default__hal_generalist | 165 | 35 | 20 | 0.0580641 | -0.1788 | -0.0029 | False |
| gaia | claude_opus_4_20250514high__hal_generalist | o4_mini_2025_04_16high__hf_open_deep_research | 165 | 36 | 21 | 0.0627367 | -0.1802 | -0.0013 | False |
| gaia | claude_sonnet_4_5default__hf_open_deep_research | deepseek_chat_v3_0324default__hal_generalist | 165 | 30 | 16 | 0.054076 | -0.1662 | -0.0044 | False |
| gaia | claude_sonnet_4_5high__hal_generalist | gpt_5_2025_08_07default__hf_open_deep_research | 164 | 32 | 18 | 0.0649086 | -0.1702 | -0.0009 | False |
| gaia | claude_sonnet_4_5high__hf_open_deep_research | deepseek_chat_v3_0324default__hal_generalist | 165 | 30 | 16 | 0.054076 | -0.1662 | -0.0044 | False |
| gaia | deepseek_chat_v3_0324default__hal_generalist | deepseek_r1default__hal_generalist | 165 | 14 | 27 | 0.0595839 | 0.0028 | 0.1563 | False |
| gaia | deepseek_chat_v3_0324default__hal_generalist | deepseek_v3default__hf_open_deep_research | 165 | 8 | 18 | 0.0755187 | 0.0000 | 0.1250 | False |
| gaia | deepseek_r1default__hf_open_deep_research | o3_2025_04_16default__hf_open_deep_research | 165 | 14 | 27 | 0.0595839 | 0.0028 | 0.1563 | False |
| gaia | deepseek_r1default__hf_open_deep_research | o3_mini_2025_01_31low__hal_generalist | 165 | 20 | 35 | 0.0580641 | 0.0029 | 0.1788 | False |
| gaia | deepseek_v3default__hal_generalist | deepseek_v3default__hf_open_deep_research | 165 | 26 | 13 | 0.0532519 | -0.1546 | -0.0048 | False |
| onlinemind2web | claude_sonnet_4_20250514default__seeact | gpt_5_2025_08_07medium__seeact | 300 | 27 | 44 | 0.0568147 | 0.0017 | 0.1125 | False |
| onlinemind2web | claude_sonnet_4_20250514high__seeact | gpt_4_1_2025_04_14default__seeact | 300 | 54 | 35 | 0.0557783 | -0.1252 | -0.0017 | False |
| onlinemind2web | deepseek_r1default__browser-use | o4_mini_2025_04_16high__seeact | 300 | 40 | 60 | 0.0568879 | 0.0014 | 0.1319 | False |
| onlinemind2web | gemini_2_0_flashdefault__seeact | o4_mini_2025_04_16high__seeact | 300 | 24 | 40 | 0.0599412 | 0.0011 | 0.1066 | False |
| onlinemind2web | gpt_4_1_2025_04_14default__browser-use | gpt_4_1_2025_04_14default__seeact | 300 | 51 | 33 | 0.0629723 | -0.1202 | -0.0001 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | claude_opus_4_1default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | claude_opus_4_1high__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | gpt_5default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | o3_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | claude_opus_4_1default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | claude_opus_4_1high__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | gpt_5default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | o3_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | o4_mini_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | claude_sonnet_4_5high__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | deepseek_r1default__hal_generalist | 65 | 5 | 0 | 0.0625 | -0.1678 | -0.0168 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | deepseek_r1default__scicode_zero_shot_agent_ | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | deepseek_r1default__tool_calling_agent | 65 | 5 | 0 | 0.0625 | -0.1678 | -0.0168 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | deepseek_v3default__hal_generalist | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | deepseek_v3default__tool_calling_agent | 65 | 5 | 0 | 0.0625 | -0.1678 | -0.0168 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | gemini_2_0_flashdefault__hal_generalist | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | gemini_2_0_flashdefault__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | gpt_4_1_2025_04_14default__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | o4_mini_2025_04_16high__hal_generalist | 64 | 4 | 0 | 0.125 | -0.1500 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | claude_sonnet_4_5high__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | deepseek_r1default__hal_generalist | 65 | 5 | 0 | 0.0625 | -0.1678 | -0.0168 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | deepseek_r1default__scicode_zero_shot_agent_ | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | deepseek_r1default__tool_calling_agent | 65 | 5 | 0 | 0.0625 | -0.1678 | -0.0168 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | deepseek_v3default__hal_generalist | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | deepseek_v3default__tool_calling_agent | 65 | 5 | 0 | 0.0625 | -0.1678 | -0.0168 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | gemini_2_0_flashdefault__hal_generalist | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | gemini_2_0_flashdefault__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | gpt_4_1_2025_04_14default__hal_generalist | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | gpt_4_1_2025_04_14default__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | o4_mini_2025_04_16high__hal_generalist | 64 | 4 | 0 | 0.125 | -0.1500 | -0.0023 | False |
| scicode | claude_sonnet_4_5_20250929default__tool_calling_agent | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_sonnet_4_5high__tool_calling_agent | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | claude_sonnet_4_5high__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | deepseek_r1default__hal_generalist | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__hal_generalist | gpt_5default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__hal_generalist | o3_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__hal_generalist | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__hal_generalist | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | gpt_5default__tool_calling_agent | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | o3_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 63 | 0 | 4 | 0.125 | 0.0024 | 0.1522 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__tool_calling_agent | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__tool_calling_agent | gpt_5default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__tool_calling_agent | o3_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__tool_calling_agent | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__tool_calling_agent | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__tool_calling_agent | o4_mini_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__hal_generalist | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__hal_generalist | gpt_5default__tool_calling_agent | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__hal_generalist | o3_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__hal_generalist | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__hal_generalist | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 63 | 0 | 4 | 0.125 | 0.0024 | 0.1522 | False |
| scicode | deepseek_v3default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__scicode_zero_shot_agent_ | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__tool_calling_agent | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__tool_calling_agent | gpt_5default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__tool_calling_agent | o3_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__tool_calling_agent | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__tool_calling_agent | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__tool_calling_agent | o4_mini_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | gpt_5default__tool_calling_agent | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | o3_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 63 | 0 | 4 | 0.125 | 0.0024 | 0.1522 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | gemini_2_0_flashdefault__tool_calling_agent | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | gemini_2_0_flashdefault__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | gpt_4_1_2025_04_14default__tool_calling_agent | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | gpt_4_1_2025_04_14default__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | o3_2025_04_16default__hal_generalist | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | o3_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16default__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | o3_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16high__hal_generalist | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | o4_mini_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | o4_mini_2025_04_16high__hal_generalist | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 64 | 0 | 5 | 0.0625 | 0.0171 | 0.1702 | False |
| scienceagentbench | claude_3_7_sonnet_20250219default__hal_generalist | claude_haiku_4_5_20251001default__sab_selfdebug | 102 | 4 | 12 | 0.0768127 | 0.0017 | 0.1625 | False |
| scienceagentbench | claude_3_7_sonnet_20250219default__sab_selfdebug | gemini_2_0_flashdefault__sab_selfdebug | 102 | 16 | 6 | 0.0524788 | -0.1921 | -0.0085 | False |
| scienceagentbench | claude_3_7_sonnet_20250219high__hal_generalist | o4_mini_2025_04_16high__sab_selfdebug | 102 | 6 | 16 | 0.0524788 | 0.0085 | 0.1921 | False |
| scienceagentbench | claude_3_7_sonnet_20250219high__sab_selfdebug | o4_mini_2025_04_16high__hal_generalist | 102 | 14 | 5 | 0.0635681 | -0.1775 | -0.0049 | False |
| scienceagentbench | claude_3_7_sonnet_20250219low__sab_selfdebug | deepseek_v3default__sab_selfdebug | 102 | 17 | 7 | 0.0639147 | -0.1953 | -0.0042 | False |
| scienceagentbench | claude_haiku_4_5_20251001default__sab_selfdebug | o3_2025_04_16default__hal_generalist | 102 | 15 | 6 | 0.0783539 | -0.1808 | -0.0002 | False |
| scienceagentbench | claude_haiku_4_5_20251001high__sab_selfdebug | o3_2025_04_16medium__sab_selfdebug | 102 | 6 | 16 | 0.0524788 | 0.0085 | 0.1921 | False |
| scienceagentbench | claude_sonnet_4_5_20250929default__sab_selfdebug | o4_mini_2025_04_16low__hal_generalist | 102 | 17 | 7 | 0.0639147 | -0.1953 | -0.0042 | False |
| scienceagentbench | deepseek_r1default__sab_selfdebug | o3_2025_04_16medium__sab_selfdebug | 102 | 8 | 18 | 0.0755187 | 0.0001 | 0.1984 | False |
| scienceagentbench | deepseek_v3default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 102 | 1 | 7 | 0.0703125 | 0.0058 | 0.1268 | True |
| scienceagentbench | gemini_2_5_pro_preview_03_25default__sab_selfdebug | gpt_5_2025_08_07medium__sab_selfdebug | 102 | 10 | 22 | 0.0501025 | 0.0094 | 0.2261 | False |
| scienceagentbench | o3_2025_04_16default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 102 | 7 | 17 | 0.0639147 | 0.0042 | 0.1953 | False |
| swebench_verified_mini | claude_3_7_sonnet_20250219high__hal_generalist | claude_opus_4_1_20250805default__hal_generalist | 50 | 2 | 9 | 0.0654297 | 0.0117 | 0.2779 | False |
| swebench_verified_mini | claude_haiku_4_5default__hal_generalist | deepseek_v3default__hal_generalist | 50 | 9 | 2 | 0.0654297 | -0.2779 | -0.0117 | False |
| swebench_verified_mini | claude_opus_4_1_20250805default__hal_generalist | claude_opus_4_1_20250805default__sweagent | 50 | 2 | 9 | 0.0654297 | 0.0117 | 0.2779 | False |
| swebench_verified_mini | deepseek_v3default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 4 | 0 | 0.125 | -0.1884 | -0.0029 | False |
| swebench_verified_mini | deepseek_v3default__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 5 | 0 | 0.0625 | -0.2136 | -0.0215 | False |
| swebench_verified_mini | deepseek_v3default__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 5 | 0 | 0.0625 | -0.2136 | -0.0215 | False |
| swebench_verified_mini | deepseek_v3default__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 5 | 0 | 0.0625 | -0.2136 | -0.0215 | False |
| swebench_verified_mini | gemini_2_0_flashdefault__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 1 | 7 | 0.0703125 | 0.0116 | 0.2466 | False |
| swebench_verified_mini | gpt_5_2025_08_07medium__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 7 | 1 | 0.0703125 | -0.2466 | -0.0116 | False |
| taubench_airline | claude_3_7_sonnet_20250219default__hal_generalist | deepseek_r1default__taubench_fewshot | 50 | 18 | 8 | 0.0755187 | -0.3837 | -0.0001 | False |
| taubench_airline | claude_3_7_sonnet_20250219default__hal_generalist | deepseek_r1default__taubench_toolcalling | 50 | 18 | 8 | 0.0755187 | -0.3837 | -0.0001 | False |
| taubench_airline | claude_3_7_sonnet_20250219default__hal_generalist | gpt_4_1_2025_04_14default__taubench_toolcalling | 50 | 16 | 6 | 0.0524788 | -0.3713 | -0.0170 | False |
| taubench_airline | claude_3_7_sonnet_20250219default__hal_generalist | gpt_5minimal__hal_generalist | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_3_7_sonnet_20250219high__hal_generalist | claude_opus_4_1high__taubench_fewshot | 50 | 5 | 14 | 0.0635681 | 0.0098 | 0.3435 | False |
| taubench_airline | claude_3_7_sonnethigh__taubench_toolcalling | claude_opus_4_1high__hal_generalist | 50 | 17 | 7 | 0.0639147 | -0.3776 | -0.0083 | False |
| taubench_airline | claude_3_7_sonnethigh__taubench_toolcalling | deepseek_r1default__taubench_toolcalling | 50 | 12 | 4 | 0.0768127 | -0.3150 | -0.0035 | False |
| taubench_airline | claude_3_7_sonnethigh__taubench_toolcalling | deepseek_v3default__taubench_fewshot | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_3_7_sonnethigh__taubench_toolcalling | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 11 | 3 | 0.057373 | -0.3079 | -0.0149 | False |
| taubench_airline | claude_opus_4_1default__hal_generalist | deepseek_r1default__taubench_fewshot | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_opus_4_1default__hal_generalist | deepseek_r1default__taubench_toolcalling | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_opus_4_1default__hal_generalist | deepseek_v3default__taubench_fewshot | 50 | 17 | 7 | 0.0639147 | -0.3776 | -0.0083 | False |
| taubench_airline | claude_opus_4_1default__hal_generalist | gpt_4_1_2025_04_14default__taubench_toolcalling | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_opus_4_1default__taubench_fewshot | deepseek_r1default__taubench_fewshot | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_opus_4_1default__taubench_toolcalling | claude_opus_4_1high__hal_generalist | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_opus_4_1default__taubench_toolcalling | claude_opus_4_20250514high__taubench_fewshot | 50 | 3 | 11 | 0.057373 | 0.0149 | 0.3079 | False |
| taubench_airline | claude_opus_4_1default__taubench_toolcalling | deepseek_v3default__taubench_fewshot | 50 | 12 | 4 | 0.0768127 | -0.3150 | -0.0035 | False |
| taubench_airline | claude_opus_4_1high__hal_generalist | gpt_5high__taubench_fewshot | 50 | 7 | 17 | 0.0639147 | 0.0083 | 0.3776 | False |
| taubench_airline | claude_opus_4_1high__taubench_fewshot | claude_opus_4_20250514high__hal_generalist | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | claude_opus_4_1high__taubench_fewshot | gemini_2_0_flashdefault__taubench_fewshot | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | claude_opus_4_20250514default__hal_generalist | o4_mini_2025_04_16high__taubench_fewshot | 50 | 4 | 12 | 0.0768127 | 0.0035 | 0.3150 | False |
| taubench_airline | claude_opus_4_20250514default__taubench_fewshot | deepseek_r1default__taubench_fewshot | 50 | 16 | 6 | 0.0524788 | -0.3713 | -0.0170 | False |
| taubench_airline | claude_opus_4_20250514high__taubench_fewshot | o4_mini_2025_04_16low__taubench_fewshot | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | deepseek_chatdefault__taubench_toolcalling | gpt_5high__hal_generalist | 49 | 11 | 3 | 0.057373 | -0.3135 | -0.0152 | False |
| taubench_airline | deepseek_v3default__hal_generalist | deepseek_v3default__taubench_fewshot | 50 | 4 | 12 | 0.0768127 | 0.0035 | 0.3150 | False |
| taubench_airline | deepseek_v3default__hal_generalist | gpt_4_1_2025_04_14default__taubench_toolcalling | 50 | 5 | 14 | 0.0635681 | 0.0098 | 0.3435 | False |
| taubench_airline | deepseek_v3default__taubench_fewshot | gpt_4_1_2025_04_14default__hal_generalist | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | deepseek_v3default__taubench_fewshot | gpt_5high__taubench_fewshot | 50 | 5 | 14 | 0.0635681 | 0.0098 | 0.3435 | False |
| taubench_airline | gemini_2_0_flash_001high__taubench_toolcalling | gemini_2_0_flashdefault__taubench_fewshot | 50 | 4 | 12 | 0.0768127 | 0.0035 | 0.3150 | False |
| taubench_airline | gemini_2_0_flash_001high__taubench_toolcalling | gpt_5_2025_08_07medium__taubench_toolcalling | 50 | 7 | 17 | 0.0639147 | 0.0083 | 0.3776 | False |
| taubench_airline | gemini_2_0_flashdefault__hal_generalist | o3_mini_2025_01_31high__taubench_fewshot | 50 | 6 | 15 | 0.0783539 | 0.0004 | 0.3501 | False |
| taubench_airline | gpt_4_1_2025_04_14default__taubench_fewshot | gpt_5minimal__hal_generalist | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | gpt_4_1_2025_04_14default__taubench_fewshot | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 16 | 6 | 0.0524788 | -0.3713 | -0.0170 | False |
| taubench_airline | gpt_4_1_2025_04_14default__taubench_toolcalling | o4_mini_2025_04_16high__hal_generalist | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | gpt_5_2025_08_07medium__taubench_toolcalling | gpt_5high__hal_generalist | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | gpt_5high__hal_generalist | gpt_5minimal__taubench_fewshot | 50 | 6 | 16 | 0.0524788 | 0.0170 | 0.3713 | False |
| taubench_airline | gpt_5high__taubench_fewshot | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 12 | 4 | 0.0768127 | -0.3150 | -0.0035 | False |
| taubench_airline | gpt_5minimal__hal_generalist | o3_2025_04_16default__hal_generalist | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | o3_2025_04_16default__hal_generalist | o3_mini_2025_01_31high__taubench_fewshot | 50 | 8 | 18 | 0.0755187 | 0.0001 | 0.3837 | False |
| taubench_airline | o3_2025_04_16medium__taubench_toolcalling | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | o3_mini_2025_01_31high__taubench_fewshot | o4_mini_2025_04_16low__hal_generalist | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | o4_mini_2025_04_16high__hal_generalist | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 5 | 14 | 0.0635681 | 0.0098 | 0.3435 | False |
| usaco | gpt_4_1_2025_04_14default__hal_generalist | o4_mini_2025_04_16low__usaco_episodic_semantic | 307 | 28 | 45 | 0.06037 | 0.0008 | 0.1106 | False |
| usaco | gpt_4_1_2025_04_14default__usaco_episodic_semantic | o3_mini_2025_01_31high__usaco_episodic_semantic | 307 | 19 | 34 | 0.0534388 | 0.0025 | 0.0968 | False |


Excluding USACO: 0 of 265 adjacent pairs BH-adjacent, 1 uncorrected. Twin pairs: 39 of 278; 0 separate uncorrected.


Separable adjacent pairs with the execution-noise SE (§0):

| benchmark | r | upper | lower | n_shared | |n10 − n01| | |Δ| | p | q adjacent | exec SE | r used | source | systems |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| corebench_hard | 1 | claude_opus_4_5default__claude_code | claude_sonnet_4_5_20250929default__claude_code | 45 | 7 | 0.155556 | 0.0390625 | 1 | 0.076960 | 0.158333 | corebench_hard | 8 |
| usaco | 1 | gpt_5_2025_08_07default__usaco_episodic_semantic | o4_mini_2025_04_16high__usaco_episodic_semantic | 307 | 36 | 0.117264 | 4.81752e-06 | 6.26278e-05 | 0.023967 | 0.097720 | usaco | 1 |
| usaco | 2 | o4_mini_2025_04_16high__usaco_episodic_semantic | o3_mini_2025_01_31high__usaco_episodic_semantic | 307 | 25 | 0.081433 | 0.000621043 | 0.00403678 | 0.023967 | 0.097720 | usaco | 1 |
| usaco | 6 | gpt_4_1_2025_04_14default__usaco_episodic_semantic | deepseek_v3default__usaco_episodic_semantic | 307 | 18 | 0.058632 | 0.00955988 | 0.0414261 | 0.023967 | 0.097720 | usaco | 1 |
| usaco | 9 | o3_mini_2025_01_31low__usaco_episodic_semantic | o4_mini_2025_04_16low__usaco_episodic_semantic | 307 | 13 | 0.042345 | 0.0409596 | 0.133119 | 0.023967 | 0.097720 | usaco | 1 |


## 2b. Q1 (latest)

Rank the collapsed systems per benchmark (§0), form the K−1 adjacent pairs, compute each pair's 2×2 on shared tasks and its exact McNemar p. Family A = these K−1 p-values (BH); family B = all K(K−1)/2 pairs' p-values (BH). Counts below are adjacent pairs with p ≤ 0.05, with BH-A adjusted < 0.05, and with BH-B adjusted < 0.05. Horizon d*(r) = smallest d ≥ 1 with pair (r, r+d) BH-B separable; median over ranks r ≤ K//2 with censored ranks as +∞.


| benchmark | K | adjacent | p ≤ 0.05 | BH adjacent | BH all pairs | all pairs separable | median d* | censored |
|---|---|---|---|---|---|---|---|---|
| assistantbench | 30 | 29 | 0 | 0 | 0 | 0 | beyond | 15/15 |
| corebench_hard | 56 | 55 | 0 | 0 | 0 | 548 | 24.0 | 0/28 |
| gaia | 34 | 33 | 0 | 0 | 0 | 375 | 7.0 | 0/17 |
| onlinemind2web | 23 | 22 | 0 | 0 | 0 | 119 | 8.0 | 0/11 |
| scicode | 37 | 36 | 0 | 0 | 0 | 0 | beyond | 18/18 |
| scienceagentbench | 25 | 24 | 0 | 0 | 0 | 92 | 13.5 | 0/12 |
| swebench_verified_mini | 26 | 25 | 0 | 0 | 0 | 208 | 5.0 | 0/13 |
| taubench_airline | 42 | 41 | 0 | 0 | 0 | 204 | 23.0 | 0/21 |
| usaco | 14 | 13 | 4 | 1 | 3 | 72 | 2.0 | 0/7 |


Pooled: BH-adjacent 1 / 278 = 0.003597; uncorrected 4 / 278 = 0.014388; outcome Q1-A (Q1-A iff BH-adjacent share < 0.10 and uncorrected share < 0.20; Q1-B iff 0.10 ≤ BH share ≤ 0.50; Q1-C above).

Every adjacent pair with its 2×2 and p (upper = better-ranked system):


| benchmark | r | upper | lower | n_shared | n11 | n_upper_only | n_lower_only | n00 | p | q adjacent | q all pairs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| assistantbench | 1 | claude_opus_4_1high__hal_generalist | deepseek_v3default__hal_generalist | 33 | 3 | 2 | 1 | 27 | 1 | 1 | 1 |
| assistantbench | 2 | deepseek_v3default__hal_generalist | claude_3_7_sonnet_20250219low__browser-use | 33 | 1 | 3 | 2 | 27 | 1 | 1 | 1 |
| assistantbench | 3 | claude_3_7_sonnet_20250219low__browser-use | gpt_4_1_2025_04_14default__hal_generalist | 33 | 1 | 2 | 2 | 28 | 1 | 1 | 1 |
| assistantbench | 4 | gpt_4_1_2025_04_14default__hal_generalist | claude_opus_4_1default__hal_generalist | 33 | 1 | 2 | 1 | 29 | 1 | 1 | 1 |
| assistantbench | 5 | claude_opus_4_1default__hal_generalist | claude_sonnet_4_5high__browser-use | 33 | 0 | 2 | 2 | 29 | 1 | 1 | 1 |
| assistantbench | 6 | claude_sonnet_4_5high__browser-use | gpt_4_1_2025_04_14default__browser-use | 33 | 0 | 2 | 2 | 29 | 1 | 1 | 1 |
| assistantbench | 7 | gpt_4_1_2025_04_14default__browser-use | o3_2025_04_16medium__browser-use | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 8 | o3_2025_04_16medium__browser-use | o4_mini_2025_04_16default__browser-use | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 9 | o4_mini_2025_04_16default__browser-use | o4_mini_2025_04_16high__browser-use | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 10 | o4_mini_2025_04_16high__browser-use | o4_mini_2025_04_16high__hal_generalist | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 11 | o4_mini_2025_04_16high__hal_generalist | o4_mini_2025_04_16low__browser-use | 33 | 1 | 1 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 12 | o4_mini_2025_04_16low__browser-use | claude_3_7_sonnet_20250219default__browser-use | 33 | 0 | 2 | 1 | 30 | 1 | 1 | 1 |
| assistantbench | 13 | claude_3_7_sonnet_20250219default__browser-use | claude_3_7_sonnet_20250219high__hal_generalist | 33 | 0 | 1 | 1 | 31 | 1 | 1 | 1 |
| assistantbench | 14 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnet_20250219low__hal_generalist | 33 | 0 | 1 | 1 | 31 | 1 | 1 | 1 |
| assistantbench | 15 | claude_3_7_sonnet_20250219low__hal_generalist | claude_opus_4_1default__browser-use | 33 | 0 | 1 | 1 | 31 | 1 | 1 | 1 |
| assistantbench | 16 | claude_opus_4_1default__browser-use | claude_sonnet_4_5_20250929default__browser-use | 33 | 0 | 1 | 1 | 31 | 1 | 1 | 1 |
| assistantbench | 17 | claude_sonnet_4_5_20250929default__browser-use | gemini_2_0_flashdefault__hal_generalist | 33 | 0 | 1 | 1 | 31 | 1 | 1 | 1 |
| assistantbench | 18 | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16default__hal_generalist | 33 | 1 | 0 | 0 | 32 | 1 | 1 | 1 |
| assistantbench | 19 | o4_mini_2025_04_16default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 33 | 1 | 0 | 0 | 32 | 1 | 1 | 1 |
| assistantbench | 20 | o4_mini_2025_04_16low__hal_generalist | claude_3_7_sonnet_20250219default__hal_generalist | 33 | 0 | 1 | 0 | 32 | 1 | 1 | 1 |
| assistantbench | 21 | claude_3_7_sonnet_20250219default__hal_generalist | claude_3_7_sonnet_20250219high__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 22 | claude_3_7_sonnet_20250219high__browser-use | claude_opus_4_1high__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 23 | claude_opus_4_1high__browser-use | deepseek_r1default__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 24 | deepseek_r1default__browser-use | deepseek_r1default__hal_generalist | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 25 | deepseek_r1default__hal_generalist | deepseek_v3default__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 26 | deepseek_v3default__browser-use | gemini_2_0_flashdefault__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 27 | gemini_2_0_flashdefault__browser-use | gpt_5default__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 28 | gpt_5default__browser-use | gpt_5minimal__browser-use | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| assistantbench | 29 | gpt_5minimal__browser-use | o3_2025_04_16default__hal_generalist | 33 | 0 | 0 | 0 | 33 | 1 | 1 | 1 |
| corebench_hard | 1 | claude_opus_4_5default__claude_code | claude_opus_4_5_20251101default__coreagent | 45 | 29 | 6 | 5 | 5 | 1 | 1 | 1 |
| corebench_hard | 2 | claude_opus_4_5_20251101default__coreagent | claude_sonnet_4_5_20250929default__claude_code | 45 | 24 | 10 | 4 | 7 | 0.179565 | 1 | 0.305429 |
| corebench_hard | 3 | claude_sonnet_4_5_20250929default__claude_code | claude_opus_4_1default__coreagent | 45 | 22 | 6 | 1 | 16 | 0.125 | 1 | 0.231092 |
| corebench_hard | 4 | claude_opus_4_1default__coreagent | claude_sonnet_4_20250514default__claude_code | 45 | 17 | 6 | 4 | 18 | 0.753906 | 1 | 0.895845 |
| corebench_hard | 5 | claude_sonnet_4_20250514default__claude_code | claude_sonnet_4_5high__coreagent | 45 | 14 | 7 | 6 | 18 | 1 | 1 | 1 |
| corebench_hard | 6 | claude_sonnet_4_5high__coreagent | claude_opus_4_1default__claude_code | 45 | 14 | 6 | 5 | 20 | 1 | 1 | 1 |
| corebench_hard | 7 | claude_opus_4_1default__claude_code | claude_opus_4_1high__coreagent | 45 | 16 | 3 | 3 | 23 | 1 | 1 | 1 |
| corebench_hard | 8 | claude_opus_4_1high__coreagent | claude_opus_4_5_20251101high__coreagent | 45 | 13 | 6 | 6 | 20 | 1 | 1 | 1 |
| corebench_hard | 9 | claude_opus_4_5_20251101high__coreagent | gemini_3_pro_previewdefault__coreagent | 45 | 9 | 10 | 9 | 17 | 1 | 1 | 1 |
| corebench_hard | 10 | gemini_3_pro_previewdefault__coreagent | claude_3_7_sonnethigh__hal_generalist | 45 | 9 | 9 | 8 | 19 | 1 | 1 | 1 |
| corebench_hard | 11 | claude_3_7_sonnethigh__hal_generalist | claude_sonnet_4_5default__coreagent | 45 | 7 | 10 | 10 | 18 | 1 | 1 | 1 |
| corebench_hard | 12 | claude_sonnet_4_5default__coreagent | claude_3_7_sonnet_20250219default__coreagent | 45 | 8 | 9 | 8 | 20 | 1 | 1 | 1 |
| corebench_hard | 13 | claude_3_7_sonnet_20250219default__coreagent | claude_opus_4_1default__hal_generalist | 45 | 11 | 5 | 5 | 24 | 1 | 1 | 1 |
| corebench_hard | 14 | claude_opus_4_1default__hal_generalist | gemini_3_pro_previewdefault__hal_generalist | 45 | 9 | 7 | 7 | 22 | 1 | 1 | 1 |
| corebench_hard | 15 | gemini_3_pro_previewdefault__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 45 | 9 | 7 | 7 | 22 | 1 | 1 | 1 |
| corebench_hard | 16 | o4_mini_2025_04_16high__hal_generalist | claude_3_7_sonnet_20250219low__coreagent | 45 | 9 | 7 | 6 | 23 | 1 | 1 | 1 |
| corebench_hard | 17 | claude_3_7_sonnet_20250219low__coreagent | claude_opus_4_1high__hal_generalist | 45 | 7 | 8 | 8 | 22 | 1 | 1 | 1 |
| corebench_hard | 18 | claude_opus_4_1high__hal_generalist | claude_opus_4_5_20251101default__hal_generalist | 45 | 9 | 6 | 6 | 24 | 1 | 1 | 1 |
| corebench_hard | 19 | claude_opus_4_5_20251101default__hal_generalist | claude_sonnet_4_20250514high__coreagent | 45 | 7 | 8 | 8 | 22 | 1 | 1 | 1 |
| corebench_hard | 20 | claude_sonnet_4_20250514high__coreagent | claude_sonnet_4_5default__hal_generalist | 45 | 11 | 4 | 4 | 26 | 1 | 1 | 1 |
| corebench_hard | 21 | claude_sonnet_4_5default__hal_generalist | gpt_4_1_2025_04_14default__coreagent | 45 | 9 | 6 | 6 | 24 | 1 | 1 | 1 |
| corebench_hard | 22 | gpt_4_1_2025_04_14default__coreagent | claude_3_7_sonnet_20250219high__hal_generalist | 45 | 10 | 5 | 4 | 26 | 1 | 1 | 1 |
| corebench_hard | 23 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnetdefault__hal_generalist | 45 | 8 | 6 | 6 | 25 | 1 | 1 | 1 |
| corebench_hard | 24 | claude_3_7_sonnetdefault__hal_generalist | claude_opus_4_5_20251101high__hal_generalist | 45 | 6 | 8 | 8 | 23 | 1 | 1 | 1 |
| corebench_hard | 25 | claude_opus_4_5_20251101high__hal_generalist | claude_sonnet_4_20250514default__coreagent | 45 | 4 | 10 | 9 | 22 | 1 | 1 | 1 |
| corebench_hard | 26 | claude_sonnet_4_20250514default__coreagent | claude_sonnet_4_5high__hal_generalist | 45 | 6 | 7 | 7 | 25 | 1 | 1 | 1 |
| corebench_hard | 27 | claude_sonnet_4_5high__hal_generalist | claude_3_7_sonnet_20250219low__hal_generalist | 45 | 6 | 7 | 6 | 26 | 1 | 1 | 1 |
| corebench_hard | 28 | claude_3_7_sonnet_20250219low__hal_generalist | o4_mini_2025_04_16high__coreagent | 45 | 7 | 5 | 5 | 28 | 1 | 1 | 1 |
| corebench_hard | 29 | o4_mini_2025_04_16high__coreagent | claude_3_7_sonnet_20250219high__coreagent | 45 | 7 | 5 | 4 | 29 | 1 | 1 | 1 |
| corebench_hard | 30 | claude_3_7_sonnet_20250219high__coreagent | o3_2025_04_16default__coreagent | 45 | 5 | 6 | 6 | 28 | 1 | 1 | 1 |
| corebench_hard | 31 | o3_2025_04_16default__coreagent | claude_3_7_sonnet_20250219default__hal_generalist | 45 | 6 | 5 | 4 | 30 | 1 | 1 | 1 |
| corebench_hard | 32 | claude_3_7_sonnet_20250219default__hal_generalist | gemini_2_5_pro_preview_03_25default__coreagent | 45 | 5 | 5 | 5 | 30 | 1 | 1 | 1 |
| corebench_hard | 33 | gemini_2_5_pro_preview_03_25default__coreagent | gpt_4_1_2025_04_14default__hal_generalist | 45 | 4 | 6 | 6 | 29 | 1 | 1 | 1 |
| corebench_hard | 34 | gpt_4_1_2025_04_14default__hal_generalist | o3_2025_04_16medium__hal_generalist | 45 | 5 | 5 | 5 | 30 | 1 | 1 | 1 |
| corebench_hard | 35 | o3_2025_04_16medium__hal_generalist | deepseek_chat_v3_1default__coreagent | 45 | 3 | 7 | 6 | 29 | 1 | 1 | 1 |
| corebench_hard | 36 | deepseek_chat_v3_1default__coreagent | o3_mini_2025_01_31low__coreagent | 45 | 4 | 5 | 5 | 31 | 1 | 1 | 1 |
| corebench_hard | 37 | o3_mini_2025_01_31low__coreagent | deepseek_v3default__coreagent | 45 | 5 | 4 | 3 | 33 | 1 | 1 | 1 |
| corebench_hard | 38 | deepseek_v3default__coreagent | o4_mini_2025_04_16low__coreagent | 45 | 4 | 4 | 4 | 33 | 1 | 1 | 1 |
| corebench_hard | 39 | o4_mini_2025_04_16low__coreagent | o3_2025_04_16default__hal_generalist | 45 | 4 | 4 | 3 | 34 | 1 | 1 | 1 |
| corebench_hard | 40 | o3_2025_04_16default__hal_generalist | o3_mini_2025_01_31medium__coreagent | 45 | 3 | 4 | 4 | 34 | 1 | 1 | 1 |
| corebench_hard | 41 | o3_mini_2025_01_31medium__coreagent | o4_mini_2025_04_16low__hal_generalist | 45 | 1 | 6 | 6 | 32 | 1 | 1 | 1 |
| corebench_hard | 42 | o4_mini_2025_04_16low__hal_generalist | claude_haiku_4_5default__coreagent | 45 | 1 | 6 | 4 | 34 | 0.753906 | 1 | 0.895845 |
| corebench_hard | 43 | claude_haiku_4_5default__coreagent | gemini_2_0_flashdefault__coreagent | 45 | 1 | 4 | 4 | 36 | 1 | 1 | 1 |
| corebench_hard | 44 | gemini_2_0_flashdefault__coreagent | gpt_5medium__hal_generalist | 45 | 1 | 4 | 4 | 36 | 1 | 1 | 1 |
| corebench_hard | 45 | gpt_5medium__hal_generalist | gpt_oss_120bdefault__coreagent | 45 | 2 | 3 | 3 | 37 | 1 | 1 | 1 |
| corebench_hard | 46 | gpt_oss_120bdefault__coreagent | gpt_oss_120bhigh__coreagent | 45 | 2 | 3 | 3 | 37 | 1 | 1 | 1 |
| corebench_hard | 47 | gpt_oss_120bhigh__coreagent | deepseek_chat_v3_0324default__hal_generalist | 45 | 0 | 5 | 4 | 36 | 1 | 1 | 1 |
| corebench_hard | 48 | deepseek_chat_v3_0324default__hal_generalist | deepseek_r1_0528default__hal_generalist | 45 | 2 | 2 | 2 | 39 | 1 | 1 | 1 |
| corebench_hard | 49 | deepseek_r1_0528default__hal_generalist | deepseek_v3default__hal_generalist | 45 | 2 | 2 | 2 | 39 | 1 | 1 | 1 |
| corebench_hard | 50 | deepseek_v3default__hal_generalist | gpt_oss_120bdefault__hal_generalist | 45 | 2 | 2 | 2 | 39 | 1 | 1 | 1 |
| corebench_hard | 51 | gpt_oss_120bdefault__hal_generalist | gpt_oss_120bhigh__hal_generalist | 45 | 1 | 3 | 3 | 38 | 1 | 1 | 1 |
| corebench_hard | 52 | gpt_oss_120bhigh__hal_generalist | deepseek_r1default__coreagent | 45 | 1 | 3 | 1 | 40 | 0.625 | 1 | 0.783157 |
| corebench_hard | 53 | deepseek_r1default__coreagent | gemini_2_0_flashdefault__hal_generalist | 45 | 0 | 2 | 2 | 41 | 1 | 1 | 1 |
| corebench_hard | 54 | gemini_2_0_flashdefault__hal_generalist | gemini_2_5_pro_preview_03_25default__hal_generalist | 45 | 1 | 1 | 1 | 42 | 1 | 1 | 1 |
| corebench_hard | 55 | gemini_2_5_pro_preview_03_25default__hal_generalist | deepseek_r1default__hal_generalist | 45 | 0 | 2 | 1 | 42 | 1 | 1 | 1 |
| gaia | 1 | claude_sonnet_4_5default__hal_generalist | claude_sonnet_4_5high__hal_generalist | 165 | 107 | 16 | 10 | 32 | 0.32694 | 1 | 0.391908 |
| gaia | 2 | claude_sonnet_4_5high__hal_generalist | claude_opus_4_1high__hal_generalist | 165 | 96 | 21 | 17 | 31 | 0.627103 | 1 | 0.693895 |
| gaia | 3 | claude_opus_4_1high__hal_generalist | claude_opus_4_20250514high__hal_generalist | 165 | 92 | 21 | 15 | 37 | 0.405032 | 1 | 0.473381 |
| gaia | 4 | claude_opus_4_20250514high__hal_generalist | claude_3_7_sonnet_20250219high__hal_generalist | 165 | 80 | 27 | 26 | 32 | 1 | 1 | 1 |
| gaia | 5 | claude_3_7_sonnet_20250219high__hal_generalist | claude_opus_4_1default__hal_generalist | 165 | 74 | 32 | 32 | 27 | 1 | 1 | 1 |
| gaia | 6 | claude_opus_4_1default__hal_generalist | gpt_5_2025_08_07default__hf_open_deep_research | 164 | 85 | 21 | 18 | 40 | 0.749259 | 1 | 0.802164 |
| gaia | 7 | gpt_5_2025_08_07default__hf_open_deep_research | claude_haiku_4_5default__hal_generalist | 154 | 73 | 24 | 20 | 37 | 0.651588 | 1 | 0.712555 |
| gaia | 8 | claude_haiku_4_5default__hal_generalist | gpt_5_2025_08_07default__hal_generalist | 155 | 62 | 31 | 28 | 34 | 0.794844 | 1 | 0.836599 |
| gaia | 9 | gpt_5_2025_08_07default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 165 | 69 | 29 | 27 | 40 | 0.893853 | 1 | 0.921979 |
| gaia | 10 | o4_mini_2025_04_16low__hal_generalist | claude_opus_4default__hf_open_deep_research | 165 | 62 | 34 | 33 | 36 | 1 | 1 | 1 |
| gaia | 11 | claude_opus_4default__hf_open_deep_research | claude_3_7_sonnet_20250219default__hal_generalist | 165 | 69 | 26 | 24 | 46 | 0.887725 | 1 | 0.921979 |
| gaia | 12 | claude_3_7_sonnet_20250219default__hal_generalist | o4_mini_2025_04_16high__hf_open_deep_research | 165 | 63 | 30 | 29 | 43 | 1 | 1 | 1 |
| gaia | 13 | o4_mini_2025_04_16high__hf_open_deep_research | o4_mini_2025_04_16high__hal_generalist | 165 | 62 | 30 | 28 | 45 | 0.895683 | 1 | 0.921979 |
| gaia | 14 | o4_mini_2025_04_16high__hal_generalist | gpt_4_1_2025_04_14default__hf_open_deep_research | 164 | 52 | 37 | 31 | 44 | 0.544612 | 1 | 0.618477 |
| gaia | 15 | gpt_4_1_2025_04_14default__hf_open_deep_research | gpt_4_1_2025_04_14default__hal_generalist | 164 | 58 | 25 | 23 | 58 | 0.885433 | 1 | 0.921979 |
| gaia | 16 | gpt_4_1_2025_04_14default__hal_generalist | o4_mini_2025_04_16low__hf_open_deep_research | 164 | 49 | 32 | 30 | 53 | 0.899076 | 1 | 0.923776 |
| gaia | 17 | o4_mini_2025_04_16low__hf_open_deep_research | o3_mini_2025_01_31high__hal_generalist | 164 | 49 | 30 | 28 | 57 | 0.895683 | 1 | 0.921979 |
| gaia | 18 | o3_mini_2025_01_31high__hal_generalist | claude_3_7_sonnet_20250219default__hf_open_deep_research | 165 | 29 | 48 | 32 | 56 | 0.0929119 | 1 | 0.127754 |
| gaia | 19 | claude_3_7_sonnet_20250219default__hf_open_deep_research | deepseek_v3default__hal_generalist | 165 | 32 | 29 | 28 | 76 | 1 | 1 | 1 |
| gaia | 20 | deepseek_v3default__hal_generalist | claude_3_7_sonnet_20250219high__hf_open_deep_research | 165 | 32 | 28 | 27 | 78 | 1 | 1 | 1 |
| gaia | 21 | claude_3_7_sonnet_20250219high__hf_open_deep_research | o3_mini_2025_01_31low__hal_generalist | 165 | 24 | 35 | 32 | 74 | 0.807195 | 1 | 0.844844 |
| gaia | 22 | o3_mini_2025_01_31low__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 165 | 29 | 27 | 25 | 84 | 0.889884 | 1 | 0.921979 |
| gaia | 23 | gemini_2_0_flashdefault__hal_generalist | o3_2025_04_16default__hf_open_deep_research | 165 | 24 | 30 | 30 | 81 | 1 | 1 | 1 |
| gaia | 24 | o3_2025_04_16default__hf_open_deep_research | claude_sonnet_4_5default__hf_open_deep_research | 165 | 28 | 26 | 23 | 88 | 0.77545 | 1 | 0.825479 |
| gaia | 25 | claude_sonnet_4_5default__hf_open_deep_research | claude_sonnet_4_5high__hf_open_deep_research | 165 | 37 | 14 | 14 | 100 | 1 | 1 | 1 |
| gaia | 26 | claude_sonnet_4_5high__hf_open_deep_research | claude_opus_4_20250514default__hal_generalist | 165 | 19 | 32 | 31 | 83 | 1 | 1 | 1 |
| gaia | 27 | claude_opus_4_20250514default__hal_generalist | deepseek_r1default__hal_generalist | 165 | 20 | 30 | 30 | 85 | 1 | 1 | 1 |
| gaia | 28 | deepseek_r1default__hal_generalist | deepseek_v3default__hf_open_deep_research | 165 | 29 | 21 | 18 | 97 | 0.749259 | 1 | 0.802164 |
| gaia | 29 | deepseek_v3default__hf_open_deep_research | claude_opus_4_1default__hf_open_deep_research | 165 | 20 | 27 | 22 | 96 | 0.568172 | 1 | 0.64263 |
| gaia | 30 | claude_opus_4_1default__hf_open_deep_research | deepseek_r1default__hf_open_deep_research | 165 | 26 | 16 | 15 | 108 | 1 | 1 | 1 |
| gaia | 31 | deepseek_r1default__hf_open_deep_research | deepseek_chat_v3_0324default__hal_generalist | 165 | 23 | 18 | 14 | 110 | 0.596615 | 1 | 0.668066 |
| gaia | 32 | deepseek_chat_v3_0324default__hal_generalist | gemini_2_0_flashdefault__hf_open_deep_research | 165 | 13 | 24 | 19 | 109 | 0.542384 | 1 | 0.61845 |
| gaia | 33 | gemini_2_0_flashdefault__hf_open_deep_research | o3_mini_2025_01_31high__hf_open_deep_research | 164 | 15 | 17 | 15 | 117 | 0.86005 | 1 | 0.898488 |
| onlinemind2web | 1 | gpt_5_2025_08_07medium__seeact | gemini_2_5_pro_preview_03_25default__browser-use | 300 | 74 | 53 | 49 | 124 | 0.766604 | 1 | 0.843265 |
| onlinemind2web | 2 | gemini_2_5_pro_preview_03_25default__browser-use | claude_sonnet_4_20250514default__browser-use | 300 | 87 | 36 | 33 | 144 | 0.809949 | 1 | 0.883263 |
| onlinemind2web | 3 | claude_sonnet_4_20250514default__browser-use | claude_3_7_sonnet_20250219high__browser-use | 300 | 81 | 39 | 37 | 143 | 0.908777 | 1 | 0.970266 |
| onlinemind2web | 4 | claude_3_7_sonnet_20250219high__browser-use | claude_sonnet_4_20250514high__browser-use | 300 | 78 | 40 | 40 | 142 | 1 | 1 | 1 |
| onlinemind2web | 5 | claude_sonnet_4_20250514high__browser-use | o3_2025_04_16default__seeact | 300 | 74 | 44 | 43 | 139 | 1 | 1 | 1 |
| onlinemind2web | 6 | o3_2025_04_16default__seeact | claude_3_7_sonnet_20250219default__browser-use | 300 | 67 | 50 | 48 | 135 | 0.919607 | 1 | 0.970266 |
| onlinemind2web | 7 | claude_3_7_sonnet_20250219default__browser-use | claude_sonnet_4_20250514default__seeact | 300 | 65 | 50 | 45 | 140 | 0.681743 | 1 | 0.784004 |
| onlinemind2web | 8 | claude_sonnet_4_20250514default__seeact | claude_sonnet_4_20250514high__seeact | 300 | 76 | 34 | 34 | 156 | 1 | 1 | 1 |
| onlinemind2web | 9 | claude_sonnet_4_20250514high__seeact | gpt_4_1_2025_04_14default__browser-use | 300 | 60 | 50 | 49 | 141 | 1 | 1 | 1 |
| onlinemind2web | 10 | gpt_4_1_2025_04_14default__browser-use | deepseek_v3default__browser-use | 300 | 71 | 38 | 26 | 165 | 0.168643 | 1 | 0.268344 |
| onlinemind2web | 11 | deepseek_v3default__browser-use | gpt_5_2025_08_07medium__browser-use | 300 | 54 | 43 | 42 | 161 | 1 | 1 | 1 |
| onlinemind2web | 12 | gpt_5_2025_08_07medium__browser-use | o4_mini_2025_04_16high__seeact | 300 | 43 | 53 | 53 | 151 | 1 | 1 | 1 |
| onlinemind2web | 13 | o4_mini_2025_04_16high__seeact | o4_mini_2025_04_16low__seeact | 300 | 65 | 31 | 30 | 174 | 1 | 1 | 1 |
| onlinemind2web | 14 | o4_mini_2025_04_16low__seeact | claude_3_7_sonnet_20250219high__seeact | 300 | 59 | 36 | 32 | 173 | 0.716301 | 1 | 0.812664 |
| onlinemind2web | 15 | claude_3_7_sonnet_20250219high__seeact | gpt_4_1_2025_04_14default__seeact | 300 | 54 | 37 | 37 | 172 | 1 | 1 | 1 |
| onlinemind2web | 16 | gpt_4_1_2025_04_14default__seeact | gemini_2_0_flashdefault__browser-use | 300 | 48 | 43 | 39 | 170 | 0.740653 | 1 | 0.832823 |
| onlinemind2web | 17 | gemini_2_0_flashdefault__browser-use | o3_2025_04_16default__browser-use | 300 | 52 | 35 | 35 | 178 | 1 | 1 | 1 |
| onlinemind2web | 18 | o3_2025_04_16default__browser-use | claude_3_7_sonnet_20250219default__seeact | 300 | 36 | 51 | 49 | 164 | 0.920411 | 1 | 0.970266 |
| onlinemind2web | 19 | claude_3_7_sonnet_20250219default__seeact | gemini_2_0_flashdefault__seeact | 300 | 48 | 37 | 32 | 183 | 0.630456 | 1 | 0.744133 |
| onlinemind2web | 20 | gemini_2_0_flashdefault__seeact | deepseek_r1default__browser-use | 300 | 35 | 45 | 41 | 179 | 0.746534 | 1 | 0.835722 |
| onlinemind2web | 21 | deepseek_r1default__browser-use | o4_mini_2025_04_16high__browser-use | 300 | 32 | 44 | 28 | 196 | 0.0763692 | 1 | 0.131438 |
| onlinemind2web | 22 | o4_mini_2025_04_16high__browser-use | o4_mini_2025_04_16low__browser-use | 300 | 36 | 24 | 19 | 221 | 0.542384 | 1 | 0.666132 |
| scicode | 1 | o3_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 4 | 2 | 2 | 57 | 1 | 1 | 1 |
| scicode | 2 | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | claude_opus_4_1default__tool_calling_agent | 65 | 4 | 2 | 1 | 58 | 1 | 1 | 1 |
| scicode | 3 | claude_opus_4_1default__tool_calling_agent | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 2 | 3 | 2 | 57 | 1 | 1 | 1 |
| scicode | 4 | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | claude_opus_4_1high__tool_calling_agent | 64 | 1 | 3 | 3 | 57 | 1 | 1 | 1 |
| scicode | 5 | claude_opus_4_1high__tool_calling_agent | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 1 | 3 | 3 | 58 | 1 | 1 | 1 |
| scicode | 6 | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | gpt_5default__tool_calling_agent | 65 | 2 | 2 | 2 | 59 | 1 | 1 | 1 |
| scicode | 7 | gpt_5default__tool_calling_agent | o3_2025_04_16low__hal_generalist | 65 | 3 | 1 | 1 | 60 | 1 | 1 | 1 |
| scicode | 8 | o3_2025_04_16low__hal_generalist | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 3 | 1 | 1 | 60 | 1 | 1 | 1 |
| scicode | 9 | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__hal_generalist | 65 | 2 | 2 | 2 | 59 | 1 | 1 | 1 |
| scicode | 10 | o4_mini_2025_04_16low__hal_generalist | claude_3_7_sonnet_20250219high__tool_calling_agent | 65 | 1 | 3 | 2 | 59 | 1 | 1 | 1 |
| scicode | 11 | claude_3_7_sonnet_20250219high__tool_calling_agent | o3_2025_04_16default__scicode_zero_shot_agent_ | 65 | 1 | 2 | 2 | 60 | 1 | 1 | 1 |
| scicode | 12 | o3_2025_04_16default__scicode_zero_shot_agent_ | o4_mini_2025_04_16high__tool_calling_agent | 65 | 0 | 3 | 3 | 59 | 1 | 1 | 1 |
| scicode | 13 | o4_mini_2025_04_16high__tool_calling_agent | o4_mini_2025_04_16low__tool_calling_agent | 65 | 3 | 0 | 0 | 62 | 1 | 1 | 1 |
| scicode | 14 | o4_mini_2025_04_16low__tool_calling_agent | claude_3_7_sonnet_20250219default__hal_generalist | 64 | 1 | 2 | 1 | 60 | 1 | 1 | 1 |
| scicode | 15 | claude_3_7_sonnet_20250219default__hal_generalist | claude_3_7_sonnet_20250219default__tool_calling_agent | 64 | 1 | 1 | 1 | 61 | 1 | 1 | 1 |
| scicode | 16 | claude_3_7_sonnet_20250219default__tool_calling_agent | claude_3_7_sonnet_20250219high__hal_generalist | 65 | 0 | 2 | 2 | 61 | 1 | 1 | 1 |
| scicode | 17 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | 65 | 0 | 2 | 2 | 61 | 1 | 1 | 1 |
| scicode | 18 | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | claude_sonnet_4_5_20250929default__tool_calling_agent | 65 | 1 | 1 | 1 | 62 | 1 | 1 | 1 |
| scicode | 19 | claude_sonnet_4_5_20250929default__tool_calling_agent | deepseek_v3default__scicode_zero_shot_agent_ | 65 | 0 | 2 | 2 | 61 | 1 | 1 | 1 |
| scicode | 20 | deepseek_v3default__scicode_zero_shot_agent_ | o3_2025_04_16default__hal_generalist | 65 | 0 | 2 | 2 | 61 | 1 | 1 | 1 |
| scicode | 21 | o3_2025_04_16default__hal_generalist | o4_mini_2025_04_16default__tool_calling_agent | 65 | 0 | 2 | 2 | 61 | 1 | 1 | 1 |
| scicode | 22 | o4_mini_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16high__hal_generalist | 64 | 1 | 1 | 0 | 62 | 1 | 1 | 1 |
| scicode | 23 | o4_mini_2025_04_16high__hal_generalist | claude_sonnet_4_5high__tool_calling_agent | 64 | 0 | 1 | 1 | 62 | 1 | 1 | 1 |
| scicode | 24 | claude_sonnet_4_5high__tool_calling_agent | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | 65 | 0 | 1 | 1 | 63 | 1 | 1 | 1 |
| scicode | 25 | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | gemini_2_0_flashdefault__tool_calling_agent | 65 | 1 | 0 | 0 | 64 | 1 | 1 | 1 |
| scicode | 26 | gemini_2_0_flashdefault__tool_calling_agent | gpt_4_1_2025_04_14default__hal_generalist | 65 | 0 | 1 | 1 | 63 | 1 | 1 | 1 |
| scicode | 27 | gpt_4_1_2025_04_14default__hal_generalist | gpt_4_1_2025_04_14default__tool_calling_agent | 65 | 0 | 1 | 1 | 63 | 1 | 1 | 1 |
| scicode | 28 | gpt_4_1_2025_04_14default__tool_calling_agent | o4_mini_2025_04_16default__hal_generalist | 65 | 0 | 1 | 1 | 63 | 1 | 1 | 1 |
| scicode | 29 | o4_mini_2025_04_16default__hal_generalist | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | 65 | 0 | 1 | 0 | 64 | 1 | 1 | 1 |
| scicode | 30 | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | claude_haiku_4_5default__tool_calling_agent | 65 | 0 | 0 | 0 | 65 | 1 | 1 | 1 |
| scicode | 31 | claude_haiku_4_5default__tool_calling_agent | deepseek_r1default__hal_generalist | 65 | 0 | 0 | 0 | 65 | 1 | 1 | 1 |
| scicode | 32 | deepseek_r1default__hal_generalist | deepseek_r1default__scicode_zero_shot_agent_ | 64 | 0 | 0 | 0 | 64 | 1 | 1 | 1 |
| scicode | 33 | deepseek_r1default__scicode_zero_shot_agent_ | deepseek_r1default__tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 1 | 1 | 1 |
| scicode | 34 | deepseek_r1default__tool_calling_agent | deepseek_v3default__hal_generalist | 64 | 0 | 0 | 0 | 64 | 1 | 1 | 1 |
| scicode | 35 | deepseek_v3default__hal_generalist | deepseek_v3default__tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 1 | 1 | 1 |
| scicode | 36 | deepseek_v3default__tool_calling_agent | gemini_2_0_flashdefault__hal_generalist | 64 | 0 | 0 | 0 | 64 | 1 | 1 | 1 |
| scienceagentbench | 1 | o3_2025_04_16medium__sab_selfdebug | claude_3_7_sonnet_20250219high__sab_selfdebug | 102 | 24 | 10 | 7 | 61 | 0.629059 | 1 | 0.792931 |
| scienceagentbench | 2 | claude_3_7_sonnet_20250219high__sab_selfdebug | claude_sonnet_4_5_20250929high__sab_selfdebug | 102 | 19 | 12 | 12 | 59 | 1 | 1 | 1 |
| scienceagentbench | 3 | claude_sonnet_4_5_20250929high__sab_selfdebug | gpt_5_2025_08_07medium__sab_selfdebug | 102 | 19 | 12 | 12 | 59 | 1 | 1 | 1 |
| scienceagentbench | 4 | gpt_5_2025_08_07medium__sab_selfdebug | claude_sonnet_4_5_20250929default__sab_selfdebug | 102 | 18 | 13 | 12 | 59 | 1 | 1 | 1 |
| scienceagentbench | 5 | claude_sonnet_4_5_20250929default__sab_selfdebug | claude_opus_4_1_20250805default__sab_selfdebug | 102 | 19 | 11 | 9 | 63 | 0.823803 | 1 | 0.924235 |
| scienceagentbench | 6 | claude_opus_4_1_20250805default__sab_selfdebug | o4_mini_2025_04_16high__sab_selfdebug | 102 | 14 | 14 | 14 | 60 | 1 | 1 | 1 |
| scienceagentbench | 7 | o4_mini_2025_04_16high__sab_selfdebug | o4_mini_2025_04_16low__sab_selfdebug | 102 | 16 | 12 | 12 | 62 | 1 | 1 | 1 |
| scienceagentbench | 8 | o4_mini_2025_04_16low__sab_selfdebug | claude_opus_4_1_20250805high__sab_selfdebug | 102 | 14 | 14 | 13 | 61 | 1 | 1 | 1 |
| scienceagentbench | 9 | claude_opus_4_1_20250805high__sab_selfdebug | claude_3_7_sonnet_20250219low__sab_selfdebug | 102 | 13 | 14 | 13 | 62 | 1 | 1 | 1 |
| scienceagentbench | 10 | claude_3_7_sonnet_20250219low__sab_selfdebug | gpt_4_1_2025_04_14default__sab_selfdebug | 102 | 14 | 12 | 11 | 65 | 1 | 1 | 1 |
| scienceagentbench | 11 | gpt_4_1_2025_04_14default__sab_selfdebug | claude_haiku_4_5_20251001high__sab_selfdebug | 102 | 15 | 10 | 9 | 68 | 1 | 1 | 1 |
| scienceagentbench | 12 | claude_haiku_4_5_20251001high__sab_selfdebug | deepseek_r1default__sab_selfdebug | 102 | 14 | 10 | 10 | 68 | 1 | 1 | 1 |
| scienceagentbench | 13 | deepseek_r1default__sab_selfdebug | claude_3_7_sonnet_20250219default__sab_selfdebug | 102 | 9 | 15 | 14 | 64 | 1 | 1 | 1 |
| scienceagentbench | 14 | claude_3_7_sonnet_20250219default__sab_selfdebug | o4_mini_2025_04_16high__hal_generalist | 102 | 7 | 16 | 15 | 64 | 1 | 1 | 1 |
| scienceagentbench | 15 | o4_mini_2025_04_16high__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 102 | 12 | 10 | 8 | 72 | 0.814529 | 1 | 0.924235 |
| scienceagentbench | 16 | o4_mini_2025_04_16low__hal_generalist | claude_haiku_4_5_20251001default__sab_selfdebug | 102 | 8 | 12 | 11 | 71 | 1 | 1 | 1 |
| scienceagentbench | 17 | claude_haiku_4_5_20251001default__sab_selfdebug | gemini_2_5_pro_preview_03_25default__sab_selfdebug | 102 | 8 | 11 | 11 | 72 | 1 | 1 | 1 |
| scienceagentbench | 18 | gemini_2_5_pro_preview_03_25default__sab_selfdebug | claude_3_7_sonnet_20250219high__hal_generalist | 102 | 7 | 12 | 11 | 72 | 1 | 1 | 1 |
| scienceagentbench | 19 | claude_3_7_sonnet_20250219high__hal_generalist | deepseek_v3default__sab_selfdebug | 102 | 6 | 12 | 10 | 74 | 0.831812 | 1 | 0.924235 |
| scienceagentbench | 20 | deepseek_v3default__sab_selfdebug | gemini_2_0_flashdefault__sab_selfdebug | 102 | 10 | 6 | 3 | 83 | 0.507812 | 1 | 0.707388 |
| scienceagentbench | 21 | gemini_2_0_flashdefault__sab_selfdebug | claude_3_7_sonnet_20250219default__hal_generalist | 102 | 5 | 8 | 6 | 83 | 0.790527 | 1 | 0.915669 |
| scienceagentbench | 22 | claude_3_7_sonnet_20250219default__hal_generalist | o3_2025_04_16default__hal_generalist | 102 | 3 | 8 | 7 | 84 | 1 | 1 | 1 |
| scienceagentbench | 23 | o3_2025_04_16default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 102 | 3 | 7 | 4 | 88 | 0.548828 | 1 | 0.722142 |
| scienceagentbench | 24 | gpt_4_1_2025_04_14default__hal_generalist | deepseek_v3default__hal_generalist | 102 | 0 | 7 | 1 | 94 | 0.0703125 | 1 | 0.164795 |
| swebench_verified_mini | 1 | claude_opus_4_1_20250805default__sweagent | claude_sonnet_4_5_20250929default__sweagent | 50 | 30 | 4 | 4 | 12 | 1 | 1 | 1 |
| swebench_verified_mini | 2 | claude_sonnet_4_5_20250929default__sweagent | gpt_5_2025_08_07default__sweagent | 50 | 29 | 5 | 3 | 13 | 0.726562 | 1 | 0.819906 |
| swebench_verified_mini | 3 | gpt_5_2025_08_07default__sweagent | claude_opus_4_1_20250805high__hal_generalist | 50 | 25 | 7 | 3 | 15 | 0.34375 | 1 | 0.423177 |
| swebench_verified_mini | 4 | claude_opus_4_1_20250805high__hal_generalist | o3_2025_04_16default__sweagent | 47 | 21 | 7 | 5 | 14 | 0.774414 | 1 | 0.85607 |
| swebench_verified_mini | 5 | o3_2025_04_16default__sweagent | claude_opus_4_1_20250805default__hal_generalist | 47 | 18 | 8 | 8 | 13 | 1 | 1 | 1 |
| swebench_verified_mini | 6 | claude_opus_4_1_20250805default__hal_generalist | claude_haiku_4_5_20251001high__hal_generalist | 50 | 17 | 9 | 5 | 19 | 0.42395 | 1 | 0.51031 |
| swebench_verified_mini | 7 | claude_haiku_4_5_20251001high__hal_generalist | claude_sonnet_4_5_20250929high__hal_generalist | 50 | 13 | 9 | 7 | 21 | 0.803619 | 1 | 0.882352 |
| swebench_verified_mini | 8 | claude_sonnet_4_5_20250929high__hal_generalist | claude_3_7_sonnet_20250219high__hal_generalist | 50 | 12 | 8 | 7 | 23 | 1 | 1 | 1 |
| swebench_verified_mini | 9 | claude_3_7_sonnet_20250219high__hal_generalist | claude_opus_4_20250514default__hal_generalist | 50 | 12 | 7 | 5 | 26 | 0.774414 | 1 | 0.85607 |
| swebench_verified_mini | 10 | claude_opus_4_20250514default__hal_generalist | claude_sonnet_4_5_20250929default__hal_generalist | 50 | 11 | 6 | 6 | 27 | 1 | 1 | 1 |
| swebench_verified_mini | 11 | claude_sonnet_4_5_20250929default__hal_generalist | claude_opus_4_20250514high__hal_generalist | 50 | 9 | 8 | 6 | 27 | 0.790527 | 1 | 0.87092 |
| swebench_verified_mini | 12 | claude_opus_4_20250514high__hal_generalist | claude_3_7_sonnet_20250219default__hal_generalist | 49 | 8 | 7 | 5 | 29 | 0.774414 | 1 | 0.85607 |
| swebench_verified_mini | 13 | claude_3_7_sonnet_20250219default__hal_generalist | claude_haiku_4_5_20251001default__hal_generalist | 48 | 6 | 7 | 6 | 29 | 1 | 1 | 1 |
| swebench_verified_mini | 14 | claude_haiku_4_5_20251001default__hal_generalist | claude_haiku_4_5default__hal_generalist | 49 | 5 | 7 | 7 | 30 | 1 | 1 | 1 |
| swebench_verified_mini | 15 | claude_haiku_4_5default__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 5 | 7 | 2 | 36 | 0.179688 | 1 | 0.242317 |
| swebench_verified_mini | 16 | gpt_5_2025_08_07medium__hal_generalist | deepseek_v3default__hal_generalist | 50 | 2 | 5 | 3 | 40 | 0.726562 | 1 | 0.819906 |
| swebench_verified_mini | 17 | deepseek_v3default__hal_generalist | deepseek_r1default__hal_generalist | 50 | 1 | 4 | 2 | 43 | 0.6875 | 1 | 0.783991 |
| swebench_verified_mini | 18 | deepseek_r1default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 0 | 3 | 3 | 44 | 1 | 1 | 1 |
| swebench_verified_mini | 19 | o4_mini_2025_04_16low__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 0 | 3 | 1 | 46 | 0.625 | 1 | 0.717756 |
| swebench_verified_mini | 20 | gemini_2_0_flashdefault__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 0 | 1 | 1 | 48 | 1 | 1 | 1 |
| swebench_verified_mini | 21 | gpt_4_1_2025_04_14default__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 0 | 1 | 1 | 48 | 1 | 1 | 1 |
| swebench_verified_mini | 22 | gpt_4o_2024_11_20default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 0 | 1 | 1 | 48 | 1 | 1 | 1 |
| swebench_verified_mini | 23 | o4_mini_2025_04_16high__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 0 | 1 | 0 | 49 | 1 | 1 | 1 |
| swebench_verified_mini | 24 | o3_2025_04_16medium__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 0 | 0 | 0 | 50 | 1 | 1 | 1 |
| swebench_verified_mini | 25 | o3_mini_2025_01_31high__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 0 | 0 | 0 | 50 | 1 | 1 | 1 |
| taubench_airline | 1 | claude_opus_4_20250514high__taubench_fewshot | claude_opus_4_1high__taubench_fewshot | 50 | 25 | 8 | 6 | 11 | 0.790527 | 1 | 0.951116 |
| taubench_airline | 2 | claude_opus_4_1high__taubench_fewshot | o4_mini_2025_04_16high__taubench_fewshot | 50 | 25 | 6 | 5 | 14 | 1 | 1 | 1 |
| taubench_airline | 3 | o4_mini_2025_04_16high__taubench_fewshot | claude_3_7_sonnet_20250219default__hal_generalist | 50 | 20 | 10 | 8 | 12 | 0.814529 | 1 | 0.951116 |
| taubench_airline | 4 | claude_3_7_sonnet_20250219default__hal_generalist | claude_opus_4_20250514default__taubench_fewshot | 50 | 16 | 12 | 12 | 10 | 1 | 1 | 1 |
| taubench_airline | 5 | claude_opus_4_20250514default__taubench_fewshot | gpt_4_1_2025_04_14default__taubench_fewshot | 50 | 20 | 8 | 8 | 14 | 1 | 1 | 1 |
| taubench_airline | 6 | gpt_4_1_2025_04_14default__taubench_fewshot | o4_mini_2025_04_16high__taubench_toolcalling | 50 | 21 | 7 | 7 | 15 | 1 | 1 | 1 |
| taubench_airline | 7 | o4_mini_2025_04_16high__taubench_toolcalling | claude_opus_4_1default__hal_generalist | 50 | 19 | 9 | 8 | 14 | 1 | 1 | 1 |
| taubench_airline | 8 | claude_opus_4_1default__hal_generalist | claude_opus_4_1default__taubench_fewshot | 50 | 14 | 13 | 13 | 10 | 1 | 1 | 1 |
| taubench_airline | 9 | claude_opus_4_1default__taubench_fewshot | o3_2025_04_16medium__taubench_toolcalling | 50 | 19 | 8 | 8 | 15 | 1 | 1 | 1 |
| taubench_airline | 10 | o3_2025_04_16medium__taubench_toolcalling | claude_3_7_sonnethigh__taubench_toolcalling | 50 | 17 | 10 | 9 | 14 | 1 | 1 | 1 |
| taubench_airline | 11 | claude_3_7_sonnethigh__taubench_toolcalling | claude_opus_4_1high__taubench_toolcalling | 50 | 17 | 9 | 9 | 15 | 1 | 1 | 1 |
| taubench_airline | 12 | claude_opus_4_1high__taubench_toolcalling | gpt_5high__taubench_fewshot | 50 | 22 | 4 | 4 | 20 | 1 | 1 | 1 |
| taubench_airline | 13 | gpt_5high__taubench_fewshot | claude_opus_4_1default__taubench_toolcalling | 50 | 19 | 7 | 6 | 18 | 1 | 1 | 1 |
| taubench_airline | 14 | claude_opus_4_1default__taubench_toolcalling | gpt_5minimal__taubench_fewshot | 50 | 18 | 7 | 7 | 18 | 1 | 1 | 1 |
| taubench_airline | 15 | gpt_5minimal__taubench_fewshot | gpt_5_2025_08_07medium__taubench_toolcalling | 50 | 16 | 9 | 8 | 17 | 1 | 1 | 1 |
| taubench_airline | 16 | gpt_5_2025_08_07medium__taubench_toolcalling | o3_2025_04_16default__taubench_fewshot | 50 | 18 | 6 | 6 | 20 | 1 | 1 | 1 |
| taubench_airline | 17 | o3_2025_04_16default__taubench_fewshot | o4_mini_2025_04_16low__taubench_fewshot | 50 | 17 | 7 | 7 | 19 | 1 | 1 | 1 |
| taubench_airline | 18 | o4_mini_2025_04_16low__taubench_fewshot | deepseek_chatdefault__taubench_toolcalling | 49 | 16 | 7 | 6 | 20 | 1 | 1 | 1 |
| taubench_airline | 19 | deepseek_chatdefault__taubench_toolcalling | claude_3_7_sonnet_20250219high__hal_generalist | 49 | 12 | 10 | 9 | 18 | 1 | 1 | 1 |
| taubench_airline | 20 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnetdefault__taubench_toolcalling | 50 | 12 | 10 | 10 | 18 | 1 | 1 | 1 |
| taubench_airline | 21 | claude_3_7_sonnetdefault__taubench_toolcalling | claude_opus_4_20250514default__hal_generalist | 50 | 11 | 11 | 11 | 17 | 1 | 1 | 1 |
| taubench_airline | 22 | claude_opus_4_20250514default__hal_generalist | claude_opus_4_20250514high__hal_generalist | 50 | 11 | 11 | 11 | 17 | 1 | 1 | 1 |
| taubench_airline | 23 | claude_opus_4_20250514high__hal_generalist | gemini_2_0_flashdefault__taubench_fewshot | 50 | 11 | 11 | 11 | 17 | 1 | 1 | 1 |
| taubench_airline | 24 | gemini_2_0_flashdefault__taubench_fewshot | o3_2025_04_03default__taubench_fewshot | 50 | 10 | 12 | 12 | 16 | 1 | 1 | 1 |
| taubench_airline | 25 | o3_2025_04_03default__taubench_fewshot | o3_mini_2025_01_31high__taubench_fewshot | 50 | 9 | 13 | 11 | 17 | 0.83882 | 1 | 0.95406 |
| taubench_airline | 26 | o3_mini_2025_01_31high__taubench_fewshot | gpt_5minimal__hal_generalist | 50 | 10 | 10 | 9 | 21 | 1 | 1 | 1 |
| taubench_airline | 27 | gpt_5minimal__hal_generalist | deepseek_r1default__taubench_fewshot | 50 | 8 | 11 | 10 | 21 | 1 | 1 | 1 |
| taubench_airline | 28 | deepseek_r1default__taubench_fewshot | deepseek_r1default__taubench_toolcalling | 50 | 12 | 6 | 6 | 26 | 1 | 1 | 1 |
| taubench_airline | 29 | deepseek_r1default__taubench_toolcalling | gpt_4_1_2025_04_14default__taubench_toolcalling | 50 | 10 | 8 | 8 | 24 | 1 | 1 | 1 |
| taubench_airline | 30 | gpt_4_1_2025_04_14default__taubench_toolcalling | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 11 | 7 | 7 | 25 | 1 | 1 | 1 |
| taubench_airline | 31 | o4_mini_2025_04_16low__taubench_toolcalling | deepseek_v3default__taubench_fewshot | 50 | 10 | 8 | 7 | 25 | 1 | 1 | 1 |
| taubench_airline | 32 | deepseek_v3default__taubench_fewshot | claude_opus_4_1high__hal_generalist | 50 | 10 | 7 | 6 | 27 | 1 | 1 | 1 |
| taubench_airline | 33 | claude_opus_4_1high__hal_generalist | gpt_5high__hal_generalist | 50 | 7 | 9 | 8 | 26 | 1 | 1 | 1 |
| taubench_airline | 34 | gpt_5high__hal_generalist | gemini_2_0_flash_001high__taubench_toolcalling | 50 | 6 | 9 | 8 | 27 | 1 | 1 | 1 |
| taubench_airline | 35 | gemini_2_0_flash_001high__taubench_toolcalling | gemini_2_0_flashdefault__hal_generalist | 50 | 2 | 12 | 9 | 27 | 0.663624 | 1 | 0.842744 |
| taubench_airline | 36 | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 5 | 6 | 6 | 33 | 1 | 1 | 1 |
| taubench_airline | 37 | o4_mini_2025_04_16low__hal_generalist | o3_2025_04_16default__hal_generalist | 50 | 4 | 7 | 6 | 33 | 1 | 1 | 1 |
| taubench_airline | 38 | o3_2025_04_16default__hal_generalist | deepseek_v3default__hal_generalist | 50 | 2 | 8 | 7 | 33 | 1 | 1 | 1 |
| taubench_airline | 39 | deepseek_v3default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 2 | 7 | 7 | 34 | 1 | 1 | 1 |
| taubench_airline | 40 | o4_mini_2025_04_16high__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 3 | 6 | 5 | 36 | 1 | 1 | 1 |
| taubench_airline | 41 | gpt_4_1_2025_04_14default__hal_generalist | deepseek_r1default__hal_generalist | 50 | 2 | 6 | 3 | 39 | 0.507812 | 1 | 0.720307 |
| usaco | 1 | gpt_5_2025_08_07default__usaco_episodic_semantic | o4_mini_2025_04_16high__usaco_episodic_semantic | 307 | 165 | 49 | 13 | 80 | 4.81752e-06 | 6.26278e-05 | 9.13322e-06 |
| usaco | 2 | o4_mini_2025_04_16high__usaco_episodic_semantic | claude_opus_4_1default__usaco_episodic_semantic | 307 | 133 | 45 | 25 | 104 | 0.0224629 | 0.0973392 | 0.0283906 |
| usaco | 3 | claude_opus_4_1default__usaco_episodic_semantic | o3_mini_2025_01_31high__usaco_episodic_semantic | 307 | 127 | 31 | 26 | 123 | 0.596642 | 0.861816 | 0.63133 |
| usaco | 4 | o3_mini_2025_01_31high__usaco_episodic_semantic | o3_2025_04_16default__usaco_episodic_semantic | 307 | 114 | 39 | 28 | 126 | 0.221549 | 0.576027 | 0.2489 |
| usaco | 5 | o3_2025_04_16default__usaco_episodic_semantic | gpt_4_1_2025_04_14default__usaco_episodic_semantic | 307 | 107 | 35 | 31 | 134 | 0.712231 | 0.888767 | 0.736511 |
| usaco | 6 | gpt_4_1_2025_04_14default__usaco_episodic_semantic | deepseek_v3default__usaco_episodic_semantic | 307 | 107 | 31 | 13 | 156 | 0.00955988 | 0.0621392 | 0.012608 |
| usaco | 7 | deepseek_v3default__usaco_episodic_semantic | deepseek_r1default__usaco_episodic_semantic | 306 | 93 | 26 | 24 | 163 | 0.887725 | 0.961702 | 0.897588 |
| usaco | 8 | deepseek_r1default__usaco_episodic_semantic | o3_mini_2025_01_31low__usaco_episodic_semantic | 306 | 86 | 31 | 22 | 167 | 0.271679 | 0.588638 | 0.301498 |
| usaco | 9 | o3_mini_2025_01_31low__usaco_episodic_semantic | o4_mini_2025_04_16low__usaco_episodic_semantic | 307 | 84 | 24 | 11 | 188 | 0.0409596 | 0.133119 | 0.0510592 |
| usaco | 10 | o4_mini_2025_04_16low__usaco_episodic_semantic | claude_3_7_sonnet_20250219default__usaco_episodic_semantic | 307 | 66 | 29 | 24 | 188 | 0.583132 | 0.861816 | 0.624294 |
| usaco | 11 | claude_3_7_sonnet_20250219default__usaco_episodic_semantic | gemini_2_0_flashdefault__usaco_episodic_semantic | 307 | 55 | 35 | 28 | 189 | 0.449963 | 0.835645 | 0.487459 |
| usaco | 12 | gemini_2_0_flashdefault__usaco_episodic_semantic | claude_3_7_sonnet_20250219high__usaco_episodic_semantic | 307 | 45 | 38 | 37 | 187 | 1 | 1 | 1 |
| usaco | 13 | claude_3_7_sonnet_20250219high__usaco_episodic_semantic | gpt_4_1_2025_04_14default__hal_generalist | 307 | 35 | 47 | 43 | 182 | 0.752033 | 0.888767 | 0.768933 |


Tango 95% excludes 0 iff uncorrected p ≤ 0.05 on 4769 of 5032 pairs in this variant; excluded pairs (n_shared < 0.9 n_i): 0.


Pairs where they disagree:

| benchmark | a | b | n_shared | n10 | n01 | p | Tango lo | Tango hi | adjacent |
|---|---|---|---|---|---|---|---|---|---|
| assistantbench | claude_3_7_sonnet_20250219default__hal_generalist | claude_opus_4_1high__hal_generalist | 33 | 0 | 5 | 0.0625 | 0.0314 | 0.3092 | False |
| assistantbench | claude_3_7_sonnet_20250219default__hal_generalist | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | claude_3_7_sonnet_20250219high__browser-use | claude_opus_4_1high__hal_generalist | 33 | 0 | 5 | 0.0625 | 0.0314 | 0.3092 | False |
| assistantbench | claude_3_7_sonnet_20250219high__browser-use | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | claude_3_7_sonnet_20250219low__hal_generalist | claude_opus_4_1high__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | claude_opus_4_1default__browser-use | claude_opus_4_1high__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | claude_opus_4_1high__browser-use | claude_opus_4_1high__hal_generalist | 33 | 0 | 5 | 0.0625 | 0.0314 | 0.3092 | False |
| assistantbench | claude_opus_4_1high__browser-use | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | claude_opus_4_1high__hal_generalist | deepseek_r1default__browser-use | 33 | 5 | 0 | 0.0625 | -0.3092 | -0.0314 | False |
| assistantbench | claude_opus_4_1high__hal_generalist | deepseek_r1default__hal_generalist | 33 | 5 | 0 | 0.0625 | -0.3092 | -0.0314 | False |
| assistantbench | claude_opus_4_1high__hal_generalist | deepseek_v3default__browser-use | 33 | 5 | 0 | 0.0625 | -0.3092 | -0.0314 | False |
| assistantbench | claude_opus_4_1high__hal_generalist | gemini_2_0_flashdefault__browser-use | 33 | 5 | 0 | 0.0625 | -0.3092 | -0.0314 | False |
| assistantbench | claude_opus_4_1high__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| assistantbench | claude_opus_4_1high__hal_generalist | gpt_5default__browser-use | 33 | 5 | 0 | 0.0625 | -0.3092 | -0.0314 | False |
| assistantbench | claude_opus_4_1high__hal_generalist | gpt_5minimal__browser-use | 33 | 5 | 0 | 0.0625 | -0.3092 | -0.0314 | False |
| assistantbench | claude_opus_4_1high__hal_generalist | o3_2025_04_16default__hal_generalist | 33 | 5 | 0 | 0.0625 | -0.3092 | -0.0314 | False |
| assistantbench | claude_opus_4_1high__hal_generalist | o4_mini_2025_04_16default__hal_generalist | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| assistantbench | claude_opus_4_1high__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| assistantbench | deepseek_r1default__browser-use | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | deepseek_r1default__hal_generalist | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | deepseek_v3default__browser-use | deepseek_v3default__hal_generalist | 33 | 0 | 4 | 0.125 | 0.0043 | 0.2733 | False |
| assistantbench | deepseek_v3default__hal_generalist | gemini_2_0_flashdefault__browser-use | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| assistantbench | deepseek_v3default__hal_generalist | gpt_5default__browser-use | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| assistantbench | deepseek_v3default__hal_generalist | gpt_5minimal__browser-use | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| assistantbench | deepseek_v3default__hal_generalist | o3_2025_04_16default__hal_generalist | 33 | 4 | 0 | 0.125 | -0.2733 | -0.0043 | False |
| corebench_hard | claude_3_7_sonnet_20250219default__coreagent | o4_mini_2025_04_16low__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_3_7_sonnet_20250219default__hal_generalist | deepseek_chat_v3_0324default__hal_generalist | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_3_7_sonnet_20250219default__hal_generalist | deepseek_r1_0528default__hal_generalist | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_3_7_sonnet_20250219default__hal_generalist | gemini_2_0_flashdefault__coreagent | 45 | 5 | 0 | 0.0625 | -0.2350 | -0.0237 | False |
| corebench_hard | claude_3_7_sonnet_20250219high__coreagent | claude_opus_4_5_20251101high__coreagent | 45 | 4 | 12 | 0.0768127 | 0.0039 | 0.3461 | False |
| corebench_hard | claude_3_7_sonnet_20250219high__coreagent | gpt_oss_120bhigh__coreagent | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_3_7_sonnet_20250219high__hal_generalist | o3_2025_04_16default__hal_generalist | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__coreagent | claude_opus_4_1default__coreagent | 45 | 4 | 12 | 0.0768127 | 0.0039 | 0.3461 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__coreagent | o3_2025_04_16default__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__coreagent | o3_mini_2025_01_31low__coreagent | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__coreagent | o4_mini_2025_04_16low__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | claude_opus_4_1high__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | claude_sonnet_4_5high__coreagent | 45 | 3 | 11 | 0.057373 | 0.0165 | 0.3383 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | gemini_2_0_flashdefault__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | gpt_5medium__hal_generalist | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_3_7_sonnet_20250219low__hal_generalist | gpt_oss_120bhigh__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_3_7_sonnetdefault__hal_generalist | deepseek_v3default__coreagent | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_3_7_sonnetdefault__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_3_7_sonnethigh__hal_generalist | deepseek_chat_v3_1default__coreagent | 45 | 12 | 4 | 0.0768127 | -0.3461 | -0.0039 | False |
| corebench_hard | claude_3_7_sonnethigh__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_haiku_4_5default__coreagent | claude_sonnet_4_5high__hal_generalist | 45 | 4 | 12 | 0.0768127 | 0.0039 | 0.3461 | False |
| corebench_hard | claude_opus_4_1default__claude_code | o3_2025_04_16default__coreagent | 45 | 12 | 4 | 0.0768127 | -0.3461 | -0.0039 | False |
| corebench_hard | claude_opus_4_1default__claude_code | o4_mini_2025_04_16high__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_opus_4_1default__coreagent | claude_opus_4_5_20251101default__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_1default__coreagent | claude_sonnet_4_5default__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_1default__coreagent | gemini_3_pro_previewdefault__hal_generalist | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_opus_4_1default__hal_generalist | deepseek_chat_v3_1default__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_opus_4_1default__hal_generalist | o3_mini_2025_01_31low__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_opus_4_1default__hal_generalist | o4_mini_2025_04_16low__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_1high__hal_generalist | o3_2025_04_16default__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_opus_4_5_20251101default__hal_generalist | deepseek_v3default__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_opus_4_5_20251101high__coreagent | o3_2025_04_16default__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_sonnet_4_20250514default__claude_code | claude_sonnet_4_20250514default__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_sonnet_4_20250514default__claude_code | claude_sonnet_4_5_20250929default__claude_code | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | claude_sonnet_4_20250514default__claude_code | o3_2025_04_16default__coreagent | 45 | 16 | 6 | 0.0524788 | -0.4078 | -0.0189 | False |
| corebench_hard | claude_sonnet_4_20250514high__coreagent | deepseek_chat_v3_1default__coreagent | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_sonnet_4_20250514high__coreagent | o3_mini_2025_01_31low__coreagent | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | claude_sonnet_4_5_20250929default__claude_code | claude_sonnet_4_5high__coreagent | 45 | 12 | 4 | 0.0768127 | -0.3461 | -0.0039 | False |
| corebench_hard | claude_sonnet_4_5default__coreagent | o3_mini_2025_01_31low__coreagent | 45 | 12 | 4 | 0.0768127 | -0.3461 | -0.0039 | False |
| corebench_hard | claude_sonnet_4_5default__hal_generalist | deepseek_v3default__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | claude_sonnet_4_5default__hal_generalist | o3_2025_04_16default__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_sonnet_4_5default__hal_generalist | o3_mini_2025_01_31medium__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_sonnet_4_5default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | claude_sonnet_4_5high__coreagent | o3_2025_04_16default__coreagent | 45 | 14 | 5 | 0.0635681 | -0.3774 | -0.0108 | False |
| corebench_hard | claude_sonnet_4_5high__coreagent | o4_mini_2025_04_16high__coreagent | 45 | 11 | 3 | 0.057373 | -0.3383 | -0.0165 | False |
| corebench_hard | deepseek_chat_v3_0324default__hal_generalist | o3_2025_04_16medium__hal_generalist | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_chat_v3_0324default__hal_generalist | o4_mini_2025_04_16high__coreagent | 45 | 3 | 11 | 0.057373 | 0.0165 | 0.3383 | False |
| corebench_hard | deepseek_chat_v3_1default__coreagent | deepseek_r1default__coreagent | 45 | 9 | 2 | 0.0654297 | -0.3054 | -0.0129 | False |
| corebench_hard | deepseek_chat_v3_1default__coreagent | gemini_3_pro_previewdefault__coreagent | 45 | 5 | 14 | 0.0635681 | 0.0108 | 0.3774 | False |
| corebench_hard | deepseek_r1_0528default__hal_generalist | gemini_2_5_pro_preview_03_25default__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_r1default__coreagent | o3_2025_04_16default__hal_generalist | 45 | 0 | 5 | 0.0625 | 0.0237 | 0.2350 | False |
| corebench_hard | deepseek_r1default__coreagent | o3_mini_2025_01_31medium__coreagent | 45 | 0 | 5 | 0.0625 | 0.0237 | 0.2350 | False |
| corebench_hard | deepseek_r1default__hal_generalist | gemini_2_0_flashdefault__coreagent | 45 | 0 | 4 | 0.125 | 0.0032 | 0.2073 | False |
| corebench_hard | deepseek_r1default__hal_generalist | o3_2025_04_16default__hal_generalist | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_r1default__hal_generalist | o3_mini_2025_01_31medium__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_r1default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_v3default__coreagent | gemini_2_5_pro_preview_03_25default__hal_generalist | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | deepseek_v3default__hal_generalist | gemini_2_5_pro_preview_03_25default__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_v3default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | deepseek_v3default__hal_generalist | o3_2025_04_16default__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | gemini_2_0_flashdefault__coreagent | o4_mini_2025_04_16high__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | gemini_2_5_pro_preview_03_25default__coreagent | gpt_oss_120bhigh__hal_generalist | 45 | 7 | 1 | 0.0703125 | -0.2711 | -0.0128 | False |
| corebench_hard | gemini_2_5_pro_preview_03_25default__hal_generalist | o4_mini_2025_04_16low__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | gemini_3_pro_previewdefault__coreagent | o4_mini_2025_04_16low__coreagent | 45 | 16 | 6 | 0.0524788 | -0.4078 | -0.0189 | False |
| corebench_hard | gemini_3_pro_previewdefault__hal_generalist | o4_mini_2025_04_16low__coreagent | 45 | 12 | 4 | 0.0768127 | -0.3461 | -0.0039 | False |
| corebench_hard | gpt_oss_120bdefault__coreagent | o4_mini_2025_04_16high__coreagent | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| corebench_hard | gpt_oss_120bdefault__hal_generalist | o3_2025_04_16medium__hal_generalist | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | gpt_oss_120bhigh__coreagent | o3_2025_04_16default__coreagent | 45 | 1 | 7 | 0.0703125 | 0.0128 | 0.2711 | False |
| corebench_hard | o3_mini_2025_01_31low__coreagent | o4_mini_2025_04_16high__hal_generalist | 45 | 2 | 9 | 0.0654297 | 0.0129 | 0.3054 | False |
| gaia | claude_3_7_sonnet_20250219default__hf_open_deep_research | deepseek_v3default__hf_open_deep_research | 165 | 31 | 17 | 0.0594634 | -0.1677 | -0.0026 | False |
| gaia | claude_3_7_sonnet_20250219high__hf_open_deep_research | o3_mini_2025_01_31high__hal_generalist | 165 | 29 | 47 | 0.0504524 | 0.0056 | 0.2104 | False |
| gaia | claude_opus_4_1default__hal_generalist | o4_mini_2025_04_16high__hf_open_deep_research | 165 | 32 | 18 | 0.0649086 | -0.1692 | -0.0009 | False |
| gaia | claude_opus_4_1high__hal_generalist | gpt_5_2025_08_07default__hal_generalist | 165 | 35 | 20 | 0.0580641 | -0.1788 | -0.0029 | False |
| gaia | claude_opus_4_20250514high__hal_generalist | o4_mini_2025_04_16high__hf_open_deep_research | 165 | 36 | 21 | 0.0627367 | -0.1802 | -0.0013 | False |
| gaia | claude_sonnet_4_5default__hf_open_deep_research | deepseek_chat_v3_0324default__hal_generalist | 165 | 30 | 16 | 0.054076 | -0.1662 | -0.0044 | False |
| gaia | claude_sonnet_4_5high__hal_generalist | gpt_5_2025_08_07default__hf_open_deep_research | 164 | 32 | 18 | 0.0649086 | -0.1702 | -0.0009 | False |
| gaia | claude_sonnet_4_5high__hf_open_deep_research | deepseek_chat_v3_0324default__hal_generalist | 165 | 30 | 16 | 0.054076 | -0.1662 | -0.0044 | False |
| gaia | deepseek_chat_v3_0324default__hal_generalist | deepseek_r1default__hal_generalist | 165 | 14 | 27 | 0.0595839 | 0.0028 | 0.1563 | False |
| gaia | deepseek_chat_v3_0324default__hal_generalist | deepseek_v3default__hf_open_deep_research | 165 | 8 | 18 | 0.0755187 | 0.0000 | 0.1250 | False |
| gaia | deepseek_r1default__hf_open_deep_research | o3_2025_04_16default__hf_open_deep_research | 165 | 14 | 27 | 0.0595839 | 0.0028 | 0.1563 | False |
| gaia | deepseek_r1default__hf_open_deep_research | o3_mini_2025_01_31low__hal_generalist | 165 | 20 | 35 | 0.0580641 | 0.0029 | 0.1788 | False |
| gaia | deepseek_v3default__hal_generalist | deepseek_v3default__hf_open_deep_research | 165 | 26 | 13 | 0.0532519 | -0.1546 | -0.0048 | False |
| onlinemind2web | claude_sonnet_4_20250514default__seeact | gpt_5_2025_08_07medium__seeact | 300 | 27 | 44 | 0.0568147 | 0.0017 | 0.1125 | False |
| onlinemind2web | claude_sonnet_4_20250514high__seeact | gpt_4_1_2025_04_14default__seeact | 300 | 54 | 35 | 0.0557783 | -0.1252 | -0.0017 | False |
| onlinemind2web | deepseek_r1default__browser-use | o4_mini_2025_04_16high__seeact | 300 | 40 | 60 | 0.0568879 | 0.0014 | 0.1319 | False |
| onlinemind2web | gemini_2_0_flashdefault__seeact | o4_mini_2025_04_16high__seeact | 300 | 24 | 40 | 0.0599412 | 0.0011 | 0.1066 | False |
| onlinemind2web | gpt_4_1_2025_04_14default__browser-use | gpt_4_1_2025_04_14default__seeact | 300 | 51 | 33 | 0.0629723 | -0.1202 | -0.0001 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | claude_opus_4_1default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | claude_opus_4_1high__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | gpt_5default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | o3_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219default__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | claude_opus_4_1default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | claude_opus_4_1high__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | gpt_5default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | o3_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | claude_haiku_4_5default__tool_calling_agent | o4_mini_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | claude_sonnet_4_5high__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | deepseek_r1default__hal_generalist | 65 | 5 | 0 | 0.0625 | -0.1678 | -0.0168 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | deepseek_r1default__scicode_zero_shot_agent_ | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | deepseek_r1default__tool_calling_agent | 65 | 5 | 0 | 0.0625 | -0.1678 | -0.0168 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | deepseek_v3default__hal_generalist | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | deepseek_v3default__tool_calling_agent | 65 | 5 | 0 | 0.0625 | -0.1678 | -0.0168 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | gemini_2_0_flashdefault__hal_generalist | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | gemini_2_0_flashdefault__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | gpt_4_1_2025_04_14default__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1default__tool_calling_agent | o4_mini_2025_04_16high__hal_generalist | 64 | 4 | 0 | 0.125 | -0.1500 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | deepseek_r1default__hal_generalist | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | deepseek_r1default__scicode_zero_shot_agent_ | 64 | 4 | 0 | 0.125 | -0.1500 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | deepseek_r1default__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | deepseek_v3default__hal_generalist | 64 | 4 | 0 | 0.125 | -0.1500 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | deepseek_v3default__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | claude_opus_4_1high__tool_calling_agent | gemini_2_0_flashdefault__hal_generalist | 64 | 4 | 0 | 0.125 | -0.1500 | -0.0023 | False |
| scicode | claude_sonnet_4_5_20250929default__tool_calling_agent | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | claude_sonnet_4_5high__tool_calling_agent | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | claude_sonnet_4_5high__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | deepseek_r1default__hal_generalist | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__hal_generalist | gpt_5default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__hal_generalist | o3_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__hal_generalist | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__hal_generalist | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | gpt_5default__tool_calling_agent | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | o3_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 63 | 0 | 4 | 0.125 | 0.0024 | 0.1522 | False |
| scicode | deepseek_r1default__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__tool_calling_agent | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__tool_calling_agent | gpt_5default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__tool_calling_agent | o3_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__tool_calling_agent | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_r1default__tool_calling_agent | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_r1default__tool_calling_agent | o4_mini_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__hal_generalist | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__hal_generalist | gpt_5default__tool_calling_agent | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__hal_generalist | o3_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__hal_generalist | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__hal_generalist | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 63 | 0 | 4 | 0.125 | 0.0024 | 0.1522 | False |
| scicode | deepseek_v3default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__scicode_zero_shot_agent_ | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__tool_calling_agent | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__tool_calling_agent | gpt_5default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__tool_calling_agent | o3_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__tool_calling_agent | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | deepseek_v3default__tool_calling_agent | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | deepseek_v3default__tool_calling_agent | o4_mini_2025_04_16low__hal_generalist | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | gpt_5default__tool_calling_agent | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | o3_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 63 | 0 | 4 | 0.125 | 0.0024 | 0.1522 | False |
| scicode | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 64 | 0 | 4 | 0.125 | 0.0023 | 0.1500 | False |
| scicode | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | gemini_2_0_flashdefault__tool_calling_agent | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | gemini_2_0_flashdefault__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | gpt_4_1_2025_04_14default__tool_calling_agent | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | gpt_4_1_2025_04_14default__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 5 | 0.0625 | 0.0168 | 0.1678 | False |
| scicode | o3_2025_04_16default__hal_generalist | o3_2025_04_16default__tool_calling_agent | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | o3_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16default__tool_calling_agent | 65 | 4 | 0 | 0.125 | -0.1478 | -0.0023 | False |
| scicode | o3_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16high__hal_generalist | 64 | 5 | 0 | 0.0625 | -0.1702 | -0.0171 | False |
| scicode | o4_mini_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 0 | 4 | 0.125 | 0.0023 | 0.1478 | False |
| scicode | o4_mini_2025_04_16high__hal_generalist | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 64 | 0 | 5 | 0.0625 | 0.0171 | 0.1702 | False |
| scienceagentbench | claude_3_7_sonnet_20250219default__hal_generalist | claude_haiku_4_5_20251001default__sab_selfdebug | 102 | 4 | 12 | 0.0768127 | 0.0017 | 0.1625 | False |
| scienceagentbench | claude_3_7_sonnet_20250219default__sab_selfdebug | gemini_2_0_flashdefault__sab_selfdebug | 102 | 16 | 6 | 0.0524788 | -0.1921 | -0.0085 | False |
| scienceagentbench | claude_3_7_sonnet_20250219high__hal_generalist | o4_mini_2025_04_16high__sab_selfdebug | 102 | 6 | 16 | 0.0524788 | 0.0085 | 0.1921 | False |
| scienceagentbench | claude_3_7_sonnet_20250219high__sab_selfdebug | o4_mini_2025_04_16high__hal_generalist | 102 | 14 | 5 | 0.0635681 | -0.1775 | -0.0049 | False |
| scienceagentbench | claude_3_7_sonnet_20250219low__sab_selfdebug | deepseek_v3default__sab_selfdebug | 102 | 17 | 7 | 0.0639147 | -0.1953 | -0.0042 | False |
| scienceagentbench | claude_haiku_4_5_20251001default__sab_selfdebug | o3_2025_04_16default__hal_generalist | 102 | 15 | 6 | 0.0783539 | -0.1808 | -0.0002 | False |
| scienceagentbench | claude_haiku_4_5_20251001high__sab_selfdebug | o3_2025_04_16medium__sab_selfdebug | 102 | 6 | 16 | 0.0524788 | 0.0085 | 0.1921 | False |
| scienceagentbench | claude_sonnet_4_5_20250929default__sab_selfdebug | o4_mini_2025_04_16low__hal_generalist | 102 | 17 | 7 | 0.0639147 | -0.1953 | -0.0042 | False |
| scienceagentbench | deepseek_r1default__sab_selfdebug | o3_2025_04_16medium__sab_selfdebug | 102 | 8 | 18 | 0.0755187 | 0.0001 | 0.1984 | False |
| scienceagentbench | deepseek_v3default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 102 | 1 | 7 | 0.0703125 | 0.0058 | 0.1268 | True |
| scienceagentbench | gemini_2_5_pro_preview_03_25default__sab_selfdebug | gpt_5_2025_08_07medium__sab_selfdebug | 102 | 10 | 22 | 0.0501025 | 0.0094 | 0.2261 | False |
| scienceagentbench | o3_2025_04_16default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 102 | 7 | 17 | 0.0639147 | 0.0042 | 0.1953 | False |
| swebench_verified_mini | claude_3_7_sonnet_20250219high__hal_generalist | claude_opus_4_1_20250805default__hal_generalist | 50 | 2 | 9 | 0.0654297 | 0.0117 | 0.2779 | False |
| swebench_verified_mini | claude_haiku_4_5default__hal_generalist | deepseek_v3default__hal_generalist | 50 | 9 | 2 | 0.0654297 | -0.2779 | -0.0117 | False |
| swebench_verified_mini | deepseek_v3default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 4 | 0 | 0.125 | -0.1884 | -0.0029 | False |
| swebench_verified_mini | deepseek_v3default__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 5 | 0 | 0.0625 | -0.2136 | -0.0215 | False |
| swebench_verified_mini | deepseek_v3default__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 5 | 0 | 0.0625 | -0.2136 | -0.0215 | False |
| swebench_verified_mini | deepseek_v3default__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 5 | 0 | 0.0625 | -0.2136 | -0.0215 | False |
| swebench_verified_mini | gemini_2_0_flashdefault__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 1 | 7 | 0.0703125 | 0.0116 | 0.2466 | False |
| swebench_verified_mini | gpt_5_2025_08_07medium__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 7 | 1 | 0.0703125 | -0.2466 | -0.0116 | False |
| taubench_airline | claude_3_7_sonnet_20250219default__hal_generalist | deepseek_r1default__taubench_fewshot | 50 | 18 | 8 | 0.0755187 | -0.3837 | -0.0001 | False |
| taubench_airline | claude_3_7_sonnet_20250219default__hal_generalist | deepseek_r1default__taubench_toolcalling | 50 | 18 | 8 | 0.0755187 | -0.3837 | -0.0001 | False |
| taubench_airline | claude_3_7_sonnet_20250219default__hal_generalist | gpt_4_1_2025_04_14default__taubench_toolcalling | 50 | 16 | 6 | 0.0524788 | -0.3713 | -0.0170 | False |
| taubench_airline | claude_3_7_sonnet_20250219default__hal_generalist | gpt_5minimal__hal_generalist | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_3_7_sonnet_20250219high__hal_generalist | claude_opus_4_1high__taubench_fewshot | 50 | 5 | 14 | 0.0635681 | 0.0098 | 0.3435 | False |
| taubench_airline | claude_3_7_sonnethigh__taubench_toolcalling | claude_opus_4_1high__hal_generalist | 50 | 17 | 7 | 0.0639147 | -0.3776 | -0.0083 | False |
| taubench_airline | claude_3_7_sonnethigh__taubench_toolcalling | deepseek_r1default__taubench_toolcalling | 50 | 12 | 4 | 0.0768127 | -0.3150 | -0.0035 | False |
| taubench_airline | claude_3_7_sonnethigh__taubench_toolcalling | deepseek_v3default__taubench_fewshot | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_3_7_sonnethigh__taubench_toolcalling | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 11 | 3 | 0.057373 | -0.3079 | -0.0149 | False |
| taubench_airline | claude_opus_4_1default__hal_generalist | deepseek_r1default__taubench_fewshot | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_opus_4_1default__hal_generalist | deepseek_r1default__taubench_toolcalling | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_opus_4_1default__hal_generalist | deepseek_v3default__taubench_fewshot | 50 | 17 | 7 | 0.0639147 | -0.3776 | -0.0083 | False |
| taubench_airline | claude_opus_4_1default__hal_generalist | gpt_4_1_2025_04_14default__taubench_toolcalling | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_opus_4_1default__taubench_fewshot | deepseek_r1default__taubench_fewshot | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_opus_4_1default__taubench_toolcalling | claude_opus_4_1high__hal_generalist | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | claude_opus_4_1default__taubench_toolcalling | claude_opus_4_20250514high__taubench_fewshot | 50 | 3 | 11 | 0.057373 | 0.0149 | 0.3079 | False |
| taubench_airline | claude_opus_4_1default__taubench_toolcalling | deepseek_v3default__taubench_fewshot | 50 | 12 | 4 | 0.0768127 | -0.3150 | -0.0035 | False |
| taubench_airline | claude_opus_4_1high__hal_generalist | gpt_5high__taubench_fewshot | 50 | 7 | 17 | 0.0639147 | 0.0083 | 0.3776 | False |
| taubench_airline | claude_opus_4_1high__taubench_fewshot | claude_opus_4_20250514high__hal_generalist | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | claude_opus_4_1high__taubench_fewshot | gemini_2_0_flashdefault__taubench_fewshot | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | claude_opus_4_20250514default__hal_generalist | o4_mini_2025_04_16high__taubench_fewshot | 50 | 4 | 12 | 0.0768127 | 0.0035 | 0.3150 | False |
| taubench_airline | claude_opus_4_20250514default__taubench_fewshot | deepseek_r1default__taubench_fewshot | 50 | 16 | 6 | 0.0524788 | -0.3713 | -0.0170 | False |
| taubench_airline | claude_opus_4_20250514high__taubench_fewshot | o4_mini_2025_04_16low__taubench_fewshot | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | deepseek_chatdefault__taubench_toolcalling | gpt_5high__hal_generalist | 49 | 11 | 3 | 0.057373 | -0.3135 | -0.0152 | False |
| taubench_airline | deepseek_v3default__hal_generalist | deepseek_v3default__taubench_fewshot | 50 | 4 | 12 | 0.0768127 | 0.0035 | 0.3150 | False |
| taubench_airline | deepseek_v3default__hal_generalist | gpt_4_1_2025_04_14default__taubench_toolcalling | 50 | 5 | 14 | 0.0635681 | 0.0098 | 0.3435 | False |
| taubench_airline | deepseek_v3default__taubench_fewshot | gpt_4_1_2025_04_14default__hal_generalist | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | deepseek_v3default__taubench_fewshot | gpt_5high__taubench_fewshot | 50 | 5 | 14 | 0.0635681 | 0.0098 | 0.3435 | False |
| taubench_airline | gemini_2_0_flash_001high__taubench_toolcalling | gemini_2_0_flashdefault__taubench_fewshot | 50 | 4 | 12 | 0.0768127 | 0.0035 | 0.3150 | False |
| taubench_airline | gemini_2_0_flash_001high__taubench_toolcalling | gpt_5_2025_08_07medium__taubench_toolcalling | 50 | 7 | 17 | 0.0639147 | 0.0083 | 0.3776 | False |
| taubench_airline | gemini_2_0_flashdefault__hal_generalist | o3_mini_2025_01_31high__taubench_fewshot | 50 | 6 | 15 | 0.0783539 | 0.0004 | 0.3501 | False |
| taubench_airline | gpt_4_1_2025_04_14default__taubench_fewshot | gpt_5minimal__hal_generalist | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | gpt_4_1_2025_04_14default__taubench_fewshot | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 16 | 6 | 0.0524788 | -0.3713 | -0.0170 | False |
| taubench_airline | gpt_4_1_2025_04_14default__taubench_toolcalling | o4_mini_2025_04_16high__hal_generalist | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | gpt_5_2025_08_07medium__taubench_toolcalling | gpt_5high__hal_generalist | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | gpt_5high__hal_generalist | gpt_5minimal__taubench_fewshot | 50 | 6 | 16 | 0.0524788 | 0.0170 | 0.3713 | False |
| taubench_airline | gpt_5high__taubench_fewshot | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 12 | 4 | 0.0768127 | -0.3150 | -0.0035 | False |
| taubench_airline | gpt_5minimal__hal_generalist | o3_2025_04_16default__hal_generalist | 50 | 15 | 6 | 0.0783539 | -0.3501 | -0.0004 | False |
| taubench_airline | o3_2025_04_16default__hal_generalist | o3_mini_2025_01_31high__taubench_fewshot | 50 | 8 | 18 | 0.0755187 | 0.0001 | 0.3837 | False |
| taubench_airline | o3_2025_04_16medium__taubench_toolcalling | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | o3_mini_2025_01_31high__taubench_fewshot | o4_mini_2025_04_16low__hal_generalist | 50 | 14 | 5 | 0.0635681 | -0.3435 | -0.0098 | False |
| taubench_airline | o4_mini_2025_04_16high__hal_generalist | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 5 | 14 | 0.0635681 | 0.0098 | 0.3435 | False |
| usaco | gpt_4_1_2025_04_14default__hal_generalist | o4_mini_2025_04_16low__usaco_episodic_semantic | 307 | 28 | 45 | 0.06037 | 0.0008 | 0.1106 | False |
| usaco | gpt_4_1_2025_04_14default__usaco_episodic_semantic | o3_mini_2025_01_31high__usaco_episodic_semantic | 307 | 19 | 34 | 0.0534388 | 0.0025 | 0.0968 | False |


Excluding USACO: 0 of 265 adjacent pairs BH-adjacent, 0 uncorrected. Twin pairs: 36 of 278; 0 separate uncorrected.


Separable adjacent pairs with the execution-noise SE (§0):

| benchmark | r | upper | lower | n_shared | |n10 − n01| | |Δ| | p | q adjacent | exec SE | r used | source | systems |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| usaco | 1 | gpt_5_2025_08_07default__usaco_episodic_semantic | o4_mini_2025_04_16high__usaco_episodic_semantic | 307 | 36 | 0.117264 | 4.81752e-06 | 6.26278e-05 | 0.023967 | 0.097720 | usaco | 1 |
| usaco | 2 | o4_mini_2025_04_16high__usaco_episodic_semantic | claude_opus_4_1default__usaco_episodic_semantic | 307 | 20 | 0.065147 | 0.0224629 | 0.0973392 | 0.023967 | 0.097720 | usaco | 1 |
| usaco | 6 | gpt_4_1_2025_04_14default__usaco_episodic_semantic | deepseek_v3default__usaco_episodic_semantic | 307 | 18 | 0.058632 | 0.00955988 | 0.0621392 | 0.023967 | 0.097720 | usaco | 1 |
| usaco | 9 | o3_mini_2025_01_31low__usaco_episodic_semantic | o4_mini_2025_04_16low__usaco_episodic_semantic | 307 | 13 | 0.042345 | 0.0409596 | 0.133119 | 0.023967 | 0.097720 | usaco | 1 |


## 2c. Q1 (harbor)

Rank the collapsed systems per benchmark (§0), form the K−1 adjacent pairs, compute each pair's 2×2 on shared tasks and its exact McNemar p. Family A = these K−1 p-values (BH); family B = all K(K−1)/2 pairs' p-values (BH). Counts below are adjacent pairs with p ≤ 0.05, with BH-A adjusted < 0.05, and with BH-B adjusted < 0.05. Horizon d*(r) = smallest d ≥ 1 with pair (r, r+d) BH-B separable; median over ranks r ≤ K//2 with censored ranks as +∞.


| benchmark | K | adjacent | p ≤ 0.05 | BH adjacent | BH all pairs | all pairs separable | median d* | censored |
|---|---|---|---|---|---|---|---|---|
| harbor | 18 | 17 | 0 | 0 | 0 | 35 | 13.0 | 4/9 |


Pooled: BH-adjacent 0 / 17 = 0.000000; uncorrected 0 / 17 = 0.000000; outcome Q1-A (Q1-A iff BH-adjacent share < 0.10 and uncorrected share < 0.20; Q1-B iff 0.10 ≤ BH share ≤ 0.50; Q1-C above).

Every adjacent pair with its 2×2 and p (upper = better-ranked system):


| benchmark | r | upper | lower | n_shared | n11 | n_upper_only | n_lower_only | n00 | p | q adjacent | q all pairs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| harbor | 1 | GPT-5.5__codex | GPT-5.5__terminus-2 | 82 | 13 | 10 | 6 | 53 | 0.454498 | 1 | 0.781329 |
| harbor | 2 | GPT-5.5__terminus-2 | Opus 4.8__claude-code | 82 | 6 | 13 | 12 | 51 | 1 | 1 | 1 |
| harbor | 3 | Opus 4.8__claude-code | Opus 4.8__terminus-2 | 82 | 8 | 10 | 10 | 54 | 1 | 1 | 1 |
| harbor | 4 | Opus 4.8__terminus-2 | Gemini 3.1__gemini-cli | 82 | 4 | 14 | 10 | 54 | 0.541256 | 1 | 0.871707 |
| harbor | 5 | Gemini 3.1__gemini-cli | GLM 5.2__claude-code | 82 | 2 | 12 | 9 | 59 | 0.663624 | 1 | 0.971191 |
| harbor | 6 | GLM 5.2__claude-code | Gemini 3.1__terminus-2 | 82 | 2 | 9 | 7 | 64 | 0.803619 | 1 | 0.98363 |
| harbor | 7 | Gemini 3.1__terminus-2 | Kimi K2.6__claude-code | 82 | 2 | 7 | 6 | 67 | 1 | 1 | 1 |
| harbor | 8 | Kimi K2.6__claude-code | GLM 5.2__terminus-2 | 82 | 1 | 7 | 6 | 68 | 1 | 1 | 1 |
| harbor | 9 | GLM 5.2__terminus-2 | Kimi K2.6__terminus-2 | 82 | 1 | 6 | 6 | 69 | 1 | 1 | 1 |
| harbor | 10 | Kimi K2.6__terminus-2 | MiniMax M3__claude-code | 82 | 0 | 7 | 7 | 68 | 1 | 1 | 1 |
| harbor | 11 | MiniMax M3__claude-code | DeepSeek V4__terminus-2 | 82 | 0 | 7 | 6 | 69 | 1 | 1 | 1 |
| harbor | 12 | DeepSeek V4__terminus-2 | MiMo V2.5__claude-code | 82 | 1 | 5 | 4 | 72 | 1 | 1 | 1 |
| harbor | 13 | MiMo V2.5__claude-code | MiMo V2.5__terminus-2 | 82 | 1 | 4 | 4 | 73 | 1 | 1 | 1 |
| harbor | 14 | MiMo V2.5__terminus-2 | MiniMax M3__terminus-2 | 82 | 0 | 5 | 5 | 72 | 1 | 1 | 1 |
| harbor | 15 | MiniMax M3__terminus-2 | Qwen3.7__claude-code | 82 | 0 | 5 | 5 | 72 | 1 | 1 | 1 |
| harbor | 16 | Qwen3.7__claude-code | Qwen3.7__terminus-2 | 82 | 2 | 3 | 3 | 74 | 1 | 1 | 1 |
| harbor | 17 | Qwen3.7__terminus-2 | DeepSeek V4__claude-code | 82 | 1 | 4 | 2 | 75 | 0.6875 | 1 | 0.971191 |


Tango 95% excludes 0 iff uncorrected p ≤ 0.05 on 150 of 153 pairs in this variant; excluded pairs (n_shared < 0.9 n_i): 0.


Pairs where they disagree:

| benchmark | a | b | n_shared | n10 | n01 | p | Tango lo | Tango hi | adjacent |
|---|---|---|---|---|---|---|---|---|---|
| harbor | DeepSeek V4__claude-code | Gemini 3.1__terminus-2 | 82 | 1 | 7 | 0.0703125 | 0.0072 | 0.1560 | False |
| harbor | GPT-5.5__terminus-2 | Gemini 3.1__terminus-2 | 82 | 17 | 7 | 0.0639147 | -0.2398 | -0.0052 | False |
| harbor | Gemini 3.1__gemini-cli | MiniMax M3__terminus-2 | 82 | 14 | 5 | 0.0635681 | -0.2181 | -0.0061 | False |


Excluding USACO: 0 of 17 adjacent pairs BH-adjacent, 0 uncorrected. Twin pairs: 4 of 17; 0 separate uncorrected.


Separable adjacent pairs with the execution-noise SE (§0):

| benchmark | r | upper | lower | n_shared | |n10 − n01| | |Δ| | p | q adjacent | exec SE | r used | source | systems |
|---|---|---|---|---|---|---|---|---|---|---|---|---|


## 3a. Q2 (primary)

ψ of an adjacent pair = (n10 + n01)/n_shared; median over the K−1 adjacent pairs. Paired MDE per §0 at n = n_i and ψ = median (also at min and max ψ). Floor = 6/n_i. Unpaired MDE per §0 at p = 0.50 and at the median system pass rate. Gap = upper rate − lower rate from the ranking table. Shares count adjacent gaps strictly below each limit.


| benchmark | n_i | ψ min | ψ median | ψ max | paired MDE @median ψ | @min ψ | @max ψ | floor | unpaired @0.50 | median rate | unpaired @median rate | gaps < paired | gaps < floor | gaps < unpaired | adjacent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| assistantbench | 33 | 0.000000 | 0.060606 | 0.151515 | none | none | none | 0.181818 | 0.320822 | 0.030303 | 0.243135 | n/a | 29 | 29 | 29 |
| corebench_hard | 45 | 0.066667 | 0.222222 | 0.444444 | 0.194983 | none | 0.282075 | 0.133333 | 0.279818 | 0.255556 | 0.285361 | 55 | 54 | 55 | 55 |
| gaia | 165 | 0.169697 | 0.321212 | 0.484848 | 0.126636 | 0.092906 | 0.155950 | 0.036364 | 0.151889 | 0.474187 | 0.152882 | 33 | 28 | 33 | 33 |
| onlinemind2web | 300 | 0.143333 | 0.260000 | 0.353333 | 0.084742 | 0.062945 | 0.098508 | 0.020000 | 0.113413 | 0.320000 | 0.110541 | 22 | 20 | 22 | 22 |
| scicode | 65 | 0.000000 | 0.031010 | 0.093750 | none | none | none | 0.092308 | 0.236581 | 0.030769 | 0.149664 | n/a | 36 | 36 | 36 |
| scienceagentbench | 102 | 0.078431 | 0.220588 | 0.303922 | 0.133547 | 0.077369 | 0.158005 | 0.058824 | 0.191413 | 0.235294 | 0.182939 | 24 | 23 | 24 | 24 |
| swebench_verified_mini | 50 | 0.000000 | 0.200000 | 0.340426 | 0.175728 | none | 0.233341 | 0.120000 | 0.266830 | 0.255102 | 0.270104 | 25 | 25 | 25 | 25 |
| taubench_airline | 50 | 0.160000 | 0.320000 | 0.520000 | 0.226141 | 0.156611 | 0.293298 | 0.120000 | 0.266830 | 0.440000 | 0.273583 | 41 | 41 | 41 | 41 |
| usaco | 307 | 0.114007 | 0.192182 | 0.293160 | 0.071917 | 0.055835 | 0.088825 | 0.019544 | 0.112134 | 0.386616 | 0.112101 | 11 | 6 | 12 | 13 |


## 3b. Q2 (latest)

ψ of an adjacent pair = (n10 + n01)/n_shared; median over the K−1 adjacent pairs. Paired MDE per §0 at n = n_i and ψ = median (also at min and max ψ). Floor = 6/n_i. Unpaired MDE per §0 at p = 0.50 and at the median system pass rate. Gap = upper rate − lower rate from the ranking table. Shares count adjacent gaps strictly below each limit.


| benchmark | n_i | ψ min | ψ median | ψ max | paired MDE @median ψ | @min ψ | @max ψ | floor | unpaired @0.50 | median rate | unpaired @median rate | gaps < paired | gaps < floor | gaps < unpaired | adjacent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| assistantbench | 33 | 0.000000 | 0.060606 | 0.151515 | none | none | none | 0.181818 | 0.320822 | 0.030303 | 0.243135 | n/a | 29 | 29 | 29 |
| corebench_hard | 45 | 0.044444 | 0.222222 | 0.444444 | 0.194983 | none | 0.282075 | 0.133333 | 0.279818 | 0.266667 | 0.286702 | 55 | 55 | 55 | 55 |
| gaia | 165 | 0.157576 | 0.321212 | 0.484848 | 0.126636 | 0.089376 | 0.155950 | 0.036364 | 0.151889 | 0.474187 | 0.152882 | 33 | 29 | 33 | 33 |
| onlinemind2web | 300 | 0.143333 | 0.260000 | 0.353333 | 0.084742 | 0.062945 | 0.098508 | 0.020000 | 0.113413 | 0.320000 | 0.110541 | 22 | 20 | 22 | 22 |
| scicode | 65 | 0.000000 | 0.031010 | 0.093750 | none | none | none | 0.092308 | 0.236581 | 0.030769 | 0.149664 | n/a | 36 | 36 | 36 |
| scienceagentbench | 102 | 0.078431 | 0.220588 | 0.303922 | 0.133547 | 0.077369 | 0.158005 | 0.058824 | 0.191413 | 0.235294 | 0.182939 | 24 | 23 | 24 | 24 |
| swebench_verified_mini | 50 | 0.000000 | 0.180000 | 0.340426 | 0.166197 | none | 0.233341 | 0.120000 | 0.266830 | 0.255102 | 0.270104 | 25 | 25 | 25 | 25 |
| taubench_airline | 50 | 0.160000 | 0.320000 | 0.520000 | 0.226141 | 0.156611 | 0.293298 | 0.120000 | 0.266830 | 0.440000 | 0.273583 | 41 | 41 | 41 | 41 |
| usaco | 307 | 0.114007 | 0.201954 | 0.293160 | 0.073710 | 0.055835 | 0.088825 | 0.019544 | 0.112134 | 0.386616 | 0.112101 | 12 | 6 | 12 | 13 |


## 3c. Q2 (harbor)

ψ of an adjacent pair = (n10 + n01)/n_shared; median over the K−1 adjacent pairs. Paired MDE per §0 at n = n_i and ψ = median (also at min and max ψ). Floor = 6/n_i. Unpaired MDE per §0 at p = 0.50 and at the median system pass rate. Gap = upper rate − lower rate from the ranking table. Shares count adjacent gaps strictly below each limit.


| benchmark | n_i | ψ min | ψ median | ψ max | paired MDE @median ψ | @min ψ | @max ψ | floor | unpaired @0.50 | median rate | unpaired @median rate | gaps < paired | gaps < floor | gaps < unpaired | adjacent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| harbor | 82 | 0.073171 | 0.158537 | 0.304878 | 0.124182 | none | 0.175712 | 0.073171 | 0.212249 | 0.085366 | 0.161718 | 17 | 17 | 17 | 17 |


## 4. Q3 (primary)

### Q3a swaps

Every pair of systems with the same `model` and different `scaffold`, 2×2 on shared tasks, a = scaffold sorting first. Flip rate = (n10 + n01)/n with Wilson 95%; Δ = (n01 − n10)/n; p exact McNemar; BH over all swaps in the benchmark. Rule (a): BH q ≥ 0.05; (b): Wilson lower bound of the flip rate > 0.10; (c): that lower bound > the rerun Wilson upper bound (benchmark's own in §1 where it exists, else pooled).


| benchmark | model | a | b | n | n11 | n10 | n01 | n00 | flip | flip lo | flip hi | Δ | p | q | a | b | c | baseline hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| assistantbench | claude_3_7_sonnet_20250219default | browser-use | hal_generalist | 33 | 0 | 1 | 0 | 32 | 0.0303 | 0.0054 | 0.1532 | -0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_3_7_sonnet_20250219high | browser-use | hal_generalist | 33 | 0 | 0 | 1 | 32 | 0.0303 | 0.0054 | 0.1532 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_3_7_sonnet_20250219low | browser-use | hal_generalist | 33 | 1 | 2 | 0 | 30 | 0.0606 | 0.0168 | 0.1961 | -0.0606 | 0.5 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_opus_4_1default | browser-use | hal_generalist | 33 | 0 | 1 | 2 | 30 | 0.0909 | 0.0314 | 0.2357 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_opus_4_1high | browser-use | hal_generalist | 33 | 0 | 0 | 2 | 31 | 0.0606 | 0.0168 | 0.1961 | 0.0606 | 0.5 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | deepseek_r1default | browser-use | hal_generalist | 33 | 0 | 0 | 0 | 33 | 0.0000 | 0.0000 | 0.1043 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | deepseek_v3default | browser-use | hal_generalist | 33 | 0 | 0 | 4 | 29 | 0.1212 | 0.0482 | 0.2733 | 0.1212 | 0.125 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | gemini_2_0_flashdefault | browser-use | hal_generalist | 33 | 0 | 0 | 1 | 32 | 0.0303 | 0.0054 | 0.1532 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | gpt_4_1_2025_04_14default | browser-use | hal_generalist | 33 | 1 | 1 | 2 | 29 | 0.0909 | 0.0314 | 0.2357 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | o4_mini_2025_04_16default | browser-use | hal_generalist | 33 | 0 | 2 | 1 | 30 | 0.0909 | 0.0314 | 0.2357 | -0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | o4_mini_2025_04_16high | browser-use | hal_generalist | 33 | 1 | 1 | 1 | 30 | 0.0606 | 0.0168 | 0.1961 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | o4_mini_2025_04_16low | browser-use | hal_generalist | 33 | 1 | 1 | 0 | 31 | 0.0303 | 0.0054 | 0.1532 | -0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| corebench_hard | claude_3_7_sonnet_20250219default | coreagent | hal_generalist | 45 | 2 | 14 | 2 | 27 | 0.3556 | 0.2322 | 0.5016 | -0.2667 | 0.004181 | 0.09616 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | claude_3_7_sonnet_20250219high | coreagent | hal_generalist | 45 | 8 | 3 | 6 | 28 | 0.2000 | 0.1090 | 0.3382 | 0.0667 | 0.5078 | 0.8343 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_3_7_sonnet_20250219low | coreagent | hal_generalist | 45 | 9 | 6 | 3 | 27 | 0.2000 | 0.1090 | 0.3382 | -0.0667 | 0.5078 | 0.8343 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1default | claude_code | coreagent | 45 | 16 | 3 | 7 | 19 | 0.2222 | 0.1254 | 0.3627 | 0.0889 | 0.3438 | 0.7906 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1default | claude_code | hal_generalist | 45 | 11 | 8 | 5 | 21 | 0.2889 | 0.1773 | 0.4337 | -0.0667 | 0.5811 | 0.891 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1default | coreagent | hal_generalist | 45 | 13 | 10 | 3 | 19 | 0.2889 | 0.1773 | 0.4337 | -0.1556 | 0.09229 | 0.4245 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1high | coreagent | hal_generalist | 45 | 9 | 10 | 6 | 20 | 0.3556 | 0.2322 | 0.5016 | -0.0889 | 0.4545 | 0.8343 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | claude_opus_4_5_20251101default | coreagent | hal_generalist | 45 | 11 | 8 | 4 | 22 | 0.2667 | 0.1596 | 0.4104 | -0.0889 | 0.3877 | 0.8106 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_5_20251101high | coreagent | hal_generalist | 45 | 8 | 11 | 6 | 20 | 0.3778 | 0.2511 | 0.5237 | -0.1111 | 0.3323 | 0.7906 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | claude_sonnet_4_20250514default | claude_code | coreagent | 45 | 10 | 11 | 3 | 21 | 0.3111 | 0.1953 | 0.4567 | -0.1778 | 0.05737 | 0.3299 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_sonnet_4_5default | coreagent | hal_generalist | 45 | 9 | 8 | 6 | 22 | 0.3111 | 0.1953 | 0.4567 | -0.0444 | 0.7905 | 1 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_sonnet_4_5high | coreagent | hal_generalist | 45 | 9 | 11 | 4 | 21 | 0.3333 | 0.2136 | 0.4793 | -0.1556 | 0.1185 | 0.4541 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | deepseek_r1default | coreagent | hal_generalist | 45 | 1 | 3 | 2 | 39 | 0.1111 | 0.0484 | 0.2350 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | deepseek_v3default | coreagent | hal_generalist | 45 | 3 | 5 | 1 | 36 | 0.1333 | 0.0626 | 0.2618 | -0.0889 | 0.2188 | 0.7188 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | gemini_2_0_flashdefault | coreagent | hal_generalist | 45 | 1 | 4 | 2 | 38 | 0.1333 | 0.0626 | 0.2618 | -0.0444 | 0.6875 | 0.9883 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | gemini_2_5_pro_preview_03_25default | coreagent | hal_generalist | 45 | 1 | 9 | 1 | 34 | 0.2222 | 0.1254 | 0.3627 | -0.1778 | 0.02148 | 0.1647 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | gemini_3_pro_previewdefault | coreagent | hal_generalist | 45 | 11 | 7 | 5 | 22 | 0.2667 | 0.1596 | 0.4104 | -0.0444 | 0.7744 | 1 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | gpt_4_1_2025_04_14default | coreagent | hal_generalist | 45 | 5 | 10 | 1 | 29 | 0.2444 | 0.1424 | 0.3867 | -0.2000 | 0.01172 | 0.1348 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | gpt_oss_120bdefault | coreagent | hal_generalist | 45 | 1 | 4 | 3 | 37 | 0.1556 | 0.0775 | 0.2878 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | gpt_oss_120bhigh | coreagent | hal_generalist | 45 | 1 | 4 | 3 | 37 | 0.1556 | 0.0775 | 0.2878 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | o3_2025_04_16default | coreagent | hal_generalist | 45 | 5 | 6 | 2 | 32 | 0.1778 | 0.0929 | 0.3133 | -0.0889 | 0.2891 | 0.7906 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | o4_mini_2025_04_16high | coreagent | hal_generalist | 45 | 8 | 4 | 3 | 30 | 0.1556 | 0.0775 | 0.2878 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | o4_mini_2025_04_16low | coreagent | hal_generalist | 45 | 4 | 4 | 3 | 34 | 0.1556 | 0.0775 | 0.2878 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| gaia | claude_3_7_sonnet_20250219default | hal_generalist | hf_open_deep_research | 165 | 49 | 44 | 12 | 60 | 0.3394 | 0.2715 | 0.4146 | -0.1939 | 2.088e-05 | 4.523e-05 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_3_7_sonnet_20250219high | hal_generalist | hf_open_deep_research | 165 | 46 | 60 | 13 | 46 | 0.4424 | 0.3688 | 0.5187 | -0.2848 | 2.307e-08 | 5.998e-08 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_opus_4_1default | hal_generalist | hf_open_deep_research | 165 | 41 | 65 | 6 | 53 | 0.4303 | 0.3572 | 0.5066 | -0.3576 | 1.332e-13 | 5.773e-13 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | 47 | 76 | 4 | 38 | 0.4848 | 0.4098 | 0.5606 | -0.4364 | 2.758e-18 | 3.585e-17 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_sonnet_4_5high | hal_generalist | hf_open_deep_research | 165 | 45 | 72 | 6 | 42 | 0.4727 | 0.3980 | 0.5487 | -0.4000 | 1.849e-15 | 1.202e-14 | 0 | 1 | 1 | 0.2238 |
| gaia | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 28 | 22 | 13 | 102 | 0.2121 | 0.1567 | 0.2807 | -0.0545 | 0.1755 | 0.2281 | 1 | 1 | 0 | 0.2238 |
| gaia | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 34 | 26 | 13 | 92 | 0.2364 | 0.1780 | 0.3067 | -0.0788 | 0.05325 | 0.07692 | 1 | 1 | 0 | 0.2238 |
| gaia | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 20 | 34 | 12 | 99 | 0.2788 | 0.2160 | 0.3516 | -0.1333 | 0.001641 | 0.003048 | 0 | 1 | 0 | 0.2238 |
| gaia | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 58 | 23 | 25 | 58 | 0.2927 | 0.2284 | 0.3664 | 0.0122 | 0.8854 | 0.8957 | 1 | 1 | 1 | 0.2238 |
| gaia | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 78 | 20 | 25 | 41 | 0.2744 | 0.2119 | 0.3473 | 0.0305 | 0.5515 | 0.6518 | 1 | 1 | 0 | 0.2238 |
| gaia | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | 26 | 50 | 4 | 84 | 0.3293 | 0.2620 | 0.4044 | -0.2805 | 3.803e-11 | 1.236e-10 | 0 | 1 | 1 | 0.2238 |
| gaia | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 62 | 28 | 30 | 45 | 0.3515 | 0.2828 | 0.4270 | 0.0121 | 0.8957 | 0.8957 | 1 | 1 | 1 | 0.2238 |
| gaia | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 56 | 40 | 23 | 45 | 0.3841 | 0.3132 | 0.4604 | -0.1037 | 0.04296 | 0.0698 | 1 | 1 | 1 | 0.2238 |
| onlinemind2web | claude_3_7_sonnet_20250219default | browser-use | seeact | 300 | 50 | 65 | 35 | 150 | 0.3333 | 0.2824 | 0.3885 | -0.1000 | 0.003518 | 0.007035 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | claude_3_7_sonnet_20250219high | browser-use | seeact | 300 | 52 | 66 | 39 | 143 | 0.3500 | 0.2982 | 0.4056 | -0.0900 | 0.01082 | 0.01803 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | claude_sonnet_4_20250514default | browser-use | seeact | 300 | 71 | 49 | 39 | 141 | 0.2933 | 0.2447 | 0.3472 | -0.0333 | 0.3374 | 0.4217 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | claude_sonnet_4_20250514high | browser-use | seeact | 300 | 68 | 50 | 42 | 140 | 0.3067 | 0.2572 | 0.3610 | -0.0267 | 0.4657 | 0.4657 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | gemini_2_0_flashdefault | browser-use | seeact | 300 | 50 | 37 | 30 | 183 | 0.2233 | 0.1799 | 0.2738 | -0.0233 | 0.4638 | 0.4657 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | gpt_4_1_2025_04_14default | browser-use | seeact | 300 | 58 | 51 | 33 | 158 | 0.2800 | 0.2322 | 0.3333 | -0.0600 | 0.06297 | 0.08996 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 62 | 34 | 65 | 139 | 0.3300 | 0.2792 | 0.3851 | 0.1033 | 0.002395 | 0.007035 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | o3_2025_04_16default | browser-use | seeact | 300 | 52 | 35 | 65 | 148 | 0.3333 | 0.2824 | 0.3885 | 0.1000 | 0.003518 | 0.007035 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | o4_mini_2025_04_16high | browser-use | seeact | 300 | 31 | 29 | 65 | 175 | 0.3133 | 0.2635 | 0.3679 | 0.1200 | 0.0002617 | 0.001308 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | o4_mini_2025_04_16low | browser-use | seeact | 300 | 30 | 25 | 65 | 180 | 0.3000 | 0.2509 | 0.3541 | 0.1333 | 2.966e-05 | 0.0002966 | 0 | 1 | 1 | 0.1646 |
| scicode | claude_3_7_sonnet_20250219default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 2 | 0 | 62 | 0.0312 | 0.0086 | 0.1070 | -0.0312 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnet_20250219default | hal_generalist | tool_calling_agent | 64 | 1 | 1 | 1 | 61 | 0.0312 | 0.0086 | 0.1070 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnet_20250219default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 0 | 2 | 63 | 0.0308 | 0.0085 | 0.1054 | 0.0308 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnet_20250219high | hal_generalist | scicode_zero_shot_agent_ | 65 | 0 | 2 | 2 | 61 | 0.0615 | 0.0242 | 0.1478 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnet_20250219high | hal_generalist | tool_calling_agent | 65 | 1 | 1 | 2 | 61 | 0.0462 | 0.0158 | 0.1271 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnet_20250219high | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 2 | 3 | 60 | 0.0769 | 0.0333 | 0.1678 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_r1default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0566 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_r1default | hal_generalist | tool_calling_agent | 65 | 0 | 0 | 0 | 65 | 0.0000 | 0.0000 | 0.0558 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_r1default | scicode_zero_shot_agent_ | tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0566 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_v3default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 2 | 62 | 0.0312 | 0.0086 | 0.1070 | 0.0312 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_v3default | hal_generalist | tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0566 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_v3default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 2 | 0 | 63 | 0.0308 | 0.0085 | 0.1054 | -0.0308 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gemini_2_0_flashdefault | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 1 | 63 | 0.0156 | 0.0028 | 0.0833 | 0.0156 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gemini_2_0_flashdefault | hal_generalist | tool_calling_agent | 64 | 0 | 0 | 1 | 63 | 0.0156 | 0.0028 | 0.0833 | 0.0156 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gemini_2_0_flashdefault | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 1 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0558 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gpt_4_1_2025_04_14default | hal_generalist | scicode_zero_shot_agent_ | 65 | 1 | 0 | 3 | 61 | 0.0462 | 0.0158 | 0.1271 | 0.0462 | 0.25 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gpt_4_1_2025_04_14default | hal_generalist | tool_calling_agent | 65 | 0 | 1 | 1 | 63 | 0.0308 | 0.0085 | 0.1054 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gpt_4_1_2025_04_14default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 4 | 1 | 60 | 0.0769 | 0.0333 | 0.1678 | -0.0462 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o3_2025_04_16default | hal_generalist | scicode_zero_shot_agent_ | 65 | 1 | 1 | 2 | 61 | 0.0462 | 0.0158 | 0.1271 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o3_2025_04_16default | hal_generalist | tool_calling_agent | 65 | 2 | 0 | 4 | 59 | 0.0615 | 0.0242 | 0.1478 | 0.0615 | 0.125 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o3_2025_04_16default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 2 | 1 | 4 | 58 | 0.0769 | 0.0333 | 0.1678 | 0.0462 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16default | hal_generalist | scicode_zero_shot_agent_ | 65 | 0 | 1 | 4 | 60 | 0.0769 | 0.0333 | 0.1678 | 0.0462 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16default | hal_generalist | tool_calling_agent | 65 | 0 | 1 | 2 | 62 | 0.0462 | 0.0158 | 0.1271 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 2 | 2 | 0 | 61 | 0.0308 | 0.0085 | 0.1054 | -0.0308 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16high | hal_generalist | scicode_zero_shot_agent_ | 63 | 0 | 1 | 4 | 58 | 0.0794 | 0.0344 | 0.1727 | 0.0476 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16high | hal_generalist | tool_calling_agent | 64 | 1 | 0 | 2 | 61 | 0.0312 | 0.0086 | 0.1070 | 0.0312 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16high | scicode_zero_shot_agent_ | tool_calling_agent | 64 | 2 | 2 | 1 | 59 | 0.0469 | 0.0161 | 0.1290 | -0.0156 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16low | hal_generalist | scicode_zero_shot_agent_ | 65 | 3 | 1 | 3 | 58 | 0.0615 | 0.0242 | 0.1478 | 0.0308 | 0.625 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16low | hal_generalist | tool_calling_agent | 65 | 2 | 2 | 1 | 60 | 0.0462 | 0.0158 | 0.1271 | -0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16low | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 3 | 3 | 0 | 59 | 0.0462 | 0.0158 | 0.1271 | -0.0462 | 0.25 | 1 | 1 | 0 | 0 | 0.1678 |
| scienceagentbench | claude_3_7_sonnet_20250219default | hal_generalist | sab_selfdebug | 102 | 5 | 6 | 18 | 73 | 0.2353 | 0.1635 | 0.3263 | 0.1176 | 0.02266 | 0.03618 | 0 | 1 | 0 | 0.1646 |
| scienceagentbench | claude_3_7_sonnet_20250219high | hal_generalist | sab_selfdebug | 102 | 10 | 8 | 21 | 63 | 0.2843 | 0.2058 | 0.3784 | 0.1275 | 0.02412 | 0.03618 | 0 | 1 | 1 | 0.1646 |
| scienceagentbench | deepseek_v3default | hal_generalist | sab_selfdebug | 102 | 0 | 1 | 16 | 85 | 0.1667 | 0.1067 | 0.2508 | 0.1471 | 0.0002747 | 0.0008315 | 0 | 1 | 0 | 0.1646 |
| scienceagentbench | gpt_4_1_2025_04_14default | hal_generalist | sab_selfdebug | 102 | 4 | 3 | 21 | 74 | 0.2353 | 0.1635 | 0.3263 | 0.1765 | 0.0002772 | 0.0008315 | 0 | 1 | 0 | 0.1646 |
| scienceagentbench | o4_mini_2025_04_16high | hal_generalist | sab_selfdebug | 102 | 16 | 6 | 12 | 68 | 0.1765 | 0.1146 | 0.2618 | 0.0588 | 0.2379 | 0.2379 | 1 | 1 | 0 | 0.1646 |
| scienceagentbench | o4_mini_2025_04_16low | hal_generalist | sab_selfdebug | 102 | 13 | 7 | 15 | 67 | 0.2157 | 0.1470 | 0.3050 | 0.0784 | 0.1338 | 0.1606 | 1 | 1 | 0 | 0.1646 |
| swebench_verified_mini | claude_opus_4_1_20250805default | hal_generalist | sweagent | 50 | 24 | 2 | 9 | 15 | 0.2200 | 0.1275 | 0.3524 | 0.1400 | 0.06543 | 0.06543 | 1 | 1 | 0 | 0.2403 |
| swebench_verified_mini | claude_sonnet_4_5_20250929default | hal_generalist | sweagent | 50 | 16 | 1 | 20 | 13 | 0.4200 | 0.2937 | 0.5577 | 0.3800 | 2.098e-05 | 4.196e-05 | 0 | 1 | 1 | 0.2403 |
| taubench_airline | claude_opus_4_1default | hal_generalist | taubench_fewshot | 50 | 14 | 13 | 13 | 10 | 0.5200 | 0.3851 | 0.6520 | 0.0000 | 1 | 1 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1default | hal_generalist | taubench_toolcalling | 50 | 16 | 11 | 9 | 14 | 0.4000 | 0.2761 | 0.5382 | -0.0400 | 0.8238 | 0.8954 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1default | taubench_fewshot | taubench_toolcalling | 50 | 20 | 7 | 5 | 18 | 0.2400 | 0.1430 | 0.3741 | -0.0400 | 0.7744 | 0.8954 | 1 | 1 | 0 | 0.1646 |
| taubench_airline | claude_opus_4_1high | hal_generalist | taubench_fewshot | 50 | 12 | 4 | 19 | 15 | 0.4600 | 0.3297 | 0.5960 | 0.3000 | 0.002599 | 0.009284 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1high | hal_generalist | taubench_toolcalling | 50 | 11 | 5 | 15 | 19 | 0.4000 | 0.2761 | 0.5382 | 0.2000 | 0.04139 | 0.07391 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1high | taubench_fewshot | taubench_toolcalling | 50 | 22 | 9 | 4 | 15 | 0.2600 | 0.1587 | 0.3955 | -0.1000 | 0.2668 | 0.3706 | 1 | 1 | 0 | 0.1646 |
| taubench_airline | claude_opus_4_20250514default | hal_generalist | taubench_fewshot | 50 | 14 | 8 | 14 | 14 | 0.4400 | 0.3116 | 0.5769 | 0.1200 | 0.2863 | 0.3767 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_20250514high | hal_generalist | taubench_fewshot | 50 | 18 | 4 | 15 | 13 | 0.3800 | 0.2586 | 0.5185 | 0.2200 | 0.01921 | 0.04803 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | deepseek_r1default | hal_generalist | taubench_fewshot | 50 | 3 | 2 | 15 | 30 | 0.3400 | 0.2244 | 0.4785 | 0.2600 | 0.00235 | 0.009284 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | deepseek_r1default | hal_generalist | taubench_toolcalling | 50 | 3 | 2 | 15 | 30 | 0.3400 | 0.2244 | 0.4785 | 0.2600 | 0.00235 | 0.009284 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | deepseek_r1default | taubench_fewshot | taubench_toolcalling | 50 | 12 | 6 | 6 | 26 | 0.2400 | 0.1430 | 0.3741 | 0.0000 | 1 | 1 | 1 | 1 | 0 | 0.1646 |
| taubench_airline | deepseek_v3default | hal_generalist | taubench_fewshot | 50 | 5 | 4 | 12 | 29 | 0.3200 | 0.2076 | 0.4581 | 0.1600 | 0.07681 | 0.128 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | gemini_2_0_flashdefault | hal_generalist | taubench_fewshot | 50 | 5 | 6 | 17 | 22 | 0.4600 | 0.3297 | 0.5960 | 0.2200 | 0.03469 | 0.07227 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_4_1_2025_04_14default | hal_generalist | taubench_fewshot | 50 | 5 | 3 | 23 | 19 | 0.5200 | 0.3851 | 0.6520 | 0.4000 | 8.798e-05 | 0.0011 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_4_1_2025_04_14default | hal_generalist | taubench_toolcalling | 50 | 5 | 3 | 13 | 29 | 0.3200 | 0.2076 | 0.4581 | 0.2000 | 0.02127 | 0.04834 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_4_1_2025_04_14default | taubench_fewshot | taubench_toolcalling | 50 | 13 | 15 | 5 | 17 | 0.4000 | 0.2761 | 0.5382 | -0.2000 | 0.04139 | 0.07391 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_5high | hal_generalist | taubench_fewshot | 50 | 13 | 2 | 13 | 22 | 0.3000 | 0.1910 | 0.4375 | 0.2200 | 0.007385 | 0.02051 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_5minimal | hal_generalist | taubench_fewshot | 50 | 9 | 10 | 16 | 15 | 0.5200 | 0.3851 | 0.6520 | 0.1200 | 0.3269 | 0.4087 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | o3_2025_04_16default | hal_generalist | taubench_fewshot | 50 | 7 | 3 | 17 | 23 | 0.4000 | 0.2761 | 0.5382 | 0.2800 | 0.002577 | 0.009284 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16high | hal_generalist | taubench_fewshot | 50 | 6 | 3 | 24 | 17 | 0.5400 | 0.4040 | 0.6703 | 0.4200 | 4.923e-05 | 0.0011 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16high | hal_generalist | taubench_toolcalling | 50 | 6 | 3 | 22 | 19 | 0.5000 | 0.3664 | 0.6336 | 0.3800 | 0.0001565 | 0.001304 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16high | taubench_fewshot | taubench_toolcalling | 50 | 21 | 9 | 7 | 13 | 0.3200 | 0.2076 | 0.4581 | -0.0400 | 0.8036 | 0.8954 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16low | hal_generalist | taubench_fewshot | 50 | 7 | 4 | 17 | 22 | 0.4200 | 0.2937 | 0.5577 | 0.2600 | 0.007197 | 0.02051 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16low | hal_generalist | taubench_toolcalling | 50 | 4 | 7 | 14 | 25 | 0.4200 | 0.2937 | 0.5577 | 0.1400 | 0.1892 | 0.2957 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16low | taubench_fewshot | taubench_toolcalling | 50 | 13 | 11 | 5 | 21 | 0.3200 | 0.2076 | 0.4581 | -0.1200 | 0.2101 | 0.309 | 1 | 1 | 1 | 0.1646 |
| usaco | gpt_4_1_2025_04_14default | hal_generalist | usaco_episodic_semantic | 307 | 63 | 15 | 75 | 154 | 0.2932 | 0.2450 | 0.3464 | 0.1954 | 9.176e-11 | 9.176e-11 | 0 | 1 | 1 | 0.1361 |


Counts: assistantbench: (a)+(b) = 0, (a)+(b)+(c) = 0 of 12 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only); corebench_hard: (a)+(b) = 15, (a)+(b)+(c) = 4 of 23 (0 on the pooled bound; 8 with the baseline excluding config-change pairs; 0 with clean-id pairs only); gaia: (a)+(b) = 6, (a)+(b)+(c) = 3 of 13 (0 on the pooled bound; 2 with the baseline excluding config-change pairs; 2 with clean-id pairs only); onlinemind2web: (a)+(b) = 4, (a)+(b)+(c) = 4 of 10 (4 on the pooled bound; 4 with the baseline excluding config-change pairs; 3 with clean-id pairs only); scicode: (a)+(b) = 0, (a)+(b)+(c) = 0 of 30 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only); scienceagentbench: (a)+(b) = 2, (a)+(b)+(c) = 0 of 6 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only); swebench_verified_mini: (a)+(b) = 1, (a)+(b)+(c) = 0 of 2 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only); taubench_airline: (a)+(b) = 14, (a)+(b)+(c) = 11 of 25 (11 on the pooled bound; 11 with the baseline excluding config-change pairs; 8 with clean-id pairs only); usaco: (a)+(b) = 0, (a)+(b)+(c) = 0 of 1 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only)


### Q3b quartets

For every scaffold pair (a1 < a2) and every pair of models (m1 < m2) run under both: Δ_a = mean over the four-way shared tasks of (y_m1a − y_m2a). Tier 1: Δ_a1 · Δ_a2 < 0. Tier 2: the BH-all-pairs verdict of (m1a1 vs m2a1) differs from that of (m1a2 vs m2a2) in {m1 higher, m2 higher, unchanged}. Tier 3: permutation BH q < 0.05 and bootstrap interval excludes 0 (§0).


| benchmark | quartets | Tier 1 | ties | Tier 2 | sig→unch | unch→sig | opposite | Tier 3 perm gate | Tier 3 sign gate | both | perm BH only | sign BH only | boot only | perm=sign @0.05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| assistantbench | 66 | 18 | 29 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 66 |
| corebench_hard | 191 | 29 | 20 | 52 | 22 | 30 | 0 | 0 | 0 | 0 | 0 | 0 | 15 | 188 |
| gaia | 78 | 30 | 3 | 42 | 15 | 17 | 10 | 47 | 46 | 46 | 47 | 46 | 50 | 76 |
| onlinemind2web | 45 | 19 | 4 | 28 | 18 | 8 | 2 | 24 | 24 | 24 | 24 | 24 | 24 | 45 |
| scicode | 135 | 23 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 135 |
| scienceagentbench | 15 | 3 | 1 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| swebench_verified_mini | 1 | 1 | 0 | 1 | 1 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| taubench_airline | 108 | 28 | 11 | 25 | 21 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 105 |
| usaco | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |


Quartets on which the two gates disagree:

| benchmark | m1 | m2 | a1 | a2 | n | D>0 | D<0 | p perm | q perm | p sign | q sign | boot lo | boot hi | passes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gaia | gpt_5_2025_08_07default | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 163 | 27 | 46 | 0.0268 | 0.04447 | 0.03442 | 0.05593 | -0.2393 | -0.0184 | perm only |


Tier 3 quartets under either gate (72), with D sums so the sign test can be checked by hand:


| benchmark | m1 | m2 | a1 | a2 | n | Δ_a1 | Δ_a2 | ΣD | D>0 | D<0 | p perm | q perm | p sign | q sign | boot lo | boot hi | gates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gaia | claude_3_7_sonnet_20250219default | claude_opus_4_1default | hal_generalist | hf_open_deep_research | 165 | -0.0788 | 0.0848 | -27 | 30 | 53 | 0.0111 | 0.02061 | 0.01523 | 0.02763 | -0.2848 | -0.0424 | both |
| gaia | claude_3_7_sonnet_20250219default | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | -0.1818 | 0.0606 | -40 | 26 | 62 | 0.0002 | 0.0004875 | 0.0001571 | 0.0003954 | -0.3576 | -0.1273 | both |
| gaia | claude_3_7_sonnet_20250219default | claude_sonnet_4_5high | hal_generalist | hf_open_deep_research | 165 | -0.1455 | 0.0606 | -34 | 28 | 58 | 0.0022 | 0.004766 | 0.001606 | 0.003479 | -0.3333 | -0.0788 | both |
| gaia | claude_3_7_sonnet_20250219default | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.2606 | 0.1212 | 23 | 41 | 20 | 0.0125 | 0.02267 | 0.009853 | 0.0183 | 0.0364 | 0.2424 | both |
| gaia | claude_3_7_sonnet_20250219default | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 0.0671 | -0.1402 | 34 | 54 | 23 | 0.0006999 | 0.001654 | 0.0005388 | 0.001236 | 0.0915 | 0.3171 | both |
| gaia | claude_3_7_sonnet_20250219default | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | -0.0305 | -0.2561 | 37 | 52 | 19 | 9.999e-05 | 0.0002689 | 0.0001123 | 0.000302 | 0.1098 | 0.3354 | both |
| gaia | claude_3_7_sonnet_20250219default | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 0.0182 | -0.1879 | 34 | 56 | 26 | 0.0013 | 0.002982 | 0.00122 | 0.00272 | 0.0848 | 0.3273 | both |
| gaia | claude_3_7_sonnet_20250219high | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | -0.1030 | 0.0485 | -25 | 29 | 51 | 0.0159 | 0.02818 | 0.01832 | 0.03227 | -0.2727 | -0.0364 | both |
| gaia | claude_3_7_sonnet_20250219high | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.3394 | 0.1091 | 38 | 61 | 24 | 0.0002 | 0.0004875 | 7.396e-05 | 0.000206 | 0.1152 | 0.3455 | both |
| gaia | claude_3_7_sonnet_20250219high | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.2788 | 0.0727 | 34 | 56 | 22 | 0.0014 | 0.00312 | 0.0001495 | 0.0003887 | 0.0848 | 0.3273 | both |
| gaia | claude_3_7_sonnet_20250219high | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.3152 | 0.1636 | 25 | 61 | 33 | 0.0264 | 0.04447 | 0.005078 | 0.01042 | 0.0242 | 0.2788 | both |
| gaia | claude_3_7_sonnet_20250219high | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 0.1463 | -0.1524 | 49 | 64 | 22 | 9.999e-05 | 0.0002689 | 6.544e-06 | 2.32e-05 | 0.1707 | 0.4268 | both |
| gaia | claude_3_7_sonnet_20250219high | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 0.0488 | -0.2683 | 52 | 67 | 22 | 9.999e-05 | 0.0002689 | 1.9e-06 | 8.717e-06 | 0.1951 | 0.4390 | both |
| gaia | claude_3_7_sonnet_20250219high | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 0.0970 | -0.2000 | 49 | 70 | 25 | 9.999e-05 | 0.0002689 | 4.271e-06 | 1.586e-05 | 0.1697 | 0.4242 | both |
| gaia | claude_3_7_sonnet_20250219high | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 0.0610 | -0.1220 | 30 | 53 | 28 | 0.0036 | 0.007588 | 0.007276 | 0.01455 | 0.0671 | 0.2988 | both |
| gaia | claude_opus_4_1default | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.3394 | 0.0364 | 50 | 62 | 16 | 9.999e-05 | 0.0002689 | 1.513e-07 | 8.429e-07 | 0.2000 | 0.4061 | both |
| gaia | claude_opus_4_1default | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.2788 | 0.0000 | 46 | 58 | 16 | 9.999e-05 | 0.0002689 | 9.675e-07 | 5.031e-06 | 0.1758 | 0.3818 | both |
| gaia | claude_opus_4_1default | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.3152 | 0.0909 | 37 | 58 | 24 | 9.999e-05 | 0.0002689 | 0.000222 | 0.000541 | 0.1091 | 0.3333 | both |
| gaia | claude_opus_4_1default | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 0.1463 | -0.2256 | 61 | 70 | 17 | 9.999e-05 | 0.0002689 | 8.351e-09 | 5.922e-08 | 0.2622 | 0.4817 | both |
| gaia | claude_opus_4_1default | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 0.0488 | -0.3415 | 64 | 74 | 16 | 9.999e-05 | 0.0002689 | 4.386e-10 | 4.887e-09 | 0.2683 | 0.5122 | both |
| gaia | claude_opus_4_1default | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 0.0970 | -0.2727 | 61 | 73 | 22 | 9.999e-05 | 0.0002689 | 1.463e-07 | 8.429e-07 | 0.2424 | 0.4970 | both |
| gaia | claude_opus_4_1default | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 0.0549 | -0.2012 | 42 | 56 | 23 | 0.0002 | 0.0004875 | 0.0002636 | 0.0006231 | 0.1341 | 0.3780 | both |
| gaia | claude_sonnet_4_5default | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.4424 | 0.0606 | 63 | 72 | 11 | 9.999e-05 | 0.0002689 | 3.918e-12 | 1.019e-10 | 0.2848 | 0.4788 | both |
| gaia | claude_sonnet_4_5default | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.3818 | 0.0242 | 59 | 67 | 14 | 9.999e-05 | 0.0002689 | 1.889e-09 | 1.637e-08 | 0.2545 | 0.4606 | both |
| gaia | claude_sonnet_4_5default | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.4182 | 0.1152 | 50 | 70 | 25 | 9.999e-05 | 0.0002689 | 4.271e-06 | 1.586e-05 | 0.1879 | 0.4182 | both |
| gaia | claude_sonnet_4_5default | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 0.2500 | -0.2012 | 74 | 70 | 10 | 9.999e-05 | 0.0002689 | 3.161e-12 | 1.019e-10 | 0.3293 | 0.5671 | both |
| gaia | claude_sonnet_4_5default | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 0.1524 | -0.3171 | 77 | 81 | 13 | 9.999e-05 | 0.0002689 | 3.604e-13 | 2.811e-11 | 0.3598 | 0.5793 | both |
| gaia | claude_sonnet_4_5default | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | 0.2805 | 0.1280 | 25 | 50 | 23 | 0.007699 | 0.01465 | 0.002118 | 0.004465 | 0.0488 | 0.2561 | both |
| gaia | claude_sonnet_4_5default | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 0.2000 | -0.2485 | 74 | 84 | 21 | 9.999e-05 | 0.0002689 | 4.157e-10 | 4.887e-09 | 0.3211 | 0.5758 | both |
| gaia | claude_sonnet_4_5default | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 0.1585 | -0.1768 | 55 | 62 | 20 | 9.999e-05 | 0.0002689 | 3.715e-06 | 1.525e-05 | 0.2134 | 0.4573 | both |
| gaia | claude_sonnet_4_5high | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.4061 | 0.0606 | 57 | 66 | 12 | 9.999e-05 | 0.0002689 | 3.486e-10 | 4.887e-09 | 0.2485 | 0.4424 | both |
| gaia | claude_sonnet_4_5high | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.3455 | 0.0242 | 53 | 60 | 13 | 9.999e-05 | 0.0002689 | 2.307e-08 | 1.5e-07 | 0.2182 | 0.4242 | both |
| gaia | claude_sonnet_4_5high | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.3818 | 0.1152 | 44 | 67 | 24 | 9.999e-05 | 0.0002689 | 7.349e-06 | 2.491e-05 | 0.1515 | 0.3758 | both |
| gaia | claude_sonnet_4_5high | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 0.2134 | -0.2012 | 68 | 75 | 19 | 9.999e-05 | 0.0002689 | 4.818e-09 | 3.758e-08 | 0.2927 | 0.5366 | both |
| gaia | claude_sonnet_4_5high | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 0.1159 | -0.3171 | 71 | 78 | 14 | 9.999e-05 | 0.0002689 | 6.162e-12 | 1.202e-10 | 0.3171 | 0.5488 | both |
| gaia | claude_sonnet_4_5high | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 0.1636 | -0.2485 | 68 | 77 | 19 | 9.999e-05 | 0.0002689 | 1.862e-09 | 1.637e-08 | 0.2848 | 0.5395 | both |
| gaia | claude_sonnet_4_5high | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 0.1220 | -0.1768 | 49 | 59 | 21 | 9.999e-05 | 0.0002689 | 2.529e-05 | 7.587e-05 | 0.1707 | 0.4207 | both |
| gaia | deepseek_r1default | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | -0.1585 | 0.0671 | -37 | 13 | 48 | 9.999e-05 | 0.0002689 | 7.665e-06 | 2.491e-05 | -0.3232 | -0.1280 | both |
| gaia | deepseek_v3default | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | -0.0976 | 0.1037 | -33 | 17 | 50 | 9.999e-05 | 0.0002689 | 6.738e-05 | 0.0001947 | -0.2988 | -0.1037 | both |
| gaia | gemini_2_0_flashdefault | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | -0.1707 | -0.3171 | 24 | 48 | 25 | 0.0173 | 0.02998 | 0.009542 | 0.01815 | 0.0305 | 0.2561 | both |
| gaia | gemini_2_0_flashdefault | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | -0.2683 | -0.4329 | 27 | 47 | 26 | 0.005499 | 0.01129 | 0.01862 | 0.03227 | 0.0549 | 0.2744 | both |
| gaia | gemini_2_0_flashdefault | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | -0.1341 | 0.0122 | -24 | 21 | 43 | 0.005699 | 0.0114 | 0.008147 | 0.01589 | -0.2439 | -0.0488 | both |
| gaia | gpt_4_1_2025_04_14default | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 163 | 0.0307 | 0.3252 | -48 | 17 | 57 | 9.999e-05 | 0.0002689 | 3.397e-06 | 1.472e-05 | -0.4049 | -0.1840 | both |
| gaia | gpt_5_2025_08_07default | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 163 | 0.1350 | 0.4479 | -51 | 18 | 61 | 9.999e-05 | 0.0002689 | 1.27e-06 | 6.19e-06 | -0.4233 | -0.2025 | both |
| gaia | gpt_5_2025_08_07default | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 163 | 0.0123 | 0.1411 | -21 | 27 | 46 | 0.0268 | 0.04447 | 0.03442 | 0.05593 | -0.2393 | -0.0184 | perm |
| gaia | o3_mini_2025_01_31high | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 164 | -0.0793 | -0.3720 | 48 | 68 | 25 | 9.999e-05 | 0.0002689 | 9.376e-06 | 2.925e-05 | 0.1707 | 0.4146 | both |
| gaia | o3_mini_2025_01_31high | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 163 | -0.1227 | -0.3006 | 29 | 54 | 32 | 0.006699 | 0.01306 | 0.02298 | 0.03897 | 0.0552 | 0.3006 | both |
| onlinemind2web | claude_3_7_sonnet_20250219default | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 0.0633 | -0.1400 | 61 | 86 | 34 | 9.999e-05 | 0.0005 | 2.275e-06 | 2.129e-05 | 0.1233 | 0.2867 | both |
| onlinemind2web | claude_3_7_sonnet_20250219default | o3_2025_04_16default | browser-use | seeact | 300 | 0.0933 | -0.1067 | 60 | 88 | 41 | 9.999e-05 | 0.0005 | 4.27e-05 | 0.0002135 | 0.1167 | 0.2833 | both |
| onlinemind2web | claude_3_7_sonnet_20250219default | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.1833 | -0.0367 | 66 | 88 | 34 | 9.999e-05 | 0.0005 | 1.082e-06 | 2.129e-05 | 0.1367 | 0.3001 | both |
| onlinemind2web | claude_3_7_sonnet_20250219default | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.2000 | -0.0333 | 70 | 89 | 34 | 9.999e-05 | 0.0005 | 7.432e-07 | 2.129e-05 | 0.1500 | 0.3200 | both |
| onlinemind2web | claude_3_7_sonnet_20250219high | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 0.0733 | -0.1200 | 58 | 88 | 44 | 0.0002 | 0.0005999 | 0.0001602 | 0.0005888 | 0.1100 | 0.2800 | both |
| onlinemind2web | claude_3_7_sonnet_20250219high | o3_2025_04_16default | browser-use | seeact | 300 | 0.1033 | -0.0867 | 57 | 90 | 44 | 0.0002 | 0.0005999 | 8.745e-05 | 0.0003578 | 0.1000 | 0.2800 | both |
| onlinemind2web | claude_3_7_sonnet_20250219high | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.1933 | -0.0167 | 63 | 89 | 36 | 9.999e-05 | 0.0005 | 2.366e-06 | 2.129e-05 | 0.1267 | 0.2967 | both |
| onlinemind2web | claude_3_7_sonnet_20250219high | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.2100 | -0.0133 | 67 | 91 | 37 | 9.999e-05 | 0.0005 | 2.006e-06 | 2.129e-05 | 0.1400 | 0.3067 | both |
| onlinemind2web | claude_sonnet_4_20250514default | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 0.0800 | -0.0567 | 41 | 79 | 45 | 0.0011 | 0.002605 | 0.002888 | 0.006499 | 0.0567 | 0.2167 | both |
| onlinemind2web | claude_sonnet_4_20250514default | o3_2025_04_16default | browser-use | seeact | 300 | 0.1100 | -0.0233 | 40 | 80 | 46 | 0.0021 | 0.0045 | 0.003126 | 0.006698 | 0.0533 | 0.2133 | both |
| onlinemind2web | claude_sonnet_4_20250514default | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.2000 | 0.0467 | 46 | 78 | 39 | 0.0002 | 0.0005999 | 0.0003962 | 0.001189 | 0.0733 | 0.2367 | both |
| onlinemind2web | claude_sonnet_4_20250514default | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.2167 | 0.0500 | 50 | 76 | 34 | 0.0002 | 0.0005999 | 7.693e-05 | 0.0003462 | 0.0933 | 0.2400 | both |
| onlinemind2web | claude_sonnet_4_20250514high | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 0.0733 | -0.0567 | 39 | 82 | 51 | 0.0047 | 0.009195 | 0.00903 | 0.01767 | 0.0433 | 0.2167 | both |
| onlinemind2web | claude_sonnet_4_20250514high | o3_2025_04_16default | browser-use | seeact | 300 | 0.1033 | -0.0233 | 38 | 81 | 50 | 0.005 | 0.009374 | 0.008511 | 0.01741 | 0.0433 | 0.2100 | both |
| onlinemind2web | claude_sonnet_4_20250514high | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.1933 | 0.0467 | 44 | 78 | 44 | 0.0005 | 0.00125 | 0.002662 | 0.006305 | 0.0667 | 0.2267 | both |
| onlinemind2web | claude_sonnet_4_20250514high | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.2100 | 0.0500 | 48 | 79 | 42 | 0.0002 | 0.0005999 | 0.000983 | 0.002765 | 0.0767 | 0.2433 | both |
| onlinemind2web | gemini_2_0_flashdefault | gpt_5_2025_08_07medium | browser-use | seeact | 300 | -0.0300 | -0.1567 | 38 | 74 | 39 | 0.0022 | 0.0045 | 0.001278 | 0.003382 | 0.0500 | 0.2033 | both |
| onlinemind2web | gemini_2_0_flashdefault | o3_2025_04_16default | browser-use | seeact | 300 | 0.0000 | -0.1233 | 37 | 67 | 42 | 0.002 | 0.0045 | 0.02109 | 0.03954 | 0.0500 | 0.2000 | both |
| onlinemind2web | gemini_2_0_flashdefault | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.0900 | -0.0533 | 43 | 72 | 38 | 0.0003 | 0.000794 | 0.001533 | 0.003833 | 0.0667 | 0.2200 | both |
| onlinemind2web | gemini_2_0_flashdefault | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.1067 | -0.0500 | 47 | 69 | 28 | 9.999e-05 | 0.0005 | 3.804e-05 | 0.0002135 | 0.0833 | 0.2300 | both |
| onlinemind2web | gpt_4_1_2025_04_14default | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 0.0433 | -0.1200 | 49 | 85 | 42 | 0.0002 | 0.0005999 | 0.0001701 | 0.0005888 | 0.0800 | 0.2467 | both |
| onlinemind2web | gpt_4_1_2025_04_14default | o3_2025_04_16default | browser-use | seeact | 300 | 0.0733 | -0.0867 | 48 | 78 | 38 | 0.0003 | 0.000794 | 0.0002583 | 0.0008301 | 0.0800 | 0.2400 | both |
| onlinemind2web | gpt_4_1_2025_04_14default | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.1633 | -0.0167 | 54 | 89 | 39 | 9.999e-05 | 0.0005 | 1.165e-05 | 7.492e-05 | 0.1000 | 0.2567 | both |
| onlinemind2web | gpt_4_1_2025_04_14default | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.1800 | -0.0133 | 58 | 78 | 30 | 9.999e-05 | 0.0005 | 4.315e-06 | 3.236e-05 | 0.1167 | 0.2700 | both |
| swebench_verified_mini | claude_opus_4_1_20250805default | claude_sonnet_4_5_20250929default | hal_generalist | sweagent | 50 | 0.1800 | -0.0600 | 12 | 17 | 5 | 0.0171 | 0.0171 | 0.0169 | 0.0169 | 0.0600 | 0.4000 | both |


Full quartet table: `results/primary/q3b_quartets.csv`.


## 4. Q3 (latest)

### Q3a swaps

Every pair of systems with the same `model` and different `scaffold`, 2×2 on shared tasks, a = scaffold sorting first. Flip rate = (n10 + n01)/n with Wilson 95%; Δ = (n01 − n10)/n; p exact McNemar; BH over all swaps in the benchmark. Rule (a): BH q ≥ 0.05; (b): Wilson lower bound of the flip rate > 0.10; (c): that lower bound > the rerun Wilson upper bound (benchmark's own in §1 where it exists, else pooled).


| benchmark | model | a | b | n | n11 | n10 | n01 | n00 | flip | flip lo | flip hi | Δ | p | q | a | b | c | baseline hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| assistantbench | claude_3_7_sonnet_20250219default | browser-use | hal_generalist | 33 | 0 | 1 | 0 | 32 | 0.0303 | 0.0054 | 0.1532 | -0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_3_7_sonnet_20250219high | browser-use | hal_generalist | 33 | 0 | 0 | 1 | 32 | 0.0303 | 0.0054 | 0.1532 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_3_7_sonnet_20250219low | browser-use | hal_generalist | 33 | 1 | 2 | 0 | 30 | 0.0606 | 0.0168 | 0.1961 | -0.0606 | 0.5 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_opus_4_1default | browser-use | hal_generalist | 33 | 0 | 1 | 2 | 30 | 0.0909 | 0.0314 | 0.2357 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_opus_4_1high | browser-use | hal_generalist | 33 | 0 | 0 | 5 | 28 | 0.1515 | 0.0665 | 0.3092 | 0.1515 | 0.0625 | 0.75 | 1 | 0 | 0 | 0.1654 |
| assistantbench | deepseek_r1default | browser-use | hal_generalist | 33 | 0 | 0 | 0 | 33 | 0.0000 | 0.0000 | 0.1043 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | deepseek_v3default | browser-use | hal_generalist | 33 | 0 | 0 | 4 | 29 | 0.1212 | 0.0482 | 0.2733 | 0.1212 | 0.125 | 0.75 | 1 | 0 | 0 | 0.1654 |
| assistantbench | gemini_2_0_flashdefault | browser-use | hal_generalist | 33 | 0 | 0 | 1 | 32 | 0.0303 | 0.0054 | 0.1532 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | gpt_4_1_2025_04_14default | browser-use | hal_generalist | 33 | 1 | 1 | 2 | 29 | 0.0909 | 0.0314 | 0.2357 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | o4_mini_2025_04_16default | browser-use | hal_generalist | 33 | 0 | 2 | 1 | 30 | 0.0909 | 0.0314 | 0.2357 | -0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | o4_mini_2025_04_16high | browser-use | hal_generalist | 33 | 1 | 1 | 1 | 30 | 0.0606 | 0.0168 | 0.1961 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | o4_mini_2025_04_16low | browser-use | hal_generalist | 33 | 1 | 1 | 0 | 31 | 0.0303 | 0.0054 | 0.1532 | -0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| corebench_hard | claude_3_7_sonnet_20250219default | coreagent | hal_generalist | 45 | 8 | 8 | 2 | 27 | 0.2222 | 0.1254 | 0.3627 | -0.1333 | 0.1094 | 0.4541 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_3_7_sonnet_20250219high | coreagent | hal_generalist | 45 | 8 | 3 | 6 | 28 | 0.2000 | 0.1090 | 0.3382 | 0.0667 | 0.5078 | 0.73 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_3_7_sonnet_20250219low | coreagent | hal_generalist | 45 | 9 | 6 | 3 | 27 | 0.2000 | 0.1090 | 0.3382 | -0.0667 | 0.5078 | 0.73 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1default | claude_code | coreagent | 45 | 16 | 3 | 7 | 19 | 0.2222 | 0.1254 | 0.3627 | 0.0889 | 0.3438 | 0.6589 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1default | claude_code | hal_generalist | 45 | 11 | 8 | 5 | 21 | 0.2889 | 0.1773 | 0.4337 | -0.0667 | 0.5811 | 0.7861 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1default | coreagent | hal_generalist | 45 | 13 | 10 | 3 | 19 | 0.2889 | 0.1773 | 0.4337 | -0.1556 | 0.09229 | 0.4541 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1high | coreagent | hal_generalist | 45 | 9 | 10 | 6 | 20 | 0.3556 | 0.2322 | 0.5016 | -0.0889 | 0.4545 | 0.73 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | claude_opus_4_5_20251101default | coreagent | hal_generalist | 45 | 14 | 20 | 1 | 10 | 0.4667 | 0.3293 | 0.6092 | -0.4222 | 2.098e-05 | 0.0004826 | 0 | 1 | 1 | 0.1996 |
| corebench_hard | claude_opus_4_5_20251101high | coreagent | hal_generalist | 45 | 8 | 11 | 6 | 20 | 0.3778 | 0.2511 | 0.5237 | -0.1111 | 0.3323 | 0.6589 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | claude_sonnet_4_20250514default | claude_code | coreagent | 45 | 10 | 11 | 3 | 21 | 0.3111 | 0.1953 | 0.4567 | -0.1778 | 0.05737 | 0.4399 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_sonnet_4_5default | coreagent | hal_generalist | 45 | 9 | 8 | 6 | 22 | 0.3111 | 0.1953 | 0.4567 | -0.0444 | 0.7905 | 0.957 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_sonnet_4_5high | coreagent | hal_generalist | 45 | 9 | 11 | 4 | 21 | 0.3333 | 0.2136 | 0.4793 | -0.1556 | 0.1185 | 0.4541 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | deepseek_r1default | coreagent | hal_generalist | 45 | 0 | 2 | 1 | 42 | 0.0667 | 0.0229 | 0.1786 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | deepseek_v3default | coreagent | hal_generalist | 45 | 3 | 5 | 1 | 36 | 0.1333 | 0.0626 | 0.2618 | -0.0889 | 0.2188 | 0.6289 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | gemini_2_0_flashdefault | coreagent | hal_generalist | 45 | 1 | 4 | 1 | 39 | 0.1111 | 0.0484 | 0.2350 | -0.0667 | 0.375 | 0.6635 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | gemini_2_5_pro_preview_03_25default | coreagent | hal_generalist | 45 | 1 | 9 | 1 | 34 | 0.2222 | 0.1254 | 0.3627 | -0.1778 | 0.02148 | 0.2471 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | gemini_3_pro_previewdefault | coreagent | hal_generalist | 45 | 11 | 7 | 5 | 22 | 0.2667 | 0.1596 | 0.4104 | -0.0444 | 0.7744 | 0.957 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | gpt_4_1_2025_04_14default | coreagent | hal_generalist | 45 | 8 | 7 | 2 | 28 | 0.2000 | 0.1090 | 0.3382 | -0.1111 | 0.1797 | 0.5904 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | gpt_oss_120bdefault | coreagent | hal_generalist | 45 | 1 | 4 | 3 | 37 | 0.1556 | 0.0775 | 0.2878 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | gpt_oss_120bhigh | coreagent | hal_generalist | 45 | 1 | 4 | 3 | 37 | 0.1556 | 0.0775 | 0.2878 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | o3_2025_04_16default | coreagent | hal_generalist | 45 | 5 | 6 | 2 | 32 | 0.1778 | 0.0929 | 0.3133 | -0.0889 | 0.2891 | 0.6589 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | o4_mini_2025_04_16high | coreagent | hal_generalist | 45 | 9 | 3 | 7 | 26 | 0.2222 | 0.1254 | 0.3627 | 0.0889 | 0.3438 | 0.6589 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | o4_mini_2025_04_16low | coreagent | hal_generalist | 45 | 3 | 5 | 4 | 33 | 0.2000 | 0.1090 | 0.3382 | -0.0222 | 1 | 1 | 1 | 1 | 0 | 0.1996 |
| gaia | claude_3_7_sonnet_20250219default | hal_generalist | hf_open_deep_research | 165 | 49 | 44 | 12 | 60 | 0.3394 | 0.2715 | 0.4146 | -0.1939 | 2.088e-05 | 4.523e-05 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_3_7_sonnet_20250219high | hal_generalist | hf_open_deep_research | 165 | 46 | 60 | 13 | 46 | 0.4424 | 0.3688 | 0.5187 | -0.2848 | 2.307e-08 | 5.998e-08 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_opus_4_1default | hal_generalist | hf_open_deep_research | 165 | 36 | 70 | 6 | 53 | 0.4606 | 0.3863 | 0.5367 | -0.3879 | 6.312e-15 | 2.735e-14 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | 49 | 74 | 2 | 40 | 0.4606 | 0.3863 | 0.5367 | -0.4364 | 7.748e-20 | 1.007e-18 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_sonnet_4_5high | hal_generalist | hf_open_deep_research | 165 | 45 | 72 | 6 | 42 | 0.4727 | 0.3980 | 0.5487 | -0.4000 | 1.849e-15 | 1.202e-14 | 0 | 1 | 1 | 0.2238 |
| gaia | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 28 | 22 | 13 | 102 | 0.2121 | 0.1567 | 0.2807 | -0.0545 | 0.1755 | 0.2281 | 1 | 1 | 0 | 0.2238 |
| gaia | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 34 | 26 | 13 | 92 | 0.2364 | 0.1780 | 0.3067 | -0.0788 | 0.05325 | 0.07692 | 1 | 1 | 0 | 0.2238 |
| gaia | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 20 | 34 | 12 | 99 | 0.2788 | 0.2160 | 0.3516 | -0.1333 | 0.001641 | 0.003048 | 0 | 1 | 0 | 0.2238 |
| gaia | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 58 | 23 | 25 | 58 | 0.2927 | 0.2284 | 0.3664 | 0.0122 | 0.8854 | 0.8957 | 1 | 1 | 1 | 0.2238 |
| gaia | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 78 | 20 | 25 | 41 | 0.2744 | 0.2119 | 0.3473 | 0.0305 | 0.5515 | 0.6518 | 1 | 1 | 0 | 0.2238 |
| gaia | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | 26 | 50 | 4 | 84 | 0.3293 | 0.2620 | 0.4044 | -0.2805 | 3.803e-11 | 1.236e-10 | 0 | 1 | 1 | 0.2238 |
| gaia | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 62 | 28 | 30 | 45 | 0.3515 | 0.2828 | 0.4270 | 0.0121 | 0.8957 | 0.8957 | 1 | 1 | 1 | 0.2238 |
| gaia | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 56 | 40 | 23 | 45 | 0.3841 | 0.3132 | 0.4604 | -0.1037 | 0.04296 | 0.0698 | 1 | 1 | 1 | 0.2238 |
| onlinemind2web | claude_3_7_sonnet_20250219default | browser-use | seeact | 300 | 50 | 65 | 35 | 150 | 0.3333 | 0.2824 | 0.3885 | -0.1000 | 0.003518 | 0.007035 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | claude_3_7_sonnet_20250219high | browser-use | seeact | 300 | 52 | 66 | 39 | 143 | 0.3500 | 0.2982 | 0.4056 | -0.0900 | 0.01082 | 0.01803 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | claude_sonnet_4_20250514default | browser-use | seeact | 300 | 71 | 49 | 39 | 141 | 0.2933 | 0.2447 | 0.3472 | -0.0333 | 0.3374 | 0.4217 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | claude_sonnet_4_20250514high | browser-use | seeact | 300 | 68 | 50 | 42 | 140 | 0.3067 | 0.2572 | 0.3610 | -0.0267 | 0.4657 | 0.4657 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | gemini_2_0_flashdefault | browser-use | seeact | 300 | 50 | 37 | 30 | 183 | 0.2233 | 0.1799 | 0.2738 | -0.0233 | 0.4638 | 0.4657 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | gpt_4_1_2025_04_14default | browser-use | seeact | 300 | 58 | 51 | 33 | 158 | 0.2800 | 0.2322 | 0.3333 | -0.0600 | 0.06297 | 0.08996 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 62 | 34 | 65 | 139 | 0.3300 | 0.2792 | 0.3851 | 0.1033 | 0.002395 | 0.007035 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | o3_2025_04_16default | browser-use | seeact | 300 | 52 | 35 | 65 | 148 | 0.3333 | 0.2824 | 0.3885 | 0.1000 | 0.003518 | 0.007035 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | o4_mini_2025_04_16high | browser-use | seeact | 300 | 31 | 29 | 65 | 175 | 0.3133 | 0.2635 | 0.3679 | 0.1200 | 0.0002617 | 0.001308 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | o4_mini_2025_04_16low | browser-use | seeact | 300 | 30 | 25 | 65 | 180 | 0.3000 | 0.2509 | 0.3541 | 0.1333 | 2.966e-05 | 0.0002966 | 0 | 1 | 1 | 0.1646 |
| scicode | claude_3_7_sonnet_20250219default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 2 | 0 | 62 | 0.0312 | 0.0086 | 0.1070 | -0.0312 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnet_20250219default | hal_generalist | tool_calling_agent | 64 | 1 | 1 | 1 | 61 | 0.0312 | 0.0086 | 0.1070 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnet_20250219default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 0 | 2 | 63 | 0.0308 | 0.0085 | 0.1054 | 0.0308 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnet_20250219high | hal_generalist | scicode_zero_shot_agent_ | 65 | 0 | 2 | 2 | 61 | 0.0615 | 0.0242 | 0.1478 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnet_20250219high | hal_generalist | tool_calling_agent | 65 | 1 | 1 | 2 | 61 | 0.0462 | 0.0158 | 0.1271 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnet_20250219high | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 2 | 3 | 60 | 0.0769 | 0.0333 | 0.1678 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_r1default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0566 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_r1default | hal_generalist | tool_calling_agent | 65 | 0 | 0 | 0 | 65 | 0.0000 | 0.0000 | 0.0558 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_r1default | scicode_zero_shot_agent_ | tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0566 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_v3default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 2 | 62 | 0.0312 | 0.0086 | 0.1070 | 0.0312 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_v3default | hal_generalist | tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0566 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_v3default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 2 | 0 | 63 | 0.0308 | 0.0085 | 0.1054 | -0.0308 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gemini_2_0_flashdefault | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 1 | 63 | 0.0156 | 0.0028 | 0.0833 | 0.0156 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gemini_2_0_flashdefault | hal_generalist | tool_calling_agent | 64 | 0 | 0 | 1 | 63 | 0.0156 | 0.0028 | 0.0833 | 0.0156 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gemini_2_0_flashdefault | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 1 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0558 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gpt_4_1_2025_04_14default | hal_generalist | scicode_zero_shot_agent_ | 65 | 1 | 0 | 3 | 61 | 0.0462 | 0.0158 | 0.1271 | 0.0462 | 0.25 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gpt_4_1_2025_04_14default | hal_generalist | tool_calling_agent | 65 | 0 | 1 | 1 | 63 | 0.0308 | 0.0085 | 0.1054 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gpt_4_1_2025_04_14default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 4 | 1 | 60 | 0.0769 | 0.0333 | 0.1678 | -0.0462 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o3_2025_04_16default | hal_generalist | scicode_zero_shot_agent_ | 65 | 1 | 1 | 2 | 61 | 0.0462 | 0.0158 | 0.1271 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o3_2025_04_16default | hal_generalist | tool_calling_agent | 65 | 2 | 0 | 4 | 59 | 0.0615 | 0.0242 | 0.1478 | 0.0615 | 0.125 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o3_2025_04_16default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 2 | 1 | 4 | 58 | 0.0769 | 0.0333 | 0.1678 | 0.0462 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16default | hal_generalist | scicode_zero_shot_agent_ | 65 | 0 | 1 | 4 | 60 | 0.0769 | 0.0333 | 0.1678 | 0.0462 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16default | hal_generalist | tool_calling_agent | 65 | 0 | 1 | 2 | 62 | 0.0462 | 0.0158 | 0.1271 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 2 | 2 | 0 | 61 | 0.0308 | 0.0085 | 0.1054 | -0.0308 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16high | hal_generalist | scicode_zero_shot_agent_ | 63 | 0 | 1 | 4 | 58 | 0.0794 | 0.0344 | 0.1727 | 0.0476 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16high | hal_generalist | tool_calling_agent | 64 | 1 | 0 | 2 | 61 | 0.0312 | 0.0086 | 0.1070 | 0.0312 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16high | scicode_zero_shot_agent_ | tool_calling_agent | 64 | 2 | 2 | 1 | 59 | 0.0469 | 0.0161 | 0.1290 | -0.0156 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16low | hal_generalist | scicode_zero_shot_agent_ | 65 | 3 | 1 | 3 | 58 | 0.0615 | 0.0242 | 0.1478 | 0.0308 | 0.625 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16low | hal_generalist | tool_calling_agent | 65 | 2 | 2 | 1 | 60 | 0.0462 | 0.0158 | 0.1271 | -0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_mini_2025_04_16low | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 3 | 3 | 0 | 59 | 0.0462 | 0.0158 | 0.1271 | -0.0462 | 0.25 | 1 | 1 | 0 | 0 | 0.1678 |
| scienceagentbench | claude_3_7_sonnet_20250219default | hal_generalist | sab_selfdebug | 102 | 5 | 6 | 18 | 73 | 0.2353 | 0.1635 | 0.3263 | 0.1176 | 0.02266 | 0.03618 | 0 | 1 | 0 | 0.1646 |
| scienceagentbench | claude_3_7_sonnet_20250219high | hal_generalist | sab_selfdebug | 102 | 10 | 8 | 21 | 63 | 0.2843 | 0.2058 | 0.3784 | 0.1275 | 0.02412 | 0.03618 | 0 | 1 | 1 | 0.1646 |
| scienceagentbench | deepseek_v3default | hal_generalist | sab_selfdebug | 102 | 0 | 1 | 16 | 85 | 0.1667 | 0.1067 | 0.2508 | 0.1471 | 0.0002747 | 0.0008315 | 0 | 1 | 0 | 0.1646 |
| scienceagentbench | gpt_4_1_2025_04_14default | hal_generalist | sab_selfdebug | 102 | 4 | 3 | 21 | 74 | 0.2353 | 0.1635 | 0.3263 | 0.1765 | 0.0002772 | 0.0008315 | 0 | 1 | 0 | 0.1646 |
| scienceagentbench | o4_mini_2025_04_16high | hal_generalist | sab_selfdebug | 102 | 16 | 6 | 12 | 68 | 0.1765 | 0.1146 | 0.2618 | 0.0588 | 0.2379 | 0.2379 | 1 | 1 | 0 | 0.1646 |
| scienceagentbench | o4_mini_2025_04_16low | hal_generalist | sab_selfdebug | 102 | 13 | 7 | 15 | 67 | 0.2157 | 0.1470 | 0.3050 | 0.0784 | 0.1338 | 0.1606 | 1 | 1 | 0 | 0.1646 |
| swebench_verified_mini | claude_opus_4_1_20250805default | hal_generalist | sweagent | 50 | 24 | 2 | 10 | 14 | 0.2400 | 0.1430 | 0.3741 | 0.1600 | 0.03857 | 0.03857 | 0 | 1 | 0 | 0.2403 |
| swebench_verified_mini | claude_sonnet_4_5_20250929default | hal_generalist | sweagent | 50 | 17 | 0 | 17 | 16 | 0.3400 | 0.2244 | 0.4785 | 0.3400 | 1.526e-05 | 3.052e-05 | 0 | 1 | 0 | 0.2403 |
| taubench_airline | claude_opus_4_1default | hal_generalist | taubench_fewshot | 50 | 14 | 13 | 13 | 10 | 0.5200 | 0.3851 | 0.6520 | 0.0000 | 1 | 1 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1default | hal_generalist | taubench_toolcalling | 50 | 16 | 11 | 9 | 14 | 0.4000 | 0.2761 | 0.5382 | -0.0400 | 0.8238 | 0.8954 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1default | taubench_fewshot | taubench_toolcalling | 50 | 20 | 7 | 5 | 18 | 0.2400 | 0.1430 | 0.3741 | -0.0400 | 0.7744 | 0.8954 | 1 | 1 | 0 | 0.1646 |
| taubench_airline | claude_opus_4_1high | hal_generalist | taubench_fewshot | 50 | 12 | 4 | 19 | 15 | 0.4600 | 0.3297 | 0.5960 | 0.3000 | 0.002599 | 0.009284 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1high | hal_generalist | taubench_toolcalling | 50 | 11 | 5 | 15 | 19 | 0.4000 | 0.2761 | 0.5382 | 0.2000 | 0.04139 | 0.07391 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1high | taubench_fewshot | taubench_toolcalling | 50 | 22 | 9 | 4 | 15 | 0.2600 | 0.1587 | 0.3955 | -0.1000 | 0.2668 | 0.3706 | 1 | 1 | 0 | 0.1646 |
| taubench_airline | claude_opus_4_20250514default | hal_generalist | taubench_fewshot | 50 | 14 | 8 | 14 | 14 | 0.4400 | 0.3116 | 0.5769 | 0.1200 | 0.2863 | 0.3767 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_20250514high | hal_generalist | taubench_fewshot | 50 | 18 | 4 | 15 | 13 | 0.3800 | 0.2586 | 0.5185 | 0.2200 | 0.01921 | 0.04803 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | deepseek_r1default | hal_generalist | taubench_fewshot | 50 | 3 | 2 | 15 | 30 | 0.3400 | 0.2244 | 0.4785 | 0.2600 | 0.00235 | 0.009284 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | deepseek_r1default | hal_generalist | taubench_toolcalling | 50 | 3 | 2 | 15 | 30 | 0.3400 | 0.2244 | 0.4785 | 0.2600 | 0.00235 | 0.009284 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | deepseek_r1default | taubench_fewshot | taubench_toolcalling | 50 | 12 | 6 | 6 | 26 | 0.2400 | 0.1430 | 0.3741 | 0.0000 | 1 | 1 | 1 | 1 | 0 | 0.1646 |
| taubench_airline | deepseek_v3default | hal_generalist | taubench_fewshot | 50 | 5 | 4 | 12 | 29 | 0.3200 | 0.2076 | 0.4581 | 0.1600 | 0.07681 | 0.128 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | gemini_2_0_flashdefault | hal_generalist | taubench_fewshot | 50 | 5 | 6 | 17 | 22 | 0.4600 | 0.3297 | 0.5960 | 0.2200 | 0.03469 | 0.07227 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_4_1_2025_04_14default | hal_generalist | taubench_fewshot | 50 | 5 | 3 | 23 | 19 | 0.5200 | 0.3851 | 0.6520 | 0.4000 | 8.798e-05 | 0.0011 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_4_1_2025_04_14default | hal_generalist | taubench_toolcalling | 50 | 5 | 3 | 13 | 29 | 0.3200 | 0.2076 | 0.4581 | 0.2000 | 0.02127 | 0.04834 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_4_1_2025_04_14default | taubench_fewshot | taubench_toolcalling | 50 | 13 | 15 | 5 | 17 | 0.4000 | 0.2761 | 0.5382 | -0.2000 | 0.04139 | 0.07391 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_5high | hal_generalist | taubench_fewshot | 50 | 13 | 2 | 13 | 22 | 0.3000 | 0.1910 | 0.4375 | 0.2200 | 0.007385 | 0.02051 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_5minimal | hal_generalist | taubench_fewshot | 50 | 9 | 10 | 16 | 15 | 0.5200 | 0.3851 | 0.6520 | 0.1200 | 0.3269 | 0.4087 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | o3_2025_04_16default | hal_generalist | taubench_fewshot | 50 | 7 | 3 | 17 | 23 | 0.4000 | 0.2761 | 0.5382 | 0.2800 | 0.002577 | 0.009284 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16high | hal_generalist | taubench_fewshot | 50 | 6 | 3 | 24 | 17 | 0.5400 | 0.4040 | 0.6703 | 0.4200 | 4.923e-05 | 0.0011 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16high | hal_generalist | taubench_toolcalling | 50 | 6 | 3 | 22 | 19 | 0.5000 | 0.3664 | 0.6336 | 0.3800 | 0.0001565 | 0.001304 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16high | taubench_fewshot | taubench_toolcalling | 50 | 21 | 9 | 7 | 13 | 0.3200 | 0.2076 | 0.4581 | -0.0400 | 0.8036 | 0.8954 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16low | hal_generalist | taubench_fewshot | 50 | 7 | 4 | 17 | 22 | 0.4200 | 0.2937 | 0.5577 | 0.2600 | 0.007197 | 0.02051 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16low | hal_generalist | taubench_toolcalling | 50 | 4 | 7 | 14 | 25 | 0.4200 | 0.2937 | 0.5577 | 0.1400 | 0.1892 | 0.2957 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | o4_mini_2025_04_16low | taubench_fewshot | taubench_toolcalling | 50 | 13 | 11 | 5 | 21 | 0.3200 | 0.2076 | 0.4581 | -0.1200 | 0.2101 | 0.309 | 1 | 1 | 1 | 0.1646 |
| usaco | gpt_4_1_2025_04_14default | hal_generalist | usaco_episodic_semantic | 307 | 63 | 15 | 75 | 154 | 0.2932 | 0.2450 | 0.3464 | 0.1954 | 9.176e-11 | 9.176e-11 | 0 | 1 | 1 | 0.1361 |


Counts: assistantbench: (a)+(b) = 0, (a)+(b)+(c) = 0 of 12 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only); corebench_hard: (a)+(b) = 16, (a)+(b)+(c) = 3 of 23 (0 on the pooled bound; 7 with the baseline excluding config-change pairs; 0 with clean-id pairs only); gaia: (a)+(b) = 6, (a)+(b)+(c) = 3 of 13 (0 on the pooled bound; 2 with the baseline excluding config-change pairs; 2 with clean-id pairs only); onlinemind2web: (a)+(b) = 4, (a)+(b)+(c) = 4 of 10 (4 on the pooled bound; 4 with the baseline excluding config-change pairs; 3 with clean-id pairs only); scicode: (a)+(b) = 0, (a)+(b)+(c) = 0 of 30 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only); scienceagentbench: (a)+(b) = 2, (a)+(b)+(c) = 0 of 6 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only); swebench_verified_mini: (a)+(b) = 0, (a)+(b)+(c) = 0 of 2 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only); taubench_airline: (a)+(b) = 14, (a)+(b)+(c) = 11 of 25 (11 on the pooled bound; 11 with the baseline excluding config-change pairs; 8 with clean-id pairs only); usaco: (a)+(b) = 0, (a)+(b)+(c) = 0 of 1 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only)


### Q3b quartets

For every scaffold pair (a1 < a2) and every pair of models (m1 < m2) run under both: Δ_a = mean over the four-way shared tasks of (y_m1a − y_m2a). Tier 1: Δ_a1 · Δ_a2 < 0. Tier 2: the BH-all-pairs verdict of (m1a1 vs m2a1) differs from that of (m1a2 vs m2a2) in {m1 higher, m2 higher, unchanged}. Tier 3: permutation BH q < 0.05 and bootstrap interval excludes 0 (§0).


| benchmark | quartets | Tier 1 | ties | Tier 2 | sig→unch | unch→sig | opposite | Tier 3 perm gate | Tier 3 sign gate | both | perm BH only | sign BH only | boot only | perm=sign @0.05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| assistantbench | 66 | 21 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13 | 66 |
| corebench_hard | 191 | 27 | 19 | 54 | 32 | 22 | 0 | 7 | 8 | 7 | 7 | 8 | 29 | 188 |
| gaia | 78 | 31 | 2 | 45 | 16 | 19 | 10 | 47 | 46 | 46 | 47 | 46 | 50 | 76 |
| onlinemind2web | 45 | 19 | 4 | 28 | 18 | 8 | 2 | 24 | 24 | 24 | 24 | 24 | 24 | 45 |
| scicode | 135 | 23 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 135 |
| scienceagentbench | 15 | 3 | 1 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| swebench_verified_mini | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| taubench_airline | 108 | 28 | 11 | 25 | 21 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 105 |
| usaco | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |


Quartets on which the two gates disagree:

| benchmark | m1 | m2 | a1 | a2 | n | D>0 | D<0 | p perm | q perm | p sign | q sign | boot lo | boot hi | passes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| corebench_hard | claude_3_7_sonnet_20250219low | claude_opus_4_5_20251101default | coreagent | hal_generalist | 45 | 2 | 18 | 0.0026 | 0.06207 | 0.0004025 | 0.01554 | -0.5339 | -0.1556 | sign only |
| gaia | gpt_5_2025_08_07default | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 163 | 27 | 46 | 0.0268 | 0.04447 | 0.03442 | 0.05593 | -0.2393 | -0.0184 | perm only |


Tier 3 quartets under either gate (79), with D sums so the sign test can be checked by hand:


| benchmark | m1 | m2 | a1 | a2 | n | Δ_a1 | Δ_a2 | ΣD | D>0 | D<0 | p perm | q perm | p sign | q sign | boot lo | boot hi | gates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| corebench_hard | claude_3_7_sonnet_20250219high | claude_opus_4_5_20251101default | coreagent | hal_generalist | 45 | -0.5111 | -0.0222 | -22 | 3 | 22 | 0.0004 | 0.02546 | 0.0001565 | 0.009965 | -0.6889 | -0.2889 | both |
| corebench_hard | claude_3_7_sonnet_20250219low | claude_opus_4_5_20251101default | coreagent | hal_generalist | 45 | -0.4222 | -0.0667 | -16 | 2 | 18 | 0.0026 | 0.06207 | 0.0004025 | 0.01554 | -0.5339 | -0.1556 | sign |
| corebench_hard | claude_opus_4_5_20251101default | deepseek_r1default | coreagent | hal_generalist | 45 | 0.7111 | 0.3111 | 18 | 18 | 1 | 9.999e-05 | 0.009549 | 7.629e-05 | 0.009905 | 0.2444 | 0.5778 | both |
| corebench_hard | claude_opus_4_5_20251101default | gemini_2_0_flashdefault | coreagent | hal_generalist | 45 | 0.6444 | 0.2889 | 16 | 19 | 3 | 0.0009999 | 0.02728 | 0.0008554 | 0.02334 | 0.1778 | 0.5333 | both |
| corebench_hard | claude_opus_4_5_20251101default | gpt_oss_120bdefault | coreagent | hal_generalist | 45 | 0.6444 | 0.2444 | 18 | 20 | 3 | 0.0006999 | 0.02728 | 0.0004883 | 0.01554 | 0.2222 | 0.5778 | both |
| corebench_hard | claude_opus_4_5_20251101default | gpt_oss_120bhigh | coreagent | hal_generalist | 45 | 0.6444 | 0.2444 | 18 | 20 | 3 | 0.0009999 | 0.02728 | 0.0004883 | 0.01554 | 0.2222 | 0.5778 | both |
| corebench_hard | claude_opus_4_5_20251101default | o4_mini_2025_04_16high | coreagent | hal_generalist | 45 | 0.4889 | -0.0222 | 23 | 25 | 4 | 9.999e-05 | 0.009549 | 0.0001037 | 0.009905 | 0.2889 | 0.7111 | both |
| corebench_hard | claude_opus_4_5_20251101default | o4_mini_2025_04_16low | coreagent | hal_generalist | 45 | 0.5778 | 0.1778 | 18 | 20 | 4 | 0.0008999 | 0.02728 | 0.001544 | 0.03686 | 0.2000 | 0.6000 | both |
| gaia | claude_3_7_sonnet_20250219default | claude_opus_4_1default | hal_generalist | hf_open_deep_research | 165 | -0.0788 | 0.1152 | -32 | 30 | 58 | 0.0025 | 0.00527 | 0.003747 | 0.00769 | -0.3152 | -0.0727 | both |
| gaia | claude_3_7_sonnet_20250219default | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | -0.1818 | 0.0606 | -40 | 25 | 59 | 9.999e-05 | 0.0002516 | 0.0002665 | 0.0006298 | -0.3515 | -0.1273 | both |
| gaia | claude_3_7_sonnet_20250219default | claude_sonnet_4_5high | hal_generalist | hf_open_deep_research | 165 | -0.1455 | 0.0606 | -34 | 28 | 58 | 0.0022 | 0.004766 | 0.001606 | 0.003479 | -0.3333 | -0.0788 | both |
| gaia | claude_3_7_sonnet_20250219default | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.2606 | 0.1212 | 23 | 41 | 20 | 0.0125 | 0.02267 | 0.009853 | 0.01787 | 0.0364 | 0.2424 | both |
| gaia | claude_3_7_sonnet_20250219default | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 0.0671 | -0.1402 | 34 | 54 | 23 | 0.0006999 | 0.001654 | 0.0005388 | 0.001236 | 0.0915 | 0.3171 | both |
| gaia | claude_3_7_sonnet_20250219default | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | -0.0305 | -0.2561 | 37 | 52 | 19 | 9.999e-05 | 0.0002516 | 0.0001123 | 0.0002919 | 0.1098 | 0.3354 | both |
| gaia | claude_3_7_sonnet_20250219default | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 0.0182 | -0.1879 | 34 | 56 | 26 | 0.0013 | 0.002982 | 0.00122 | 0.00272 | 0.0848 | 0.3273 | both |
| gaia | claude_3_7_sonnet_20250219high | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | -0.1030 | 0.0485 | -25 | 32 | 53 | 0.0172 | 0.02998 | 0.02946 | 0.04995 | -0.2727 | -0.0303 | both |
| gaia | claude_3_7_sonnet_20250219high | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.3394 | 0.1091 | 38 | 61 | 24 | 0.0002 | 0.0004875 | 7.396e-05 | 0.0001989 | 0.1152 | 0.3455 | both |
| gaia | claude_3_7_sonnet_20250219high | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.2788 | 0.0727 | 34 | 56 | 22 | 0.0014 | 0.00312 | 0.0001495 | 0.0003761 | 0.0848 | 0.3273 | both |
| gaia | claude_3_7_sonnet_20250219high | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.3152 | 0.1636 | 25 | 61 | 33 | 0.0264 | 0.04447 | 0.005078 | 0.01016 | 0.0242 | 0.2788 | both |
| gaia | claude_3_7_sonnet_20250219high | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 0.1463 | -0.1524 | 49 | 64 | 22 | 9.999e-05 | 0.0002516 | 6.544e-06 | 2.32e-05 | 0.1707 | 0.4268 | both |
| gaia | claude_3_7_sonnet_20250219high | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 0.0488 | -0.2683 | 52 | 67 | 22 | 9.999e-05 | 0.0002516 | 1.9e-06 | 7.799e-06 | 0.1951 | 0.4390 | both |
| gaia | claude_3_7_sonnet_20250219high | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 0.0970 | -0.2000 | 49 | 70 | 25 | 9.999e-05 | 0.0002516 | 4.271e-06 | 1.586e-05 | 0.1697 | 0.4242 | both |
| gaia | claude_3_7_sonnet_20250219high | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 0.0610 | -0.1220 | 30 | 53 | 28 | 0.0036 | 0.007389 | 0.007276 | 0.01419 | 0.0671 | 0.2988 | both |
| gaia | claude_opus_4_1default | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.3394 | 0.0061 | 55 | 62 | 11 | 9.999e-05 | 0.0002516 | 9.089e-10 | 8.862e-09 | 0.2364 | 0.4303 | both |
| gaia | claude_opus_4_1default | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.2788 | -0.0303 | 51 | 62 | 16 | 9.999e-05 | 0.0002516 | 1.513e-07 | 7.867e-07 | 0.2000 | 0.4182 | both |
| gaia | claude_opus_4_1default | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.3152 | 0.0606 | 42 | 61 | 22 | 9.999e-05 | 0.0002516 | 2.181e-05 | 6.542e-05 | 0.1455 | 0.3636 | both |
| gaia | claude_opus_4_1default | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 0.1463 | -0.2561 | 66 | 71 | 16 | 9.999e-05 | 0.0002516 | 1.957e-09 | 1.526e-08 | 0.2866 | 0.5183 | both |
| gaia | claude_opus_4_1default | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 0.0488 | -0.3720 | 69 | 75 | 16 | 9.999e-05 | 0.0002516 | 2.652e-10 | 3.447e-09 | 0.3049 | 0.5366 | both |
| gaia | claude_opus_4_1default | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 0.0970 | -0.3030 | 66 | 76 | 22 | 9.999e-05 | 0.0002516 | 3.896e-08 | 2.171e-07 | 0.2667 | 0.5273 | both |
| gaia | claude_opus_4_1default | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 0.0549 | -0.2256 | 46 | 59 | 24 | 9.999e-05 | 0.0002516 | 0.0001546 | 0.0003767 | 0.1585 | 0.4024 | both |
| gaia | claude_sonnet_4_5default | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.4424 | 0.0606 | 63 | 68 | 9 | 9.999e-05 | 0.0002516 | 2.449e-12 | 9.55e-11 | 0.2848 | 0.4788 | both |
| gaia | claude_sonnet_4_5default | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.3818 | 0.0242 | 59 | 66 | 14 | 9.999e-05 | 0.0002516 | 3.137e-09 | 2.224e-08 | 0.2485 | 0.4667 | both |
| gaia | claude_sonnet_4_5default | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.4182 | 0.1152 | 50 | 67 | 21 | 9.999e-05 | 0.0002516 | 9.203e-07 | 4.486e-06 | 0.1939 | 0.4121 | both |
| gaia | claude_sonnet_4_5default | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 0.2500 | -0.2012 | 74 | 72 | 11 | 9.999e-05 | 0.0002516 | 3.918e-12 | 1.019e-10 | 0.3415 | 0.5610 | both |
| gaia | claude_sonnet_4_5default | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 0.1524 | -0.3171 | 77 | 79 | 13 | 9.999e-05 | 0.0002516 | 1.073e-12 | 8.372e-11 | 0.3596 | 0.5793 | both |
| gaia | claude_sonnet_4_5default | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | 0.2805 | 0.1280 | 25 | 47 | 21 | 0.006399 | 0.01217 | 0.002186 | 0.004609 | 0.0488 | 0.2561 | both |
| gaia | claude_sonnet_4_5default | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 0.2000 | -0.2485 | 74 | 82 | 19 | 9.999e-05 | 0.0002516 | 1.659e-10 | 2.588e-09 | 0.3273 | 0.5697 | both |
| gaia | claude_sonnet_4_5default | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 0.1585 | -0.1768 | 55 | 65 | 20 | 9.999e-05 | 0.0002516 | 1.03e-06 | 4.725e-06 | 0.2134 | 0.4573 | both |
| gaia | claude_sonnet_4_5high | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.4061 | 0.0606 | 57 | 66 | 12 | 9.999e-05 | 0.0002516 | 3.486e-10 | 3.884e-09 | 0.2485 | 0.4424 | both |
| gaia | claude_sonnet_4_5high | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.3455 | 0.0242 | 53 | 60 | 13 | 9.999e-05 | 0.0002516 | 2.307e-08 | 1.384e-07 | 0.2182 | 0.4242 | both |
| gaia | claude_sonnet_4_5high | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.3818 | 0.1152 | 44 | 67 | 24 | 9.999e-05 | 0.0002516 | 7.349e-06 | 2.491e-05 | 0.1515 | 0.3758 | both |
| gaia | claude_sonnet_4_5high | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 0.2134 | -0.2012 | 68 | 75 | 19 | 9.999e-05 | 0.0002516 | 4.818e-09 | 3.132e-08 | 0.2927 | 0.5366 | both |
| gaia | claude_sonnet_4_5high | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 0.1159 | -0.3171 | 71 | 78 | 14 | 9.999e-05 | 0.0002516 | 6.162e-12 | 1.202e-10 | 0.3171 | 0.5488 | both |
| gaia | claude_sonnet_4_5high | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 0.1636 | -0.2485 | 68 | 77 | 19 | 9.999e-05 | 0.0002516 | 1.862e-09 | 1.526e-08 | 0.2848 | 0.5395 | both |
| gaia | claude_sonnet_4_5high | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 0.1220 | -0.1768 | 49 | 59 | 21 | 9.999e-05 | 0.0002516 | 2.529e-05 | 7.306e-05 | 0.1707 | 0.4207 | both |
| gaia | deepseek_r1default | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | -0.1585 | 0.0671 | -37 | 13 | 48 | 9.999e-05 | 0.0002516 | 7.665e-06 | 2.491e-05 | -0.3232 | -0.1280 | both |
| gaia | deepseek_v3default | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | -0.0976 | 0.1037 | -33 | 17 | 50 | 9.999e-05 | 0.0002516 | 6.738e-05 | 0.0001877 | -0.2988 | -0.1037 | both |
| gaia | gemini_2_0_flashdefault | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | -0.1707 | -0.3171 | 24 | 48 | 25 | 0.0173 | 0.02998 | 0.009542 | 0.01772 | 0.0305 | 0.2561 | both |
| gaia | gemini_2_0_flashdefault | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | -0.2683 | -0.4329 | 27 | 47 | 26 | 0.005499 | 0.011 | 0.01862 | 0.033 | 0.0549 | 0.2744 | both |
| gaia | gemini_2_0_flashdefault | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | -0.1341 | 0.0122 | -24 | 21 | 43 | 0.005699 | 0.01111 | 0.008147 | 0.0155 | -0.2439 | -0.0488 | both |
| gaia | gpt_4_1_2025_04_14default | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 163 | 0.0307 | 0.3252 | -48 | 17 | 57 | 9.999e-05 | 0.0002516 | 3.397e-06 | 1.325e-05 | -0.4049 | -0.1840 | both |
| gaia | gpt_5_2025_08_07default | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 163 | 0.1350 | 0.4479 | -51 | 18 | 61 | 9.999e-05 | 0.0002516 | 1.27e-06 | 5.502e-06 | -0.4233 | -0.2025 | both |
| gaia | gpt_5_2025_08_07default | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 163 | 0.0123 | 0.1411 | -21 | 27 | 46 | 0.0268 | 0.04447 | 0.03442 | 0.05593 | -0.2393 | -0.0184 | perm |
| gaia | o3_mini_2025_01_31high | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 164 | -0.0793 | -0.3720 | 48 | 68 | 25 | 9.999e-05 | 0.0002516 | 9.376e-06 | 2.925e-05 | 0.1707 | 0.4146 | both |
| gaia | o3_mini_2025_01_31high | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 163 | -0.1227 | -0.3006 | 29 | 54 | 32 | 0.006699 | 0.01244 | 0.02298 | 0.03984 | 0.0552 | 0.3006 | both |
| onlinemind2web | claude_3_7_sonnet_20250219default | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 0.0633 | -0.1400 | 61 | 86 | 34 | 9.999e-05 | 0.0005 | 2.275e-06 | 2.129e-05 | 0.1233 | 0.2867 | both |
| onlinemind2web | claude_3_7_sonnet_20250219default | o3_2025_04_16default | browser-use | seeact | 300 | 0.0933 | -0.1067 | 60 | 88 | 41 | 9.999e-05 | 0.0005 | 4.27e-05 | 0.0002135 | 0.1167 | 0.2833 | both |
| onlinemind2web | claude_3_7_sonnet_20250219default | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.1833 | -0.0367 | 66 | 88 | 34 | 9.999e-05 | 0.0005 | 1.082e-06 | 2.129e-05 | 0.1367 | 0.3001 | both |
| onlinemind2web | claude_3_7_sonnet_20250219default | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.2000 | -0.0333 | 70 | 89 | 34 | 9.999e-05 | 0.0005 | 7.432e-07 | 2.129e-05 | 0.1500 | 0.3200 | both |
| onlinemind2web | claude_3_7_sonnet_20250219high | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 0.0733 | -0.1200 | 58 | 88 | 44 | 0.0002 | 0.0005999 | 0.0001602 | 0.0005888 | 0.1100 | 0.2800 | both |
| onlinemind2web | claude_3_7_sonnet_20250219high | o3_2025_04_16default | browser-use | seeact | 300 | 0.1033 | -0.0867 | 57 | 90 | 44 | 0.0002 | 0.0005999 | 8.745e-05 | 0.0003578 | 0.1000 | 0.2800 | both |
| onlinemind2web | claude_3_7_sonnet_20250219high | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.1933 | -0.0167 | 63 | 89 | 36 | 9.999e-05 | 0.0005 | 2.366e-06 | 2.129e-05 | 0.1267 | 0.2967 | both |
| onlinemind2web | claude_3_7_sonnet_20250219high | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.2100 | -0.0133 | 67 | 91 | 37 | 9.999e-05 | 0.0005 | 2.006e-06 | 2.129e-05 | 0.1400 | 0.3067 | both |
| onlinemind2web | claude_sonnet_4_20250514default | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 0.0800 | -0.0567 | 41 | 79 | 45 | 0.0011 | 0.002605 | 0.002888 | 0.006499 | 0.0567 | 0.2167 | both |
| onlinemind2web | claude_sonnet_4_20250514default | o3_2025_04_16default | browser-use | seeact | 300 | 0.1100 | -0.0233 | 40 | 80 | 46 | 0.0021 | 0.0045 | 0.003126 | 0.006698 | 0.0533 | 0.2133 | both |
| onlinemind2web | claude_sonnet_4_20250514default | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.2000 | 0.0467 | 46 | 78 | 39 | 0.0002 | 0.0005999 | 0.0003962 | 0.001189 | 0.0733 | 0.2367 | both |
| onlinemind2web | claude_sonnet_4_20250514default | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.2167 | 0.0500 | 50 | 76 | 34 | 0.0002 | 0.0005999 | 7.693e-05 | 0.0003462 | 0.0933 | 0.2400 | both |
| onlinemind2web | claude_sonnet_4_20250514high | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 0.0733 | -0.0567 | 39 | 82 | 51 | 0.0047 | 0.009195 | 0.00903 | 0.01767 | 0.0433 | 0.2167 | both |
| onlinemind2web | claude_sonnet_4_20250514high | o3_2025_04_16default | browser-use | seeact | 300 | 0.1033 | -0.0233 | 38 | 81 | 50 | 0.005 | 0.009374 | 0.008511 | 0.01741 | 0.0433 | 0.2100 | both |
| onlinemind2web | claude_sonnet_4_20250514high | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.1933 | 0.0467 | 44 | 78 | 44 | 0.0005 | 0.00125 | 0.002662 | 0.006305 | 0.0667 | 0.2267 | both |
| onlinemind2web | claude_sonnet_4_20250514high | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.2100 | 0.0500 | 48 | 79 | 42 | 0.0002 | 0.0005999 | 0.000983 | 0.002765 | 0.0767 | 0.2433 | both |
| onlinemind2web | gemini_2_0_flashdefault | gpt_5_2025_08_07medium | browser-use | seeact | 300 | -0.0300 | -0.1567 | 38 | 74 | 39 | 0.0022 | 0.0045 | 0.001278 | 0.003382 | 0.0500 | 0.2033 | both |
| onlinemind2web | gemini_2_0_flashdefault | o3_2025_04_16default | browser-use | seeact | 300 | 0.0000 | -0.1233 | 37 | 67 | 42 | 0.002 | 0.0045 | 0.02109 | 0.03954 | 0.0500 | 0.2000 | both |
| onlinemind2web | gemini_2_0_flashdefault | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.0900 | -0.0533 | 43 | 72 | 38 | 0.0003 | 0.000794 | 0.001533 | 0.003833 | 0.0667 | 0.2200 | both |
| onlinemind2web | gemini_2_0_flashdefault | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.1067 | -0.0500 | 47 | 69 | 28 | 9.999e-05 | 0.0005 | 3.804e-05 | 0.0002135 | 0.0833 | 0.2300 | both |
| onlinemind2web | gpt_4_1_2025_04_14default | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 0.0433 | -0.1200 | 49 | 85 | 42 | 0.0002 | 0.0005999 | 0.0001701 | 0.0005888 | 0.0800 | 0.2467 | both |
| onlinemind2web | gpt_4_1_2025_04_14default | o3_2025_04_16default | browser-use | seeact | 300 | 0.0733 | -0.0867 | 48 | 78 | 38 | 0.0003 | 0.000794 | 0.0002583 | 0.0008301 | 0.0800 | 0.2400 | both |
| onlinemind2web | gpt_4_1_2025_04_14default | o4_mini_2025_04_16high | browser-use | seeact | 300 | 0.1633 | -0.0167 | 54 | 89 | 39 | 9.999e-05 | 0.0005 | 1.165e-05 | 7.492e-05 | 0.1000 | 0.2567 | both |
| onlinemind2web | gpt_4_1_2025_04_14default | o4_mini_2025_04_16low | browser-use | seeact | 300 | 0.1800 | -0.0133 | 58 | 78 | 30 | 9.999e-05 | 0.0005 | 4.315e-06 | 3.236e-05 | 0.1167 | 0.2700 | both |


Full quartet table: `results/latest/q3b_quartets.csv`.


## 4. Q3 (primary, alias groups merged)

### Q3a swaps

Every pair of systems with the same `model` after stripping a trailing `_YYYYMMDD` / `_YYYY_MM_DD` / `_001` from the stem before the effort suffix and different `scaffold`, 2×2 on shared tasks, a = scaffold sorting first. Flip rate = (n10 + n01)/n with Wilson 95%; Δ = (n01 − n10)/n; p exact McNemar; BH over all swaps in the benchmark. Rule (a): BH q ≥ 0.05; (b): Wilson lower bound of the flip rate > 0.10; (c): that lower bound > the rerun Wilson upper bound (benchmark's own in §1 where it exists, else pooled).


| benchmark | model | a | b | n | n11 | n10 | n01 | n00 | flip | flip lo | flip hi | Δ | p | q | a | b | c | baseline hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| assistantbench | claude_3_7_sonnetdefault | browser-use | hal_generalist | 33 | 0 | 1 | 0 | 32 | 0.0303 | 0.0054 | 0.1532 | -0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_3_7_sonnethigh | browser-use | hal_generalist | 33 | 0 | 0 | 1 | 32 | 0.0303 | 0.0054 | 0.1532 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_3_7_sonnetlow | browser-use | hal_generalist | 33 | 1 | 2 | 0 | 30 | 0.0606 | 0.0168 | 0.1961 | -0.0606 | 0.5 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_opus_4_1default | browser-use | hal_generalist | 33 | 0 | 1 | 2 | 30 | 0.0909 | 0.0314 | 0.2357 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | claude_opus_4_1high | browser-use | hal_generalist | 33 | 0 | 0 | 2 | 31 | 0.0606 | 0.0168 | 0.1961 | 0.0606 | 0.5 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | deepseek_r1default | browser-use | hal_generalist | 33 | 0 | 0 | 0 | 33 | 0.0000 | 0.0000 | 0.1043 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | deepseek_v3default | browser-use | hal_generalist | 33 | 0 | 0 | 4 | 29 | 0.1212 | 0.0482 | 0.2733 | 0.1212 | 0.125 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | gemini_2_0_flashdefault | browser-use | hal_generalist | 33 | 0 | 0 | 1 | 32 | 0.0303 | 0.0054 | 0.1532 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | gpt_4_1default | browser-use | hal_generalist | 33 | 1 | 1 | 2 | 29 | 0.0909 | 0.0314 | 0.2357 | 0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | o4_minidefault | browser-use | hal_generalist | 33 | 0 | 2 | 1 | 30 | 0.0909 | 0.0314 | 0.2357 | -0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | o4_minihigh | browser-use | hal_generalist | 33 | 1 | 1 | 1 | 30 | 0.0606 | 0.0168 | 0.1961 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| assistantbench | o4_minilow | browser-use | hal_generalist | 33 | 1 | 1 | 0 | 31 | 0.0303 | 0.0054 | 0.1532 | -0.0303 | 1 | 1 | 1 | 0 | 0 | 0.1654 |
| corebench_hard | claude_3_7_sonnetdefault | coreagent | hal_generalist | 45 | 2 | 14 | 2 | 27 | 0.3556 | 0.2322 | 0.5016 | -0.2667 | 0.004181 | 0.03031 | 0 | 1 | 1 | 0.1996 |
| corebench_hard | claude_3_7_sonnetdefault | coreagent | hal_generalist | 45 | 9 | 7 | 5 | 24 | 0.2667 | 0.1596 | 0.4104 | -0.0444 | 0.7744 | 0.9552 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_3_7_sonnethigh | coreagent | hal_generalist | 45 | 8 | 3 | 6 | 28 | 0.2000 | 0.1090 | 0.3382 | 0.0667 | 0.5078 | 0.7751 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_3_7_sonnethigh | coreagent | hal_generalist | 45 | 8 | 3 | 9 | 25 | 0.2667 | 0.1596 | 0.4104 | 0.1333 | 0.146 | 0.3849 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_3_7_sonnetlow | coreagent | hal_generalist | 45 | 9 | 6 | 3 | 27 | 0.2000 | 0.1090 | 0.3382 | -0.0667 | 0.5078 | 0.7751 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1default | claude_code | coreagent | 45 | 16 | 3 | 7 | 19 | 0.2222 | 0.1254 | 0.3627 | 0.0889 | 0.3438 | 0.6646 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1default | claude_code | hal_generalist | 45 | 11 | 8 | 5 | 21 | 0.2889 | 0.1773 | 0.4337 | -0.0667 | 0.5811 | 0.8425 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1default | coreagent | hal_generalist | 45 | 13 | 10 | 3 | 19 | 0.2889 | 0.1773 | 0.4337 | -0.1556 | 0.09229 | 0.2974 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_1high | coreagent | hal_generalist | 45 | 9 | 10 | 6 | 20 | 0.3556 | 0.2322 | 0.5016 | -0.0889 | 0.4545 | 0.7751 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | claude_opus_4_5default | coreagent | hal_generalist | 45 | 11 | 8 | 4 | 22 | 0.2667 | 0.1596 | 0.4104 | -0.0889 | 0.3877 | 0.7027 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_opus_4_5default | coreagent | claude_code | 45 | 16 | 3 | 19 | 7 | 0.4889 | 0.3496 | 0.6300 | 0.3556 | 0.0008554 | 0.00944 | 0 | 1 | 1 | 0.1996 |
| corebench_hard | claude_opus_4_5default | hal_generalist | claude_code | 45 | 14 | 1 | 21 | 9 | 0.4889 | 0.3496 | 0.6300 | 0.4444 | 1.097e-05 | 0.0003181 | 0 | 1 | 1 | 0.1996 |
| corebench_hard | claude_opus_4_5high | coreagent | hal_generalist | 45 | 8 | 11 | 6 | 20 | 0.3778 | 0.2511 | 0.5237 | -0.1111 | 0.3323 | 0.6646 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | claude_sonnet_4default | claude_code | coreagent | 45 | 10 | 11 | 3 | 21 | 0.3111 | 0.1953 | 0.4567 | -0.1778 | 0.05737 | 0.208 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_sonnet_4_5default | claude_code | coreagent | 45 | 13 | 15 | 4 | 13 | 0.4222 | 0.2897 | 0.5670 | -0.2444 | 0.01921 | 0.08901 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | claude_sonnet_4_5default | claude_code | hal_generalist | 45 | 14 | 14 | 1 | 16 | 0.3333 | 0.2136 | 0.4793 | -0.2889 | 0.0009766 | 0.00944 | 0 | 1 | 1 | 0.1996 |
| corebench_hard | claude_sonnet_4_5default | coreagent | hal_generalist | 45 | 9 | 8 | 6 | 22 | 0.3111 | 0.1953 | 0.4567 | -0.0444 | 0.7905 | 0.9552 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | claude_sonnet_4_5high | coreagent | hal_generalist | 45 | 9 | 11 | 4 | 21 | 0.3333 | 0.2136 | 0.4793 | -0.1556 | 0.1185 | 0.3436 | 1 | 1 | 1 | 0.1996 |
| corebench_hard | deepseek_r1default | coreagent | hal_generalist | 45 | 1 | 3 | 2 | 39 | 0.1111 | 0.0484 | 0.2350 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | deepseek_v3default | coreagent | hal_generalist | 45 | 3 | 5 | 1 | 36 | 0.1333 | 0.0626 | 0.2618 | -0.0889 | 0.2188 | 0.5286 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | gemini_2_0_flashdefault | coreagent | hal_generalist | 45 | 1 | 4 | 2 | 38 | 0.1333 | 0.0626 | 0.2618 | -0.0444 | 0.6875 | 0.9494 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | gemini_2_5_pro_preview_03_25default | coreagent | hal_generalist | 45 | 1 | 9 | 1 | 34 | 0.2222 | 0.1254 | 0.3627 | -0.1778 | 0.02148 | 0.08901 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | gemini_3_pro_previewdefault | coreagent | hal_generalist | 45 | 11 | 7 | 5 | 22 | 0.2667 | 0.1596 | 0.4104 | -0.0444 | 0.7744 | 0.9552 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | gpt_4_1default | coreagent | hal_generalist | 45 | 5 | 10 | 1 | 29 | 0.2444 | 0.1424 | 0.3867 | -0.2000 | 0.01172 | 0.06797 | 1 | 1 | 0 | 0.1996 |
| corebench_hard | gpt_oss_120bdefault | coreagent | hal_generalist | 45 | 1 | 4 | 3 | 37 | 0.1556 | 0.0775 | 0.2878 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | gpt_oss_120bhigh | coreagent | hal_generalist | 45 | 1 | 4 | 3 | 37 | 0.1556 | 0.0775 | 0.2878 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | o3default | coreagent | hal_generalist | 45 | 5 | 6 | 2 | 32 | 0.1778 | 0.0929 | 0.3133 | -0.0889 | 0.2891 | 0.6448 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | o4_minihigh | coreagent | hal_generalist | 45 | 8 | 4 | 3 | 30 | 0.1556 | 0.0775 | 0.2878 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| corebench_hard | o4_minilow | coreagent | hal_generalist | 45 | 4 | 4 | 3 | 34 | 0.1556 | 0.0775 | 0.2878 | -0.0222 | 1 | 1 | 1 | 0 | 0 | 0.1996 |
| gaia | claude_3_7_sonnetdefault | hal_generalist | hf_open_deep_research | 165 | 49 | 44 | 12 | 60 | 0.3394 | 0.2715 | 0.4146 | -0.1939 | 2.088e-05 | 4.175e-05 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_3_7_sonnethigh | hal_generalist | hf_open_deep_research | 165 | 46 | 60 | 13 | 46 | 0.4424 | 0.3688 | 0.5187 | -0.2848 | 2.307e-08 | 6.46e-08 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_opus_4_1default | hal_generalist | hf_open_deep_research | 165 | 41 | 65 | 6 | 53 | 0.4303 | 0.3572 | 0.5066 | -0.3576 | 1.332e-13 | 6.217e-13 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_opus_4default | hal_generalist | hf_open_deep_research | 165 | 38 | 12 | 57 | 58 | 0.4182 | 0.3456 | 0.4945 | 0.2727 | 3.742e-08 | 8.732e-08 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | 47 | 76 | 4 | 38 | 0.4848 | 0.4098 | 0.5606 | -0.4364 | 2.758e-18 | 3.861e-17 | 0 | 1 | 1 | 0.2238 |
| gaia | claude_sonnet_4_5high | hal_generalist | hf_open_deep_research | 165 | 45 | 72 | 6 | 42 | 0.4727 | 0.3980 | 0.5487 | -0.4000 | 1.849e-15 | 1.295e-14 | 0 | 1 | 1 | 0.2238 |
| gaia | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 28 | 22 | 13 | 102 | 0.2121 | 0.1567 | 0.2807 | -0.0545 | 0.1755 | 0.2233 | 1 | 1 | 0 | 0.2238 |
| gaia | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 34 | 26 | 13 | 92 | 0.2364 | 0.1780 | 0.3067 | -0.0788 | 0.05325 | 0.07455 | 1 | 1 | 0 | 0.2238 |
| gaia | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 20 | 34 | 12 | 99 | 0.2788 | 0.2160 | 0.3516 | -0.1333 | 0.001641 | 0.002873 | 0 | 1 | 0 | 0.2238 |
| gaia | gpt_4_1default | hal_generalist | hf_open_deep_research | 164 | 58 | 23 | 25 | 58 | 0.2927 | 0.2284 | 0.3664 | 0.0122 | 0.8854 | 0.8957 | 1 | 1 | 1 | 0.2238 |
| gaia | gpt_5default | hal_generalist | hf_open_deep_research | 164 | 78 | 20 | 25 | 41 | 0.2744 | 0.2119 | 0.3473 | 0.0305 | 0.5515 | 0.6434 | 1 | 1 | 0 | 0.2238 |
| gaia | o3_minihigh | hal_generalist | hf_open_deep_research | 164 | 26 | 50 | 4 | 84 | 0.3293 | 0.2620 | 0.4044 | -0.2805 | 3.803e-11 | 1.331e-10 | 0 | 1 | 1 | 0.2238 |
| gaia | o4_minihigh | hal_generalist | hf_open_deep_research | 165 | 62 | 28 | 30 | 45 | 0.3515 | 0.2828 | 0.4270 | 0.0121 | 0.8957 | 0.8957 | 1 | 1 | 1 | 0.2238 |
| gaia | o4_minilow | hal_generalist | hf_open_deep_research | 164 | 56 | 40 | 23 | 45 | 0.3841 | 0.3132 | 0.4604 | -0.1037 | 0.04296 | 0.06682 | 1 | 1 | 1 | 0.2238 |
| onlinemind2web | claude_3_7_sonnetdefault | browser-use | seeact | 300 | 50 | 65 | 35 | 150 | 0.3333 | 0.2824 | 0.3885 | -0.1000 | 0.003518 | 0.007035 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | claude_3_7_sonnethigh | browser-use | seeact | 300 | 52 | 66 | 39 | 143 | 0.3500 | 0.2982 | 0.4056 | -0.0900 | 0.01082 | 0.01803 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | claude_sonnet_4default | browser-use | seeact | 300 | 71 | 49 | 39 | 141 | 0.2933 | 0.2447 | 0.3472 | -0.0333 | 0.3374 | 0.4217 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | claude_sonnet_4high | browser-use | seeact | 300 | 68 | 50 | 42 | 140 | 0.3067 | 0.2572 | 0.3610 | -0.0267 | 0.4657 | 0.4657 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | gemini_2_0_flashdefault | browser-use | seeact | 300 | 50 | 37 | 30 | 183 | 0.2233 | 0.1799 | 0.2738 | -0.0233 | 0.4638 | 0.4657 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | gpt_4_1default | browser-use | seeact | 300 | 58 | 51 | 33 | 158 | 0.2800 | 0.2322 | 0.3333 | -0.0600 | 0.06297 | 0.08996 | 1 | 1 | 1 | 0.1646 |
| onlinemind2web | gpt_5medium | browser-use | seeact | 300 | 62 | 34 | 65 | 139 | 0.3300 | 0.2792 | 0.3851 | 0.1033 | 0.002395 | 0.007035 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | o3default | browser-use | seeact | 300 | 52 | 35 | 65 | 148 | 0.3333 | 0.2824 | 0.3885 | 0.1000 | 0.003518 | 0.007035 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | o4_minihigh | browser-use | seeact | 300 | 31 | 29 | 65 | 175 | 0.3133 | 0.2635 | 0.3679 | 0.1200 | 0.0002617 | 0.001308 | 0 | 1 | 1 | 0.1646 |
| onlinemind2web | o4_minilow | browser-use | seeact | 300 | 30 | 25 | 65 | 180 | 0.3000 | 0.2509 | 0.3541 | 0.1333 | 2.966e-05 | 0.0002966 | 0 | 1 | 1 | 0.1646 |
| scicode | claude_3_7_sonnetdefault | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 2 | 0 | 62 | 0.0312 | 0.0086 | 0.1070 | -0.0312 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnetdefault | hal_generalist | tool_calling_agent | 64 | 1 | 1 | 1 | 61 | 0.0312 | 0.0086 | 0.1070 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnetdefault | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 0 | 2 | 63 | 0.0308 | 0.0085 | 0.1054 | 0.0308 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnethigh | hal_generalist | scicode_zero_shot_agent_ | 65 | 0 | 2 | 2 | 61 | 0.0615 | 0.0242 | 0.1478 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnethigh | hal_generalist | tool_calling_agent | 65 | 1 | 1 | 2 | 61 | 0.0462 | 0.0158 | 0.1271 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | claude_3_7_sonnethigh | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 2 | 3 | 60 | 0.0769 | 0.0333 | 0.1678 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_r1default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0566 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_r1default | hal_generalist | tool_calling_agent | 65 | 0 | 0 | 0 | 65 | 0.0000 | 0.0000 | 0.0558 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_r1default | scicode_zero_shot_agent_ | tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0566 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_v3default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 2 | 62 | 0.0312 | 0.0086 | 0.1070 | 0.0312 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_v3default | hal_generalist | tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0566 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | deepseek_v3default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 2 | 0 | 63 | 0.0308 | 0.0085 | 0.1054 | -0.0308 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gemini_2_0_flashdefault | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 1 | 63 | 0.0156 | 0.0028 | 0.0833 | 0.0156 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gemini_2_0_flashdefault | hal_generalist | tool_calling_agent | 64 | 0 | 0 | 1 | 63 | 0.0156 | 0.0028 | 0.0833 | 0.0156 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gemini_2_0_flashdefault | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 1 | 0 | 0 | 64 | 0.0000 | 0.0000 | 0.0558 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gpt_4_1default | hal_generalist | scicode_zero_shot_agent_ | 65 | 1 | 0 | 3 | 61 | 0.0462 | 0.0158 | 0.1271 | 0.0462 | 0.25 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gpt_4_1default | hal_generalist | tool_calling_agent | 65 | 0 | 1 | 1 | 63 | 0.0308 | 0.0085 | 0.1054 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | gpt_4_1default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 4 | 1 | 60 | 0.0769 | 0.0333 | 0.1678 | -0.0462 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o3default | hal_generalist | scicode_zero_shot_agent_ | 65 | 1 | 1 | 2 | 61 | 0.0462 | 0.0158 | 0.1271 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o3default | hal_generalist | tool_calling_agent | 65 | 2 | 0 | 4 | 59 | 0.0615 | 0.0242 | 0.1478 | 0.0615 | 0.125 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o3default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 2 | 1 | 4 | 58 | 0.0769 | 0.0333 | 0.1678 | 0.0462 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_minidefault | hal_generalist | scicode_zero_shot_agent_ | 65 | 0 | 1 | 4 | 60 | 0.0769 | 0.0333 | 0.1678 | 0.0462 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_minidefault | hal_generalist | tool_calling_agent | 65 | 0 | 1 | 2 | 62 | 0.0462 | 0.0158 | 0.1271 | 0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_minidefault | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 2 | 2 | 0 | 61 | 0.0308 | 0.0085 | 0.1054 | -0.0308 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_minihigh | hal_generalist | scicode_zero_shot_agent_ | 63 | 0 | 1 | 4 | 58 | 0.0794 | 0.0344 | 0.1727 | 0.0476 | 0.375 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_minihigh | hal_generalist | tool_calling_agent | 64 | 1 | 0 | 2 | 61 | 0.0312 | 0.0086 | 0.1070 | 0.0312 | 0.5 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_minihigh | scicode_zero_shot_agent_ | tool_calling_agent | 64 | 2 | 2 | 1 | 59 | 0.0469 | 0.0161 | 0.1290 | -0.0156 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_minilow | hal_generalist | scicode_zero_shot_agent_ | 65 | 3 | 1 | 3 | 58 | 0.0615 | 0.0242 | 0.1478 | 0.0308 | 0.625 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_minilow | hal_generalist | tool_calling_agent | 65 | 2 | 2 | 1 | 60 | 0.0462 | 0.0158 | 0.1271 | -0.0154 | 1 | 1 | 1 | 0 | 0 | 0.1678 |
| scicode | o4_minilow | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 3 | 3 | 0 | 59 | 0.0462 | 0.0158 | 0.1271 | -0.0462 | 0.25 | 1 | 1 | 0 | 0 | 0.1678 |
| scienceagentbench | claude_3_7_sonnetdefault | hal_generalist | sab_selfdebug | 102 | 5 | 6 | 18 | 73 | 0.2353 | 0.1635 | 0.3263 | 0.1176 | 0.02266 | 0.03618 | 0 | 1 | 0 | 0.1646 |
| scienceagentbench | claude_3_7_sonnethigh | hal_generalist | sab_selfdebug | 102 | 10 | 8 | 21 | 63 | 0.2843 | 0.2058 | 0.3784 | 0.1275 | 0.02412 | 0.03618 | 0 | 1 | 1 | 0.1646 |
| scienceagentbench | deepseek_v3default | hal_generalist | sab_selfdebug | 102 | 0 | 1 | 16 | 85 | 0.1667 | 0.1067 | 0.2508 | 0.1471 | 0.0002747 | 0.0008315 | 0 | 1 | 0 | 0.1646 |
| scienceagentbench | gpt_4_1default | hal_generalist | sab_selfdebug | 102 | 4 | 3 | 21 | 74 | 0.2353 | 0.1635 | 0.3263 | 0.1765 | 0.0002772 | 0.0008315 | 0 | 1 | 0 | 0.1646 |
| scienceagentbench | o4_minihigh | hal_generalist | sab_selfdebug | 102 | 16 | 6 | 12 | 68 | 0.1765 | 0.1146 | 0.2618 | 0.0588 | 0.2379 | 0.2379 | 1 | 1 | 0 | 0.1646 |
| scienceagentbench | o4_minilow | hal_generalist | sab_selfdebug | 102 | 13 | 7 | 15 | 67 | 0.2157 | 0.1470 | 0.3050 | 0.0784 | 0.1338 | 0.1606 | 1 | 1 | 0 | 0.1646 |
| swebench_verified_mini | claude_opus_4_1default | hal_generalist | sweagent | 50 | 24 | 2 | 9 | 15 | 0.2200 | 0.1275 | 0.3524 | 0.1400 | 0.06543 | 0.06543 | 1 | 1 | 0 | 0.2403 |
| swebench_verified_mini | claude_sonnet_4_5default | hal_generalist | sweagent | 50 | 16 | 1 | 20 | 13 | 0.4200 | 0.2937 | 0.5577 | 0.3800 | 2.098e-05 | 4.196e-05 | 0 | 1 | 1 | 0.2403 |
| taubench_airline | claude_3_7_sonnetdefault | hal_generalist | taubench_toolcalling | 50 | 12 | 16 | 10 | 12 | 0.5200 | 0.3851 | 0.6520 | -0.1200 | 0.3269 | 0.4161 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_3_7_sonnethigh | hal_generalist | taubench_toolcalling | 50 | 13 | 9 | 13 | 15 | 0.4400 | 0.3116 | 0.5769 | 0.0800 | 0.5235 | 0.6373 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1default | hal_generalist | taubench_fewshot | 50 | 14 | 13 | 13 | 10 | 0.5200 | 0.3851 | 0.6520 | 0.0000 | 1 | 1 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1default | hal_generalist | taubench_toolcalling | 50 | 16 | 11 | 9 | 14 | 0.4000 | 0.2761 | 0.5382 | -0.0400 | 0.8238 | 0.8872 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1default | taubench_fewshot | taubench_toolcalling | 50 | 20 | 7 | 5 | 18 | 0.2400 | 0.1430 | 0.3741 | -0.0400 | 0.7744 | 0.8872 | 1 | 1 | 0 | 0.1646 |
| taubench_airline | claude_opus_4_1high | hal_generalist | taubench_fewshot | 50 | 12 | 4 | 19 | 15 | 0.4600 | 0.3297 | 0.5960 | 0.3000 | 0.002599 | 0.0104 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1high | hal_generalist | taubench_toolcalling | 50 | 11 | 5 | 15 | 19 | 0.4000 | 0.2761 | 0.5382 | 0.2000 | 0.04139 | 0.07726 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4_1high | taubench_fewshot | taubench_toolcalling | 50 | 22 | 9 | 4 | 15 | 0.2600 | 0.1587 | 0.3955 | -0.1000 | 0.2668 | 0.3932 | 1 | 1 | 0 | 0.1646 |
| taubench_airline | claude_opus_4default | hal_generalist | taubench_fewshot | 50 | 14 | 8 | 14 | 14 | 0.4400 | 0.3116 | 0.5769 | 0.1200 | 0.2863 | 0.4008 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | claude_opus_4high | hal_generalist | taubench_fewshot | 50 | 18 | 4 | 15 | 13 | 0.3800 | 0.2586 | 0.5185 | 0.2200 | 0.01921 | 0.05286 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | deepseek_r1default | hal_generalist | taubench_fewshot | 50 | 3 | 2 | 15 | 30 | 0.3400 | 0.2244 | 0.4785 | 0.2600 | 0.00235 | 0.0104 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | deepseek_r1default | hal_generalist | taubench_toolcalling | 50 | 3 | 2 | 15 | 30 | 0.3400 | 0.2244 | 0.4785 | 0.2600 | 0.00235 | 0.0104 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | deepseek_r1default | taubench_fewshot | taubench_toolcalling | 50 | 12 | 6 | 6 | 26 | 0.2400 | 0.1430 | 0.3741 | 0.0000 | 1 | 1 | 1 | 1 | 0 | 0.1646 |
| taubench_airline | deepseek_v3default | hal_generalist | taubench_fewshot | 50 | 5 | 4 | 12 | 29 | 0.3200 | 0.2076 | 0.4581 | 0.1600 | 0.07681 | 0.1344 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | gemini_2_0_flashdefault | hal_generalist | taubench_fewshot | 50 | 5 | 6 | 17 | 22 | 0.4600 | 0.3297 | 0.5960 | 0.2200 | 0.03469 | 0.07472 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_4_1default | hal_generalist | taubench_fewshot | 50 | 5 | 3 | 23 | 19 | 0.5200 | 0.3851 | 0.6520 | 0.4000 | 8.798e-05 | 0.001232 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_4_1default | hal_generalist | taubench_toolcalling | 50 | 5 | 3 | 13 | 29 | 0.3200 | 0.2076 | 0.4581 | 0.2000 | 0.02127 | 0.05286 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_4_1default | taubench_fewshot | taubench_toolcalling | 50 | 13 | 15 | 5 | 17 | 0.4000 | 0.2761 | 0.5382 | -0.2000 | 0.04139 | 0.07726 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_5high | hal_generalist | taubench_fewshot | 50 | 13 | 2 | 13 | 22 | 0.3000 | 0.1910 | 0.4375 | 0.2200 | 0.007385 | 0.02298 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | gpt_5minimal | hal_generalist | taubench_fewshot | 50 | 9 | 10 | 16 | 15 | 0.5200 | 0.3851 | 0.6520 | 0.1200 | 0.3269 | 0.4161 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | o3default | taubench_fewshot | hal_generalist | 50 | 4 | 18 | 6 | 22 | 0.4800 | 0.3480 | 0.6149 | -0.2400 | 0.02266 | 0.05286 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | o3default | hal_generalist | taubench_fewshot | 50 | 7 | 3 | 17 | 23 | 0.4000 | 0.2761 | 0.5382 | 0.2800 | 0.002577 | 0.0104 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_minihigh | hal_generalist | taubench_fewshot | 50 | 6 | 3 | 24 | 17 | 0.5400 | 0.4040 | 0.6703 | 0.4200 | 4.923e-05 | 0.001232 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_minihigh | hal_generalist | taubench_toolcalling | 50 | 6 | 3 | 22 | 19 | 0.5000 | 0.3664 | 0.6336 | 0.3800 | 0.0001565 | 0.001461 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_minihigh | taubench_fewshot | taubench_toolcalling | 50 | 21 | 9 | 7 | 13 | 0.3200 | 0.2076 | 0.4581 | -0.0400 | 0.8036 | 0.8872 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | o4_minilow | hal_generalist | taubench_fewshot | 50 | 7 | 4 | 17 | 22 | 0.4200 | 0.2937 | 0.5577 | 0.2600 | 0.007197 | 0.02298 | 0 | 1 | 1 | 0.1646 |
| taubench_airline | o4_minilow | hal_generalist | taubench_toolcalling | 50 | 4 | 7 | 14 | 25 | 0.4200 | 0.2937 | 0.5577 | 0.1400 | 0.1892 | 0.3117 | 1 | 1 | 1 | 0.1646 |
| taubench_airline | o4_minilow | taubench_fewshot | taubench_toolcalling | 50 | 13 | 11 | 5 | 21 | 0.3200 | 0.2076 | 0.4581 | -0.1200 | 0.2101 | 0.3268 | 1 | 1 | 1 | 0.1646 |
| usaco | gpt_4_1default | hal_generalist | usaco_episodic_semantic | 307 | 63 | 15 | 75 | 154 | 0.2932 | 0.2450 | 0.3464 | 0.1954 | 9.176e-11 | 9.176e-11 | 0 | 1 | 1 | 0.1361 |


Counts: assistantbench: (a)+(b) = 0, (a)+(b)+(c) = 0 of 12; corebench_hard: (a)+(b) = 17, (a)+(b)+(c) = 4 of 29; gaia: (a)+(b) = 6, (a)+(b)+(c) = 3 of 14; onlinemind2web: (a)+(b) = 4, (a)+(b)+(c) = 4 of 10; scicode: (a)+(b) = 0, (a)+(b)+(c) = 0 of 30; scienceagentbench: (a)+(b) = 2, (a)+(b)+(c) = 0 of 6; swebench_verified_mini: (a)+(b) = 1, (a)+(b)+(c) = 0 of 2; taubench_airline: (a)+(b) = 19, (a)+(b)+(c) = 16 of 28; usaco: (a)+(b) = 0, (a)+(b)+(c) = 0 of 1


### Q3b quartets

For every scaffold pair (a1 < a2) and every pair of models (m1 < m2) run under both: Δ_a = mean over the four-way shared tasks of (y_m1a − y_m2a). Tier 1: Δ_a1 · Δ_a2 < 0. Tier 2: the BH-all-pairs verdict of (m1a1 vs m2a1) differs from that of (m1a2 vs m2a2) in {m1 higher, m2 higher, unchanged}. Tier 3: permutation BH q < 0.05 and bootstrap interval excludes 0 (§0).


| benchmark | quartets | Tier 1 | ties | Tier 2 | sig→unch | unch→sig | opposite | Tier 3 perm gate | Tier 3 sign gate | both | perm BH only | sign BH only | boot only | perm=sign @0.05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| assistantbench | 66 | 18 | 29 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 66 |
| corebench_hard | 238 | 46 | 24 | 70 | 29 | 41 | 0 | 1 | 0 | 0 | 1 | 0 | 28 | 235 |
| gaia | 91 | 41 | 4 | 55 | 19 | 20 | 16 | 61 | 59 | 59 | 61 | 59 | 63 | 89 |
| onlinemind2web | 45 | 19 | 4 | 28 | 18 | 8 | 2 | 24 | 24 | 24 | 24 | 24 | 24 | 45 |
| scicode | 135 | 23 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 135 |
| scienceagentbench | 15 | 3 | 1 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| swebench_verified_mini | 1 | 1 | 0 | 1 | 1 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| taubench_airline | 133 | 36 | 13 | 34 | 30 | 4 | 0 | 2 | 1 | 1 | 2 | 1 | 23 | 128 |
| usaco | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |


Quartets on which the two gates disagree:

| benchmark | m1 | m2 | a1 | a2 | n | D>0 | D<0 | p perm | q perm | p sign | q sign | boot lo | boot hi | passes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| corebench_hard | claude_opus_4_1default | claude_opus_4_5default | claude_code | coreagent | 45 | 2 | 19 | 0.0002 | 0.0476 | 0.0002213 | 0.05266 | -0.6444 | -0.2444 | perm only |
| gaia | gemini_2_0_flashdefault | o4_minihigh | hal_generalist | hf_open_deep_research | 165 | 50 | 33 | 0.0316 | 0.04714 | 0.07842 | 0.1081 | 0.0241 | 0.2667 | perm only |
| gaia | gpt_5default | o4_minilow | hal_generalist | hf_open_deep_research | 163 | 27 | 46 | 0.0268 | 0.04064 | 0.03442 | 0.05134 | -0.2393 | -0.0184 | perm only |
| taubench_airline | claude_opus_4_1default | o4_minihigh | hal_generalist | taubench_fewshot | 50 | 22 | 5 | 0.0005 | 0.03325 | 0.001514 | 0.1007 | 0.2000 | 0.6400 | perm only |


Tier 3 quartets under either gate (89), with D sums so the sign test can be checked by hand:


| benchmark | m1 | m2 | a1 | a2 | n | Δ_a1 | Δ_a2 | ΣD | D>0 | D<0 | p perm | q perm | p sign | q sign | boot lo | boot hi | gates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| corebench_hard | claude_opus_4_1default | claude_opus_4_5default | claude_code | coreagent | 45 | -0.3556 | 0.0889 | -20 | 2 | 19 | 0.0002 | 0.0476 | 0.0002213 | 0.05266 | -0.6444 | -0.2444 | perm |
| gaia | claude_3_7_sonnetdefault | claude_opus_4_1default | hal_generalist | hf_open_deep_research | 165 | -0.0788 | 0.0848 | -27 | 30 | 53 | 0.0111 | 0.01836 | 0.01523 | 0.02475 | -0.2848 | -0.0424 | both |
| gaia | claude_3_7_sonnetdefault | claude_opus_4default | hal_generalist | hf_open_deep_research | 165 | 0.2606 | -0.2061 | 77 | 74 | 12 | 9.999e-05 | 0.0002219 | 4.69e-12 | 4.742e-11 | 0.3455 | 0.5879 | both |
| gaia | claude_3_7_sonnetdefault | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | -0.1818 | 0.0606 | -40 | 26 | 62 | 0.0002 | 0.0004044 | 0.0001571 | 0.000325 | -0.3576 | -0.1273 | both |
| gaia | claude_3_7_sonnetdefault | claude_sonnet_4_5high | hal_generalist | hf_open_deep_research | 165 | -0.1455 | 0.0606 | -34 | 28 | 58 | 0.0022 | 0.004085 | 0.001606 | 0.002982 | -0.3333 | -0.0788 | both |
| gaia | claude_3_7_sonnetdefault | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.2606 | 0.1212 | 23 | 41 | 20 | 0.0125 | 0.02031 | 0.009853 | 0.0163 | 0.0364 | 0.2424 | both |
| gaia | claude_3_7_sonnetdefault | gpt_4_1default | hal_generalist | hf_open_deep_research | 164 | 0.0671 | -0.1402 | 34 | 54 | 23 | 0.0006999 | 0.001385 | 0.0005388 | 0.001043 | 0.0915 | 0.3171 | both |
| gaia | claude_3_7_sonnetdefault | gpt_5default | hal_generalist | hf_open_deep_research | 164 | -0.0305 | -0.2561 | 37 | 52 | 19 | 9.999e-05 | 0.0002219 | 0.0001123 | 0.0002432 | 0.1098 | 0.3354 | both |
| gaia | claude_3_7_sonnetdefault | o4_minihigh | hal_generalist | hf_open_deep_research | 165 | 0.0182 | -0.1879 | 34 | 56 | 26 | 0.0013 | 0.002517 | 0.00122 | 0.002314 | 0.0848 | 0.3273 | both |
| gaia | claude_3_7_sonnethigh | claude_opus_4default | hal_generalist | hf_open_deep_research | 165 | 0.3394 | -0.2182 | 92 | 82 | 14 | 9.999e-05 | 0.0002219 | 7.243e-13 | 1.098e-11 | 0.4303 | 0.6850 | both |
| gaia | claude_3_7_sonnethigh | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | -0.1030 | 0.0485 | -25 | 29 | 51 | 0.0159 | 0.02538 | 0.01832 | 0.02921 | -0.2727 | -0.0364 | both |
| gaia | claude_3_7_sonnethigh | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.3394 | 0.1091 | 38 | 61 | 24 | 0.0002 | 0.0004044 | 7.396e-05 | 0.0001683 | 0.1152 | 0.3455 | both |
| gaia | claude_3_7_sonnethigh | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.2788 | 0.0727 | 34 | 56 | 22 | 0.0014 | 0.002654 | 0.0001495 | 0.0003163 | 0.0848 | 0.3273 | both |
| gaia | claude_3_7_sonnethigh | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.3152 | 0.1636 | 25 | 61 | 33 | 0.0264 | 0.04064 | 0.005078 | 0.009062 | 0.0242 | 0.2788 | both |
| gaia | claude_3_7_sonnethigh | gpt_4_1default | hal_generalist | hf_open_deep_research | 164 | 0.1463 | -0.1524 | 49 | 64 | 22 | 9.999e-05 | 0.0002219 | 6.544e-06 | 1.861e-05 | 0.1707 | 0.4268 | both |
| gaia | claude_3_7_sonnethigh | gpt_5default | hal_generalist | hf_open_deep_research | 164 | 0.0488 | -0.2683 | 52 | 67 | 22 | 9.999e-05 | 0.0002219 | 1.9e-06 | 6.403e-06 | 0.1951 | 0.4390 | both |
| gaia | claude_3_7_sonnethigh | o4_minihigh | hal_generalist | hf_open_deep_research | 165 | 0.0970 | -0.2000 | 49 | 70 | 25 | 9.999e-05 | 0.0002219 | 4.271e-06 | 1.254e-05 | 0.1697 | 0.4242 | both |
| gaia | claude_3_7_sonnethigh | o4_minilow | hal_generalist | hf_open_deep_research | 164 | 0.0610 | -0.1220 | 30 | 53 | 28 | 0.0036 | 0.006551 | 0.007276 | 0.01273 | 0.0671 | 0.2988 | both |
| gaia | claude_opus_4_1default | claude_opus_4default | hal_generalist | hf_open_deep_research | 165 | 0.3394 | -0.2909 | 104 | 84 | 7 | 9.999e-05 | 0.0002219 | 7.117e-18 | 2.159e-16 | 0.5091 | 0.7576 | both |
| gaia | claude_opus_4_1default | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.3394 | 0.0364 | 50 | 62 | 16 | 9.999e-05 | 0.0002219 | 1.513e-07 | 5.986e-07 | 0.2000 | 0.4061 | both |
| gaia | claude_opus_4_1default | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.2788 | 0.0000 | 46 | 58 | 16 | 9.999e-05 | 0.0002219 | 9.675e-07 | 3.522e-06 | 0.1758 | 0.3818 | both |
| gaia | claude_opus_4_1default | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.3152 | 0.0909 | 37 | 58 | 24 | 9.999e-05 | 0.0002219 | 0.000222 | 0.0004489 | 0.1091 | 0.3333 | both |
| gaia | claude_opus_4_1default | gpt_4_1default | hal_generalist | hf_open_deep_research | 164 | 0.1463 | -0.2256 | 61 | 70 | 17 | 9.999e-05 | 0.0002219 | 8.351e-09 | 4.47e-08 | 0.2622 | 0.4817 | both |
| gaia | claude_opus_4_1default | gpt_5default | hal_generalist | hf_open_deep_research | 164 | 0.0488 | -0.3415 | 64 | 74 | 16 | 9.999e-05 | 0.0002219 | 4.386e-10 | 3.07e-09 | 0.2683 | 0.5122 | both |
| gaia | claude_opus_4_1default | o4_minihigh | hal_generalist | hf_open_deep_research | 165 | 0.0970 | -0.2727 | 61 | 73 | 22 | 9.999e-05 | 0.0002219 | 1.463e-07 | 5.986e-07 | 0.2424 | 0.4970 | both |
| gaia | claude_opus_4_1default | o4_minilow | hal_generalist | hf_open_deep_research | 164 | 0.0549 | -0.2012 | 42 | 56 | 23 | 0.0002 | 0.0004044 | 0.0002636 | 0.0005215 | 0.1341 | 0.3780 | both |
| gaia | claude_opus_4default | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | -0.4424 | 0.2667 | -117 | 8 | 97 | 9.999e-05 | 0.0002219 | 1.495e-20 | 1.361e-18 | -0.8364 | -0.5818 | both |
| gaia | claude_opus_4default | claude_sonnet_4_5high | hal_generalist | hf_open_deep_research | 165 | -0.4061 | 0.2667 | -111 | 10 | 93 | 9.999e-05 | 0.0002219 | 5.199e-18 | 2.159e-16 | -0.8000 | -0.5455 | both |
| gaia | claude_opus_4default | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.0000 | 0.3273 | -54 | 16 | 60 | 9.999e-05 | 0.0002219 | 3.851e-07 | 1.46e-06 | -0.4424 | -0.2182 | both |
| gaia | claude_opus_4default | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | -0.0606 | 0.2909 | -58 | 17 | 66 | 9.999e-05 | 0.0002219 | 5.603e-08 | 2.549e-07 | -0.4667 | -0.2364 | both |
| gaia | claude_opus_4default | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | -0.0242 | 0.3818 | -67 | 17 | 64 | 9.999e-05 | 0.0002219 | 1.427e-07 | 5.986e-07 | -0.5333 | -0.2848 | both |
| gaia | claude_opus_4default | gpt_4_1default | hal_generalist | hf_open_deep_research | 164 | -0.1951 | 0.0671 | -43 | 24 | 60 | 9.999e-05 | 0.0002219 | 0.0001071 | 0.0002378 | -0.3841 | -0.1341 | both |
| gaia | claude_opus_4default | gpt_5default | hal_generalist | hf_open_deep_research | 164 | -0.2927 | -0.0488 | -40 | 21 | 57 | 0.0002 | 0.0004044 | 5.571e-05 | 0.000137 | -0.3537 | -0.1402 | both |
| gaia | claude_opus_4default | o3_minihigh | hal_generalist | hf_open_deep_research | 164 | -0.1646 | 0.3963 | -92 | 10 | 81 | 9.999e-05 | 0.0002219 | 5.9e-15 | 1.342e-13 | -0.6829 | -0.4390 | both |
| gaia | claude_opus_4default | o4_minihigh | hal_generalist | hf_open_deep_research | 165 | -0.2424 | 0.0182 | -43 | 25 | 63 | 9.999e-05 | 0.0002219 | 6.27e-05 | 0.0001502 | -0.3818 | -0.1394 | both |
| gaia | claude_opus_4default | o4_minilow | hal_generalist | hf_open_deep_research | 164 | -0.2866 | 0.0915 | -62 | 19 | 70 | 9.999e-05 | 0.0002219 | 4.957e-08 | 2.374e-07 | -0.5000 | -0.2561 | both |
| gaia | claude_sonnet_4_5default | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.4424 | 0.0606 | 63 | 72 | 11 | 9.999e-05 | 0.0002219 | 3.918e-12 | 4.457e-11 | 0.2848 | 0.4788 | both |
| gaia | claude_sonnet_4_5default | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.3818 | 0.0242 | 59 | 67 | 14 | 9.999e-05 | 0.0002219 | 1.889e-09 | 1.146e-08 | 0.2545 | 0.4606 | both |
| gaia | claude_sonnet_4_5default | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.4182 | 0.1152 | 50 | 70 | 25 | 9.999e-05 | 0.0002219 | 4.271e-06 | 1.254e-05 | 0.1879 | 0.4182 | both |
| gaia | claude_sonnet_4_5default | gpt_4_1default | hal_generalist | hf_open_deep_research | 164 | 0.2500 | -0.2012 | 74 | 70 | 10 | 9.999e-05 | 0.0002219 | 3.161e-12 | 4.11e-11 | 0.3293 | 0.5671 | both |
| gaia | claude_sonnet_4_5default | gpt_5default | hal_generalist | hf_open_deep_research | 164 | 0.1524 | -0.3171 | 77 | 81 | 13 | 9.999e-05 | 0.0002219 | 3.604e-13 | 6.559e-12 | 0.3598 | 0.5793 | both |
| gaia | claude_sonnet_4_5default | o3_minihigh | hal_generalist | hf_open_deep_research | 164 | 0.2805 | 0.1280 | 25 | 50 | 23 | 0.007699 | 0.01297 | 0.002118 | 0.003855 | 0.0488 | 0.2561 | both |
| gaia | claude_sonnet_4_5default | o4_minihigh | hal_generalist | hf_open_deep_research | 165 | 0.2000 | -0.2485 | 74 | 84 | 21 | 9.999e-05 | 0.0002219 | 4.157e-10 | 3.07e-09 | 0.3211 | 0.5758 | both |
| gaia | claude_sonnet_4_5default | o4_minilow | hal_generalist | hf_open_deep_research | 164 | 0.1585 | -0.1768 | 55 | 62 | 20 | 9.999e-05 | 0.0002219 | 3.715e-06 | 1.166e-05 | 0.2134 | 0.4573 | both |
| gaia | claude_sonnet_4_5high | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 0.4061 | 0.0606 | 57 | 66 | 12 | 9.999e-05 | 0.0002219 | 3.486e-10 | 2.884e-09 | 0.2485 | 0.4424 | both |
| gaia | claude_sonnet_4_5high | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 0.3455 | 0.0242 | 53 | 60 | 13 | 9.999e-05 | 0.0002219 | 2.307e-08 | 1.166e-07 | 0.2182 | 0.4242 | both |
| gaia | claude_sonnet_4_5high | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 0.3818 | 0.1152 | 44 | 67 | 24 | 9.999e-05 | 0.0002219 | 7.349e-06 | 2.026e-05 | 0.1515 | 0.3758 | both |
| gaia | claude_sonnet_4_5high | gpt_4_1default | hal_generalist | hf_open_deep_research | 164 | 0.2134 | -0.2012 | 68 | 75 | 19 | 9.999e-05 | 0.0002219 | 4.818e-09 | 2.74e-08 | 0.2927 | 0.5366 | both |
| gaia | claude_sonnet_4_5high | gpt_5default | hal_generalist | hf_open_deep_research | 164 | 0.1159 | -0.3171 | 71 | 78 | 14 | 9.999e-05 | 0.0002219 | 6.162e-12 | 5.608e-11 | 0.3171 | 0.5488 | both |
| gaia | claude_sonnet_4_5high | o4_minihigh | hal_generalist | hf_open_deep_research | 165 | 0.1636 | -0.2485 | 68 | 77 | 19 | 9.999e-05 | 0.0002219 | 1.862e-09 | 1.146e-08 | 0.2848 | 0.5395 | both |
| gaia | claude_sonnet_4_5high | o4_minilow | hal_generalist | hf_open_deep_research | 164 | 0.1220 | -0.1768 | 49 | 59 | 21 | 9.999e-05 | 0.0002219 | 2.529e-05 | 6.393e-05 | 0.1707 | 0.4207 | both |
| gaia | deepseek_r1default | o3_minihigh | hal_generalist | hf_open_deep_research | 164 | -0.1585 | 0.0671 | -37 | 13 | 48 | 9.999e-05 | 0.0002219 | 7.665e-06 | 2.052e-05 | -0.3232 | -0.1280 | both |
| gaia | deepseek_v3default | o3_minihigh | hal_generalist | hf_open_deep_research | 164 | -0.0976 | 0.1037 | -33 | 17 | 50 | 9.999e-05 | 0.0002219 | 6.738e-05 | 0.0001572 | -0.2988 | -0.1037 | both |
| gaia | gemini_2_0_flashdefault | gpt_4_1default | hal_generalist | hf_open_deep_research | 164 | -0.1707 | -0.3171 | 24 | 48 | 25 | 0.0173 | 0.02714 | 0.009542 | 0.01608 | 0.0305 | 0.2561 | both |
| gaia | gemini_2_0_flashdefault | gpt_5default | hal_generalist | hf_open_deep_research | 164 | -0.2683 | -0.4329 | 27 | 47 | 26 | 0.005499 | 0.009813 | 0.01862 | 0.02921 | 0.0549 | 0.2744 | both |
| gaia | gemini_2_0_flashdefault | o3_minihigh | hal_generalist | hf_open_deep_research | 164 | -0.1341 | 0.0122 | -24 | 21 | 43 | 0.005699 | 0.009974 | 0.008147 | 0.01399 | -0.2439 | -0.0488 | both |
| gaia | gemini_2_0_flashdefault | o4_minihigh | hal_generalist | hf_open_deep_research | 165 | -0.2182 | -0.3636 | 24 | 50 | 33 | 0.0316 | 0.04714 | 0.07842 | 0.1081 | 0.0241 | 0.2667 | perm |
| gaia | gpt_4_1default | o3_minihigh | hal_generalist | hf_open_deep_research | 163 | 0.0307 | 0.3252 | -48 | 17 | 57 | 9.999e-05 | 0.0002219 | 3.397e-06 | 1.104e-05 | -0.4049 | -0.1840 | both |
| gaia | gpt_5default | o3_minihigh | hal_generalist | hf_open_deep_research | 163 | 0.1350 | 0.4479 | -51 | 18 | 61 | 9.999e-05 | 0.0002219 | 1.27e-06 | 4.444e-06 | -0.4233 | -0.2025 | both |
| gaia | gpt_5default | o4_minilow | hal_generalist | hf_open_deep_research | 163 | 0.0123 | 0.1411 | -21 | 27 | 46 | 0.0268 | 0.04064 | 0.03442 | 0.05134 | -0.2393 | -0.0184 | perm |
| gaia | o3_minihigh | o4_minihigh | hal_generalist | hf_open_deep_research | 164 | -0.0793 | -0.3720 | 48 | 68 | 25 | 9.999e-05 | 0.0002219 | 9.376e-06 | 2.438e-05 | 0.1707 | 0.4146 | both |
| gaia | o3_minihigh | o4_minilow | hal_generalist | hf_open_deep_research | 163 | -0.1227 | -0.3006 | 29 | 54 | 32 | 0.006699 | 0.0115 | 0.02298 | 0.03545 | 0.0552 | 0.3006 | both |
| onlinemind2web | claude_3_7_sonnetdefault | gpt_5medium | browser-use | seeact | 300 | 0.0633 | -0.1400 | 61 | 86 | 34 | 9.999e-05 | 0.0005 | 2.275e-06 | 2.129e-05 | 0.1233 | 0.2867 | both |
| onlinemind2web | claude_3_7_sonnetdefault | o3default | browser-use | seeact | 300 | 0.0933 | -0.1067 | 60 | 88 | 41 | 9.999e-05 | 0.0005 | 4.27e-05 | 0.0002135 | 0.1167 | 0.2833 | both |
| onlinemind2web | claude_3_7_sonnetdefault | o4_minihigh | browser-use | seeact | 300 | 0.1833 | -0.0367 | 66 | 88 | 34 | 9.999e-05 | 0.0005 | 1.082e-06 | 2.129e-05 | 0.1367 | 0.3001 | both |
| onlinemind2web | claude_3_7_sonnetdefault | o4_minilow | browser-use | seeact | 300 | 0.2000 | -0.0333 | 70 | 89 | 34 | 9.999e-05 | 0.0005 | 7.432e-07 | 2.129e-05 | 0.1500 | 0.3200 | both |
| onlinemind2web | claude_3_7_sonnethigh | gpt_5medium | browser-use | seeact | 300 | 0.0733 | -0.1200 | 58 | 88 | 44 | 0.0002 | 0.0005999 | 0.0001602 | 0.0005888 | 0.1100 | 0.2800 | both |
| onlinemind2web | claude_3_7_sonnethigh | o3default | browser-use | seeact | 300 | 0.1033 | -0.0867 | 57 | 90 | 44 | 0.0002 | 0.0005999 | 8.745e-05 | 0.0003578 | 0.1000 | 0.2800 | both |
| onlinemind2web | claude_3_7_sonnethigh | o4_minihigh | browser-use | seeact | 300 | 0.1933 | -0.0167 | 63 | 89 | 36 | 9.999e-05 | 0.0005 | 2.366e-06 | 2.129e-05 | 0.1267 | 0.2967 | both |
| onlinemind2web | claude_3_7_sonnethigh | o4_minilow | browser-use | seeact | 300 | 0.2100 | -0.0133 | 67 | 91 | 37 | 9.999e-05 | 0.0005 | 2.006e-06 | 2.129e-05 | 0.1400 | 0.3067 | both |
| onlinemind2web | claude_sonnet_4default | gpt_5medium | browser-use | seeact | 300 | 0.0800 | -0.0567 | 41 | 79 | 45 | 0.0011 | 0.002605 | 0.002888 | 0.006499 | 0.0567 | 0.2167 | both |
| onlinemind2web | claude_sonnet_4default | o3default | browser-use | seeact | 300 | 0.1100 | -0.0233 | 40 | 80 | 46 | 0.0021 | 0.0045 | 0.003126 | 0.006698 | 0.0533 | 0.2133 | both |
| onlinemind2web | claude_sonnet_4default | o4_minihigh | browser-use | seeact | 300 | 0.2000 | 0.0467 | 46 | 78 | 39 | 0.0002 | 0.0005999 | 0.0003962 | 0.001189 | 0.0733 | 0.2367 | both |
| onlinemind2web | claude_sonnet_4default | o4_minilow | browser-use | seeact | 300 | 0.2167 | 0.0500 | 50 | 76 | 34 | 0.0002 | 0.0005999 | 7.693e-05 | 0.0003462 | 0.0933 | 0.2400 | both |
| onlinemind2web | claude_sonnet_4high | gpt_5medium | browser-use | seeact | 300 | 0.0733 | -0.0567 | 39 | 82 | 51 | 0.0047 | 0.009195 | 0.00903 | 0.01767 | 0.0433 | 0.2167 | both |
| onlinemind2web | claude_sonnet_4high | o3default | browser-use | seeact | 300 | 0.1033 | -0.0233 | 38 | 81 | 50 | 0.005 | 0.009374 | 0.008511 | 0.01741 | 0.0433 | 0.2100 | both |
| onlinemind2web | claude_sonnet_4high | o4_minihigh | browser-use | seeact | 300 | 0.1933 | 0.0467 | 44 | 78 | 44 | 0.0005 | 0.00125 | 0.002662 | 0.006305 | 0.0667 | 0.2267 | both |
| onlinemind2web | claude_sonnet_4high | o4_minilow | browser-use | seeact | 300 | 0.2100 | 0.0500 | 48 | 79 | 42 | 0.0002 | 0.0005999 | 0.000983 | 0.002765 | 0.0767 | 0.2433 | both |
| onlinemind2web | gemini_2_0_flashdefault | gpt_5medium | browser-use | seeact | 300 | -0.0300 | -0.1567 | 38 | 74 | 39 | 0.0022 | 0.0045 | 0.001278 | 0.003382 | 0.0500 | 0.2033 | both |
| onlinemind2web | gemini_2_0_flashdefault | o3default | browser-use | seeact | 300 | 0.0000 | -0.1233 | 37 | 67 | 42 | 0.002 | 0.0045 | 0.02109 | 0.03954 | 0.0500 | 0.2000 | both |
| onlinemind2web | gemini_2_0_flashdefault | o4_minihigh | browser-use | seeact | 300 | 0.0900 | -0.0533 | 43 | 72 | 38 | 0.0003 | 0.000794 | 0.001533 | 0.003833 | 0.0667 | 0.2200 | both |
| onlinemind2web | gemini_2_0_flashdefault | o4_minilow | browser-use | seeact | 300 | 0.1067 | -0.0500 | 47 | 69 | 28 | 9.999e-05 | 0.0005 | 3.804e-05 | 0.0002135 | 0.0833 | 0.2300 | both |
| onlinemind2web | gpt_4_1default | gpt_5medium | browser-use | seeact | 300 | 0.0433 | -0.1200 | 49 | 85 | 42 | 0.0002 | 0.0005999 | 0.0001701 | 0.0005888 | 0.0800 | 0.2467 | both |
| onlinemind2web | gpt_4_1default | o3default | browser-use | seeact | 300 | 0.0733 | -0.0867 | 48 | 78 | 38 | 0.0003 | 0.000794 | 0.0002583 | 0.0008301 | 0.0800 | 0.2400 | both |
| onlinemind2web | gpt_4_1default | o4_minihigh | browser-use | seeact | 300 | 0.1633 | -0.0167 | 54 | 89 | 39 | 9.999e-05 | 0.0005 | 1.165e-05 | 7.492e-05 | 0.1000 | 0.2567 | both |
| onlinemind2web | gpt_4_1default | o4_minilow | browser-use | seeact | 300 | 0.1800 | -0.0133 | 58 | 78 | 30 | 9.999e-05 | 0.0005 | 4.315e-06 | 3.236e-05 | 0.1167 | 0.2700 | both |
| swebench_verified_mini | claude_opus_4_1default | claude_sonnet_4_5default | hal_generalist | sweagent | 50 | 0.1800 | -0.0600 | 12 | 17 | 5 | 0.0171 | 0.0171 | 0.0169 | 0.0169 | 0.0600 | 0.4000 | both |
| taubench_airline | claude_opus_4_1default | o4_minihigh | hal_generalist | taubench_fewshot | 50 | 0.3600 | -0.0600 | 21 | 22 | 5 | 0.0005 | 0.03325 | 0.001514 | 0.1007 | 0.2000 | 0.6400 | perm |
| taubench_airline | claude_3_7_sonnetdefault | o4_minihigh | hal_generalist | taubench_toolcalling | 50 | 0.3800 | -0.1200 | 25 | 23 | 4 | 9.999e-05 | 0.0133 | 0.0003107 | 0.04133 | 0.2800 | 0.7200 | both |


Full quartet table: `results/primary/alias_merged/q3b_quartets.csv`.


## 4. Q3 (harbor)

### Q3a swaps

Every pair of systems with the same `model` and different `scaffold`, 2×2 on shared tasks, a = scaffold sorting first. Flip rate = (n10 + n01)/n with Wilson 95%; Δ = (n01 − n10)/n; p exact McNemar; BH over all swaps in the benchmark. Rule (a): BH q ≥ 0.05; (b): Wilson lower bound of the flip rate > 0.10; (c): that lower bound > the rerun Wilson upper bound (benchmark's own in §1 where it exists, else pooled).


| benchmark | model | a | b | n | n11 | n10 | n01 | n00 | flip | flip lo | flip hi | Δ | p | q | a | b | c | baseline hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| harbor | DeepSeek V4 | claude-code | terminus-2 | 82 | 0 | 3 | 6 | 73 | 0.1098 | 0.0588 | 0.1956 | 0.0366 | 0.5078 | 1 | 1 | 0 | 0 | 0.1646 |
| harbor | GLM 5.2 | claude-code | terminus-2 | 82 | 1 | 10 | 6 | 65 | 0.1951 | 0.1238 | 0.2937 | -0.0488 | 0.4545 | 1 | 1 | 1 | 0 | 0.1646 |
| harbor | GPT-5.5 | codex | terminus-2 | 82 | 13 | 10 | 6 | 53 | 0.1951 | 0.1238 | 0.2937 | -0.0488 | 0.4545 | 1 | 1 | 1 | 0 | 0.1646 |
| harbor | Gemini 3.1 | gemini-cli | terminus-2 | 82 | 4 | 10 | 5 | 63 | 0.1829 | 0.1141 | 0.2801 | -0.0610 | 0.3018 | 1 | 1 | 1 | 0 | 0.1646 |
| harbor | Kimi K2.6 | claude-code | terminus-2 | 82 | 3 | 5 | 4 | 70 | 0.1098 | 0.0588 | 0.1956 | -0.0122 | 1 | 1 | 1 | 0 | 0 | 0.1646 |
| harbor | MiMo V2.5 | claude-code | terminus-2 | 82 | 1 | 4 | 4 | 73 | 0.0976 | 0.0503 | 0.1809 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1646 |
| harbor | MiniMax M3 | claude-code | terminus-2 | 82 | 0 | 7 | 5 | 70 | 0.1463 | 0.0857 | 0.2386 | -0.0244 | 0.7744 | 1 | 1 | 0 | 0 | 0.1646 |
| harbor | Opus 4.8 | claude-code | terminus-2 | 82 | 8 | 10 | 10 | 54 | 0.2439 | 0.1638 | 0.3469 | 0.0000 | 1 | 1 | 1 | 1 | 0 | 0.1646 |
| harbor | Qwen3.7 | claude-code | terminus-2 | 82 | 2 | 3 | 3 | 74 | 0.0732 | 0.0340 | 0.1506 | 0.0000 | 1 | 1 | 1 | 0 | 0 | 0.1646 |


Counts: harbor: (a)+(b) = 4, (a)+(b)+(c) = 0 of 9 (0 on the pooled bound; 0 with the baseline excluding config-change pairs; 0 with clean-id pairs only)


### Q3b quartets

For every scaffold pair (a1 < a2) and every pair of models (m1 < m2) run under both: Δ_a = mean over the four-way shared tasks of (y_m1a − y_m2a). Tier 1: Δ_a1 · Δ_a2 < 0. Tier 2: the BH-all-pairs verdict of (m1a1 vs m2a1) differs from that of (m1a2 vs m2a2) in {m1 higher, m2 higher, unchanged}. Tier 3: permutation BH q < 0.05 and bootstrap interval excludes 0 (§0).


| benchmark | quartets | Tier 1 | ties | Tier 2 | sig→unch | unch→sig | opposite | Tier 3 perm gate | Tier 3 sign gate | both | perm BH only | sign BH only | boot only | perm=sign @0.05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| harbor | 21 | 3 | 4 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 21 |


Tier 3 quartets under either gate (0), with D sums so the sign test can be checked by hand:


| benchmark | m1 | m2 | a1 | a2 | n | Δ_a1 | Δ_a2 | ΣD | D>0 | D<0 | p perm | q perm | p sign | q sign | boot lo | boot hi | gates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


Full quartet table: `results/harbor/q3b_quartets.csv`.


## 5. Harbor 13-grouping table

For each Harbor `benchmark` with ≥ 3 distinct `task_id`, sum the 2×2 of the nine within-model swaps (terminus-2 vs the model's native scaffold) over that grouping's tasks. No test.


| grouping | tasks | n11 | n10 | n01 | n00 |
|---|---|---|---|---|---|
| algotune | 5 | 0 | 2 | 4 | 39 |
| arcagi2 | 5 | 1 | 3 | 1 | 40 |
| bixbench | 5 | 2 | 1 | 6 | 36 |
| featurebench | 4 | 1 | 4 | 1 | 30 |
| gaia | 3 | 1 | 4 | 0 | 22 |
| gaia2 | 5 | 7 | 3 | 4 | 31 |
| gso | 7 | 0 | 4 | 2 | 57 |
| hle | 8 | 4 | 5 | 1 | 62 |
| labbench | 4 | 1 | 7 | 2 | 26 |
| scicode | 3 | 0 | 1 | 0 | 26 |
| swebenchpro | 4 | 3 | 1 | 3 | 29 |
| swebenchverified | 5 | 0 | 3 | 3 | 39 |
| tb | 3 | 3 | 3 | 4 | 17 |


## 6. Rank ranges (exploratory, not pre-registered; added 2026-10-20)

**Exploratory. Not pre-registered.** This is a new view of the pre-registered all-pairs tests, not a new result: no test is rerun, no existing verdict, table or figure changes (DEVIATIONS.md E1 to E7). For each board, the printed ranking is the read's own (pass rate over the tasks a system has an outcome for, exact ties alphabetical by slug). System X is *clearly better* than Y when the pair is separable in the board's all-pairs family and X is the higher of the two on their shared tasks. Then for each system: best rank = 1 + the number of systems clearly better than it; worst rank = K − the number of systems it is clearly better than; width = worst − best (0 means the range is a single rank). Primary: separable = BH q < 0.05 over all K(K−1)/2 pairs, earliest run per replicated cell. Sensitivities: the latest run per replicated cell; uncorrected exact McNemar p ≤ 0.05 in place of BH (the loosest reading, so its ranges are the narrowest, not a better one: about one in twenty pairs of equally good systems would clear it by chance).

**Inputs.** `results/<variant>/q1_pairs.csv` (one row per unordered pair of systems on the board: `a`, `b` with `a` the slug that sorts first, `n_shared`, `n10` = solved by `a` only, `n01` = solved by `b` only, `n11`, `n00`, `p` = exact McNemar p, `q_allpairs`, `sep_bh_allpairs`, `sep_uncorrected`, `excluded`, `higher`) and `results/<variant>/q1_ranking.csv` (`rank`, `slug`, `pass_rate`). Variants: `primary` and `latest` (HAL, earliest / latest run per replicated cell) and `harbor` (one table for all three, no replicated cells). Nothing else is read, so a checker needs only §0 (to rebuild the pair table) and the formulas below.

**Formulas, per board and variant, K = number of systems.**

1. Separable(a, b) = BH-adjusted q < 0.05 over all K(K−1)/2 exact McNemar p-values of the board (§0; pairs with n_shared < 0.9 n_i get no q and are never separable), or, in the `uncorrected` sensitivity, p ≤ 0.05 (same exclusion).
2. Direction: `a` is the higher system if n10 > n01, `b` if n01 > n10. A separable pair always has n10 ≠ n01 (an exact McNemar p of 1 needs n10 = n01).
3. clearly_better(X, Y) = Separable(X, Y) and X is the higher system.
4. best(X) = 1 + #{Y : clearly_better(Y, X)}; worst(X) = K − #{Y : clearly_better(X, Y)}; width(X) = worst(X) − best(X). Since each pair has one direction at most, #better + #beaten ≤ K − 1, hence best ≤ worst always.
5. Printed rank = `rank` in `q1_ranking.csv` of the same variant (the `uncorrected` sensitivity uses the primary ranking). A system's printed rank is outside its range iff best > printed or printed > worst.
6. Summary columns: median and maximum of width over the K systems; single-rank = #{width = 0}; covers rank 1 = #{best = 1}, share = that / K.

### 6a. Summary (primary: BH q < 0.05 over all pairs)

| board | K | separable pairs | excluded pairs | median width | max width | single-rank | covers rank 1 | share covers rank 1 | printed outside range |
|---|---|---|---|---|---|---|---|---|---|
| assistantbench | 30 | 0 | 0 | 29 | 29 | 0 | 30 | 1.000000 | 0 |
| corebench_hard | 56 | 521 | 0 | 37 | 51 | 0 | 2 | 0.035714 | 0 |
| gaia | 34 | 373 | 0 | 12 | 14 | 0 | 3 | 0.088235 | 0 |
| onlinemind2web | 23 | 119 | 0 | 13 | 17 | 0 | 10 | 0.434783 | 0 |
| scicode | 37 | 0 | 0 | 36 | 36 | 0 | 37 | 1.000000 | 0 |
| scienceagentbench | 25 | 92 | 0 | 19 | 21 | 0 | 15 | 0.600000 | 0 |
| swebench_verified_mini | 26 | 211 | 0 | 9 | 13 | 0 | 3 | 0.115385 | 0 |
| taubench_airline | 42 | 204 | 0 | 33 | 38 | 0 | 24 | 0.571429 | 0 |
| usaco | 14 | 71 | 0 | 3 | 5 | 2 | 1 | 0.071429 | 0 |
| harbor | 18 | 35 | 0 | 13 | 17 | 0 | 6 | 0.333333 | 0 |

### 6b. Summary (latest: BH q < 0.05 over all pairs)

| board | K | separable pairs | excluded pairs | median width | max width | single-rank | covers rank 1 | share covers rank 1 | printed outside range |
|---|---|---|---|---|---|---|---|---|---|
| assistantbench | 30 | 0 | 0 | 29 | 29 | 0 | 30 | 1.000000 | 0 |
| corebench_hard | 56 | 548 | 0 | 37.5 | 49 | 0 | 3 | 0.053571 | 0 |
| gaia | 34 | 375 | 0 | 12 | 14 | 0 | 3 | 0.088235 | 0 |
| onlinemind2web | 23 | 119 | 0 | 13 | 17 | 0 | 10 | 0.434783 | 0 |
| scicode | 37 | 0 | 0 | 36 | 36 | 0 | 37 | 1.000000 | 0 |
| scienceagentbench | 25 | 92 | 0 | 19 | 21 | 0 | 15 | 0.600000 | 0 |
| swebench_verified_mini | 26 | 208 | 0 | 9 | 13 | 0 | 6 | 0.230769 | 0 |
| taubench_airline | 42 | 204 | 0 | 33 | 38 | 0 | 24 | 0.571429 | 0 |
| usaco | 14 | 72 | 0 | 3 | 5 | 2 | 1 | 0.071429 | 0 |
| harbor | 18 | 35 | 0 | 13 | 17 | 0 | 6 | 0.333333 | 0 |

### 6c. Summary (uncorrected: exact McNemar p <= 0.05, uncorrected)

| board | K | separable pairs | excluded pairs | median width | max width | single-rank | covers rank 1 | share covers rank 1 | printed outside range |
|---|---|---|---|---|---|---|---|---|---|
| assistantbench | 30 | 0 | 0 | 29 | 29 | 0 | 30 | 1.000000 | 0 |
| corebench_hard | 56 | 665 | 0 | 31 | 45 | 1 | 1 | 0.017857 | 0 |
| gaia | 34 | 382 | 0 | 12 | 14 | 0 | 3 | 0.088235 | 0 |
| onlinemind2web | 23 | 136 | 0 | 10 | 15 | 0 | 10 | 0.434783 | 0 |
| scicode | 37 | 16 | 0 | 36 | 36 | 0 | 29 | 0.783784 | 0 |
| scienceagentbench | 25 | 119 | 0 | 17 | 19 | 0 | 13 | 0.520000 | 0 |
| swebench_verified_mini | 26 | 219 | 0 | 8.5 | 12 | 0 | 3 | 0.115385 | 0 |
| taubench_airline | 42 | 292 | 0 | 30.5 | 34 | 0 | 18 | 0.428571 | 0 |
| usaco | 14 | 72 | 0 | 3 | 4 | 2 | 1 | 0.071429 | 0 |
| harbor | 18 | 53 | 0 | 12 | 15 | 0 | 5 | 0.277778 | 0 |

### 6d. Every system's counts, all three variants

Per system: `better` = #{Y : clearly_better(Y, X)}, `beaten` = #{Y : clearly_better(X, Y)}, from the formulas above on that board's `q1_pairs.csv`; every number in 6a to 6c is a count, median or maximum over these rows. Printed rank is the variant's own ranking (the `uncorrected` rows use the primary ranking).

| variant | board | printed rank | system | better | beaten | best | worst | width |
|---|---|---|---|---|---|---|---|---|
| primary | assistantbench | 1 | deepseek_v3default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 2 | claude_3_7_sonnet_20250219low__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 3 | gpt_4_1_2025_04_14default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 4 | claude_opus_4_1default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 5 | claude_opus_4_1high__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 6 | claude_sonnet_4_5high__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 7 | gpt_4_1_2025_04_14default__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 8 | o3_2025_04_16medium__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 9 | o4_mini_2025_04_16default__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 10 | o4_mini_2025_04_16high__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 11 | o4_mini_2025_04_16high__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 12 | o4_mini_2025_04_16low__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 13 | claude_3_7_sonnet_20250219default__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 14 | claude_3_7_sonnet_20250219high__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 15 | claude_3_7_sonnet_20250219low__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 16 | claude_opus_4_1default__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 17 | claude_sonnet_4_5_20250929default__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 18 | gemini_2_0_flashdefault__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 19 | o4_mini_2025_04_16default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 20 | o4_mini_2025_04_16low__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 21 | claude_3_7_sonnet_20250219default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 22 | claude_3_7_sonnet_20250219high__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 23 | claude_opus_4_1high__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 24 | deepseek_r1default__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 25 | deepseek_r1default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 26 | deepseek_v3default__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 27 | gemini_2_0_flashdefault__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 28 | gpt_5default__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 29 | gpt_5minimal__browser-use | 0 | 0 | 1 | 30 | 29 |
| primary | assistantbench | 30 | o3_2025_04_16default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| primary | corebench_hard | 1 | claude_opus_4_5default__claude_code | 0 | 54 | 1 | 2 | 1 |
| primary | corebench_hard | 2 | claude_sonnet_4_5_20250929default__claude_code | 0 | 47 | 1 | 9 | 8 |
| primary | corebench_hard | 3 | claude_opus_4_1default__coreagent | 1 | 33 | 2 | 23 | 21 |
| primary | corebench_hard | 4 | claude_sonnet_4_20250514default__claude_code | 1 | 27 | 2 | 29 | 27 |
| primary | corebench_hard | 5 | claude_sonnet_4_5high__coreagent | 1 | 24 | 2 | 32 | 30 |
| primary | corebench_hard | 6 | claude_opus_4_1default__claude_code | 2 | 23 | 3 | 33 | 30 |
| primary | corebench_hard | 7 | claude_opus_4_1high__coreagent | 2 | 23 | 3 | 33 | 30 |
| primary | corebench_hard | 8 | claude_opus_4_5_20251101default__coreagent | 1 | 23 | 2 | 33 | 31 |
| primary | corebench_hard | 9 | claude_opus_4_5_20251101high__coreagent | 1 | 23 | 2 | 33 | 31 |
| primary | corebench_hard | 10 | gemini_3_pro_previewdefault__coreagent | 1 | 17 | 2 | 39 | 37 |
| primary | corebench_hard | 11 | claude_3_7_sonnethigh__hal_generalist | 2 | 19 | 3 | 37 | 34 |
| primary | corebench_hard | 12 | claude_sonnet_4_5default__coreagent | 1 | 16 | 2 | 40 | 38 |
| primary | corebench_hard | 13 | claude_3_7_sonnet_20250219default__coreagent | 2 | 16 | 3 | 40 | 37 |
| primary | corebench_hard | 14 | claude_opus_4_1default__hal_generalist | 2 | 17 | 3 | 39 | 36 |
| primary | corebench_hard | 15 | gemini_3_pro_previewdefault__hal_generalist | 2 | 16 | 3 | 40 | 37 |
| primary | corebench_hard | 16 | claude_3_7_sonnet_20250219low__coreagent | 2 | 15 | 3 | 41 | 38 |
| primary | corebench_hard | 17 | claude_opus_4_1high__hal_generalist | 2 | 16 | 3 | 40 | 37 |
| primary | corebench_hard | 18 | claude_opus_4_5_20251101default__hal_generalist | 2 | 10 | 3 | 46 | 43 |
| primary | corebench_hard | 19 | claude_sonnet_4_20250514high__coreagent | 2 | 16 | 3 | 40 | 37 |
| primary | corebench_hard | 20 | claude_sonnet_4_5default__hal_generalist | 2 | 13 | 3 | 43 | 40 |
| primary | corebench_hard | 21 | gpt_4_1_2025_04_14default__coreagent | 2 | 15 | 3 | 41 | 38 |
| primary | corebench_hard | 22 | claude_3_7_sonnet_20250219high__hal_generalist | 2 | 13 | 3 | 43 | 40 |
| primary | corebench_hard | 23 | claude_3_7_sonnetdefault__hal_generalist | 3 | 11 | 4 | 45 | 41 |
| primary | corebench_hard | 24 | claude_opus_4_5_20251101high__hal_generalist | 2 | 7 | 3 | 49 | 46 |
| primary | corebench_hard | 25 | claude_sonnet_4_20250514default__coreagent | 3 | 5 | 4 | 51 | 47 |
| primary | corebench_hard | 26 | claude_sonnet_4_5high__hal_generalist | 3 | 7 | 4 | 49 | 45 |
| primary | corebench_hard | 27 | claude_3_7_sonnet_20250219low__hal_generalist | 3 | 3 | 4 | 53 | 49 |
| primary | corebench_hard | 28 | o4_mini_2025_04_16high__coreagent | 4 | 3 | 5 | 53 | 48 |
| primary | corebench_hard | 29 | claude_3_7_sonnet_20250219high__coreagent | 5 | 2 | 6 | 54 | 48 |
| primary | corebench_hard | 30 | o3_2025_04_16default__coreagent | 3 | 1 | 4 | 55 | 51 |
| primary | corebench_hard | 31 | o4_mini_2025_04_16high__hal_generalist | 4 | 3 | 5 | 53 | 48 |
| primary | corebench_hard | 32 | gemini_2_5_pro_preview_03_25default__coreagent | 4 | 1 | 5 | 55 | 50 |
| primary | corebench_hard | 33 | o3_2025_04_16medium__hal_generalist | 4 | 1 | 5 | 55 | 50 |
| primary | corebench_hard | 34 | deepseek_chat_v3_1default__coreagent | 9 | 0 | 10 | 56 | 46 |
| primary | corebench_hard | 35 | o3_mini_2025_01_31low__coreagent | 8 | 1 | 9 | 55 | 46 |
| primary | corebench_hard | 36 | deepseek_v3default__coreagent | 9 | 0 | 10 | 56 | 46 |
| primary | corebench_hard | 37 | o4_mini_2025_04_16low__coreagent | 11 | 0 | 12 | 56 | 44 |
| primary | corebench_hard | 38 | o3_2025_04_16default__hal_generalist | 9 | 0 | 10 | 56 | 46 |
| primary | corebench_hard | 39 | o3_mini_2025_01_31medium__coreagent | 12 | 0 | 13 | 56 | 43 |
| primary | corebench_hard | 40 | o4_mini_2025_04_16low__hal_generalist | 10 | 0 | 11 | 56 | 45 |
| primary | corebench_hard | 41 | gpt_4_1_2025_04_14default__hal_generalist | 20 | 0 | 21 | 56 | 35 |
| primary | corebench_hard | 42 | claude_haiku_4_5default__coreagent | 18 | 0 | 19 | 56 | 37 |
| primary | corebench_hard | 43 | gemini_2_0_flashdefault__coreagent | 21 | 0 | 22 | 56 | 34 |
| primary | corebench_hard | 44 | gpt_5medium__hal_generalist | 22 | 0 | 23 | 56 | 33 |
| primary | corebench_hard | 45 | gpt_oss_120bdefault__coreagent | 19 | 0 | 20 | 56 | 36 |
| primary | corebench_hard | 46 | gpt_oss_120bhigh__coreagent | 20 | 0 | 21 | 56 | 35 |
| primary | corebench_hard | 47 | claude_3_7_sonnet_20250219default__hal_generalist | 25 | 0 | 26 | 56 | 30 |
| primary | corebench_hard | 48 | deepseek_chat_v3_0324default__hal_generalist | 23 | 0 | 24 | 56 | 32 |
| primary | corebench_hard | 49 | deepseek_r1_0528default__hal_generalist | 25 | 0 | 26 | 56 | 30 |
| primary | corebench_hard | 50 | deepseek_r1default__coreagent | 24 | 0 | 25 | 56 | 31 |
| primary | corebench_hard | 51 | deepseek_v3default__hal_generalist | 24 | 0 | 25 | 56 | 31 |
| primary | corebench_hard | 52 | gpt_oss_120bdefault__hal_generalist | 24 | 0 | 25 | 56 | 31 |
| primary | corebench_hard | 53 | gpt_oss_120bhigh__hal_generalist | 25 | 0 | 26 | 56 | 30 |
| primary | corebench_hard | 54 | deepseek_r1default__hal_generalist | 30 | 0 | 31 | 56 | 25 |
| primary | corebench_hard | 55 | gemini_2_0_flashdefault__hal_generalist | 30 | 0 | 31 | 56 | 25 |
| primary | corebench_hard | 56 | gemini_2_5_pro_preview_03_25default__hal_generalist | 32 | 0 | 33 | 56 | 23 |
| primary | gaia | 1 | claude_sonnet_4_5default__hal_generalist | 0 | 31 | 1 | 3 | 2 |
| primary | gaia | 2 | claude_sonnet_4_5high__hal_generalist | 0 | 27 | 1 | 7 | 6 |
| primary | gaia | 3 | claude_opus_4_1high__hal_generalist | 0 | 25 | 1 | 9 | 8 |
| primary | gaia | 4 | claude_opus_4_20250514high__hal_generalist | 1 | 20 | 2 | 14 | 12 |
| primary | gaia | 5 | claude_3_7_sonnet_20250219high__hal_generalist | 1 | 20 | 2 | 14 | 12 |
| primary | gaia | 6 | claude_opus_4_1default__hal_generalist | 1 | 20 | 2 | 14 | 12 |
| primary | gaia | 7 | gpt_5_2025_08_07default__hf_open_deep_research | 1 | 20 | 2 | 14 | 12 |
| primary | gaia | 8 | claude_haiku_4_5default__hal_generalist | 2 | 19 | 3 | 15 | 12 |
| primary | gaia | 9 | gpt_5_2025_08_07default__hal_generalist | 2 | 17 | 3 | 17 | 14 |
| primary | gaia | 10 | o4_mini_2025_04_16low__hal_generalist | 3 | 17 | 4 | 17 | 13 |
| primary | gaia | 11 | claude_opus_4default__hf_open_deep_research | 3 | 16 | 4 | 18 | 14 |
| primary | gaia | 12 | claude_3_7_sonnet_20250219default__hal_generalist | 3 | 16 | 4 | 18 | 14 |
| primary | gaia | 13 | o4_mini_2025_04_16high__hf_open_deep_research | 3 | 16 | 4 | 18 | 14 |
| primary | gaia | 14 | o4_mini_2025_04_16high__hal_generalist | 3 | 16 | 4 | 18 | 14 |
| primary | gaia | 15 | gpt_4_1_2025_04_14default__hf_open_deep_research | 7 | 16 | 8 | 18 | 10 |
| primary | gaia | 16 | gpt_4_1_2025_04_14default__hal_generalist | 8 | 16 | 9 | 18 | 9 |
| primary | gaia | 17 | o4_mini_2025_04_16low__hf_open_deep_research | 8 | 16 | 9 | 18 | 9 |
| primary | gaia | 18 | o3_mini_2025_01_31high__hal_generalist | 10 | 13 | 11 | 21 | 10 |
| primary | gaia | 19 | claude_3_7_sonnet_20250219default__hf_open_deep_research | 17 | 4 | 18 | 30 | 12 |
| primary | gaia | 20 | deepseek_v3default__hal_generalist | 17 | 4 | 18 | 30 | 12 |
| primary | gaia | 21 | claude_3_7_sonnet_20250219high__hf_open_deep_research | 17 | 4 | 18 | 30 | 12 |
| primary | gaia | 22 | o3_mini_2025_01_31low__hal_generalist | 18 | 3 | 19 | 31 | 12 |
| primary | gaia | 23 | gemini_2_0_flashdefault__hal_generalist | 18 | 3 | 19 | 31 | 12 |
| primary | gaia | 24 | o3_2025_04_16default__hf_open_deep_research | 18 | 3 | 19 | 31 | 12 |
| primary | gaia | 25 | claude_sonnet_4_5default__hf_open_deep_research | 18 | 2 | 19 | 32 | 13 |
| primary | gaia | 26 | claude_sonnet_4_5high__hf_open_deep_research | 18 | 2 | 19 | 32 | 13 |
| primary | gaia | 27 | claude_opus_4_20250514default__hal_generalist | 18 | 2 | 19 | 32 | 13 |
| primary | gaia | 28 | deepseek_r1default__hal_generalist | 18 | 2 | 19 | 32 | 13 |
| primary | gaia | 29 | claude_opus_4_1default__hf_open_deep_research | 18 | 1 | 19 | 33 | 14 |
| primary | gaia | 30 | deepseek_v3default__hf_open_deep_research | 18 | 2 | 19 | 32 | 13 |
| primary | gaia | 31 | deepseek_r1default__hf_open_deep_research | 21 | 0 | 22 | 34 | 12 |
| primary | gaia | 32 | deepseek_chat_v3_0324default__hal_generalist | 24 | 0 | 25 | 34 | 9 |
| primary | gaia | 33 | gemini_2_0_flashdefault__hf_open_deep_research | 29 | 0 | 30 | 34 | 4 |
| primary | gaia | 34 | o3_mini_2025_01_31high__hf_open_deep_research | 30 | 0 | 31 | 34 | 3 |
| primary | onlinemind2web | 1 | gpt_5_2025_08_07medium__seeact | 0 | 13 | 1 | 10 | 9 |
| primary | onlinemind2web | 2 | gemini_2_5_pro_preview_03_25default__browser-use | 0 | 13 | 1 | 10 | 9 |
| primary | onlinemind2web | 3 | claude_sonnet_4_20250514default__browser-use | 0 | 13 | 1 | 10 | 9 |
| primary | onlinemind2web | 4 | claude_3_7_sonnet_20250219high__browser-use | 0 | 9 | 1 | 14 | 13 |
| primary | onlinemind2web | 5 | claude_sonnet_4_20250514high__browser-use | 0 | 11 | 1 | 12 | 11 |
| primary | onlinemind2web | 6 | o3_2025_04_16default__seeact | 0 | 11 | 1 | 12 | 11 |
| primary | onlinemind2web | 7 | claude_3_7_sonnet_20250219default__browser-use | 0 | 9 | 1 | 14 | 13 |
| primary | onlinemind2web | 8 | claude_sonnet_4_20250514default__seeact | 0 | 6 | 1 | 17 | 16 |
| primary | onlinemind2web | 9 | claude_sonnet_4_20250514high__seeact | 0 | 6 | 1 | 17 | 16 |
| primary | onlinemind2web | 10 | gpt_4_1_2025_04_14default__browser-use | 0 | 6 | 1 | 17 | 16 |
| primary | onlinemind2web | 11 | deepseek_v3default__browser-use | 4 | 3 | 5 | 20 | 15 |
| primary | onlinemind2web | 12 | gpt_5_2025_08_07medium__browser-use | 3 | 2 | 4 | 21 | 17 |
| primary | onlinemind2web | 13 | o4_mini_2025_04_16high__seeact | 4 | 2 | 5 | 21 | 16 |
| primary | onlinemind2web | 14 | o4_mini_2025_04_16low__seeact | 5 | 2 | 6 | 21 | 15 |
| primary | onlinemind2web | 15 | claude_3_7_sonnet_20250219high__seeact | 7 | 2 | 8 | 21 | 13 |
| primary | onlinemind2web | 16 | gpt_4_1_2025_04_14default__seeact | 7 | 2 | 8 | 21 | 13 |
| primary | onlinemind2web | 17 | gemini_2_0_flashdefault__browser-use | 10 | 2 | 11 | 21 | 10 |
| primary | onlinemind2web | 18 | o3_2025_04_16default__browser-use | 7 | 2 | 8 | 21 | 13 |
| primary | onlinemind2web | 19 | claude_3_7_sonnet_20250219default__seeact | 10 | 2 | 11 | 21 | 10 |
| primary | onlinemind2web | 20 | gemini_2_0_flashdefault__seeact | 10 | 2 | 11 | 21 | 10 |
| primary | onlinemind2web | 21 | deepseek_r1default__browser-use | 11 | 1 | 12 | 22 | 10 |
| primary | onlinemind2web | 22 | o4_mini_2025_04_16high__browser-use | 20 | 0 | 21 | 23 | 2 |
| primary | onlinemind2web | 23 | o4_mini_2025_04_16low__browser-use | 21 | 0 | 22 | 23 | 1 |
| primary | scicode | 1 | o3_2025_04_16default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 2 | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 3 | claude_opus_4_1default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 4 | claude_opus_4_1high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 5 | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 6 | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 7 | gpt_5default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 8 | o3_2025_04_16low__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 9 | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 10 | o4_mini_2025_04_16low__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 11 | claude_3_7_sonnet_20250219high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 12 | o3_2025_04_16default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 13 | o4_mini_2025_04_16high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 14 | o4_mini_2025_04_16low__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 15 | claude_3_7_sonnet_20250219default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 16 | claude_3_7_sonnet_20250219default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 17 | claude_3_7_sonnet_20250219high__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 18 | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 19 | claude_sonnet_4_5_20250929default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 20 | deepseek_v3default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 21 | o3_2025_04_16default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 22 | o4_mini_2025_04_16default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 23 | o4_mini_2025_04_16high__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 24 | claude_sonnet_4_5high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 25 | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 26 | gemini_2_0_flashdefault__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 27 | gpt_4_1_2025_04_14default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 28 | gpt_4_1_2025_04_14default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 29 | o4_mini_2025_04_16default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 30 | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 31 | claude_haiku_4_5default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 32 | deepseek_r1default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 33 | deepseek_r1default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 34 | deepseek_r1default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 35 | deepseek_v3default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 36 | deepseek_v3default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| primary | scicode | 37 | gemini_2_0_flashdefault__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| primary | scienceagentbench | 1 | o3_2025_04_16medium__sab_selfdebug | 0 | 10 | 1 | 15 | 14 |
| primary | scienceagentbench | 2 | claude_3_7_sonnet_20250219high__sab_selfdebug | 0 | 7 | 1 | 18 | 17 |
| primary | scienceagentbench | 3 | claude_sonnet_4_5_20250929high__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| primary | scienceagentbench | 4 | gpt_5_2025_08_07medium__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| primary | scienceagentbench | 5 | claude_sonnet_4_5_20250929default__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| primary | scienceagentbench | 6 | claude_opus_4_1_20250805default__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| primary | scienceagentbench | 7 | o4_mini_2025_04_16high__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| primary | scienceagentbench | 8 | o4_mini_2025_04_16low__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| primary | scienceagentbench | 9 | claude_opus_4_1_20250805high__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| primary | scienceagentbench | 10 | claude_3_7_sonnet_20250219low__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| primary | scienceagentbench | 11 | gpt_4_1_2025_04_14default__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| primary | scienceagentbench | 12 | claude_haiku_4_5_20251001high__sab_selfdebug | 0 | 4 | 1 | 21 | 20 |
| primary | scienceagentbench | 13 | deepseek_r1default__sab_selfdebug | 0 | 4 | 1 | 21 | 20 |
| primary | scienceagentbench | 14 | claude_3_7_sonnet_20250219default__sab_selfdebug | 0 | 3 | 1 | 22 | 21 |
| primary | scienceagentbench | 15 | o4_mini_2025_04_16high__hal_generalist | 0 | 3 | 1 | 22 | 21 |
| primary | scienceagentbench | 16 | o4_mini_2025_04_16low__hal_generalist | 2 | 2 | 3 | 23 | 20 |
| primary | scienceagentbench | 17 | claude_haiku_4_5_20251001default__sab_selfdebug | 1 | 2 | 2 | 23 | 21 |
| primary | scienceagentbench | 18 | gemini_2_5_pro_preview_03_25default__sab_selfdebug | 1 | 2 | 2 | 23 | 21 |
| primary | scienceagentbench | 19 | claude_3_7_sonnet_20250219high__hal_generalist | 1 | 2 | 2 | 23 | 21 |
| primary | scienceagentbench | 20 | deepseek_v3default__sab_selfdebug | 6 | 1 | 7 | 24 | 17 |
| primary | scienceagentbench | 21 | gemini_2_0_flashdefault__sab_selfdebug | 11 | 1 | 12 | 24 | 12 |
| primary | scienceagentbench | 22 | claude_3_7_sonnet_20250219default__hal_generalist | 14 | 1 | 15 | 24 | 9 |
| primary | scienceagentbench | 23 | o3_2025_04_16default__hal_generalist | 14 | 1 | 15 | 24 | 9 |
| primary | scienceagentbench | 24 | gpt_4_1_2025_04_14default__hal_generalist | 19 | 0 | 20 | 25 | 5 |
| primary | scienceagentbench | 25 | deepseek_v3default__hal_generalist | 23 | 0 | 24 | 25 | 1 |
| primary | swebench_verified_mini | 1 | claude_sonnet_4_5_20250929default__sweagent | 0 | 23 | 1 | 3 | 2 |
| primary | swebench_verified_mini | 2 | claude_opus_4_1_20250805default__sweagent | 0 | 20 | 1 | 6 | 5 |
| primary | swebench_verified_mini | 3 | gpt_5_2025_08_07default__sweagent | 0 | 20 | 1 | 6 | 5 |
| primary | swebench_verified_mini | 4 | claude_opus_4_1_20250805high__hal_generalist | 1 | 18 | 2 | 8 | 6 |
| primary | swebench_verified_mini | 5 | o3_2025_04_16default__sweagent | 1 | 15 | 2 | 11 | 9 |
| primary | swebench_verified_mini | 6 | claude_opus_4_1_20250805default__hal_generalist | 1 | 16 | 2 | 10 | 8 |
| primary | swebench_verified_mini | 7 | claude_haiku_4_5_20251001high__hal_generalist | 3 | 14 | 4 | 12 | 8 |
| primary | swebench_verified_mini | 8 | claude_sonnet_4_5_20250929high__hal_generalist | 3 | 11 | 4 | 15 | 11 |
| primary | swebench_verified_mini | 9 | claude_3_7_sonnet_20250219high__hal_generalist | 4 | 11 | 5 | 15 | 10 |
| primary | swebench_verified_mini | 10 | claude_opus_4_20250514default__hal_generalist | 4 | 11 | 5 | 15 | 10 |
| primary | swebench_verified_mini | 11 | claude_sonnet_4_5_20250929default__hal_generalist | 5 | 11 | 6 | 15 | 9 |
| primary | swebench_verified_mini | 12 | claude_opus_4_20250514high__hal_generalist | 6 | 10 | 7 | 16 | 9 |
| primary | swebench_verified_mini | 13 | claude_3_7_sonnet_20250219default__hal_generalist | 7 | 9 | 8 | 17 | 9 |
| primary | swebench_verified_mini | 14 | claude_haiku_4_5_20251001default__hal_generalist | 7 | 9 | 8 | 17 | 9 |
| primary | swebench_verified_mini | 15 | claude_haiku_4_5default__hal_generalist | 7 | 8 | 8 | 18 | 10 |
| primary | swebench_verified_mini | 16 | gpt_5_2025_08_07medium__hal_generalist | 11 | 5 | 12 | 21 | 9 |
| primary | swebench_verified_mini | 17 | deepseek_v3default__hal_generalist | 12 | 0 | 13 | 26 | 13 |
| primary | swebench_verified_mini | 18 | deepseek_r1default__hal_generalist | 15 | 0 | 16 | 26 | 10 |
| primary | swebench_verified_mini | 19 | o4_mini_2025_04_16low__hal_generalist | 14 | 0 | 15 | 26 | 11 |
| primary | swebench_verified_mini | 20 | gemini_2_0_flashdefault__hal_generalist | 15 | 0 | 16 | 26 | 10 |
| primary | swebench_verified_mini | 21 | gpt_4_1_2025_04_14default__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| primary | swebench_verified_mini | 22 | gpt_4o_2024_11_20default__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| primary | swebench_verified_mini | 23 | o4_mini_2025_04_16high__hal_generalist | 15 | 0 | 16 | 26 | 10 |
| primary | swebench_verified_mini | 24 | o3_2025_04_16medium__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| primary | swebench_verified_mini | 25 | o3_mini_2025_01_31high__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| primary | swebench_verified_mini | 26 | o3_mini_2025_01_31low__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| primary | taubench_airline | 1 | claude_opus_4_20250514high__taubench_fewshot | 0 | 18 | 1 | 24 | 23 |
| primary | taubench_airline | 2 | claude_opus_4_1high__taubench_fewshot | 0 | 17 | 1 | 25 | 24 |
| primary | taubench_airline | 3 | o4_mini_2025_04_16high__taubench_fewshot | 0 | 15 | 1 | 27 | 26 |
| primary | taubench_airline | 4 | claude_3_7_sonnet_20250219default__hal_generalist | 0 | 9 | 1 | 33 | 32 |
| primary | taubench_airline | 5 | claude_opus_4_20250514default__taubench_fewshot | 0 | 9 | 1 | 33 | 32 |
| primary | taubench_airline | 6 | gpt_4_1_2025_04_14default__taubench_fewshot | 0 | 9 | 1 | 33 | 32 |
| primary | taubench_airline | 7 | o4_mini_2025_04_16high__taubench_toolcalling | 0 | 9 | 1 | 33 | 32 |
| primary | taubench_airline | 8 | claude_opus_4_1default__hal_generalist | 0 | 7 | 1 | 35 | 34 |
| primary | taubench_airline | 9 | claude_opus_4_1default__taubench_fewshot | 0 | 9 | 1 | 33 | 32 |
| primary | taubench_airline | 10 | o3_2025_04_16medium__taubench_toolcalling | 0 | 9 | 1 | 33 | 32 |
| primary | taubench_airline | 11 | claude_3_7_sonnethigh__taubench_toolcalling | 0 | 9 | 1 | 33 | 32 |
| primary | taubench_airline | 12 | claude_opus_4_1high__taubench_toolcalling | 0 | 8 | 1 | 34 | 33 |
| primary | taubench_airline | 13 | gpt_5high__taubench_fewshot | 0 | 8 | 1 | 34 | 33 |
| primary | taubench_airline | 14 | claude_opus_4_1default__taubench_toolcalling | 0 | 7 | 1 | 35 | 34 |
| primary | taubench_airline | 15 | gpt_5minimal__taubench_fewshot | 0 | 7 | 1 | 35 | 34 |
| primary | taubench_airline | 16 | gpt_5_2025_08_07medium__taubench_toolcalling | 0 | 6 | 1 | 36 | 35 |
| primary | taubench_airline | 17 | o3_2025_04_16default__taubench_fewshot | 0 | 5 | 1 | 37 | 36 |
| primary | taubench_airline | 18 | o4_mini_2025_04_16low__taubench_fewshot | 0 | 8 | 1 | 34 | 33 |
| primary | taubench_airline | 19 | deepseek_chatdefault__taubench_toolcalling | 1 | 5 | 2 | 37 | 35 |
| primary | taubench_airline | 20 | claude_3_7_sonnet_20250219high__hal_generalist | 0 | 4 | 1 | 38 | 37 |
| primary | taubench_airline | 21 | claude_3_7_sonnetdefault__taubench_toolcalling | 0 | 3 | 1 | 39 | 38 |
| primary | taubench_airline | 22 | claude_opus_4_20250514default__hal_generalist | 0 | 4 | 1 | 38 | 37 |
| primary | taubench_airline | 23 | claude_opus_4_20250514high__hal_generalist | 0 | 5 | 1 | 37 | 36 |
| primary | taubench_airline | 24 | gemini_2_0_flashdefault__taubench_fewshot | 0 | 3 | 1 | 39 | 38 |
| primary | taubench_airline | 25 | o3_2025_04_03default__taubench_fewshot | 0 | 4 | 1 | 38 | 37 |
| primary | taubench_airline | 26 | o3_mini_2025_01_31high__taubench_fewshot | 2 | 1 | 3 | 41 | 38 |
| primary | taubench_airline | 27 | gpt_5minimal__hal_generalist | 2 | 1 | 3 | 41 | 38 |
| primary | taubench_airline | 28 | deepseek_r1default__taubench_fewshot | 3 | 1 | 4 | 41 | 37 |
| primary | taubench_airline | 29 | deepseek_r1default__taubench_toolcalling | 3 | 1 | 4 | 41 | 37 |
| primary | taubench_airline | 30 | gpt_4_1_2025_04_14default__taubench_toolcalling | 3 | 1 | 4 | 41 | 37 |
| primary | taubench_airline | 31 | o4_mini_2025_04_16low__taubench_toolcalling | 3 | 1 | 4 | 41 | 37 |
| primary | taubench_airline | 32 | deepseek_v3default__taubench_fewshot | 3 | 1 | 4 | 41 | 37 |
| primary | taubench_airline | 33 | claude_opus_4_1high__hal_generalist | 3 | 0 | 4 | 42 | 38 |
| primary | taubench_airline | 34 | gpt_5high__hal_generalist | 11 | 0 | 12 | 42 | 30 |
| primary | taubench_airline | 35 | gemini_2_0_flash_001high__taubench_toolcalling | 12 | 0 | 13 | 42 | 29 |
| primary | taubench_airline | 36 | gemini_2_0_flashdefault__hal_generalist | 16 | 0 | 17 | 42 | 25 |
| primary | taubench_airline | 37 | o4_mini_2025_04_16low__hal_generalist | 17 | 0 | 18 | 42 | 24 |
| primary | taubench_airline | 38 | o3_2025_04_16default__hal_generalist | 20 | 0 | 21 | 42 | 21 |
| primary | taubench_airline | 39 | deepseek_v3default__hal_generalist | 25 | 0 | 26 | 42 | 16 |
| primary | taubench_airline | 40 | o4_mini_2025_04_16high__hal_generalist | 23 | 0 | 24 | 42 | 18 |
| primary | taubench_airline | 41 | gpt_4_1_2025_04_14default__hal_generalist | 25 | 0 | 26 | 42 | 16 |
| primary | taubench_airline | 42 | deepseek_r1default__hal_generalist | 32 | 0 | 33 | 42 | 9 |
| primary | usaco | 1 | gpt_5_2025_08_07default__usaco_episodic_semantic | 0 | 13 | 1 | 1 | 0 |
| primary | usaco | 2 | o4_mini_2025_04_16high__usaco_episodic_semantic | 1 | 12 | 2 | 2 | 0 |
| primary | usaco | 3 | o3_mini_2025_01_31high__usaco_episodic_semantic | 2 | 8 | 3 | 6 | 3 |
| primary | usaco | 4 | claude_opus_4_1default__usaco_episodic_semantic | 2 | 8 | 3 | 6 | 3 |
| primary | usaco | 5 | o3_2025_04_16default__usaco_episodic_semantic | 2 | 8 | 3 | 6 | 3 |
| primary | usaco | 6 | gpt_4_1_2025_04_14default__usaco_episodic_semantic | 2 | 8 | 3 | 6 | 3 |
| primary | usaco | 7 | deepseek_v3default__usaco_episodic_semantic | 6 | 5 | 7 | 9 | 2 |
| primary | usaco | 8 | deepseek_r1default__usaco_episodic_semantic | 6 | 5 | 7 | 9 | 2 |
| primary | usaco | 9 | o3_mini_2025_01_31low__usaco_episodic_semantic | 6 | 4 | 7 | 10 | 3 |
| primary | usaco | 10 | o4_mini_2025_04_16low__usaco_episodic_semantic | 8 | 0 | 9 | 14 | 5 |
| primary | usaco | 11 | claude_3_7_sonnet_20250219default__usaco_episodic_semantic | 9 | 0 | 10 | 14 | 4 |
| primary | usaco | 12 | gemini_2_0_flashdefault__usaco_episodic_semantic | 9 | 0 | 10 | 14 | 4 |
| primary | usaco | 13 | claude_3_7_sonnet_20250219high__usaco_episodic_semantic | 9 | 0 | 10 | 14 | 4 |
| primary | usaco | 14 | gpt_4_1_2025_04_14default__hal_generalist | 9 | 0 | 10 | 14 | 4 |
| primary | harbor | 1 | GPT-5.5__codex | 0 | 12 | 1 | 6 | 5 |
| primary | harbor | 2 | GPT-5.5__terminus-2 | 0 | 8 | 1 | 10 | 9 |
| primary | harbor | 3 | Opus 4.8__claude-code | 0 | 7 | 1 | 11 | 10 |
| primary | harbor | 4 | Opus 4.8__terminus-2 | 0 | 7 | 1 | 11 | 10 |
| primary | harbor | 5 | Gemini 3.1__gemini-cli | 0 | 1 | 1 | 17 | 16 |
| primary | harbor | 6 | GLM 5.2__claude-code | 0 | 0 | 1 | 18 | 17 |
| primary | harbor | 7 | Gemini 3.1__terminus-2 | 1 | 0 | 2 | 18 | 16 |
| primary | harbor | 8 | Kimi K2.6__claude-code | 1 | 0 | 2 | 18 | 16 |
| primary | harbor | 9 | GLM 5.2__terminus-2 | 2 | 0 | 3 | 18 | 15 |
| primary | harbor | 10 | Kimi K2.6__terminus-2 | 1 | 0 | 2 | 18 | 16 |
| primary | harbor | 11 | MiniMax M3__claude-code | 1 | 0 | 2 | 18 | 16 |
| primary | harbor | 12 | DeepSeek V4__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| primary | harbor | 13 | MiMo V2.5__claude-code | 4 | 0 | 5 | 18 | 13 |
| primary | harbor | 14 | MiMo V2.5__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| primary | harbor | 15 | MiniMax M3__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| primary | harbor | 16 | Qwen3.7__claude-code | 4 | 0 | 5 | 18 | 13 |
| primary | harbor | 17 | Qwen3.7__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| primary | harbor | 18 | DeepSeek V4__claude-code | 5 | 0 | 6 | 18 | 12 |
| latest | assistantbench | 1 | claude_opus_4_1high__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 2 | deepseek_v3default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 3 | claude_3_7_sonnet_20250219low__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 4 | gpt_4_1_2025_04_14default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 5 | claude_opus_4_1default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 6 | claude_sonnet_4_5high__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 7 | gpt_4_1_2025_04_14default__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 8 | o3_2025_04_16medium__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 9 | o4_mini_2025_04_16default__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 10 | o4_mini_2025_04_16high__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 11 | o4_mini_2025_04_16high__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 12 | o4_mini_2025_04_16low__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 13 | claude_3_7_sonnet_20250219default__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 14 | claude_3_7_sonnet_20250219high__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 15 | claude_3_7_sonnet_20250219low__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 16 | claude_opus_4_1default__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 17 | claude_sonnet_4_5_20250929default__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 18 | gemini_2_0_flashdefault__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 19 | o4_mini_2025_04_16default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 20 | o4_mini_2025_04_16low__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 21 | claude_3_7_sonnet_20250219default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 22 | claude_3_7_sonnet_20250219high__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 23 | claude_opus_4_1high__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 24 | deepseek_r1default__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 25 | deepseek_r1default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 26 | deepseek_v3default__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 27 | gemini_2_0_flashdefault__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 28 | gpt_5default__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 29 | gpt_5minimal__browser-use | 0 | 0 | 1 | 30 | 29 |
| latest | assistantbench | 30 | o3_2025_04_16default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| latest | corebench_hard | 1 | claude_opus_4_5default__claude_code | 0 | 53 | 1 | 3 | 2 |
| latest | corebench_hard | 2 | claude_opus_4_5_20251101default__coreagent | 0 | 53 | 1 | 3 | 2 |
| latest | corebench_hard | 3 | claude_sonnet_4_5_20250929default__claude_code | 0 | 47 | 1 | 9 | 8 |
| latest | corebench_hard | 4 | claude_opus_4_1default__coreagent | 2 | 32 | 3 | 24 | 21 |
| latest | corebench_hard | 5 | claude_sonnet_4_20250514default__claude_code | 2 | 25 | 3 | 31 | 28 |
| latest | corebench_hard | 6 | claude_sonnet_4_5high__coreagent | 2 | 23 | 3 | 33 | 30 |
| latest | corebench_hard | 7 | claude_opus_4_1default__claude_code | 3 | 22 | 4 | 34 | 30 |
| latest | corebench_hard | 8 | claude_opus_4_1high__coreagent | 3 | 22 | 4 | 34 | 30 |
| latest | corebench_hard | 9 | claude_opus_4_5_20251101high__coreagent | 2 | 21 | 3 | 35 | 32 |
| latest | corebench_hard | 10 | gemini_3_pro_previewdefault__coreagent | 2 | 16 | 3 | 40 | 37 |
| latest | corebench_hard | 11 | claude_3_7_sonnethigh__hal_generalist | 3 | 17 | 4 | 39 | 35 |
| latest | corebench_hard | 12 | claude_sonnet_4_5default__coreagent | 2 | 14 | 3 | 42 | 39 |
| latest | corebench_hard | 13 | claude_3_7_sonnet_20250219default__coreagent | 3 | 15 | 4 | 41 | 37 |
| latest | corebench_hard | 14 | claude_opus_4_1default__hal_generalist | 3 | 15 | 4 | 41 | 37 |
| latest | corebench_hard | 15 | gemini_3_pro_previewdefault__hal_generalist | 3 | 14 | 4 | 42 | 38 |
| latest | corebench_hard | 16 | o4_mini_2025_04_16high__hal_generalist | 3 | 16 | 4 | 40 | 36 |
| latest | corebench_hard | 17 | claude_3_7_sonnet_20250219low__coreagent | 3 | 13 | 4 | 43 | 39 |
| latest | corebench_hard | 18 | claude_opus_4_1high__hal_generalist | 3 | 14 | 4 | 42 | 38 |
| latest | corebench_hard | 19 | claude_opus_4_5_20251101default__hal_generalist | 3 | 10 | 4 | 46 | 42 |
| latest | corebench_hard | 20 | claude_sonnet_4_20250514high__coreagent | 3 | 14 | 4 | 42 | 38 |
| latest | corebench_hard | 21 | claude_sonnet_4_5default__hal_generalist | 3 | 12 | 4 | 44 | 40 |
| latest | corebench_hard | 22 | gpt_4_1_2025_04_14default__coreagent | 3 | 13 | 4 | 43 | 39 |
| latest | corebench_hard | 23 | claude_3_7_sonnet_20250219high__hal_generalist | 3 | 11 | 4 | 45 | 41 |
| latest | corebench_hard | 24 | claude_3_7_sonnetdefault__hal_generalist | 4 | 10 | 5 | 46 | 41 |
| latest | corebench_hard | 25 | claude_opus_4_5_20251101high__hal_generalist | 3 | 7 | 4 | 49 | 45 |
| latest | corebench_hard | 26 | claude_sonnet_4_20250514default__coreagent | 4 | 5 | 5 | 51 | 46 |
| latest | corebench_hard | 27 | claude_sonnet_4_5high__hal_generalist | 4 | 7 | 5 | 49 | 44 |
| latest | corebench_hard | 28 | claude_3_7_sonnet_20250219low__hal_generalist | 4 | 4 | 5 | 52 | 47 |
| latest | corebench_hard | 29 | o4_mini_2025_04_16high__coreagent | 5 | 4 | 6 | 52 | 46 |
| latest | corebench_hard | 30 | claude_3_7_sonnet_20250219high__coreagent | 6 | 4 | 7 | 52 | 45 |
| latest | corebench_hard | 31 | o3_2025_04_16default__coreagent | 4 | 4 | 5 | 52 | 47 |
| latest | corebench_hard | 32 | claude_3_7_sonnet_20250219default__hal_generalist | 5 | 3 | 6 | 53 | 47 |
| latest | corebench_hard | 33 | gemini_2_5_pro_preview_03_25default__coreagent | 5 | 1 | 6 | 55 | 49 |
| latest | corebench_hard | 34 | gpt_4_1_2025_04_14default__hal_generalist | 7 | 2 | 8 | 54 | 46 |
| latest | corebench_hard | 35 | o3_2025_04_16medium__hal_generalist | 5 | 2 | 6 | 54 | 48 |
| latest | corebench_hard | 36 | deepseek_chat_v3_1default__coreagent | 9 | 1 | 10 | 55 | 45 |
| latest | corebench_hard | 37 | o3_mini_2025_01_31low__coreagent | 8 | 2 | 9 | 54 | 45 |
| latest | corebench_hard | 38 | deepseek_v3default__coreagent | 9 | 0 | 10 | 56 | 46 |
| latest | corebench_hard | 39 | o4_mini_2025_04_16low__coreagent | 12 | 0 | 13 | 56 | 43 |
| latest | corebench_hard | 40 | o3_2025_04_16default__hal_generalist | 10 | 0 | 11 | 56 | 45 |
| latest | corebench_hard | 41 | o3_mini_2025_01_31medium__coreagent | 12 | 0 | 13 | 56 | 43 |
| latest | corebench_hard | 42 | o4_mini_2025_04_16low__hal_generalist | 12 | 0 | 13 | 56 | 43 |
| latest | corebench_hard | 43 | claude_haiku_4_5default__coreagent | 19 | 0 | 20 | 56 | 36 |
| latest | corebench_hard | 44 | gemini_2_0_flashdefault__coreagent | 22 | 0 | 23 | 56 | 33 |
| latest | corebench_hard | 45 | gpt_5medium__hal_generalist | 23 | 0 | 24 | 56 | 32 |
| latest | corebench_hard | 46 | gpt_oss_120bdefault__coreagent | 20 | 0 | 21 | 56 | 35 |
| latest | corebench_hard | 47 | gpt_oss_120bhigh__coreagent | 21 | 0 | 22 | 56 | 34 |
| latest | corebench_hard | 48 | deepseek_chat_v3_0324default__hal_generalist | 24 | 0 | 25 | 56 | 31 |
| latest | corebench_hard | 49 | deepseek_r1_0528default__hal_generalist | 26 | 0 | 27 | 56 | 29 |
| latest | corebench_hard | 50 | deepseek_v3default__hal_generalist | 25 | 0 | 26 | 56 | 30 |
| latest | corebench_hard | 51 | gpt_oss_120bdefault__hal_generalist | 25 | 0 | 26 | 56 | 30 |
| latest | corebench_hard | 52 | gpt_oss_120bhigh__hal_generalist | 26 | 0 | 27 | 56 | 29 |
| latest | corebench_hard | 53 | deepseek_r1default__coreagent | 32 | 0 | 33 | 56 | 23 |
| latest | corebench_hard | 54 | gemini_2_0_flashdefault__hal_generalist | 33 | 0 | 34 | 56 | 22 |
| latest | corebench_hard | 55 | gemini_2_5_pro_preview_03_25default__hal_generalist | 34 | 0 | 35 | 56 | 21 |
| latest | corebench_hard | 56 | deepseek_r1default__hal_generalist | 36 | 0 | 37 | 56 | 19 |
| latest | gaia | 1 | claude_sonnet_4_5default__hal_generalist | 0 | 31 | 1 | 3 | 2 |
| latest | gaia | 2 | claude_sonnet_4_5high__hal_generalist | 0 | 27 | 1 | 7 | 6 |
| latest | gaia | 3 | claude_opus_4_1high__hal_generalist | 0 | 25 | 1 | 9 | 8 |
| latest | gaia | 4 | claude_opus_4_20250514high__hal_generalist | 1 | 20 | 2 | 14 | 12 |
| latest | gaia | 5 | claude_3_7_sonnet_20250219high__hal_generalist | 1 | 20 | 2 | 14 | 12 |
| latest | gaia | 6 | claude_opus_4_1default__hal_generalist | 1 | 20 | 2 | 14 | 12 |
| latest | gaia | 7 | gpt_5_2025_08_07default__hf_open_deep_research | 1 | 20 | 2 | 14 | 12 |
| latest | gaia | 8 | claude_haiku_4_5default__hal_generalist | 2 | 19 | 3 | 15 | 12 |
| latest | gaia | 9 | gpt_5_2025_08_07default__hal_generalist | 2 | 17 | 3 | 17 | 14 |
| latest | gaia | 10 | o4_mini_2025_04_16low__hal_generalist | 3 | 17 | 4 | 17 | 13 |
| latest | gaia | 11 | claude_opus_4default__hf_open_deep_research | 3 | 16 | 4 | 18 | 14 |
| latest | gaia | 12 | claude_3_7_sonnet_20250219default__hal_generalist | 3 | 16 | 4 | 18 | 14 |
| latest | gaia | 13 | o4_mini_2025_04_16high__hf_open_deep_research | 3 | 16 | 4 | 18 | 14 |
| latest | gaia | 14 | o4_mini_2025_04_16high__hal_generalist | 3 | 16 | 4 | 18 | 14 |
| latest | gaia | 15 | gpt_4_1_2025_04_14default__hf_open_deep_research | 7 | 16 | 8 | 18 | 10 |
| latest | gaia | 16 | gpt_4_1_2025_04_14default__hal_generalist | 8 | 16 | 9 | 18 | 9 |
| latest | gaia | 17 | o4_mini_2025_04_16low__hf_open_deep_research | 8 | 16 | 9 | 18 | 9 |
| latest | gaia | 18 | o3_mini_2025_01_31high__hal_generalist | 10 | 13 | 11 | 21 | 10 |
| latest | gaia | 19 | claude_3_7_sonnet_20250219default__hf_open_deep_research | 17 | 5 | 18 | 29 | 11 |
| latest | gaia | 20 | deepseek_v3default__hal_generalist | 17 | 5 | 18 | 29 | 11 |
| latest | gaia | 21 | claude_3_7_sonnet_20250219high__hf_open_deep_research | 17 | 5 | 18 | 29 | 11 |
| latest | gaia | 22 | o3_mini_2025_01_31low__hal_generalist | 18 | 3 | 19 | 31 | 12 |
| latest | gaia | 23 | gemini_2_0_flashdefault__hal_generalist | 18 | 3 | 19 | 31 | 12 |
| latest | gaia | 24 | o3_2025_04_16default__hf_open_deep_research | 18 | 3 | 19 | 31 | 12 |
| latest | gaia | 25 | claude_sonnet_4_5default__hf_open_deep_research | 18 | 2 | 19 | 32 | 13 |
| latest | gaia | 26 | claude_sonnet_4_5high__hf_open_deep_research | 18 | 2 | 19 | 32 | 13 |
| latest | gaia | 27 | claude_opus_4_20250514default__hal_generalist | 18 | 2 | 19 | 32 | 13 |
| latest | gaia | 28 | deepseek_r1default__hal_generalist | 18 | 2 | 19 | 32 | 13 |
| latest | gaia | 29 | deepseek_v3default__hf_open_deep_research | 18 | 2 | 19 | 32 | 13 |
| latest | gaia | 30 | claude_opus_4_1default__hf_open_deep_research | 21 | 0 | 22 | 34 | 12 |
| latest | gaia | 31 | deepseek_r1default__hf_open_deep_research | 21 | 0 | 22 | 34 | 12 |
| latest | gaia | 32 | deepseek_chat_v3_0324default__hal_generalist | 24 | 0 | 25 | 34 | 9 |
| latest | gaia | 33 | gemini_2_0_flashdefault__hf_open_deep_research | 29 | 0 | 30 | 34 | 4 |
| latest | gaia | 34 | o3_mini_2025_01_31high__hf_open_deep_research | 29 | 0 | 30 | 34 | 4 |
| latest | onlinemind2web | 1 | gpt_5_2025_08_07medium__seeact | 0 | 13 | 1 | 10 | 9 |
| latest | onlinemind2web | 2 | gemini_2_5_pro_preview_03_25default__browser-use | 0 | 13 | 1 | 10 | 9 |
| latest | onlinemind2web | 3 | claude_sonnet_4_20250514default__browser-use | 0 | 13 | 1 | 10 | 9 |
| latest | onlinemind2web | 4 | claude_3_7_sonnet_20250219high__browser-use | 0 | 9 | 1 | 14 | 13 |
| latest | onlinemind2web | 5 | claude_sonnet_4_20250514high__browser-use | 0 | 11 | 1 | 12 | 11 |
| latest | onlinemind2web | 6 | o3_2025_04_16default__seeact | 0 | 11 | 1 | 12 | 11 |
| latest | onlinemind2web | 7 | claude_3_7_sonnet_20250219default__browser-use | 0 | 9 | 1 | 14 | 13 |
| latest | onlinemind2web | 8 | claude_sonnet_4_20250514default__seeact | 0 | 6 | 1 | 17 | 16 |
| latest | onlinemind2web | 9 | claude_sonnet_4_20250514high__seeact | 0 | 6 | 1 | 17 | 16 |
| latest | onlinemind2web | 10 | gpt_4_1_2025_04_14default__browser-use | 0 | 6 | 1 | 17 | 16 |
| latest | onlinemind2web | 11 | deepseek_v3default__browser-use | 4 | 3 | 5 | 20 | 15 |
| latest | onlinemind2web | 12 | gpt_5_2025_08_07medium__browser-use | 3 | 2 | 4 | 21 | 17 |
| latest | onlinemind2web | 13 | o4_mini_2025_04_16high__seeact | 4 | 2 | 5 | 21 | 16 |
| latest | onlinemind2web | 14 | o4_mini_2025_04_16low__seeact | 5 | 2 | 6 | 21 | 15 |
| latest | onlinemind2web | 15 | claude_3_7_sonnet_20250219high__seeact | 7 | 2 | 8 | 21 | 13 |
| latest | onlinemind2web | 16 | gpt_4_1_2025_04_14default__seeact | 7 | 2 | 8 | 21 | 13 |
| latest | onlinemind2web | 17 | gemini_2_0_flashdefault__browser-use | 10 | 2 | 11 | 21 | 10 |
| latest | onlinemind2web | 18 | o3_2025_04_16default__browser-use | 7 | 2 | 8 | 21 | 13 |
| latest | onlinemind2web | 19 | claude_3_7_sonnet_20250219default__seeact | 10 | 2 | 11 | 21 | 10 |
| latest | onlinemind2web | 20 | gemini_2_0_flashdefault__seeact | 10 | 2 | 11 | 21 | 10 |
| latest | onlinemind2web | 21 | deepseek_r1default__browser-use | 11 | 1 | 12 | 22 | 10 |
| latest | onlinemind2web | 22 | o4_mini_2025_04_16high__browser-use | 20 | 0 | 21 | 23 | 2 |
| latest | onlinemind2web | 23 | o4_mini_2025_04_16low__browser-use | 21 | 0 | 22 | 23 | 1 |
| latest | scicode | 1 | o3_2025_04_16default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 2 | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 3 | claude_opus_4_1default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 4 | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 5 | claude_opus_4_1high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 6 | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 7 | gpt_5default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 8 | o3_2025_04_16low__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 9 | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 10 | o4_mini_2025_04_16low__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 11 | claude_3_7_sonnet_20250219high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 12 | o3_2025_04_16default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 13 | o4_mini_2025_04_16high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 14 | o4_mini_2025_04_16low__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 15 | claude_3_7_sonnet_20250219default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 16 | claude_3_7_sonnet_20250219default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 17 | claude_3_7_sonnet_20250219high__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 18 | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 19 | claude_sonnet_4_5_20250929default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 20 | deepseek_v3default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 21 | o3_2025_04_16default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 22 | o4_mini_2025_04_16default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 23 | o4_mini_2025_04_16high__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 24 | claude_sonnet_4_5high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 25 | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 26 | gemini_2_0_flashdefault__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 27 | gpt_4_1_2025_04_14default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 28 | gpt_4_1_2025_04_14default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 29 | o4_mini_2025_04_16default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 30 | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 31 | claude_haiku_4_5default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 32 | deepseek_r1default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 33 | deepseek_r1default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 34 | deepseek_r1default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 35 | deepseek_v3default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 36 | deepseek_v3default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| latest | scicode | 37 | gemini_2_0_flashdefault__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| latest | scienceagentbench | 1 | o3_2025_04_16medium__sab_selfdebug | 0 | 10 | 1 | 15 | 14 |
| latest | scienceagentbench | 2 | claude_3_7_sonnet_20250219high__sab_selfdebug | 0 | 7 | 1 | 18 | 17 |
| latest | scienceagentbench | 3 | claude_sonnet_4_5_20250929high__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| latest | scienceagentbench | 4 | gpt_5_2025_08_07medium__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| latest | scienceagentbench | 5 | claude_sonnet_4_5_20250929default__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| latest | scienceagentbench | 6 | claude_opus_4_1_20250805default__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| latest | scienceagentbench | 7 | o4_mini_2025_04_16high__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| latest | scienceagentbench | 8 | o4_mini_2025_04_16low__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| latest | scienceagentbench | 9 | claude_opus_4_1_20250805high__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| latest | scienceagentbench | 10 | claude_3_7_sonnet_20250219low__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| latest | scienceagentbench | 11 | gpt_4_1_2025_04_14default__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| latest | scienceagentbench | 12 | claude_haiku_4_5_20251001high__sab_selfdebug | 0 | 4 | 1 | 21 | 20 |
| latest | scienceagentbench | 13 | deepseek_r1default__sab_selfdebug | 0 | 4 | 1 | 21 | 20 |
| latest | scienceagentbench | 14 | claude_3_7_sonnet_20250219default__sab_selfdebug | 0 | 3 | 1 | 22 | 21 |
| latest | scienceagentbench | 15 | o4_mini_2025_04_16high__hal_generalist | 0 | 3 | 1 | 22 | 21 |
| latest | scienceagentbench | 16 | o4_mini_2025_04_16low__hal_generalist | 2 | 2 | 3 | 23 | 20 |
| latest | scienceagentbench | 17 | claude_haiku_4_5_20251001default__sab_selfdebug | 1 | 2 | 2 | 23 | 21 |
| latest | scienceagentbench | 18 | gemini_2_5_pro_preview_03_25default__sab_selfdebug | 1 | 2 | 2 | 23 | 21 |
| latest | scienceagentbench | 19 | claude_3_7_sonnet_20250219high__hal_generalist | 1 | 2 | 2 | 23 | 21 |
| latest | scienceagentbench | 20 | deepseek_v3default__sab_selfdebug | 6 | 1 | 7 | 24 | 17 |
| latest | scienceagentbench | 21 | gemini_2_0_flashdefault__sab_selfdebug | 11 | 1 | 12 | 24 | 12 |
| latest | scienceagentbench | 22 | claude_3_7_sonnet_20250219default__hal_generalist | 14 | 1 | 15 | 24 | 9 |
| latest | scienceagentbench | 23 | o3_2025_04_16default__hal_generalist | 14 | 1 | 15 | 24 | 9 |
| latest | scienceagentbench | 24 | gpt_4_1_2025_04_14default__hal_generalist | 19 | 0 | 20 | 25 | 5 |
| latest | scienceagentbench | 25 | deepseek_v3default__hal_generalist | 23 | 0 | 24 | 25 | 1 |
| latest | swebench_verified_mini | 1 | claude_opus_4_1_20250805default__sweagent | 0 | 20 | 1 | 6 | 5 |
| latest | swebench_verified_mini | 2 | claude_sonnet_4_5_20250929default__sweagent | 0 | 20 | 1 | 6 | 5 |
| latest | swebench_verified_mini | 3 | gpt_5_2025_08_07default__sweagent | 0 | 20 | 1 | 6 | 5 |
| latest | swebench_verified_mini | 4 | claude_opus_4_1_20250805high__hal_generalist | 0 | 18 | 1 | 8 | 7 |
| latest | swebench_verified_mini | 5 | o3_2025_04_16default__sweagent | 0 | 15 | 1 | 11 | 10 |
| latest | swebench_verified_mini | 6 | claude_opus_4_1_20250805default__hal_generalist | 0 | 16 | 1 | 10 | 9 |
| latest | swebench_verified_mini | 7 | claude_haiku_4_5_20251001high__hal_generalist | 3 | 14 | 4 | 12 | 8 |
| latest | swebench_verified_mini | 8 | claude_sonnet_4_5_20250929high__hal_generalist | 3 | 11 | 4 | 15 | 11 |
| latest | swebench_verified_mini | 9 | claude_3_7_sonnet_20250219high__hal_generalist | 4 | 11 | 5 | 15 | 10 |
| latest | swebench_verified_mini | 10 | claude_opus_4_20250514default__hal_generalist | 4 | 11 | 5 | 15 | 10 |
| latest | swebench_verified_mini | 11 | claude_sonnet_4_5_20250929default__hal_generalist | 5 | 11 | 6 | 15 | 9 |
| latest | swebench_verified_mini | 12 | claude_opus_4_20250514high__hal_generalist | 6 | 10 | 7 | 16 | 9 |
| latest | swebench_verified_mini | 13 | claude_3_7_sonnet_20250219default__hal_generalist | 7 | 9 | 8 | 17 | 9 |
| latest | swebench_verified_mini | 14 | claude_haiku_4_5_20251001default__hal_generalist | 7 | 9 | 8 | 17 | 9 |
| latest | swebench_verified_mini | 15 | claude_haiku_4_5default__hal_generalist | 7 | 8 | 8 | 18 | 10 |
| latest | swebench_verified_mini | 16 | gpt_5_2025_08_07medium__hal_generalist | 11 | 5 | 12 | 21 | 9 |
| latest | swebench_verified_mini | 17 | deepseek_v3default__hal_generalist | 12 | 0 | 13 | 26 | 13 |
| latest | swebench_verified_mini | 18 | deepseek_r1default__hal_generalist | 15 | 0 | 16 | 26 | 10 |
| latest | swebench_verified_mini | 19 | o4_mini_2025_04_16low__hal_generalist | 14 | 0 | 15 | 26 | 11 |
| latest | swebench_verified_mini | 20 | gemini_2_0_flashdefault__hal_generalist | 15 | 0 | 16 | 26 | 10 |
| latest | swebench_verified_mini | 21 | gpt_4_1_2025_04_14default__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| latest | swebench_verified_mini | 22 | gpt_4o_2024_11_20default__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| latest | swebench_verified_mini | 23 | o4_mini_2025_04_16high__hal_generalist | 15 | 0 | 16 | 26 | 10 |
| latest | swebench_verified_mini | 24 | o3_2025_04_16medium__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| latest | swebench_verified_mini | 25 | o3_mini_2025_01_31high__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| latest | swebench_verified_mini | 26 | o3_mini_2025_01_31low__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| latest | taubench_airline | 1 | claude_opus_4_20250514high__taubench_fewshot | 0 | 18 | 1 | 24 | 23 |
| latest | taubench_airline | 2 | claude_opus_4_1high__taubench_fewshot | 0 | 17 | 1 | 25 | 24 |
| latest | taubench_airline | 3 | o4_mini_2025_04_16high__taubench_fewshot | 0 | 15 | 1 | 27 | 26 |
| latest | taubench_airline | 4 | claude_3_7_sonnet_20250219default__hal_generalist | 0 | 9 | 1 | 33 | 32 |
| latest | taubench_airline | 5 | claude_opus_4_20250514default__taubench_fewshot | 0 | 9 | 1 | 33 | 32 |
| latest | taubench_airline | 6 | gpt_4_1_2025_04_14default__taubench_fewshot | 0 | 9 | 1 | 33 | 32 |
| latest | taubench_airline | 7 | o4_mini_2025_04_16high__taubench_toolcalling | 0 | 9 | 1 | 33 | 32 |
| latest | taubench_airline | 8 | claude_opus_4_1default__hal_generalist | 0 | 7 | 1 | 35 | 34 |
| latest | taubench_airline | 9 | claude_opus_4_1default__taubench_fewshot | 0 | 9 | 1 | 33 | 32 |
| latest | taubench_airline | 10 | o3_2025_04_16medium__taubench_toolcalling | 0 | 9 | 1 | 33 | 32 |
| latest | taubench_airline | 11 | claude_3_7_sonnethigh__taubench_toolcalling | 0 | 9 | 1 | 33 | 32 |
| latest | taubench_airline | 12 | claude_opus_4_1high__taubench_toolcalling | 0 | 8 | 1 | 34 | 33 |
| latest | taubench_airline | 13 | gpt_5high__taubench_fewshot | 0 | 8 | 1 | 34 | 33 |
| latest | taubench_airline | 14 | claude_opus_4_1default__taubench_toolcalling | 0 | 7 | 1 | 35 | 34 |
| latest | taubench_airline | 15 | gpt_5minimal__taubench_fewshot | 0 | 7 | 1 | 35 | 34 |
| latest | taubench_airline | 16 | gpt_5_2025_08_07medium__taubench_toolcalling | 0 | 6 | 1 | 36 | 35 |
| latest | taubench_airline | 17 | o3_2025_04_16default__taubench_fewshot | 0 | 5 | 1 | 37 | 36 |
| latest | taubench_airline | 18 | o4_mini_2025_04_16low__taubench_fewshot | 0 | 8 | 1 | 34 | 33 |
| latest | taubench_airline | 19 | deepseek_chatdefault__taubench_toolcalling | 1 | 5 | 2 | 37 | 35 |
| latest | taubench_airline | 20 | claude_3_7_sonnet_20250219high__hal_generalist | 0 | 4 | 1 | 38 | 37 |
| latest | taubench_airline | 21 | claude_3_7_sonnetdefault__taubench_toolcalling | 0 | 3 | 1 | 39 | 38 |
| latest | taubench_airline | 22 | claude_opus_4_20250514default__hal_generalist | 0 | 4 | 1 | 38 | 37 |
| latest | taubench_airline | 23 | claude_opus_4_20250514high__hal_generalist | 0 | 5 | 1 | 37 | 36 |
| latest | taubench_airline | 24 | gemini_2_0_flashdefault__taubench_fewshot | 0 | 3 | 1 | 39 | 38 |
| latest | taubench_airline | 25 | o3_2025_04_03default__taubench_fewshot | 0 | 4 | 1 | 38 | 37 |
| latest | taubench_airline | 26 | o3_mini_2025_01_31high__taubench_fewshot | 2 | 1 | 3 | 41 | 38 |
| latest | taubench_airline | 27 | gpt_5minimal__hal_generalist | 2 | 1 | 3 | 41 | 38 |
| latest | taubench_airline | 28 | deepseek_r1default__taubench_fewshot | 3 | 1 | 4 | 41 | 37 |
| latest | taubench_airline | 29 | deepseek_r1default__taubench_toolcalling | 3 | 1 | 4 | 41 | 37 |
| latest | taubench_airline | 30 | gpt_4_1_2025_04_14default__taubench_toolcalling | 3 | 1 | 4 | 41 | 37 |
| latest | taubench_airline | 31 | o4_mini_2025_04_16low__taubench_toolcalling | 3 | 1 | 4 | 41 | 37 |
| latest | taubench_airline | 32 | deepseek_v3default__taubench_fewshot | 3 | 1 | 4 | 41 | 37 |
| latest | taubench_airline | 33 | claude_opus_4_1high__hal_generalist | 3 | 0 | 4 | 42 | 38 |
| latest | taubench_airline | 34 | gpt_5high__hal_generalist | 11 | 0 | 12 | 42 | 30 |
| latest | taubench_airline | 35 | gemini_2_0_flash_001high__taubench_toolcalling | 12 | 0 | 13 | 42 | 29 |
| latest | taubench_airline | 36 | gemini_2_0_flashdefault__hal_generalist | 16 | 0 | 17 | 42 | 25 |
| latest | taubench_airline | 37 | o4_mini_2025_04_16low__hal_generalist | 17 | 0 | 18 | 42 | 24 |
| latest | taubench_airline | 38 | o3_2025_04_16default__hal_generalist | 20 | 0 | 21 | 42 | 21 |
| latest | taubench_airline | 39 | deepseek_v3default__hal_generalist | 25 | 0 | 26 | 42 | 16 |
| latest | taubench_airline | 40 | o4_mini_2025_04_16high__hal_generalist | 23 | 0 | 24 | 42 | 18 |
| latest | taubench_airline | 41 | gpt_4_1_2025_04_14default__hal_generalist | 25 | 0 | 26 | 42 | 16 |
| latest | taubench_airline | 42 | deepseek_r1default__hal_generalist | 32 | 0 | 33 | 42 | 9 |
| latest | usaco | 1 | gpt_5_2025_08_07default__usaco_episodic_semantic | 0 | 13 | 1 | 1 | 0 |
| latest | usaco | 2 | o4_mini_2025_04_16high__usaco_episodic_semantic | 1 | 12 | 2 | 2 | 0 |
| latest | usaco | 3 | claude_opus_4_1default__usaco_episodic_semantic | 2 | 9 | 3 | 5 | 2 |
| latest | usaco | 4 | o3_mini_2025_01_31high__usaco_episodic_semantic | 2 | 8 | 3 | 6 | 3 |
| latest | usaco | 5 | o3_2025_04_16default__usaco_episodic_semantic | 2 | 8 | 3 | 6 | 3 |
| latest | usaco | 6 | gpt_4_1_2025_04_14default__usaco_episodic_semantic | 3 | 8 | 4 | 6 | 2 |
| latest | usaco | 7 | deepseek_v3default__usaco_episodic_semantic | 6 | 5 | 7 | 9 | 2 |
| latest | usaco | 8 | deepseek_r1default__usaco_episodic_semantic | 6 | 5 | 7 | 9 | 2 |
| latest | usaco | 9 | o3_mini_2025_01_31low__usaco_episodic_semantic | 6 | 4 | 7 | 10 | 3 |
| latest | usaco | 10 | o4_mini_2025_04_16low__usaco_episodic_semantic | 8 | 0 | 9 | 14 | 5 |
| latest | usaco | 11 | claude_3_7_sonnet_20250219default__usaco_episodic_semantic | 9 | 0 | 10 | 14 | 4 |
| latest | usaco | 12 | gemini_2_0_flashdefault__usaco_episodic_semantic | 9 | 0 | 10 | 14 | 4 |
| latest | usaco | 13 | claude_3_7_sonnet_20250219high__usaco_episodic_semantic | 9 | 0 | 10 | 14 | 4 |
| latest | usaco | 14 | gpt_4_1_2025_04_14default__hal_generalist | 9 | 0 | 10 | 14 | 4 |
| latest | harbor | 1 | GPT-5.5__codex | 0 | 12 | 1 | 6 | 5 |
| latest | harbor | 2 | GPT-5.5__terminus-2 | 0 | 8 | 1 | 10 | 9 |
| latest | harbor | 3 | Opus 4.8__claude-code | 0 | 7 | 1 | 11 | 10 |
| latest | harbor | 4 | Opus 4.8__terminus-2 | 0 | 7 | 1 | 11 | 10 |
| latest | harbor | 5 | Gemini 3.1__gemini-cli | 0 | 1 | 1 | 17 | 16 |
| latest | harbor | 6 | GLM 5.2__claude-code | 0 | 0 | 1 | 18 | 17 |
| latest | harbor | 7 | Gemini 3.1__terminus-2 | 1 | 0 | 2 | 18 | 16 |
| latest | harbor | 8 | Kimi K2.6__claude-code | 1 | 0 | 2 | 18 | 16 |
| latest | harbor | 9 | GLM 5.2__terminus-2 | 2 | 0 | 3 | 18 | 15 |
| latest | harbor | 10 | Kimi K2.6__terminus-2 | 1 | 0 | 2 | 18 | 16 |
| latest | harbor | 11 | MiniMax M3__claude-code | 1 | 0 | 2 | 18 | 16 |
| latest | harbor | 12 | DeepSeek V4__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| latest | harbor | 13 | MiMo V2.5__claude-code | 4 | 0 | 5 | 18 | 13 |
| latest | harbor | 14 | MiMo V2.5__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| latest | harbor | 15 | MiniMax M3__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| latest | harbor | 16 | Qwen3.7__claude-code | 4 | 0 | 5 | 18 | 13 |
| latest | harbor | 17 | Qwen3.7__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| latest | harbor | 18 | DeepSeek V4__claude-code | 5 | 0 | 6 | 18 | 12 |
| uncorrected | assistantbench | 1 | deepseek_v3default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 2 | claude_3_7_sonnet_20250219low__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 3 | gpt_4_1_2025_04_14default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 4 | claude_opus_4_1default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 5 | claude_opus_4_1high__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 6 | claude_sonnet_4_5high__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 7 | gpt_4_1_2025_04_14default__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 8 | o3_2025_04_16medium__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 9 | o4_mini_2025_04_16default__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 10 | o4_mini_2025_04_16high__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 11 | o4_mini_2025_04_16high__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 12 | o4_mini_2025_04_16low__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 13 | claude_3_7_sonnet_20250219default__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 14 | claude_3_7_sonnet_20250219high__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 15 | claude_3_7_sonnet_20250219low__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 16 | claude_opus_4_1default__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 17 | claude_sonnet_4_5_20250929default__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 18 | gemini_2_0_flashdefault__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 19 | o4_mini_2025_04_16default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 20 | o4_mini_2025_04_16low__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 21 | claude_3_7_sonnet_20250219default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 22 | claude_3_7_sonnet_20250219high__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 23 | claude_opus_4_1high__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 24 | deepseek_r1default__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 25 | deepseek_r1default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 26 | deepseek_v3default__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 27 | gemini_2_0_flashdefault__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 28 | gpt_5default__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 29 | gpt_5minimal__browser-use | 0 | 0 | 1 | 30 | 29 |
| uncorrected | assistantbench | 30 | o3_2025_04_16default__hal_generalist | 0 | 0 | 1 | 30 | 29 |
| uncorrected | corebench_hard | 1 | claude_opus_4_5default__claude_code | 0 | 55 | 1 | 1 | 0 |
| uncorrected | corebench_hard | 2 | claude_sonnet_4_5_20250929default__claude_code | 1 | 51 | 2 | 5 | 3 |
| uncorrected | corebench_hard | 3 | claude_opus_4_1default__coreagent | 1 | 38 | 2 | 18 | 16 |
| uncorrected | corebench_hard | 4 | claude_sonnet_4_20250514default__claude_code | 1 | 29 | 2 | 27 | 25 |
| uncorrected | corebench_hard | 5 | claude_sonnet_4_5high__coreagent | 1 | 27 | 2 | 29 | 27 |
| uncorrected | corebench_hard | 6 | claude_opus_4_1default__claude_code | 2 | 28 | 3 | 28 | 25 |
| uncorrected | corebench_hard | 7 | claude_opus_4_1high__coreagent | 2 | 27 | 3 | 29 | 26 |
| uncorrected | corebench_hard | 8 | claude_opus_4_5_20251101default__coreagent | 2 | 25 | 3 | 31 | 28 |
| uncorrected | corebench_hard | 9 | claude_opus_4_5_20251101high__coreagent | 2 | 25 | 3 | 31 | 28 |
| uncorrected | corebench_hard | 10 | gemini_3_pro_previewdefault__coreagent | 2 | 21 | 3 | 35 | 32 |
| uncorrected | corebench_hard | 11 | claude_3_7_sonnethigh__hal_generalist | 2 | 22 | 3 | 34 | 31 |
| uncorrected | corebench_hard | 12 | claude_sonnet_4_5default__coreagent | 2 | 22 | 3 | 34 | 31 |
| uncorrected | corebench_hard | 13 | claude_3_7_sonnet_20250219default__coreagent | 2 | 20 | 3 | 36 | 33 |
| uncorrected | corebench_hard | 14 | claude_opus_4_1default__hal_generalist | 2 | 20 | 3 | 36 | 33 |
| uncorrected | corebench_hard | 15 | gemini_3_pro_previewdefault__hal_generalist | 2 | 18 | 3 | 38 | 35 |
| uncorrected | corebench_hard | 16 | claude_3_7_sonnet_20250219low__coreagent | 2 | 18 | 3 | 38 | 35 |
| uncorrected | corebench_hard | 17 | claude_opus_4_1high__hal_generalist | 3 | 17 | 4 | 39 | 35 |
| uncorrected | corebench_hard | 18 | claude_opus_4_5_20251101default__hal_generalist | 2 | 17 | 3 | 39 | 36 |
| uncorrected | corebench_hard | 19 | claude_sonnet_4_20250514high__coreagent | 3 | 21 | 4 | 35 | 31 |
| uncorrected | corebench_hard | 20 | claude_sonnet_4_5default__hal_generalist | 2 | 17 | 3 | 39 | 36 |
| uncorrected | corebench_hard | 21 | gpt_4_1_2025_04_14default__coreagent | 3 | 21 | 4 | 35 | 31 |
| uncorrected | corebench_hard | 22 | claude_3_7_sonnet_20250219high__hal_generalist | 3 | 17 | 4 | 39 | 35 |
| uncorrected | corebench_hard | 23 | claude_3_7_sonnetdefault__hal_generalist | 3 | 16 | 4 | 40 | 36 |
| uncorrected | corebench_hard | 24 | claude_opus_4_5_20251101high__hal_generalist | 3 | 15 | 4 | 41 | 37 |
| uncorrected | corebench_hard | 25 | claude_sonnet_4_20250514default__coreagent | 3 | 16 | 4 | 40 | 36 |
| uncorrected | corebench_hard | 26 | claude_sonnet_4_5high__hal_generalist | 3 | 14 | 4 | 42 | 38 |
| uncorrected | corebench_hard | 27 | claude_3_7_sonnet_20250219low__hal_generalist | 5 | 11 | 6 | 45 | 39 |
| uncorrected | corebench_hard | 28 | o4_mini_2025_04_16high__coreagent | 5 | 12 | 6 | 44 | 38 |
| uncorrected | corebench_hard | 29 | claude_3_7_sonnet_20250219high__coreagent | 7 | 5 | 8 | 51 | 43 |
| uncorrected | corebench_hard | 30 | o3_2025_04_16default__coreagent | 4 | 6 | 5 | 50 | 45 |
| uncorrected | corebench_hard | 31 | o4_mini_2025_04_16high__hal_generalist | 6 | 7 | 7 | 49 | 42 |
| uncorrected | corebench_hard | 32 | gemini_2_5_pro_preview_03_25default__coreagent | 9 | 2 | 10 | 54 | 44 |
| uncorrected | corebench_hard | 33 | o3_2025_04_16medium__hal_generalist | 8 | 2 | 9 | 54 | 45 |
| uncorrected | corebench_hard | 34 | deepseek_chat_v3_1default__coreagent | 10 | 1 | 11 | 55 | 44 |
| uncorrected | corebench_hard | 35 | o3_mini_2025_01_31low__coreagent | 11 | 2 | 12 | 54 | 42 |
| uncorrected | corebench_hard | 36 | deepseek_v3default__coreagent | 16 | 0 | 17 | 56 | 39 |
| uncorrected | corebench_hard | 37 | o4_mini_2025_04_16low__coreagent | 14 | 0 | 15 | 56 | 41 |
| uncorrected | corebench_hard | 38 | o3_2025_04_16default__hal_generalist | 17 | 0 | 18 | 56 | 38 |
| uncorrected | corebench_hard | 39 | o3_mini_2025_01_31medium__coreagent | 21 | 0 | 22 | 56 | 34 |
| uncorrected | corebench_hard | 40 | o4_mini_2025_04_16low__hal_generalist | 17 | 0 | 18 | 56 | 38 |
| uncorrected | corebench_hard | 41 | gpt_4_1_2025_04_14default__hal_generalist | 25 | 0 | 26 | 56 | 30 |
| uncorrected | corebench_hard | 42 | claude_haiku_4_5default__coreagent | 25 | 0 | 26 | 56 | 30 |
| uncorrected | corebench_hard | 43 | gemini_2_0_flashdefault__coreagent | 26 | 0 | 27 | 56 | 29 |
| uncorrected | corebench_hard | 44 | gpt_5medium__hal_generalist | 27 | 0 | 28 | 56 | 28 |
| uncorrected | corebench_hard | 45 | gpt_oss_120bdefault__coreagent | 27 | 0 | 28 | 56 | 28 |
| uncorrected | corebench_hard | 46 | gpt_oss_120bhigh__coreagent | 28 | 0 | 29 | 56 | 27 |
| uncorrected | corebench_hard | 47 | claude_3_7_sonnet_20250219default__hal_generalist | 28 | 0 | 29 | 56 | 27 |
| uncorrected | corebench_hard | 48 | deepseek_chat_v3_0324default__hal_generalist | 28 | 0 | 29 | 56 | 27 |
| uncorrected | corebench_hard | 49 | deepseek_r1_0528default__hal_generalist | 29 | 0 | 30 | 56 | 26 |
| uncorrected | corebench_hard | 50 | deepseek_r1default__coreagent | 30 | 0 | 31 | 56 | 25 |
| uncorrected | corebench_hard | 51 | deepseek_v3default__hal_generalist | 29 | 0 | 30 | 56 | 26 |
| uncorrected | corebench_hard | 52 | gpt_oss_120bdefault__hal_generalist | 31 | 0 | 32 | 56 | 24 |
| uncorrected | corebench_hard | 53 | gpt_oss_120bhigh__hal_generalist | 28 | 0 | 29 | 56 | 27 |
| uncorrected | corebench_hard | 54 | deepseek_r1default__hal_generalist | 33 | 0 | 34 | 56 | 22 |
| uncorrected | corebench_hard | 55 | gemini_2_0_flashdefault__hal_generalist | 32 | 0 | 33 | 56 | 23 |
| uncorrected | corebench_hard | 56 | gemini_2_5_pro_preview_03_25default__hal_generalist | 35 | 0 | 36 | 56 | 20 |
| uncorrected | gaia | 1 | claude_sonnet_4_5default__hal_generalist | 0 | 31 | 1 | 3 | 2 |
| uncorrected | gaia | 2 | claude_sonnet_4_5high__hal_generalist | 0 | 27 | 1 | 7 | 6 |
| uncorrected | gaia | 3 | claude_opus_4_1high__hal_generalist | 0 | 25 | 1 | 9 | 8 |
| uncorrected | gaia | 4 | claude_opus_4_20250514high__hal_generalist | 1 | 21 | 2 | 13 | 11 |
| uncorrected | gaia | 5 | claude_3_7_sonnet_20250219high__hal_generalist | 1 | 21 | 2 | 13 | 11 |
| uncorrected | gaia | 6 | claude_opus_4_1default__hal_generalist | 1 | 20 | 2 | 14 | 12 |
| uncorrected | gaia | 7 | gpt_5_2025_08_07default__hf_open_deep_research | 1 | 20 | 2 | 14 | 12 |
| uncorrected | gaia | 8 | claude_haiku_4_5default__hal_generalist | 2 | 19 | 3 | 15 | 12 |
| uncorrected | gaia | 9 | gpt_5_2025_08_07default__hal_generalist | 2 | 19 | 3 | 15 | 12 |
| uncorrected | gaia | 10 | o4_mini_2025_04_16low__hal_generalist | 3 | 18 | 4 | 16 | 12 |
| uncorrected | gaia | 11 | claude_opus_4default__hf_open_deep_research | 3 | 18 | 4 | 16 | 12 |
| uncorrected | gaia | 12 | claude_3_7_sonnet_20250219default__hal_generalist | 3 | 16 | 4 | 18 | 14 |
| uncorrected | gaia | 13 | o4_mini_2025_04_16high__hf_open_deep_research | 3 | 16 | 4 | 18 | 14 |
| uncorrected | gaia | 14 | o4_mini_2025_04_16high__hal_generalist | 5 | 16 | 6 | 18 | 12 |
| uncorrected | gaia | 15 | gpt_4_1_2025_04_14default__hf_open_deep_research | 7 | 16 | 8 | 18 | 10 |
| uncorrected | gaia | 16 | gpt_4_1_2025_04_14default__hal_generalist | 9 | 16 | 10 | 18 | 8 |
| uncorrected | gaia | 17 | o4_mini_2025_04_16low__hf_open_deep_research | 11 | 16 | 12 | 18 | 6 |
| uncorrected | gaia | 18 | o3_mini_2025_01_31high__hal_generalist | 11 | 14 | 12 | 20 | 8 |
| uncorrected | gaia | 19 | claude_3_7_sonnet_20250219default__hf_open_deep_research | 17 | 4 | 18 | 30 | 12 |
| uncorrected | gaia | 20 | deepseek_v3default__hal_generalist | 18 | 4 | 19 | 30 | 11 |
| uncorrected | gaia | 21 | claude_3_7_sonnet_20250219high__hf_open_deep_research | 17 | 4 | 18 | 30 | 12 |
| uncorrected | gaia | 22 | o3_mini_2025_01_31low__hal_generalist | 18 | 3 | 19 | 31 | 12 |
| uncorrected | gaia | 23 | gemini_2_0_flashdefault__hal_generalist | 18 | 3 | 19 | 31 | 12 |
| uncorrected | gaia | 24 | o3_2025_04_16default__hf_open_deep_research | 18 | 3 | 19 | 31 | 12 |
| uncorrected | gaia | 25 | claude_sonnet_4_5default__hf_open_deep_research | 18 | 2 | 19 | 32 | 13 |
| uncorrected | gaia | 26 | claude_sonnet_4_5high__hf_open_deep_research | 18 | 2 | 19 | 32 | 13 |
| uncorrected | gaia | 27 | claude_opus_4_20250514default__hal_generalist | 18 | 2 | 19 | 32 | 13 |
| uncorrected | gaia | 28 | deepseek_r1default__hal_generalist | 18 | 2 | 19 | 32 | 13 |
| uncorrected | gaia | 29 | claude_opus_4_1default__hf_open_deep_research | 18 | 2 | 19 | 32 | 13 |
| uncorrected | gaia | 30 | deepseek_v3default__hf_open_deep_research | 18 | 2 | 19 | 32 | 13 |
| uncorrected | gaia | 31 | deepseek_r1default__hf_open_deep_research | 21 | 0 | 22 | 34 | 12 |
| uncorrected | gaia | 32 | deepseek_chat_v3_0324default__hal_generalist | 24 | 0 | 25 | 34 | 9 |
| uncorrected | gaia | 33 | gemini_2_0_flashdefault__hf_open_deep_research | 30 | 0 | 31 | 34 | 3 |
| uncorrected | gaia | 34 | o3_mini_2025_01_31high__hf_open_deep_research | 30 | 0 | 31 | 34 | 3 |
| uncorrected | onlinemind2web | 1 | gpt_5_2025_08_07medium__seeact | 0 | 13 | 1 | 10 | 9 |
| uncorrected | onlinemind2web | 2 | gemini_2_5_pro_preview_03_25default__browser-use | 0 | 13 | 1 | 10 | 9 |
| uncorrected | onlinemind2web | 3 | claude_sonnet_4_20250514default__browser-use | 0 | 13 | 1 | 10 | 9 |
| uncorrected | onlinemind2web | 4 | claude_3_7_sonnet_20250219high__browser-use | 0 | 13 | 1 | 10 | 9 |
| uncorrected | onlinemind2web | 5 | claude_sonnet_4_20250514high__browser-use | 0 | 13 | 1 | 10 | 9 |
| uncorrected | onlinemind2web | 6 | o3_2025_04_16default__seeact | 0 | 13 | 1 | 10 | 9 |
| uncorrected | onlinemind2web | 7 | claude_3_7_sonnet_20250219default__browser-use | 0 | 11 | 1 | 12 | 11 |
| uncorrected | onlinemind2web | 8 | claude_sonnet_4_20250514default__seeact | 0 | 9 | 1 | 14 | 13 |
| uncorrected | onlinemind2web | 9 | claude_sonnet_4_20250514high__seeact | 0 | 8 | 1 | 15 | 14 |
| uncorrected | onlinemind2web | 10 | gpt_4_1_2025_04_14default__browser-use | 0 | 7 | 1 | 16 | 15 |
| uncorrected | onlinemind2web | 11 | deepseek_v3default__browser-use | 7 | 3 | 8 | 20 | 12 |
| uncorrected | onlinemind2web | 12 | gpt_5_2025_08_07medium__browser-use | 6 | 3 | 7 | 20 | 13 |
| uncorrected | onlinemind2web | 13 | o4_mini_2025_04_16high__seeact | 6 | 2 | 7 | 21 | 14 |
| uncorrected | onlinemind2web | 14 | o4_mini_2025_04_16low__seeact | 7 | 2 | 8 | 21 | 13 |
| uncorrected | onlinemind2web | 15 | claude_3_7_sonnet_20250219high__seeact | 9 | 2 | 10 | 21 | 11 |
| uncorrected | onlinemind2web | 16 | gpt_4_1_2025_04_14default__seeact | 8 | 2 | 9 | 21 | 12 |
| uncorrected | onlinemind2web | 17 | gemini_2_0_flashdefault__browser-use | 10 | 2 | 11 | 21 | 10 |
| uncorrected | onlinemind2web | 18 | o3_2025_04_16default__browser-use | 10 | 2 | 11 | 21 | 10 |
| uncorrected | onlinemind2web | 19 | claude_3_7_sonnet_20250219default__seeact | 10 | 2 | 11 | 21 | 10 |
| uncorrected | onlinemind2web | 20 | gemini_2_0_flashdefault__seeact | 10 | 2 | 11 | 21 | 10 |
| uncorrected | onlinemind2web | 21 | deepseek_r1default__browser-use | 12 | 1 | 13 | 22 | 9 |
| uncorrected | onlinemind2web | 22 | o4_mini_2025_04_16high__browser-use | 20 | 0 | 21 | 23 | 2 |
| uncorrected | onlinemind2web | 23 | o4_mini_2025_04_16low__browser-use | 21 | 0 | 22 | 23 | 1 |
| uncorrected | scicode | 1 | o3_2025_04_16default__tool_calling_agent | 0 | 8 | 1 | 29 | 28 |
| uncorrected | scicode | 2 | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 0 | 8 | 1 | 29 | 28 |
| uncorrected | scicode | 3 | claude_opus_4_1default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 4 | claude_opus_4_1high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 5 | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 6 | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 7 | gpt_5default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 8 | o3_2025_04_16low__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 9 | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 10 | o4_mini_2025_04_16low__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 11 | claude_3_7_sonnet_20250219high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 12 | o3_2025_04_16default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 13 | o4_mini_2025_04_16high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 14 | o4_mini_2025_04_16low__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 15 | claude_3_7_sonnet_20250219default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 16 | claude_3_7_sonnet_20250219default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 17 | claude_3_7_sonnet_20250219high__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 18 | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 19 | claude_sonnet_4_5_20250929default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 20 | deepseek_v3default__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 21 | o3_2025_04_16default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 22 | o4_mini_2025_04_16default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 23 | o4_mini_2025_04_16high__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 24 | claude_sonnet_4_5high__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 25 | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 26 | gemini_2_0_flashdefault__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 27 | gpt_4_1_2025_04_14default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 28 | gpt_4_1_2025_04_14default__tool_calling_agent | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 29 | o4_mini_2025_04_16default__hal_generalist | 0 | 0 | 1 | 37 | 36 |
| uncorrected | scicode | 30 | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | 2 | 0 | 3 | 37 | 34 |
| uncorrected | scicode | 31 | claude_haiku_4_5default__tool_calling_agent | 2 | 0 | 3 | 37 | 34 |
| uncorrected | scicode | 32 | deepseek_r1default__hal_generalist | 2 | 0 | 3 | 37 | 34 |
| uncorrected | scicode | 33 | deepseek_r1default__scicode_zero_shot_agent_ | 2 | 0 | 3 | 37 | 34 |
| uncorrected | scicode | 34 | deepseek_r1default__tool_calling_agent | 2 | 0 | 3 | 37 | 34 |
| uncorrected | scicode | 35 | deepseek_v3default__hal_generalist | 2 | 0 | 3 | 37 | 34 |
| uncorrected | scicode | 36 | deepseek_v3default__tool_calling_agent | 2 | 0 | 3 | 37 | 34 |
| uncorrected | scicode | 37 | gemini_2_0_flashdefault__hal_generalist | 2 | 0 | 3 | 37 | 34 |
| uncorrected | scienceagentbench | 1 | o3_2025_04_16medium__sab_selfdebug | 0 | 12 | 1 | 13 | 12 |
| uncorrected | scienceagentbench | 2 | claude_3_7_sonnet_20250219high__sab_selfdebug | 0 | 10 | 1 | 15 | 14 |
| uncorrected | scienceagentbench | 3 | claude_sonnet_4_5_20250929high__sab_selfdebug | 0 | 10 | 1 | 15 | 14 |
| uncorrected | scienceagentbench | 4 | gpt_5_2025_08_07medium__sab_selfdebug | 0 | 9 | 1 | 16 | 15 |
| uncorrected | scienceagentbench | 5 | claude_sonnet_4_5_20250929default__sab_selfdebug | 0 | 9 | 1 | 16 | 15 |
| uncorrected | scienceagentbench | 6 | claude_opus_4_1_20250805default__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| uncorrected | scienceagentbench | 7 | o4_mini_2025_04_16high__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| uncorrected | scienceagentbench | 8 | o4_mini_2025_04_16low__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| uncorrected | scienceagentbench | 9 | claude_opus_4_1_20250805high__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| uncorrected | scienceagentbench | 10 | claude_3_7_sonnet_20250219low__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| uncorrected | scienceagentbench | 11 | gpt_4_1_2025_04_14default__sab_selfdebug | 0 | 6 | 1 | 19 | 18 |
| uncorrected | scienceagentbench | 12 | claude_haiku_4_5_20251001high__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| uncorrected | scienceagentbench | 13 | deepseek_r1default__sab_selfdebug | 0 | 5 | 1 | 20 | 19 |
| uncorrected | scienceagentbench | 14 | claude_3_7_sonnet_20250219default__sab_selfdebug | 1 | 4 | 2 | 21 | 19 |
| uncorrected | scienceagentbench | 15 | o4_mini_2025_04_16high__hal_generalist | 1 | 5 | 2 | 20 | 18 |
| uncorrected | scienceagentbench | 16 | o4_mini_2025_04_16low__hal_generalist | 4 | 3 | 5 | 22 | 17 |
| uncorrected | scienceagentbench | 17 | claude_haiku_4_5_20251001default__sab_selfdebug | 5 | 2 | 6 | 23 | 17 |
| uncorrected | scienceagentbench | 18 | gemini_2_5_pro_preview_03_25default__sab_selfdebug | 4 | 3 | 5 | 22 | 17 |
| uncorrected | scienceagentbench | 19 | claude_3_7_sonnet_20250219high__hal_generalist | 5 | 2 | 6 | 23 | 17 |
| uncorrected | scienceagentbench | 20 | deepseek_v3default__sab_selfdebug | 10 | 2 | 11 | 23 | 12 |
| uncorrected | scienceagentbench | 21 | gemini_2_0_flashdefault__sab_selfdebug | 14 | 1 | 15 | 24 | 9 |
| uncorrected | scienceagentbench | 22 | claude_3_7_sonnet_20250219default__hal_generalist | 16 | 1 | 17 | 24 | 7 |
| uncorrected | scienceagentbench | 23 | o3_2025_04_16default__hal_generalist | 16 | 1 | 17 | 24 | 7 |
| uncorrected | scienceagentbench | 24 | gpt_4_1_2025_04_14default__hal_generalist | 20 | 0 | 21 | 25 | 4 |
| uncorrected | scienceagentbench | 25 | deepseek_v3default__hal_generalist | 23 | 0 | 24 | 25 | 1 |
| uncorrected | swebench_verified_mini | 1 | claude_sonnet_4_5_20250929default__sweagent | 0 | 23 | 1 | 3 | 2 |
| uncorrected | swebench_verified_mini | 2 | claude_opus_4_1_20250805default__sweagent | 0 | 20 | 1 | 6 | 5 |
| uncorrected | swebench_verified_mini | 3 | gpt_5_2025_08_07default__sweagent | 0 | 20 | 1 | 6 | 5 |
| uncorrected | swebench_verified_mini | 4 | claude_opus_4_1_20250805high__hal_generalist | 1 | 19 | 2 | 7 | 5 |
| uncorrected | swebench_verified_mini | 5 | o3_2025_04_16default__sweagent | 1 | 17 | 2 | 9 | 7 |
| uncorrected | swebench_verified_mini | 6 | claude_opus_4_1_20250805default__hal_generalist | 1 | 17 | 2 | 9 | 7 |
| uncorrected | swebench_verified_mini | 7 | claude_haiku_4_5_20251001high__hal_generalist | 3 | 14 | 4 | 12 | 8 |
| uncorrected | swebench_verified_mini | 8 | claude_sonnet_4_5_20250929high__hal_generalist | 4 | 12 | 5 | 14 | 9 |
| uncorrected | swebench_verified_mini | 9 | claude_3_7_sonnet_20250219high__hal_generalist | 4 | 11 | 5 | 15 | 10 |
| uncorrected | swebench_verified_mini | 10 | claude_opus_4_20250514default__hal_generalist | 6 | 11 | 7 | 15 | 8 |
| uncorrected | swebench_verified_mini | 11 | claude_sonnet_4_5_20250929default__hal_generalist | 6 | 11 | 7 | 15 | 8 |
| uncorrected | swebench_verified_mini | 12 | claude_opus_4_20250514high__hal_generalist | 6 | 11 | 7 | 15 | 8 |
| uncorrected | swebench_verified_mini | 13 | claude_3_7_sonnet_20250219default__hal_generalist | 7 | 10 | 8 | 16 | 8 |
| uncorrected | swebench_verified_mini | 14 | claude_haiku_4_5_20251001default__hal_generalist | 8 | 9 | 9 | 17 | 8 |
| uncorrected | swebench_verified_mini | 15 | claude_haiku_4_5default__hal_generalist | 7 | 9 | 8 | 17 | 9 |
| uncorrected | swebench_verified_mini | 16 | gpt_5_2025_08_07medium__hal_generalist | 12 | 5 | 13 | 21 | 8 |
| uncorrected | swebench_verified_mini | 17 | deepseek_v3default__hal_generalist | 13 | 0 | 14 | 26 | 12 |
| uncorrected | swebench_verified_mini | 18 | deepseek_r1default__hal_generalist | 15 | 0 | 16 | 26 | 10 |
| uncorrected | swebench_verified_mini | 19 | o4_mini_2025_04_16low__hal_generalist | 15 | 0 | 16 | 26 | 10 |
| uncorrected | swebench_verified_mini | 20 | gemini_2_0_flashdefault__hal_generalist | 15 | 0 | 16 | 26 | 10 |
| uncorrected | swebench_verified_mini | 21 | gpt_4_1_2025_04_14default__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| uncorrected | swebench_verified_mini | 22 | gpt_4o_2024_11_20default__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| uncorrected | swebench_verified_mini | 23 | o4_mini_2025_04_16high__hal_generalist | 15 | 0 | 16 | 26 | 10 |
| uncorrected | swebench_verified_mini | 24 | o3_2025_04_16medium__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| uncorrected | swebench_verified_mini | 25 | o3_mini_2025_01_31high__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| uncorrected | swebench_verified_mini | 26 | o3_mini_2025_01_31low__hal_generalist | 16 | 0 | 17 | 26 | 9 |
| uncorrected | taubench_airline | 1 | claude_opus_4_20250514high__taubench_fewshot | 0 | 24 | 1 | 18 | 17 |
| uncorrected | taubench_airline | 2 | claude_opus_4_1high__taubench_fewshot | 0 | 20 | 1 | 22 | 21 |
| uncorrected | taubench_airline | 3 | o4_mini_2025_04_16high__taubench_fewshot | 0 | 17 | 1 | 25 | 24 |
| uncorrected | taubench_airline | 4 | claude_3_7_sonnet_20250219default__hal_generalist | 0 | 11 | 1 | 31 | 30 |
| uncorrected | taubench_airline | 5 | claude_opus_4_20250514default__taubench_fewshot | 0 | 14 | 1 | 28 | 27 |
| uncorrected | taubench_airline | 6 | gpt_4_1_2025_04_14default__taubench_fewshot | 0 | 14 | 1 | 28 | 27 |
| uncorrected | taubench_airline | 7 | o4_mini_2025_04_16high__taubench_toolcalling | 0 | 15 | 1 | 27 | 26 |
| uncorrected | taubench_airline | 8 | claude_opus_4_1default__hal_generalist | 0 | 10 | 1 | 32 | 31 |
| uncorrected | taubench_airline | 9 | claude_opus_4_1default__taubench_fewshot | 0 | 12 | 1 | 30 | 29 |
| uncorrected | taubench_airline | 10 | o3_2025_04_16medium__taubench_toolcalling | 0 | 12 | 1 | 30 | 29 |
| uncorrected | taubench_airline | 11 | claude_3_7_sonnethigh__taubench_toolcalling | 0 | 9 | 1 | 33 | 32 |
| uncorrected | taubench_airline | 12 | claude_opus_4_1high__taubench_toolcalling | 0 | 11 | 1 | 31 | 30 |
| uncorrected | taubench_airline | 13 | gpt_5high__taubench_fewshot | 0 | 9 | 1 | 33 | 32 |
| uncorrected | taubench_airline | 14 | claude_opus_4_1default__taubench_toolcalling | 0 | 9 | 1 | 33 | 32 |
| uncorrected | taubench_airline | 15 | gpt_5minimal__taubench_fewshot | 0 | 8 | 1 | 34 | 33 |
| uncorrected | taubench_airline | 16 | gpt_5_2025_08_07medium__taubench_toolcalling | 0 | 7 | 1 | 35 | 34 |
| uncorrected | taubench_airline | 17 | o3_2025_04_16default__taubench_fewshot | 0 | 9 | 1 | 33 | 32 |
| uncorrected | taubench_airline | 18 | o4_mini_2025_04_16low__taubench_fewshot | 0 | 9 | 1 | 33 | 32 |
| uncorrected | taubench_airline | 19 | deepseek_chatdefault__taubench_toolcalling | 2 | 8 | 3 | 34 | 31 |
| uncorrected | taubench_airline | 20 | claude_3_7_sonnet_20250219high__hal_generalist | 1 | 7 | 2 | 35 | 33 |
| uncorrected | taubench_airline | 21 | claude_3_7_sonnetdefault__taubench_toolcalling | 2 | 7 | 3 | 35 | 32 |
| uncorrected | taubench_airline | 22 | claude_opus_4_20250514default__hal_generalist | 1 | 7 | 2 | 35 | 33 |
| uncorrected | taubench_airline | 23 | claude_opus_4_20250514high__hal_generalist | 1 | 7 | 2 | 35 | 33 |
| uncorrected | taubench_airline | 24 | gemini_2_0_flashdefault__taubench_fewshot | 1 | 7 | 2 | 35 | 33 |
| uncorrected | taubench_airline | 25 | o3_2025_04_03default__taubench_fewshot | 2 | 7 | 3 | 35 | 32 |
| uncorrected | taubench_airline | 26 | o3_mini_2025_01_31high__taubench_fewshot | 3 | 4 | 4 | 38 | 34 |
| uncorrected | taubench_airline | 27 | gpt_5minimal__hal_generalist | 3 | 4 | 4 | 38 | 34 |
| uncorrected | taubench_airline | 28 | deepseek_r1default__taubench_fewshot | 6 | 3 | 7 | 39 | 32 |
| uncorrected | taubench_airline | 29 | deepseek_r1default__taubench_toolcalling | 6 | 2 | 7 | 40 | 33 |
| uncorrected | taubench_airline | 30 | gpt_4_1_2025_04_14default__taubench_toolcalling | 6 | 2 | 7 | 40 | 33 |
| uncorrected | taubench_airline | 31 | o4_mini_2025_04_16low__taubench_toolcalling | 6 | 3 | 7 | 39 | 32 |
| uncorrected | taubench_airline | 32 | deepseek_v3default__taubench_fewshot | 10 | 1 | 11 | 41 | 30 |
| uncorrected | taubench_airline | 33 | claude_opus_4_1high__hal_generalist | 11 | 1 | 12 | 41 | 29 |
| uncorrected | taubench_airline | 34 | gpt_5high__hal_generalist | 16 | 1 | 17 | 41 | 24 |
| uncorrected | taubench_airline | 35 | gemini_2_0_flash_001high__taubench_toolcalling | 18 | 1 | 19 | 41 | 22 |
| uncorrected | taubench_airline | 36 | gemini_2_0_flashdefault__hal_generalist | 25 | 0 | 26 | 42 | 16 |
| uncorrected | taubench_airline | 37 | o4_mini_2025_04_16low__hal_generalist | 25 | 0 | 26 | 42 | 16 |
| uncorrected | taubench_airline | 38 | o3_2025_04_16default__hal_generalist | 25 | 0 | 26 | 42 | 16 |
| uncorrected | taubench_airline | 39 | deepseek_v3default__hal_generalist | 29 | 0 | 30 | 42 | 12 |
| uncorrected | taubench_airline | 40 | o4_mini_2025_04_16high__hal_generalist | 27 | 0 | 28 | 42 | 14 |
| uncorrected | taubench_airline | 41 | gpt_4_1_2025_04_14default__hal_generalist | 31 | 0 | 32 | 42 | 10 |
| uncorrected | taubench_airline | 42 | deepseek_r1default__hal_generalist | 35 | 0 | 36 | 42 | 6 |
| uncorrected | usaco | 1 | gpt_5_2025_08_07default__usaco_episodic_semantic | 0 | 13 | 1 | 1 | 0 |
| uncorrected | usaco | 2 | o4_mini_2025_04_16high__usaco_episodic_semantic | 1 | 12 | 2 | 2 | 0 |
| uncorrected | usaco | 3 | o3_mini_2025_01_31high__usaco_episodic_semantic | 2 | 8 | 3 | 6 | 3 |
| uncorrected | usaco | 4 | claude_opus_4_1default__usaco_episodic_semantic | 2 | 8 | 3 | 6 | 3 |
| uncorrected | usaco | 5 | o3_2025_04_16default__usaco_episodic_semantic | 2 | 8 | 3 | 6 | 3 |
| uncorrected | usaco | 6 | gpt_4_1_2025_04_14default__usaco_episodic_semantic | 2 | 8 | 3 | 6 | 3 |
| uncorrected | usaco | 7 | deepseek_v3default__usaco_episodic_semantic | 6 | 5 | 7 | 9 | 2 |
| uncorrected | usaco | 8 | deepseek_r1default__usaco_episodic_semantic | 6 | 5 | 7 | 9 | 2 |
| uncorrected | usaco | 9 | o3_mini_2025_01_31low__usaco_episodic_semantic | 6 | 5 | 7 | 9 | 2 |
| uncorrected | usaco | 10 | o4_mini_2025_04_16low__usaco_episodic_semantic | 9 | 0 | 10 | 14 | 4 |
| uncorrected | usaco | 11 | claude_3_7_sonnet_20250219default__usaco_episodic_semantic | 9 | 0 | 10 | 14 | 4 |
| uncorrected | usaco | 12 | gemini_2_0_flashdefault__usaco_episodic_semantic | 9 | 0 | 10 | 14 | 4 |
| uncorrected | usaco | 13 | claude_3_7_sonnet_20250219high__usaco_episodic_semantic | 9 | 0 | 10 | 14 | 4 |
| uncorrected | usaco | 14 | gpt_4_1_2025_04_14default__hal_generalist | 9 | 0 | 10 | 14 | 4 |
| uncorrected | harbor | 1 | GPT-5.5__codex | 0 | 13 | 1 | 5 | 4 |
| uncorrected | harbor | 2 | GPT-5.5__terminus-2 | 0 | 11 | 1 | 7 | 6 |
| uncorrected | harbor | 3 | Opus 4.8__claude-code | 0 | 12 | 1 | 6 | 5 |
| uncorrected | harbor | 4 | Opus 4.8__terminus-2 | 0 | 11 | 1 | 7 | 6 |
| uncorrected | harbor | 5 | Gemini 3.1__gemini-cli | 0 | 5 | 1 | 13 | 12 |
| uncorrected | harbor | 6 | GLM 5.2__claude-code | 1 | 1 | 2 | 17 | 15 |
| uncorrected | harbor | 7 | Gemini 3.1__terminus-2 | 2 | 0 | 3 | 18 | 15 |
| uncorrected | harbor | 8 | Kimi K2.6__claude-code | 4 | 0 | 5 | 18 | 13 |
| uncorrected | harbor | 9 | GLM 5.2__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| uncorrected | harbor | 10 | Kimi K2.6__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| uncorrected | harbor | 11 | MiniMax M3__claude-code | 4 | 0 | 5 | 18 | 13 |
| uncorrected | harbor | 12 | DeepSeek V4__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| uncorrected | harbor | 13 | MiMo V2.5__claude-code | 5 | 0 | 6 | 18 | 12 |
| uncorrected | harbor | 14 | MiMo V2.5__terminus-2 | 5 | 0 | 6 | 18 | 12 |
| uncorrected | harbor | 15 | MiniMax M3__terminus-2 | 4 | 0 | 5 | 18 | 13 |
| uncorrected | harbor | 16 | Qwen3.7__claude-code | 5 | 0 | 6 | 18 | 12 |
| uncorrected | harbor | 17 | Qwen3.7__terminus-2 | 5 | 0 | 6 | 18 | 12 |
| uncorrected | harbor | 18 | DeepSeek V4__claude-code | 6 | 0 | 7 | 18 | 11 |

### 6e. SWE-bench Verified Mini: every separable pair (primary), so the counts in 6d can be checked by hand

`winner` is the higher system on the shared tasks; p is the exact McNemar p of the pair; q is BH over the board's 325 pairs (K = 26). 211 pairs are separable.

| winner | loser | n_shared | winner only | loser only | p | q |
|---|---|---|---|---|---|---|
| claude_haiku_4_5_20251001high__hal_generalist | claude_3_7_sonnet_20250219default__hal_generalist | 49 | 9 | 1 | 0.0214844 | 0.0340606 |
| claude_opus_4_1_20250805default__hal_generalist | claude_3_7_sonnet_20250219default__hal_generalist | 49 | 15 | 2 | 0.00234985 | 0.00444013 |
| claude_opus_4_1_20250805default__sweagent | claude_3_7_sonnet_20250219default__hal_generalist | 49 | 19 | 0 | 3.8147e-06 | 1.49371e-05 |
| claude_opus_4_1_20250805high__hal_generalist | claude_3_7_sonnet_20250219default__hal_generalist | 49 | 16 | 2 | 0.00131226 | 0.00255379 |
| claude_sonnet_4_5_20250929default__sweagent | claude_3_7_sonnet_20250219default__hal_generalist | 49 | 22 | 0 | 4.76837e-07 | 2.49955e-06 |
| claude_3_7_sonnet_20250219default__hal_generalist | deepseek_r1default__hal_generalist | 49 | 13 | 3 | 0.0212708 | 0.0340542 |
| claude_3_7_sonnet_20250219default__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 49 | 12 | 0 | 0.000488281 | 0.00107224 |
| claude_3_7_sonnet_20250219default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 49 | 12 | 0 | 0.000488281 | 0.00107224 |
| claude_3_7_sonnet_20250219default__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 49 | 12 | 0 | 0.000488281 | 0.00107224 |
| gpt_5_2025_08_07default__sweagent | claude_3_7_sonnet_20250219default__hal_generalist | 49 | 18 | 0 | 7.62939e-06 | 2.61006e-05 |
| o3_2025_04_16default__sweagent | claude_3_7_sonnet_20250219default__hal_generalist | 46 | 13 | 1 | 0.00183105 | 0.00350055 |
| claude_3_7_sonnet_20250219default__hal_generalist | o3_2025_04_16medium__hal_generalist | 49 | 13 | 0 | 0.000244141 | 0.000596584 |
| claude_3_7_sonnet_20250219default__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 49 | 13 | 0 | 0.000244141 | 0.000596584 |
| claude_3_7_sonnet_20250219default__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 49 | 13 | 0 | 0.000244141 | 0.000596584 |
| claude_3_7_sonnet_20250219default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 49 | 12 | 0 | 0.000488281 | 0.00107224 |
| claude_3_7_sonnet_20250219default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 49 | 10 | 0 | 0.00195312 | 0.00371208 |
| claude_opus_4_1_20250805default__sweagent | claude_3_7_sonnet_20250219high__hal_generalist | 50 | 16 | 2 | 0.00131226 | 0.00255379 |
| claude_opus_4_1_20250805high__hal_generalist | claude_3_7_sonnet_20250219high__hal_generalist | 50 | 10 | 1 | 0.0117188 | 0.0198364 |
| claude_sonnet_4_5_20250929default__sweagent | claude_3_7_sonnet_20250219high__hal_generalist | 50 | 18 | 1 | 7.62939e-05 | 0.000204922 |
| claude_3_7_sonnet_20250219high__hal_generalist | deepseek_r1default__hal_generalist | 50 | 19 | 3 | 0.000855446 | 0.00179368 |
| claude_3_7_sonnet_20250219high__hal_generalist | deepseek_v3default__hal_generalist | 50 | 16 | 2 | 0.00131226 | 0.00255379 |
| claude_3_7_sonnet_20250219high__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 18 | 0 | 7.62939e-06 | 2.61006e-05 |
| claude_3_7_sonnet_20250219high__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 18 | 0 | 7.62939e-06 | 2.61006e-05 |
| claude_3_7_sonnet_20250219high__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 18 | 0 | 7.62939e-06 | 2.61006e-05 |
| gpt_5_2025_08_07default__sweagent | claude_3_7_sonnet_20250219high__hal_generalist | 50 | 14 | 1 | 0.000976562 | 0.00197132 |
| claude_3_7_sonnet_20250219high__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 16 | 4 | 0.0118179 | 0.0199007 |
| claude_3_7_sonnet_20250219high__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 19 | 0 | 3.8147e-06 | 1.49371e-05 |
| claude_3_7_sonnet_20250219high__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 19 | 0 | 3.8147e-06 | 1.49371e-05 |
| claude_3_7_sonnet_20250219high__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 19 | 0 | 3.8147e-06 | 1.49371e-05 |
| claude_3_7_sonnet_20250219high__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 18 | 0 | 7.62939e-06 | 2.61006e-05 |
| claude_3_7_sonnet_20250219high__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 17 | 1 | 0.000144958 | 0.000370957 |
| claude_haiku_4_5_20251001high__hal_generalist | claude_haiku_4_5_20251001default__hal_generalist | 49 | 12 | 2 | 0.0129395 | 0.0214557 |
| claude_opus_4_1_20250805default__hal_generalist | claude_haiku_4_5_20251001default__hal_generalist | 49 | 16 | 2 | 0.00131226 | 0.00255379 |
| claude_opus_4_1_20250805default__sweagent | claude_haiku_4_5_20251001default__hal_generalist | 49 | 21 | 0 | 9.53674e-07 | 4.558e-06 |
| claude_opus_4_1_20250805high__hal_generalist | claude_haiku_4_5_20251001default__hal_generalist | 49 | 18 | 2 | 0.000402451 | 0.000954718 |
| claude_sonnet_4_5_20250929default__sweagent | claude_haiku_4_5_20251001default__hal_generalist | 49 | 23 | 0 | 2.38419e-07 | 1.40884e-06 |
| claude_haiku_4_5_20251001default__hal_generalist | deepseek_r1default__hal_generalist | 49 | 10 | 1 | 0.0117188 | 0.0198364 |
| claude_haiku_4_5_20251001default__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 49 | 12 | 1 | 0.00341797 | 0.00620581 |
| claude_haiku_4_5_20251001default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 49 | 11 | 0 | 0.000976562 | 0.00197132 |
| claude_haiku_4_5_20251001default__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 49 | 11 | 0 | 0.000976562 | 0.00197132 |
| gpt_5_2025_08_07default__sweagent | claude_haiku_4_5_20251001default__hal_generalist | 49 | 22 | 2 | 3.5882e-05 | 0.000102295 |
| o3_2025_04_16default__sweagent | claude_haiku_4_5_20251001default__hal_generalist | 47 | 17 | 3 | 0.00257683 | 0.00478554 |
| claude_haiku_4_5_20251001default__hal_generalist | o3_2025_04_16medium__hal_generalist | 49 | 12 | 0 | 0.000488281 | 0.00107224 |
| claude_haiku_4_5_20251001default__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 49 | 12 | 0 | 0.000488281 | 0.00107224 |
| claude_haiku_4_5_20251001default__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 49 | 12 | 0 | 0.000488281 | 0.00107224 |
| claude_haiku_4_5_20251001default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 49 | 11 | 0 | 0.000976562 | 0.00197132 |
| claude_haiku_4_5_20251001default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 49 | 10 | 1 | 0.0117188 | 0.0198364 |
| claude_haiku_4_5_20251001high__hal_generalist | claude_haiku_4_5default__hal_generalist | 50 | 14 | 4 | 0.0308838 | 0.048025 |
| claude_opus_4_1_20250805default__sweagent | claude_haiku_4_5_20251001high__hal_generalist | 50 | 12 | 1 | 0.00341797 | 0.00620581 |
| claude_sonnet_4_5_20250929default__sweagent | claude_haiku_4_5_20251001high__hal_generalist | 50 | 15 | 1 | 0.000518799 | 0.00110927 |
| claude_haiku_4_5_20251001high__hal_generalist | deepseek_r1default__hal_generalist | 50 | 20 | 1 | 2.09808e-05 | 6.55651e-05 |
| claude_haiku_4_5_20251001high__hal_generalist | deepseek_v3default__hal_generalist | 50 | 18 | 1 | 7.62939e-05 | 0.000204922 |
| claude_haiku_4_5_20251001high__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 22 | 1 | 5.72205e-06 | 2.08951e-05 |
| claude_haiku_4_5_20251001high__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 21 | 0 | 9.53674e-07 | 4.558e-06 |
| claude_haiku_4_5_20251001high__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 21 | 0 | 9.53674e-07 | 4.558e-06 |
| gpt_5_2025_08_07default__sweagent | claude_haiku_4_5_20251001high__hal_generalist | 50 | 13 | 3 | 0.0212708 | 0.0340542 |
| claude_haiku_4_5_20251001high__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 18 | 3 | 0.00148964 | 0.00288174 |
| claude_haiku_4_5_20251001high__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 22 | 0 | 4.76837e-07 | 2.49955e-06 |
| claude_haiku_4_5_20251001high__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 22 | 0 | 4.76837e-07 | 2.49955e-06 |
| claude_haiku_4_5_20251001high__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 22 | 0 | 4.76837e-07 | 2.49955e-06 |
| claude_haiku_4_5_20251001high__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 21 | 0 | 9.53674e-07 | 4.558e-06 |
| claude_haiku_4_5_20251001high__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 19 | 0 | 3.8147e-06 | 1.49371e-05 |
| claude_opus_4_1_20250805default__hal_generalist | claude_haiku_4_5default__hal_generalist | 50 | 17 | 3 | 0.00257683 | 0.00478554 |
| claude_opus_4_1_20250805default__sweagent | claude_haiku_4_5default__hal_generalist | 50 | 23 | 2 | 1.94311e-05 | 6.19129e-05 |
| claude_opus_4_1_20250805high__hal_generalist | claude_haiku_4_5default__hal_generalist | 50 | 18 | 2 | 0.000402451 | 0.000954718 |
| claude_sonnet_4_5_20250929default__sweagent | claude_haiku_4_5default__hal_generalist | 50 | 25 | 1 | 8.04663e-07 | 4.15104e-06 |
| claude_haiku_4_5default__hal_generalist | deepseek_r1default__hal_generalist | 50 | 10 | 1 | 0.0117188 | 0.0198364 |
| claude_haiku_4_5default__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 12 | 1 | 0.00341797 | 0.00620581 |
| claude_haiku_4_5default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 11 | 0 | 0.000976562 | 0.00197132 |
| claude_haiku_4_5default__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 11 | 0 | 0.000976562 | 0.00197132 |
| gpt_5_2025_08_07default__sweagent | claude_haiku_4_5default__hal_generalist | 50 | 22 | 2 | 3.5882e-05 | 0.000102295 |
| o3_2025_04_16default__sweagent | claude_haiku_4_5default__hal_generalist | 47 | 17 | 3 | 0.00257683 | 0.00478554 |
| claude_haiku_4_5default__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 12 | 0 | 0.000488281 | 0.00107224 |
| claude_haiku_4_5default__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 12 | 0 | 0.000488281 | 0.00107224 |
| claude_haiku_4_5default__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 12 | 0 | 0.000488281 | 0.00107224 |
| claude_haiku_4_5default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 12 | 1 | 0.00341797 | 0.00620581 |
| claude_opus_4_1_20250805default__hal_generalist | claude_opus_4_20250514high__hal_generalist | 50 | 13 | 2 | 0.00738525 | 0.0129043 |
| claude_opus_4_1_20250805default__hal_generalist | claude_sonnet_4_5_20250929default__hal_generalist | 50 | 11 | 2 | 0.0224609 | 0.0352648 |
| claude_sonnet_4_5_20250929default__sweagent | claude_opus_4_1_20250805default__hal_generalist | 50 | 12 | 2 | 0.0129395 | 0.0214557 |
| claude_opus_4_1_20250805default__hal_generalist | deepseek_r1default__hal_generalist | 50 | 25 | 2 | 5.64754e-06 | 2.08951e-05 |
| claude_opus_4_1_20250805default__hal_generalist | deepseek_v3default__hal_generalist | 50 | 22 | 1 | 5.72205e-06 | 2.08951e-05 |
| claude_opus_4_1_20250805default__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 25 | 0 | 5.96046e-08 | 3.79834e-07 |
| claude_opus_4_1_20250805default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 25 | 0 | 5.96046e-08 | 3.79834e-07 |
| claude_opus_4_1_20250805default__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 25 | 0 | 5.96046e-08 | 3.79834e-07 |
| claude_opus_4_1_20250805default__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 22 | 3 | 0.000156522 | 0.000397419 |
| claude_opus_4_1_20250805default__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 26 | 0 | 2.98023e-08 | 2.2525e-07 |
| claude_opus_4_1_20250805default__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 26 | 0 | 2.98023e-08 | 2.2525e-07 |
| claude_opus_4_1_20250805default__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 26 | 0 | 2.98023e-08 | 2.2525e-07 |
| claude_opus_4_1_20250805default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 25 | 0 | 5.96046e-08 | 3.79834e-07 |
| claude_opus_4_1_20250805default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 24 | 1 | 1.54972e-06 | 7.19513e-06 |
| claude_opus_4_1_20250805default__sweagent | claude_opus_4_20250514default__hal_generalist | 50 | 17 | 1 | 0.000144958 | 0.000370957 |
| claude_opus_4_1_20250805default__sweagent | claude_opus_4_20250514high__hal_generalist | 50 | 18 | 0 | 7.62939e-06 | 2.61006e-05 |
| claude_opus_4_1_20250805default__sweagent | claude_sonnet_4_5_20250929default__hal_generalist | 50 | 18 | 2 | 0.000402451 | 0.000954718 |
| claude_opus_4_1_20250805default__sweagent | claude_sonnet_4_5_20250929high__hal_generalist | 50 | 16 | 3 | 0.00442505 | 0.00785869 |
| claude_opus_4_1_20250805default__sweagent | deepseek_r1default__hal_generalist | 50 | 30 | 0 | 1.86265e-09 | 2.32831e-08 |
| claude_opus_4_1_20250805default__sweagent | deepseek_v3default__hal_generalist | 50 | 28 | 0 | 7.45058e-09 | 7.81109e-08 |
| claude_opus_4_1_20250805default__sweagent | gemini_2_0_flashdefault__hal_generalist | 50 | 32 | 0 | 4.65661e-10 | 7.96526e-09 |
| claude_opus_4_1_20250805default__sweagent | gpt_4_1_2025_04_14default__hal_generalist | 50 | 32 | 0 | 4.65661e-10 | 7.96526e-09 |
| claude_opus_4_1_20250805default__sweagent | gpt_4o_2024_11_20default__hal_generalist | 50 | 32 | 0 | 4.65661e-10 | 7.96526e-09 |
| claude_opus_4_1_20250805default__sweagent | gpt_5_2025_08_07medium__hal_generalist | 50 | 28 | 2 | 8.67993e-07 | 4.40778e-06 |
| claude_opus_4_1_20250805default__sweagent | o3_2025_04_16medium__hal_generalist | 50 | 33 | 0 | 2.32831e-10 | 6.30583e-09 |
| claude_opus_4_1_20250805default__sweagent | o3_mini_2025_01_31high__hal_generalist | 50 | 33 | 0 | 2.32831e-10 | 6.30583e-09 |
| claude_opus_4_1_20250805default__sweagent | o3_mini_2025_01_31low__hal_generalist | 50 | 33 | 0 | 2.32831e-10 | 6.30583e-09 |
| claude_opus_4_1_20250805default__sweagent | o4_mini_2025_04_16high__hal_generalist | 50 | 32 | 0 | 4.65661e-10 | 7.96526e-09 |
| claude_opus_4_1_20250805default__sweagent | o4_mini_2025_04_16low__hal_generalist | 50 | 30 | 0 | 1.86265e-09 | 2.32831e-08 |
| claude_opus_4_1_20250805high__hal_generalist | claude_opus_4_20250514default__hal_generalist | 50 | 13 | 2 | 0.00738525 | 0.0129043 |
| claude_opus_4_1_20250805high__hal_generalist | claude_opus_4_20250514high__hal_generalist | 50 | 13 | 0 | 0.000244141 | 0.000596584 |
| claude_opus_4_1_20250805high__hal_generalist | claude_sonnet_4_5_20250929default__hal_generalist | 50 | 14 | 3 | 0.0127258 | 0.021319 |
| claude_sonnet_4_5_20250929default__sweagent | claude_opus_4_1_20250805high__hal_generalist | 50 | 9 | 1 | 0.0214844 | 0.0340606 |
| claude_opus_4_1_20250805high__hal_generalist | deepseek_r1default__hal_generalist | 50 | 26 | 1 | 4.17233e-07 | 2.33794e-06 |
| claude_opus_4_1_20250805high__hal_generalist | deepseek_v3default__hal_generalist | 50 | 23 | 0 | 2.38419e-07 | 1.40884e-06 |
| claude_opus_4_1_20250805high__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 27 | 0 | 1.49012e-08 | 1.38368e-07 |
| claude_opus_4_1_20250805high__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 27 | 0 | 1.49012e-08 | 1.38368e-07 |
| claude_opus_4_1_20250805high__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 27 | 0 | 1.49012e-08 | 1.38368e-07 |
| claude_opus_4_1_20250805high__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 22 | 1 | 5.72205e-06 | 2.08951e-05 |
| claude_opus_4_1_20250805high__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 28 | 0 | 7.45058e-09 | 7.81109e-08 |
| claude_opus_4_1_20250805high__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 28 | 0 | 7.45058e-09 | 7.81109e-08 |
| claude_opus_4_1_20250805high__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 28 | 0 | 7.45058e-09 | 7.81109e-08 |
| claude_opus_4_1_20250805high__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 27 | 0 | 1.49012e-08 | 1.38368e-07 |
| claude_opus_4_1_20250805high__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 26 | 1 | 4.17233e-07 | 2.33794e-06 |
| claude_sonnet_4_5_20250929default__sweagent | claude_opus_4_20250514default__hal_generalist | 50 | 19 | 0 | 3.8147e-06 | 1.49371e-05 |
| claude_opus_4_20250514default__hal_generalist | deepseek_r1default__hal_generalist | 50 | 16 | 2 | 0.00131226 | 0.00255379 |
| claude_opus_4_20250514default__hal_generalist | deepseek_v3default__hal_generalist | 50 | 15 | 3 | 0.00753784 | 0.0130308 |
| claude_opus_4_20250514default__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 16 | 0 | 3.05176e-05 | 8.85555e-05 |
| claude_opus_4_20250514default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 16 | 0 | 3.05176e-05 | 8.85555e-05 |
| claude_opus_4_20250514default__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 16 | 0 | 3.05176e-05 | 8.85555e-05 |
| gpt_5_2025_08_07default__sweagent | claude_opus_4_20250514default__hal_generalist | 50 | 16 | 1 | 0.000274658 | 0.000666149 |
| claude_opus_4_20250514default__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 14 | 4 | 0.0308838 | 0.048025 |
| claude_opus_4_20250514default__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 17 | 0 | 1.52588e-05 | 4.91001e-05 |
| claude_opus_4_20250514default__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 17 | 0 | 1.52588e-05 | 4.91001e-05 |
| claude_opus_4_20250514default__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 17 | 0 | 1.52588e-05 | 4.91001e-05 |
| claude_opus_4_20250514default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 16 | 0 | 3.05176e-05 | 8.85555e-05 |
| claude_opus_4_20250514default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 15 | 1 | 0.000518799 | 0.00110927 |
| claude_sonnet_4_5_20250929default__sweagent | claude_opus_4_20250514high__hal_generalist | 50 | 22 | 1 | 5.72205e-06 | 2.08951e-05 |
| claude_opus_4_20250514high__hal_generalist | deepseek_r1default__hal_generalist | 50 | 13 | 1 | 0.00183105 | 0.00350055 |
| claude_opus_4_20250514high__hal_generalist | deepseek_v3default__hal_generalist | 50 | 11 | 1 | 0.00634766 | 0.0112119 |
| claude_opus_4_20250514high__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 14 | 0 | 0.00012207 | 0.000319942 |
| claude_opus_4_20250514high__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 14 | 0 | 0.00012207 | 0.000319942 |
| claude_opus_4_20250514high__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 14 | 0 | 0.00012207 | 0.000319942 |
| gpt_5_2025_08_07default__sweagent | claude_opus_4_20250514high__hal_generalist | 50 | 19 | 2 | 0.000221252 | 0.000557419 |
| o3_2025_04_16default__sweagent | claude_opus_4_20250514high__hal_generalist | 47 | 15 | 4 | 0.0192108 | 0.0312176 |
| claude_opus_4_20250514high__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 15 | 0 | 6.10352e-05 | 0.000169542 |
| claude_opus_4_20250514high__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 15 | 0 | 6.10352e-05 | 0.000169542 |
| claude_opus_4_20250514high__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 15 | 0 | 6.10352e-05 | 0.000169542 |
| claude_opus_4_20250514high__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 15 | 1 | 0.000518799 | 0.00110927 |
| claude_opus_4_20250514high__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 14 | 2 | 0.00418091 | 0.00750716 |
| claude_sonnet_4_5_20250929default__sweagent | claude_sonnet_4_5_20250929default__hal_generalist | 50 | 20 | 1 | 2.09808e-05 | 6.55651e-05 |
| claude_sonnet_4_5_20250929default__hal_generalist | deepseek_r1default__hal_generalist | 50 | 16 | 2 | 0.00131226 | 0.00255379 |
| claude_sonnet_4_5_20250929default__hal_generalist | deepseek_v3default__hal_generalist | 50 | 15 | 3 | 0.00753784 | 0.0130308 |
| claude_sonnet_4_5_20250929default__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 16 | 0 | 3.05176e-05 | 8.85555e-05 |
| claude_sonnet_4_5_20250929default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 16 | 0 | 3.05176e-05 | 8.85555e-05 |
| claude_sonnet_4_5_20250929default__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 16 | 0 | 3.05176e-05 | 8.85555e-05 |
| gpt_5_2025_08_07default__sweagent | claude_sonnet_4_5_20250929default__hal_generalist | 50 | 17 | 2 | 0.000728607 | 0.00153765 |
| claude_sonnet_4_5_20250929default__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 13 | 3 | 0.0212708 | 0.0340542 |
| claude_sonnet_4_5_20250929default__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 17 | 0 | 1.52588e-05 | 4.91001e-05 |
| claude_sonnet_4_5_20250929default__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 17 | 0 | 1.52588e-05 | 4.91001e-05 |
| claude_sonnet_4_5_20250929default__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 17 | 0 | 1.52588e-05 | 4.91001e-05 |
| claude_sonnet_4_5_20250929default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 16 | 0 | 3.05176e-05 | 8.85555e-05 |
| claude_sonnet_4_5_20250929default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 15 | 1 | 0.000518799 | 0.00110927 |
| claude_sonnet_4_5_20250929default__sweagent | claude_sonnet_4_5_20250929high__hal_generalist | 50 | 17 | 1 | 0.000144958 | 0.000370957 |
| claude_sonnet_4_5_20250929default__sweagent | deepseek_r1default__hal_generalist | 50 | 33 | 0 | 2.32831e-10 | 6.30583e-09 |
| claude_sonnet_4_5_20250929default__sweagent | deepseek_v3default__hal_generalist | 50 | 31 | 0 | 9.31323e-10 | 1.26117e-08 |
| claude_sonnet_4_5_20250929default__sweagent | gemini_2_0_flashdefault__hal_generalist | 50 | 35 | 0 | 5.82077e-11 | 2.7025e-09 |
| claude_sonnet_4_5_20250929default__sweagent | gpt_4_1_2025_04_14default__hal_generalist | 50 | 35 | 0 | 5.82077e-11 | 2.7025e-09 |
| claude_sonnet_4_5_20250929default__sweagent | gpt_4o_2024_11_20default__hal_generalist | 50 | 35 | 0 | 5.82077e-11 | 2.7025e-09 |
| claude_sonnet_4_5_20250929default__sweagent | gpt_5_2025_08_07medium__hal_generalist | 50 | 30 | 1 | 2.98023e-08 | 2.2525e-07 |
| claude_sonnet_4_5_20250929default__sweagent | o3_2025_04_16default__sweagent | 47 | 11 | 2 | 0.0224609 | 0.0352648 |
| claude_sonnet_4_5_20250929default__sweagent | o3_2025_04_16medium__hal_generalist | 50 | 36 | 0 | 2.91038e-11 | 2.7025e-09 |
| claude_sonnet_4_5_20250929default__sweagent | o3_mini_2025_01_31high__hal_generalist | 50 | 36 | 0 | 2.91038e-11 | 2.7025e-09 |
| claude_sonnet_4_5_20250929default__sweagent | o3_mini_2025_01_31low__hal_generalist | 50 | 36 | 0 | 2.91038e-11 | 2.7025e-09 |
| claude_sonnet_4_5_20250929default__sweagent | o4_mini_2025_04_16high__hal_generalist | 50 | 35 | 0 | 5.82077e-11 | 2.7025e-09 |
| claude_sonnet_4_5_20250929default__sweagent | o4_mini_2025_04_16low__hal_generalist | 50 | 33 | 0 | 2.32831e-10 | 6.30583e-09 |
| claude_sonnet_4_5_20250929high__hal_generalist | deepseek_r1default__hal_generalist | 50 | 20 | 3 | 0.000488281 | 0.00107224 |
| claude_sonnet_4_5_20250929high__hal_generalist | deepseek_v3default__hal_generalist | 50 | 17 | 2 | 0.000728607 | 0.00153765 |
| claude_sonnet_4_5_20250929high__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 19 | 0 | 3.8147e-06 | 1.49371e-05 |
| claude_sonnet_4_5_20250929high__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 19 | 0 | 3.8147e-06 | 1.49371e-05 |
| claude_sonnet_4_5_20250929high__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 19 | 0 | 3.8147e-06 | 1.49371e-05 |
| gpt_5_2025_08_07default__sweagent | claude_sonnet_4_5_20250929high__hal_generalist | 50 | 14 | 2 | 0.00418091 | 0.00750716 |
| claude_sonnet_4_5_20250929high__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 16 | 3 | 0.00442505 | 0.00785869 |
| claude_sonnet_4_5_20250929high__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 20 | 0 | 1.90735e-06 | 8.49162e-06 |
| claude_sonnet_4_5_20250929high__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 20 | 0 | 1.90735e-06 | 8.49162e-06 |
| claude_sonnet_4_5_20250929high__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 20 | 0 | 1.90735e-06 | 8.49162e-06 |
| claude_sonnet_4_5_20250929high__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 19 | 0 | 3.8147e-06 | 1.49371e-05 |
| claude_sonnet_4_5_20250929high__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 18 | 1 | 7.62939e-05 | 0.000204922 |
| gpt_5_2025_08_07default__sweagent | deepseek_r1default__hal_generalist | 50 | 30 | 1 | 2.98023e-08 | 2.2525e-07 |
| o3_2025_04_16default__sweagent | deepseek_r1default__hal_generalist | 47 | 24 | 1 | 1.54972e-06 | 7.19513e-06 |
| gpt_5_2025_08_07default__sweagent | deepseek_v3default__hal_generalist | 50 | 28 | 1 | 1.11759e-07 | 6.98492e-07 |
| o3_2025_04_16default__sweagent | deepseek_v3default__hal_generalist | 47 | 22 | 1 | 5.72205e-06 | 2.08951e-05 |
| gpt_5_2025_08_07default__sweagent | gemini_2_0_flashdefault__hal_generalist | 50 | 31 | 0 | 9.31323e-10 | 1.26117e-08 |
| o3_2025_04_16default__sweagent | gemini_2_0_flashdefault__hal_generalist | 47 | 25 | 0 | 5.96046e-08 | 3.79834e-07 |
| gpt_5_2025_08_07default__sweagent | gpt_4_1_2025_04_14default__hal_generalist | 50 | 31 | 0 | 9.31323e-10 | 1.26117e-08 |
| gpt_5_2025_08_07medium__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 6 | 0 | 0.03125 | 0.0481339 |
| o3_2025_04_16default__sweagent | gpt_4_1_2025_04_14default__hal_generalist | 47 | 25 | 0 | 5.96046e-08 | 3.79834e-07 |
| gpt_5_2025_08_07default__sweagent | gpt_4o_2024_11_20default__hal_generalist | 50 | 31 | 0 | 9.31323e-10 | 1.26117e-08 |
| gpt_5_2025_08_07medium__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 6 | 0 | 0.03125 | 0.0481339 |
| o3_2025_04_16default__sweagent | gpt_4o_2024_11_20default__hal_generalist | 47 | 25 | 0 | 5.96046e-08 | 3.79834e-07 |
| gpt_5_2025_08_07default__sweagent | gpt_5_2025_08_07medium__hal_generalist | 50 | 26 | 1 | 4.17233e-07 | 2.33794e-06 |
| gpt_5_2025_08_07default__sweagent | o3_2025_04_16medium__hal_generalist | 50 | 32 | 0 | 4.65661e-10 | 7.96526e-09 |
| gpt_5_2025_08_07default__sweagent | o3_mini_2025_01_31high__hal_generalist | 50 | 32 | 0 | 4.65661e-10 | 7.96526e-09 |
| gpt_5_2025_08_07default__sweagent | o3_mini_2025_01_31low__hal_generalist | 50 | 32 | 0 | 4.65661e-10 | 7.96526e-09 |
| gpt_5_2025_08_07default__sweagent | o4_mini_2025_04_16high__hal_generalist | 50 | 31 | 0 | 9.31323e-10 | 1.26117e-08 |
| gpt_5_2025_08_07default__sweagent | o4_mini_2025_04_16low__hal_generalist | 50 | 29 | 0 | 3.72529e-09 | 4.48415e-08 |
| o3_2025_04_16default__sweagent | gpt_5_2025_08_07medium__hal_generalist | 47 | 21 | 2 | 6.60419e-05 | 0.000181895 |
| gpt_5_2025_08_07medium__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 7 | 0 | 0.015625 | 0.0255182 |
| gpt_5_2025_08_07medium__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 7 | 0 | 0.015625 | 0.0255182 |
| gpt_5_2025_08_07medium__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 7 | 0 | 0.015625 | 0.0255182 |
| o3_2025_04_16default__sweagent | o3_2025_04_16medium__hal_generalist | 47 | 26 | 0 | 2.98023e-08 | 2.2525e-07 |
| o3_2025_04_16default__sweagent | o3_mini_2025_01_31high__hal_generalist | 47 | 26 | 0 | 2.98023e-08 | 2.2525e-07 |
| o3_2025_04_16default__sweagent | o3_mini_2025_01_31low__hal_generalist | 47 | 26 | 0 | 2.98023e-08 | 2.2525e-07 |
| o3_2025_04_16default__sweagent | o4_mini_2025_04_16high__hal_generalist | 47 | 25 | 0 | 5.96046e-08 | 3.79834e-07 |
| o3_2025_04_16default__sweagent | o4_mini_2025_04_16low__hal_generalist | 47 | 23 | 0 | 2.38419e-07 | 1.40884e-06 |

### 6f. Printed rank outside its own range

No system's printed rank falls outside its own range, in any variant on any board. The separable pairs whose winner is printed below its loser (printed order against paired order) number 0 in all (primary: 0, latest: 0, uncorrected: 0); none moves a printed rank out of its range.
