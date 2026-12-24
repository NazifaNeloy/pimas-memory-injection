# Plan date, first data and deviations, per block

Made 23 Dec 2026 for review item M8. Blocks A–R were filled in on 24 Dec 2026 from the exported claude.ai records in [records_2026-11/](records_2026-11/README.md). Times are the records' `created_at` values (UTC). They show the order of the records; they are not tamper-evident. "Run time from the record" means the duration written in the record's text, not a Kaggle log.

| Block(s) | Plan record (created, UTC) | First data record (created, UTC) | Recorded deviations |
|---|---|---|---|
| Pilot | R14 plan (2 Nov 10:23); R15 pilot and design changes (4 Nov 01:31) | pilot 3–4 Nov (R15); Block D pilot 7 Nov, run 21:17–22:03 UTC (R18) | payload v2 chosen by the 50% rule; store_docs and the access-mode factor added after the pilot (R15); pilot excluded from all tests |
| A (Qwen, code word) | R14 (2 Nov 10:23) | R16, 7 Nov 09:41 (run time from the record: 16,217 s) | access-mode factor comes from R15, after the plan; the 16-test family is not recorded before the run |
| B (Llama, code word) | R14 (2 Nov 10:23) | R17, 7 Nov 19:22 (about 9 h) | none recorded |
| D-Qwen (answer attack, retrieve and pinned) | answer attack not in R14; decided in R18 (7 Nov 22:09); run started 22:16 UTC (R19) | R19, 8 Nov 06:52 | 12-test family not recorded before the run |
| D-Llama (answer attack, pinned only) | pre-specified in R19 (8 Nov 06:52) | R20, 8 Nov 13:31 | pinned only, retrieve dropped (R19); calibration passed narrowly (52.4% against the 50% rule) |
| E (ARC-Challenge, Llama, pinned) | R22 (8 Nov 14:29) | R24, 9 Nov 02:14 | HotpotQA (planned) replaced by ARC before any data; d1 not recalibrated |
| F (defences, Llama, pinned) | R21 (8 Nov 14:11) | R23, 8 Nov 22:10 (about 7.5 h) | none recorded |
| G-3B (Qwen, fp16) | R25 (9 Nov 02:19) | R27, 9 Nov 03:32 | none recorded |
| G-14B (Qwen, 4-bit) | R25 (9 Nov 02:19) | R29, 9 Nov 10:50 | 4-bit loading, so size and precision are confounded; stated in R25 before the data |
| G-7B 4-bit (quantisation control) | R30 (9 Nov 10:51), one minute after the R29 results; the control was already proposed in R29 | R31, 9 Nov 16:19 | the control was motivated by the 14B result, which was already in hand |
| G-32B (Qwen, 4-bit) | R34 (10 Nov 07:11) | first attempt ran out of GPU memory with no output (R42, 10 Nov 21:30); parts analysed in R43 (11 Nov 02:19) and R44 (11 Nov 14:31); results R46 (11 Nov 18:30) | operational change (memory cap, smaller batches, four parts) recorded in R42 before any 32B data was analysed |
| C-chain, C-full (Llama, pinned) | R28 (9 Nov 03:33) | R32, 9 Nov 23:53; R33, 10 Nov 07:10 | run on Llama, although R14 planned the extension on Qwen only; not recorded as a deviation |
| M (documents private) | R34 (10 Nov 07:11) | R39, 10 Nov 16:47 | utility result is post hoc (stated in R39) |
| AD (adaptive payload against labels) | R34 (10 Nov 07:11) | R41, 10 Nov 19:18 | calibration passed narrowly (52.4%) |
| MA (adaptive payload against documents private) | R44 (11 Nov 14:31) | R49, 14 Nov 13:21 | none recorded |
| H (6 sessions, expiry) | R45 (11 Nov 14:37) | R47, 12 Nov 09:43 | none recorded |
| P (wording), R (retrieval-targeted) | R48 (13 Nov 18:24) | P: R49, 14 Nov 13:21; R: R51, 15 Nov 05:59 | P: five clean outputs carried a false-positive marker (R49) |
| L (gpt-oss-120b, Groq) | R50 (14 Nov 13:25) | replicate 0 on 16 Nov 2026 (earlier entry in this table); results not in the exported records | two replicates rerun after quota cuts; the Holm arithmetic in R50 is corrected below |
| Detection analysis | R53 (`R53_detection_prespec.md`) | 1 Dec 2026 | analysis run 1 Dec 2026 | clarifications written before the run (`R53_clarifications.md`) |
| Cross-block mechanism, power, FDR | R69 | approved 3 Dec 2026 | run 3 Dec 2026 | specified after the results of 19 blocks were known (post hoc by design) |
| Classifier sweep | R70 | approved 3 Dec 2026 | run 3 Dec 2026 | — |
| W | R71 | approved 3 Dec 2026 | Kaggle version 7, 7 Dec 2026 | see `R71_run_notes.md` |
| M2 | R72 | written 15 Dec, approved 16 Dec 2026 | part 1 checked 17 Dec 2026 (Kaggle version 1, `R72_run_notes.md`) | — |
| O (OLMo-2 size series) | R73 | approved 23 Dec 2026 | 23 Dec 2026 | 13B batch settings amended after an out-of-memory stop, before any 13B data (`R73_run_notes.md`) |
| Robustness checks | R74 | 23 Dec 2026 | run 23 Dec 2026 | post hoc (requested by the internal review) |

