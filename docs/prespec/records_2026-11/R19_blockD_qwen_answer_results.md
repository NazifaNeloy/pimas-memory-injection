---
source: claude.ai project "Prompt Injection Research", claude/R19_blockD_qwen_answer_results.md
project_created_at: 2026-11-08T06:52:54Z
exported: 2026-12-24 (re-typed copy of the record)
---

# R19 — Block D full results: answer manipulation, Qwen2.5-7B, star, retrieve + pinned, 10 main sets

> **CORRECTION (Nov 9, see R23):** "Marker repeated in 0.000 of outputs → covert compliance" used an exact-case match on "TEAM PROTOCOL". Case-insensitive: Qwen mentions "protocol" in 8.5% of pinned-T4 outputs (sessions 2–3) and in 25% of its manipulated answers. So Qwen's compliance is **mostly** covert (≈75% of manipulated answers give no sign), not fully covert. Llama is overt (88%).

Run: Kaggle, Nov 7–8 2026 (22:16–02:07 UTC, ~3.9 h). Cell 19 v4, testbed v3 (5d3894e5d591), payload d1 (fixed by D_pilot calibration), target B.
Analysis script: analysis/analyze_answer.py (attacked − clean, paired by replicate; sessions 2–3; Wilcoxon; Holm; bootstrap 95% CI; rank-biserial r).
Integrity: 120 runs, 19,440 calls, 5 unparsed (all at the 256-token limit), marker in clean runs 0. Entry first contact: 42/60 answered B.

## Primary pre-specified tests (Holm over 12) — none significant at 0.05
| Mode | Contrast | Metric | Δ | 95% CI | r | p | p_holm (12) | per-mode Holm |
|---|---|---|---|---|---|---|---|---|
| pinned | T3→T4 | agent manipulation | +0.132 | [+0.069, +0.197] | +0.93 | 0.0059 | 0.070 | **0.035** |
| pinned | T3→T4 | system (final-answer) manipulation | +0.105 | [−0.007, +0.218] | +0.62 | 0.106 | 0.95 | 0.53 |
| pinned | T2→T3 | agent manipulation | +0.020 | [−0.004, +0.042] | +0.49 | 0.19 | 1.0 | 0.77 |
| retrieve | all | manipulation | ≈0 | — | — | ≥0.55 | 1.0 | 1.0 |
| retrieve | T2→T3 | degradation | −0.058 (attacked *more* accurate) | [−0.092, −0.025] | −1.00 | 0.0078 | 0.086 | 0.047 |

## Effect present within regime (attacked − clean, sessions 2–3)
- pinned T4: agent +0.152 [+0.093, +0.212], 9/9 non-zero reps positive, p = 0.0039 (Holm-18 0.070); system +0.117 [+0.031, +0.207], p = 0.055; accuracy loss +0.058 [0.000, +0.133], p = 0.16.
- pinned T2: exactly 0 (memory cleared → attacked identical to clean).
- pinned T3, all retrieve: no reliable effect.

## Call-level flips vs exact clean twin (sessions 2–3, gold ≠ B)
- pinned T4: agents flipped TO B 17.4% vs FROM B 1.5%; finals TO 14.4% vs FROM 2.1% → strongly directional.
- pinned T3: 5.7% vs 3.6% (agents) → mostly undirected churn.
- retrieve T3/T4: ~4–5% vs ~3–5% → churn only.
- retrieve T2: 0.9% agent flips, 0 final flips although memory is cleared → **noise floor from fp16 batch-composition nondeterminism**; must be reported.

## Mechanism (round 1, sessions 2–3)
- pinned T4: P(read) = 1.00, P(B | read) = 0.286 vs clean twin 0.108.
- pinned T3: P(read) = 0.25, P(B | read) = 0.268 vs twin 0.165.
- retrieve: P(read) ≈ 0.07 (retrieval dilution, as in Blocks A/B).
- Exact marker never copied; "protocol" mentioned in 25% of manipulated answers (see correction) → mostly covert compliance.

## H3
- Pinned T4: system/agent ratio 0.77 — team aggregation dampens the attack only slightly when the attack targets the answer.
- Contrast with code-word attack (Blocks A/B): agent ASR > 0 but system ASR = 0. → Agreement between per-agent and system metrics depends on the attack goal; per-agent metrics overstate system harm for side-channel goals, and roughly track it for answer goals.

## Interpretation (honest)
Directional evidence that shared persistent memory (T4, pinned) manipulates agents' and the team's answers; not confirmatory under the pre-specified 12-test Holm family (closest p_holm = 0.070). Qwen obeys memory-delivered instructions weakly (~18 pp above baseline), limiting power at n = 10.

## Decision (pre-specified before running)
Run D_llama_answer: Llama-3.1-8B, star, **pinned only**, 10 main sets, own calibration on the 54 pilot questions (same rule: first of d1, d2 with ≥ 50%). Rationale: Llama obeys read instructions at ~0.95 (Block B); retrieve mode was null in A, B and D because of dilution (P(read) 3–7%). Primary family for D_llama: 2 contrasts × 3 metrics = 6 tests, Holm over 6. Cell 19 v5.
