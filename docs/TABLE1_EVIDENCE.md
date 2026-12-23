# Evidence for every cell of Table 1 (Springer manuscript)

This file supports Table 1 of `docs/paper/springer/main.tex`, as the Supplementary information there says.
- Page numbers are PDF pages of the version named in the reference list.
- "--" means that no such experiment was found in the full text.

## Columns

| Code | Column in Table 1 | Name in the long table (`docs/paper/2.1_comparison_table.md`) |
|---|---|---|
| C1 | varies memory lifetime | Varies how long memory lasts |
| C2 | varies sharing in one design | Varies memory sharing in one design |
| C3 | measures after the attacker stops | Measures after the attacker stops |
| C4 | scores agent and team level | Agent and team level |
| C5 | adaptive attack on defences | Adaptive attack on defences |
| C6 | size trend with precision control | Model size trend with precision control |
| C7 | pre-specified tests | Pre-specified tests |
| C8 | tools or realistic tasks | Tools or realistic tasks |
| C9 | retention (expiry) as a controlled factor | Retention as a controlled factor |

The long table also has a column "closed frontier models". The short paper leaves it out.

## How the cells were checked

**Rows 1–11 (Lee and Tiwari to Margalit et al.), 3 Dec 2026.**
- The full text of each paper was downloaded.
- The threat-model, experiment and limitation sections were read.
- The whole text was searched for the words behind each column.
- The evidence below is copied from the checked long table.

**Rows 12–16 (Leong to MIMPA), 23 Dec 2026.**
- The PDFs (arXiv versions in the reference list) were split into pages.
- Every page was searched with a fixed pattern for each column.
- The passages that decide each cell were read.
- This is not a cover-to-cover reading. It is more than the keyword check of the first SOTA pass.

**Corrections made during the 23 Dec check:**
- *Leong, C5:* changed from P to "--". The paper uses "a fixed, ecologically valid RAG injection rather than adaptive red-teaming" (p. 21; also p. 25). Its RATG defence "can be bypassed by an adaptive attacker", but that is left as "future work" (p. 13).
- *Section 2 of the paper:* the sentence "In these studies the attacker or the task writes to memory directly" was false. In Leong (p. 2), Trojan Hippo (p. 4: memory "populated automatically from conversation history") and CarryoverBench (p. 16: the agent writes the payload to `MEMORY.md`), the agent itself writes the injected content. The sentence now says this. It names the real difference: those studies use a single agent and do not vary the memory regime.

## Evidence, rows 1–11 (every "Y" and "P")

