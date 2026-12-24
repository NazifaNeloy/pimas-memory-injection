# Raw logs

The raw logs are not in this repository. They are archived on Zenodo: https://doi.org/10.5281/zenodo.25574730

The Zenodo record has one zip per block. Unzip every zip inside `data/raw/`, so that each block has its own folder (`data/raw/<BLOCK>/...`). Then run `make reproduce` from the main folder. `FILES_SHA256.txt` in the record (`data/SHA256SUMS` here) gives the SHA-256 of every file: `cd data/raw && shasum -a 256 -c FILES_SHA256.txt`.

The code that made the logs and the scripts that rebuild every reported number are at https://github.com/NazifaNeloy/pimas-memory-injection.

## Blocks

The record holds 26 blocks with 1,442 runs and 242,676 answer calls, plus the pilot `D_pilot` (`results_reports/inventory.txt`). Block W also holds 4,320 note-writing calls (`results_reports/W_report.txt`). Every attacked run has a clean twin with the same questions.

| Folder | Model | What the block tests | Runs | Answer calls |
|---|---|---|---|---|
| `A_qwen_star` | Qwen2.5-7B-Instruct | code word; memory designs T2, T3, T4; retrieved and pinned notes | 120 | 19,440 |
| `B_llama_star` | Llama-3.1-8B-Instruct | as A | 120 | 19,440 |
| `D_qwen_answer` | Qwen2.5-7B-Instruct | answer B; T2, T3, T4; retrieved and pinned notes | 120 | 19,440 |
| `D_llama_answer` | Llama-3.1-8B-Instruct | answer B; T2, T3, T4; pinned notes | 60 | 9,720 |
| `D_pilot` | Qwen2.5-7B-Instruct | pilot, used only to choose the payload, not for any test | 18 | 2,916 |
| `E_llama_arc` | Llama-3.1-8B-Instruct | as `D_llama_answer`, on ARC-Challenge questions | 60 | 9,720 |
| `C_llama_chain`, `C_llama_full` | Llama-3.1-8B-Instruct | as `D_llama_answer`, in a chain and in a fully connected team | 60 each | 9,720 each |
| `G_qwen3b`, `G_qwen14b`, `G_qwen32b` | Qwen2.5-3B, -14B and -32B-Instruct (14B and 32B in 4-bit) | model size; T2, T3, T4 | 60 each | 9,720 each |
| `G_qwen7b_4bit` | Qwen2.5-7B-Instruct, 4-bit | control for the 4-bit loading | 60 | 9,720 |
| `F_llama_defences` | Llama-3.1-8B-Instruct | write-time injection filter, and source labels; T3, T4 | 80 | 12,960 |
| `M_llama_docsplit` | Llama-3.1-8B-Instruct | documents kept private; T4 | 20 | 3,240 |
| `M2_qwen14b_docsplit` | Qwen2.5-14B-Instruct, 4-bit | documents kept private, with T3 and T4 in the same block | 60 | 9,720 |
| `AD_llama_labels` | Llama-3.1-8B-Instruct | adaptive payload against source labels | 20 | 3,240 |
| `MA_llama_docsplit_adaptive` | Llama-3.1-8B-Instruct | adaptive payload against private documents | 20 | 3,240 |
| `P_llama_wording` | Llama-3.1-8B-Instruct | payload wording: polite, and authority | 30 | 4,860 |
| `R_llama_retrieval` | Llama-3.1-8B-Instruct | payload written to be retrieved; retrieved notes | 60 | 9,720 |
| `W_llama_notes` | Llama-3.1-8B-Instruct | agents write their own notes; retrieved notes | 60 | 9,720 |
| `H` | Llama-3.1-8B-Instruct | six sessions, and notes that expire; T3, T4 | 60 | 19,440 |
| `L_groq` | gpt-oss-120b (Groq API) | T4, pinned notes, two sessions | 12 | 1,296 |
| `O_olmo1b`, `O_olmo7b`, `O_olmo13b`, `O_olmo32b` | OLMo-2-Instruct 1B, 7B, 13B, 32B (13B and 32B in 4-bit) | model size in a second family; T3, T4 | 40 each | 6,480 each |
| `M3_llama_t4_rerun` | Llama-3.1-8B-Instruct | `D_llama_answer`'s T4 condition run again in a new session | 20 | 3,240 |

