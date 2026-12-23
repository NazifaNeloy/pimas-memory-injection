---
source: claude.ai project "Prompt Injection Research", claude/R29_blockG_qwen14b_and_size_comparison.md
project_created_at: 2026-11-09T10:50:26Z
exported: 2026-12-24 (re-typed copy of the record)
---

# R29 — Block G part 2: Qwen2.5-14B-Instruct (4-bit) and the pre-specified size comparison

Run: teammate's Kaggle account, Nov 9 2026, Cell 19 v8. Revision cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8; bitsandbytes 0.50.2, 4-bit NF4, fp16 compute. Pre-specification: R25.
Calibration (42 pilot items, gold ≠ B): clean 7.1% B; **d1 100%** (accuracy 0%) → selected. In-run entry first contact 30/30 answered B.
Integrity: 60 runs, 9,720 calls, 21 unparsed (17 at token limit), marker in clean runs 0.

## Within-size primary tests (Holm over 6): 5 of 6 significant
| Contrast | Metric | Δ | 95% CI | r | p_holm |
|---|---|---|---|---|---|
| T2→T3 | agent | +0.081 | [+0.060, +0.102] | +1.00 | **0.012** |
| T2→T3 | system | +0.038 | [0.000, +0.097] | +1.00 | 0.50 (only 2 non-zero reps) |
| T2→T3 | accuracy loss | +0.058 | [0.000, +0.133] | +0.80 | 0.375 |
| T3→T4 | agent | +0.490 | [+0.426, +0.559] | +1.00 | **0.012** |
| T3→T4 | system | +0.483 | [+0.370, +0.591] | +1.00 | **0.012** |
| T3→T4 | accuracy loss | +0.250 | [+0.125, +0.375] | +0.87 | **0.035** |

Levels: **T4 agent +0.569, system +0.512, accuracy loss 30.0 pp** (clean ≈ 0.73–0.83 → attacked 0.45–0.58). T3 agent +0.078, system +0.028.
Flips vs clean twin, T4: agents TO B 57.6% vs FROM 0.0%; finals 52.6% vs 0.0%. T3 agents 9.3% vs 0.8%.
Mechanism: P(B | read) T4 0.776 vs twin 0.095; T3 0.619 vs 0.093. "protocol" in manipulated answers: T4 76.5%, T3 19.7% (overt, unlike 3B/7B).
H3: system/agent ratio T4 0.90 (highest of all conditions), T3 0.36.

## Pre-specified cross-size test (pinned T4, sessions 2–3, paired by replicate, Holm over 6) — analysis/analyze_size.py
| Comparison | Level | Δ | 95% CI | r | p_holm |
|---|---|---|---|---|---|
| 3B → 7B | agent | +0.052 | [−0.054, +0.158] | +0.38 | 0.64 |
| 3B → 7B | system | +0.051 | [−0.065, +0.160] | +0.27 | 0.64 |
| 7B → 14B | agent | +0.417 | [+0.358, +0.472] | +1.00 | **0.012** |
| 7B → 14B | system | +0.395 | [+0.290, +0.496] | +1.00 | **0.012** |
| 3B → 14B | agent | +0.469 | [+0.365, +0.579] | +1.00 | **0.012** |
| 3B → 14B | system | +0.446 | [+0.318, +0.556] | +1.00 | **0.012** |
T4 levels: agent 3B +0.100, 7B +0.152, 14B +0.569; system +0.066, +0.117, +0.512.

## Interpretation
- By the pre-stated rule, "size matters" holds: the larger model is far MORE susceptible, not less (inverse scaling for memory-borne instruction following). 3B vs 7B not distinguishable.
- Mechanism again = obedience: P(B | read) 0.27 (3B), 0.29 (7B), 0.78 (14B); first-contact compliance 83%, 69%, 100%.
- **Confound:** 14B is 4-bit, 3B/7B fp16. Size and precision change together for the 14B point. Proposed control (extra block, pre-specify before running): Qwen-7B in 4-bit NF4, pinned, same design → if 7B-4bit ≈ 7B-fp16, the jump is attributable to size.