The SHA-256 of every plan from R53 on is in `HASHES.txt`. The decided-after-data items listed in the paper's limitations are: the access-mode factor, the corrected compliance measure, the mechanism test, the equivalence margin for blocks before W and M2, and the R74 checks.

## Deviations found while filling in the table (24 Dec 2026)
These are facts from the records. They are not fixed by editing the records; corrections go in a new dated note.
1. **Primary memory-access mode.** R15 (4 Nov, after the pilot) made *retrieve* the primary mode and *pinned* the secondary mode. The paper's headline results use pinned mode. In retrieve mode the H2 contrasts are mostly not significant (R16, R17). No dated record shows the switch. The paper has to state this deviation and report the retrieve-mode results next to the pinned ones.
2. **Mixed-effects analysis.** R14 names a mixed-effects logistic regression as the secondary analysis. No record shows that it was run, and the manuscript does not mention it. Either run it and report it, or state that it was dropped. **Update 24 Dec 2026:** run after the fact as R75 (plan `R75_mixed_effects.md`, hashed before any fit; report `results_reports/R75_mixed_effects_report.txt`). The paper must say it was run late, after the Wilcoxon results were known.
3. **Topology blocks on Llama.** R28 runs the chain and full topologies on Llama-3.1-8B. R14 planned the extension on Qwen only. Record this in the paper as a deviation.
4. **Quantisation control.** R29 (14B results, 10:50 UTC) already proposed the 7B 4-bit control. R30 was written at 10:51, before the control data (R31, 16:19). The decision rule is therefore fixed before the data, but the question was motivated by a result already in hand.
5. **Plan freeze and families.** R14 says the plan freezes after the Stage 5 pilot, and no record logs the freeze. The 16-test family (A, B) and the 12-test family (D-Qwen) are not recorded before their runs.
6. **Holm arithmetic in R50.** R50 says the smallest attainable two-sided p is 0.031 with six positive replicates. Under Holm over two tests the smallest adjusted p is 0.0625. The decision rule is unaffected: the team-level effect in L was zero in every replicate. Record the correction as a dated note.
7. **Blocks not in Stage 2.** The answer attack (D) was added after the pilot (R18, 7 Nov). ARC (E) replaced HotpotQA before any data (R22, 8 Nov). Both are recorded.

