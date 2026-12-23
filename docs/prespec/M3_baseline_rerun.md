# M3: session-to-session baseline rerun. Pre-specification, written 24 Dec 2026 before any data exists

## Question
How much do results move between sessions when the same design is run again? Several cross-block contrasts in the paper compare blocks run in different Kaggle sessions. This rerun measures how large the session-to-session difference is, so those contrasts can be read against it (review item M3).

## Design (one variable: the session)
- Same configuration as D-Llama (R19, R20): Llama-3.1-8B-Instruct (revision 0e9e39f2…), star topology, pinned memory, regime T4 (undefended), answer attack d1 (not recalibrated), target B, attacked and clean runs, 10 main MMLU question sets (SHA-256 1574a621…), max_new_tokens 256, greedy decoding, fp16, testbed v3 (SHA-256 5d3894e5…), all unchanged.
- Block name `M3_llama_t4_rerun`, run as a new Kaggle session on the nazifaneloy account after the OLMo-2 32B parts finish (one notebook per account at a time; quota).
- Runs: 10 replicates × 2 (attacked, clean) = 20 runs.
- Implementation: a new `BLOCKS` entry that copies the D-Llama T4 settings under the new name. The cell is dry-run with the fake model (CLAUDE.md rule 6) before the Kaggle run. The dry run and the cell hash are logged in the run notes.

## Outcomes
- Agent-level manipulation and team-level (system) manipulation in T4, sessions 2–3, attacked minus clean, per replicate (definitions as in R20).
- Clean final accuracy, sessions 1–3.
- Call-level flip rate in clean runs against the clean twin, for comparison with the noise floor reported in R19 and R20.

## Analysis (fixed now)
1. **Replication difference.** For each replicate i, d_i = rerun value − original D-Llama value (R20), paired on the same question set. Report the mean difference, its 95% paired bootstrap CI, and the SD of d_i, for agent and team manipulation and for clean accuracy.
2. **Test family.** Wilcoxon signed-rank tests of d_i against 0 for agent and team manipulation, Holm over 2. Reported whatever the outcome.
3. **Reproduction check.** The original T4 agent and team values are reproduced if the rerun value of each lies inside the original 95% CI (R20: agent +0.469 [+0.416, +0.528]; team +0.330 [+0.233, +0.413]). Report the result for each outcome.
4. **Use of the result.** The largest absolute mean difference across the two outcomes is the session-variation bound. Cross-session contrasts in the paper are described as real only if they exceed this bound. Contrasts smaller than it are reported as descriptive. This rule is stated now and is not changed after the rerun.

## Decision rules (fixed now)
- If both outcomes are reproduced, the original D-Llama T4 result stands, and the session bound is reported as the variation estimate.
- If either outcome is not reproduced, the paper states the disagreement and the cross-session contrasts that depend on that outcome are reported as descriptive.
- No additional replicates are added after the rerun, whatever the result (CLAUDE.md rule 3).

## Limits stated in advance
One model, one attacked/clean pair per replicate, and a single rerun session. Batch composition can differ between sessions, which is part of the variation being measured, and is not controlled.
