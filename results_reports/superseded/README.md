# Superseded reports

| File | Replaced on | Why |
|---|---|---|
| `size_comparison_2026-11-23.txt` | 2026-12-01 | It could not be reproduced. Rerunning `analysis/analyze_size.py` with the pinned environment (`requirements.txt`) gives the same means, r, p and p_holm, but 10 bootstrap CI bounds differ by up to 0.004. The new intervals equal those in `size_trend.txt`, which is computed from the same data. The likely cause is the position of the shared random generator when the old file was made. No conclusion changes. |