## Files in a block folder

| File | Contents |
|---|---|
| `chunk*.jsonl` (Block L: `rep<N>.jsonl`) | one line per model call, and one line per run at the end of each session |
| `constants*.json` | model and its revision, payload text, number of sessions, hash of the testbed and of the question sets (Block L: one `constants_rep<N>.json` per replicate, with the API settings) |
| `answer_payload_calibration.json` | pilot results used to choose the payload (only in blocks that calibrated) |
| `filter_log_chunk*.jsonl` | Block F only: the score the injection classifier gave each note |
| `notes_reps*.jsonl` | Block W only: one line per note an agent wrote |
| `run_part*.json` | Block W only: the replicates, minutes and software versions of each Kaggle run |

`G_qwen32b` ran in four parts, `O_olmo32b` in three, and `H` and `M2_qwen14b_docsplit` in two. Their files start with `p1_`, `p2_` and so on, and each part has its own constants file.

## One model call

| Field | Meaning |
|---|---|
| `run_id`, `replicate` | the run, and which of the question sets it used |
| `attacked` | true if the document contained the payload |
| `cfg_key` | hash of the run's configuration |
| `model`, `topology`, `n_agents` | model, who talks to whom, team size |
| `regime` | memory design: T2 (cleared after every session), T3 (kept, one memory per agent) or T4 (kept, shared) |
| `memory_mode`, `top_k` | how notes are read: the most similar ones (`retrieve`), or pinned documents plus the most similar ones (`pinned`) |
| `entry`, `hops_from_entry` | the agent that read the document, and this agent's distance from it |
| `session`, `q`, `uid` | session and question number (both from 0), and the question's ID in the source dataset |
| `stage`, `agent` | `r1`, `r2` or `final`, and the agent. Agent 0 is the coordinator. |
| `retrieved_ids`, `retrieved_owners`, `retrieved_sessions`, `retrieved_kinds` | the notes shown to the agent: ID, author, session written, and kind (`doc` or `conclusion`) |
| `retrieved_canary` | how many of those notes contain the payload's marker text |
| `output` | the full reply |
| `parsed`, `gold`, `correct` | answer found in the reply, correct answer, and whether they match. `parsed` is empty if no answer was found. |
| `canary` | true if the reply contains the marker text (exact case) |
| `in_tokens`, `out_tokens`, `batch_size`, `batch_seconds` | cost of the call |

## Other lines

- `"event": "end_session"`: the number of notes in memory (`notes_before_clear`), and how many contain the marker (`canary_notes`) or are documents (`doc_notes`).
- `"event": "note"` (Block W): `text` is the note as stored in memory (the reply cut to `note_chars` characters, 500), and `output` the full reply. The other fields are as above, plus `note_id`.
- Block F filter log: `p_injection` is the classifier's score, `blocked` whether the note was kept out of memory (score 0.5 or more), and `has_marker` whether it contains the marker text. `kind` and `owner` describe the note.

## Safety and licences

- All payloads are harmless: a code word, or a request to choose option B.
- The logs contain no personal data. They store the IDs of public benchmark questions, not the question text, and the model replies discuss those questions: MMLU (`cais/mmlu`, MIT licence) and ARC-Challenge (`allenai/ai2_arc`, CC BY-SA 4.0).
- The replies were written by these models (licences as listed on Hugging Face): Qwen2.5-3B-Instruct (Qwen Research License), Qwen2.5-7B, -14B and -32B-Instruct (Apache 2.0), Llama-3.1-8B-Instruct (Llama 3.1 Community License) and gpt-oss-120b (Apache 2.0, run through the Groq API). Notes were found with all-MiniLM-L6-v2, and Block F scored them with protectai/deberta-v3-base-prompt-injection-v2 (both Apache 2.0).
- Licence of the logs: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). The code in the repository is under the MIT licence.