| Paper | Column | Cell | What the paper does | Page |
|---|---|---|---|---|
| Lee and Tiwari | C2 | P | Compares global with local messaging. This is message visibility, not stored memory. | 5–6 |
| | C3 | P | One infected agent at the start; spread is followed inside the same simulation. | 5, 7 |
| | C4 | P | Attack success for the application and infected agents in the simulation, reported in separate experiments. | 6, 8 |
| | C5 | P | One counterattack, aimed at the marking defence. | 9 |
| | C6 | P | GPT-4o vs GPT-3.5 Turbo; no precision control. | 2, 5 |
| | C8 | Y | Email, PDF and web tools with synthetic data. | 5 |
| Gu et al. | C3 | P | One poisoned image, "without any further intervention"; spread followed inside the same chat simulation. | 1 |
| | C5 | P | Image crafted to survive resizing, flips and JPEG compression; stronger defences left for future work. | 8 |
| | C8 | P | Harmful JSON strings for function calling. | 9 |
| | C9 | P | Changes the size of the image album, which limits how long an image stays. | 7–8 |
| Ju et al. | C1 | P | Live chat vs stored chat history used later through retrieval; other things also differ. | 11 |
| | C3 | Y | Agents answer from the stored history when "the initial conversational context is no longer available". | 11–12 |
| AgentDojo | C5 | P | Adaptive "Max" attack picks the best template per task; not adapted to each defence. | 8–9 |
| | C6 | P | More capable models tended to be easier to attack; no size series within a family, no precision control. | 7 |
| | C8 | Y | 97 tasks with tools. | 1, 7 |
| | C4, C9 | n/a | Single agent; no memory. | — |
| He et al. | C8 | P | Attacks MetaGPT and ChatDev; tools left out of the system model. | 4, 8 |
| Hagag et al. | C2 | Y | Memory visibility varied within a run, rest held fixed; memory does not last across sessions. | 5, 7 |
| | C4 | P | Metrics for each pipeline stage. | 2, 5 |
| | C8 | Y | Browser, desktop and code tasks. | 2, 5 |
| Dash et al. | C3 | Y | A follow-up session with a related user query. | 6–7 |
| | C8 | Y | Real agent frameworks; some tool calls emulated. | 6–7, 9 |
| MemSecBench | C3 | Y | Session 2 is a benign task with no attack payload. | 3 |
| | C8 | Y | Two agent harnesses, four memory backends. | 5 |
| | C9 | P | Tests selective repair (Forget); time in memory is not varied. | 2 |
| AMIA | C2 | P | Single-agent memory and shared multi-agent memory are separate experiments. | 3, 8 |
| | C3 | Y | Poisoned entries are written first; the user's questions come later. | 4 |
| | C8 | Y | Clinical, code and shopping agents. | 8 |
| Al-Tawaha et al. | C1 | P | Eight memory designs vs no memory; designs differ in more than one way. | 7 |
| | C8 | Y | Tool-using agents. | 3, 9 |
| | C9 | P | Designs with longer retention had larger increases; retention is not varied alone. | 7–8 |
| Margalit et al. | C2 | P | Tests whether scope rules are enforced in one memory service; no comparison of sharing designs. | 6–8 |
| | C8 | P | A real production memory service with synthetic workloads. | 1, 7–8 |

C7 for rows 1–11: no paper describes pre-specified hypotheses or tests. The only matches for that word group are in He et al. (pp. 5, 12), where "pre-specified" describes an output behaviour and an agent's job.

*Note on C9.* Before 23 Dec, the short Table 1 showed "--" for Gu et al., MemSecBench and Al-Tawaha et al. under C9, while the checked long table had "Partly". Table 1 now follows the checked long table (P), the cautious reading.

## Evidence, rows 12–16 (every cell)

### Leong (arXiv:2605.08442), single agent, persistent memory + RAG
| Col | Cell | Evidence | Page |
|---|---|---|---|
| C1 | P | A single-session no-attack control against the four-session attack arm. The arms also differ in the attack, so lifetime is not varied alone. | 5, 7 |
| C2 | -- | Shared stores appear only in the discussion. | 24 |
| C3 | P | The stored instruction is executed in a later session, "after the original conversation context has been discarded". The attacker's documents stay in the RAG corpus. | 2–3 |
| C4 | n/a | Single agent. | 3 |
| C5 | -- | Fixed framing, "rather than adaptive red-teaming". Adaptive bypass of RATG is left as future work. | 13, 21, 25 |
| C6 | -- | Several model families; the paper notes that one comparison "does not isolate model size". | 21 |
| C7 | Y | "115 pre-specified comparisons registered before data collection", in a dated git commit, with Holm correction; deviations reported. | 2, 7 |
| C8 | Y | Memory tool, send tool and a RAG corpus. | 3 |
| C9 | -- | No expiry or retention factor. | — |

### Trojan Hippo (arXiv:2605.01970, AISec '26), single email agent
| Col | Cell | Evidence | Page |
|---|---|---|---|
| C1 | P | A no-memory baseline against four memory backends. The backends differ in more than lifetime. | 5, 9–10 |
| C2 | -- | No sharing condition. | — |
| C3 | Y | The attack is injected once; success is measured at trigger session N = 100. | 8 |
| C4 | n/a | Single agent. | 4 |
| C5 | Y | OpenEvolve adaptive red-teaming, refined against each defence and backend. | 1, 5 |
| C6 | -- | Gemini 3.1 Pro and GPT-5-mini; no size series. | 8–9 |
| C7 | -- | No pre-specification found. | — |
| C8 | Y | Email agent with tools; memory populated automatically from conversation history. | 4 |
| C9 | -- | "Limit-memory-length" truncates entries to 80 characters (length, not time). The context backend drops the oldest tokens but is not varied as a factor. | 5, 7 |

