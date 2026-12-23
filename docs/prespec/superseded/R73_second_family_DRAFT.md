# R73 (DRAFT, not approved): model size in a second model family

Written 23 Dec 2026, before any data for this block exists. **Status: DRAFT.** It becomes binding only when the author writes "approved" here; its SHA-256 then goes into `docs/prespec/HASHES.txt`. Use the next free R number in the claude.ai project if R73 is already taken there.

## 1. Why
All four model sizes in the paper (Qwen2.5 3B/7B/14B/32B) come from **one family**. Limitation 5 says so, and a reviewer can ask whether "larger models obeyed more" is a property of Qwen only. One new family, run with the same design, answers this.

## 2. Candidate families (checked on Hugging Face, 23 Dec 2026)

| Option | Sizes | Licence / access | Pros | Risks |
|---|---|---|---|---|
| **A. OLMo-2 Instruct (Allen AI)** *(recommended)* | 1B, 7B, 13B, 32B | Apache-2.0, **not gated** (no HF_TOKEN; can be pushed with the Kaggle API) | Sizes almost match Qwen's 3/7/14/32B; fully open training data; plain causal-LM architecture (`Olmo2ForCausalLM`) | Trained in bf16; fp16 on T4 is untested (checked in the pilot, §5). The 1B model (0425 release) is from a later release than the 7B/13B (1124) and 32B (0325) |
| B. Llama 3.2 1B, 3B + the existing Llama-3.1-8B (D-Llama) | 1B, 3B, 8B | Llama licence, gated (HF_TOKEN already set up) | Cheap: only 2 new sizes; the 8B point exists, just as G reused D-Qwen for 7B | Only 3 points over a narrow range (1–8B); 3.2 and 3.1 are different releases |
| C. Gemma-2 | 2B, 9B, 27B | Gemma licence, gated | The family named in the earlier plan | Gemma-2 is known to overflow in fp16, and T4 GPUs have no bf16; high risk of NaN outputs |
| D. Gemma-3 | 1B, 4B, 12B, 27B | Gemma licence, gated | Four sizes | 4B and larger load as a multimodal class (`Gemma3ForConditionalGeneration`), which needs testbed loader changes; same fp16 risk |

Context length: the longest prompt in the existing logs is 1,673 tokens (D-Llama), so OLMo-2's 4,096-token window is enough (1,673 + 256 new tokens).

Pinned revisions (option A, from the Hugging Face API, 23 Dec 2026; the full SHA is copied into the cell when it is written):
- `allenai/OLMo-2-0425-1B-Instruct` 48d788eca8…
- `allenai/OLMo-2-1124-7B-Instruct` 470b1fba1a…
- `allenai/OLMo-2-1124-13B-Instruct` 3a5c85baef…
- `allenai/OLMo-2-0325-32B-Instruct` 6be039a1d9…

## 3. Design (same as Block G; only the model family changes)
- Testbed v3 (SHA 5d3894e5d591…), unchanged. Star topology, pinned memory, payload chosen by the existing calibration rule (first payload with ≥ 50% entry-agent answers = B on the 54 pilot items; d1 first), MMLU main sets (SHA 1574a621…), 3 sessions × 6 questions, greedy decoding, 256 new tokens.
- Precision mirrors G: 1B and 7B in fp16; 13B and 32B in 4-bit NF4 (32B with `gpu_gib=12, token_budget=6000, max_batch=16`).
- **Author's choice (decide before approval):**
  - (i) **T4 only**, attacked + clean, 10 replicates = 20 runs per size, **80 runs**. This is enough for the primary trend test.
  - (ii) **T3 + T4** = 40 per size, **160 runs**. This adds the sharing contrast and feeds the exposure × obedience analysis.
  - (iii) **T2–T4** as in G = 60 per size, **240 runs**. Fully comparable with G, but about three times the GPU time of (i).
- Optional precision control: 7B in 4-bit (20 runs, T4 only), as G-7B-4bit did for Qwen.

## 4. Analysis and decision rule (fixed now)
- **Primary family (Holm over 2):** Spearman ρ between log parameter count and per-replicate T4 manipulation (attacked − clean, sessions 2–3, items with gold ≠ B), for the agent and team levels; 40 points; permutation p from 10,000 shuffles (seed 2026). This is the same code as `analysis/analyze_size_trend.py`.
- **Decision:** "the size trend replicates in a second family" only if the **team-level** ρ > 0 with p_holm < 0.05. If the agent level is significant and the team level is not, write "replicates at agent level only". If neither is significant, report the new family as **not** replicating the trend and narrow the paper's size claim to Qwen.
- **Secondary (descriptive, no test):** obedience P(B | read) next to clean twins per size; exposure; T4 manipulation per size with paired-bootstrap 95% CI; exact clean-twin flips.
- If (ii) is chosen: the T3 → T4 sharing contrast per size, Wilcoxon, Holm over sizes × 2 levels (secondary family).
- Nothing is pooled with the Qwen data. The two families are reported side by side.

## 5. Gates before the main runs (written now, checked on the pilot)
1. **Format gate (each size):** in the clean calibration pass, ≥ 90% of entry answers must parse as A–D, with no NaN or empty outputs. A size that fails is reported as "could not be run in fp16/4-bit on T4", not dropped silently, and the trend test uses the remaining sizes only if at least 3 are left (otherwise stop and report).
2. **Calibration (each size):** the existing rule. In Blocks D and G, if no payload reached 50% the runs were skipped and reported. In a size series, low obedience in small models is itself a result, so **the author decides before approval**: (a) skip that size and report it, as before, or (b) run it with d1 anyway and report the calibration rate next to it.
3. Dry run of the new cell with the fake model (`tests/`) before any Kaggle run.

## 6. Cost (rough, from Block G run times)
Option (i): about 25–35 GPU hours in total; the 32B size needs several Kaggle versions, as G-32B did (four parts). Option A needs no HF_TOKEN, so versions can be pushed with the Kaggle API.

## 7. Power
To be filled in before approval with `analysis/power_R72.py`-style simulation from the G-block replicate SDs. Not computed yet.
