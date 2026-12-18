# Superseded reports

| File | Replaced on | Why |
|---|---|---|
| `size_comparison_2026-11-23.txt` | 2026-12-01 | It could not be reproduced. Rerunning `analysis/analyze_size.py` with the pinned environment (`requirements.txt`) gives the same means, r, p and p_holm, but 10 bootstrap CI bounds differ by up to 0.004. The new intervals equal those in `size_trend.txt`, which is computed from the same data. The likely cause is the position of the shared random generator when the old file was made. No conclusion changes. |
| `classifier_report_2_of_4.txt` | 2026-12-03 | First run of R70, before access to Meta's two classifiers. The full run the same evening gave identical results for the first two classifiers and added the other two. |
| `inventory_19_blocks_2026-12-01.txt` | 2026-12-16 | Block W (R71) was added. `analysis/inventory.py` now adds the W row (60 runs, 9,720 answer calls) and the total becomes 20 blocks, 1,202 runs, 203,796 model calls. All other rows are unchanged. The script counts answer calls only, as before; the 4,320 note-writing calls of W are not in this total. |
| `inventory_20_blocks_2026-12-16.txt` | 2026-12-18 | Block M2 (R72) was added: 60 runs, 9,720 answer calls. The total becomes 21 blocks, 1,262 runs, 213,516 model calls (answer calls only; with the 4,320 note-writing calls of W, 217,836). All other rows are unchanged. |
