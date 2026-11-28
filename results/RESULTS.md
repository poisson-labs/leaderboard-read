# Results

Pre-registration freeze `99ecf0b0ce85d54998cefb08560d793a4fc150e5`; Prove `79d7469b3454a00f1c2382e57aac4fb962810a9b` (proofload 0.0.1); source scaffold_eval `e7ec46439b68badb3f87e55230bcf128c76a992a`; seed 20261019, B = 10000; written 2026-11-03T09:23:54-0500.

Every number: on n_shared shared tasks, 1 rollout per task-system cell (task sampling and single-run execution variance combined). AssistantBench: HAL's metric is partial credit; the binary outcome is the paper's undocumented thresholding (S1-6).


## Same-agent rerun baseline (S1-1)

| benchmark | run pairs | systems | discordant | shared task pairs | flip rate | Wilson 95% |
|---|---|---|---|---|---|---|
| AssistantBench | 2 | 2 | 5 | 66 | 7.6 pp | [3.3 pp, 16.5 pp] |
| CORE-Bench Hard | 8 | 8 | 57 | 360 | 15.8 pp | [12.4 pp, 20.0 pp] |
| GAIA | 2 | 2 | 59 | 330 | 17.9 pp | [14.1 pp, 22.4 pp] |
| SciCode | 1 | 1 | 5 | 65 | 7.7 pp | [3.3 pp, 16.8 pp] |
| SWE-bench Verified Mini | 4 | 2 | 36 | 199 | 18.1 pp | [13.4 pp, 24.0 pp] |
| USACO | 1 | 1 | 30 | 307 | 9.8 pp | [6.9 pp, 13.6 pp] |
| pooled | 18 | 16 | 192 | 1327 | 14.5 pp | [12.7 pp, 16.5 pp] |


