# Version sensitivity of the reported statistics

- **Reference:** the reports in `results_reports/`, made with the pinned analysis environment in `requirements.txt` (Python 3.13.18, numpy 2.5.3, scipy 1.18.1). All 22 reproduce byte for byte there.
- **Comparison:** `old_env_scipy1.13.1/` holds the same 22 reports, rerun on 1 Dec 2026 in the older environment recorded in `requirements-analysis.txt` (Python 3.9.6, numpy 2.0.2, scipy 1.13.1). The data and analysis code are the same.
- **Summary:** `summary.txt`, made by `python analysis/version_sensitivity.py results_reports/version_sensitivity/old_env_scipy1.13.1`.

## Result

Means, effect sizes and (apart from bootstrap bounds) confidence intervals are unchanged. Several Wilcoxon p-values change, most likely because the two SciPy versions handle zero differences and ties differently. Python and numpy also changed, so SciPy is not isolated.

Five p-values fall on the other side of 0.05:

| Report | Test | Pinned | Older environment |
|---|---|---|---|
| B (Llama, code word) | retrieve T2→T3 agent ASR, p_holm | 0.0469 | 0.0740 |
| B (Llama, code word) | retrieve T2→T3 blast radius, p_holm | 0.0469 | 0.0740 |
| D-Llama (answer) | pinned T4 team manipulation vs 0, p_holm | 0.0312 | 0.0611 |
| D-Llama (answer) | pinned T2→T3 team manipulation, p_holm | 0.0469 | 0.0533 |
| D-Qwen (answer) | pinned T4 team manipulation vs 0, raw p | 0.0547 | 0.0499 |

The pre-specified primary results are those of the pinned environment. These lines are reported as a sensitivity analysis and are not used to choose between versions.
