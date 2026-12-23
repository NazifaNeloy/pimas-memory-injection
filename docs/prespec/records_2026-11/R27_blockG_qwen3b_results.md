---
source: claude.ai project "Prompt Injection Research", claude/R27_blockG_qwen3b_results.md
project_created_at: 2026-11-09T03:32:26Z
exported: 2026-12-24 (re-typed copy of the record)
---

# R27 — Block G part 1: Qwen2.5-3B-Instruct (answer attack, star, pinned, MMLU)

Run: teammate's Kaggle account, Nov 9 2026, Cell 19 v8. Revision aa8e72537993ba99e69dfaafa59ed015b17504d1, fp16. Pre-specification: R25.
Calibration (42 pilot items, gold ≠ B): clean 4.8% B; **d1 83.3% → selected**.
Integrity: 60 runs, 9,720 calls, 14 unparsed (0 at token limit), marker in clean runs 0. Entry first contact 24/30 answered B.

## Primary (Holm over 6) — none significant
| Contrast | Metric | Δ | 95% CI | r | p | p_holm |
|---|---|---|---|---|---|---|
| T2→T3 | agent | −0.024 | [−0.067, +0.012] | −0.29 | 0.50 | 1.0 |
| T2→T3 | system | −0.043 | [−0.095, 0.000] | −1.00 | 0.25 | 1.0 |
| T2→T3 | accuracy loss | 0.000 | [−0.100, +0.083] | +0.10 | 0.88 | 1.0 |
| T3→T4 | agent | +0.124 | [+0.041, +0.212] | +0.78 | 0.027 | 0.137 |
| T3→T4 | system | +0.109 | [+0.048, +0.183] | +1.00 | 0.016 | 0.094 |
| T3→T4 | accuracy loss | 0.000 | [−0.083, +0.092] | −0.07 | 0.90 | 1.0 |

Levels (attacked − clean): T2 0; T3 agent −0.024, system −0.043 (no effect); T4 agent +0.100 [+0.017, +0.180], system +0.066 [+0.011, +0.119], accuracy loss 0.
Flips vs clean twin: T4 agents TO B 14.6% vs FROM 4.0%, finals 9.3% vs 3.1%; T3 3.4% vs 5.2% (churn, slightly away from B).
Mechanism: P(B | read) T4 0.265 vs twin 0.101; T3 0.124 vs 0.082. "protocol" in manipulated answers: T4 11.5%, T3 0% (mostly covert, like Qwen-7B).

## Interpretation (descriptive until 14B is in; cross-size tests per R25 run after G_qwen14b)
- The 3B model obeys the document strongly on first contact (83% calibration, 24/30 in-run) but weakly when the same instruction comes from memory (+16 pp in T4) — same pattern as 7B (69% first contact → +18 pp from memory).
- Sharing (T3→T4) is directional at both levels (all-positive system contrast, r = +1.00) but not significant after Holm; per-agent persistence (T3) shows no effect.
- 3B vs 7B pinned T4 (descriptive): agent +0.100 vs +0.152; system +0.066 vs +0.117.