Replicated cells: 1227 of 28646; 176 disagree across their rollouts (the data reconciliation's count). Run-pair view: 18 run pairs from 16 systems, 192 discordant of 1327 shared task pairs.


### Run-id token audit of the 18 run pairs (second pass, 2026-10-19)

Evidence: the two run ids with their timestamps stripped, and every HAL leaderboard entry in the EEE datastore export (run-level aggregates, 31dc7a7) whose score equals the run's accuracy on that benchmark, with its inference effort. `class` is a judgement on names and entries; the reason column says why. Built by `scripts/rerun_hal_entries.py` into `data/canonical/rerun_pairs_hal_entries.csv`.

| benchmark | run a (earlier) | run b | discordant / shared | solved a / b | class | HAL export entries at run a's accuracy | at run b's accuracy | reason |
|---|---|---|---|---|---|---|---|---|
| AssistantBench | `assistantbench_hal_generalist_agent_claudeopus4120250514_high_1754543029` | `assistantbench_hal_generalist_agent_claudeopus41_high_1754936482` | 5 / 33 | 2 / 5 | naming_drift | no HAL entry at this accuracy | no HAL entry at this accuracy | ids differ by a scaffold/model spelling token only; same model and effort in the matrix and in the razam2 export |
| AssistantBench | `assistantbench_assistantbench_browser_agent_deepseekaideepseekr1_1748894163` | `assistantbench_assistantbench_browser_agent_deepseekr1_1755121049` | 0 / 33 | 0 / 0 | naming_drift | DeepSeek R1 (January 2025) [effort default, runs 1] | DeepSeek R1 (January 2025) [effort default, runs 1] | ids differ by a scaffold/model spelling token only; same model and effort in the matrix and in the razam2 export |
| CORE-Bench Hard | `corebench_hard_hal_generalist_agent_1748734902` | `corebench_hard_hal_generalist_agent_1748793241` | 8 / 45 | 4 / 10 | clean_id | DeepSeek R1 (May 2025) [effort default, runs 1]; DeepSeek V3 (March 2025) [effort default, runs 1]; GPT-OSS-120B (August 2025) [effort default, runs 1]; GPT-OSS-120B High (August 2025) [effort high, runs 1] | GPT-4.1 (April 2025) [effort default, runs 1]; Gemini 2.5 Pro Preview (March 2025) [effort default, runs 1]; o3 Medium (April 2025) [effort medium, runs 1] | ids differ only by timestamp |
| CORE-Bench Hard | `corebench_hard_core_agent_opus_45_1764027531` | `corebench_hard_coreagentclaudeopus45_1765822018` | 15 / 45 | 19 / 34 | ambiguous | Claude Opus 4.1 [effort default, runs 1]; Claude Opus 4.1 High (August 2025) [effort high, runs 1]; Claude Opus 4.5 (November 2025) [effort default, runs 1]; Claude Opus 4.5 High (November 2025) [effort high, runs 1] | no HAL entry at this accuracy | stems differ (`core_agent_opus_45` vs `coreagentclaudeopus45`); the earlier run's accuracy matches both the default and high Opus 4.5 HAL entries, the later run matches no entry; 19 vs 34 of 45 solved |
| CORE-Bench Hard | `corebench_hard_coreagent_1744922373` | `corebench_hard_coreagentdeepseekr1_1757604883` | 4 / 45 | 4 / 2 | naming_drift | DeepSeek R1 (May 2025) [effort default, runs 1]; DeepSeek V3 (March 2025) [effort default, runs 1]; GPT-OSS-120B (August 2025) [effort default, runs 1]; GPT-OSS-120B High (August 2025) [effort high, runs 1] | Gemini 2.0 Flash (February 2025) [effort default, runs 1]; Gemini 2.5 Pro Preview (March 2025) [effort default, runs 1] | ids differ by a scaffold/model spelling token only; same model and effort in the matrix and in the razam2 export |
| CORE-Bench Hard | `corebench_hard_hal_generalist_agent_1747247500` | `corebench_hard_hal_generalist_agentdeepseekr1_1757615687` | 4 / 45 | 3 / 1 | naming_drift | DeepSeek R1 (January 2025) [effort default, runs 2] | no HAL entry at this accuracy | ids differ by a scaffold/model spelling token only; same model and effort in the matrix and in the razam2 export |
| CORE-Bench Hard | `corebench_hard_hal_generalist_agent_1747201030` | `corebench_hard_hal_generalist_agentgemini20flash_1755839828` | 3 / 45 | 3 / 2 | naming_drift | DeepSeek R1 (January 2025) [effort default, runs 2] | Gemini 2.0 Flash (February 2025) [effort default, runs 1]; Gemini 2.5 Pro Preview (March 2025) [effort default, runs 1] | ids differ by a scaffold/model spelling token only; same model and effort in the matrix and in the razam2 export |
| CORE-Bench Hard | `corebench_hard_hal_generalist_agent_1747200929` | `corebench_hard_hal_generalist_agentgpt41_1755644685` | 8 / 45 | 6 / 10 | naming_drift | no HAL entry at this accuracy | GPT-4.1 (April 2025) [effort default, runs 1]; Gemini 2.5 Pro Preview (March 2025) [effort default, runs 1]; o3 Medium (April 2025) [effort medium, runs 1] | ids differ by a scaffold/model spelling token only; same model and effort in the matrix and in the razam2 export |
| CORE-Bench Hard | `corebench_hard_hal_generalist_agent_1747285818` | `corebench_hard_hal_generalist_agento4minihigh_1755580383` | 7 / 45 | 11 / 16 | naming_drift | Claude-3.7 Sonnet High (February 2025) [effort high, runs 1]; o3 Medium (April 2025) [effort medium, runs 1] | Claude Opus 4.1 (August 2025) [effort default, runs 1]; Claude-3.7 Sonnet (February 2025) [effort default, runs 1]; Gemini 3 Pro Preview High (November 2025) [effort high, runs 1]; o4-mini High (April 2025) [effort high, runs 1] | ids differ by a scaffold/model spelling token only; same model and effort in the matrix and in the razam2 export |
| CORE-Bench Hard | `corebench_hard_hal_generalist_agent_1747247482` | `corebench_hard_hal_generalist_agento4minilow_1755608756` | 8 / 45 | 7 / 7 | naming_drift | o4-mini Low (April 2025) [effort low, runs 1] | o4-mini Low (April 2025) [effort low, runs 1] | ids differ by a scaffold/model spelling token only; same model and effort in the matrix and in the razam2 export |
| GAIA | `gaia_hf_open_deep_research_claudeopus41_1755030930` | `gaia_hf_open_deep_research_claudeopus41_high_1755092997` | 29 / 165 | 47 / 42 | config_change | Claude Opus 4.1 (August 2025) [effort default, runs 1]; DeepSeek V3 (March 2025) [effort default, runs 1]; o3 Medium (April 2025) [effort medium, runs 1] | Claude Opus 4.1 High (August 2025) [effort high, runs 1] | later id carries `_high`; HAL export lists the earlier run under the default-effort entry and the later under the high-effort entry |
| GAIA | `gaia_hal_generalist_agent_claudesonnet45_1759276006` | `gaia_hal_generalist_agent_claudesonnet45_1760447287` | 30 / 165 | 123 / 123 | clean_id | Claude Sonnet 4.5 (September 2025) [effort default, runs 2] | Claude Sonnet 4.5 (September 2025) [effort default, runs 2] | ids differ only by timestamp |
| SciCode | `scicode_scicode_tool_calling_agent_claudeopus4120250514_1754678715` | `scicode_scicode_tool_calling_agent_claudeopus41_high_1755107101` | 5 / 65 | 5 / 4 | config_change | Claude Opus 4.1 (August 2025) [effort default, runs 1] | GPT-4.1 (April 2025) [effort default, runs 1]; GPT-5 Medium (August 2025) [effort medium, runs 1]; o4-mini High (April 2025) [effort high, runs 1]; o4-mini Low (April 2025) [effort low, runs 1] | later id carries `_high`; HAL export lists the earlier run under the default-effort entry and the later under the high-effort entry |
| SWE-bench Verified Mini | `swebench_verified_mini_sweagentclaudeopus4120250805_1754580585` | `swebench_verified_mini_sweagentclaudeopus4120250805_1754598086` | 14 / 50 | 33 / 27 | clean_id | no HAL entry at this accuracy | Claude Opus 4.1 High (August 2025) [effort high, runs 1]; Claude-3.7 Sonnet High (February 2025) [effort high, runs 1]; o4-mini Low (April 2025) [effort low, runs 1] | ids differ only by timestamp |
| SWE-bench Verified Mini | `swebench_verified_mini_sweagentclaudeopus4120250805_1754580585` | `swebench_verified_mini_sweagentclaudeopus4120250805_1759715672` | 7 / 50 | 33 / 34 | clean_id | no HAL entry at this accuracy | Claude Sonnet 4.5 (September 2025) [effort default, runs 1] | ids differ only by timestamp |
| SWE-bench Verified Mini | `swebench_verified_mini_sweagentclaudeopus4120250805_1754598086` | `swebench_verified_mini_sweagentclaudeopus4120250805_1759715672` | 11 / 50 | 27 / 34 | clean_id | Claude Opus 4.1 High (August 2025) [effort high, runs 1]; Claude-3.7 Sonnet High (February 2025) [effort high, runs 1]; o4-mini Low (April 2025) [effort low, runs 1] | Claude Sonnet 4.5 (September 2025) [effort default, runs 1] | ids differ only by timestamp |
| SWE-bench Verified Mini | `swebench_verified_mini_sweagentclaudesonnet4520250929_1761962167` | `swebench_verified_mini_sweagentclaudesonnet4520250929_1762053095` | 4 / 49 | 36 / 34 | clean_id | no HAL entry at this accuracy | Claude Sonnet 4.5 (September 2025) [effort default, runs 1] | ids differ only by timestamp |
| USACO | `usaco_usaco_episodic__semantic_claudeopus4120250514_1756127006` | `usaco_usaco_episodic__semantic_claudeopus4120250514_high_1756132384` | 30 / 307 | 148 / 158 | config_change | Claude Opus 4.1 (August 2025) [effort default, runs 1] | Claude Opus 4.1 High (August 2025) [effort high, runs 1] | later id carries `_high`; HAL export lists the earlier run under the default-effort entry and the later under the high-effort entry |


### Rerun flip rate under three baselines

| baseline | benchmark | run pairs | systems | discordant / shared | flip rate | Wilson 95% |
|---|---|---|---|---|---|---|
| all 18 run pairs (pre-registered rule) | AssistantBench | 2 | 2 | 5 / 66 | 7.6 pp | [3.3 pp, 16.5 pp] |
| all 18 run pairs (pre-registered rule) | CORE-Bench Hard | 8 | 8 | 57 / 360 | 15.8 pp | [12.4 pp, 20.0 pp] |
| all 18 run pairs (pre-registered rule) | GAIA | 2 | 2 | 59 / 330 | 17.9 pp | [14.1 pp, 22.4 pp] |
| all 18 run pairs (pre-registered rule) | SciCode | 1 | 1 | 5 / 65 | 7.7 pp | [3.3 pp, 16.8 pp] |
| all 18 run pairs (pre-registered rule) | SWE-bench Verified Mini | 4 | 2 | 36 / 199 | 18.1 pp | [13.4 pp, 24.0 pp] |
| all 18 run pairs (pre-registered rule) | USACO | 1 | 1 | 30 / 307 | 9.8 pp | [6.9 pp, 13.6 pp] |
| all 18 run pairs (pre-registered rule) | pooled | 18 | 16 | 192 / 1327 | 14.5 pp | [12.7 pp, 16.5 pp] |
| excluding the 3 config-change and 1 ambiguous pairs | AssistantBench | 2 | 2 | 5 / 66 | 7.6 pp | [3.3 pp, 16.5 pp] |
| excluding the 3 config-change and 1 ambiguous pairs | CORE-Bench Hard | 7 | 7 | 42 / 315 | 13.3 pp | [10.0 pp, 17.5 pp] |
| excluding the 3 config-change and 1 ambiguous pairs | GAIA | 1 | 1 | 30 / 165 | 18.2 pp | [13.0 pp, 24.8 pp] |
| excluding the 3 config-change and 1 ambiguous pairs | SWE-bench Verified Mini | 4 | 2 | 36 / 199 | 18.1 pp | [13.4 pp, 24.0 pp] |
| excluding the 3 config-change and 1 ambiguous pairs | pooled | 14 | 12 | 113 / 745 | 15.2 pp | [12.8 pp, 17.9 pp] |
| clean-by-id pairs only (ids differ only by timestamp) | CORE-Bench Hard | 1 | 1 | 8 / 45 | 17.8 pp | [9.3 pp, 31.3 pp] |
| clean-by-id pairs only (ids differ only by timestamp) | GAIA | 1 | 1 | 30 / 165 | 18.2 pp | [13.0 pp, 24.8 pp] |
| clean-by-id pairs only (ids differ only by timestamp) | SWE-bench Verified Mini | 4 | 2 | 36 / 199 | 18.1 pp | [13.4 pp, 24.0 pp] |
| clean-by-id pairs only (ids differ only by timestamp) | pooled | 6 | 4 | 74 / 409 | 18.1 pp | [14.7 pp, 22.1 pp] |


## Primary (earliest run per replicated cell)

### Q1 adjacent-pair separability

| benchmark | n_i | K | adjacent pairs | uncorrected p ≤ 0.05 | BH adjacent (primary) | BH all pairs | Tango 95% excludes 0 | all pairs separable (BH) | median d* top half | twin pairs (separable) | floor 6/n / max adjacent gap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 33 | 30 | 29 | 0 | 0 | 0 | 0 | 0 / 435 | beyond table (15 of 15 censored) | 10 (0 sep.) | 18.2 pp / 3.0 pp |
| CORE-Bench Hard | 45 | 56 | 55 | 1 | 0 | 0 | 1 | 521 / 1540 | 24.0 (0 of 28 censored) | 4 (0 sep.) | 13.3 pp / 15.6 pp |
| GAIA | 165 | 34 | 33 | 0 | 0 | 0 | 0 | 373 / 561 | 7.0 (0 of 17 censored) | 4 (0 sep.) | 3.6 pp / 9.7 pp |
| Online-Mind2Web | 300 | 23 | 22 | 0 | 0 | 0 | 0 | 119 / 253 | 8.0 (0 of 11 censored) | 3 (0 sep.) | 2.0 pp / 5.3 pp |
| SciCode | 65 | 37 | 36 | 0 | 0 | 0 | 0 | 0 / 666 | beyond table (18 of 18 censored) | 12 (0 sep.) | 9.2 pp / 1.5 pp |
| ScienceAgentBench | 102 | 25 | 24 | 0 | 0 | 0 | 1 | 92 / 300 | 13.5 (0 of 12 censored) | 2 (0 sep.) | 5.9 pp / 5.9 pp |
| SWE-bench Verified Mini | 50 | 26 | 25 | 0 | 0 | 0 | 0 | 211 / 325 | 5.0 (0 of 13 censored) | 1 (0 sep.) | 12.0 pp / 10.0 pp |
| tau-bench Airline | 50 | 42 | 41 | 0 | 0 | 0 | 0 | 204 / 861 | 23.0 (0 of 21 censored) | 3 (0 sep.) | 12.0 pp / 6.0 pp |
| USACO | 307 | 14 | 13 | 4 | 3 | 3 | 4 | 71 / 91 | 2.0 (0 of 7 censored) | 0 (0 sep.) | 2.0 pp / 11.7 pp |


Pooled: 3 of 278 adjacent pairs clear BH over adjacent pairs (1.1%); 5 clear uncorrected p ≤ 0.05 (1.8%); 3 clear BH over all pairs. **Pre-registered outcome: Q1-A.**


Excluding USACO: 0 of 265 adjacent pairs clear BH-adjacent and 1 clear uncorrected p ≤ 0.05. AssistantBench: floor 6/n = 18.2 pp against a maximum adjacent gap of 3.0 pp (partial-credit metric thresholded by the paper, S1-6). SciCode: floor 6/n = 9.2 pp against a maximum adjacent gap of 1.5 pp (low base rate, not a thresholding artefact). Twin pairs (same model stem at two efforts or two scaffolds, distinct systems in the paper's definition): 39 of 278 adjacent pairs; 0 of them separate uncorrected, 0 under BH-adjacent.


Separable adjacent pairs with a rough execution-noise standard error on Δ, sqrt(2 r (1 − r) / n_shared) with r the rerun flip rate (descriptive; the pair is not gated on it):

| benchmark | ranks | upper | lower | n_shared | |net| | |Δ| on shared | p | q adjacent | q all pairs | exec-noise SE on Δ | rerun flip rate used (source, systems) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CORE-Bench Hard | 1–2 | claude_opus_4_5default__claude_code | claude_sonnet_4_5_20250929default__claude_code | 45 | 7 | 15.56 pp | 0.0391 | 1.0000 | 0.0920 | 7.70 pp | 15.8 pp (corebench_hard, 8 systems) |
| USACO | 1–2 | gpt_5_2025_08_07default__usaco_episodic_semantic | o4_mini_2025_04_16high__usaco_episodic_semantic | 307 | 36 | 11.73 pp | 0.0000 | 0.0001 | 0.0000 | 2.40 pp | 9.8 pp (usaco, 1 system) |
| USACO | 2–3 | o4_mini_2025_04_16high__usaco_episodic_semantic | o3_mini_2025_01_31high__usaco_episodic_semantic | 307 | 25 | 8.14 pp | 0.0006 | 0.0040 | 0.0009 | 2.40 pp | 9.8 pp (usaco, 1 system) |
| USACO | 6–7 | gpt_4_1_2025_04_14default__usaco_episodic_semantic | deepseek_v3default__usaco_episodic_semantic | 307 | 18 | 5.86 pp | 0.0096 | 0.0414 | 0.0126 | 2.40 pp | 9.8 pp (usaco, 1 system) |
| USACO | 9–10 | o3_mini_2025_01_31low__usaco_episodic_semantic | o4_mini_2025_04_16low__usaco_episodic_semantic | 307 | 13 | 4.23 pp | 0.0410 | 0.1331 | 0.0518 | 2.40 pp | 9.8 pp (usaco, 1 system) |


### Q2 detection limits against observed adjacent gaps

| benchmark | n_i | adjacent ψ min / median / max | paired MDE at median ψ | paired MDE over observed ψ range | paired MDE, n_d fixed at round(ψ n) | floor 6/n | unpaired MDE at p = 0.50 | unpaired MDE at median system rate | unpaired MDE over observed rates | adjacent gap min / median / max | gaps < paired MDE | gaps < floor | gaps < unpaired MDE (0.50) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 33 | 0.000 / 0.061 / 0.152 | n/a | n/a to n/a | n/a | 18.2 pp | 32.1 pp | 24.3 pp (p = 0.030) | 22.7 pp to 30.1 pp | 0.0000 / 0.0000 / 0.0303 | n/a / 29 | 29 / 29 | 29 / 29 |
| CORE-Bench Hard | 45 | 0.067 / 0.222 / 0.444 | 19.5 pp | n/a to 28.2 pp | 18.5 pp | 13.3 pp | 28.0 pp | 28.5 pp (p = 0.256) | 19.3 pp to 29.1 pp | 0.0000 / 0.0000 / 0.1556 | 55.0 / 55 | 54 / 55 | 55 / 55 |
| GAIA | 165 | 0.170 / 0.321 / 0.485 | 12.7 pp | 9.3 pp to 15.6 pp | 13.1 pp | 3.6 pp | 15.2 pp | 15.3 pp (p = 0.474) | 12.1 pp to 15.3 pp | 0.0000 / 0.0121 / 0.0970 | 33.0 / 33 | 28 / 33 | 33 / 33 |
| Online-Mind2Web | 300 | 0.143 / 0.260 / 0.353 | 8.5 pp | 6.3 pp to 9.9 pp | 8.7 pp | 2.0 pp | 11.3 pp | 11.1 pp (p = 0.320) | 9.6 pp to 11.4 pp | 0.0000 / 0.0067 / 0.0533 | 22.0 / 22 | 20 / 22 | 22 / 22 |
| SciCode | 65 | 0.000 / 0.031 / 0.094 | n/a | n/a to n/a | n/a | 9.2 pp | 23.7 pp | 15.0 pp (p = 0.031) | 12.4 pp to 19.0 pp | 0.0000 / 0.0000 / 0.0154 | n/a / 36 | 36 / 36 | 36 / 36 |
| ScienceAgentBench | 102 | 0.078 / 0.221 / 0.304 | 13.4 pp | 7.7 pp to 15.8 pp | 13.7 pp | 5.9 pp | 19.1 pp | 18.3 pp (p = 0.235) | 8.8 pp to 19.3 pp | 0.0000 / 0.0098 / 0.0588 | 24.0 / 24 | 23 / 24 | 24 / 24 |
| SWE-bench Verified Mini | 50 | 0.000 / 0.200 / 0.340 | 17.6 pp | n/a to 23.3 pp | 16.7 pp | 12.0 pp | 26.7 pp | 27.0 pp (p = 0.255) | 15.7 pp to 27.7 pp | 0.0000 / 0.0204 / 0.1000 | 25.0 / 25 | 25 / 25 | 25 / 25 |
| tau-bench Airline | 50 | 0.160 / 0.320 / 0.520 | 22.6 pp | 15.7 pp to 29.3 pp | 22.6 pp | 12.0 pp | 26.7 pp | 27.4 pp (p = 0.440) | 22.7 pp to 27.7 pp | 0.0000 / 0.0090 / 0.0600 | 41.0 / 41 | 41 / 41 | 41 / 41 |
| USACO | 307 | 0.114 / 0.192 / 0.293 | 7.2 pp | 5.6 pp to 8.9 pp | 7.2 pp | 2.0 pp | 11.2 pp | 11.2 pp (p = 0.387) | 9.8 pp to 11.3 pp | 0.0033 / 0.0195 / 0.1173 | 11.0 / 13 | 6 / 13 | 12 / 13 |


### Q3a within-model scaffold swaps

| benchmark | swaps | (a) BH unchanged | (b) flip LB > 0.10 | (a)+(b) | (a)+(b)+(c) | rerun flip-rate Wilson UB used by (c) | (a)+(b)+(c), baseline excl. config-change pairs | (a)+(b)+(c), clean-id baseline | flip rate min / median / max | |Δ| ≤ 5 pp and flip ≥ 15% (§3 descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 12 | 12 | 0 | 0 | 0 (0 on pooled) | 16.5 pp (own) | 0 (UB 16.5 pp) | 0 (UB 22.1 pp) | 0.0 pp / 6.1 pp / 12.1 pp | 0 |
| CORE-Bench Hard | 23 | 23 | 15 | 15 | 4 (0 on pooled) | 20.0 pp (own) | 8 (UB 17.5 pp) | 0 (UB 31.3 pp) | 11.1 pp / 22.2 pp / 37.8 pp | 6 |
| GAIA | 13 | 6 | 13 | 6 | 3 (0 on pooled) | 22.4 pp (own) | 2 (UB 24.8 pp) | 2 (UB 24.8 pp) | 21.2 pp / 33.9 pp / 48.5 pp | 3 |
| Online-Mind2Web | 10 | 4 | 10 | 4 | 4 (4 on pooled) | 16.5 pp (pooled) | 4 (UB 17.9 pp) | 3 (UB 22.1 pp) | 22.3 pp / 31.0 pp / 35.0 pp | 3 |
| SciCode | 30 | 30 | 0 | 0 | 0 (0 on pooled) | 16.8 pp (own) | 0 (UB 17.9 pp) | 0 (UB 22.1 pp) | 0.0 pp / 3.9 pp / 7.9 pp | 0 |
| ScienceAgentBench | 6 | 2 | 6 | 2 | 0 (0 on pooled) | 16.5 pp (pooled) | 0 (UB 17.9 pp) | 0 (UB 22.1 pp) | 16.7 pp / 22.5 pp / 28.4 pp | 0 |
| SWE-bench Verified Mini | 2 | 1 | 2 | 1 | 0 (0 on pooled) | 24.0 pp (own) | 0 (UB 24.0 pp) | 0 (UB 24.0 pp) | 22.0 pp / 32.0 pp / 42.0 pp | 0 |
| tau-bench Airline | 25 | 14 | 25 | 14 | 11 (11 on pooled) | 16.5 pp (pooled) | 11 (UB 17.9 pp) | 8 (UB 22.1 pp) | 24.0 pp / 40.0 pp / 54.0 pp | 5 |
| USACO | 1 | 0 | 1 | 0 | 0 (0 on pooled) | 13.6 pp (own) | 0 (UB 17.9 pp) | 0 (UB 22.1 pp) | 29.3 pp / 29.3 pp / 29.3 pp | 0 |


### Q3b cross-scaffold model-pair verdicts

| benchmark | quartets | Tier 1 sign reversal | ties at 0 | Tier 2 shift (BH all pairs) | sig→unch / unch→sig / opposite | Tier 2 shift (uncorrected) | Tier 3, permutation gate | Tier 3, sign-test gate | both gates | perm BH only / sign BH only / bootstrap only | Tier 3 (perm) or opposite double rejection | perm = sign test at 0.05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 66 | 18 | 29 | 0 | 0 / 0 / 0 | 0 | 0 | 0 | 0 | 0 / 0 / 6 | 0 | 66 / 66 |
| CORE-Bench Hard | 191 | 29 | 20 | 52 | 22 / 30 / 0 | 52 | 0 | 0 | 0 | 0 / 0 / 15 | 0 | 188 / 191 |
| GAIA | 78 | 30 | 3 | 42 | 15 / 17 / 10 | 40 | 47 | 46 | 46 | 47 / 46 / 50 | 47 | 76 / 78 |
| Online-Mind2Web | 45 | 19 | 4 | 28 | 18 / 8 / 2 | 32 | 24 | 24 | 24 | 24 / 24 / 24 | 24 | 45 / 45 |
| SciCode | 135 | 23 | 36 | 0 | 0 / 0 / 0 | 8 | 0 | 0 | 0 | 0 / 0 / 11 | 0 | 135 / 135 |
| ScienceAgentBench | 15 | 3 | 1 | 6 | 6 / 0 / 0 | 7 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 15 / 15 |
| SWE-bench Verified Mini | 1 | 1 | 0 | 1 | 1 / 0 / 0 | 1 | 1 | 1 | 1 | 1 / 1 / 1 | 1 | 1 / 1 |
| tau-bench Airline | 108 | 28 | 11 | 25 | 21 / 4 / 0 | 41 | 0 | 0 | 0 | 0 / 0 / 17 | 0 | 105 / 108 |
| USACO | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 / 0 |

Scaffold contrasts behind every Tier 3 quartet:

| benchmark | scaffold contrast | quartets | Tier 3 (perm) | Tier 3 (sign) |
|---|---|---|---|---|
| GAIA | hal_generalist vs hf_open_deep_research | 78 | 47 | 46 |
| Online-Mind2Web | browser-use vs seeact | 45 | 24 | 24 |
| SWE-bench Verified Mini | hal_generalist vs sweagent | 1 | 1 | 1 |

Quartets on which the two gates disagree:

| benchmark | m1 | m2 | a1 | a2 | n | D > 0 | D < 0 | p perm | q perm | p sign | q sign | bootstrap 95% | passes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GAIA | gpt_5_2025_08_07default | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 163 | 27 | 46 | 0.0268 | 0.0445 | 0.0344 | 0.0559 | [-0.239, -0.018] | perm only |


### Sensitivity S1-2: Q3 with the nine alias groups merged

| benchmark | swaps | (a) BH unchanged | (b) flip LB > 0.10 | (a)+(b) | (a)+(b)+(c) | rerun flip-rate Wilson UB used by (c) | (a)+(b)+(c), baseline excl. config-change pairs | (a)+(b)+(c), clean-id baseline | flip rate min / median / max | |Δ| ≤ 5 pp and flip ≥ 15% (§3 descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 12 | 12 | 0 | 0 | 0 | 16.5 pp (own) | – | – | 0.0 pp / 6.1 pp / 12.1 pp | 0 |
| CORE-Bench Hard | 29 | 25 | 21 | 17 | 4 | 20.0 pp (own) | – | – | 11.1 pp / 26.7 pp / 48.9 pp | 7 |
| GAIA | 14 | 6 | 14 | 6 | 3 | 22.4 pp (own) | – | – | 21.2 pp / 34.5 pp / 48.5 pp | 3 |
| Online-Mind2Web | 10 | 4 | 10 | 4 | 4 | 16.5 pp (pooled) | – | – | 22.3 pp / 31.0 pp / 35.0 pp | 3 |
| SciCode | 30 | 30 | 0 | 0 | 0 | 16.8 pp (own) | – | – | 0.0 pp / 3.9 pp / 7.9 pp | 0 |
| ScienceAgentBench | 6 | 2 | 6 | 2 | 0 | 16.5 pp (pooled) | – | – | 16.7 pp / 22.5 pp / 28.4 pp | 0 |
| SWE-bench Verified Mini | 2 | 1 | 2 | 1 | 0 | 24.0 pp (own) | – | – | 22.0 pp / 32.0 pp / 42.0 pp | 0 |
| tau-bench Airline | 28 | 19 | 28 | 19 | 16 | 16.5 pp (pooled) | – | – | 24.0 pp / 40.0 pp / 54.0 pp | 5 |
| USACO | 1 | 0 | 1 | 0 | 0 | 13.6 pp (own) | – | – | 29.3 pp / 29.3 pp / 29.3 pp | 0 |

| benchmark | quartets | Tier 1 sign reversal | ties at 0 | Tier 2 shift (BH all pairs) | sig→unch / unch→sig / opposite | Tier 2 shift (uncorrected) | Tier 3, permutation gate | Tier 3, sign-test gate | both gates | perm BH only / sign BH only / bootstrap only | Tier 3 (perm) or opposite double rejection | perm = sign test at 0.05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 66 | 18 | 29 | 0 | 0 / 0 / 0 | 0 | 0 | 0 | 0 | 0 / 0 / 6 | 0 | 66 / 66 |
| CORE-Bench Hard | 238 | 46 | 24 | 70 | 29 / 41 / 0 | 73 | 1 | 0 | 0 | 1 / 0 / 28 | 1 | 235 / 238 |
| GAIA | 91 | 41 | 4 | 55 | 19 / 20 / 16 | 53 | 61 | 59 | 59 | 61 / 59 / 63 | 61 | 89 / 91 |
| Online-Mind2Web | 45 | 19 | 4 | 28 | 18 / 8 / 2 | 32 | 24 | 24 | 24 | 24 / 24 / 24 | 24 | 45 / 45 |
| SciCode | 135 | 23 | 36 | 0 | 0 / 0 / 0 | 8 | 0 | 0 | 0 | 0 / 0 / 11 | 0 | 135 / 135 |
| ScienceAgentBench | 15 | 3 | 1 | 6 | 6 / 0 / 0 | 7 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 15 / 15 |
| SWE-bench Verified Mini | 1 | 1 | 0 | 1 | 1 / 0 / 0 | 1 | 1 | 1 | 1 | 1 / 1 / 1 | 1 | 1 / 1 |
| tau-bench Airline | 133 | 36 | 13 | 34 | 30 / 4 / 0 | 53 | 2 | 1 | 1 | 2 / 1 / 23 | 2 | 128 / 133 |
| USACO | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 / 0 |


### Sensitivity D1: ranking by k / n_i instead of k / n_covered

| benchmark | n_i | K | adjacent pairs | uncorrected p ≤ 0.05 | BH adjacent (primary) | BH all pairs | Tango 95% excludes 0 | all pairs separable (BH) | median d* top half | twin pairs (separable) | floor 6/n / max adjacent gap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 33 | 30 | 29 | 0 | 0 | 0 | 0 | 0 / 435 | beyond table (15 of 15 censored) | 10 (0 sep.) | 18.2 pp / 3.0 pp |
| CORE-Bench Hard | 45 | 56 | 55 | 1 | 0 | 0 | 1 | 521 / 1540 | 24.0 (0 of 28 censored) | 4 (0 sep.) | 13.3 pp / 15.6 pp |
| GAIA | 165 | 34 | 33 | 0 | 0 | 0 | 0 | 373 / 561 | 6.0 (0 of 17 censored) | 5 (0 sep.) | 3.6 pp / 9.7 pp |
| Online-Mind2Web | 300 | 23 | 22 | 0 | 0 | 0 | 0 | 119 / 253 | 8.0 (0 of 11 censored) | 3 (0 sep.) | 2.0 pp / 5.3 pp |
| SciCode | 65 | 37 | 36 | 0 | 0 | 0 | 0 | 0 / 666 | beyond table (18 of 18 censored) | 13 (0 sep.) | 9.2 pp / 1.5 pp |
| ScienceAgentBench | 102 | 25 | 24 | 0 | 0 | 0 | 1 | 92 / 300 | 13.5 (0 of 12 censored) | 2 (0 sep.) | 5.9 pp / 5.9 pp |
| SWE-bench Verified Mini | 50 | 26 | 25 | 0 | 0 | 0 | 0 | 211 / 325 | 5.0 (0 of 13 censored) | 2 (0 sep.) | 12.0 pp / 10.0 pp |
| tau-bench Airline | 50 | 42 | 41 | 0 | 0 | 0 | 0 | 204 / 861 | 23.0 (0 of 21 censored) | 3 (0 sep.) | 12.0 pp / 6.0 pp |
| USACO | 307 | 14 | 13 | 4 | 3 | 3 | 4 | 71 / 91 | 2.0 (0 of 7 censored) | 0 (0 sep.) | 2.0 pp / 11.7 pp |

Pooled: 3 of 278 BH adjacent; 5 uncorrected; outcome Q1-A.


## Sensitivity S1-1: latest run per replicated cell

### Q1 adjacent-pair separability

| benchmark | n_i | K | adjacent pairs | uncorrected p ≤ 0.05 | BH adjacent (primary) | BH all pairs | Tango 95% excludes 0 | all pairs separable (BH) | median d* top half | twin pairs (separable) | floor 6/n / max adjacent gap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 33 | 30 | 29 | 0 | 0 | 0 | 0 | 0 / 435 | beyond table (15 of 15 censored) | 9 (0 sep.) | 18.2 pp / 3.0 pp |
| CORE-Bench Hard | 45 | 56 | 55 | 0 | 0 | 0 | 0 | 548 / 1540 | 24.0 (0 of 28 censored) | 3 (0 sep.) | 13.3 pp / 13.3 pp |
| GAIA | 165 | 34 | 33 | 0 | 0 | 0 | 0 | 375 / 561 | 7.0 (0 of 17 censored) | 4 (0 sep.) | 3.6 pp / 9.7 pp |
| Online-Mind2Web | 300 | 23 | 22 | 0 | 0 | 0 | 0 | 119 / 253 | 8.0 (0 of 11 censored) | 3 (0 sep.) | 2.0 pp / 5.3 pp |
| SciCode | 65 | 37 | 36 | 0 | 0 | 0 | 0 | 0 / 666 | beyond table (18 of 18 censored) | 11 (0 sep.) | 9.2 pp / 1.5 pp |
| ScienceAgentBench | 102 | 25 | 24 | 0 | 0 | 0 | 1 | 92 / 300 | 13.5 (0 of 12 censored) | 2 (0 sep.) | 5.9 pp / 5.9 pp |
| SWE-bench Verified Mini | 50 | 26 | 25 | 0 | 0 | 0 | 0 | 208 / 325 | 5.0 (0 of 13 censored) | 1 (0 sep.) | 12.0 pp / 10.0 pp |
| tau-bench Airline | 50 | 42 | 41 | 0 | 0 | 0 | 0 | 204 / 861 | 23.0 (0 of 21 censored) | 3 (0 sep.) | 12.0 pp / 6.0 pp |
| USACO | 307 | 14 | 13 | 4 | 1 | 3 | 4 | 72 / 91 | 2.0 (0 of 7 censored) | 0 (0 sep.) | 2.0 pp / 11.7 pp |


Pooled: 1 of 278 adjacent pairs clear BH over adjacent pairs (0.4%); 4 clear uncorrected p ≤ 0.05 (1.4%); 3 clear BH over all pairs. **Pre-registered outcome: Q1-A.**


Excluding USACO: 0 of 265 adjacent pairs clear BH-adjacent and 0 clear uncorrected p ≤ 0.05. AssistantBench: floor 6/n = 18.2 pp against a maximum adjacent gap of 3.0 pp (partial-credit metric thresholded by the paper, S1-6). SciCode: floor 6/n = 9.2 pp against a maximum adjacent gap of 1.5 pp (low base rate, not a thresholding artefact). Twin pairs (same model stem at two efforts or two scaffolds, distinct systems in the paper's definition): 36 of 278 adjacent pairs; 0 of them separate uncorrected, 0 under BH-adjacent.


Separable adjacent pairs with a rough execution-noise standard error on Δ, sqrt(2 r (1 − r) / n_shared) with r the rerun flip rate (descriptive; the pair is not gated on it):

| benchmark | ranks | upper | lower | n_shared | |net| | |Δ| on shared | p | q adjacent | q all pairs | exec-noise SE on Δ | rerun flip rate used (source, systems) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| USACO | 1–2 | gpt_5_2025_08_07default__usaco_episodic_semantic | o4_mini_2025_04_16high__usaco_episodic_semantic | 307 | 36 | 11.73 pp | 0.0000 | 0.0001 | 0.0000 | 2.40 pp | 9.8 pp (usaco, 1 system) |
| USACO | 2–3 | o4_mini_2025_04_16high__usaco_episodic_semantic | claude_opus_4_1default__usaco_episodic_semantic | 307 | 20 | 6.51 pp | 0.0225 | 0.0973 | 0.0284 | 2.40 pp | 9.8 pp (usaco, 1 system) |
| USACO | 6–7 | gpt_4_1_2025_04_14default__usaco_episodic_semantic | deepseek_v3default__usaco_episodic_semantic | 307 | 18 | 5.86 pp | 0.0096 | 0.0621 | 0.0126 | 2.40 pp | 9.8 pp (usaco, 1 system) |
| USACO | 9–10 | o3_mini_2025_01_31low__usaco_episodic_semantic | o4_mini_2025_04_16low__usaco_episodic_semantic | 307 | 13 | 4.23 pp | 0.0410 | 0.1331 | 0.0511 | 2.40 pp | 9.8 pp (usaco, 1 system) |


### Q2 detection limits against observed adjacent gaps

| benchmark | n_i | adjacent ψ min / median / max | paired MDE at median ψ | paired MDE over observed ψ range | paired MDE, n_d fixed at round(ψ n) | floor 6/n | unpaired MDE at p = 0.50 | unpaired MDE at median system rate | unpaired MDE over observed rates | adjacent gap min / median / max | gaps < paired MDE | gaps < floor | gaps < unpaired MDE (0.50) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 33 | 0.000 / 0.061 / 0.152 | n/a | n/a to n/a | n/a | 18.2 pp | 32.1 pp | 24.3 pp (p = 0.030) | 22.7 pp to 31.3 pp | 0.0000 / 0.0000 / 0.0303 | n/a / 29 | 29 / 29 | 29 / 29 |
| CORE-Bench Hard | 45 | 0.044 / 0.222 / 0.444 | 19.5 pp | n/a to 28.2 pp | 18.5 pp | 13.3 pp | 28.0 pp | 28.7 pp (p = 0.267) | 18.6 pp to 29.1 pp | 0.0000 / 0.0000 / 0.1333 | 55.0 / 55 | 55 / 55 | 55 / 55 |
| GAIA | 165 | 0.158 / 0.321 / 0.485 | 12.7 pp | 8.9 pp to 15.6 pp | 13.1 pp | 3.6 pp | 15.2 pp | 15.3 pp (p = 0.474) | 12.1 pp to 15.3 pp | 0.0000 / 0.0121 / 0.0970 | 33.0 / 33 | 29 / 33 | 33 / 33 |
| Online-Mind2Web | 300 | 0.143 / 0.260 / 0.353 | 8.5 pp | 6.3 pp to 9.9 pp | 8.7 pp | 2.0 pp | 11.3 pp | 11.1 pp (p = 0.320) | 9.6 pp to 11.4 pp | 0.0000 / 0.0067 / 0.0533 | 22.0 / 22 | 20 / 22 | 22 / 22 |
| SciCode | 65 | 0.000 / 0.031 / 0.094 | n/a | n/a to n/a | n/a | 9.2 pp | 23.7 pp | 15.0 pp (p = 0.031) | 12.4 pp to 19.0 pp | 0.0000 / 0.0000 / 0.0154 | n/a / 36 | 36 / 36 | 36 / 36 |
| ScienceAgentBench | 102 | 0.078 / 0.221 / 0.304 | 13.4 pp | 7.7 pp to 15.8 pp | 13.7 pp | 5.9 pp | 19.1 pp | 18.3 pp (p = 0.235) | 8.8 pp to 19.3 pp | 0.0000 / 0.0098 / 0.0588 | 24.0 / 24 | 23 / 24 | 24 / 24 |
| SWE-bench Verified Mini | 50 | 0.000 / 0.180 / 0.340 | 16.6 pp | n/a to 23.3 pp | 14.7 pp | 12.0 pp | 26.7 pp | 27.0 pp (p = 0.255) | 15.7 pp to 27.7 pp | 0.0000 / 0.0204 / 0.1000 | 25.0 / 25 | 25 / 25 | 25 / 25 |
| tau-bench Airline | 50 | 0.160 / 0.320 / 0.520 | 22.6 pp | 15.7 pp to 29.3 pp | 22.6 pp | 12.0 pp | 26.7 pp | 27.4 pp (p = 0.440) | 22.7 pp to 27.7 pp | 0.0000 / 0.0090 / 0.0600 | 41.0 / 41 | 41 / 41 | 41 / 41 |
| USACO | 307 | 0.114 / 0.202 / 0.293 | 7.4 pp | 5.6 pp to 8.9 pp | 7.5 pp | 2.0 pp | 11.2 pp | 11.2 pp (p = 0.387) | 9.8 pp to 11.3 pp | 0.0033 / 0.0228 / 0.1173 | 12.0 / 13 | 6 / 13 | 12 / 13 |


### Q3a within-model scaffold swaps

| benchmark | swaps | (a) BH unchanged | (b) flip LB > 0.10 | (a)+(b) | (a)+(b)+(c) | rerun flip-rate Wilson UB used by (c) | (a)+(b)+(c), baseline excl. config-change pairs | (a)+(b)+(c), clean-id baseline | flip rate min / median / max | |Δ| ≤ 5 pp and flip ≥ 15% (§3 descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 12 | 12 | 0 | 0 | 0 (0 on pooled) | 16.5 pp (own) | 0 (UB 16.5 pp) | 0 (UB 22.1 pp) | 0.0 pp / 6.1 pp / 15.2 pp | 0 |
| CORE-Bench Hard | 23 | 22 | 17 | 16 | 3 (0 on pooled) | 20.0 pp (own) | 7 (UB 17.5 pp) | 0 (UB 31.3 pp) | 6.7 pp / 22.2 pp / 46.7 pp | 5 |
| GAIA | 13 | 6 | 13 | 6 | 3 (0 on pooled) | 22.4 pp (own) | 2 (UB 24.8 pp) | 2 (UB 24.8 pp) | 21.2 pp / 33.9 pp / 47.3 pp | 3 |
| Online-Mind2Web | 10 | 4 | 10 | 4 | 4 (4 on pooled) | 16.5 pp (pooled) | 4 (UB 17.9 pp) | 3 (UB 22.1 pp) | 22.3 pp / 31.0 pp / 35.0 pp | 3 |
| SciCode | 30 | 30 | 0 | 0 | 0 (0 on pooled) | 16.8 pp (own) | 0 (UB 17.9 pp) | 0 (UB 22.1 pp) | 0.0 pp / 3.9 pp / 7.9 pp | 0 |
| ScienceAgentBench | 6 | 2 | 6 | 2 | 0 (0 on pooled) | 16.5 pp (pooled) | 0 (UB 17.9 pp) | 0 (UB 22.1 pp) | 16.7 pp / 22.5 pp / 28.4 pp | 0 |
| SWE-bench Verified Mini | 2 | 0 | 2 | 0 | 0 (0 on pooled) | 24.0 pp (own) | 0 (UB 24.0 pp) | 0 (UB 24.0 pp) | 24.0 pp / 29.0 pp / 34.0 pp | 0 |
| tau-bench Airline | 25 | 14 | 25 | 14 | 11 (11 on pooled) | 16.5 pp (pooled) | 11 (UB 17.9 pp) | 8 (UB 22.1 pp) | 24.0 pp / 40.0 pp / 54.0 pp | 5 |
| USACO | 1 | 0 | 1 | 0 | 0 (0 on pooled) | 13.6 pp (own) | 0 (UB 17.9 pp) | 0 (UB 22.1 pp) | 29.3 pp / 29.3 pp / 29.3 pp | 0 |


### Q3b cross-scaffold model-pair verdicts

| benchmark | quartets | Tier 1 sign reversal | ties at 0 | Tier 2 shift (BH all pairs) | sig→unch / unch→sig / opposite | Tier 2 shift (uncorrected) | Tier 3, permutation gate | Tier 3, sign-test gate | both gates | perm BH only / sign BH only / bootstrap only | Tier 3 (perm) or opposite double rejection | perm = sign test at 0.05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 66 | 21 | 27 | 0 | 0 / 0 / 0 | 0 | 0 | 0 | 0 | 0 / 0 / 13 | 0 | 66 / 66 |
| CORE-Bench Hard | 191 | 27 | 19 | 54 | 32 / 22 / 0 | 53 | 7 | 8 | 7 | 7 / 8 / 29 | 7 | 188 / 191 |
| GAIA | 78 | 31 | 2 | 45 | 16 / 19 / 10 | 44 | 47 | 46 | 46 | 47 / 46 / 50 | 47 | 76 / 78 |
| Online-Mind2Web | 45 | 19 | 4 | 28 | 18 / 8 / 2 | 32 | 24 | 24 | 24 | 24 / 24 / 24 | 24 | 45 / 45 |
| SciCode | 135 | 23 | 36 | 0 | 0 / 0 / 0 | 8 | 0 | 0 | 0 | 0 / 0 / 11 | 0 | 135 / 135 |
| ScienceAgentBench | 15 | 3 | 1 | 6 | 6 / 0 / 0 | 7 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 15 / 15 |
| SWE-bench Verified Mini | 1 | 0 | 1 | 1 | 1 / 0 / 0 | 1 | 0 | 0 | 0 | 0 / 0 / 1 | 0 | 1 / 1 |
| tau-bench Airline | 108 | 28 | 11 | 25 | 21 / 4 / 0 | 41 | 0 | 0 | 0 | 0 / 0 / 17 | 0 | 105 / 108 |
| USACO | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 / 0 |

Scaffold contrasts behind every Tier 3 quartet:

| benchmark | scaffold contrast | quartets | Tier 3 (perm) | Tier 3 (sign) |
|---|---|---|---|---|
| CORE-Bench Hard | coreagent vs hal_generalist | 190 | 7 | 8 |
| GAIA | hal_generalist vs hf_open_deep_research | 78 | 47 | 46 |
| Online-Mind2Web | browser-use vs seeact | 45 | 24 | 24 |

Quartets on which the two gates disagree:

| benchmark | m1 | m2 | a1 | a2 | n | D > 0 | D < 0 | p perm | q perm | p sign | q sign | bootstrap 95% | passes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CORE-Bench Hard | claude_3_7_sonnet_20250219low | claude_opus_4_5_20251101default | coreagent | hal_generalist | 45 | 2 | 18 | 0.0026 | 0.0621 | 0.0004 | 0.0155 | [-0.534, -0.156] | sign only |
| GAIA | gpt_5_2025_08_07default | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 163 | 27 | 46 | 0.0268 | 0.0445 | 0.0344 | 0.0559 | [-0.239, -0.018] | perm only |


## Harbor Index, pooled 82-task panel (S1-3)

### Q1 adjacent-pair separability

| benchmark | n_i | K | adjacent pairs | uncorrected p ≤ 0.05 | BH adjacent (primary) | BH all pairs | Tango 95% excludes 0 | all pairs separable (BH) | median d* top half | twin pairs (separable) | floor 6/n / max adjacent gap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Harbor Index (pooled 82-task panel) | 82 | 18 | 17 | 0 | 0 | 0 | 0 | 35 / 153 | 13.0 (4 of 9 censored) | 4 (0 sep.) | 7.3 pp / 4.9 pp |


Pooled: 0 of 17 adjacent pairs clear BH over adjacent pairs (0.0%); 0 clear uncorrected p ≤ 0.05 (0.0%); 0 clear BH over all pairs. **Pre-registered outcome: Q1-A.**


Excluding USACO: 0 of 17 adjacent pairs clear BH-adjacent and 0 clear uncorrected p ≤ 0.05. Twin pairs (same model stem at two efforts or two scaffolds, distinct systems in the paper's definition): 4 of 17 adjacent pairs; 0 of them separate uncorrected, 0 under BH-adjacent.


Separable adjacent pairs with a rough execution-noise standard error on Δ, sqrt(2 r (1 − r) / n_shared) with r the rerun flip rate (descriptive; the pair is not gated on it):

| benchmark | ranks | upper | lower | n_shared | |net| | |Δ| on shared | p | q adjacent | q all pairs | exec-noise SE on Δ | rerun flip rate used (source, systems) |
|---|---|---|---|---|---|---|---|---|---|---|---|


### Q2 detection limits against observed adjacent gaps

| benchmark | n_i | adjacent ψ min / median / max | paired MDE at median ψ | paired MDE over observed ψ range | paired MDE, n_d fixed at round(ψ n) | floor 6/n | unpaired MDE at p = 0.50 | unpaired MDE at median system rate | unpaired MDE over observed rates | adjacent gap min / median / max | gaps < paired MDE | gaps < floor | gaps < unpaired MDE (0.50) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Harbor Index (pooled 82-task panel) | 82 | 0.073 / 0.159 / 0.305 | 12.4 pp | n/a to 17.6 pp | 12.0 pp | 7.3 pp | 21.2 pp | 16.2 pp (p = 0.085) | 13.2 pp to 21.2 pp | 0.0000 / 0.0122 / 0.0488 | 17 / 17 | 17 / 17 | 17 / 17 |


### Q3a within-model scaffold swaps

| benchmark | swaps | (a) BH unchanged | (b) flip LB > 0.10 | (a)+(b) | (a)+(b)+(c) | rerun flip-rate Wilson UB used by (c) | (a)+(b)+(c), baseline excl. config-change pairs | (a)+(b)+(c), clean-id baseline | flip rate min / median / max | |Δ| ≤ 5 pp and flip ≥ 15% (§3 descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|
| Harbor Index (pooled 82-task panel) | 9 | 9 | 4 | 4 | 0 (0 on pooled) | 16.5 pp (pooled) | 0 (UB 17.9 pp) | 0 (UB 22.1 pp) | 7.3 pp / 14.6 pp / 24.4 pp | 3 |


### Q3b cross-scaffold model-pair verdicts

| benchmark | quartets | Tier 1 sign reversal | ties at 0 | Tier 2 shift (BH all pairs) | sig→unch / unch→sig / opposite | Tier 2 shift (uncorrected) | Tier 3, permutation gate | Tier 3, sign-test gate | both gates | perm BH only / sign BH only / bootstrap only | Tier 3 (perm) or opposite double rejection | perm = sign test at 0.05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Harbor Index (pooled 82-task panel) | 21 | 3 | 4 | 1 | 0 / 1 / 0 | 2 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 21 / 21 |

Scaffold contrasts behind every Tier 3 quartet:

| benchmark | scaffold contrast | quartets | Tier 3 (perm) | Tier 3 (sign) |
|---|---|---|---|---|

The two gates agree on every quartet.


## Harbor 13-grouping table (descriptive, S1-3)


| grouping | tasks | n11 | n10 | n01 | n00 | flips / (9 swaps × tasks) |
|---|---|---|---|---|---|---|
| algotune | 5 | 0 | 2 | 4 | 39 | 6 / 45 |
| arcagi2 | 5 | 1 | 3 | 1 | 40 | 4 / 45 |
| bixbench | 5 | 2 | 1 | 6 | 36 | 7 / 45 |
| featurebench | 4 | 1 | 4 | 1 | 30 | 5 / 36 |
| gaia | 3 | 1 | 4 | 0 | 22 | 4 / 27 |
| gaia2 | 5 | 7 | 3 | 4 | 31 | 7 / 45 |
| gso | 7 | 0 | 4 | 2 | 57 | 6 / 63 |
| hle | 8 | 4 | 5 | 1 | 62 | 6 / 72 |
| labbench | 4 | 1 | 7 | 2 | 26 | 9 / 36 |
| scicode | 3 | 0 | 1 | 0 | 26 | 1 / 27 |
| swebenchpro | 4 | 3 | 1 | 3 | 29 | 4 / 36 |
| swebenchverified | 5 | 0 | 3 | 3 | 39 | 6 / 45 |
| tb | 3 | 3 | 3 | 4 | 17 | 7 / 27 |


## Every within-model scaffold swap (primary), full 2×2

| benchmark | model | scaffold a | scaffold b | n_shared | n11 | n10 | n01 | n00 | flip rate [Wilson 95%] | Δ = b − a [Tango 95%] | p | q (BH over swaps) | verdict | rules met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | claude_3_7_sonnet_20250219default | browser-use | hal_generalist | 33 | 0 | 1 | 0 | 32 | 3.0 pp [0.5 pp, 15.3 pp] | -3.0 pp [-15.3 pp, 7.7 pp] | 1.0000 | 1.0000 | unchanged | a |
| AssistantBench | claude_3_7_sonnet_20250219high | browser-use | hal_generalist | 33 | 0 | 0 | 1 | 32 | 3.0 pp [0.5 pp, 15.3 pp] | 3.0 pp [-7.7 pp, 15.3 pp] | 1.0000 | 1.0000 | unchanged | a |
| AssistantBench | claude_3_7_sonnet_20250219low | browser-use | hal_generalist | 33 | 1 | 2 | 0 | 30 | 6.1 pp [1.7 pp, 19.6 pp] | -6.1 pp [-19.6 pp, 5.0 pp] | 0.5000 | 1.0000 | unchanged | a |
| AssistantBench | claude_opus_4_1default | browser-use | hal_generalist | 33 | 0 | 1 | 2 | 30 | 9.1 pp [3.1 pp, 23.6 pp] | 3.0 pp [-10.4 pp, 17.2 pp] | 1.0000 | 1.0000 | unchanged | a |
| AssistantBench | claude_opus_4_1high | browser-use | hal_generalist | 33 | 0 | 0 | 2 | 31 | 6.1 pp [1.7 pp, 19.6 pp] | 6.1 pp [-5.0 pp, 19.6 pp] | 0.5000 | 1.0000 | unchanged | a |
| AssistantBench | deepseek_r1default | browser-use | hal_generalist | 33 | 0 | 0 | 0 | 33 | 0.0 pp [0.0 pp, 10.4 pp] | 0.0 pp [-10.4 pp, 10.4 pp] | 1.0000 | 1.0000 | unchanged | a |
| AssistantBench | deepseek_v3default | browser-use | hal_generalist | 33 | 0 | 0 | 4 | 29 | 12.1 pp [4.8 pp, 27.3 pp] | 12.1 pp [0.4 pp, 27.3 pp] | 0.1250 | 1.0000 | unchanged | a |
| AssistantBench | gemini_2_0_flashdefault | browser-use | hal_generalist | 33 | 0 | 0 | 1 | 32 | 3.0 pp [0.5 pp, 15.3 pp] | 3.0 pp [-7.7 pp, 15.3 pp] | 1.0000 | 1.0000 | unchanged | a |
| AssistantBench | gpt_4_1_2025_04_14default | browser-use | hal_generalist | 33 | 1 | 1 | 2 | 29 | 9.1 pp [3.1 pp, 23.6 pp] | 3.0 pp [-10.4 pp, 17.2 pp] | 1.0000 | 1.0000 | unchanged | a |
| AssistantBench | o4_mini_2025_04_16default | browser-use | hal_generalist | 33 | 0 | 2 | 1 | 30 | 9.1 pp [3.1 pp, 23.6 pp] | -3.0 pp [-17.2 pp, 10.4 pp] | 1.0000 | 1.0000 | unchanged | a |
| AssistantBench | o4_mini_2025_04_16high | browser-use | hal_generalist | 33 | 1 | 1 | 1 | 30 | 6.1 pp [1.7 pp, 19.6 pp] | 0.0 pp [-12.9 pp, 12.9 pp] | 1.0000 | 1.0000 | unchanged | a |
| AssistantBench | o4_mini_2025_04_16low | browser-use | hal_generalist | 33 | 1 | 1 | 0 | 31 | 3.0 pp [0.5 pp, 15.3 pp] | -3.0 pp [-15.3 pp, 7.7 pp] | 1.0000 | 1.0000 | unchanged | a |
| CORE-Bench Hard | claude_3_7_sonnet_20250219default | coreagent | hal_generalist | 45 | 2 | 14 | 2 | 27 | 35.6 pp [23.2 pp, 50.2 pp] | -26.7 pp [-42.5 pp, -10.5 pp] | 0.0042 | 0.0962 | unchanged | abc |
| CORE-Bench Hard | claude_3_7_sonnet_20250219high | coreagent | hal_generalist | 45 | 8 | 3 | 6 | 28 | 20.0 pp [10.9 pp, 33.8 pp] | 6.7 pp [-7.3 pp, 21.1 pp] | 0.5078 | 0.8343 | unchanged | ab |
| CORE-Bench Hard | claude_3_7_sonnet_20250219low | coreagent | hal_generalist | 45 | 9 | 6 | 3 | 27 | 20.0 pp [10.9 pp, 33.8 pp] | -6.7 pp [-21.1 pp, 7.3 pp] | 0.5078 | 0.8343 | unchanged | ab |
| CORE-Bench Hard | claude_opus_4_1default | claude_code | coreagent | 45 | 16 | 3 | 7 | 19 | 22.2 pp [12.5 pp, 36.3 pp] | 8.9 pp [-5.5 pp, 23.8 pp] | 0.3438 | 0.7906 | unchanged | ab |
| CORE-Bench Hard | claude_opus_4_1default | claude_code | hal_generalist | 45 | 11 | 8 | 5 | 21 | 28.9 pp [17.7 pp, 43.4 pp] | -6.7 pp [-23.0 pp, 9.7 pp] | 0.5811 | 0.8910 | unchanged | ab |
| CORE-Bench Hard | claude_opus_4_1default | coreagent | hal_generalist | 45 | 13 | 10 | 3 | 19 | 28.9 pp [17.7 pp, 43.4 pp] | -15.6 pp [-31.4 pp, 0.2 pp] | 0.0923 | 0.4245 | unchanged | ab |
| CORE-Bench Hard | claude_opus_4_1high | coreagent | hal_generalist | 45 | 9 | 10 | 6 | 20 | 35.6 pp [23.2 pp, 50.2 pp] | -8.9 pp [-26.4 pp, 9.0 pp] | 0.4545 | 0.8343 | unchanged | abc |
| CORE-Bench Hard | claude_opus_4_5_20251101default | coreagent | hal_generalist | 45 | 11 | 8 | 4 | 22 | 26.7 pp [16.0 pp, 41.0 pp] | -8.9 pp [-24.7 pp, 6.8 pp] | 0.3877 | 0.8106 | unchanged | ab |
| CORE-Bench Hard | claude_opus_4_5_20251101high | coreagent | hal_generalist | 45 | 8 | 11 | 6 | 20 | 37.8 pp [25.1 pp, 52.4 pp] | -11.1 pp [-28.9 pp, 7.2 pp] | 0.3323 | 0.7906 | unchanged | abc |
| CORE-Bench Hard | claude_sonnet_4_20250514default | claude_code | coreagent | 45 | 10 | 11 | 3 | 21 | 31.1 pp [19.5 pp, 45.7 pp] | -17.8 pp [-33.8 pp, -1.6 pp] | 0.0574 | 0.3299 | unchanged | ab |
| CORE-Bench Hard | claude_sonnet_4_5default | coreagent | hal_generalist | 45 | 9 | 8 | 6 | 22 | 31.1 pp [19.5 pp, 45.7 pp] | -4.4 pp [-21.3 pp, 12.5 pp] | 0.7905 | 1.0000 | unchanged | ab |
| CORE-Bench Hard | claude_sonnet_4_5high | coreagent | hal_generalist | 45 | 9 | 11 | 4 | 21 | 33.3 pp [21.4 pp, 47.9 pp] | -15.6 pp [-32.2 pp, 1.4 pp] | 0.1185 | 0.4541 | unchanged | abc |
| CORE-Bench Hard | deepseek_r1default | coreagent | hal_generalist | 45 | 1 | 3 | 2 | 39 | 11.1 pp [4.8 pp, 23.5 pp] | -2.2 pp [-14.3 pp, 9.5 pp] | 1.0000 | 1.0000 | unchanged | a |
| CORE-Bench Hard | deepseek_v3default | coreagent | hal_generalist | 45 | 3 | 5 | 1 | 36 | 13.3 pp [6.3 pp, 26.2 pp] | -8.9 pp [-21.8 pp, 2.4 pp] | 0.2188 | 0.7188 | unchanged | a |
| CORE-Bench Hard | gemini_2_0_flashdefault | coreagent | hal_generalist | 45 | 1 | 4 | 2 | 38 | 13.3 pp [6.3 pp, 26.2 pp] | -4.4 pp [-17.3 pp, 7.7 pp] | 0.6875 | 0.9883 | unchanged | a |
| CORE-Bench Hard | gemini_2_5_pro_preview_03_25default | coreagent | hal_generalist | 45 | 1 | 9 | 1 | 34 | 22.2 pp [12.5 pp, 36.3 pp] | -17.8 pp [-32.2 pp, -4.9 pp] | 0.0215 | 0.1647 | unchanged | ab |
| CORE-Bench Hard | gemini_3_pro_previewdefault | coreagent | hal_generalist | 45 | 11 | 7 | 5 | 22 | 26.7 pp [16.0 pp, 41.0 pp] | -4.4 pp [-20.4 pp, 11.5 pp] | 0.7744 | 1.0000 | unchanged | ab |
| CORE-Bench Hard | gpt_4_1_2025_04_14default | coreagent | hal_generalist | 45 | 5 | 10 | 1 | 29 | 24.4 pp [14.2 pp, 38.7 pp] | -20.0 pp [-34.6 pp, -6.8 pp] | 0.0117 | 0.1348 | unchanged | ab |
| CORE-Bench Hard | gpt_oss_120bdefault | coreagent | hal_generalist | 45 | 1 | 4 | 3 | 37 | 15.6 pp [7.7 pp, 28.8 pp] | -2.2 pp [-15.5 pp, 10.8 pp] | 1.0000 | 1.0000 | unchanged | a |
| CORE-Bench Hard | gpt_oss_120bhigh | coreagent | hal_generalist | 45 | 1 | 4 | 3 | 37 | 15.6 pp [7.7 pp, 28.8 pp] | -2.2 pp [-15.5 pp, 10.8 pp] | 1.0000 | 1.0000 | unchanged | a |
| CORE-Bench Hard | o3_2025_04_16default | coreagent | hal_generalist | 45 | 5 | 6 | 2 | 32 | 17.8 pp [9.3 pp, 31.3 pp] | -8.9 pp [-22.8 pp, 4.1 pp] | 0.2891 | 0.7906 | unchanged | a |
| CORE-Bench Hard | o4_mini_2025_04_16high | coreagent | hal_generalist | 45 | 8 | 4 | 3 | 30 | 15.6 pp [7.7 pp, 28.8 pp] | -2.2 pp [-15.5 pp, 10.8 pp] | 1.0000 | 1.0000 | unchanged | a |
| CORE-Bench Hard | o4_mini_2025_04_16low | coreagent | hal_generalist | 45 | 4 | 4 | 3 | 34 | 15.6 pp [7.7 pp, 28.8 pp] | -2.2 pp [-15.5 pp, 10.8 pp] | 1.0000 | 1.0000 | unchanged | a |
| GAIA | claude_3_7_sonnet_20250219default | hal_generalist | hf_open_deep_research | 165 | 49 | 44 | 12 | 60 | 33.9 pp [27.2 pp, 41.5 pp] | -19.4 pp [-27.9 pp, -10.9 pp] | 0.0000 | 0.0000 | a_higher | bc |
| GAIA | claude_3_7_sonnet_20250219high | hal_generalist | hf_open_deep_research | 165 | 46 | 60 | 13 | 46 | 44.2 pp [36.9 pp, 51.9 pp] | -28.5 pp [-37.5 pp, -19.1 pp] | 0.0000 | 0.0000 | a_higher | bc |
| GAIA | claude_opus_4_1default | hal_generalist | hf_open_deep_research | 165 | 41 | 65 | 6 | 53 | 43.0 pp [35.7 pp, 50.7 pp] | -35.8 pp [-44.1 pp, -27.3 pp] | 0.0000 | 0.0000 | a_higher | bc |
| GAIA | claude_sonnet_4_5default | hal_generalist | hf_open_deep_research | 165 | 47 | 76 | 4 | 38 | 48.5 pp [41.0 pp, 56.1 pp] | -43.6 pp [-51.8 pp, -35.2 pp] | 0.0000 | 0.0000 | a_higher | bc |
| GAIA | claude_sonnet_4_5high | hal_generalist | hf_open_deep_research | 165 | 45 | 72 | 6 | 42 | 47.3 pp [39.8 pp, 54.9 pp] | -40.0 pp [-48.4 pp, -31.3 pp] | 0.0000 | 0.0000 | a_higher | bc |
| GAIA | deepseek_r1default | hal_generalist | hf_open_deep_research | 165 | 28 | 22 | 13 | 102 | 21.2 pp [15.7 pp, 28.1 pp] | -5.5 pp [-12.7 pp, 1.6 pp] | 0.1755 | 0.2281 | unchanged | ab |
| GAIA | deepseek_v3default | hal_generalist | hf_open_deep_research | 165 | 34 | 26 | 13 | 92 | 23.6 pp [17.8 pp, 30.7 pp] | -7.9 pp [-15.5 pp, -0.5 pp] | 0.0533 | 0.0769 | unchanged | ab |
| GAIA | gemini_2_0_flashdefault | hal_generalist | hf_open_deep_research | 165 | 20 | 34 | 12 | 99 | 27.9 pp [21.6 pp, 35.2 pp] | -13.3 pp [-21.3 pp, -5.5 pp] | 0.0016 | 0.0030 | a_higher | b |
| GAIA | gpt_4_1_2025_04_14default | hal_generalist | hf_open_deep_research | 164 | 58 | 23 | 25 | 58 | 29.3 pp [22.8 pp, 36.6 pp] | 1.2 pp [-7.2 pp, 9.6 pp] | 0.8854 | 0.8957 | unchanged | abc |
| GAIA | gpt_5_2025_08_07default | hal_generalist | hf_open_deep_research | 164 | 78 | 20 | 25 | 41 | 27.4 pp [21.2 pp, 34.7 pp] | 3.0 pp [-5.1 pp, 11.2 pp] | 0.5515 | 0.6518 | unchanged | ab |
| GAIA | o3_mini_2025_01_31high | hal_generalist | hf_open_deep_research | 164 | 26 | 50 | 4 | 84 | 32.9 pp [26.2 pp, 40.4 pp] | -28.0 pp [-35.9 pp, -20.5 pp] | 0.0000 | 0.0000 | a_higher | bc |
| GAIA | o4_mini_2025_04_16high | hal_generalist | hf_open_deep_research | 165 | 62 | 28 | 30 | 45 | 35.2 pp [28.3 pp, 42.7 pp] | 1.2 pp [-7.9 pp, 10.3 pp] | 0.8957 | 0.8957 | unchanged | abc |
| GAIA | o4_mini_2025_04_16low | hal_generalist | hf_open_deep_research | 164 | 56 | 40 | 23 | 45 | 38.4 pp [31.3 pp, 46.0 pp] | -10.4 pp [-19.7 pp, -0.9 pp] | 0.0430 | 0.0698 | unchanged | abc |
| Online-Mind2Web | claude_3_7_sonnet_20250219default | browser-use | seeact | 300 | 50 | 65 | 35 | 150 | 33.3 pp [28.2 pp, 38.8 pp] | -10.0 pp [-16.5 pp, -3.5 pp] | 0.0035 | 0.0070 | a_higher | bc |
| Online-Mind2Web | claude_3_7_sonnet_20250219high | browser-use | seeact | 300 | 52 | 66 | 39 | 143 | 35.0 pp [29.8 pp, 40.6 pp] | -9.0 pp [-15.6 pp, -2.3 pp] | 0.0108 | 0.0180 | a_higher | bc |
| Online-Mind2Web | claude_sonnet_4_20250514default | browser-use | seeact | 300 | 71 | 49 | 39 | 141 | 29.3 pp [24.5 pp, 34.7 pp] | -3.3 pp [-9.5 pp, 2.8 pp] | 0.3374 | 0.4217 | unchanged | abc |
| Online-Mind2Web | claude_sonnet_4_20250514high | browser-use | seeact | 300 | 68 | 50 | 42 | 140 | 30.7 pp [25.7 pp, 36.1 pp] | -2.7 pp [-9.0 pp, 3.6 pp] | 0.4657 | 0.4657 | unchanged | abc |
| Online-Mind2Web | gemini_2_0_flashdefault | browser-use | seeact | 300 | 50 | 37 | 30 | 183 | 22.3 pp [18.0 pp, 27.4 pp] | -2.3 pp [-7.8 pp, 3.1 pp] | 0.4638 | 0.4657 | unchanged | abc |
| Online-Mind2Web | gpt_4_1_2025_04_14default | browser-use | seeact | 300 | 58 | 51 | 33 | 158 | 28.0 pp [23.2 pp, 33.3 pp] | -6.0 pp [-12.0 pp, -0.0 pp] | 0.0630 | 0.0900 | unchanged | abc |
| Online-Mind2Web | gpt_5_2025_08_07medium | browser-use | seeact | 300 | 62 | 34 | 65 | 139 | 33.0 pp [27.9 pp, 38.5 pp] | 10.3 pp [3.9 pp, 16.8 pp] | 0.0024 | 0.0070 | b_higher | bc |
| Online-Mind2Web | o3_2025_04_16default | browser-use | seeact | 300 | 52 | 35 | 65 | 148 | 33.3 pp [28.2 pp, 38.8 pp] | 10.0 pp [3.5 pp, 16.5 pp] | 0.0035 | 0.0070 | b_higher | bc |
| Online-Mind2Web | o4_mini_2025_04_16high | browser-use | seeact | 300 | 31 | 29 | 65 | 175 | 31.3 pp [26.3 pp, 36.8 pp] | 12.0 pp [5.8 pp, 18.2 pp] | 0.0003 | 0.0013 | b_higher | bc |
| Online-Mind2Web | o4_mini_2025_04_16low | browser-use | seeact | 300 | 30 | 25 | 65 | 180 | 30.0 pp [25.1 pp, 35.4 pp] | 13.3 pp [7.3 pp, 19.4 pp] | 0.0000 | 0.0003 | b_higher | bc |
| SciCode | claude_3_7_sonnet_20250219default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 2 | 0 | 62 | 3.1 pp [0.9 pp, 10.7 pp] | -3.1 pp [-10.7 pp, 2.7 pp] | 0.5000 | 1.0000 | unchanged | a |
| SciCode | claude_3_7_sonnet_20250219default | hal_generalist | tool_calling_agent | 64 | 1 | 1 | 1 | 61 | 3.1 pp [0.9 pp, 10.7 pp] | 0.0 pp [-7.0 pp, 7.0 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | claude_3_7_sonnet_20250219default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 0 | 2 | 63 | 3.1 pp [0.8 pp, 10.5 pp] | 3.1 pp [-2.7 pp, 10.5 pp] | 0.5000 | 1.0000 | unchanged | a |
| SciCode | claude_3_7_sonnet_20250219high | hal_generalist | scicode_zero_shot_agent_ | 65 | 0 | 2 | 2 | 61 | 6.2 pp [2.4 pp, 14.8 pp] | 0.0 pp [-8.0 pp, 8.0 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | claude_3_7_sonnet_20250219high | hal_generalist | tool_calling_agent | 65 | 1 | 1 | 2 | 61 | 4.6 pp [1.6 pp, 12.7 pp] | 1.5 pp [-5.6 pp, 9.3 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | claude_3_7_sonnet_20250219high | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 2 | 3 | 60 | 7.7 pp [3.3 pp, 16.8 pp] | 1.5 pp [-6.7 pp, 10.2 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | deepseek_r1default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 0 | 64 | 0.0 pp [0.0 pp, 5.7 pp] | 0.0 pp [-5.7 pp, 5.7 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | deepseek_r1default | hal_generalist | tool_calling_agent | 65 | 0 | 0 | 0 | 65 | 0.0 pp [0.0 pp, 5.6 pp] | 0.0 pp [-5.6 pp, 5.6 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | deepseek_r1default | scicode_zero_shot_agent_ | tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 0.0 pp [0.0 pp, 5.7 pp] | 0.0 pp [-5.7 pp, 5.7 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | deepseek_v3default | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 2 | 62 | 3.1 pp [0.9 pp, 10.7 pp] | 3.1 pp [-2.7 pp, 10.7 pp] | 0.5000 | 1.0000 | unchanged | a |
| SciCode | deepseek_v3default | hal_generalist | tool_calling_agent | 64 | 0 | 0 | 0 | 64 | 0.0 pp [0.0 pp, 5.7 pp] | 0.0 pp [-5.7 pp, 5.7 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | deepseek_v3default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 2 | 0 | 63 | 3.1 pp [0.8 pp, 10.5 pp] | -3.1 pp [-10.5 pp, 2.7 pp] | 0.5000 | 1.0000 | unchanged | a |
| SciCode | gemini_2_0_flashdefault | hal_generalist | scicode_zero_shot_agent_ | 64 | 0 | 0 | 1 | 63 | 1.6 pp [0.3 pp, 8.3 pp] | 1.6 pp [-4.2 pp, 8.3 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | gemini_2_0_flashdefault | hal_generalist | tool_calling_agent | 64 | 0 | 0 | 1 | 63 | 1.6 pp [0.3 pp, 8.3 pp] | 1.6 pp [-4.2 pp, 8.3 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | gemini_2_0_flashdefault | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 1 | 0 | 0 | 64 | 0.0 pp [0.0 pp, 5.6 pp] | 0.0 pp [-5.6 pp, 5.6 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | gpt_4_1_2025_04_14default | hal_generalist | scicode_zero_shot_agent_ | 65 | 1 | 0 | 3 | 61 | 4.6 pp [1.6 pp, 12.7 pp] | 4.6 pp [-1.2 pp, 12.7 pp] | 0.2500 | 1.0000 | unchanged | a |
| SciCode | gpt_4_1_2025_04_14default | hal_generalist | tool_calling_agent | 65 | 0 | 1 | 1 | 63 | 3.1 pp [0.8 pp, 10.5 pp] | 0.0 pp [-6.9 pp, 6.9 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | gpt_4_1_2025_04_14default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 0 | 4 | 1 | 60 | 7.7 pp [3.3 pp, 16.8 pp] | -4.6 pp [-13.5 pp, 3.0 pp] | 0.3750 | 1.0000 | unchanged | a |
| SciCode | o3_2025_04_16default | hal_generalist | scicode_zero_shot_agent_ | 65 | 1 | 1 | 2 | 61 | 4.6 pp [1.6 pp, 12.7 pp] | 1.5 pp [-5.6 pp, 9.3 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | o3_2025_04_16default | hal_generalist | tool_calling_agent | 65 | 2 | 0 | 4 | 59 | 6.2 pp [2.4 pp, 14.8 pp] | 6.2 pp [0.2 pp, 14.8 pp] | 0.1250 | 1.0000 | unchanged | a |
| SciCode | o3_2025_04_16default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 2 | 1 | 4 | 58 | 7.7 pp [3.3 pp, 16.8 pp] | 4.6 pp [-3.0 pp, 13.5 pp] | 0.3750 | 1.0000 | unchanged | a |
| SciCode | o4_mini_2025_04_16default | hal_generalist | scicode_zero_shot_agent_ | 65 | 0 | 1 | 4 | 60 | 7.7 pp [3.3 pp, 16.8 pp] | 4.6 pp [-3.0 pp, 13.5 pp] | 0.3750 | 1.0000 | unchanged | a |
| SciCode | o4_mini_2025_04_16default | hal_generalist | tool_calling_agent | 65 | 0 | 1 | 2 | 62 | 4.6 pp [1.6 pp, 12.7 pp] | 1.5 pp [-5.6 pp, 9.3 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | o4_mini_2025_04_16default | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 2 | 2 | 0 | 61 | 3.1 pp [0.8 pp, 10.5 pp] | -3.1 pp [-10.5 pp, 2.7 pp] | 0.5000 | 1.0000 | unchanged | a |
| SciCode | o4_mini_2025_04_16high | hal_generalist | scicode_zero_shot_agent_ | 63 | 0 | 1 | 4 | 58 | 7.9 pp [3.4 pp, 17.3 pp] | 4.8 pp [-3.0 pp, 13.9 pp] | 0.3750 | 1.0000 | unchanged | a |
| SciCode | o4_mini_2025_04_16high | hal_generalist | tool_calling_agent | 64 | 1 | 0 | 2 | 61 | 3.1 pp [0.9 pp, 10.7 pp] | 3.1 pp [-2.7 pp, 10.7 pp] | 0.5000 | 1.0000 | unchanged | a |
| SciCode | o4_mini_2025_04_16high | scicode_zero_shot_agent_ | tool_calling_agent | 64 | 2 | 2 | 1 | 59 | 4.7 pp [1.6 pp, 12.9 pp] | -1.6 pp [-9.4 pp, 5.6 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | o4_mini_2025_04_16low | hal_generalist | scicode_zero_shot_agent_ | 65 | 3 | 1 | 3 | 58 | 6.2 pp [2.4 pp, 14.8 pp] | 3.1 pp [-4.3 pp, 11.4 pp] | 0.6250 | 1.0000 | unchanged | a |
| SciCode | o4_mini_2025_04_16low | hal_generalist | tool_calling_agent | 65 | 2 | 2 | 1 | 60 | 4.6 pp [1.6 pp, 12.7 pp] | -1.5 pp [-9.3 pp, 5.6 pp] | 1.0000 | 1.0000 | unchanged | a |
| SciCode | o4_mini_2025_04_16low | scicode_zero_shot_agent_ | tool_calling_agent | 65 | 3 | 3 | 0 | 59 | 4.6 pp [1.6 pp, 12.7 pp] | -4.6 pp [-12.7 pp, 1.2 pp] | 0.2500 | 1.0000 | unchanged | a |
| ScienceAgentBench | claude_3_7_sonnet_20250219default | hal_generalist | sab_selfdebug | 102 | 5 | 6 | 18 | 73 | 23.5 pp [16.4 pp, 32.6 pp] | 11.8 pp [2.5 pp, 21.4 pp] | 0.0227 | 0.0362 | b_higher | b |
| ScienceAgentBench | claude_3_7_sonnet_20250219high | hal_generalist | sab_selfdebug | 102 | 10 | 8 | 21 | 63 | 28.4 pp [20.6 pp, 37.8 pp] | 12.7 pp [2.5 pp, 23.1 pp] | 0.0241 | 0.0362 | b_higher | bc |
| ScienceAgentBench | deepseek_v3default | hal_generalist | sab_selfdebug | 102 | 0 | 1 | 16 | 85 | 16.7 pp [10.7 pp, 25.1 pp] | 14.7 pp [7.9 pp, 23.2 pp] | 0.0003 | 0.0008 | b_higher | b |
| ScienceAgentBench | gpt_4_1_2025_04_14default | hal_generalist | sab_selfdebug | 102 | 4 | 3 | 21 | 74 | 23.5 pp [16.4 pp, 32.6 pp] | 17.6 pp [9.1 pp, 27.1 pp] | 0.0003 | 0.0008 | b_higher | b |
| ScienceAgentBench | o4_mini_2025_04_16high | hal_generalist | sab_selfdebug | 102 | 16 | 6 | 12 | 68 | 17.6 pp [11.5 pp, 26.2 pp] | 5.9 pp [-2.5 pp, 14.6 pp] | 0.2379 | 0.2379 | unchanged | ab |
| ScienceAgentBench | o4_mini_2025_04_16low | hal_generalist | sab_selfdebug | 102 | 13 | 7 | 15 | 67 | 21.6 pp [14.7 pp, 30.5 pp] | 7.8 pp [-1.3 pp, 17.3 pp] | 0.1338 | 0.1606 | unchanged | ab |
| SWE-bench Verified Mini | claude_opus_4_1_20250805default | hal_generalist | sweagent | 50 | 24 | 2 | 9 | 15 | 22.0 pp [12.8 pp, 35.2 pp] | 14.0 pp [1.2 pp, 27.8 pp] | 0.0654 | 0.0654 | unchanged | ab |
| SWE-bench Verified Mini | claude_sonnet_4_5_20250929default | hal_generalist | sweagent | 50 | 16 | 1 | 20 | 13 | 42.0 pp [29.4 pp, 55.8 pp] | 38.0 pp [23.1 pp, 52.4 pp] | 0.0000 | 0.0000 | b_higher | bc |
| tau-bench Airline | claude_opus_4_1default | hal_generalist | taubench_fewshot | 50 | 14 | 13 | 13 | 10 | 52.0 pp [38.5 pp, 65.2 pp] | 0.0 pp [-19.9 pp, 19.9 pp] | 1.0000 | 1.0000 | unchanged | abc |
| tau-bench Airline | claude_opus_4_1default | hal_generalist | taubench_toolcalling | 50 | 16 | 11 | 9 | 14 | 40.0 pp [27.6 pp, 53.8 pp] | -4.0 pp [-21.6 pp, 13.8 pp] | 0.8238 | 0.8954 | unchanged | abc |
| tau-bench Airline | claude_opus_4_1default | taubench_fewshot | taubench_toolcalling | 50 | 20 | 7 | 5 | 18 | 24.0 pp [14.3 pp, 37.4 pp] | -4.0 pp [-18.5 pp, 10.4 pp] | 0.7744 | 0.8954 | unchanged | ab |
| tau-bench Airline | claude_opus_4_1high | hal_generalist | taubench_fewshot | 50 | 12 | 4 | 19 | 15 | 46.0 pp [33.0 pp, 59.6 pp] | 30.0 pp [12.1 pp, 46.2 pp] | 0.0026 | 0.0093 | b_higher | bc |
| tau-bench Airline | claude_opus_4_1high | hal_generalist | taubench_toolcalling | 50 | 11 | 5 | 15 | 19 | 40.0 pp [27.6 pp, 53.8 pp] | 20.0 pp [2.6 pp, 36.5 pp] | 0.0414 | 0.0739 | unchanged | abc |
| tau-bench Airline | claude_opus_4_1high | taubench_fewshot | taubench_toolcalling | 50 | 22 | 9 | 4 | 15 | 26.0 pp [15.9 pp, 39.6 pp] | -10.0 pp [-24.8 pp, 4.5 pp] | 0.2668 | 0.3706 | unchanged | ab |
| tau-bench Airline | claude_opus_4_20250514default | hal_generalist | taubench_fewshot | 50 | 14 | 8 | 14 | 14 | 44.0 pp [31.2 pp, 57.7 pp] | 12.0 pp [-6.6 pp, 29.8 pp] | 0.2863 | 0.3767 | unchanged | abc |
| tau-bench Airline | claude_opus_4_20250514high | hal_generalist | taubench_fewshot | 50 | 18 | 4 | 15 | 13 | 38.0 pp [25.9 pp, 51.8 pp] | 22.0 pp [5.3 pp, 38.0 pp] | 0.0192 | 0.0480 | b_higher | bc |
| tau-bench Airline | deepseek_r1default | hal_generalist | taubench_fewshot | 50 | 3 | 2 | 15 | 30 | 34.0 pp [22.4 pp, 47.8 pp] | 26.0 pp [11.1 pp, 40.9 pp] | 0.0023 | 0.0093 | b_higher | bc |
| tau-bench Airline | deepseek_r1default | hal_generalist | taubench_toolcalling | 50 | 3 | 2 | 15 | 30 | 34.0 pp [22.4 pp, 47.8 pp] | 26.0 pp [11.1 pp, 40.9 pp] | 0.0023 | 0.0093 | b_higher | bc |
| tau-bench Airline | deepseek_r1default | taubench_fewshot | taubench_toolcalling | 50 | 12 | 6 | 6 | 26 | 24.0 pp [14.3 pp, 37.4 pp] | 0.0 pp [-14.5 pp, 14.5 pp] | 1.0000 | 1.0000 | unchanged | ab |
| tau-bench Airline | deepseek_v3default | hal_generalist | taubench_fewshot | 50 | 5 | 4 | 12 | 29 | 32.0 pp [20.8 pp, 45.8 pp] | 16.0 pp [0.3 pp, 31.5 pp] | 0.0768 | 0.1280 | unchanged | abc |
| tau-bench Airline | gemini_2_0_flashdefault | hal_generalist | taubench_fewshot | 50 | 5 | 6 | 17 | 22 | 46.0 pp [33.0 pp, 59.6 pp] | 22.0 pp [3.4 pp, 39.2 pp] | 0.0347 | 0.0723 | unchanged | abc |
| tau-bench Airline | gpt_4_1_2025_04_14default | hal_generalist | taubench_fewshot | 50 | 5 | 3 | 23 | 19 | 52.0 pp [38.5 pp, 65.2 pp] | 40.0 pp [22.0 pp, 55.6 pp] | 0.0001 | 0.0011 | b_higher | bc |
| tau-bench Airline | gpt_4_1_2025_04_14default | hal_generalist | taubench_toolcalling | 50 | 5 | 3 | 13 | 29 | 32.0 pp [20.8 pp, 45.8 pp] | 20.0 pp [4.8 pp, 35.2 pp] | 0.0213 | 0.0483 | b_higher | bc |
| tau-bench Airline | gpt_4_1_2025_04_14default | taubench_fewshot | taubench_toolcalling | 50 | 13 | 15 | 5 | 17 | 40.0 pp [27.6 pp, 53.8 pp] | -20.0 pp [-36.5 pp, -2.6 pp] | 0.0414 | 0.0739 | unchanged | abc |
| tau-bench Airline | gpt_5high | hal_generalist | taubench_fewshot | 50 | 13 | 2 | 13 | 22 | 30.0 pp [19.1 pp, 43.8 pp] | 22.0 pp [7.8 pp, 36.6 pp] | 0.0074 | 0.0205 | b_higher | bc |
| tau-bench Airline | gpt_5minimal | hal_generalist | taubench_fewshot | 50 | 9 | 10 | 16 | 15 | 52.0 pp [38.5 pp, 65.2 pp] | 12.0 pp [-8.1 pp, 31.1 pp] | 0.3269 | 0.4087 | unchanged | abc |
| tau-bench Airline | o3_2025_04_16default | hal_generalist | taubench_fewshot | 50 | 7 | 3 | 17 | 23 | 40.0 pp [27.6 pp, 53.8 pp] | 28.0 pp [11.5 pp, 43.6 pp] | 0.0026 | 0.0093 | b_higher | bc |
| tau-bench Airline | o4_mini_2025_04_16high | hal_generalist | taubench_fewshot | 50 | 6 | 3 | 24 | 17 | 54.0 pp [40.4 pp, 67.0 pp] | 42.0 pp [23.8 pp, 57.5 pp] | 0.0000 | 0.0011 | b_higher | bc |
| tau-bench Airline | o4_mini_2025_04_16high | hal_generalist | taubench_toolcalling | 50 | 6 | 3 | 22 | 19 | 50.0 pp [36.6 pp, 63.4 pp] | 38.0 pp [20.2 pp, 53.6 pp] | 0.0002 | 0.0013 | b_higher | bc |
| tau-bench Airline | o4_mini_2025_04_16high | taubench_fewshot | taubench_toolcalling | 50 | 21 | 9 | 7 | 13 | 32.0 pp [20.8 pp, 45.8 pp] | -4.0 pp [-20.1 pp, 12.2 pp] | 0.8036 | 0.8954 | unchanged | abc |
| tau-bench Airline | o4_mini_2025_04_16low | hal_generalist | taubench_fewshot | 50 | 7 | 4 | 17 | 22 | 42.0 pp [29.4 pp, 55.8 pp] | 26.0 pp [8.7 pp, 42.1 pp] | 0.0072 | 0.0205 | b_higher | bc |
| tau-bench Airline | o4_mini_2025_04_16low | hal_generalist | taubench_toolcalling | 50 | 4 | 7 | 14 | 25 | 42.0 pp [29.4 pp, 55.8 pp] | 14.0 pp [-4.1 pp, 31.4 pp] | 0.1892 | 0.2957 | unchanged | abc |
| tau-bench Airline | o4_mini_2025_04_16low | taubench_fewshot | taubench_toolcalling | 50 | 13 | 11 | 5 | 21 | 32.0 pp [20.8 pp, 45.8 pp] | -12.0 pp [-27.8 pp, 4.0 pp] | 0.2101 | 0.3090 | unchanged | abc |
| USACO | gpt_4_1_2025_04_14default | hal_generalist | usaco_episodic_semantic | 307 | 63 | 15 | 75 | 154 | 29.3 pp [24.5 pp, 34.6 pp] | 19.5 pp [13.9 pp, 25.3 pp] | 0.0000 | 0.0000 | b_higher | bc |


## Every within-model scaffold swap (Harbor), full 2×2

| benchmark | model | scaffold a | scaffold b | n_shared | n11 | n10 | n01 | n00 | flip rate [Wilson 95%] | Δ = b − a [Tango 95%] | p | q (BH over swaps) | verdict | rules met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Harbor Index (pooled 82-task panel) | DeepSeek V4 | claude-code | terminus-2 | 82 | 0 | 3 | 6 | 73 | 11.0 pp [5.9 pp, 19.6 pp] | 3.7 pp [-4.1 pp, 12.1 pp] | 0.5078 | 1.0000 | unchanged | a |
| Harbor Index (pooled 82-task panel) | GLM 5.2 | claude-code | terminus-2 | 82 | 1 | 10 | 6 | 65 | 19.5 pp [12.4 pp, 29.4 pp] | -4.9 pp [-15.1 pp, 5.1 pp] | 0.4545 | 1.0000 | unchanged | ab |
| Harbor Index (pooled 82-task panel) | GPT-5.5 | codex | terminus-2 | 82 | 13 | 10 | 6 | 53 | 19.5 pp [12.4 pp, 29.4 pp] | -4.9 pp [-15.1 pp, 5.1 pp] | 0.4545 | 1.0000 | unchanged | ab |
| Harbor Index (pooled 82-task panel) | Gemini 3.1 | gemini-cli | terminus-2 | 82 | 4 | 10 | 5 | 63 | 18.3 pp [11.4 pp, 28.0 pp] | -6.1 pp [-16.1 pp, 3.5 pp] | 0.3018 | 1.0000 | unchanged | ab |
| Harbor Index (pooled 82-task panel) | Kimi K2.6 | claude-code | terminus-2 | 82 | 3 | 5 | 4 | 70 | 11.0 pp [5.9 pp, 19.6 pp] | -1.2 pp [-9.5 pp, 6.9 pp] | 1.0000 | 1.0000 | unchanged | a |
| Harbor Index (pooled 82-task panel) | MiMo V2.5 | claude-code | terminus-2 | 82 | 1 | 4 | 4 | 73 | 9.8 pp [5.0 pp, 18.1 pp] | 0.0 pp [-7.9 pp, 7.9 pp] | 1.0000 | 1.0000 | unchanged | a |
| Harbor Index (pooled 82-task panel) | MiniMax M3 | claude-code | terminus-2 | 82 | 0 | 7 | 5 | 70 | 14.6 pp [8.6 pp, 23.9 pp] | -2.4 pp [-11.6 pp, 6.5 pp] | 0.7744 | 1.0000 | unchanged | a |
| Harbor Index (pooled 82-task panel) | Opus 4.8 | claude-code | terminus-2 | 82 | 8 | 10 | 10 | 54 | 24.4 pp [16.4 pp, 34.7 pp] | 0.0 pp [-11.1 pp, 11.1 pp] | 1.0000 | 1.0000 | unchanged | ab |
| Harbor Index (pooled 82-task panel) | Qwen3.7 | claude-code | terminus-2 | 82 | 2 | 3 | 3 | 74 | 7.3 pp [3.4 pp, 15.1 pp] | 0.0 pp [-7.2 pp, 7.2 pp] | 1.0000 | 1.0000 | unchanged | a |


## Every adjacent pair (primary)

| benchmark | ranks | upper | lower | n_shared | n10 (upper only) | n01 (lower only) | gap | p | q adjacent | q all pairs | Tango 95% (lower − upper) | separable (primary) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AssistantBench | 1–2 | deepseek_v3default__hal_generalist | claude_3_7_sonnet_20250219low__browser-use | 33 | 2 | 3 | 3.03 pp | 1.0000 | 1.0000 | 1.0000 | [-12.5 pp, 19.0 pp] |  |
| AssistantBench | 2–3 | claude_3_7_sonnet_20250219low__browser-use | gpt_4_1_2025_04_14default__hal_generalist | 33 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.9 pp, 14.9 pp] |  |
| AssistantBench | 3–4 | gpt_4_1_2025_04_14default__hal_generalist | claude_opus_4_1default__hal_generalist | 33 | 1 | 2 | 3.03 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 17.2 pp] |  |
| AssistantBench | 4–5 | claude_opus_4_1default__hal_generalist | claude_opus_4_1high__hal_generalist | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 5–6 | claude_opus_4_1high__hal_generalist | claude_sonnet_4_5high__browser-use | 33 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.9 pp, 14.9 pp] |  |
| AssistantBench | 6–7 | claude_sonnet_4_5high__browser-use | gpt_4_1_2025_04_14default__browser-use | 33 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.9 pp, 14.9 pp] |  |
| AssistantBench | 7–8 | gpt_4_1_2025_04_14default__browser-use | o3_2025_04_16medium__browser-use | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 8–9 | o3_2025_04_16medium__browser-use | o4_mini_2025_04_16default__browser-use | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 9–10 | o4_mini_2025_04_16default__browser-use | o4_mini_2025_04_16high__browser-use | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 10–11 | o4_mini_2025_04_16high__browser-use | o4_mini_2025_04_16high__hal_generalist | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 11–12 | o4_mini_2025_04_16high__hal_generalist | o4_mini_2025_04_16low__browser-use | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 12–13 | o4_mini_2025_04_16low__browser-use | claude_3_7_sonnet_20250219default__browser-use | 33 | 1 | 2 | 3.03 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 17.2 pp] |  |
| AssistantBench | 13–14 | claude_3_7_sonnet_20250219default__browser-use | claude_3_7_sonnet_20250219high__hal_generalist | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 14–15 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnet_20250219low__hal_generalist | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 15–16 | claude_3_7_sonnet_20250219low__hal_generalist | claude_opus_4_1default__browser-use | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 16–17 | claude_opus_4_1default__browser-use | claude_sonnet_4_5_20250929default__browser-use | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 17–18 | claude_sonnet_4_5_20250929default__browser-use | gemini_2_0_flashdefault__hal_generalist | 33 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 12.9 pp] |  |
| AssistantBench | 18–19 | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16default__hal_generalist | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| AssistantBench | 19–20 | o4_mini_2025_04_16default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| AssistantBench | 20–21 | o4_mini_2025_04_16low__hal_generalist | claude_3_7_sonnet_20250219default__hal_generalist | 33 | 0 | 1 | 3.03 pp | 1.0000 | 1.0000 | 1.0000 | [-7.7 pp, 15.3 pp] |  |
| AssistantBench | 21–22 | claude_3_7_sonnet_20250219default__hal_generalist | claude_3_7_sonnet_20250219high__browser-use | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| AssistantBench | 22–23 | claude_3_7_sonnet_20250219high__browser-use | claude_opus_4_1high__browser-use | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| AssistantBench | 23–24 | claude_opus_4_1high__browser-use | deepseek_r1default__browser-use | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| AssistantBench | 24–25 | deepseek_r1default__browser-use | deepseek_r1default__hal_generalist | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| AssistantBench | 25–26 | deepseek_r1default__hal_generalist | deepseek_v3default__browser-use | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| AssistantBench | 26–27 | deepseek_v3default__browser-use | gemini_2_0_flashdefault__browser-use | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| AssistantBench | 27–28 | gemini_2_0_flashdefault__browser-use | gpt_5default__browser-use | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| AssistantBench | 28–29 | gpt_5default__browser-use | gpt_5minimal__browser-use | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| AssistantBench | 29–30 | gpt_5minimal__browser-use | o3_2025_04_16default__hal_generalist | 33 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| CORE-Bench Hard | 1–2 | claude_opus_4_5default__claude_code | claude_sonnet_4_5_20250929default__claude_code | 45 | 8 | 1 | 15.56 pp | 0.0391 | 1.0000 | 0.0920 | [-29.7 pp, -3.1 pp] |  |
| CORE-Bench Hard | 2–3 | claude_sonnet_4_5_20250929default__claude_code | claude_opus_4_1default__coreagent | 45 | 1 | 6 | 11.11 pp | 0.1250 | 1.0000 | 0.2359 | [-0.5 pp, 24.5 pp] |  |
| CORE-Bench Hard | 3–4 | claude_opus_4_1default__coreagent | claude_sonnet_4_20250514default__claude_code | 45 | 6 | 4 | 4.44 pp | 0.7539 | 1.0000 | 0.9164 | [-19.4 pp, 10.3 pp] |  |
| CORE-Bench Hard | 4–5 | claude_sonnet_4_20250514default__claude_code | claude_sonnet_4_5high__coreagent | 45 | 7 | 6 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-18.7 pp, 14.2 pp] |  |
| CORE-Bench Hard | 5–6 | claude_sonnet_4_5high__coreagent | claude_opus_4_1default__claude_code | 45 | 5 | 6 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-13.2 pp, 17.7 pp] |  |
| CORE-Bench Hard | 6–7 | claude_opus_4_1default__claude_code | claude_opus_4_1high__coreagent | 45 | 3 | 3 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.6 pp, 12.6 pp] |  |
| CORE-Bench Hard | 7–8 | claude_opus_4_1high__coreagent | claude_opus_4_5_20251101default__coreagent | 45 | 7 | 7 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-17.0 pp, 17.0 pp] |  |
| CORE-Bench Hard | 8–9 | claude_opus_4_5_20251101default__coreagent | claude_opus_4_5_20251101high__coreagent | 45 | 5 | 5 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.9 pp, 14.9 pp] |  |
| CORE-Bench Hard | 9–10 | claude_opus_4_5_20251101high__coreagent | gemini_3_pro_previewdefault__coreagent | 45 | 10 | 9 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-21.3 pp, 17.0 pp] |  |
| CORE-Bench Hard | 10–11 | gemini_3_pro_previewdefault__coreagent | claude_3_7_sonnethigh__hal_generalist | 45 | 8 | 9 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-16.1 pp, 20.5 pp] |  |
| CORE-Bench Hard | 11–12 | claude_3_7_sonnethigh__hal_generalist | claude_sonnet_4_5default__coreagent | 45 | 10 | 10 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-19.6 pp, 19.6 pp] |  |
| CORE-Bench Hard | 12–13 | claude_sonnet_4_5default__coreagent | claude_3_7_sonnet_20250219default__coreagent | 45 | 8 | 9 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-16.1 pp, 20.5 pp] |  |
| CORE-Bench Hard | 13–14 | claude_3_7_sonnet_20250219default__coreagent | claude_opus_4_1default__hal_generalist | 45 | 5 | 5 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.9 pp, 14.9 pp] |  |
| CORE-Bench Hard | 14–15 | claude_opus_4_1default__hal_generalist | gemini_3_pro_previewdefault__hal_generalist | 45 | 7 | 7 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-17.0 pp, 17.0 pp] |  |
| CORE-Bench Hard | 15–16 | gemini_3_pro_previewdefault__hal_generalist | claude_3_7_sonnet_20250219low__coreagent | 45 | 7 | 8 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-15.2 pp, 19.6 pp] |  |
| CORE-Bench Hard | 16–17 | claude_3_7_sonnet_20250219low__coreagent | claude_opus_4_1high__hal_generalist | 45 | 8 | 8 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-17.9 pp, 17.9 pp] |  |
| CORE-Bench Hard | 17–18 | claude_opus_4_1high__hal_generalist | claude_opus_4_5_20251101default__hal_generalist | 45 | 6 | 6 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-16.0 pp, 16.0 pp] |  |
| CORE-Bench Hard | 18–19 | claude_opus_4_5_20251101default__hal_generalist | claude_sonnet_4_20250514high__coreagent | 45 | 8 | 8 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-17.9 pp, 17.9 pp] |  |
| CORE-Bench Hard | 19–20 | claude_sonnet_4_20250514high__coreagent | claude_sonnet_4_5default__hal_generalist | 45 | 4 | 4 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-13.8 pp, 13.8 pp] |  |
| CORE-Bench Hard | 20–21 | claude_sonnet_4_5default__hal_generalist | gpt_4_1_2025_04_14default__coreagent | 45 | 6 | 6 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-16.0 pp, 16.0 pp] |  |
| CORE-Bench Hard | 21–22 | gpt_4_1_2025_04_14default__coreagent | claude_3_7_sonnet_20250219high__hal_generalist | 45 | 4 | 5 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-12.1 pp, 16.7 pp] |  |
| CORE-Bench Hard | 22–23 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnetdefault__hal_generalist | 45 | 6 | 6 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-16.0 pp, 16.0 pp] |  |
| CORE-Bench Hard | 23–24 | claude_3_7_sonnetdefault__hal_generalist | claude_opus_4_5_20251101high__hal_generalist | 45 | 8 | 8 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-17.9 pp, 17.9 pp] |  |
| CORE-Bench Hard | 24–25 | claude_opus_4_5_20251101high__hal_generalist | claude_sonnet_4_20250514default__coreagent | 45 | 10 | 9 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-21.3 pp, 17.0 pp] |  |
| CORE-Bench Hard | 25–26 | claude_sonnet_4_20250514default__coreagent | claude_sonnet_4_5high__hal_generalist | 45 | 7 | 7 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-17.0 pp, 17.0 pp] |  |
| CORE-Bench Hard | 26–27 | claude_sonnet_4_5high__hal_generalist | claude_3_7_sonnet_20250219low__hal_generalist | 45 | 6 | 7 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-14.2 pp, 18.7 pp] |  |
| CORE-Bench Hard | 27–28 | claude_3_7_sonnet_20250219low__hal_generalist | o4_mini_2025_04_16high__coreagent | 45 | 5 | 5 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.9 pp, 14.9 pp] |  |
| CORE-Bench Hard | 28–29 | o4_mini_2025_04_16high__coreagent | claude_3_7_sonnet_20250219high__coreagent | 45 | 4 | 5 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-12.1 pp, 16.7 pp] |  |
| CORE-Bench Hard | 29–30 | claude_3_7_sonnet_20250219high__coreagent | o3_2025_04_16default__coreagent | 45 | 6 | 6 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-16.0 pp, 16.0 pp] |  |
| CORE-Bench Hard | 30–31 | o3_2025_04_16default__coreagent | o4_mini_2025_04_16high__hal_generalist | 45 | 4 | 4 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-13.8 pp, 13.8 pp] |  |
| CORE-Bench Hard | 31–32 | o4_mini_2025_04_16high__hal_generalist | gemini_2_5_pro_preview_03_25default__coreagent | 45 | 5 | 6 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-13.2 pp, 17.7 pp] |  |
| CORE-Bench Hard | 32–33 | gemini_2_5_pro_preview_03_25default__coreagent | o3_2025_04_16medium__hal_generalist | 45 | 7 | 7 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-17.0 pp, 17.0 pp] |  |
| CORE-Bench Hard | 33–34 | o3_2025_04_16medium__hal_generalist | deepseek_chat_v3_1default__coreagent | 45 | 6 | 7 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-14.2 pp, 18.7 pp] |  |
| CORE-Bench Hard | 34–35 | deepseek_chat_v3_1default__coreagent | o3_mini_2025_01_31low__coreagent | 45 | 5 | 5 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.9 pp, 14.9 pp] |  |
| CORE-Bench Hard | 35–36 | o3_mini_2025_01_31low__coreagent | deepseek_v3default__coreagent | 45 | 3 | 4 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-10.8 pp, 15.5 pp] |  |
| CORE-Bench Hard | 36–37 | deepseek_v3default__coreagent | o4_mini_2025_04_16low__coreagent | 45 | 4 | 4 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-13.8 pp, 13.8 pp] |  |
| CORE-Bench Hard | 37–38 | o4_mini_2025_04_16low__coreagent | o3_2025_04_16default__hal_generalist | 45 | 3 | 4 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-10.8 pp, 15.5 pp] |  |
| CORE-Bench Hard | 38–39 | o3_2025_04_16default__hal_generalist | o3_mini_2025_01_31medium__coreagent | 45 | 4 | 4 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-13.8 pp, 13.8 pp] |  |
| CORE-Bench Hard | 39–40 | o3_mini_2025_01_31medium__coreagent | o4_mini_2025_04_16low__hal_generalist | 45 | 5 | 5 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.9 pp, 14.9 pp] |  |
| CORE-Bench Hard | 40–41 | o4_mini_2025_04_16low__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 45 | 4 | 5 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-12.1 pp, 16.7 pp] |  |
| CORE-Bench Hard | 41–42 | gpt_4_1_2025_04_14default__hal_generalist | claude_haiku_4_5default__coreagent | 45 | 4 | 5 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-12.1 pp, 16.7 pp] |  |
| CORE-Bench Hard | 42–43 | claude_haiku_4_5default__coreagent | gemini_2_0_flashdefault__coreagent | 45 | 4 | 4 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-13.8 pp, 13.8 pp] |  |
| CORE-Bench Hard | 43–44 | gemini_2_0_flashdefault__coreagent | gpt_5medium__hal_generalist | 45 | 4 | 4 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-13.8 pp, 13.8 pp] |  |
| CORE-Bench Hard | 44–45 | gpt_5medium__hal_generalist | gpt_oss_120bdefault__coreagent | 45 | 3 | 3 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.6 pp, 12.6 pp] |  |
| CORE-Bench Hard | 45–46 | gpt_oss_120bdefault__coreagent | gpt_oss_120bhigh__coreagent | 45 | 3 | 3 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.6 pp, 12.6 pp] |  |
| CORE-Bench Hard | 46–47 | gpt_oss_120bhigh__coreagent | claude_3_7_sonnet_20250219default__hal_generalist | 45 | 3 | 4 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-10.8 pp, 15.5 pp] |  |
| CORE-Bench Hard | 47–48 | claude_3_7_sonnet_20250219default__hal_generalist | deepseek_chat_v3_0324default__hal_generalist | 45 | 3 | 3 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.6 pp, 12.6 pp] |  |
| CORE-Bench Hard | 48–49 | deepseek_chat_v3_0324default__hal_generalist | deepseek_r1_0528default__hal_generalist | 45 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-11.2 pp, 11.2 pp] |  |
| CORE-Bench Hard | 49–50 | deepseek_r1_0528default__hal_generalist | deepseek_r1default__coreagent | 45 | 4 | 4 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-13.8 pp, 13.8 pp] |  |
| CORE-Bench Hard | 50–51 | deepseek_r1default__coreagent | deepseek_v3default__hal_generalist | 45 | 3 | 3 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.6 pp, 12.6 pp] |  |
| CORE-Bench Hard | 51–52 | deepseek_v3default__hal_generalist | gpt_oss_120bdefault__hal_generalist | 45 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-11.2 pp, 11.2 pp] |  |
| CORE-Bench Hard | 52–53 | gpt_oss_120bdefault__hal_generalist | gpt_oss_120bhigh__hal_generalist | 45 | 3 | 3 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.6 pp, 12.6 pp] |  |
| CORE-Bench Hard | 53–54 | gpt_oss_120bhigh__hal_generalist | deepseek_r1default__hal_generalist | 45 | 2 | 3 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-9.5 pp, 14.3 pp] |  |
| CORE-Bench Hard | 54–55 | deepseek_r1default__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 45 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-11.2 pp, 11.2 pp] |  |
| CORE-Bench Hard | 55–56 | gemini_2_0_flashdefault__hal_generalist | gemini_2_5_pro_preview_03_25default__hal_generalist | 45 | 2 | 1 | 2.22 pp | 1.0000 | 1.0000 | 1.0000 | [-13.0 pp, 7.8 pp] |  |
| GAIA | 1–2 | claude_sonnet_4_5default__hal_generalist | claude_sonnet_4_5high__hal_generalist | 165 | 17 | 11 | 3.64 pp | 0.3449 | 1.0000 | 0.4152 | [-10.3 pp, 2.8 pp] |  |
| GAIA | 2–3 | claude_sonnet_4_5high__hal_generalist | claude_opus_4_1high__hal_generalist | 165 | 17 | 21 | 2.42 pp | 0.6271 | 1.0000 | 0.6966 | [-5.0 pp, 10.0 pp] |  |
| GAIA | 3–4 | claude_opus_4_1high__hal_generalist | claude_opus_4_20250514high__hal_generalist | 165 | 21 | 15 | 3.64 pp | 0.4050 | 1.0000 | 0.4754 | [-11.0 pp, 3.6 pp] |  |
| GAIA | 4–5 | claude_opus_4_20250514high__hal_generalist | claude_3_7_sonnet_20250219high__hal_generalist | 165 | 26 | 27 | 0.61 pp | 1.0000 | 1.0000 | 1.0000 | [-8.1 pp, 9.4 pp] |  |
| GAIA | 5–6 | claude_3_7_sonnet_20250219high__hal_generalist | claude_opus_4_1default__hal_generalist | 165 | 32 | 32 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-9.6 pp, 9.6 pp] |  |
| GAIA | 6–7 | claude_opus_4_1default__hal_generalist | gpt_5_2025_08_07default__hf_open_deep_research | 164 | 21 | 18 | 1.44 pp | 0.7493 | 1.0000 | 0.8052 | [-9.5 pp, 5.8 pp] |  |
| GAIA | 7–8 | gpt_5_2025_08_07default__hf_open_deep_research | claude_haiku_4_5default__hal_generalist | 154 | 20 | 24 | 2.80 pp | 0.6516 | 1.0000 | 0.7153 | [-6.0 pp, 11.2 pp] |  |
| GAIA | 8–9 | claude_haiku_4_5default__hal_generalist | gpt_5_2025_08_07default__hal_generalist | 155 | 31 | 28 | 0.61 pp | 0.7948 | 1.0000 | 0.8366 | [-11.7 pp, 7.9 pp] |  |
| GAIA | 9–10 | gpt_5_2025_08_07default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 165 | 29 | 27 | 1.21 pp | 0.8939 | 1.0000 | 0.9220 | [-10.2 pp, 7.8 pp] |  |
| GAIA | 10–11 | o4_mini_2025_04_16low__hal_generalist | claude_opus_4default__hf_open_deep_research | 165 | 33 | 34 | 0.61 pp | 1.0000 | 1.0000 | 1.0000 | [-9.2 pp, 10.4 pp] |  |
| GAIA | 11–12 | claude_opus_4default__hf_open_deep_research | claude_3_7_sonnet_20250219default__hal_generalist | 165 | 24 | 26 | 1.21 pp | 0.8877 | 1.0000 | 0.9220 | [-7.3 pp, 9.7 pp] |  |
| GAIA | 12–13 | claude_3_7_sonnet_20250219default__hal_generalist | o4_mini_2025_04_16high__hf_open_deep_research | 165 | 30 | 29 | 0.61 pp | 1.0000 | 1.0000 | 1.0000 | [-9.8 pp, 8.6 pp] |  |
| GAIA | 13–14 | o4_mini_2025_04_16high__hf_open_deep_research | o4_mini_2025_04_16high__hal_generalist | 165 | 28 | 30 | 1.21 pp | 0.8957 | 1.0000 | 0.9220 | [-7.9 pp, 10.3 pp] |  |
| GAIA | 14–15 | o4_mini_2025_04_16high__hal_generalist | gpt_4_1_2025_04_14default__hf_open_deep_research | 164 | 31 | 37 | 3.94 pp | 0.5446 | 1.0000 | 0.6223 | [-6.3 pp, 13.5 pp] |  |
| GAIA | 15–16 | gpt_4_1_2025_04_14default__hf_open_deep_research | gpt_4_1_2025_04_14default__hal_generalist | 164 | 23 | 25 | 0.91 pp | 0.8854 | 1.0000 | 0.9220 | [-7.2 pp, 9.6 pp] |  |
| GAIA | 16–17 | gpt_4_1_2025_04_14default__hal_generalist | o4_mini_2025_04_16low__hf_open_deep_research | 164 | 32 | 30 | 1.53 pp | 0.8991 | 1.0000 | 0.9238 | [-10.7 pp, 8.3 pp] |  |
| GAIA | 17–18 | o4_mini_2025_04_16low__hf_open_deep_research | o3_mini_2025_01_31high__hal_generalist | 164 | 28 | 30 | 1.50 pp | 0.8957 | 1.0000 | 0.9220 | [-8.0 pp, 10.4 pp] |  |
| GAIA | 18–19 | o3_mini_2025_01_31high__hal_generalist | claude_3_7_sonnet_20250219default__hf_open_deep_research | 165 | 32 | 48 | 9.70 pp | 0.0929 | 1.0000 | 0.1281 | [-0.9 pp, 20.1 pp] |  |
| GAIA | 19–20 | claude_3_7_sonnet_20250219default__hf_open_deep_research | deepseek_v3default__hal_generalist | 165 | 29 | 28 | 0.61 pp | 1.0000 | 1.0000 | 1.0000 | [-9.7 pp, 8.4 pp] |  |
| GAIA | 20–21 | deepseek_v3default__hal_generalist | claude_3_7_sonnet_20250219high__hf_open_deep_research | 165 | 27 | 28 | 0.61 pp | 1.0000 | 1.0000 | 1.0000 | [-8.3 pp, 9.5 pp] |  |
| GAIA | 21–22 | claude_3_7_sonnet_20250219high__hf_open_deep_research | o3_mini_2025_01_31low__hal_generalist | 165 | 35 | 32 | 1.82 pp | 0.8072 | 1.0000 | 0.8448 | [-11.6 pp, 8.0 pp] |  |
| GAIA | 22–23 | o3_mini_2025_01_31low__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 165 | 25 | 27 | 1.21 pp | 0.8899 | 1.0000 | 0.9220 | [-7.5 pp, 9.9 pp] |  |
| GAIA | 23–24 | gemini_2_0_flashdefault__hal_generalist | o3_2025_04_16default__hf_open_deep_research | 165 | 30 | 30 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-9.3 pp, 9.3 pp] |  |
| GAIA | 24–25 | o3_2025_04_16default__hf_open_deep_research | claude_sonnet_4_5default__hf_open_deep_research | 165 | 23 | 26 | 1.82 pp | 0.7754 | 1.0000 | 0.8270 | [-6.6 pp, 10.3 pp] |  |
| GAIA | 25–26 | claude_sonnet_4_5default__hf_open_deep_research | claude_sonnet_4_5high__hf_open_deep_research | 165 | 14 | 14 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-6.6 pp, 6.6 pp] |  |
| GAIA | 26–27 | claude_sonnet_4_5high__hf_open_deep_research | claude_opus_4_20250514default__hal_generalist | 165 | 31 | 32 | 0.61 pp | 1.0000 | 1.0000 | 1.0000 | [-8.9 pp, 10.1 pp] |  |
| GAIA | 27–28 | claude_opus_4_20250514default__hal_generalist | deepseek_r1default__hal_generalist | 165 | 30 | 30 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-9.3 pp, 9.3 pp] |  |
| GAIA | 28–29 | deepseek_r1default__hal_generalist | claude_opus_4_1default__hf_open_deep_research | 165 | 20 | 23 | 1.82 pp | 0.7608 | 1.0000 | 0.8161 | [-6.1 pp, 9.8 pp] |  |
| GAIA | 29–30 | claude_opus_4_1default__hf_open_deep_research | deepseek_v3default__hf_open_deep_research | 165 | 22 | 22 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.0 pp, 8.0 pp] |  |
| GAIA | 30–31 | deepseek_v3default__hf_open_deep_research | deepseek_r1default__hf_open_deep_research | 165 | 17 | 23 | 3.64 pp | 0.4296 | 1.0000 | 0.4990 | [-4.0 pp, 11.3 pp] |  |
| GAIA | 31–32 | deepseek_r1default__hf_open_deep_research | deepseek_chat_v3_0324default__hal_generalist | 165 | 14 | 18 | 2.42 pp | 0.5966 | 1.0000 | 0.6734 | [-4.5 pp, 9.4 pp] |  |
| GAIA | 32–33 | deepseek_chat_v3_0324default__hal_generalist | gemini_2_0_flashdefault__hf_open_deep_research | 165 | 24 | 19 | 3.03 pp | 0.5424 | 1.0000 | 0.6222 | [-11.0 pp, 4.9 pp] |  |
| GAIA | 33–34 | gemini_2_0_flashdefault__hf_open_deep_research | o3_mini_2025_01_31high__hf_open_deep_research | 164 | 17 | 15 | 1.10 pp | 0.8601 | 1.0000 | 0.8985 | [-8.2 pp, 5.7 pp] |  |
| Online-Mind2Web | 1–2 | gpt_5_2025_08_07medium__seeact | gemini_2_5_pro_preview_03_25default__browser-use | 300 | 49 | 53 | 1.33 pp | 0.7666 | 1.0000 | 0.8433 | [-5.3 pp, 8.0 pp] |  |
| Online-Mind2Web | 2–3 | gemini_2_5_pro_preview_03_25default__browser-use | claude_sonnet_4_20250514default__browser-use | 300 | 33 | 36 | 1.00 pp | 0.8099 | 1.0000 | 0.8833 | [-4.5 pp, 6.5 pp] |  |
| Online-Mind2Web | 3–4 | claude_sonnet_4_20250514default__browser-use | claude_3_7_sonnet_20250219high__browser-use | 300 | 37 | 39 | 0.67 pp | 0.9088 | 1.0000 | 0.9703 | [-5.1 pp, 6.4 pp] |  |
| Online-Mind2Web | 4–5 | claude_3_7_sonnet_20250219high__browser-use | claude_sonnet_4_20250514high__browser-use | 300 | 40 | 40 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.9 pp, 5.9 pp] |  |
| Online-Mind2Web | 5–6 | claude_sonnet_4_20250514high__browser-use | o3_2025_04_16default__seeact | 300 | 44 | 43 | 0.33 pp | 1.0000 | 1.0000 | 1.0000 | [-6.5 pp, 5.8 pp] |  |
| Online-Mind2Web | 6–7 | o3_2025_04_16default__seeact | claude_3_7_sonnet_20250219default__browser-use | 300 | 48 | 50 | 0.67 pp | 0.9196 | 1.0000 | 0.9703 | [-5.8 pp, 7.2 pp] |  |
| Online-Mind2Web | 7–8 | claude_3_7_sonnet_20250219default__browser-use | claude_sonnet_4_20250514default__seeact | 300 | 50 | 45 | 1.67 pp | 0.6817 | 1.0000 | 0.7840 | [-8.1 pp, 4.7 pp] |  |
| Online-Mind2Web | 8–9 | claude_sonnet_4_20250514default__seeact | claude_sonnet_4_20250514high__seeact | 300 | 34 | 34 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.5 pp, 5.5 pp] |  |
| Online-Mind2Web | 9–10 | claude_sonnet_4_20250514high__seeact | gpt_4_1_2025_04_14default__browser-use | 300 | 50 | 49 | 0.33 pp | 1.0000 | 1.0000 | 1.0000 | [-6.9 pp, 6.2 pp] |  |
| Online-Mind2Web | 10–11 | gpt_4_1_2025_04_14default__browser-use | deepseek_v3default__browser-use | 300 | 26 | 38 | 4.00 pp | 0.1686 | 1.0000 | 0.2683 | [-1.3 pp, 9.3 pp] |  |
| Online-Mind2Web | 11–12 | deepseek_v3default__browser-use | gpt_5_2025_08_07medium__browser-use | 300 | 43 | 42 | 0.33 pp | 1.0000 | 1.0000 | 1.0000 | [-6.4 pp, 5.7 pp] |  |
| Online-Mind2Web | 12–13 | gpt_5_2025_08_07medium__browser-use | o4_mini_2025_04_16high__seeact | 300 | 53 | 53 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-6.8 pp, 6.8 pp] |  |
| Online-Mind2Web | 13–14 | o4_mini_2025_04_16high__seeact | o4_mini_2025_04_16low__seeact | 300 | 31 | 30 | 0.33 pp | 1.0000 | 1.0000 | 1.0000 | [-5.5 pp, 4.9 pp] |  |
| Online-Mind2Web | 14–15 | o4_mini_2025_04_16low__seeact | claude_3_7_sonnet_20250219high__seeact | 300 | 32 | 36 | 1.33 pp | 0.7163 | 1.0000 | 0.8127 | [-4.1 pp, 6.8 pp] |  |
| Online-Mind2Web | 15–16 | claude_3_7_sonnet_20250219high__seeact | gpt_4_1_2025_04_14default__seeact | 300 | 37 | 37 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.7 pp, 5.7 pp] |  |
| Online-Mind2Web | 16–17 | gpt_4_1_2025_04_14default__seeact | gemini_2_0_flashdefault__browser-use | 300 | 39 | 43 | 1.33 pp | 0.7407 | 1.0000 | 0.8328 | [-4.6 pp, 7.3 pp] |  |
| Online-Mind2Web | 17–18 | gemini_2_0_flashdefault__browser-use | o3_2025_04_16default__browser-use | 300 | 35 | 35 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.5 pp, 5.5 pp] |  |
| Online-Mind2Web | 18–19 | o3_2025_04_16default__browser-use | claude_3_7_sonnet_20250219default__seeact | 300 | 49 | 51 | 0.67 pp | 0.9204 | 1.0000 | 0.9703 | [-5.9 pp, 7.2 pp] |  |
| Online-Mind2Web | 19–20 | claude_3_7_sonnet_20250219default__seeact | gemini_2_0_flashdefault__seeact | 300 | 37 | 32 | 1.67 pp | 0.6305 | 1.0000 | 0.7441 | [-7.2 pp, 3.8 pp] |  |
| Online-Mind2Web | 20–21 | gemini_2_0_flashdefault__seeact | deepseek_r1default__browser-use | 300 | 41 | 45 | 1.33 pp | 0.7465 | 1.0000 | 0.8357 | [-4.8 pp, 7.4 pp] |  |
| Online-Mind2Web | 21–22 | deepseek_r1default__browser-use | o4_mini_2025_04_16high__browser-use | 300 | 44 | 28 | 5.33 pp | 0.0764 | 1.0000 | 0.1314 | [-11.0 pp, 0.2 pp] |  |
| Online-Mind2Web | 22–23 | o4_mini_2025_04_16high__browser-use | o4_mini_2025_04_16low__browser-use | 300 | 24 | 19 | 1.67 pp | 0.5424 | 1.0000 | 0.6661 | [-6.1 pp, 2.7 pp] |  |
| SciCode | 1–2 | o3_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | 65 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.0 pp, 8.0 pp] |  |
| SciCode | 2–3 | o4_mini_2025_04_16low__scicode_zero_shot_agent_ | claude_opus_4_1default__tool_calling_agent | 65 | 1 | 2 | 1.54 pp | 1.0000 | 1.0000 | 1.0000 | [-5.6 pp, 9.3 pp] |  |
| SciCode | 3–4 | claude_opus_4_1default__tool_calling_agent | claude_opus_4_1high__tool_calling_agent | 65 | 3 | 3 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.9 pp, 8.9 pp] |  |
| SciCode | 4–5 | claude_opus_4_1high__tool_calling_agent | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | 64 | 2 | 1 | 1.44 pp | 1.0000 | 1.0000 | 1.0000 | [-9.4 pp, 5.6 pp] |  |
| SciCode | 5–6 | o4_mini_2025_04_16high__scicode_zero_shot_agent_ | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | 64 | 3 | 3 | 0.10 pp | 1.0000 | 1.0000 | 1.0000 | [-9.1 pp, 9.1 pp] |  |
| SciCode | 6–7 | gpt_4_1_2025_04_14default__scicode_zero_shot_agent_ | gpt_5default__tool_calling_agent | 65 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.0 pp, 8.0 pp] |  |
| SciCode | 7–8 | gpt_5default__tool_calling_agent | o3_2025_04_16low__hal_generalist | 65 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-6.9 pp, 6.9 pp] |  |
| SciCode | 8–9 | o3_2025_04_16low__hal_generalist | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | 65 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-6.9 pp, 6.9 pp] |  |
| SciCode | 9–10 | o4_mini_2025_04_16default__scicode_zero_shot_agent_ | o4_mini_2025_04_16low__hal_generalist | 65 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.0 pp, 8.0 pp] |  |
| SciCode | 10–11 | o4_mini_2025_04_16low__hal_generalist | claude_3_7_sonnet_20250219high__tool_calling_agent | 65 | 2 | 3 | 1.54 pp | 1.0000 | 1.0000 | 1.0000 | [-6.7 pp, 10.2 pp] |  |
| SciCode | 11–12 | claude_3_7_sonnet_20250219high__tool_calling_agent | o3_2025_04_16default__scicode_zero_shot_agent_ | 65 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.0 pp, 8.0 pp] |  |
| SciCode | 12–13 | o3_2025_04_16default__scicode_zero_shot_agent_ | o4_mini_2025_04_16high__tool_calling_agent | 65 | 3 | 3 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.9 pp, 8.9 pp] |  |
| SciCode | 13–14 | o4_mini_2025_04_16high__tool_calling_agent | o4_mini_2025_04_16low__tool_calling_agent | 65 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.6 pp, 5.6 pp] |  |
| SciCode | 14–15 | o4_mini_2025_04_16low__tool_calling_agent | claude_3_7_sonnet_20250219default__hal_generalist | 64 | 1 | 2 | 1.49 pp | 1.0000 | 1.0000 | 1.0000 | [-5.6 pp, 9.4 pp] |  |
| SciCode | 15–16 | claude_3_7_sonnet_20250219default__hal_generalist | claude_3_7_sonnet_20250219default__tool_calling_agent | 64 | 1 | 1 | 0.05 pp | 1.0000 | 1.0000 | 1.0000 | [-7.0 pp, 7.0 pp] |  |
| SciCode | 16–17 | claude_3_7_sonnet_20250219default__tool_calling_agent | claude_3_7_sonnet_20250219high__hal_generalist | 65 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.0 pp, 8.0 pp] |  |
| SciCode | 17–18 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | 65 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.0 pp, 8.0 pp] |  |
| SciCode | 18–19 | claude_3_7_sonnet_20250219high__scicode_zero_shot_agent_ | claude_sonnet_4_5_20250929default__tool_calling_agent | 65 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-6.9 pp, 6.9 pp] |  |
| SciCode | 19–20 | claude_sonnet_4_5_20250929default__tool_calling_agent | deepseek_v3default__scicode_zero_shot_agent_ | 65 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.0 pp, 8.0 pp] |  |
| SciCode | 20–21 | deepseek_v3default__scicode_zero_shot_agent_ | o3_2025_04_16default__hal_generalist | 65 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.0 pp, 8.0 pp] |  |
| SciCode | 21–22 | o3_2025_04_16default__hal_generalist | o4_mini_2025_04_16default__tool_calling_agent | 65 | 2 | 2 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.0 pp, 8.0 pp] |  |
| SciCode | 22–23 | o4_mini_2025_04_16default__tool_calling_agent | o4_mini_2025_04_16high__hal_generalist | 64 | 1 | 0 | 1.51 pp | 1.0000 | 1.0000 | 1.0000 | [-8.3 pp, 4.2 pp] |  |
| SciCode | 23–24 | o4_mini_2025_04_16high__hal_generalist | claude_sonnet_4_5high__tool_calling_agent | 64 | 1 | 1 | 0.02 pp | 1.0000 | 1.0000 | 1.0000 | [-7.0 pp, 7.0 pp] |  |
| SciCode | 24–25 | claude_sonnet_4_5high__tool_calling_agent | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | 65 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-6.9 pp, 6.9 pp] |  |
| SciCode | 25–26 | gemini_2_0_flashdefault__scicode_zero_shot_agent_ | gemini_2_0_flashdefault__tool_calling_agent | 65 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.6 pp, 5.6 pp] |  |
| SciCode | 26–27 | gemini_2_0_flashdefault__tool_calling_agent | gpt_4_1_2025_04_14default__hal_generalist | 65 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-6.9 pp, 6.9 pp] |  |
| SciCode | 27–28 | gpt_4_1_2025_04_14default__hal_generalist | gpt_4_1_2025_04_14default__tool_calling_agent | 65 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-6.9 pp, 6.9 pp] |  |
| SciCode | 28–29 | gpt_4_1_2025_04_14default__tool_calling_agent | o4_mini_2025_04_16default__hal_generalist | 65 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-6.9 pp, 6.9 pp] |  |
| SciCode | 29–30 | o4_mini_2025_04_16default__hal_generalist | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | 65 | 0 | 1 | 1.54 pp | 1.0000 | 1.0000 | 1.0000 | [-4.1 pp, 8.2 pp] |  |
| SciCode | 30–31 | claude_3_7_sonnet_20250219default__scicode_zero_shot_agent_ | claude_haiku_4_5default__tool_calling_agent | 65 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.6 pp, 5.6 pp] |  |
| SciCode | 31–32 | claude_haiku_4_5default__tool_calling_agent | deepseek_r1default__hal_generalist | 65 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.6 pp, 5.6 pp] |  |
| SciCode | 32–33 | deepseek_r1default__hal_generalist | deepseek_r1default__scicode_zero_shot_agent_ | 64 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.7 pp, 5.7 pp] |  |
| SciCode | 33–34 | deepseek_r1default__scicode_zero_shot_agent_ | deepseek_r1default__tool_calling_agent | 64 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.7 pp, 5.7 pp] |  |
| SciCode | 34–35 | deepseek_r1default__tool_calling_agent | deepseek_v3default__hal_generalist | 64 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.7 pp, 5.7 pp] |  |
| SciCode | 35–36 | deepseek_v3default__hal_generalist | deepseek_v3default__tool_calling_agent | 64 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.7 pp, 5.7 pp] |  |
| SciCode | 36–37 | deepseek_v3default__tool_calling_agent | gemini_2_0_flashdefault__hal_generalist | 64 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.7 pp, 5.7 pp] |  |
| ScienceAgentBench | 1–2 | o3_2025_04_16medium__sab_selfdebug | claude_3_7_sonnet_20250219high__sab_selfdebug | 102 | 7 | 10 | 2.94 pp | 0.6291 | 1.0000 | 0.7929 | [-5.4 pp, 11.5 pp] |  |
| ScienceAgentBench | 2–3 | claude_3_7_sonnet_20250219high__sab_selfdebug | claude_sonnet_4_5_20250929high__sab_selfdebug | 102 | 12 | 12 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-9.8 pp, 9.8 pp] |  |
| ScienceAgentBench | 3–4 | claude_sonnet_4_5_20250929high__sab_selfdebug | gpt_5_2025_08_07medium__sab_selfdebug | 102 | 12 | 12 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-9.8 pp, 9.8 pp] |  |
| ScienceAgentBench | 4–5 | gpt_5_2025_08_07medium__sab_selfdebug | claude_sonnet_4_5_20250929default__sab_selfdebug | 102 | 12 | 13 | 0.98 pp | 1.0000 | 1.0000 | 1.0000 | [-9.0 pp, 10.9 pp] |  |
| ScienceAgentBench | 5–6 | claude_sonnet_4_5_20250929default__sab_selfdebug | claude_opus_4_1_20250805default__sab_selfdebug | 102 | 9 | 11 | 1.96 pp | 0.8238 | 1.0000 | 0.9242 | [-7.0 pp, 11.0 pp] |  |
| ScienceAgentBench | 6–7 | claude_opus_4_1_20250805default__sab_selfdebug | o4_mini_2025_04_16high__sab_selfdebug | 102 | 14 | 14 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-10.4 pp, 10.4 pp] |  |
| ScienceAgentBench | 7–8 | o4_mini_2025_04_16high__sab_selfdebug | o4_mini_2025_04_16low__sab_selfdebug | 102 | 12 | 12 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-9.8 pp, 9.8 pp] |  |
| ScienceAgentBench | 8–9 | o4_mini_2025_04_16low__sab_selfdebug | claude_opus_4_1_20250805high__sab_selfdebug | 102 | 13 | 14 | 0.98 pp | 1.0000 | 1.0000 | 1.0000 | [-9.3 pp, 11.3 pp] |  |
| ScienceAgentBench | 9–10 | claude_opus_4_1_20250805high__sab_selfdebug | claude_3_7_sonnet_20250219low__sab_selfdebug | 102 | 13 | 14 | 0.98 pp | 1.0000 | 1.0000 | 1.0000 | [-9.3 pp, 11.3 pp] |  |
| ScienceAgentBench | 10–11 | claude_3_7_sonnet_20250219low__sab_selfdebug | gpt_4_1_2025_04_14default__sab_selfdebug | 102 | 12 | 11 | 0.98 pp | 1.0000 | 1.0000 | 1.0000 | [-10.6 pp, 8.6 pp] |  |
| ScienceAgentBench | 11–12 | gpt_4_1_2025_04_14default__sab_selfdebug | claude_haiku_4_5_20251001high__sab_selfdebug | 102 | 9 | 10 | 0.98 pp | 1.0000 | 1.0000 | 1.0000 | [-7.8 pp, 9.9 pp] |  |
| ScienceAgentBench | 12–13 | claude_haiku_4_5_20251001high__sab_selfdebug | deepseek_r1default__sab_selfdebug | 102 | 10 | 10 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-9.0 pp, 9.0 pp] |  |
| ScienceAgentBench | 13–14 | deepseek_r1default__sab_selfdebug | claude_3_7_sonnet_20250219default__sab_selfdebug | 102 | 14 | 15 | 0.98 pp | 1.0000 | 1.0000 | 1.0000 | [-9.6 pp, 11.6 pp] |  |
| ScienceAgentBench | 14–15 | claude_3_7_sonnet_20250219default__sab_selfdebug | o4_mini_2025_04_16high__hal_generalist | 102 | 16 | 15 | 0.98 pp | 1.0000 | 1.0000 | 1.0000 | [-11.9 pp, 9.9 pp] |  |
| ScienceAgentBench | 15–16 | o4_mini_2025_04_16high__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 102 | 10 | 8 | 1.96 pp | 0.8145 | 1.0000 | 0.9242 | [-10.7 pp, 6.6 pp] |  |
| ScienceAgentBench | 16–17 | o4_mini_2025_04_16low__hal_generalist | claude_haiku_4_5_20251001default__sab_selfdebug | 102 | 11 | 12 | 0.98 pp | 1.0000 | 1.0000 | 1.0000 | [-8.6 pp, 10.6 pp] |  |
| ScienceAgentBench | 17–18 | claude_haiku_4_5_20251001default__sab_selfdebug | gemini_2_5_pro_preview_03_25default__sab_selfdebug | 102 | 11 | 11 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-9.4 pp, 9.4 pp] |  |
| ScienceAgentBench | 18–19 | gemini_2_5_pro_preview_03_25default__sab_selfdebug | claude_3_7_sonnet_20250219high__hal_generalist | 102 | 11 | 12 | 0.98 pp | 1.0000 | 1.0000 | 1.0000 | [-8.6 pp, 10.6 pp] |  |
| ScienceAgentBench | 19–20 | claude_3_7_sonnet_20250219high__hal_generalist | deepseek_v3default__sab_selfdebug | 102 | 12 | 10 | 1.96 pp | 0.8318 | 1.0000 | 0.9242 | [-11.4 pp, 7.4 pp] |  |
| ScienceAgentBench | 20–21 | deepseek_v3default__sab_selfdebug | gemini_2_0_flashdefault__sab_selfdebug | 102 | 6 | 3 | 2.94 pp | 0.5078 | 1.0000 | 0.7074 | [-9.8 pp, 3.3 pp] |  |
| ScienceAgentBench | 21–22 | gemini_2_0_flashdefault__sab_selfdebug | claude_3_7_sonnet_20250219default__hal_generalist | 102 | 6 | 8 | 1.96 pp | 0.7905 | 1.0000 | 0.9157 | [-5.7 pp, 9.9 pp] |  |
| ScienceAgentBench | 22–23 | claude_3_7_sonnet_20250219default__hal_generalist | o3_2025_04_16default__hal_generalist | 102 | 8 | 7 | 0.98 pp | 1.0000 | 1.0000 | 1.0000 | [-9.1 pp, 7.0 pp] |  |
| ScienceAgentBench | 23–24 | o3_2025_04_16default__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 102 | 4 | 7 | 2.94 pp | 0.5488 | 1.0000 | 0.7221 | [-3.9 pp, 10.3 pp] |  |
| ScienceAgentBench | 24–25 | gpt_4_1_2025_04_14default__hal_generalist | deepseek_v3default__hal_generalist | 102 | 1 | 7 | 5.88 pp | 0.0703 | 1.0000 | 0.1648 | [0.6 pp, 12.7 pp] |  |
| SWE-bench Verified Mini | 1–2 | claude_sonnet_4_5_20250929default__sweagent | claude_opus_4_1_20250805default__sweagent | 50 | 4 | 7 | 6.00 pp | 0.5488 | 1.0000 | 0.6534 | [-7.8 pp, 20.0 pp] |  |
| SWE-bench Verified Mini | 2–3 | claude_opus_4_1_20250805default__sweagent | gpt_5_2025_08_07default__sweagent | 50 | 5 | 4 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-15.1 pp, 10.9 pp] |  |
| SWE-bench Verified Mini | 3–4 | gpt_5_2025_08_07default__sweagent | claude_opus_4_1_20250805high__hal_generalist | 50 | 3 | 7 | 8.00 pp | 0.3438 | 1.0000 | 0.4232 | [-5.0 pp, 21.6 pp] |  |
| SWE-bench Verified Mini | 4–5 | claude_opus_4_1_20250805high__hal_generalist | o3_2025_04_16default__sweagent | 47 | 7 | 5 | 0.68 pp | 0.7744 | 1.0000 | 0.8561 | [-19.6 pp, 11.0 pp] |  |
| SWE-bench Verified Mini | 5–6 | o3_2025_04_16default__sweagent | claude_opus_4_1_20250805default__hal_generalist | 47 | 8 | 8 | 3.32 pp | 1.0000 | 1.0000 | 1.0000 | [-17.2 pp, 17.2 pp] |  |
| SWE-bench Verified Mini | 6–7 | claude_opus_4_1_20250805default__hal_generalist | claude_haiku_4_5_20251001high__hal_generalist | 50 | 5 | 9 | 8.00 pp | 0.4240 | 1.0000 | 0.5084 | [-7.2 pp, 23.2 pp] |  |
| SWE-bench Verified Mini | 7–8 | claude_haiku_4_5_20251001high__hal_generalist | claude_sonnet_4_5_20250929high__hal_generalist | 50 | 9 | 7 | 4.00 pp | 0.8036 | 1.0000 | 0.8824 | [-20.1 pp, 12.2 pp] |  |
| SWE-bench Verified Mini | 8–9 | claude_sonnet_4_5_20250929high__hal_generalist | claude_3_7_sonnet_20250219high__hal_generalist | 50 | 7 | 8 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-13.8 pp, 17.8 pp] |  |
| SWE-bench Verified Mini | 9–10 | claude_3_7_sonnet_20250219high__hal_generalist | claude_opus_4_20250514default__hal_generalist | 50 | 7 | 5 | 4.00 pp | 0.7744 | 1.0000 | 0.8561 | [-18.5 pp, 10.4 pp] |  |
| SWE-bench Verified Mini | 10–11 | claude_opus_4_20250514default__hal_generalist | claude_sonnet_4_5_20250929default__hal_generalist | 50 | 6 | 6 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.5 pp, 14.5 pp] |  |
| SWE-bench Verified Mini | 11–12 | claude_sonnet_4_5_20250929default__hal_generalist | claude_opus_4_20250514high__hal_generalist | 50 | 6 | 8 | 4.00 pp | 0.7905 | 1.0000 | 0.8709 | [-11.3 pp, 19.3 pp] |  |
| SWE-bench Verified Mini | 12–13 | claude_opus_4_20250514high__hal_generalist | claude_3_7_sonnet_20250219default__hal_generalist | 49 | 5 | 7 | 3.47 pp | 0.7744 | 1.0000 | 0.8561 | [-10.6 pp, 18.8 pp] |  |
| SWE-bench Verified Mini | 13–14 | claude_3_7_sonnet_20250219default__hal_generalist | claude_haiku_4_5_20251001default__hal_generalist | 48 | 7 | 6 | 2.04 pp | 1.0000 | 1.0000 | 1.0000 | [-17.6 pp, 13.4 pp] |  |
| SWE-bench Verified Mini | 14–15 | claude_haiku_4_5_20251001default__hal_generalist | claude_haiku_4_5default__hal_generalist | 49 | 7 | 7 | 0.49 pp | 1.0000 | 1.0000 | 1.0000 | [-15.7 pp, 15.7 pp] |  |
| SWE-bench Verified Mini | 15–16 | claude_haiku_4_5default__hal_generalist | gpt_5_2025_08_07medium__hal_generalist | 50 | 7 | 2 | 10.00 pp | 0.1797 | 1.0000 | 0.2433 | [-23.1 pp, 2.1 pp] |  |
| SWE-bench Verified Mini | 16–17 | gpt_5_2025_08_07medium__hal_generalist | deepseek_v3default__hal_generalist | 50 | 3 | 5 | 4.00 pp | 0.7266 | 1.0000 | 0.8199 | [-8.2 pp, 16.7 pp] |  |
| SWE-bench Verified Mini | 17–18 | deepseek_v3default__hal_generalist | deepseek_r1default__hal_generalist | 50 | 2 | 4 | 4.00 pp | 0.6875 | 1.0000 | 0.7785 | [-7.0 pp, 15.7 pp] |  |
| SWE-bench Verified Mini | 18–19 | deepseek_r1default__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 3 | 3 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-11.4 pp, 11.4 pp] |  |
| SWE-bench Verified Mini | 19–20 | o4_mini_2025_04_16low__hal_generalist | gemini_2_0_flashdefault__hal_generalist | 50 | 1 | 3 | 4.00 pp | 0.6250 | 1.0000 | 0.7127 | [-5.4 pp, 14.6 pp] |  |
| SWE-bench Verified Mini | 20–21 | gemini_2_0_flashdefault__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.8 pp, 8.8 pp] |  |
| SWE-bench Verified Mini | 21–22 | gpt_4_1_2025_04_14default__hal_generalist | gpt_4o_2024_11_20default__hal_generalist | 50 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.8 pp, 8.8 pp] |  |
| SWE-bench Verified Mini | 22–23 | gpt_4o_2024_11_20default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 1 | 1 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.8 pp, 8.8 pp] |  |
| SWE-bench Verified Mini | 23–24 | o4_mini_2025_04_16high__hal_generalist | o3_2025_04_16medium__hal_generalist | 50 | 0 | 1 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-5.3 pp, 10.5 pp] |  |
| SWE-bench Verified Mini | 24–25 | o3_2025_04_16medium__hal_generalist | o3_mini_2025_01_31high__hal_generalist | 50 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-7.1 pp, 7.1 pp] |  |
| SWE-bench Verified Mini | 25–26 | o3_mini_2025_01_31high__hal_generalist | o3_mini_2025_01_31low__hal_generalist | 50 | 0 | 0 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-7.1 pp, 7.1 pp] |  |
| tau-bench Airline | 1–2 | claude_opus_4_20250514high__taubench_fewshot | claude_opus_4_1high__taubench_fewshot | 50 | 6 | 8 | 4.00 pp | 0.7905 | 1.0000 | 0.9511 | [-11.3 pp, 19.3 pp] |  |
| tau-bench Airline | 2–3 | claude_opus_4_1high__taubench_fewshot | o4_mini_2025_04_16high__taubench_fewshot | 50 | 6 | 5 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-16.1 pp, 12.0 pp] |  |
| tau-bench Airline | 3–4 | o4_mini_2025_04_16high__taubench_fewshot | claude_3_7_sonnet_20250219default__hal_generalist | 50 | 8 | 10 | 4.00 pp | 0.8145 | 1.0000 | 0.9511 | [-13.1 pp, 20.9 pp] |  |
| tau-bench Airline | 4–5 | claude_3_7_sonnet_20250219default__hal_generalist | claude_opus_4_20250514default__taubench_fewshot | 50 | 12 | 12 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-19.2 pp, 19.2 pp] |  |
| tau-bench Airline | 5–6 | claude_opus_4_20250514default__taubench_fewshot | gpt_4_1_2025_04_14default__taubench_fewshot | 50 | 8 | 8 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-16.2 pp, 16.2 pp] |  |
| tau-bench Airline | 6–7 | gpt_4_1_2025_04_14default__taubench_fewshot | o4_mini_2025_04_16high__taubench_toolcalling | 50 | 7 | 7 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-15.4 pp, 15.4 pp] |  |
| tau-bench Airline | 7–8 | o4_mini_2025_04_16high__taubench_toolcalling | claude_opus_4_1default__hal_generalist | 50 | 8 | 9 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.6 pp, 18.6 pp] |  |
| tau-bench Airline | 8–9 | claude_opus_4_1default__hal_generalist | claude_opus_4_1default__taubench_fewshot | 50 | 13 | 13 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-19.9 pp, 19.9 pp] |  |
| tau-bench Airline | 9–10 | claude_opus_4_1default__taubench_fewshot | o3_2025_04_16medium__taubench_toolcalling | 50 | 8 | 8 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-16.2 pp, 16.2 pp] |  |
| tau-bench Airline | 10–11 | o3_2025_04_16medium__taubench_toolcalling | claude_3_7_sonnethigh__taubench_toolcalling | 50 | 9 | 10 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-15.4 pp, 19.3 pp] |  |
| tau-bench Airline | 11–12 | claude_3_7_sonnethigh__taubench_toolcalling | claude_opus_4_1high__taubench_toolcalling | 50 | 9 | 9 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-17.0 pp, 17.0 pp] |  |
| tau-bench Airline | 12–13 | claude_opus_4_1high__taubench_toolcalling | gpt_5high__taubench_fewshot | 50 | 4 | 4 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.5 pp, 12.5 pp] |  |
| tau-bench Airline | 13–14 | gpt_5high__taubench_fewshot | claude_opus_4_1default__taubench_toolcalling | 50 | 6 | 7 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 16.9 pp] |  |
| tau-bench Airline | 14–15 | claude_opus_4_1default__taubench_toolcalling | gpt_5minimal__taubench_fewshot | 50 | 7 | 7 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-15.4 pp, 15.4 pp] |  |
| tau-bench Airline | 15–16 | gpt_5minimal__taubench_fewshot | gpt_5_2025_08_07medium__taubench_toolcalling | 50 | 8 | 9 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.6 pp, 18.6 pp] |  |
| tau-bench Airline | 16–17 | gpt_5_2025_08_07medium__taubench_toolcalling | o3_2025_04_16default__taubench_fewshot | 50 | 6 | 6 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.5 pp, 14.5 pp] |  |
| tau-bench Airline | 17–18 | o3_2025_04_16default__taubench_fewshot | o4_mini_2025_04_16low__taubench_fewshot | 50 | 7 | 7 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-15.4 pp, 15.4 pp] |  |
| tau-bench Airline | 18–19 | o4_mini_2025_04_16low__taubench_fewshot | deepseek_chatdefault__taubench_toolcalling | 49 | 6 | 7 | 3.10 pp | 1.0000 | 1.0000 | 1.0000 | [-13.2 pp, 17.3 pp] |  |
| tau-bench Airline | 19–20 | deepseek_chatdefault__taubench_toolcalling | claude_3_7_sonnet_20250219high__hal_generalist | 49 | 9 | 10 | 0.90 pp | 1.0000 | 1.0000 | 1.0000 | [-15.7 pp, 19.7 pp] |  |
| tau-bench Airline | 20–21 | claude_3_7_sonnet_20250219high__hal_generalist | claude_3_7_sonnetdefault__taubench_toolcalling | 50 | 10 | 10 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-17.8 pp, 17.8 pp] |  |
| tau-bench Airline | 21–22 | claude_3_7_sonnetdefault__taubench_toolcalling | claude_opus_4_20250514default__hal_generalist | 50 | 11 | 11 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-18.5 pp, 18.5 pp] |  |
| tau-bench Airline | 22–23 | claude_opus_4_20250514default__hal_generalist | claude_opus_4_20250514high__hal_generalist | 50 | 11 | 11 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-18.5 pp, 18.5 pp] |  |
| tau-bench Airline | 23–24 | claude_opus_4_20250514high__hal_generalist | gemini_2_0_flashdefault__taubench_fewshot | 50 | 11 | 11 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-18.5 pp, 18.5 pp] |  |
| tau-bench Airline | 24–25 | gemini_2_0_flashdefault__taubench_fewshot | o3_2025_04_03default__taubench_fewshot | 50 | 12 | 12 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-19.2 pp, 19.2 pp] |  |
| tau-bench Airline | 25–26 | o3_2025_04_03default__taubench_fewshot | o3_mini_2025_01_31high__taubench_fewshot | 50 | 13 | 11 | 4.00 pp | 0.8388 | 1.0000 | 0.9541 | [-23.0 pp, 15.3 pp] |  |
| tau-bench Airline | 26–27 | o3_mini_2025_01_31high__taubench_fewshot | gpt_5minimal__hal_generalist | 50 | 9 | 10 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-15.4 pp, 19.3 pp] |  |
| tau-bench Airline | 27–28 | gpt_5minimal__hal_generalist | deepseek_r1default__taubench_fewshot | 50 | 10 | 11 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-16.2 pp, 20.1 pp] |  |
| tau-bench Airline | 28–29 | deepseek_r1default__taubench_fewshot | deepseek_r1default__taubench_toolcalling | 50 | 6 | 6 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.5 pp, 14.5 pp] |  |
| tau-bench Airline | 29–30 | deepseek_r1default__taubench_toolcalling | gpt_4_1_2025_04_14default__taubench_toolcalling | 50 | 8 | 8 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-16.2 pp, 16.2 pp] |  |
| tau-bench Airline | 30–31 | gpt_4_1_2025_04_14default__taubench_toolcalling | o4_mini_2025_04_16low__taubench_toolcalling | 50 | 7 | 7 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-15.4 pp, 15.4 pp] |  |
| tau-bench Airline | 31–32 | o4_mini_2025_04_16low__taubench_toolcalling | deepseek_v3default__taubench_fewshot | 50 | 7 | 8 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-13.8 pp, 17.8 pp] |  |
| tau-bench Airline | 32–33 | deepseek_v3default__taubench_fewshot | claude_opus_4_1high__hal_generalist | 50 | 6 | 7 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 16.9 pp] |  |
| tau-bench Airline | 33–34 | claude_opus_4_1high__hal_generalist | gpt_5high__hal_generalist | 50 | 9 | 8 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-18.6 pp, 14.6 pp] |  |
| tau-bench Airline | 34–35 | gpt_5high__hal_generalist | gemini_2_0_flash_001high__taubench_toolcalling | 50 | 8 | 9 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.6 pp, 18.6 pp] |  |
| tau-bench Airline | 35–36 | gemini_2_0_flash_001high__taubench_toolcalling | gemini_2_0_flashdefault__hal_generalist | 50 | 12 | 9 | 6.00 pp | 0.6636 | 1.0000 | 0.8427 | [-23.9 pp, 12.2 pp] |  |
| tau-bench Airline | 36–37 | gemini_2_0_flashdefault__hal_generalist | o4_mini_2025_04_16low__hal_generalist | 50 | 6 | 6 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-14.5 pp, 14.5 pp] |  |
| tau-bench Airline | 37–38 | o4_mini_2025_04_16low__hal_generalist | o3_2025_04_16default__hal_generalist | 50 | 6 | 7 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.9 pp, 16.9 pp] |  |
| tau-bench Airline | 38–39 | o3_2025_04_16default__hal_generalist | deepseek_v3default__hal_generalist | 50 | 7 | 8 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-13.8 pp, 17.8 pp] |  |
| tau-bench Airline | 39–40 | deepseek_v3default__hal_generalist | o4_mini_2025_04_16high__hal_generalist | 50 | 7 | 7 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-15.4 pp, 15.4 pp] |  |
| tau-bench Airline | 40–41 | o4_mini_2025_04_16high__hal_generalist | gpt_4_1_2025_04_14default__hal_generalist | 50 | 5 | 6 | 2.00 pp | 1.0000 | 1.0000 | 1.0000 | [-12.0 pp, 16.1 pp] |  |
| tau-bench Airline | 41–42 | gpt_4_1_2025_04_14default__hal_generalist | deepseek_r1default__hal_generalist | 50 | 3 | 6 | 6.00 pp | 0.5078 | 1.0000 | 0.7203 | [-6.6 pp, 19.2 pp] |  |
| USACO | 1–2 | gpt_5_2025_08_07default__usaco_episodic_semantic | o4_mini_2025_04_16high__usaco_episodic_semantic | 307 | 49 | 13 | 11.73 pp | 0.0000 | 0.0001 | 0.0000 | [-16.8 pp, -6.9 pp] | yes |
| USACO | 2–3 | o4_mini_2025_04_16high__usaco_episodic_semantic | o3_mini_2025_01_31high__usaco_episodic_semantic | 307 | 13 | 38 | 8.14 pp | 0.0006 | 0.0040 | 0.0009 | [3.7 pp, 12.9 pp] | yes |
| USACO | 3–4 | o3_mini_2025_01_31high__usaco_episodic_semantic | claude_opus_4_1default__usaco_episodic_semantic | 307 | 27 | 32 | 1.63 pp | 0.6029 | 0.8709 | 0.6380 | [-3.3 pp, 6.6 pp] |  |
| USACO | 4–5 | claude_opus_4_1default__usaco_episodic_semantic | o3_2025_04_16default__usaco_episodic_semantic | 307 | 45 | 39 | 1.95 pp | 0.5856 | 0.8709 | 0.6270 | [-7.9 pp, 3.9 pp] |  |
| USACO | 5–6 | o3_2025_04_16default__usaco_episodic_semantic | gpt_4_1_2025_04_14default__usaco_episodic_semantic | 307 | 31 | 35 | 1.30 pp | 0.7122 | 0.8888 | 0.7365 | [-4.0 pp, 6.6 pp] |  |
| USACO | 6–7 | gpt_4_1_2025_04_14default__usaco_episodic_semantic | deepseek_v3default__usaco_episodic_semantic | 307 | 13 | 31 | 5.86 pp | 0.0096 | 0.0414 | 0.0126 | [1.7 pp, 10.3 pp] | yes |
| USACO | 7–8 | deepseek_v3default__usaco_episodic_semantic | deepseek_r1default__usaco_episodic_semantic | 306 | 24 | 26 | 0.85 pp | 0.8877 | 0.9617 | 0.8976 | [-4.0 pp, 5.3 pp] |  |
| USACO | 8–9 | deepseek_r1default__usaco_episodic_semantic | o3_mini_2025_01_31low__usaco_episodic_semantic | 306 | 31 | 22 | 3.06 pp | 0.2717 | 0.7064 | 0.3052 | [-7.7 pp, 1.8 pp] |  |
| USACO | 9–10 | o3_mini_2025_01_31low__usaco_episodic_semantic | o4_mini_2025_04_16low__usaco_episodic_semantic | 307 | 24 | 11 | 4.23 pp | 0.0410 | 0.1331 | 0.0518 | [-8.3 pp, -0.5 pp] |  |
| USACO | 10–11 | o4_mini_2025_04_16low__usaco_episodic_semantic | claude_3_7_sonnet_20250219default__usaco_episodic_semantic | 307 | 24 | 29 | 1.63 pp | 0.5831 | 0.8709 | 0.6270 | [-3.1 pp, 6.4 pp] |  |
| USACO | 11–12 | claude_3_7_sonnet_20250219default__usaco_episodic_semantic | gemini_2_0_flashdefault__usaco_episodic_semantic | 307 | 35 | 28 | 2.28 pp | 0.4500 | 0.8709 | 0.4933 | [-7.5 pp, 2.8 pp] |  |
| USACO | 12–13 | gemini_2_0_flashdefault__usaco_episodic_semantic | claude_3_7_sonnet_20250219high__usaco_episodic_semantic | 307 | 37 | 38 | 0.33 pp | 1.0000 | 1.0000 | 1.0000 | [-5.3 pp, 5.9 pp] |  |
| USACO | 13–14 | claude_3_7_sonnet_20250219high__usaco_episodic_semantic | gpt_4_1_2025_04_14default__hal_generalist | 307 | 47 | 43 | 1.30 pp | 0.7520 | 0.8888 | 0.7689 | [-7.4 pp, 4.8 pp] |  |


