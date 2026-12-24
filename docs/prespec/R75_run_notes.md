# R75 run notes (mixed-effects logistic regression)

- Plan: [R75_mixed_effects.md](R75_mixed_effects.md), written and hashed on 24 Dec 2026 before any model was fitted. Environment: `R75_environment.txt` (R 4.6.2, lme4 2.1.0), recorded before the first real fit.
- Fake-data tests: `tests/test_R75.py`, 6 of 6 pass (filters, contrasts, Holm, and a simulated fit that recovers a planted effect).
- Pre-specified dry run (100 simulated datasets): **passed** on all three criteria. 99 of 100 estimated (97 full model, 2 fallback, 1 not estimable); mean sharing estimate +0.945 (truth +1.0); null persistence rejection rate 0.061. Report: `results_reports/R75_dryrun.txt`.
- Real analysis: run **once** on 24 Dec 2026 → `results_reports/R75_mixed_effects_report.txt`. Nothing in the plan was changed after the fit.
- Outcome by the plan's rule:
  - 4 of 22 contrasts confirmed, all in pinned mode at agent level: sharing for Qwen-7B (MMLU), Llama-8B (MMLU) and Llama-8B (ARC), and persistence for Llama-8B (ARC).
  - Retrieve mode (F1, primary): no contrast confirmed, and none is significant by the recomputed Wilcoxon test either.
  - 5 contrasts are not estimable, because every pre-specified model was singular (D-Llama team; code word AR, AP, BP) or there was a singular fit at all steps. This produces 3 disagreements with the recomputed Wilcoxon verdict (D-Llama team sharing; code word AP and BP sharing). None of the estimable contrasts contradicts the Wilcoxon verdict.
  - The ARC team-level estimates (LA team) are unstable (41 events; OR intervals spanning several orders of magnitude). They are not confirmed.
- Anything beyond this report (for example accepting singular fits, or a penalised model) would be exploratory and must be labelled so.
