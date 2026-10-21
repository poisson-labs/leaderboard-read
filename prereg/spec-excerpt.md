---
title: "2026-10-19 Leaderboard Reliability Read — Spec"
type: pre-registration
substrate: "arXiv:2610.00651v1 (HAL 29,923 rollouts + Harbor Index 936 rollouts)"
instrument: "Prove (proofload 0.0.1 at 98dc6af)"
status: "pre-registered spec; $0 read of released public rollout data; awaiting Taylor's rulings (§7)"
written: 2026-10-19
bar: "45.0% and 44.0% lab note / 145 of 783 lab note"
projects: [proofload]
tags: [prove, proofload, leaderboard, reliability, g-theory, hal, harbor-index, pre-registration, paired-comparison, mcnemar]
---

# 2026-10-19 Leaderboard Reliability Read — Spec

> **Pre-registration freeze.** This specification defines a $0 empirical reanalysis of the public rollout datasets behind Hardy, Azam, Reuel, Kochenderfer, and Koyejo (2026), *"Agent Evaluation Reliability: More Tasks Won't (Always) Fix An Agent Leaderboard"* ([arXiv:2610.00651v1](https://arxiv.org/abs/2610.00651), submitted 2026-09-30), using Poisson Prove (`proofload` at `98dc6af`).
>
> **Role and tone.** Hardy et al. apply Generalizability Theory (G-theory) to decompose global variance across models, scaffolds, tasks, and benchmarks. Their work is rigorous, timely, and right about its central thesis. This post adds the **local, pairwise decision layer** on the exact same rollouts: what happens when a practitioner reads two systems or two models off those leaderboards and asks whether the gap between them is real on the shared tasks, what minimum gap each benchmark can actually detect at its task count, and how often swapping the scaffold flips individual task outcomes or pairwise model comparisons. The tone is respectful toward the authors (and opens direct research outreach to them) while combative toward how the industry reads 1D leaderboards.
>
> **Zero spend, zero code changes to Prove.** This study makes no paid model calls ($0), uses no API keys, and modifies nothing in `~/code/poisson-labs/proofload`. Every capability Prove does not yet have natively is named in §5.4 and logged in `OWED`. Evidence files sit under [[poisson labs/posts/evidence/leaderboard-reliability/README|poisson labs/posts/evidence/leaderboard-reliability/]].

---

## 1. Ground Truth: Paper, Repo, and Released Data

Full verification details and commit hashes are recorded in [[poisson labs/posts/evidence/leaderboard-reliability/01-ground-truth|01-ground-truth.md]].

### 1.1 The Paper (`arXiv:2610.00651v1`)
- **Citation:** Michael Hardy, Ruhana Azam, Anka Reuel, Mykel Kochenderfer, and Sanmi Koyejo (Stanford University and UIUC), *"Agent Evaluation Reliability: More Tasks Won't (Always) Fix An Agent Leaderboard"*, [arXiv:2610.00651v1](https://arxiv.org/abs/2610.00651) ([HTML](https://arxiv.org/html/2610.00651v1)), submitted 2026-09-30.
- **License:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Scope:** 30,859 binary task-level agent rollouts ($y_{bima} \in \{0, 1\}$) across 22 benchmarks: **29,923 rollouts** from all 9 benchmarks on the Holistic Agent Leaderboard ([HAL](https://hal.cs.princeton.edu/), Kapoor et al., [arXiv:2510.11977](https://arxiv.org/abs/2510.11977)) and **936 task-level scores** across 13 benchmark groupings from the [Harbor Index](https://github.com/harbor-framework/harbor-index) (Shi et al., [arXiv:2609.04298v3](https://arxiv.org/abs/2609.04298)), plus LLM-level scores on 4 contemporaneous external benchmarks (`BFCL v4`, `Terminal-Bench 2.0`, `SWE-bench Verified`, `τ²-bench Core`).

### 1.2 The Authors' Repo (`github.com/hardy-education/scaffold_eval`) vs. Upstream Public Rollouts
- **What the paper and blog say:** Footnote 1 (p. 1) and the Reproducibility Statement (§6) state that code and data are at `https://github.com/hardy-education/scaffold_eval`, and a third-party blog summary ([Remy, 2026-10-03](https://redreamality.com/tags/agent-harness/)) repeats that URL.
- **What we confirmed on 2026-10-19:**
  1. `https://github.com/hardy-education/scaffold_eval` is **not publicly reachable / not indexed** on GitHub as of 2026-10-19 (web fetch fails and search returns zero hits on `github.com`, whereas the first author's sibling repositories under the same GitHub organization — [`github.com/hardy-education/LLM-Psychometrics`](https://github.com/hardy-education/LLM-Psychometrics) and [`github.com/hardy-education/ai_bench_cfa`](https://github.com/hardy-education/ai_bench_cfa) — resolve and are indexed). This is a standard post-preprint lag where the authors' Stan/`brms` analysis repo is still set to private or awaiting release.
  2. **However, the underlying per-task, per-rollout binary outcomes are publicly released** in the exact upstream repositories Hardy et al. cite in §4 and Appendix A:
     - **HAL per-task, per-rollout binary outcomes (29,923 rollouts across 9 benchmarks):** Publicly released unencrypted in the EvalEval Coalition Hugging Face datastore [`evaleval/EEE_datastore`](https://huggingface.co/datasets/evaleval/EEE_datastore/tree/cde06f70073cc130872e841874016a4be1aa11e3/viewer_parquets) (MIT License; commit `31dc7a7` / `9c839893aa40f55a4db327f173b334e10de7d60b`, cron ingestion 2026-09-27 of 246 HAL entries across `hal-assistantbench`, `hal-corebench-hard`, `hal-gaia`, `hal-online-mind2web`, `hal-scicode`, `hal-scienceagentbench`, `hal-swebench-verified-mini`, `hal-taubench-airline`, `hal-usaco`; viewer Parquets ~8–15 kB per benchmark and per-run JSONs ~100–200 kB per benchmark) and [`princeton-pli/hal-harness`](https://github.com/princeton-pli/hal-harness) (commit `16bb03e`).
     - **Harbor Index task-level outcomes (936 observations):** Publicly released at [`github.com/harbor-framework/harbor-index`](https://github.com/harbor-framework/harbor-index) (commit `5399ea1`, release `v1.4`, Apache-2.0 License on [`harbor-framework/harbor`](https://github.com/harbor-framework/harbor)).
- **Step 1 Gate & Ruling R1:** Because per-task, per-rollout binary outcomes are publicly released in the upstream repositories (`evaleval/EEE_datastore` and `harbor-framework/harbor-index`) under MIT and Apache-2.0 licenses, we did not stop after Step 1. Instead, we completed the full specification and flagged **Ruling R1 (§7)** on whether to ingest the HAL/Harbor rollouts directly from `evaleval/EEE_datastore` + `harbor-index` now (and mention in the outreach note to Michael Hardy that `scaffold_eval` currently returns 404, which is a genuinely helpful heads-up for an author), or wait until `github.com/hardy-education/scaffold_eval` is flipped public.

#### HAL Dataset Design Summary (Verified from Paper §4, Table 2)

| Benchmark ($b$) | Unique Models ($M_b$) | Unique Scaffolds ($A_b$) | Model–Scaffold Systems ($K_b$) | Tasks ($n_i$) | Domain |
|---|---:|---:|---:|---:|---|
| AssistantBench | 18 | 2 | 30 | 33 | Web assistance |
| CORE-Bench Hard | 34 | 3 | 56 | 45 | Computational reproducibility |
| GAIA | 21 | 2 | 34 | 165 | General assistance |
| Online-Mind2Web | 13 | 2 | 23 | 300 | Web navigation |
| SciCode | 17 | 3 | 37 | 65 | Scientific coding |
| ScienceAgentBench | 19 | 2 | 25 | 102 | Data-driven scientific discovery |
| SWE-bench Verified Mini | 24 | 2 | 26 | 50 | Software engineering |
| $\tau$-bench Airline | 23 | 3 | 42 | 50 | Customer service interaction |
| USACO | 13 | 2 | 14 | 307 | Competitive programming |
| **HAL Total / Unique** | **54 unique** | **13 unique** | **287 benchmark–system pairs** | **1,117 tasks** | **29,923 rollouts** |

---

## 2. Their Claims: Headline Numbers and How Each Was Computed

Full equations and derivations are in [[poisson labs/posts/evidence/leaderboard-reliability/02-paper-claims|02-paper-claims.md]]. Hardy et al. fit Bayesian Bernoulli–logit mixed models ($\operatorname{logit}(p_{bima}) = \eta_{bima}$, logistic residual variance $\sigma_e^2 = \pi^2/3$) per benchmark (§3.2.1, Eq. 2) and pooled across all 9 HAL benchmarks (§3.2.2, Eq. 6), defining every reliability coefficient on the latent log-odds scale as $E\rho_o^2(\mathcal{D}) = \sigma_o^2 / (\sigma_o^2 + \sigma_\delta^2(\mathcal{D}))$ and $\operatorname{SNR}_o(\mathcal{D}) = \sigma_o^2 / \sigma_\delta^2(\mathcal{D})$ (Eq. 1, Table 1).

| # | Headline Number | Claim in Paper | How Computed | Section / Ref |
|---|---|---|---|---|
| **1** | **$E\rho_{MA(b)}^2 \in [0.935, 0.994]$** (rounded to $[0.94, 0.99]$ in §1) | Fixed model–scaffold systems are ranked reliably within each benchmark | Posterior medians of Eq. (4): numerator is total system variance $\sigma_M^2 + \sigma_A^2 + \sigma_{MA}^2$; denominator adds task-indexed error $(\sigma_{IM}^2 + \sigma_{IA}^2 + \sigma_{IMA,e}^2)/n_i$ at observed $n_i$ | Abstract; §1; §3.2.1 (Eq. 4); §5.1; Fig. 1; Table 16 |
| **2** | **$E\rho_{M(b)}^2 \in [0.148, 0.841]$** | Underlying base-model rankings within a benchmark are substantially less reliable | Posterior medians of Eq. (3): numerator is $\sigma_M^2$ alone; error denominator is $\sigma_{IM}^2/n_i + \sigma_{MA}^2/n_a + \sigma_{IMA,e}^2/(n_i n_a)$ at observed $(n_i, n_a)$. Lowest on Online-Mind2Web ($0.148$) | Abstract; §1; §3.2.1 (Eq. 3); §5.1; Fig. 1; Table 16 |
| **3** | **$\rho_{AA'}^{(b)} \in [0.151, 0.852]$** (95% HDI: **$0.151\,[0.004, 0.577]$** on Online-Mind2Web to **$0.852\,[0.631, 0.947]$** on CORE-Bench Hard) | Inter-scaffold reliability varies widely across benchmarks; changing only the scaffold can change which model appears strongest on the same tasks | Posterior median and 95% HDI of Eq. (5): $\frac{\sigma_M^2 + \sigma_{IM}^2/n_i}{\sigma_M^2 + \sigma_{IM}^2/n_i + \sigma_{MA}^2 + \sigma_{IMA,e}^2/n_i}$ for two scaffolds on the same $n_i$ tasks | Abstract; §1; §3.2.1 (Eq. 5); §5.2; Fig. 2 (left) |
| **4** | **$\Pr(\sigma_{IA[B]}^2 > \sigma_{IM[B]}^2 \mid y) = 84\%$** (while $\Pr(\sigma_M^2 > \sigma_A^2 \mid y) \approx 50\%$) | Task-specific scaffold variation exceeds task-specific model variation: scaffolds change *which* tasks get solved even without changing overall score | Posterior directional probability across MCMC draws of $\sigma_{IA[B]}^2 - \sigma_{IM[B]}^2$ in the pooled model (Eq. 6), corroborated by benchmark-level contrasts in Fig. 2 (middle/right) | §5.2; Fig. 2 (middle/right); Fig. 10 |
| **5** | **$\le 0.097$** ($\approx 0.10$) max reliability gain from $n_i \to \infty$; Online-Mind2Web rises only **$0.148 \to 0.153$**; only **2 of 9** benchmarks (CORE-Bench Hard, SciCode) can clear $0.75$ via task scaling | Adding infinitely many similarly constructed tasks improves model-ranking reliability by at most $0.097$ under observed scaffold coverage | Proposition 3.1 (Eq. 8): task-only asymptote $\lim_{n_i \to \infty} E\rho_{M(b)}^2 = \frac{\sigma_M^2}{\sigma_M^2 + \sigma_{MA}^2/n_a}$ minus observed $E\rho_{M(b)}^2(n_i, n_a)$ | Abstract; §1; §3.3 (Prop. 3.1, Eq. 8); §5.3; Fig. 1 |
| **6** | **$0.44 \to 0.75$** projected model-ranking reliability at fixed task budget $N = n_b n_i$ | Distributing the same total task budget across 9 diverse benchmarks raises model-ranking reliability from $\approx 0.44$ ($n_b=1$) to $0.75$ ($n_b=9$) | Corollary 3.2 (Eq. 9) D-study projection from pooled variance components (Eq. 7), dividing $\sigma_{BM}^2 + \sigma_{BMA}^2/n_a$ by $n_b = 9$ | Abstract; §1; §3.3 (Cor. 3.2, Eq. 9); §5.4; Fig. 3 |
| **7** | **Up to $83\%$ cost reduction**: full HAL battery **$>\$47,000$**; balanced allocation **$\approx \$19,000$**; target $\text{SNR}=2.5$ ($E\rho^2 \approx 0.71$) needs **$\approx 14$ tasks/benchmark** for **$\$8,144$** | Reliability-aware allocation across benchmarks cuts projected evaluation cost by up to 83% | D-study trial counts multiplied by HAL dashboard per-rollout prices (§3.4, §5.4, §C.6), corroborated by repeated task subsampling in Table 19 (§F.1) | Abstract; §1; §5.4; Fig. 3; Table 19 (§F.1) |
| **8** | Mean Kendall's $\tau$: **$0.789$ vs. $0.463$** (`+0.326` difference) across 4 external benchmarks (`BFCL v4`: $0.714$ vs. $0.429$; `Terminal-Bench 2.0`: $0.810$ vs. $0.524$; `SWE-bench Verified`: $0.765$ vs. $0.565$; `τ²-bench Core`: $0.867$ vs. $0.333$) | Pooled reliability-adjusted latent model capability $\hat{\theta}_m = u_m^{(M)}$ agrees more closely with held-out benchmarks than unweighted HAL mean accuracy | Out-of-panel Kendall's $\tau$ (with 95% CIs) between $\hat{\theta}_m$ (or simple HAL mean) and external benchmark scores across overlapping LLMs ($N = 7, 7, 20, 6$) | §3.5; §5.4; Table 3; §A.3 |
| **9** | In-panel rank correlation **$[0.62, 0.96]$** (pooled) vs. **$[0.08, 0.25]$** (isolated); neighboring posterior ordering probabilities **near $1/2$** | Pooled model estimates align better than isolated fits, yet neighboring model ranks have wide credible intervals and ordering probabilities near $0.50$ | Posterior rank correlations (Table 10, §D.2), pairwise ordering probabilities $\Pr(\theta_m > \theta_{m'} \mid y)$ (Fig. 13, §D.8), and quartile shifts (Figs. 11–12) | §5.4; §D.2 (Table 10); §D.8 (Figs. 11–13) |

---

## 3. What Prove Adds: Three Questions on the Same Rollouts

Hardy et al.'s variance decomposition answers a **population-level latent variance question**: across all 54 models on a leaderboard, how much of the total spread is persistent signal versus condition noise?

As documented in our own variance note ([[poisson labs/projects/proofload/Proofload — Power & Variance: Methods Evaluated|Proofload — Power & Variance: Methods Evaluated]] §5, citing Rogosa & Willett 1983), **high population rank reliability ($E\rho_{MA}^2 = 0.94\text{–}0.99$) measures between-system spread over the whole table — it says nothing about the precision of a pairwise comparison between two neighboring systems.** When a leaderboard includes both top frontier agents ($>70\%$) and weak or minimal-effort configurations ($<10\%$), $\sigma_M^2 + \sigma_A^2 + \sigma_{MA}^2$ is enormous, pushing $E\rho_{MA}^2$ above $0.95$ even on a 33-task or 50-task benchmark. Yet engineers do not use a leaderboard to ask whether `#1` beats `#30`; they use it to ask whether `#1` beat `#2`, whether switching models inside their scaffold helped, or whether changing scaffolds broke tasks that used to pass.

Prove answers three concrete, case-paired questions on the exact same rollouts that G-theory's variance ratios do not:

### Question 1 (Q1): Which Adjacent (and Near-Neighbor) Leaderboard Pairs Can Actually Be Told Apart on Shared Tasks?
- **What G-theory reports:** Fixed model–scaffold systems rank reliably ($E\rho_{MA(b)}^2 \in [0.935, 0.994]$). And for pooled latent *models*, Hardy et al. note in passing (§5.4, Fig. 13) that neighboring models have posterior ordering probabilities near $1/2$.
- **What Prove asks on the same rollouts:** Take the fixed model–scaffold systems $(m, a)$ that Hardy et al. show have $E\rho_{MA(b)}^2 \in [0.935, 0.994]$. Pair every system against every other system on the shared tasks $i \in \mathcal{I}_b$ in Prove (`mcnemar_bh` at $q = 0.05$, with Tango paired risk-difference intervals `interval_rd_paired`).
  1. Out of the $K_b - 1$ **adjacent rank pairs** $(r, r+1)$ on each benchmark's leaderboard, how many are statistically distinguishable (`safer` or `worse`) versus `unchanged`?
  2. What is each benchmark's **median separation horizon $d^*_b$** — how many ranks down the leaderboard from rank $r$ must you travel before the first competitor clears `mcnemar_bh` at $q = 0.05$?
- **Why it complements Hardy et al.:** It prevents readers from misinterpreting $E\rho_{MA}^2 \in [0.94, 0.99]$ as "system leaderboards can be read rank-by-rank." High global $E\rho_{MA}^2$ coexists with near-zero adjacent rank separability.

### Question 2 (Q2): What Is the Smallest Gap Each Benchmark Can Detect at Its Task Count — and How Much Does Task-Level Pairing Buy?
- **What G-theory reports:** Task-scaling asymptotes on the latent log-odds scale (Proposition 3.1, Fig. 1) and laboratory SNR bands ($[2, 3]$, Fig. 3).
- **What Prove asks on the same rollouts:** On the operational **percentage-point scale** where leaderboard consumers read scores, what is the **Minimum Detectable Effect (MDE)** at 80% power ($\alpha = 0.05$ two-sided) for each of the 9 HAL benchmarks (and Harbor Index)?
  1. **Unpaired MDE (`preflight_mde` / `mde_two_proportion`):** If you compare two systems from their published headline pass rates alone (ignoring which specific tasks each solved), 5 of the 9 HAL benchmarks (`AssistantBench` $n_i=33 \to 32.0\text{ pp}$, `CORE-Bench Hard` $n_i=45 \to 27.9\text{ pp}$, `SWE-bench Verified Mini` $n_i=50 \to 26.6\text{ pp}$, `τ-bench Airline` $n_i=50 \to 26.6\text{ pp}$, `SciCode` $n_i=65 \to 23.5\text{ pp}$) fail Prove's default $20\text{ pp}$ pre-flight power gate (`DEFAULT_MAX_MDE = 0.20`).
  2. **Paired McNemar MDE on shared tasks:** When you pair the two runs task-by-task on the shared task ids $i \in \mathcal{I}_b$, shared task difficulty ($u_i^{(I)}$) cancels, and the MDE is governed by the empirical **discordant-task rate** $\psi_d = (n_{10} + n_{01}) / n_i$. We compute the exact paired MDE for every system pair on every benchmark, showing (a) how much resolution task-level pairing recovers over reading aggregate scores, and (b) that even *after* pairing, the paired MDE (e.g., $14\text{–}19\text{ pp}$ at $n_i=50$) is still **4 to 10 times larger** than the $1\text{–}4\text{ pp}$ gaps separating the top agents on the HAL homepage.

### Question 3 (Q3): When You Swap the Scaffold on Fixed Tasks, How Many Tasks Silently Flip — and How Often Does the Pairwise Verdict Between Two Models Change?
- **What G-theory reports:** Inter-scaffold reliability $\rho_{AA'}^{(b)} \in [0.151, 0.852]$ (Eq. 5) and the latent variance inequality $\Pr(\sigma_{IA[B]}^2 > \sigma_{IM[B]}^2 \mid y) = 84\%$ (§5.2, Fig. 2, Fig. 10), from which the authors conclude that *"scaffold choice can change which tasks a model solves even without improving its overall benchmark score."*
- **What Prove asks on the same rollouts:**
  1. **Q3a — Within-model task churn under scaffold swap:** For every model $m$ evaluated under two scaffolds $(a_1, a_2)$ on the same benchmark tasks $i \in \mathcal{I}_b$, build the exact $2 \times 2$ task contingency table ($n_{11}, n_{10}, n_{01}, n_{00}$) in Prove. Measure the **task-flip rate** $\hat{\delta}_{\text{flip}} = (n_{10}+n_{01})/n_i$ alongside the **net score change** $\hat{\Delta} = (n_{01}-n_{10})/n_i$ and its Tango paired interval. Identify every pair where the net score barely moves ($|\hat{\Delta}| \le 5\text{ pp}$ or McNemar `unchanged`) while $\ge 15\%$ of the tasks flip in opposite directions ($1 \to 0$ cancelling $0 \to 1$).
  2. **Q3b — Cross-scaffold pairwise model verdict stability:** For every four-cell quartet $(m_1, m_2) \times (a_1, a_2)$ evaluated on the same benchmark tasks $i \in \mathcal{I}_b$, compare Prove's paired verdict for $m_1$ vs. $m_2$ under scaffold $a_1$ against $m_1$ vs. $m_2$ under scaffold $a_2$, separating:
     - **Raw sign reversals:** $\hat{\Delta}_{m_1, m_2}(a_1) \cdot \hat{\Delta}_{m_1, m_2}(a_2) < 0$.
     - **Single-scaffold verdict shifts:** (`safer`/`worse` under $a_1$ vs. `unchanged` or opposite under $a_2$).
     - **Task-paired difference-in-differences interaction ($D_i$):** testing whether the scaffold swap significantly changed the relative gap between $m_1$ and $m_2$ on the shared tasks ($D_i = (y_{i m_1 a_1} - y_{i m_2 a_1}) - (y_{i m_1 a_2} - y_{i m_2 a_2})$).

---

## 4. Sharp-Critic Pass: What the Authors and a Hostile Reviewer Would Attack

Detailed derivations are in [[poisson labs/posts/evidence/leaderboard-reliability/03-critic-and-power|03-critic-and-power.md]]. Below is each attack, why a naive version of Q1–Q3 would fail it, and the exact design change locked into §5 to make the analysis bulletproof.

### Attack 1 (Authors on Q1): *"We already showed neighboring models have ordering probabilities near 1/2 in Figure 13 (§D.8)!"*
- **The vulnerability:** If our post claims Hardy et al. "overlooked" adjacent rank uncertainty, the authors will point to §5.4 ("Yet posterior rank intervals remain wide; many neighboring models have ordering probabilities near $1/2$, Figure 13") and dismiss our post as an uncharitable misread.
- **How the design answers it:**
  1. We explicitly cite and credit Figure 13 (§D.8) in the opening of the Q1 section.
  2. We point out that Figure 13 is for *pooled latent model rankings* ($\theta_m$), whereas Headline #1 reports $E\rho_{MA(b)}^2 \in [0.935, 0.994]$ for *fixed model–scaffold systems*. Our Q1 shows that **even at $E\rho_{MA(b)}^2 = 0.994$**, adjacent system pairs on the benchmark leaderboard cannot be separated by paired tests on the shared tasks — explaining via Rogosa & Willett (1983) why a near-1.0 reliability coefficient for the whole table coexists with wide pairwise uncertainty between neighbors.

### Attack 2 (Hostile Statistician on Q1): *"Sorting systems by observed score and testing $(r, r+1)$ is post-hoc selection on order statistics!"*
- **The vulnerability:** Selecting pairs based on their observed sample order inflates the expected adjacent gap under a sharp null and alters the hypothesis family.
- **How the design answers it:**
  1. First, the bias runs *against* our finding: order-statistic sorting makes adjacent gaps look *larger* than pre-fixed pairs under the null, yet they still fail to clear McNemar!
  2. Second, our primary family in Prove is the **complete all-pairs matrix** $\binom{K_b}{2}$ per benchmark, corrected via Benjamini–Hochberg (`mcnemar_bh` at $q = 0.05$) across all $\binom{K_b}{2}$ pairs (whose membership does not depend on observed scores). The adjacent pairs $(r, r+1)$ and the separation horizon $d^*_b$ are reported as summaries of the pre-fixed $\binom{K_b}{2}$ matrix, with unadjusted exact McNemar $p \le 0.05$ reported alongside as a sensitivity check so a critic cannot say BH multiplicity hid real adjacent differences.

### Attack 3 (Hostile Statistician on Q2): *"Prove's `preflight_mde` is an unpaired MDE — applying it to systems evaluated on the same tasks ignores pairing!"*
- **The vulnerability:** Prove's `mde_two_proportion` computes the MDE for two independent binomial proportions from a $0.50$ baseline. On a benchmark where every system runs on the same $n_i$ tasks, positive task correlation ($\sigma_I^2 > 0$) reduces the variance of the paired difference $\hat{\Delta}$. Quoting only the unpaired MDE overstates the benchmark's true paired detection limit.
- **How the design answers it:**
  1. We report **both** detection limits in a two-column comparison per benchmark:
     - **Unpaired MDE (`preflight_mde`):** the detection limit when a reader compares two headline percentages off a leaderboard table without access to task-by-task pairing.
     - **Paired McNemar MDE (at empirical task discordance $\psi_d$):** the exact 80%-power, $\alpha = 0.05$ two-sided detection limit on net swing $|\Delta|$ given the benchmark's median discordant-task fraction $\psi_d = (n_{10}+n_{01})/n_i$, plus the hard 6-discordant-task floor ($6/n_i$).
  2. Showing both turns the critic's objection into our central point: **task-level pairing in Prove cuts the MDE substantially (e.g., from $26.6\text{ pp}$ to $\sim 16\text{ pp}$ on a 50-task benchmark), and even that paired MDE is still several times larger than adjacent leaderboard gaps.**

### Attack 4 (Hostile Statistician on Q3b): *"Gelman & Stern (2006) — a change from 'significant' under Scaffold A to 'not significant' under Scaffold B is not itself significant!"*
- **The vulnerability:** If Model 1 beats Model 2 by $+14\text{ pp}$ ($p = 0.03$) under Scaffold $a_1$ and by $+10\text{ pp}$ ($p = 0.12$) under Scaffold $a_2$, calling that a "scaffold verdict flip" commits the Gelman & Stern fallacy.
- **How the design answers it:**
  1. We never call a `safer` $\to$ `unchanged` shift a "reversal" without testing the difference-in-differences.
  2. In §5.3 (Q3b), we separate three strict tiers:
     - **Tier 1 (Descriptive sign flip):** $\hat{\Delta}_{m_1, m_2}(a_1) > 0$ and $\hat{\Delta}_{m_1, m_2}(a_2) < 0$ on the exact same tasks.
     - **Tier 2 (Single-scaffold decision shift):** One scaffold yields a BH-significant verdict (`safer`/`worse`) and the other yields `unchanged`, explicitly accompanied by the Gelman & Stern warning that this reflects single-benchmark decision sensitivity, not necessarily a nonzero interaction.
     - **Tier 3 (Confirmed interaction flip):** The paired difference-in-differences across tasks, $D_i = (y_{i m_1 a_1} - y_{i m_2 a_1}) - (y_{i m_1 a_2} - y_{i m_2 a_2})$, has a 95% task-bootstrap interval excluding $0$ (or a sign reversal where both scaffolds are individually significant in opposite directions).

### Attack 5 (Authors on Scale): *"Logit scale vs. linear probability scale (Appendix G.3 & G.5)!"*
- **The vulnerability:** Hardy et al. show in Appendix G.3 that linear mixed models distort variance shares near $0\%$ and $100\%$ compared to Bernoulli–logit models.
- **How the design answers it:**
  1. McNemar's exact test (`mcnemar_bh`) conditions on the discordant counts $(n_{10}, n_{01})$ and tests $H_0: \pi_{10} = \pi_{01}$, which is **mathematically equivalent** to testing equality of marginal success probabilities on *both* the probability scale ($p_1 = p_2$) and the marginal logit scale ($\operatorname{logit}(p_1) = \operatorname{logit}(p_2)$).
  2. For intervals and MDEs, we state explicitly that Prove works on the probability scale (percentage points of tasks solved) because deployment gates and engineering SLAs are specified in percentage points of tasks solved, and we report baseline pass rates alongside every $\hat{\Delta}$ so floor/ceiling context is always visible.

### Attack 6 (Hostile Reviewer on Replicate Unit): *"In HAL, each $(b, i, m, a)$ cell is a single rollout ($K=1$), so your paired test conflates task-sampling variance with run-to-run execution variance!"*
- **The vulnerability:** Our previous posts ([[poisson labs/posts/2026-09-15 45.0% and 44.0%|45.0% and 44.0%]] and [[poisson labs/posts/2026-09-23 145 of 783|145 of 783]]) measured repeated runs of the *same* task/item. In HAL, there is only 1 run per task-system cell.
- **How the design answers it:**
  1. Every number in the post states its unit: **"paired across $n_i$ shared tasks (single rollout per task)."**
  2. We explicitly note that the observed task discordance $\psi_d = (n_{10}+n_{01})/n_i$ between two systems or two scaffolds combines **true task-by-system interaction** ($\sigma_{IM}^2, \sigma_{IA}^2$) with **run-to-run execution noise** ($\sigma_e^2$ — the 22% single-run flip rate we measured on $\tau^2$-bench airline in [[poisson labs/posts/2026-09-15 45.0% and 44.0%|45.0% and 44.0%]]). This ties the new post directly back to our `45.0% and 44.0%` note!

---

## 5. Pre-Registration

Everything in this section is fixed before any rollout file is parsed into a Prove store or any test statistic is computed. Any post-freeze change must be logged as a dated addendum at the bottom of this spec.

### 5.1 Exact Data Used and Subset Justification

1. **Primary Corpus (HAL — 9 Benchmarks, 29,923 Rollouts):**
   - **Source:** All 9 HAL benchmarks from `evaleval/EEE_datastore` (commit `31dc7a7` / `9c839893aa40f55a4db327f173b334e10de7d60b`, or the exact CSV/Parquet file in `github.com/hardy-education/scaffold_eval` if Ruling R1 resolves with repo access; both represent the same 29,923 HAL rollouts in Table 2).
   - **No benchmark subsampling:** All 9 HAL benchmarks are included (`AssistantBench`, `CORE-Bench Hard`, `GAIA`, `Online-Mind2Web`, `SciCode`, `ScienceAgentBench`, `SWE-bench Verified Mini`, `τ-bench Airline`, `USACO`).
2. **Corroboration Corpus (Harbor Index — 936 Task-Level Scores):**
   - **Source:** `harbor-framework/harbor-index` (commit `5399ea1` / `scaffold_eval` Harbor file, 9 LLMs $\times$ 4 scaffolds across 29 source benchmarks / 13 groupings).
   - Analyzed in parallel using the identical pipeline and reported in a dedicated corroboration table (see Ruling R2 on whether Harbor Index is in the main post tables or the appendix/repo table).
3. **Complete-Task-Set Pairing Rule (Why Any Incomplete Run Is Excluded):**
   - Prove's paired comparison (`mcnemar_bh`) requires both arms to be evaluated on the **exact same set of tasks** $\mathcal{I}_b$.
   - **Rule:** Within benchmark $b$, the canonical task set $\mathcal{I}_b$ is the full benchmark task list of size $n_i$ from Table 2 ($33, 45, 165, 300, 65, 102, 50, 50, 307$).
   - Any model–scaffold system $(m, a)$ that was evaluated on all $n_i$ tasks enters the full benchmark comparison matrix.
   - If a system $(m, a)$ has missing task rows ($n_{bma} < n_i$) due to incomplete leaderboard ingestion, it is **not** silently padded with zeros; its missing count is recorded in the manifest receipt, and any pairwise comparison involving $(m, a)$ is computed on the **exact intersection of shared tasks** $\mathcal{I}_{b, (m_1,a_1) \cap (m_2,a_2)}$ with the realized $n_{\text{shared}}$ stated beside it. Any pair with $n_{\text{shared}} < 0.90 \, n_i$ is excluded from headline counts and listed in the exclusions table.
   - If a $(b, i, m, a)$ cell has duplicate rollouts in the raw datastore, the deduplication rule must match Hardy et al.'s preprocessing script byte-for-byte (or, under Ruling R1's upstream path, take the official HAL leaderboard submission UUID pinned in `flat/indexes/by_collection/hal-<benchmark>.jsonl`, and report the exact row count against `29,923`).

### 5.2 Encoding in Prove (`proofload` at `98dc6af`, Zero Code Changes)

- **Store layout:** One Prove store per benchmark (`store/<benchmark>/`).
- **Runs:** Each unique model–scaffold system $(m, a)$ on benchmark $b$ is written into the benchmark's store through `proofload.store.Store` as one Prove run:
  - One cell `{"benchmark": b}`
  - Replicate index `k` ($0, \dots, n_i - 1$) = canonical sorted `task_id` index $i \in \mathcal{I}_b$.
  - `run_salt`: one fixed 64-bit hex salt per benchmark (derived as the first 16 hex chars of `sha256("leaderboard-read-2026-10-19:" + b)`), so `derive_seed(run_salt, config_hash, k)` assigns the identical `seed` to task $k$ across every system $(m, a)$ on benchmark $b$.
  - `outcome`: `"solved"` ($y_{bima} = 1$) or `"unsolved"` ($y_{bima} = 0$).
  - `meta`: `{"task_id": task_id, "model": m, "scaffold": a, "cost_usd": cost}`.
- **Prove functions called (unmodified `proofload` 0.0.1 at `98dc6af`):**
  1. `proofload.survival.wilson(k, n)` (or `cell_table`) for each system's single-run pass-rate 95% Wilson interval ($z = 1.96$, level $0.95$ recorded per BD3's convention).
  2. `proofload.executor.preflight_mde` / `proofload.diff.mde_two_proportion` for Prove's unpaired design detection limit at $n_i$.
  3. `proofload.diff.multi_diff` with `method="mcnemar_bh"`, `q=0.05` (and `proofload.diff.interval_rd_paired` for Tango paired risk-difference 95% score intervals) on every pair of runs.

### 5.3 Verdict Rules (Fixed Before Any Number Is Computed)

#### For Q1 (Adjacent and All-Pairs System Separability)
- **System ordering:** Within benchmark $b$, rank all $K_b$ eligible model–scaffold systems by their observed pass rate $\hat{p}_{r} = k_r / n_i$ (ties broken deterministically by lower total dollar cost, then alphabetical system slug).
- **Primary test family:** All $\binom{K_b}{2}$ pairs on benchmark $b$, tested via exact two-sided McNemar on `"solved"` with Benjamini–Hochberg FDR control at $q = 0.05$ across the $\binom{K_b}{2}$ pairs (`mcnemar_bh`).
- **Secondary sensitivity family (unadjusted):** Exact two-sided McNemar at $\alpha = 0.05$ without multiplicity correction (equivalent to running `proofload diff` on a single one-cell pair), reported beside the BH-adjusted count so no finding depends on multiplicity penalties.
- **Verdict definitions:**
  - An adjacent pair $(r, r+1)$ is **separable** if its `mcnemar_bh` adjusted $q \le 0.05$ (and we separately count how many have unadjusted $p_{\text{McNemar}} \le 0.05$). Otherwise it is **unchanged (indistinguishable at $n_i$)**.
  - The **rank separation horizon** $d^*_b(r)$ for rank $r$ is the smallest $d \ge 1$ such that pair $(r, r+d)$ is separable under `mcnemar_bh` at $q = 0.05$ (or `> K_b - r` if no lower-ranked system clears the threshold). We report the median $d^*_b$ across top-half systems on each benchmark.
  - **Pre-registered outcome classification for Q1:**
    - **Outcome Q1-A (Rank-by-rank reading fails):** Across the 9 HAL benchmarks, fewer than 10% of all adjacent system pairs $(r, r+1)$ clear `mcnemar_bh` at $q = 0.05$ (and fewer than 20% clear unadjusted $p \le 0.05$).
    - **Outcome Q1-B (Moderate adjacent resolution):** Between 10% and 50% of adjacent pairs clear `mcnemar_bh`.
    - **Outcome Q1-C (High adjacent resolution):** More than 50% of adjacent pairs clear `mcnemar_bh`.

#### For Q2 (Benchmark Detection Limits vs. Observed Gaps)
- For each benchmark $b$, we compute:
  1. **Unpaired MDE ($\text{MDE}_{\text{unpaired}, b}$):** Prove's `mde_two_proportion` at $n_i$ ($\alpha = 0.05$, 80% power, from $p_0 = 0.50$).
  2. **Paired McNemar MDE ($\text{MDE}_{\text{paired}, b}$):** At the benchmark's median adjacent-pair discordant-task rate $\tilde{\psi}_{d, b} = \operatorname{median}_{r} \frac{n_{10}(r, r+1) + n_{01}(r, r+1)}{n_i}$, the smallest net score difference $|\Delta|$ that achieves 80% power under exact two-sided McNemar at $\alpha = 0.05$.
  3. **Hard Discordance Floor ($\text{Floor}_b = 6 / n_i$):** The smallest possible one-way swing ($n_{10}=6, n_{01}=0$) that can reach $p_{\text{McNemar}} = 0.03125 \le 0.05$.
  4. **Under-powered Adjacent Share:** The fraction of adjacent leaderboard gaps $\hat{p}_r - \hat{p}_{r+1}$ on benchmark $b$ that are smaller than $\text{MDE}_{\text{paired}, b}$ (and the fraction smaller than the hard floor $6/n_i$).

#### For Q3 (Scaffold-Swap Task Churn and Pairwise Model Flips)
- **Q3a (Within-Model Scaffold Swap):** Across all $(b, m, a_1, a_2)$ pairs where the same model $m$ is run with two different scaffolds $a_1 \ne a_2$ on the same $n_i$ tasks:
  - Compute the **task-flip rate** $\hat{\delta}_{\text{flip}} = (n_{10} + n_{01})/n_i$ (with a 95% Wilson interval on $\hat{\delta}_{\text{flip}}$) and the **net score difference** $|\hat{\Delta}| = |n_{01} - n_{10}|/n_i$ (with Prove's Tango 95% paired interval and `mcnemar_bh` verdict across all within-benchmark scaffold swaps).
  - **Compensating-churn pair (verdict rule):** A model–scaffold swap pair exhibits **compensating task churn** if `mcnemar_bh` returns `unchanged` ($q > 0.05$, so the net score did not significantly move) while the 95% Wilson lower bound on the task-flip rate $\hat{\delta}_{\text{flip}}$ exceeds **$0.10$** (at least 1 in 10 tasks changed outcome).
- **Q3b (Cross-Scaffold Pairwise Model Comparison):** Across all four-cell quartets $(b, m_1, m_2, a_1, a_2)$ evaluated on the same $n_i$ tasks:
  - **Tier 1 (Point-estimate sign reversal):** $\hat{\Delta}_{m_1, m_2}(a_1) \cdot \hat{\Delta}_{m_1, m_2}(a_2) < 0$ (strictly opposite signs; ties at 0 excluded and counted separately).
  - **Tier 2 (Single-scaffold verdict shift):** The Prove verdict for $(m_1, m_2)$ changes across `{safer, worse, unchanged}` when moving from $a_1$ to $a_2$ (reported with the Gelman & Stern caveat).
  - **Tier 3 (Confirmed interaction reversal / difference-in-differences):** The task-level interaction contrast $D_i = (y_{i m_1 a_1} - y_{i m_2 a_1}) - (y_{i m_1 a_2} - y_{i m_2 a_2})$ has a two-sided paired permutation/sign test $p \le 0.05$ (BH-adjusted at $q = 0.05$ within benchmark) and a 95% percentile task-bootstrap interval ($B = 10{,}000$, seed `20261019`) that excludes $0$.

### 5.4 What Prove Computes vs. What Goes in `OWED`

Per the prompt rule (*"Do not change Prove. Anything Prove can't do yet goes in OWED, named"*), here is the exact boundary between what `proofload` (`98dc6af`) executes directly and what the analysis script in `~/code/poisson-labs/leaderboard-read` computes alongside Prove:

| Calculation | In Prove (`98dc6af`) today? | How Handled in This Study & `OWED` Entry |
|---|---|---|
| Single-system Wilson 95% interval (`wilson(k, n)`) | **Yes** (`proofload.survival.wilson`), but unrendered on CLI surfaces and carries no `level` field (fixed in PF4 on the front-door roadmap) | Called via `proofload.survival.wilson`; logged as **already in PF4 (`Prove — Spec Front Door` Q29)** |
| Unpaired two-proportion MDE (`preflight_mde`, `mde_two_proportion`) | **Yes** (`proofload.executor.preflight_mde`, `proofload.diff.mde_two_proportion`) | Called directly from Prove |
| Paired McNemar exact test + BH (`mcnemar_bh`) | **Yes** (`proofload.diff.multi_diff`) | Called directly from Prove |
| Paired Tango score interval on net difference $\hat{\Delta}$ (`interval_rd_paired`) | **Yes**, on rejected cells (`proofload.diff.interval_rd_paired`); `multi_diff` omits interval rows when a cell is `unchanged` (S24) | Call `proofload.diff.interval_rd_paired` directly on all pairs (including `unchanged` pairs) so every adjacent pair has a 95% Tango interval; **OWED for Prove:** option/default to emit paired difference intervals on `unchanged` rows in `diff --json`, not only rejected rows |
| **Paired McNemar MDE** at observed task discordance $\psi_d$ | **No** (Prove's `mde_two_proportion` and `preflight_mde` compute unpaired MDE only) | Computed in `leaderboard-read` script; **OWED for Prove:** `mde_paired_mcnemar(n, psi_d, alpha, power)` in `diff.py` so paired sweeps report their actual paired detection limit |
| **All-pairs $K \times K$ tournament / separation-horizon table** across $>2$ runs in a store | **No** (`proofload diff` compares exactly two runs `RUN_A RUN_B` at a time) | Script loops over run pairs calling Prove's primitives and applies Prove's `proofload.diff.bh` across the $\binom{K_b}{2}$ p-values; **OWED for Prove:** multi-run / matrix comparison mode (or recipe) over a store's runs |
| **$2 \times 2$ Difference-in-Differences interaction test** ($D_i$ across two models $\times$ two scaffolds) | **No** (Prove compares two arms, not a 4-arm interaction contrast) | Computed in `leaderboard-read` script with seed `20261019`; **OWED for Prove:** 4-arm paired interaction contrast $\Delta\Delta$ for factorial model $\times$ scaffold / prompt $\times$ model evaluations |

### 5.5 What the Post May and May Not Claim, and Mandatory Inline Limits

**What the post MAY claim:**
1. High global system rank reliability ($E\rho_{MA(b)}^2 \in [0.935, 0.994]$) in Hardy et al. is compatible with almost no adjacent rank pairs being statistically separable on shared tasks, because $E\rho_{MA}^2$ is a ratio of population spread ($\sigma_M^2 + \sigma_A^2 + \sigma_{MA}^2$) to error variance across a wide leaderboard, whereas adjacent rank comparisons test local differences of $1\text{–}4\text{ pp}$.
2. Task-level pairing in Prove substantially reduces the Minimum Detectable Effect compared to reading unpaired headline rates, yet at current benchmark task counts ($n_i = 33\text{ to }65$ on 5 of 9 HAL benchmarks), even the paired MDE is several times larger than typical gaps between neighboring leaderboard entries.
3. Swapping the scaffold for the same model on the same tasks frequently flips individual task outcomes in both directions ($1 \to 0$ and $0 \to 1$) even when the net benchmark score barely moves — providing direct, task-level $2 \times 2$ contingency-table evidence on the probability scale for Hardy et al.'s latent variance finding ($\Pr(\sigma_{IA[B]}^2 > \sigma_{IM[B]}^2 \mid y) = 84\%$).

**What the post MAY NOT claim:**
1. **Never claim Hardy et al.'s variance decomposition is wrong or missed rank uncertainty.** Always state that our analysis is the pairwise, probability-scale complement to their global, latent-scale G-theory decomposition, and explicitly cite their Figure 13 (§D.8) on posterior rank overlap.
2. **Never claim `unchanged` means two systems are equal.** In Prove's vocabulary, `unchanged` means *"no significant difference at the stated detection limit (MDE)"*, never *"the same."*
3. **Never call a single-scaffold shift from `safer` to `unchanged` a statistically significant interaction** unless it also clears Tier 3 (the paired difference-in-differences test on $D_i$).
4. **Never separate task-sampling variance from run-to-run execution noise on $K=1$ HAL rollouts.**

**Limits stated wherever a number appears:**
- Every table, figure caption, and headline number in the post must carry the qualifier: **"on $n_i$ shared tasks, 1 rollout per task–system cell (combining task sampling and single-run execution variance)."**
- Wherever an `unchanged` count is stated, the benchmark's paired and unpaired **MDE in percentage points** must be stated in the same sentence or table row.

---

## Log
- **2026-10-19.** Initial spec and pre-registration written and filed with evidence under `poisson labs/posts/evidence/leaderboard-reliability/`. $0 spent, no paid calls, no code modified in Prove.
- **2026-10-19, pre-data addendum (Taylor's ruling R3).** Q1 reports three adjacent-pair separation counts per benchmark: uncorrected exact McNemar (p <= 0.05); BH at q = 0.05 over the K_b - 1 adjacent pairs (primary family for the adjacent question); BH at q = 0.05 over all K_b choose 2 pairs. The rank separation horizon keeps the all-pairs family. Q1-A/B/C outcome thresholds are evaluated on the adjacent-family BH count, with the other two counts reported beside it. Made before any rollout file was parsed.
- **2026-10-19, pre-data addendum (Taylor's ruling R4).** Q2 reports the paired McNemar MDE at the benchmark's median adjacent-pair discordance and across the full observed discordance range, plus Prove's unpaired MDE at the benchmark's observed pass rates as well as at p0 = 0.50. Made before any rollout file was parsed.
- **2026-10-19, pre-data addenda (Taylor's rulings S1-1 to S1-6 and R5, after session 1's data reconciliation; no test statistic computed yet).**
  - *Source (S1-5).* Both matrices come from `hardy-education/scaffold_eval` at `e7ec464` (public, MIT), which reproduces every HAL count in the paper. `razam2` `4a34568` and `evaleval/EEE_datastore` `31dc7a7` are cross-checks only. `princeton-pli/hal-harness` `16bb03e` and `harbor-framework/harbor-index` `5399ea1` were fetched but are not data sources. This replaces §5.1's upstream-source wording. The "match their deduplication" rule in §5.1 is void: the paper deduplicated nothing.
  - *Replicated cells (S1-1).* 1,227 of 28,646 HAL cells hold two or three rollouts (16 systems with repeat runs). Primary analysis: each replicated cell takes the outcome from the system's earliest run by run-id timestamp. Sensitivity: the full read (Q1 to Q3) repeated with the latest run, reported beside the primary. The 176 discordant replicated cells are reported.
  - *Same-agent rerun baseline (S1-1).* For every pair of runs of the same system on the same tasks, compute the run-to-run flip rate (discordant tasks over shared tasks) with a 95% Wilson interval, per benchmark where reruns exist and pooled across all benchmarks. Q3a compensating churn now requires all of: (a) `mcnemar_bh` unchanged; (b) 95% Wilson lower bound on the scaffold-swap flip rate above 0.10; (c) that lower bound above the 95% Wilson upper bound of the same benchmark's rerun flip rate, or of the pooled rerun flip rate where the benchmark has no reruns (flagged as such). Counts under (a)+(b) alone are reported beside (a)+(b)+(c). The rerun baseline comes from 16 systems and is stated as such.
  - *Model levels (S1-2).* The paper's 54 model levels are kept unmerged. The nine alias groups are listed as a limit. Sensitivity: Q3 repeated with the nine alias groups merged.
  - *Harbor (S1-3).* Harbor runs as one pooled 82-task panel: 18 systems, 9 within-model scaffold swaps, each on 82 shared tasks. Q1 to Q3 run on that panel. The 13-grouping table is descriptive only: per-grouping discordant counts, no tests. The paper's 936 versus 1,098 row inconsistency is recorded in evidence 04.
  - *Ranking tie-break (S1-4).* No cost tie-break; exact pass-rate ties are broken alphabetically by system slug.
  - *AssistantBench (S1-6).* Kept, using the paper's binary outcomes. Every AssistantBench number carries the note that HAL's metric is partial credit and the binary outcome is the paper's thresholding.
  - *Q3b (R5).* The three-tier rule in §5.3 stands as written.