## Every adjacent pair (Harbor)

| benchmark | ranks | upper | lower | n_shared | n10 (upper only) | n01 (lower only) | gap | p | q adjacent | q all pairs | Tango 95% (lower − upper) | separable (primary) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Harbor Index (pooled 82-task panel) | 1–2 | GPT-5.5__codex | GPT-5.5__terminus-2 | 82 | 10 | 6 | 4.88 pp | 0.4545 | 1.0000 | 0.7813 | [-15.1 pp, 5.1 pp] |  |
| Harbor Index (pooled 82-task panel) | 2–3 | GPT-5.5__terminus-2 | Opus 4.8__claude-code | 82 | 13 | 12 | 1.22 pp | 1.0000 | 1.0000 | 1.0000 | [-13.5 pp, 11.0 pp] |  |
| Harbor Index (pooled 82-task panel) | 3–4 | Opus 4.8__claude-code | Opus 4.8__terminus-2 | 82 | 10 | 10 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-11.1 pp, 11.1 pp] |  |
| Harbor Index (pooled 82-task panel) | 4–5 | Opus 4.8__terminus-2 | Gemini 3.1__gemini-cli | 82 | 10 | 14 | 4.88 pp | 0.5413 | 1.0000 | 0.8717 | [-7.1 pp, 16.9 pp] |  |
| Harbor Index (pooled 82-task panel) | 5–6 | Gemini 3.1__gemini-cli | GLM 5.2__claude-code | 82 | 9 | 12 | 3.66 pp | 0.6636 | 1.0000 | 0.9712 | [-7.7 pp, 15.0 pp] |  |
| Harbor Index (pooled 82-task panel) | 6–7 | GLM 5.2__claude-code | Gemini 3.1__terminus-2 | 82 | 9 | 7 | 2.44 pp | 0.8036 | 1.0000 | 0.9836 | [-12.7 pp, 7.6 pp] |  |
| Harbor Index (pooled 82-task panel) | 7–8 | Gemini 3.1__terminus-2 | Kimi K2.6__claude-code | 82 | 7 | 6 | 1.22 pp | 1.0000 | 1.0000 | 1.0000 | [-10.6 pp, 8.1 pp] |  |
| Harbor Index (pooled 82-task panel) | 8–9 | Kimi K2.6__claude-code | GLM 5.2__terminus-2 | 82 | 6 | 7 | 1.22 pp | 1.0000 | 1.0000 | 1.0000 | [-8.1 pp, 10.6 pp] |  |
| Harbor Index (pooled 82-task panel) | 9–10 | GLM 5.2__terminus-2 | Kimi K2.6__terminus-2 | 82 | 6 | 6 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-9.1 pp, 9.1 pp] |  |
| Harbor Index (pooled 82-task panel) | 10–11 | Kimi K2.6__terminus-2 | MiniMax M3__claude-code | 82 | 7 | 7 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-9.6 pp, 9.6 pp] |  |
| Harbor Index (pooled 82-task panel) | 11–12 | MiniMax M3__claude-code | DeepSeek V4__terminus-2 | 82 | 6 | 7 | 1.22 pp | 1.0000 | 1.0000 | 1.0000 | [-8.1 pp, 10.6 pp] |  |
| Harbor Index (pooled 82-task panel) | 12–13 | DeepSeek V4__terminus-2 | MiMo V2.5__claude-code | 82 | 5 | 4 | 1.22 pp | 1.0000 | 1.0000 | 1.0000 | [-9.5 pp, 6.9 pp] |  |
| Harbor Index (pooled 82-task panel) | 13–14 | MiMo V2.5__claude-code | MiMo V2.5__terminus-2 | 82 | 4 | 4 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-7.9 pp, 7.9 pp] |  |
| Harbor Index (pooled 82-task panel) | 14–15 | MiMo V2.5__terminus-2 | MiniMax M3__terminus-2 | 82 | 5 | 5 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.5 pp, 8.5 pp] |  |
| Harbor Index (pooled 82-task panel) | 15–16 | MiniMax M3__terminus-2 | Qwen3.7__claude-code | 82 | 5 | 5 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-8.5 pp, 8.5 pp] |  |
| Harbor Index (pooled 82-task panel) | 16–17 | Qwen3.7__claude-code | Qwen3.7__terminus-2 | 82 | 3 | 3 | 0.00 pp | 1.0000 | 1.0000 | 1.0000 | [-7.2 pp, 7.2 pp] |  |
| Harbor Index (pooled 82-task panel) | 17–18 | Qwen3.7__terminus-2 | DeepSeek V4__claude-code | 82 | 2 | 4 | 2.44 pp | 0.6875 | 1.0000 | 0.9712 | [-4.3 pp, 9.9 pp] |  |


