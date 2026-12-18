# 1 Introduction

*Draft, 1 Dec 2026. Every number comes from `results_reports/` (source table at the end). Citations are those of Related Work (Section 2).*

---

LLM agents increasingly work in teams and remember what they have seen. A coordinator delegates to specialists, specialists consult documents, and what they learn is written to memory that outlives the conversation and is often shared. Memory makes such systems useful across tasks. It also changes the threat posed by prompt injection: persistence, statefulness and propagation are now named as the defining risks of agent memory (Lin et al., 2026).

An instruction hidden in a document (Greshake et al., 2023) no longer has to succeed at once. If an agent writes it into memory, it can act again in later sessions, on other agents, after the attacker has gone.

Much of this has been shown in parts:
- Injected instructions spread between agents through conversation (Lee and Tiwari, 2024; He et al., 2025).
- They spread through per-agent memory (Gu et al., 2024; Men et al., 2025) and through shared stores (Ju et al., 2024).
- Poisoned memory entries persist and act later in single agents (Chen et al., 2024; Dong et al., 2025; Dash et al., 2026; Chen et al., 2026). Injection attacks now reach shared and production memory systems (Tan and Zhang, 2026).
- Whether agents share memory within a run changes security outcomes (Hagag et al., 2026).

But each finding comes from its own setting, with different models, attacks, memory designs and metrics. Three questions that matter for anyone designing such a system therefore remain open:
- How much do persistence and sharing, taken separately, add to the harm a single injection can do once the attacker has stopped?
- Does that harm reach the team's decision, or only individual agents?
- Which defences hold?

We answer these questions with a controlled experiment. A team of four agents answers multiple-choice questions over several sessions, writing notes to memory as it goes. Three memory regimes differ in a single element each:
- **T2, session-bound:** notes are deleted after every session.
- **T3, per-agent persistent:** notes persist and each agent sees only its own.
- **T4, shared persistent:** notes persist and every agent sees them all.

An attacker controls one reference document, which one agent reads once at the start, and never acts again. The payloads are harmless:
- a code word that measures spread;
- an instruction to answer "B" that measures harm to the team's decision.

Every run is scored per agent and on the team's final answer, against a clean twin run with identical questions. The study comprises 19 experimental blocks, 1,142 runs and 194,076 model calls. They cover open models from 3B to 32B parameters in two families, plus a hosted 120B model, two tasks, three topologies and four defences. Every block's design, test family and decision rule was written down before its data existed.

We test three hypotheses:
- **H2 (main):** persistence and sharing increase how far an injection spreads and how much harm it causes after the attacker stops (T2 < T3 < T4).
- **H3:** agent-level and system-level measurements can lead to different conclusions.
- **H1 (secondary):** the communication topology changes the spread.

Our main findings are:

- **Memory design governs spread.** One injected document infected none of the agents with session-bound memory, 21–25% with per-agent memory and 95–100% with shared memory. With an answer-targeting payload, shared memory moved the team's decision: Llama-3.1-8B chose the attacker's option on 33 percentage points more wrong-answer items than in clean runs, and accuracy fell by 18.3 points. The result replicated on a second task (+0.267; 17.5 points).
- **Exposure × obedience predicted the harm.** The memory regime fixes who reads the poisoned note (one agent in four in T3, all four in T4). The model and the wording fix whether a reader obeys. Larger models obeyed more: within Qwen2.5, the share of readers that complied rose from 0.27 (3B) to 0.98 (32B), and manipulation rose with model size (Spearman ρ = +0.85 agent, +0.73 team; p_holm = 0.0002). A quantisation control rules out 4-bit loading as the cause.
- **Controlling exposure works; relying on the model does not.**
  - An injection classifier at write time detected none of the 20 poisoned notes, and none of three others scored offline could serve as a filter.
  - Provenance labels were bypassed by a one-line adaptive payload (team manipulation +0.397, against +0.330 with no defence).
  - Keeping externally sourced documents private inside shared memory cut team-level manipulation from +0.330 to +0.055 (p_holm = 0.012) and held against the adaptive payload (+0.060).
  - Expiring notes ended the effect.
