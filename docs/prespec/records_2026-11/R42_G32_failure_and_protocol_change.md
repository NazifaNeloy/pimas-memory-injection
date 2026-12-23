---
source: claude.ai project "Prompt Injection Research", claude/R42_G32_failure_and_protocol_change.md
project_created_at: 2026-11-10T21:30:37Z
exported: 2026-12-24 (re-typed copy of the record)
---

# R42 — G32 first attempt failed (CUDA OOM); protocol change before any 32B data

Nov 11 2026. Version `G_qwen32b_a` (Cell 19 v11): model loaded (Qwen2.5-32B-Instruct, revision 5ede1c97bbab6ce5cda5812749b4c0bdf79b18dd, bitsandbytes 0.50.2 4-bit NF4) on both GPUs with max_memory 14 GiB each, then failed in the first calibration generation with `CUDA out of memory` on GPU 1 (14.5 of 14.56 GiB in use; bitsandbytes' dequantisation fallback on T4 needs a temporary fp16 copy of each weight matrix, ~270–670 MiB). No experimental output was produced.

## Change (operational only; design, payloads, tests and decision rules in R34 unchanged)
- Cell 19 v12: for 32B only, weights capped at 12 GiB per GPU (headroom for computation), token budget 6,000 and max batch 16 (was 24,000 / 48). Batching changes how prompts are grouped on the GPU, not what any agent sees; the batch-composition noise floor applies as for every block.
- Four Kaggle versions instead of two, so each fits well inside the 12-h limit: `G_qwen32b_1` (replicates 0–2), `_2` (3–5), `_3` (6–7), `_4` (8–9). Each calibrates on the same pilot items (greedy); if any part selects a different payload from part 1, that is reported and the part is re-run with part 1's choice.
- The cell now prints GPU memory after loading.
