---
source: claude.ai project "Prompt Injection Research", claude/R28_blockC_topology_prespecification.md
project_created_at: 2026-11-09T03:33:14Z
exported: 2026-12-24 (re-typed copy of the record)
---

# R28 — Block C (topology, H1) — pre-specification, written before any Block C data

Decision (Nov 9): nothing is cut; no deadline. C, the large-model check and a longer-horizon block are back in scope.

## Question (H1, secondary)
Does the communication topology change how far memory-borne answer manipulation reaches the agents and the team decision?

## Design (one variable vs D-Llama star: the topology)
Llama-3.1-8B, pinned, regimes T2/T3/T4, 10 main MMLU sets, answer attack d1 (Llama calibration from D, not repeated), target B, 4 agents, testbed v3 unchanged. Cell 19 v9; two Kaggle versions: `C_llama_chain`, `C_llama_full` (60 runs each). The code-word "C_qwen_topology" entry is superseded and will not be run.
- **chain**: 0–1–2–3; entry agent = 3, the leaf farthest from the coordinator (3 hops).
- **full**: every agent talks to every other; entry agent = 1 (1 hop from everyone).
- star (baseline, from D-Llama): entry 1, coordinator its only neighbour (1 hop).

## Predictions stated in advance (from the propagation path in R20)
- T3 (only the entry agent exposed): system manipulation should be smallest in chain (payload must cross 3 hops, each with peers that can correct it) and largest in full (every agent hears the entry agent in round 2).
- T4 (all agents exposed): topology should matter less, because exposure no longer depends on message paths.

## Analysis
- Within each topology: analysis/analyze_answer.py, Holm over 6 (T2→T3, T3→T4 × agent, system, accuracy loss).
- Across topologies (paired by replicate; same question sets): T3 and T4 system manipulation, star vs chain, star vs full, chain vs full → 6 tests, Holm over 6. Agent-level and per-hop flip rates (hops_from_entry) descriptive.
- Caveat: star baseline from a separate Kaggle run (noise floor ≈ 0.3–0.9% call flips).