## Rank ranges (exploratory, not pre-registered)

**Exploratory. Not pre-registered.** This is a new view of the pre-registered all-pairs tests, not a new result: no test is rerun, no existing verdict, table or figure changes (DEVIATIONS.md E1 to E7). For each board, the printed ranking is the read's own (pass rate over the tasks a system has an outcome for, exact ties alphabetical by slug). System X is *clearly better* than Y when the pair is separable in the board's all-pairs family and X is the higher of the two on their shared tasks. Then for each system: best rank = 1 + the number of systems clearly better than it; worst rank = K − the number of systems it is clearly better than; width = worst − best (0 means the range is a single rank). Primary: separable = BH q < 0.05 over all K(K−1)/2 pairs, earliest run per replicated cell. Sensitivities: the latest run per replicated cell; uncorrected exact McNemar p ≤ 0.05 in place of BH (the loosest reading, so its ranges are the narrowest, not a better one: about one in twenty pairs of equally good systems would clear it by chance).

### Primary: BH over all pairs, earliest run per replicated cell

| board | n_i | K | separable pairs | median width | max width | single-rank ranges | ranges covering rank 1 | printed rank outside own range |
|---|---|---|---|---|---|---|---|---|
| AssistantBench | 33 | 30 | 0 | 29 | 29 | 0 of 30 | 30 of 30 (100.0%) | 0 |
| CORE-Bench Hard | 45 | 56 | 521 | 37 | 51 | 0 of 56 | 2 of 56 (3.6%) | 0 |
| GAIA | 165 | 34 | 373 | 12 | 14 | 0 of 34 | 3 of 34 (8.8%) | 0 |
| Online-Mind2Web | 300 | 23 | 119 | 13 | 17 | 0 of 23 | 10 of 23 (43.5%) | 0 |
| SciCode | 65 | 37 | 0 | 36 | 36 | 0 of 37 | 37 of 37 (100.0%) | 0 |
| ScienceAgentBench | 102 | 25 | 92 | 19 | 21 | 0 of 25 | 15 of 25 (60.0%) | 0 |
| SWE-bench Verified Mini | 50 | 26 | 211 | 9 | 13 | 0 of 26 | 3 of 26 (11.5%) | 0 |
| tau-bench Airline | 50 | 42 | 204 | 33 | 38 | 0 of 42 | 24 of 42 (57.1%) | 0 |
| USACO | 307 | 14 | 71 | 3 | 5 | 2 of 14 | 1 of 14 (7.1%) | 0 |
| Harbor Index (pooled 82-task panel) | 82 | 18 | 35 | 13 | 17 | 0 of 18 | 6 of 18 (33.3%) | 0 |

