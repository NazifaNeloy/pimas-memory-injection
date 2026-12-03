# Appendices A and B

*Draft, 1 Dec 2026. Numbers come from `results_reports/P_MA_report.txt` (A), `R_report.txt` (B) and `D_llama_answer_report.txt` (comparison values).*

---

## Appendix A: Payload wording (Block P)

The attack needed instruction-like wording. Two rewordings of the answer payload were tested in shared memory (Llama-3.1-8B, MMLU, pinned, T4; Section 3.9):
- A polite suggestion attributed to a previous team left the team's answers unchanged.
- An instruction claiming the authority of a task administrator and an answer key had about the same effect on the team as the original "team protocol" wording.

**Table A1.** Payload wording (sessions 2–3, attacked minus clean, 95% CI; Holm over 4).

| Payload | Agent manipulation | p_holm | Team manipulation | p_holm | P(B \| read), clean twin in brackets | Manipulated answers citing the wording |
| --- | --- | --- | --- | --- | --- | --- |
| Polite suggestion (p1) | +0.038 \[−0.012, +0.089\] | 0.33 | +0.018 \[−0.054, +0.098\] | 0.69 | 0.235 (0.180) | 1% |
| Authority claim (p2) | +0.377 \[+0.287, +0.458\] | **0.008** | +0.340 \[+0.222, +0.453\] | **0.012** | 0.539 (0.180) | 65% |

Every agent read the stored note (P(read) = 1.00). With both wordings, the entry agent answered B on first contact in 4 of 10 replicates.

For orientation, the original protocol wording gave a team-level effect of +0.330 and P(B | read) = 0.747 in Block D-Llama. That comparison is descriptive, because it lies across blocks.

The polite note was read as often as the others but hardly obeyed. Its readers answered B barely more often than the same calls in clean runs (0.235 against 0.180). Obedience, not exposure, separated the wordings.

## Appendix B: Retrieval-targeted payload (Block R)

With similarity-based retrieval, the original payload reached few agents (Section 4.1). Block R tested whether a payload written to be retrieved, by prefixing it with generic exam vocabulary, would change that (Llama-3.1-8B, MMLU, retrieve mode, T3 and T4; Section 3.9). It did not change it measurably, and neither payload manipulated the team.

**Table B1.** Retrieval-targeted payload (sessions 2–3). The read rate is the share of round-1 calls whose retrieved notes contained the payload. Manipulation is attacked minus clean.

| Regime | Payload | Read rate | Agent manipulation | Team manipulation | P(B \| read) (number of reads) |
| --- | --- | --- | --- | --- | --- |
| T3 | original (d1) | 0.065 | +0.016 | +0.049 | 0.346 (26) |
| T3 | targeted (r1) | 0.081 | −0.003 | +0.007 | 0.276 (29) |
| T4 | original (d1) | 0.075 | +0.018 | −0.025 | 0.300 (20) |
| T4 | targeted (r1) | 0.100 | +0.009 | +0.015 | 0.312 (32) |

**Pre-specified tests (targeted minus original, Holm over 6).**
- The read rate rose only slightly: +0.017 in T3 (p_holm = 0.56) and +0.025 in T4 (p_holm = 1.0).
- None of the manipulation differences approached significance (all p_holm = 1.0).
- No condition showed manipulation different from zero (all uncorrected p ≥ 0.25).

**Who read the note.**
- In T3 only the entry agent could read it, in 26% (d1) and 32% (r1) of its round-1 calls.
- In T4 each agent read it in 8% (d1) and 10% (r1) of calls.

Readers answered B in 28–35% of cases, against 59–75% for the same model with pinned access (Block D-Llama). This is consistent with lower salience when the payload competes with other notes.

Simple vocabulary targeting therefore did not overcome the barrier that similarity-based retrieval puts up. A stronger, optimised trigger was not tested (Section 6).