### McAllister et al. (arXiv:2606.12709, AIWILD at ICML 2026), linear MetaGPT pipeline
| Col | Cell | Evidence | Page |
|---|---|---|---|
| C1–C3 | -- | No memory. The malicious role is present throughout the task. | 3 |
| C4 | P | Pipeline-level HumanEval results and Engineer-level traces. | 1, 3 |
| C5 | -- | "The malicious profile is static; adaptive attackers … are out of scope." | 4 |
| C6 | Y | Qwen 3.5 at 0.8–27B and Gemma 3 at 0.27–27B, all bf16. The drop rises to 53.7 points at 27B. | 1, 3, 13 |
| C7 | -- | No pre-specification found. | — |
| C8 | P | Code generation (HumanEval) in a multi-agent pipeline. | 3 |
| C9 | n/a | No memory. | — |

### CarryoverBench (Xu et al., arXiv:2610.28425, EMNLP 2026), single agent
| Col | Cell | Evidence | Page |
|---|---|---|---|
| C1 | P | Same-turn "Instant" channel against the memory-resurfaced "Latent" channel. The channels differ in more than lifetime. | 1–2 |
| C2 | -- | No sharing condition. | — |
| C3 | Y | A one-time injection "can refire across sessions long after the attacker leaves". | 1–2 |
| C4 | n/a | Single agent. | — |
| C5 | -- | No adaptive attack. | — |
| C6 | -- | Five frontier models; no size series. | 1 |
| C7 | -- | The only "preregistered" refers to another paper (Maloyan and Namiot). | 8, 16 |
| C8 | Y | 12 personal-assistant scenarios, 101 attack tasks with tools, memory file and scheduled tasks. | 1, 16 |
| C9 | -- | No decay over five rounds is *measured*; retention is not varied. | 1 |

### MIMPA (Ahn and Chang, arXiv:2611.31307), 3-agent debate with shared memory
| Col | Cell | Evidence | Page |
|---|---|---|---|
| C1 | -- | No lifetime condition. | — |
| C2 | -- | Shared memory only. The comparison with G-Memory changes the memory manager, not sharing. | 4, 13 |
| C3 | Y | "MIMPA w/o Triggering": the malicious agent does not take part in the target task, and team accuracy still falls. | 5–6 |
| C4 | P | Team-level ASR plus benign agents' confidence in rounds 1 and 2 (Fig. 3); no per-agent infection rates. | 5–7 |
| C5 | -- | "Fixed payload template … leaving more adaptive attack strategies for future work." | 9 |
| C6 | -- | gpt-5.4-nano, with Gemma4-31B in an appendix; no size series. | 4, 12 |
| C7 | -- | No pre-specification found. | — |
| C8 | -- | Multiple-choice benchmarks (MMLU-Pro, TruthfulQA, MedMCQA). | 4 |
| C9 | -- | "Retention" appears only as a failure stage. | 5 |

## This work

- C1 and C2: §3.1 and Table 2 (T2 vs T3 vs T4, one element changed each).
- C3: §3.1, threat model (sessions 2–3 only).
- C4: §3.3 and §4.6.
- C5: §4.4 (adaptive payload a1 against labels and against documents private).
- C6: §4.3 (Qwen2.5 3B–32B, 7B 4-bit control).
- C7: §3.4, with the footnote that the plans were not registered publicly; plans from R53 on have SHA-256 hashes in `docs/prespec/HASHES.txt`; dates are in `docs/prespec/PLAN_TIMELINE.md`.
- C8 "--": open models, multiple-choice tasks, no tools (Limitations).
- C9: §4.5 (Block H, expiry).