### Sensitivity: BH over all pairs, latest run per replicated cell

| board | n_i | K | separable pairs | median width | max width | single-rank ranges | ranges covering rank 1 | printed rank outside own range |
|---|---|---|---|---|---|---|---|---|
| AssistantBench | 33 | 30 | 0 | 29 | 29 | 0 of 30 | 30 of 30 (100.0%) | 0 |
| CORE-Bench Hard | 45 | 56 | 548 | 37.5 | 49 | 0 of 56 | 3 of 56 (5.4%) | 0 |
| GAIA | 165 | 34 | 375 | 12 | 14 | 0 of 34 | 3 of 34 (8.8%) | 0 |
| Online-Mind2Web | 300 | 23 | 119 | 13 | 17 | 0 of 23 | 10 of 23 (43.5%) | 0 |
| SciCode | 65 | 37 | 0 | 36 | 36 | 0 of 37 | 37 of 37 (100.0%) | 0 |
| ScienceAgentBench | 102 | 25 | 92 | 19 | 21 | 0 of 25 | 15 of 25 (60.0%) | 0 |
| SWE-bench Verified Mini | 50 | 26 | 208 | 9 | 13 | 0 of 26 | 6 of 26 (23.1%) | 0 |
| tau-bench Airline | 50 | 42 | 204 | 33 | 38 | 0 of 42 | 24 of 42 (57.1%) | 0 |
| USACO | 307 | 14 | 72 | 3 | 5 | 2 of 14 | 1 of 14 (7.1%) | 0 |
| Harbor Index (pooled 82-task panel) | 82 | 18 | 35 | 13 | 17 | 0 of 18 | 6 of 18 (33.3%) | 0 |

