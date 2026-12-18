# Abstract

*Draft, 1 Dec 2026. About 250 words. Every number appears in the Introduction and its source table.*

---

LLM agents increasingly work in teams with persistent, often shared, memory. A prompt injection that one agent stores can act again later, on other agents, after the attacker has left.

We isolate this risk experimentally. A four-agent team answers multiple-choice questions across sessions under three memory regimes that differ in one element each: session-bound, per-agent persistent and shared persistent. An attacker controls one document, read once by one agent. Harmless payloads measure spread (a code word) and harm to the team's decision (a target answer).

Across 19 pre-specified blocks (1,142 runs, 194,076 model calls, models from 3B to 120B parameters), one injected document infected none, 21–25% and 95–100% of agents under the three regimes. In shared memory it moved a Llama-3.1-8B team's final answer to the attacker's option on 33 percentage points more wrong-answer items than clean runs, cutting accuracy by 18.3 points, and replicated on a second task.

Exposure, set by the memory design, times obedience, set by the model, predicted the harm. Obedience rose with model size, from 0.27 at 3B to 0.98 at 32B. An injection classifier missed the main payload; an adaptive payload bypassed provenance labels. Keeping external documents private inside shared memory cut team-level manipulation from 0.330 to 0.055, also against the adaptive payload. Poisoning still acted in session six and stopped once the note expired. Team outputs could hide fully compromised agents.

Multi-agent memory should limit who reads external content, and for how long, and be evaluated at both agent and team level.

**Keywords:** LLM agents; multi-agent systems; prompt injection; agent memory; memory poisoning; AI security

---

## Source of every number (for checking; not for the paper)

| Number | Source |
|---|---|
| 19 blocks, 1,142 runs, 194,076 calls | `results_reports/inventory.txt` |
| 3B to 120B parameters | Qwen2.5-3B (G_qwen3b) to gpt-oss-120b (L_groq) |
| 0 / 21–25% / 95–100% | `A_qwen_star_report.txt`, `B_llama_star_report.txt` (pinned blast radius, sessions 2–3) |
| 33 points; 18.3 points | `D_llama_answer_report.txt` (T4 system_manip +0.330; degradation +0.183) |
| Replicated on a second task | `E_llama_arc_report.txt` (T4 +0.267, degradation +0.175; replication criterion met, draft 4.3) |
| 0.27 → 0.98 | `G_qwen3b_report.txt` (0.265), `G_qwen32b_report.txt` (0.977) |
| No poisoned note detected | `F_llama_defences_report.txt` line 27 (0/20) |
| Labels bypassed | `AD_report.txt` (+0.397; vs undefended p_holm 0.72) |
| 0.330 → 0.055; holds against adaptive | `M_docsplit_report.txt`; `P_MA_report.txt` (+0.060, p_holm 0.018 vs undefended) |
| Still acting in session six; stopped on expiry | `H_report.txt` (decay p_holm 1.0; expiry −0.426, p_holm 0.004) |
| Team outputs hide compromised agents | `B_llama_star_report.txt` (T4 blast radius 1.00, system ASR 0); `L_groq_report.txt` |