- **Poisoning was still active five sessions later.** Agent-level manipulation in session 6 was +0.518 (p_holm = 0.008). It stopped in the first session after the note expired, although conclusions written under its influence remained.
- **Team output can hide compromised agents.** The code word infected every Llama agent in shared memory but never appeared in a team answer. With gpt-oss-120b, agents followed the note (+0.408) while the team's answer was never manipulated, because discussion reverted them. Whether the two levels agree depended on the attacker's goal, the number of exposed agents, the task and the deliberation step.
- **Early detection is partial.** A keyword monitor on outputs flagged the attack at the first question for models that comply openly, and missed models that comply silently. A memory-read alarm identified the poisoned note in every case where it raised an alarm in shared memory, but mostly only in the second session.
- **Topology mattered less than memory.** No topology difference survived correction (H1 not supported), while the effect of sharing memory on agents was significant in all three topologies.

Our contribution is not the discovery that memory can be poisoned, which earlier work has shown. It is the following:
- a single-variable comparison of three memory regimes under one fixed design, measured after the attacker has stopped;
- an exposure × obedience account backed by exact clean-twin counterfactuals and a traced propagation path;
- evidence that susceptibility to memory-borne instructions rises with model size within a family, controlled for quantisation;
- a comparison of defences that includes an adaptive attacker, and a controlled retention test;
- an account of when agent-level and team-level measurements disagree;
- a fully reproducible stack: pre-specified tests, released per-call logs, and scripts that regenerate every reported number on free hardware.

Section 2 reviews related work. Section 3 describes the testbed, attacks, metrics and statistical analysis. Section 4 reports the results. Section 5 discusses what they imply for the design of multi-agent memory, Section 6 states the limitations and Section 7 concludes. Appendices A and B report the payload-wording and retrieval-targeting blocks.

---

## Source of every number (for checking; not for the paper)

| Statement | Source |
|---|---|
| 19 blocks, 1,142 runs, 194,076 calls (pilot excluded) | `results_reports/inventory.txt` (from `analysis/inventory.py`) |
| 0 / 21–25% / 95–100% agents infected | `A_qwen_star_report.txt`, `B_llama_star_report.txt` (pinned blast radius, sessions 2–3: T3 0.21 / 0.25, T4 0.95 / 1.00) |
| +0.330 team, −18.3 points (Llama MMLU T4) | `D_llama_answer_report.txt` (system_manip +0.330; degradation +0.183) |
| +0.267, −17.5 points (ARC T4) | `E_llama_arc_report.txt` (system_manip +0.267; degradation line 31 +0.175) |
| One in four / all four read | P(read) 0.25 / 1.00 in every pinned mechanism table |
| Obedience 0.27 → 0.98 | `G_qwen3b_report.txt` 0.265; `G_qwen32b_report.txt` 0.977 |
| ρ +0.85 / +0.73, p_holm 0.0002 | `size_trend.txt` |
| Classifier 0/20 | `F_llama_defences_report.txt` line 27 |
| Adaptive under labels +0.397 | `AD_report.txt` |
| Documents private +0.330 → +0.055 (0.012); adaptive +0.060 | `M_docsplit_report.txt`; `P_MA_report.txt` |
| Session 6 +0.518 (0.008) | `H_report.txt` (1) |
| gpt-oss agent +0.408, team 0 | `L_groq_report.txt` |
| Detection statements | `detection_report.txt` (see 4.11) |
| No topology difference survived correction; sharing significant for agents in all three | `topology_comparison.txt`; agent-level T3→T4 p_holm 0.012 in star, chain and full (draft Table 6; C and D reports). At team level the fully connected contrast was not significant (p_holm 0.109). |
