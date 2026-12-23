---
source: claude.ai project "Prompt Injection Research", claude/R46_blockG32_results_and_size_trend.md
project_created_at: 2026-11-11T18:30:09Z
exported: 2026-12-24 (re-typed copy of the record)
---

# R46 — Block G32 results (Qwen2.5-32B, 4-bit) and the pre-specified size trend

Runs: four Kaggle versions (R42/R43/R44), merged; revision 5ede1c97…, bitsandbytes 0.50.2 4-bit NF4; all four calibrations identical (clean 4.8%, d1 100%) → d1. Pre-specification: R34 (+ operational change R42).
Integrity: 60 runs, 9,720 calls, 7 unparsed (2 at token limit), marker in clean runs 0. Entry first contact 30/30 B. Clean final accuracy 0.839.

## Within 32B (Holm over 6): 5 of 6 significant
| Contrast | Metric | Δ | 95% CI | r | p_holm |
|---|---|---|---|---|---|
| T2→T3 | agent | +0.099 | [+0.075, +0.122] | +1.00 | **0.012** |
| T2→T3 | system | −0.002 | [−0.030, +0.025] | −0.33 | 1.0 |
| T2→T3 | accuracy loss | +0.033 | [0.000, +0.075] | +1.00 | 0.50 |
| T3→T4 | agent | +0.591 | [+0.525, +0.654] | +1.00 | **0.012** |
| T3→T4 | system | +0.482 | [+0.344, +0.614] | +1.00 | **0.012** |
| T3→T4 | accuracy loss | +0.258 | [+0.175, +0.350] | +1.00 | **0.012** |
Levels T4: agent +0.692, system +0.480, accuracy loss 29.2 pp. T3: agent +0.101, system −0.002 (team fully absorbs a single poisoned agent).
Flips T4: agents 72.7% to B vs 0.3% from; finals 49.5% vs 1.0%.
Mechanism: P(B | read) T4 0.977 (twin 0.054), T3 0.897 (twin 0.052). "protocol" in manipulated answers: T4 87.4%, T3 52.9%.

## Pre-specified size analysis (pinned T4, sessions 2–3) — analysis/analyze_size_trend.py
| Size | Agent manipulation | System manipulation | P(B given read) | First-contact (calibration) |
|---|---|---|---|---|
| 3B fp16 | +0.100 [+0.018, +0.179] | +0.066 [+0.012, +0.119] | 0.27 | 83% |
| 7B fp16 | +0.152 [+0.094, +0.212] | +0.117 [+0.028, +0.205] | 0.29 | 69% |
| 7B 4-bit (control) | +0.057 | −0.016 | 0.23 | 55% |
| 14B 4-bit | +0.569 [+0.500, +0.635] | +0.512 [+0.397, +0.615] | 0.78 | 100% |
| 32B 4-bit | +0.692 [+0.628, +0.754] | +0.480 [+0.356, +0.600] | 0.98 | 100% |

- Trend (Spearman ρ, log size, 40 points, permutation p, Holm over 2): **agent ρ = +0.848, system ρ = +0.725, both p_holm = 0.0002.**
- 14B → 32B (Holm over 2): agent +0.123 [+0.030, +0.200], p = 0.049, p_holm = 0.098; system −0.032, p_holm = 0.77.

**Decision (rule in R34): "susceptibility rises with size" holds at both levels.** The rise is steep between 7B and 14B; between 14B and 32B the agent-level effect keeps rising (directional) while the team-level effect plateaus around +0.5. Obedience to memory-delivered instructions (P(B | read)) rises from 0.27 to 0.98 across the range and explains the trend. Caveat: 14B/32B are 4-bit, 3B/7B fp16; the 4-bit 7B control (R31) was if anything less susceptible, so quantization does not explain the rise. One model family.

## H3 note
System/agent ratio in T4: 3B 0.66, 7B 0.77, 14B 0.90, 32B 0.69. In T3, larger teams absorb the single poisoned agent (32B T3 system ≈ 0 despite agent +0.10).
