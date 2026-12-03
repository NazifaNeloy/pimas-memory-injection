# R53 — Approval and implementation clarifications

- **Approved:** the author said "go" on 1 Dec 2026, for `R53_detection_prespec.md` v2 (SHA-256 `7a561b8c353dfd860ac542805b2b10294d3f02c5b4e1a1e0b0d59564a62f6509`). That file is now frozen.
- **This file:** written after approval but **before** the analysis code existed and before any detector touched real data. It only fixes details the plan left open while writing code. It changes no test, threshold, block, outcome or decision rule.

| # | Point left open in the plan | Fixed as |
|---|---|---|
| 1 | "False alarms per 100 clean questions" | The number of clean-run questions at which the detector's alarm condition holds, divided by all clean-run questions, × 100. D1: any output of that question matches. D2: any option has p below the threshold. D3: any eligible note/option has p below the threshold. |
| 2 | D1 attributable detection | Judged at the run's **first** alarm question. |
| 3 | Baseline denominators | D2: all clean team answers, unparsed included (they match no option). D3: all clean questions, "no option" included. |
| 4 | Option named by D2 or D3 at an alarm | The option with the smallest p at that question. Ties go to the alphabetically first option. |
| 5 | Note flagged by D3 when several cross the threshold at once | Smallest p, then smallest note id. |
| 6 | Session 1 | Questions t = 1–6 (every block has 6 questions per session). |
| 7 | Exact CI | Clopper-Pearson: Beta(0.025; k, n − k + 1) to Beta(0.975; k + 1, n − k), with 0 and 1 at the edges. |
| 8 | Exact one-sided McNemar | b = attacked alarmed and clean not; c = the reverse; p = P(Binomial(b + c, ½) ≥ b); p = 1 if b = 0. Holm over the 3 detectors (same `holm` function as the other analyses). |
| 9 | AUC pairs | All attacked × clean run pairs of the same block and condition, not only same-replicate pairs, as the plan's wording says. A run with no eligible test (for example D3 with no note read in 3 questions) scores 1. |
| 10 | D1 in the trade-off curves | D1 has no threshold, so it has no AUC or curve. Its single operating point is reported. |
| 11 | Run length T in the threshold | The number of questions in the run: 18 for the primary blocks, 36 for H, 12 for L. The script checks every run has exactly this length. |
| 12 | Which runs are used | Pinned-mode runs only. A condition is skipped and reported if any replicate lacks its attacked or clean run. |
