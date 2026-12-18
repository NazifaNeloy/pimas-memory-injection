# R71 run notes: Block W (written 15 Dec 2026)

## How the block was run
- **Notebook:** Kaggle `nazifaneloy/w-model-memory`. Its cells are identical to `notebooks/W_model_memory.ipynb`. The only difference between the parts is the line `PART = 1` or `PART = 2`.
- **Part 1 (replicates 0–4):** version 7. Started from the website on 7 Dec 2026 at 02:03 UTC and ran for 184.8 min.
- **Part 2 (replicates 5–9):** version 9. Saved from the website on 14 Dec 2026, started at 22:46 UTC and ran for 199.9 min.
- **Same environment in both parts:** Kaggle image `sha256:fc720c15…cacf`, Python 3.13.16, torch 2.11.0+cu130, transformers 5.20.2, 2 × Tesla T4. Testbed v3 `5d3894e5…` and v4 `faa2b91e…` were verified in the notebook. The question sets SHA `1574a621…` matched. `constants.json` is byte-identical in both parts.
- **Versions that produced no data:**
  - Version 1 was the notebook file pasted as text into a cell (`NameError`).
  - Version 4 had no `HF_TOKEN` attached.
  - Versions 2, 3, 5 and 6 were cancelled before any experiment call.
  - Version 8 (13 Dec 2026) was pushed with the Kaggle API. It stopped while loading Llama, because the secret request returned HTTP 400. That was before any experiment call, and it used 0.06 GPU h.
  - None of these versions wrote a log file of the experiment.
- **No early look:** after part 1, only `analysis/analyze_W.py --check` was run. Its output has no outcome. All checks passed (96.7% of 180 first-question answers equal Block R).

## Checks on all 60 runs (R71 section 7), before any outcome was read
- 60 of 60 runs, with 162 answer calls and 72 note calls in every run. In total there are 9,720 answer calls and 4,320 notes.
- There were 0 empty notes; 9 notes hit the 80-token limit.
- 0 of 2,160 notes in clean runs match the note pattern (no false alarms).
- On the first question, 98.3% of 360 answers equal Block R (needed: 95%).
- There were 89 unparsed answers.

## Analysis (run once, 15 Dec 2026, `.venv-repro`: Python 3.13.18, numpy 2.5.3, scipy 1.18.1)
- `python analysis/analyze_W.py` → `results_reports/W_report.txt` (primary family, secondary family 2, chain, examples).
- `python analysis/analyze_answer.py data/raw/W_llama_notes <dir>` → `results_reports/W_llama_notes_report.txt` (secondary family 1). The script is unchanged.
- **Read with care:** the "MECHANISM" section of `analyze_answer.py` counts only stored copies of the document ("doc" notes). Block W stores none, so P(read) = 0 there does not mean that nothing was read. For W, the "read" step is the chain section of `W_report.txt` (R71 section 6).
- The two scripts give slightly different bootstrap bounds for T4 team manipulation: [−0.086, +0.022] in `W_report.txt` and [−0.086, +0.020] in the standard report. Both scripts give the same mean and p-value. The primary family is the one in `W_report.txt`.
- The raw logs were added to `data/SHA256SUMS` (15 lines; every existing line is unchanged).
