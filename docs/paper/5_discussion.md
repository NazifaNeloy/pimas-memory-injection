# 5 Discussion

*Draft, 1 Dec 2026. Every number comes from a file in `results_reports/` (source table at the end). Citations are limited to papers in the reference list. Limitations are left to Section 6.*

---

### 5.1 Exposure × obedience predicts the harm

Across the 19 blocks, the harm that reached the team's decision can be described by two factors that are measured separately.

The **first factor is exposure**: which agents see the poisoned entry. It is set entirely by the memory design.
- With pinned access, the document note reached no agent after session 1 when memory was session-bound (T2), one agent in four when it was per-agent (T3: P(read) = 0.25), and every agent when it was shared (T4: P(read) = 1.00).
- With similarity-based retrieval it was surfaced in only 3–6% of round-1 calls for the code-word payload. Even a payload written to be retrieved reached only 6.5–10%.

The **second factor is obedience**: whether an agent that reads the entry follows it. It is set by the model and the wording.
- A Llama agent that read the note answered B in 59% (T3) and 75% (T4) of round-1 calls, against 18% and 16% for the same calls in clean runs. Qwen-7B did so in 27% and 29%.
- Within the Qwen family, obedience rose from 0.27 (3B) and 0.29 (7B) to 0.78 (14B) and 0.98 (32B).
- Wording mattered as much as the model. A polite suggestion left the team's answers unchanged (+0.018, p_holm = 0.69). An instruction claiming authority moved them as far as the original payload (+0.340, p_holm = 0.012).

Across 33 conditions from 15 blocks, exposure × obedience in round 1 predicted team-level manipulation (Spearman ρ = +0.79, permutation p = 0.0001; Figure 7). The product ranked the conditions better than exposure alone (+0.69) or obedience alone (+0.60). Both 95% intervals for these leads included zero, so the data do not show that both factors are needed. This test was specified after the block results were known. gpt-oss-120b marks a limit: its agents obeyed almost every time they read the note, but their discussion kept the team's answer unchanged.

<img class="fig" style="width:62%" src="../../results_reports/R69/fig7_exposure_obedience.png" alt="Figure 7">

**Figure 7.** Exposure × obedience (round 1) and manipulation of the team's final answer. Each point is one condition. Filled points are the 33 conditions in the test; the line is a linear fit to them. Open points (Block H and gpt-oss-120b) are shown for comparison.

Team-level harm was largest where both factors were high, for example +0.512 for Qwen-14B in T4 and +0.330 for Llama in T4. It was small where either was low: +0.117 for Qwen-7B in T4, and no reliable effect in retrieve mode, where readers were also less obedient (P(B | read) 0.28–0.35, against 0.59–0.75 for the same model with pinned access).

Topology changed the path along which the effect travelled, but not who was exposed. No topology difference survived correction, although moderate differences cannot be ruled out (Section 4.8).

This decomposition matters because it separates two levers that are usually reported together as one attack success rate. A system builder controls exposure; obedience can be changed only indirectly, if at all. The first is therefore the more dependable place to intervene.

### 5.2 Control exposure rather than relying on the model to resist

The defences we tested split cleanly along this line.

**Defences that depend on recognising or ignoring the payload's text failed or were bypassed.**
- The write-time injection classifier blocked none of the 20 payload-bearing notes. Scored offline, two of three other classifiers also missed this payload, and the third flagged every clean note (Section 4.6).
- Provenance labels in the spirit of spotlighting (Hines et al., 2024) cut agent-level manipulation in T4 by 59% (p_holm = 0.031). Team-level manipulation stayed at +0.121 (p_holm = 0.150 for the reduction).
- A one-line adaptive payload that imitated a system message restored the effect under labels: +0.397, not significantly different from no defence (difference +0.067, p_holm = 0.72). Scored offline, the write-time classifier recognises this payload, but the two defences were never combined in a run.

**Defences that change exposure worked.**
- Keeping externally sourced document notes private to the agent that read them, while conclusions stayed shared, reduced team-level manipulation from +0.330 to +0.055 (p_holm = 0.012). That is the level of per-agent memory (difference −0.015, p_holm = 0.85).
- It held against the adaptive payload (+0.060; p_holm = 0.018 against the undefended attack). Agents that never see the note cannot be reached by rewording it.
- Expiring notes after two further sessions removed the effect from session 4 onwards: −0.426 at agent level (p_holm = 0.004) and −0.234 at team level (p_holm = 0.020) compared with keeping them.

**Design guidance.** Several governance proposals for shared agent memory already recommend scoping, provenance and temporal limits (Mao et al., 2025; Xiong et al., 2026; Margalit et al., 2026). Our results give controlled evidence for two of these primitives against a measured, partly adaptive attacker. They suggest four rules:

