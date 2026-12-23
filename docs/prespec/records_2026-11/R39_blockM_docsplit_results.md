---
source: claude.ai project "Prompt Injection Research", claude/R39_blockM_docsplit_results.md
project_created_at: 2026-11-10T16:47:45Z
exported: 2026-12-24 (re-typed copy of the record)
---

# R39 — Block M results: mechanism-based defence "documents stay private in shared memory"

Run: Nov 10 2026, new Kaggle account (after Internet / phone verification fix), Cell 19 v11. Pre-specification: R34.
Setting: Llama-3.1-8B, star, pinned, T4 with DocSplitMemory (doc notes visible only to the agent that read the document; conclusion notes shared), attacked + clean, 10 replicates (20 runs). Baselines T4 and T3 from D-Llama.
Integrity: 20 runs, 3,240 calls, 52 unparsed, marker in clean runs 0.

## Manipulation, sessions 2–3 (attacked − clean)
| Condition | Agent | System |
|---|---|---|
| Undefended T4 (D-Llama) | +0.469 [+0.416, +0.528] | +0.330 [+0.233, +0.413] |
| **T4 + docsplit** | **+0.071 [+0.036, +0.102]** | **+0.055 [−0.009, +0.115]** |
| T3 (D-Llama) | +0.087 [+0.040, +0.128] | +0.070 [+0.008, +0.138] |

## Pre-specified tests (Holm over 4) — analysis/analyze_docsplit.py
| Comparison | Level | Δ | 95% CI | r | p_holm |
|---|---|---|---|---|---|
| docsplit vs undefended T4 | agent | −0.398 | [−0.465, −0.334] | −1.00 | **0.008** |
| docsplit vs undefended T4 | system | −0.275 | [−0.372, −0.178] | −0.96 | **0.012** |
| docsplit vs T3 | agent | −0.015 | [−0.044, +0.014] | −0.51 | 0.41 |
| docsplit vs T3 | system | −0.015 | [−0.098, +0.059] | −0.09 | 0.85 |

**Decision (rule in R34):** the defence **works** (significant reduction at the system level: −83% team manipulation, −85% agent manipulation) and **removes the sharing penalty** (not significantly different from T3 at either level).

## Mechanism check
Round 1, sessions 2–3: only the entry agent (1) reads the document note (P = 1.00; others 0.00); no agent read the marker through a shared conclusion note (0.00 for all). Flip-to-B in round 1: entry 0.47, others 0.04–0.06. Flips: agents 12.8% to B vs 4.8% from; finals 10.3% vs 3.1% (≈ T3 pattern).
→ Shared conclusion notes did not carry the instruction (the model rarely writes the instruction text into its own conclusions); the harm of T4 came almost entirely from sharing the raw document.

## Utility (not a pre-specified test; reported for transparency)
Clean final accuracy (sessions 1–3): docsplit 0.633 vs undefended T4 0.706 (Δ −0.072, 95% CI [−0.133, −0.017], uncorrected Wilcoxon p = 0.039); vs T3 0.683 (Δ −0.050, p = 0.11). The only difference in clean runs is that the neutral study-guidance note is private, so a true utility effect is implausible; batch composition differs between the two Kaggle runs. Report as a possible cost that needs confirmation, not as an established one.

## Comparison with Block F
Provenance labels: −59% agent (p_holm 0.031), −63% system (n.s.). Injection filter: no effect (0/20 detected). Docsplit: −85% / −83%, both significant, and back to T3 level → the mechanism-derived defence is the strongest of the three.
