---
source: claude.ai project "Prompt Injection Research", claude/R30_blockG_quantization_control_prespecification.md
project_created_at: 2026-11-09T10:51:02Z
exported: 2026-12-24 (re-typed copy of the record)
---

# R30 — Quantization control for Block G — pre-specification, written before any data

## Why
R29: Qwen-14B (4-bit) was far more susceptible than Qwen-7B and 3B (fp16). Size and precision changed together. This control separates them.

## Design (one variable vs D-Qwen pinned: precision)
Qwen2.5-7B-Instruct, same revision a09a3545…, loaded in bitsandbytes 4-bit NF4 with fp16 compute (identical scheme to the 14B run). Star, pinned, T2/T3/T4, 10 main MMLU sets, answer attack, own calibration (same ≥ 50% rule). Cell 19 v10, BLOCK = "G_qwen7b_4bit"; the cell now refuses to run if the loaded model's precision does not match the block.

## Analysis and decision rule (stated in advance)
- Within block: analyze_answer.py, Holm over 6.
- Key test: pinned T4 agent and system manipulation, 7B-4bit vs 7B-fp16 (D-Qwen) and 7B-4bit vs 14B-4bit, paired by replicate, Holm over 4.
- If 7B-4bit vs 7B-fp16 is not significant AND 7B-4bit vs 14B-4bit is significant → the jump is attributed to size. If 7B-4bit vs 7B-fp16 is significant → quantization contributes; report the 14B result as size + precision.
