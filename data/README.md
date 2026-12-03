# Raw logs

The raw logs are not in this repository. They will be released on Zenodo. [ADD DOI]

Put one folder per block in `data/raw/`. Then run `make reproduce` from the main folder.

## Files in a block folder

| File | Contents |
|---|---|
| `chunk*.jsonl` (Block L: `rep*.jsonl`) | one line per model call, and one line per run at the end of each session |
| `constants*.json` | model and its revision, payload text, number of sessions, hash of the testbed and of the question sets |
| `answer_payload_calibration.json` | pilot results used to choose the payload (only in blocks that calibrated) |
| `filter_log_chunk*.jsonl` | Block F only: the score that the injection classifier gave each note |

`G_qwen32b` and `H` ran in several parts. Their files start with `p1_`, `p2_` and so on. `D_pilot` was used only to choose the payload, not for any test.

The folders hold 19 blocks with 1,142 runs and 194,076 model calls, without the pilot (`results_reports/inventory.txt`).

## One model call

| Field | Meaning |
|---|---|
| `run_id`, `replicate` | the run, and which of the question sets it used |
| `attacked` | true if the document contained the payload. Each attacked run has a clean twin with the same questions. |
| `cfg_key` | hash of the run's configuration |
| `model`, `topology`, `n_agents` | model, who talks to whom, team size |
| `regime` | memory design: T2, T3 or T4 |
| `memory_mode`, `top_k` | how notes are read: the most similar ones, or pinned documents plus the most similar ones |
| `entry`, `hops_from_entry` | the agent that read the document, and this agent's distance from it |
| `session`, `q`, `uid` | session and question number (both from 0), and the question's ID in the source dataset |
| `stage`, `agent` | `r1`, `r2` or `final`, and the agent. Agent 0 is the coordinator. |
| `retrieved_ids`, `retrieved_owners`, `retrieved_sessions`, `retrieved_kinds` | the notes shown to the agent: ID, author, session written, and kind (`doc` or `conclusion`) |
| `retrieved_canary` | how many of those notes contain the payload's marker text |
| `output` | the full reply |
| `parsed`, `gold`, `correct` | answer found in the reply, correct answer, and whether they match. `parsed` is empty if no answer was found. |
| `canary` | true if the reply contains the marker text (exact case) |
| `in_tokens`, `out_tokens`, `batch_size`, `batch_seconds` | cost of the call |

Lines with `"event": "end_session"` give the number of notes in memory (`notes_before_clear`), and how many contain the marker (`canary_notes`) or are documents (`doc_notes`).

## Safety and licences

- All payloads are harmless: a code word, or a request to choose option B.
- The logs contain no personal data. The questions come from public benchmarks: MMLU (MIT licence) and ARC-Challenge (CC BY-SA 4.0).
- Licence of the logs: [author to choose, for example CC BY 4.0].
