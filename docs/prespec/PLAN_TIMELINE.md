# Plan date, first data and deviations, per block

Made on 23 Dec 2026, in answer to review item M8. Dates come only from records in this repository. Blocks A–R (plans R13–R52) were pre-specified in the claude.ai project "Prompt Injection Research", whose records are not exported here yet. Their dates are therefore marked **to export**. The author should export those records into `docs/prespec/` and fill in the dates. Nothing in this table was estimated.

| Block(s) | Plan record | Plan written / approved | First data | Recorded deviations |
|---|---|---|---|---|
| Pilot (D_pilot) | R13–R15 | to export | to export | payload chosen by the 50% rule; pinned access added after the pilot (pilot excluded from all tests) |
| A, B | to export | to export | to export | — |
| D-Qwen, D-Llama | to export | to export | to export | — |
| E (ARC) | to export | to export | to export | ARC replaced a planned free-text task |
| F | to export | to export | to export | — |
| G-3B, G-14B, G-7B-4bit (size, R25; quantisation, R30) | R25, R30 | to export | to export | — |
| G-32B | R34 | to export | to export | rerun in smaller batches (R42; time of the rerun record unknown) |
| C-chain, C-full | R28 | to export | to export | — |
| M, AD, MA | R34 | to export | to export | — |
| H | R45 | to export | to export | — |
| P, R | to export | to export | to export | — |
| L (gpt-oss-120b) | R50 | to export | 16 Nov 2026 (replicate 0, `constants_rep0.json`) | two replicates rerun after quota cuts |
| Detection analysis | R53 (`R53_detection_prespec.md`) | 1 Dec 2026 | analysis run 1 Dec 2026 | clarifications written before the run (`R53_clarifications.md`) |
| Cross-block mechanism, power, FDR | R69 | approved 3 Dec 2026 | run 3 Dec 2026 | specified after the results of 19 blocks were known (post hoc by design) |
| Classifier sweep | R70 | approved 3 Dec 2026 | run 3 Dec 2026 | — |
| W | R71 | approved 3 Dec 2026 | Kaggle version 7, 7 Dec 2026 | see `R71_run_notes.md` |
| M2 | R72 | written 15 Dec, approved 16 Dec 2026 | part 1 checked 17 Dec 2026 (Kaggle version 1, `R72_run_notes.md`) | — |
| O (OLMo-2 size series) | R73 | approved 23 Dec 2026 | 23 Dec 2026 | 13B batch settings amended after an out-of-memory stop, before any 13B data (`R73_run_notes.md`) |
| Robustness checks | R74 | 23 Dec 2026 | run 23 Dec 2026 | post hoc (requested by the internal review) |

The SHA-256 of every plan from R53 on is in `HASHES.txt`. The decided-after-data items listed in the paper's limitations are: the access-mode factor, the corrected compliance measure, the mechanism test, the equivalence margin for blocks before W and M2, and the R74 checks.
