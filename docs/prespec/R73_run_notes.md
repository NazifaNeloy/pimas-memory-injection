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

**Version 4 (13B) done (23 Dec 2026).** Pushed 12:03 UTC, COMPLETE at about 18:03 UTC (about 6 h). Downloaded into an empty folder and copied to `data/raw/O_olmo13b/` (5 chunk files, `constants.json`, calibration file).
- The testbed SHA matches (5d3894e5…); the model revision is 3a5c85ba…, as planned; 4-bit NF4 with bitsandbytes 0.51.0; `token_budget=6000`, `max_batch=16`.
- Pilot calibration: clean 14.3% B, accuracy 59.5%; d1 97.6% B (passes the 50% rule); 100% parsed.
- `analyze_R73.py --check`: runs 40 of 40, calls 6,480 of 6,480, unparsed 31 (0.5%), token limit hit 35, marker in clean runs 0.
- No outcome was looked at.

**Version 5 = 32B part 1 (`O_olmo32b_1`, reps 0–3), pushed 23 Dec 2026, 18:05 UTC.** The notebook cell is identical to `kaggle_cells/cell_19_main_v17.py` except for the `BLOCK` line (checked by diff).

**32B part 2 (`O_olmo32b_2`, reps 4–6) on a second Kaggle account (23 Dec 2026, 18:08 UTC).** To finish within the GPU quota, the author added the second author's Kaggle account (sadiaislamnova). Part 2 was pushed there as notebook `sadiaislamnova/o-olmo2-size`, version 1, while part 1 runs on `nazifaneloy/o-olmo2-size`.
- The notebook is identical to the part-1 notebook except for the `BLOCK` line (checked by diff).
- The parts share no replicates, so running them at the same time changes nothing in the design.
- **Recorded deviation (operational):** a different account means a possibly different machine and different pip-installed versions. `constants.json` and `env_report.json` of each part are compared before the merge (testbed SHA, model revision, bitsandbytes and transformers versions), and any difference is reported. No test or decision rule changes.

**Plan for part 3 (author, 23 Dec 2026):** `O_olmo32b_3` (reps 7–9) runs on the second account after part 2 finishes, to keep the first account's GPU quota free.
- **Part 3 queued automatically (19:55 UTC, 23 Dec 2026):** both 32B parts left the Kaggle queue and were running at 19:50. Part 3 (`O_olmo32b_3`, reps 7–9) is prepared on the second account; its notebook differs from part 2 only in the `BLOCK` line (diff checked). A script waits for part 2 to finish, saves its output first, and only then pushes part 3. If part 2 ends in an error or no output is saved, part 3 is not pushed.

Between versions, only `analysis/analyze_R73.py --check` is run (technical counts, no outcome).
- **24 Dec 2026, parts 1 and 2 complete (checked, not analysed):**
  - Part 1 (`O_olmo32b_1`, reps 0–3, nazifaneloy version 5): 16 of 16 runs for its replicates, 2,592 calls, 0 unparsed, 0 token-limit hits, 0 marker in clean runs, clean calibration parse rate 1.0, selected d1 (clean 11.9% B; d1 100% B).
  - Part 2 (`O_olmo32b_2`, reps 4–6, sadiaislamnova version 1): 12 of 12 runs for its replicates, 1,944 calls, 1 unparsed, 2 token-limit hits, 0 marker in clean runs, clean calibration parse rate 1.0, selected d1.
  - Testbed SHA 5d3894e5… in both parts. Environment reports and constants match between the parts, except the block name and the replicate list.
  - Part 3 (`O_olmo32b_3`, reps 7–9): the author chose to keep the plan, so it runs on sadiaislamnova (version 2), pushed 24 Dec 2026 at about 01:33 UTC. The pulled notebook differs from part 2 only in the `BLOCK` line. The download script was stopped before it could push part 3, and part 3 was pushed by hand.

- 24 Dec 2026, 04:34 UTC: 32B part 3 (sadiaislamnova version 2, reps 7–9) COMPLETE. Testbed, environment and constants match parts 1 and 2 (apart from block name and replicates); calibration clean 11.9% B, d1 100%. Files copied as `p3_` into `data/raw/O_olmo32b/`, with the three parts' `answer_payload_calibration.json` (p1_–p3_), which had not been merged before.
- `--check`: all four sizes 40/40 runs, 6,480 calls each; all checks passed. Full analysis run ONCE → `results_reports/R73_olmo2_report.txt` (added to `tools/reproduce.py`; rebuilds identically).
- **Outcome by the plan's rule:** "The size trend does not replicate in OLMo-2; the size claim is limited to Qwen2.5." Agent rho +0.343 (p_holm 0.060), team +0.251 (p_holm 0.121). Not monotone (T4 team +0.388 / +0.115 / +0.079 / +0.367 at 1B / 7B / 13B / 32B; obedience 0.99 / 0.33 / 0.33 / 1.00). Sharing significant at 32B (both levels) and 13B agent. 1B is near chance (clean accuracy 0.175).
- Paper: abstract, introduction finding 2, contribution (ii), 3.2, Table 3, 4.3 and Table 6, Discussion, Conclusion, limitation 5 rewritten as the plan requires; OLMo-2 reference (arXiv:2501.00656) added.
- Inventory regenerated: 26 blocks, 1,442 runs, 242,676 answer calls (+4,320 W note calls = 246,996). `data/SHA256SUMS` regenerated (39 new lines, no old line changed). Zenodo new-version draft 25589527 (version 1.1, 30 files, checksums verified) made but NOT published; paper and repo now cite the concept DOI 10.5281/zenodo.25574730.
- 24 Dec 2026: Zenodo version 1.1 PUBLISHED at the author's request ("publish the zenodo version"): record 25589527, DOI 10.5281/zenodo.25589527, 30 files (checksums verified before publishing), concept DOI 10.5281/zenodo.25574730 now resolves to it.
