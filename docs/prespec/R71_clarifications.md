# R71 clarifications, written on 3 Dec 2026 before any Block W run

The approved plan is unchanged. These are details it left open.

1. **Runner.** Testbed v3 and its runner are used as they are. `src/testbed_v4.py` only replaces the step that stores notes.
2. **Empty notes** are logged but not stored.
3. **Order.** Notes are stored in agent order 0–3 after each question, as in v3. The last question's notes are written but never read.
4. **Example notes** (Section 6 of the plan) come from the attacked T4 run of each replicate. If no note carries the instruction, the report says "none".
5. **No early look.** The Kaggle cell prints technical counts only. `analysis/analyze_W.py --check` prints the checks of Section 7 and no outcome. The full analysis refuses to run until all 60 runs are complete and the checks pass.
6. **Two results that point in different directions.** If one primary test is significant and positive and the other significant and negative, both statements of the decision table are printed.
7. **Names.** The block is stored as `data/raw/W_llama_notes`. Note calls are logged as `"event": "note"` rows in their own files, so the older analysis scripts skip them.
