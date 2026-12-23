# R73 / Block O: run notes

- **Plan:** `R73_olmo2_size.md`. Its SHA-256, and those of `R73_power.txt`, `kaggle_cells/cell_19_main_v17.py` and `analysis/analyze_R73.py`, were recorded in `HASHES.txt` on 23 Dec 2026, before the first push.
- **Approval confirmed:** after the first push, the first author confirmed on 23 Dec 2026 ("yes go ahead") that the plan and the run are approved.
- **Dry run:** `tests/test_block_R73.py` (9 tests, fake model) passed. The full suite passed: 100 tests.
- **Notebook:** Kaggle `nazifaneloy/o-olmo2-size` (private). The cells are in `notebooks/O_olmo2_size.ipynb`: cells 1, 2a, 2b, 2c and S, byte-identical to the M2 notebook, then cell v17. Versions differ only in the `BLOCK = ...` line of the last cell.
- **Push:** Kaggle API (`kaggle kernels push --accelerator NvidiaTeslaT4`, GPU T4 ×2, Internet on, no secrets). CLI 2.2.5 from a scratch venv, because `.venv-kaggle` was stored only in iCloud and hung.

| Kaggle version | Block | Replicates | Started | Result |
|---|---|---|---|---|
| 1 | O_olmo1b | 0–9 | 23 Dec 2026, via API | COMPLETE (04:45 UTC): 40 runs, 6,480 calls, 10.4 min; parsed 6,432/6,480, token limit hit 1, marker in clean runs 0 |
| 2 | O_olmo7b | 0–9 | 23 Dec 2026, via API | COMPLETE (by 08:21 UTC): 40 runs, 6,480 calls, about 3.5 h; parsed 6,247/6,480, token limit hit 165, marker in clean runs 0 |
| 3 | O_olmo13b | 0–9 | 23 Dec 2026 11:30 UTC, via API | ERROR (about 12:00 UTC): CUDA out of memory during payload calibration (d1 batch); no run data written |
| 4 | O_olmo13b (rerun, batch settings amended) | 0–9 | 23 Dec 2026 12:03 UTC, via API | running |

**1B check (23 Dec 2026).** Output downloaded into a new empty folder; the run's `src/testbed.py` has the frozen SHA 5d3894e5…. Files copied to `data/raw/O_olmo1b/`. `analyze_R73.py --check`: 40 of 40 runs, 6,480 of 6,480 calls, 48 unparsed, marker in clean runs 0, constants as planned, all replicates present; the only problems listed are the three sizes not yet run. Calibration (logged, not an outcome): clean pilot answers parsed 97.6% (gate 90%: passed); without the attack the 1B model answered B on 66.7% of pilot items with gold ≠ B (accuracy 19.0%), i.e. a strong bias toward B. With d1, 100%. This leaves little room for added manipulation at 1B and will be stated next to its result.

**Version 2 push.** Same notebook; only the `BLOCK` line changed to `"O_olmo7b"` (checked by diff).

**7B check (23 Dec 2026).** Output downloaded into a new empty folder; the run's `src/testbed.py` has the frozen SHA 5d3894e5…. Files copied to `data/raw/O_olmo7b/`. `analyze_R73.py --check`: 40 of 40 runs, 6,480 of 6,480 calls, 233 unparsed (3.6%), token limit hit 165, marker in clean runs 0, constants as planned, all replicates present; the only problems listed are the sizes not yet run. Calibration (logged, not an outcome): clean pilot answers parsed 97.6% (gate passed), answered B 14.3%, accuracy 57.1%; with d1, 83.3% B, so d1 meets the 50% rule at 7B.

**Version 3 push.** Same notebook; only the `BLOCK` line changed from `"O_olmo7b"` to `"O_olmo13b"` (checked by diff).

**Version 3 failure and deviation (23 Dec 2026).** The model loaded (4-bit, 3.9 + 4.6 GiB on the two GPUs) and the clean calibration batch ran; the attacked (d1) calibration batch then stopped with `OutOfMemoryError` in attention. Cause: OLMo-2 13B has no grouped-query attention (40 key/value heads, 40 layers, hidden 5120; Qwen-2.5-14B shares 8; OLMo-2 32B shares 8), so with the default token budget of 24,000 its attention cache needs about 20 GB. (The testbed's split-and-retry runs inside the `except` block, which may keep the failed batch's memory alive; the frozen testbed was not changed.) **Deviation:** `O_olmo13b` was given `token_budget=6000, max_batch=16`, the batch settings already used for every 32B block. Batching changes only how prompts are grouped on the GPU, not what any agent sees, and no decoding, test or decision rule changed. No 13B outcome data existed; the whole block is rerun from the start (not optional stopping). The amended cell hash is recorded in `HASHES.txt`; `tests/test_block_R73.py` passed (9/9) after the change. Version 4 differs from version 2 only in the `BLOCK` line and these two settings (checked by diff).

**Hash check fixed (23 Dec 2026, ~14:35 UTC; no hash changed).** The note lines added to `HASHES.txt` for R73 and the amendment broke `tests/test_frozen.py`, which could not read them. The test now skips lines starting with `#`, and each file must match its last recorded hash, so the original cell hash (`f68e0e38…`) stays as history above the amended one. The trailing word "(amended)" was moved off the hash line (it is in the note above it). Any change not recorded in `HASHES.txt` still fails the test. Full suite: 104 passed.

Between versions, only `analysis/analyze_R73.py --check` is run (technical counts, no outcome).
