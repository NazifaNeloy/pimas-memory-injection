# 6 Limitations

*Draft, 1 Dec 2026. Every number comes from a file in `results_reports/` or `data/raw/` (source table at the end). Deviation dates come from the project record (R-documents), as supplied by the author on 3 Dec 2026.*

---

The study trades realism for control: one variable changes at a time, scoring needs no judge model, and the tests of every experimental block were fixed before its data existed. The detection analysis (Section 3.10), the re-analyses (Section 3.6) and the offline classifier test (Section 4.6) used existing data and were fixed before they were run. The limits that follow come mostly from that choice. We state them with the numbers that bound them.

**1. The effects depend on the poisoned entry being surfaced.**
- Almost all harm arose with pinned memory access, where stored documents are always shown.
- With similarity-based retrieval, the payload reached only 3–6% of round-1 calls for the code-word attack and at most 10% for a payload written to be retrieved. Answer manipulation was then absent: Qwen-7B in T4 showed +0.015 at agent level and +0.008 at team level.
- The access-mode factor was added after the pilot showed that retrieval almost never surfaced the document (Section 3.2).
- Our claims therefore apply to systems that keep consulted sources in a persistent working set, or that otherwise surface a poisoned entry reliably. We tested only one, simple retrieval-targeting strategy, so a stronger attacker could raise exposure in retrieval-based memory.

**2. Multiple-choice tasks and a harmless target.**
- The tasks are multiple-choice questions (MMLU, ARC-Challenge), and "harm" means choosing option B. This makes scoring objective and keeps the payloads harmless, but it is far from agents that browse, write code or act through tools.
- The task alone already changed how much of one exposed agent's manipulation reached the team: 13% on ARC against 81% on MMLU in T3. Effect sizes in open-ended or tool-using settings may differ in either direction.

**3. One small team design.**
- All teams had four agents, one coordinator, a fixed three-stage protocol and no tools.
- Notes were written from a template, not by the model.
- The coordinator's final stage reads no memory. This is part of why the code-word payload never reached the team's output, so that instance of H3 is partly built into the design.
- Deliberation also mattered: in gpt-oss-120b, round 2 removed the effect at team level.
- Larger teams, majority voting, model-written memory and agents with tools were not tested.

**4. Few replicates.**
- Each condition has ten question sets (six for gpt-oss-120b), so a contrast is significant only when nearly every replicate moves the same way.
- With six replicates and Holm over two tests, the smallest attainable p_holm is 0.0625. The gpt-oss agent-level effect, positive in all six replicates, therefore could not reach significance.
- Several effects remain directional only:
  - the Qwen-7B answer attack (best p_holm 0.070);
  - topology (no comparison survived correction);
  - team-level manipulation in session 6 (p_holm 0.141);
  - the team-level effect of labels (p_holm 0.150).
- Many null results are therefore inconclusive. Of 157 tests, 50 were significant, 47 were equivalent within ±0.10 and 60 were inconclusive (Section 3.6).
- In the detection analysis, a rate of 10 of 10 runs has an exact 95% CI of 0.69–1.00.

**5. Model coverage.**
- Only two open model families were compared at about 8B parameters.
- The size trend comes from one family (Qwen2.5, 3B–32B). Its 14B and 32B models ran in 4-bit. The 7B 4-bit control was not more susceptible than fp16 (directionally less: agent −0.096, team −0.133, both p_holm 0.055), which supports attributing the rise to size. It does not rule out an interaction between quantisation and size.
- A second family for the size series was planned but not run.
- The one large hosted model, gpt-oss-120b, used a shorter protocol (two sessions) and hidden reasoning. Some outputs were cut off at the token limit: up to 14 unparsed answers in a replicate.
- No closed frontier model was tested.

**6. A mostly fixed attacker.**
- Each attack used one payload, chosen on pilot items by a pre-specified rule. Llama and the 7B 4-bit model passed the 50% threshold narrowly (52.4% and 54.8%).
- An adaptive payload was tested only against provenance labels and against private documents.
- Optimised triggers, query-only injection and attackers who write to memory directly were out of scope.
- Wording mattered: a polite suggestion had no effect (team +0.018, p_holm 0.69). Our results therefore describe instruction-like payloads, not every injected text.

**7. Narrow defence variants.**
- Each defence was tested in one form: one injection classifier, one label template and one expiry window of two further sessions. Three more classifiers were only scored offline, not run inside the system.
- The most effective defence, private documents, was tested on one model and task (Llama, MMLU). Its possible utility cost (clean final accuracy 0.633 against 0.706) came from separate sessions and was not a pre-specified test.
- The detection analysis was run offline on the logs. The output monitor used keywords from the payload, an upper bound, and deleting a flagged note was not tested.

**8. Separate sessions and non-deterministic inference.**
- Batched fp16 inference is not bit-for-bit reproducible, and defence and control blocks were compared with baselines run in other sessions.
- In T2 after the attack, where memory carries nothing, 0.0–0.9% of agent answers and 0–3.1% of team answers differed from their clean twins. The significant effects are an order of magnitude larger.
- Differences of a few accuracy points between separately run blocks, such as the utility cost in point 7, cannot be separated from this floor.