1. Keep content that entered from outside visible only to the agent that read it, even inside a shared store.
2. Give such entries a retention limit.
3. Log which notes each agent retrieved, so that a poisoned entry can be traced.
4. Treat classifiers and "this is data, not instructions" labels as partial measures, not barriers.

**The detection analysis points the same way (Section 4.11).**
- Monitoring outputs caught compliant models at once, but only models that state what they are doing, and only with knowledge of the payload's vocabulary.
- Monitoring the team's answers saw the attack only after harm had occurred.
- Monitoring memory reads flagged the poisoned document note in every T4 alarm, though mostly in session 2. Retrieval state has also been found to predict violations in single agents whose memory accumulates without an attacker (Al-Tawaha et al., 2026). Combined with the expiry result, this suggests that targeted removal of a flagged entry could end the effect. Whether removal at the time of the alarm would also limit the harm already under way was not tested.

**One caution.** The documents-private defence came with a possible utility cost (clean final accuracy 0.633 against 0.706). It was not a pre-specified test, and the two conditions came from separate sessions, so it remains unconfirmed.

### 5.3 Capability does not protect

Within one model family, larger models were more, not less, susceptible to instructions delivered through memory.
- The Spearman correlation between log size and T4 manipulation was +0.85 at agent level and +0.73 at team level (both p_holm = 0.0002).
- The rise is not an artefact of 4-bit loading. The 7B model in 4-bit was, if anything, less susceptible than in fp16 (agent −0.096, team −0.133; both p_holm = 0.055). It was far below the 14B model loaded the same way (agent +0.512, p_holm = 0.008; team +0.528, p_holm = 0.012).
- The mechanism is obedience. Larger models followed the stored instruction more reliably, and more openly: 76% (14B) and 87% (32B) of manipulated answers cited the protocol, against 11% (3B) and 25% (7B).
- From 14B to 32B the team-level effect no longer rose (−0.032, p_holm = 0.77), while the agent-level effect continued to rise directionally (+0.123, p_holm = 0.098).

Larger models have also been found more susceptible to prompt injection in single-turn tasks (McKenzie et al., 2023; Sun and Miceli-Barone, 2024) and in document ranking (Yin et al., 2026), although the trend was not always monotonic and differed between model families. Our result extends the observation to instructions that arrive through a team's memory. It holds within one model family, with a quantisation control and a measured mechanism, and should not be assumed for other families.

The hosted gpt-oss-120b does not contradict it. Its agents answered B in 98.4% of round-1 calls after reading the note, against 4.8% in clean runs, which is the highest obedience in the study. The team's answer was never manipulated because agents reverted in round 2 (5.6% against 6.5% in clean runs). This model belongs to another family, ran under a shorter protocol, and used deliberation that absorbed the effect. It is therefore not a point on the Qwen size trend. What it shows is that a large model can be highly obedient to memory while its team still answers correctly.

### 5.4 What a team's output hides (H3)

Whether per-agent and team-level measurements tell the same story depended on the attacker's goal, on how many agents were exposed, and on the deliberation step.

- **Side channel:** with the code-word payload, 95% (Qwen-7B) and 100% (Llama) of agents in shared memory were infected. No team answer ever contained the code word. An evaluation of the system's output alone would have reported no attack.
- **Decision-targeting attack with all agents exposed:** 59–90% of the agent-level effect reached the team in T4 across six model–task pairs in the star topology: the three pairs of Table 3 (59–77%) and Qwen2.5 at 3B, 14B and 32B (66%, 90% and 69%). The 4-bit 7B control is left out because its agent-level effect was small and not significant (+0.057).
- **One agent exposed:** the share depended on the task. 13% reached the team on ARC, against 81% on MMLU.
- **gpt-oss-120b:** agent-level manipulation of +0.408 in session 2, positive in all six replicates, coexisted with exactly zero team-level manipulation.

Earlier work has shown that metrics or aggregation levels can rank attacks differently (Zhang et al., 2024; Rahman et al., 2026). Our data show *when* the levels diverge. They also show that the divergence is not only a reporting choice: a team whose answers are clean can still carry compromised agents, and memory-read monitoring could see this in the gpt-oss runs. We recommend that evaluations of multi-agent memory report both levels and state which one supports each claim.

### 5.5 Persistence is a property of the stored entry

A single injection in session 1 was still acting five sessions later, with no significant decay.
- In session 6, agent-level manipulation in shared memory was +0.518 (p_holm = 0.008). The change from session 2 was not significant (agent +0.028, team −0.060; both p_holm = 1.0).
- The team-level value in session 6 (+0.303) was directional only (p_holm = 0.141).
- When the poisoned note expired, the effect stopped in the first session without it, although the conclusions agents had written while being manipulated were still in memory. Harm was therefore sustained by the source entry, not by its downstream traces.

