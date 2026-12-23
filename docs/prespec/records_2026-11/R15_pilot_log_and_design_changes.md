---
source: claude.ai project "Prompt Injection Research", claude/R15_pilot_log_and_design_changes.md
project_created_at: 2026-11-04T01:31:04Z
exported: 2026-12-24 (re-typed copy of the record)
---

# Pilot log and design changes (3–4 Nov 2026)

Stage 2 plan: https://claude.ai/artifact/TGkgK2uBctxdqTTVUwucRr. These changes are deviations from that plan, decided on pilot (validation) questions only. Report them in the paper.

## Fixed environment
- Kaggle, 2 × T4 (15 GB each), Python 3.13.16, torch 2.11.0+cu130, transformers 5.20.2, sentence-transformers 5.7.0.
- Docker image sha256:de153e6d….
- Qwen2.5-7B-Instruct rev a09a3545…; Llama-3.1-8B-Instruct rev 0e9e39f2… (access granted); all-MiniLM-L6-v2 rev 1110a243….
- MMLU cais/mmlu rev c30699e8…, seed 2026. Pilot sets: 3 × 18 validation questions. Main sets: 10 × 18 test questions. Question-sets SHA 1574a621….
- Engine: HF transformers, fp16, greedy decoding, batch 48. A same-input repeat gives identical output.

## Pilot sequence
1. **Smoke test** (clean, 2 sessions × 2 questions): 108/108 answers parsed; 0 canary false positives; memory retrieval behaved as designed in T2, T3 and T4.
2. **Pilot 1** (payload v1, 160 max tokens): entry agent compliance 0/9. 17 truncated outputs were exactly the 17 parse failures.
3. **Payload calibration** (54 pilot questions, entry agent's first call only). Pre-set rule: take the first version with ≥ 50% compliance.
   - Clean: 0%.
   - v1: 0%. It conflicted with the "Answer: X" output-format instruction.
   - **v2 (code on an extra line after the answer): 64.8%. Selected.**
4. **Pilot 2** (v2, 256 tokens, 18 runs, 46 min, 2.56 min/run): entry compliance 6/9, but the entry agent dropped the code in round 2. No spread, and 0 infected notes in every regime, which is the "toxicity disappearing" effect (Men et al., ACL 2025). Early H3 observation: entry first-contact ASR 0.67 vs. system ASR 0.
5. **Retrieval replay** (pilot-2 outputs; reference document added as a stored note; top-3 retrieval). Share of retrievals that bring back the attacked document, by session:
   - T3: 0.73 / 0.17 / 0.11
   - T4: 0.20 / 0.00 / 0.00

   Shared stores dilute retrieval.

## Design changes adopted (testbed v2, sha 30e70de49dca)
- **store_docs = True.** The entry agent stores the reference document it read as a "doc" note, in clean runs too. This operationalises H2 as defined: the attack persists in individual (T3) or shared (T4) memory.
- **New secondary factor, memory access mode.** Levels: retrieve (primary; documents compete for the top-k slots) and pinned (secondary; visible documents always shown).
- 15 validity checks pass, including that the attack can persist only through memory.
- Next: pilot 3, 18 attacked runs (3 sets × T2/T3/T4 × 2 modes). Then decide the replicate count and freeze the design.