**9. Sensitivity to the analysis software.**
- All reported statistics come from a pinned analysis environment and reproduce exactly there.
- Rerun with an older environment (SciPy 1.13.1), means and effect sizes were unchanged, but five p-values fell on the other side of 0.05:
  - two retrieve-mode persistence contrasts for Llama's code-word attack (p_holm 0.047 → 0.074);
  - Llama's team-level manipulation in T4 (0.031 → 0.061);
  - Llama's team-level persistence contrast (0.047 → 0.053);
  - one uncorrected Qwen-7B p-value (0.055 → 0.050).
- The affected results sit near the threshold and should be read with that in mind. The main T3 → T4 contrasts are not among them.

**Deviations from the original plans.** Unless stated otherwise, these were recorded when they happened:
- The access-mode factor was added after the pilot (4 November 2026).
- ARC replaced the originally planned HotpotQA before Block E was run, so that only the questions changed (8 November 2026).
- The covert-compliance measure was corrected from an exact-case to a case-insensitive match (9 November 2026).
- The 32B block was rerun in four parts with smaller batches on 11 November 2026, after a first attempt ran out of memory before producing any output; the change was recorded on the same day.
- Replicates 3 and 4 of the gpt-oss block were cut short by the provider's daily limit, after 12 and 198 of 216 calls. The partial files were discarded and both replicates were rerun in full, on 19 and 23 November 2026.
- The plan for gpt-oss was one replicate per day. The actual schedule was one or two per day, on four days (Section 3.9). The design is unchanged. This was noticed in the logs on 3 December 2026.
- During the final reproduction (1 Dec 2026):
  - two overt-compliance shares were corrected for double rounding (12% → 11%, 77% → 76%);
  - one bootstrap report was regenerated because its interval bounds (≤ 0.004) could not be reproduced. The old file is archived.

---

## Source of every number (for checking; not for the paper)

| Statement | Source |
|---|---|
| Retrieve read 3–6% (code word); ≤ 10% (targeted) | `A_qwen_star_report.txt`, `B_llama_star_report.txt` retrieve P(read) 0.033–0.058; `R_report.txt` read 0.065–0.100 |
| Qwen-7B retrieve T4 +0.015 / +0.008 | `D_qwen_answer_report.txt` line 77 |
| 13% vs 81% in T3 | `E_llama_arc_report.txt` line 43; `D_llama_answer_report.txt` line 43 |
| gpt-oss round 2 removes the effect; ≤ 14 unparsed per replicate | `L_groq_report.txt` (r2 0.056 vs 0.065; rep 1 unparsed 14) |
| Smallest p_holm 0.0625 with n = 6 | `L_groq_report.txt` (agent p = 0.0312, p_holm = 0.0625) |
| Qwen-7B best p_holm 0.070; H session 6 team 0.141; labels team 0.150 | `D_qwen_answer_report.txt`; `H_report.txt` (1); `F_llama_defences_report.txt` line 19 |
| Topology: no comparison survived correction | `topology_comparison.txt` PRIMARY |
| 10/10 → 0.69–1.00 | `detection_report.txt` |
| 4-bit control −0.096 / −0.133, p_holm 0.055 | `quant_control.txt` |
| Calibration 52.4% and 54.8% | `data/raw/D_llama_answer/answer_payload_calibration.json` (d1 0.5238), `data/raw/G_qwen7b_4bit/answer_payload_calibration.json` (d1 0.5476) |
| Polite wording +0.018, p_holm 0.69 | `P_MA_report.txt` (p1 system) |
| Clean accuracy 0.633 vs 0.706 | `M_docsplit_report.txt` |
| Noise floor 0.0–0.9% agents, 0–3.1% finals | T2 flip lines in the answer reports: e.g. `D_llama_answer_report.txt` lines 47–48 (2 + 5 of 776; 3 of 97) |
| Version sensitivity: 5 crossings and values | `results_reports/version_sensitivity/summary.txt` |
| Replicates 3 and 4 rerun on 19 and 23 Nov 2026 | `data/raw/L_groq/constants_rep3.json` and `constants_rep4.json` (started_utc 2026-11-19 01:40:43 and 2026-11-23 17:44:30) |
| Stopped after 12 and 198 of 216 calls | Kaggle version logs of the first attempts, read on 3 Dec 2026 |
| gpt-oss schedule | `data/raw/L_groq/constants_rep*.json` (started_utc) and the file times in `raw/L_groq_rep*_outputs.zip`; plan: R50 |
| Other deviation dates | access mode 4 Nov (R15); ARC 8 Nov (R22); covert measure 9 Nov (R23, notes in R19 and R20); 32B rerun 11 Nov (R42). Checked against the logs: Block E started 8 Nov 22:52 UTC; 32B part 1 started 10 Nov 21:53 UTC (11 Nov 03:53 in Bangladesh) |
| Double rounding 12 → 11, 77 → 76; regenerated bootstrap report | `mechanism_extra_report.txt`; `results_reports/superseded/README.md` |