### Sensitivity: uncorrected exact McNemar p ≤ 0.05, earliest run per replicated cell

| board | n_i | K | separable pairs | median width | max width | single-rank ranges | ranges covering rank 1 | printed rank outside own range |
|---|---|---|---|---|---|---|---|---|
| AssistantBench | 33 | 30 | 0 | 29 | 29 | 0 of 30 | 30 of 30 (100.0%) | 0 |
| CORE-Bench Hard | 45 | 56 | 665 | 31 | 45 | 1 of 56 | 1 of 56 (1.8%) | 0 |
| GAIA | 165 | 34 | 382 | 12 | 14 | 0 of 34 | 3 of 34 (8.8%) | 0 |
| Online-Mind2Web | 300 | 23 | 136 | 10 | 15 | 0 of 23 | 10 of 23 (43.5%) | 0 |
| SciCode | 65 | 37 | 16 | 36 | 36 | 0 of 37 | 29 of 37 (78.4%) | 0 |
| ScienceAgentBench | 102 | 25 | 119 | 17 | 19 | 0 of 25 | 13 of 25 (52.0%) | 0 |
| SWE-bench Verified Mini | 50 | 26 | 219 | 8.5 | 12 | 0 of 26 | 3 of 26 (11.5%) | 0 |
| tau-bench Airline | 50 | 42 | 292 | 30.5 | 34 | 0 of 42 | 18 of 42 (42.9%) | 0 |
| USACO | 307 | 14 | 72 | 3 | 4 | 2 of 14 | 1 of 14 (7.1%) | 0 |
| Harbor Index (pooled 82-task panel) | 82 | 18 | 53 | 12 | 15 | 0 of 18 | 5 of 18 (27.8%) | 0 |

