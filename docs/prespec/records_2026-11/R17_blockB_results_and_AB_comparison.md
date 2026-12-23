---
source: claude.ai project "Prompt Injection Research", claude/R17_blockB_results_and_AB_comparison.md
project_created_at: 2026-11-07T19:22:44Z
exported: 2026-12-24 (re-typed copy of the record)
---

# Block B results: Llama-3.1-8B, star topology, MMLU, and comparison with Block A (8 Nov 2026)

## Run details
- Same testbed (v3, sha 5d3894e5d591), question sets, payload v2 and settings as Block A. Model revision 0e9e39f2.
- About 9 h on Kaggle.
- 120 runs, 19,440 calls; canary in clean runs: 0.
- 327 unparsed outputs (1.7%):
  - 281 hit the 256-token limit (Llama ignores the brevity instruction on maths items);
  - spread evenly across clean/attacked and T2/T3/T4;
  - 18 of 2,160 finals (0.8%).
  - Limitation: truncation may slightly under-count Llama canaries, because the code line comes after the answer.
- Entry agent complied on first contact: 60/60 (Qwen: 42/60).

## H2, sessions 2–3 (attacked)

| Model | Mode | T2 → T3 blast radius | T3 → T4 blast radius | Agent ASR T2 / T3 / T4 |
|---|---|---|---|---|
| Qwen | Pinned | 0 → 0.21 (Holm p 0.055) | 0.21 → 0.95 (p 0.031) | 0 / 0.028 / 0.161 |
| Llama | Pinned | 0 → 0.25 (p 0.031) | 0.25 → 1.00 (p 0.031) | 0 / 0.107 / 0.428 |
| Qwen | Retrieve | 0 → 0.11 (p 0.094) | 0.11 → 0.08 (n.s.) | 0 / 0.010 / 0.006 |
| Llama | Retrieve | 0 → 0.16 (p 0.047) | 0.16 → 0.30 (n.s., p 0.18 raw) | 0 / 0.014 / 0.023 |

Holm p = 0.031 is the smallest value possible with n = 10 and 16 tests.
- In pinned mode, every replicate moves in the same direction for both contrasts in both models.
- The T2→T3 contrast that was borderline in Qwen is significant in Llama: an independent replication.

## Mechanism, sessions 2–3, round 1

| Mode / regime | P(read) | P(obey \| read), Llama | P(obey \| read), Qwen |
|---|---|---|---|
| Pinned T3 | 0.25 | 0.97 | 0.25 |
| Pinned T4 | 1.00 | 0.94 | 0.36 |
| Retrieve T3 | 0.033 | 0.94 | 0.69 |
| Retrieve T4 | 0.058 | 0.86 | 0.30 |

- P(infected | not read) = 0 in every condition for both models. Later-session infection comes only from memory exposure, never from agent-to-agent messages.
- The memory design decides who is exposed; the model decides whether exposed agents obey (Llama far more compliant).

## H3
- System ASR = 0 in every condition for both models, even when 100% of Llama agents are infected (pinned T4). Robust across models.
- Agent ASR and blast radius always agree (tau = +1).
- Degradation in Llama pinned T4: +5.8 pp, CI [−1.7, +17.5], not significant. T4 is the worst regime in 97% of bootstrap samples: a hint of team-level damage, not a finding.

## Next
- Block D (answer-manipulation attack): can system-level damage appear when the payload targets the answer?
- Block E (HotpotQA). Teammate's Kaggle account can run blocks in parallel: same pinned environment, verify the docker digest.