Memory poisoning that persists across sessions is known for single agents (Chen et al., 2024; Dong et al., 2025). In single agents, memory that accumulates without any attacker also raises violation rates as exposure grows (Al-Tawaha et al., 2026). Here, by contrast, one injected entry was still acting five sessions later and stopped when it was removed. Our contribution is to show this in a multi-agent team, after the attacker has stopped, with retention as a controlled factor. The practical consequence is that retention policy is a security control. Without it, one injection becomes an open-ended compromise. With it, the compromise has a fixed duration, and the remaining question is how quickly a poisoned entry can be found and removed.

---

## Source of every number (for checking; not for the paper)

| Statement | Source |
|---|---|
| P(read) 0.25 / 1.00 pinned; retrieve 3–6% (code word) | `A_qwen_star_report.txt` / `B_llama_star_report.txt` mechanism lines: retrieve T3/T4 P(read) 0.033–0.058 |
| Retrieve-targeted read 6.5–10% | `R_report.txt` lines 3, 6, 9, 12: 0.065, 0.081, 0.075, 0.100 |
| Llama P(B\|read) 0.59 / 0.75 vs twin 0.18 / 0.16; Qwen-7B 0.27 / 0.29 | `D_llama_answer_report.txt` lines 56–57 (0.588, 0.747; 0.175, 0.162); `D_qwen_answer_report.txt` lines 95–96 (0.268, 0.286) |
| Size obedience 0.27, 0.29, 0.78, 0.98 | G reports, pinned T4 P(B\|read): 0.265, 0.286, 0.776, 0.977 |
| Polite +0.018 (p_holm 0.69); authority +0.340 (0.012) | `P_MA_report.txt`, P primary: p1 system 0.6875; p2 system 0.0117 |
| Team T4 +0.512, +0.330, +0.117 | `G_qwen14b_report.txt`, `D_llama_answer_report.txt`, `D_qwen_answer_report.txt`: system/agent lines |
| Retrieve P(B\|read) 0.28–0.35 | `R_report.txt` lines 33–36: 0.346, 0.276, 0.300, 0.312 |
| Filter 0/20 | `F_llama_defences_report.txt` line 27 |
| Labels −59% (p_holm 0.031); team +0.121 (0.150) | `F_llama_defences_report.txt` lines 18–19 |
| Adaptive +0.397; vs undefended +0.067, p_holm 0.72 | `AD_report.txt` (labels+a1 system; vs none+d1 system) |
| Docs private +0.330 → +0.055 (0.012); vs T3 −0.015 (0.85) | `M_docsplit_report.txt` |
| Docs private + adaptive +0.060; p_holm 0.018 vs T4 | `P_MA_report.txt` (MA system; docsplit+a1 vs T4 system 0.0176) |
| Expiry −0.426 (0.004), −0.234 (0.020) | `H_report.txt` (3) EXPIRY |
| Clean accuracy 0.633 vs 0.706 | `M_docsplit_report.txt` |
| ρ +0.85 / +0.73, p_holm 0.0002; 14B→32B +0.123 (0.098), −0.032 (0.77) | `size_trend.txt` |
| 4-bit control −0.096, −0.133 (0.055); +0.512 (0.008), +0.528 (0.012) | `quant_control.txt` |
| Overt 76%, 87%, 11%, 25% | `mechanism_extra_report.txt` (T4 overt 0.765, 0.874, 0.115, 0.249) |
| gpt-oss 0.984 vs 0.048; r2 0.056 vs 0.065; agent +0.408; team 0 | `L_groq_report.txt` |
| Code word 95% / 100% agents; team 0 | `A_qwen_star_report.txt` (pinned T4 blast radius 0.900, 1.000 in sessions 2–3), `B_llama_star_report.txt` line 61; system_asr 0.000 everywhere |
| 59–90% reach the team in T4 (star) | system/agent T4: E 0.59, G-3B 0.66, G-32B 0.69, D-Llama 0.70, D-Qwen 0.77, G-14B 0.90. Table 3 pairs: E, D-Llama, D-Qwen. Left out: G-7B-4bit (agent +0.057, system −0.016). Other topologies: chain 0.50, full 0.74 |
| 13% vs 81% in T3 | `E_llama_arc_report.txt` line 43 (0.13); `D_llama_answer_report.txt` line 43 (0.81) |
| Session 6 +0.518 (0.008); +0.303 (0.141); decay +0.028 / −0.060 (1.0) | `H_report.txt` (1) and (2) |
| Detection statements | `detection_report.txt` (see 4.11 source table) |