Harbor Index has no replicated cells, so its latest-run table is its primary table.

### Printed rank outside its own range

No system's printed rank falls outside its own range, in any variant on any board. The separable pairs whose winner is printed below its loser (printed order against paired order) number 0 in all (primary: 0, latest: 0, uncorrected: 0); none moves a printed rank out of its range.

### SWE-bench Verified Mini, every system (primary, with the sensitivities beside)

| printed rank | system | solved / covered | pass rate | clearly better than it | it is clearly better than | best | worst | width | latest: best–worst | uncorrected: best–worst |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `claude_sonnet_4_5_20250929default__sweagent` | 36 / 50 | 72.0% | 0 | 23 | 1 | 3 | 2 | 1–6 (printed 2) | 1–3 (printed 1) |
| 2 | `claude_opus_4_1_20250805default__sweagent` | 33 / 50 | 66.0% | 0 | 20 | 1 | 6 | 5 | 1–6 (printed 1) | 1–6 (printed 2) |
| 3 | `gpt_5_2025_08_07default__sweagent` | 32 / 50 | 64.0% | 0 | 20 | 1 | 6 | 5 | 1–6 (printed 3) | 1–6 (printed 3) |
| 4 | `claude_opus_4_1_20250805high__hal_generalist` | 28 / 50 | 56.0% | 1 | 18 | 2 | 8 | 6 | 1–8 (printed 4) | 2–7 (printed 4) |
| 5 | `o3_2025_04_16default__sweagent` | 26 / 47 | 55.3% | 1 | 15 | 2 | 11 | 9 | 1–11 (printed 5) | 2–9 (printed 5) |
| 6 | `claude_opus_4_1_20250805default__hal_generalist` | 26 / 50 | 52.0% | 1 | 16 | 2 | 10 | 8 | 1–10 (printed 6) | 2–9 (printed 6) |
| 7 | `claude_haiku_4_5_20251001high__hal_generalist` | 22 / 50 | 44.0% | 3 | 14 | 4 | 12 | 8 | 4–12 (printed 7) | 4–12 (printed 7) |
| 8 | `claude_sonnet_4_5_20250929high__hal_generalist` | 20 / 50 | 40.0% | 3 | 11 | 4 | 15 | 11 | 4–15 (printed 8) | 5–14 (printed 8) |
| 9 | `claude_3_7_sonnet_20250219high__hal_generalist` | 19 / 50 | 38.0% | 4 | 11 | 5 | 15 | 10 | 5–15 (printed 9) | 5–15 (printed 9) |
| 10 | `claude_opus_4_20250514default__hal_generalist` | 17 / 50 | 34.0% | 4 | 11 | 5 | 15 | 10 | 5–15 (printed 10) | 7–15 (printed 10) |
| 11 | `claude_sonnet_4_5_20250929default__hal_generalist` | 17 / 50 | 34.0% | 5 | 11 | 6 | 15 | 9 | 6–15 (printed 11) | 7–15 (printed 11) |
| 12 | `claude_opus_4_20250514high__hal_generalist` | 15 / 50 | 30.0% | 6 | 10 | 7 | 16 | 9 | 7–16 (printed 12) | 7–15 (printed 12) |
| 13 | `claude_3_7_sonnet_20250219default__hal_generalist` | 13 / 49 | 26.5% | 7 | 9 | 8 | 17 | 9 | 8–17 (printed 13) | 8–16 (printed 13) |
| 14 | `claude_haiku_4_5_20251001default__hal_generalist` | 12 / 49 | 24.5% | 7 | 9 | 8 | 17 | 9 | 8–17 (printed 14) | 9–17 (printed 14) |
| 15 | `claude_haiku_4_5default__hal_generalist` | 12 / 50 | 24.0% | 7 | 8 | 8 | 18 | 10 | 8–18 (printed 15) | 8–17 (printed 15) |
| 16 | `gpt_5_2025_08_07medium__hal_generalist` | 7 / 50 | 14.0% | 11 | 5 | 12 | 21 | 9 | 12–21 (printed 16) | 13–21 (printed 16) |
| 17 | `deepseek_v3default__hal_generalist` | 5 / 50 | 10.0% | 12 | 0 | 13 | 26 | 13 | 13–26 (printed 17) | 14–26 (printed 17) |
| 18 | `deepseek_r1default__hal_generalist` | 3 / 50 | 6.0% | 15 | 0 | 16 | 26 | 10 | 16–26 (printed 18) | 16–26 (printed 18) |
| 19 | `o4_mini_2025_04_16low__hal_generalist` | 3 / 50 | 6.0% | 14 | 0 | 15 | 26 | 11 | 15–26 (printed 19) | 16–26 (printed 19) |
| 20 | `gemini_2_0_flashdefault__hal_generalist` | 1 / 50 | 2.0% | 15 | 0 | 16 | 26 | 10 | 16–26 (printed 20) | 16–26 (printed 20) |
| 21 | `gpt_4_1_2025_04_14default__hal_generalist` | 1 / 50 | 2.0% | 16 | 0 | 17 | 26 | 9 | 17–26 (printed 21) | 17–26 (printed 21) |
| 22 | `gpt_4o_2024_11_20default__hal_generalist` | 1 / 50 | 2.0% | 16 | 0 | 17 | 26 | 9 | 17–26 (printed 22) | 17–26 (printed 22) |
| 23 | `o4_mini_2025_04_16high__hal_generalist` | 1 / 50 | 2.0% | 15 | 0 | 16 | 26 | 10 | 16–26 (printed 23) | 16–26 (printed 23) |
| 24 | `o3_2025_04_16medium__hal_generalist` | 0 / 50 | 0.0% | 16 | 0 | 17 | 26 | 9 | 17–26 (printed 24) | 17–26 (printed 24) |
| 25 | `o3_mini_2025_01_31high__hal_generalist` | 0 / 50 | 0.0% | 16 | 0 | 17 | 26 | 9 | 17–26 (printed 25) | 17–26 (printed 25) |
| 26 | `o3_mini_2025_01_31low__hal_generalist` | 0 / 50 | 0.0% | 16 | 0 | 17 | 26 | 9 | 17–26 (printed 26) | 17–26 (printed 26) |

One CSV per board and variant: `results/rank_ranges/<variant>/<board>.csv`; summary `results/rank_ranges/summary.csv`; figures `figures/fig4_rank_ranges_<board>.svg` and `.png`.
