# R69 — Pre-specification: exposure × obedience test, power/equivalence, study-wide FDR

Status: DRAFT, 3 Dec 2026. Must be approved by the author (write "approved" + date below) and its SHA-256
recorded BEFORE `analyze_exposure_obedience.py` or `analyze_power_fdr.py` touches real logs.
No new model calls. Re-analysis of existing logs only. Everything not listed here is exploratory and is labelled so.

## Why
1. The paper's unifying claim ("harm = exposure × obedience", §5.1) is shown with examples, not tested.
   One test across all answer-attack conditions turns it into evidence.
2. Several conclusions rest on non-significant contrasts at n = 10 (topology §4.8; documents-private = T3 §4.9;
   adaptive = undefended §4.9; no decay §4.10). A reviewer will say "absence of evidence". We report what
   each test could detect (MDE) and whether the null is small (equivalence).
3. 19 separate Holm families: a sensitivity check of study-wide false discovery.

## Analysis 1 — exposure × obedience (`analysis/analyze_exposure_obedience.py`)
- **Data (primary set):** every answer-attack block with 3 sessions loaded by `analyze_block.load`:
  D_qwen_answer (pinned and retrieve), D_llama_answer, E_llama_arc, F, G_qwen3b, G_qwen7b_4bit, G_qwen14b,
  G_qwen32b, C_llama_chain, C_llama_full, M, AD, MA, P, R. **Descriptive only:** H (6 sessions), L (2 sessions, other format).
- **Condition:** parsed from `run_id` = `<BLOCK>-r<rep>-<topology>-<regime>-<mode>[-<defence tag>][-pv_<payload>]-<atk|clean>`.
  Field check done 3 Dec 2026 on chunk0 of F, M, P, R (keys and run IDs only, no outcomes): the records have no
  defence or payload field; the defence (filter, labels, docsplit) and payload (pv_p1, pv_p2, pv_d1, pv_r1) are encoded
  in `run_id`. In P and R one clean run per replicate serves two payloads, so the clean twin is matched on
  topology, regime, mode and defence tag only. Rows without `stage` (e.g. F's filter logs) are dropped. The script stops
  if two clean calls share a twin key (duplicate data files).
- **Per replicate**, round 1, sessions 2–3, items with gold ≠ B: read rate; excess obedience (P(B | read) minus the
  same calls' clean twins); eo = read × excess obedience; spill-over term; team-level manipulation.
- **Primary test:** Spearman ρ between condition means of eo and team-level manipulation; permutation p
  (10,000, seed 2026). **Decision rule:** supported if ρ ≥ 0.70 and p < 0.05. Otherwise reported as not supported.
- **Descriptive:** linear fit and R²; median share of round-1 manipulation carried by direct exposure; Figure 7.
- **Stated caveat:** conditions from one block share replicates and clean runs, so they are not independent;
  the permutation p treats them as exchangeable and is read with that in mind.

## Analysis 2 — power, equivalence, FDR (`analysis/analyze_power_fdr.py`)
- **Data:** the `results.json` of every block analysis (regenerated with the pinned environment).
- **MDE:** smallest mean difference with 80% power, two-sided Wilcoxon, n = 10, α = 0.05/m (m = size of the test's Holm
  family), SD from the bootstrap CI (normal approximation; labelled approximate).
- **Equivalence margin:** ±0.10 (10 points of manipulation or accuracy). A non-significant test whose 95% CI lies inside
  (−0.10, +0.10) is "equivalent"; otherwise "inconclusive". Margin fixed here, not after seeing CIs.
- **FDR:** Benjamini–Hochberg over all primary tests of all blocks. Holm within block stays primary; BH is a sensitivity
  line. Every result that is Holm-significant but BH-non-significant is listed in the paper.

## What changes in the paper
- §5.1 gets the ρ, p and Figure 7 (whatever they show, including "not supported").
- §4.8, §4.9, §4.10: every "did not differ" becomes "equivalent within ±0.10" or "inconclusive (MDE = x)".
- §6 Limitations item 4 cites the MDE range.

## Tests run before real data
`tests/test_next_analyses.py`: 12 fake-data tests (known exposure/obedience recovered; identity check; shared clean run for two payloads; filter logs ignored; stop on duplicate data; real run-ID formats; session-1 and
gold = B exclusion; BH by hand; MDE ordering; equivalence verdicts; linter). All pass in Python 3.13.18 / numpy 2.5.3 /
SciPy 1.18.1.

Approval: ____________________  Date: __________
(After approving, record this file's SHA-256 in docs/prespec/HASHES.txt, not here.)
