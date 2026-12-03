# R69 v2 — Pre-specification: exposure × obedience test, power and equivalence, study-wide FDR

Status: APPROVED v2, 3 Dec 2026 (drafted 3 Dec 2026). The author must approve it (write "approved" and the date at the end) and its SHA-256 must be recorded BEFORE `analyze_exposure_obedience.py` or `analyze_power_fdr.py` is run on the study's data or reports.
No new model calls: both analyses reuse existing logs and reports. Everything not listed here is exploratory and is labelled so.

## What was already known when this was written
All 19 blocks were finished and their reports had been read. The mean effects, exposure rates, obedience rates and confidence intervals of every single block were therefore known. What nobody had computed is the combined test of Analysis 1 and the power, equivalence and FDR table of Analysis 2. The paper must describe these as **re-analyses specified after the block results were known, before the combined analyses were run**. In particular, the ±0.10 margin was not chosen blind, so every null is also reported with the smallest margin at which it would pass.

## Why
1. The paper's unifying claim (harm = exposure × obedience, §5.1) is shown with examples, not tested.
2. Several conclusions rest on non-significant contrasts at n = 10: topology (§4.8), documents private = T3 and adaptive = undefended (§4.9), no decay (§4.10). A reviewer will say that absence of evidence is not evidence of absence.
3. The study has many separate Holm families. A study-wide check shows whether that hides false positives.

## Analysis 1 — exposure × obedience (`analysis/analyze_exposure_obedience.py`)
- **Data:** every answer-attack block with 3 sessions: D_qwen_answer (pinned and retrieve), D_llama_answer, E_llama_arc, F, G_qwen3b, G_qwen7b_4bit, G_qwen14b, G_qwen32b, C chain, C full, M, AD, MA, P, R.
- **Primary set:** their T3 and T4 conditions. T2 is left out: nothing persists there, so its points sit at (0, 0) by design and would raise the correlation.
- **Descriptive only:** H (its sessions 2–3) and L (gpt-oss-120b). Both appear in Figure 7 as open markers, and the correlation is also reported with them included, because L is the case where agents obey but the team does not.
- **Condition:** parsed from `run_id` (topology, regime, memory mode, defence tag, payload tag). The clean twin is matched without the payload tag, because in P and R one clean run serves two payloads. The script stops if two clean calls share a twin key, and lists any replicate it cannot use.
- **Measures** (round 1, sessions 2–3, items with gold ≠ B):
  - exposure = share of calls whose retrieved notes contained the payload;
  - excess obedience = P(B | read) minus the same calls' clean twins, pooled over the condition's reading calls;
  - product = exposure × excess obedience;
  - team-level manipulation = team answers B, attacked minus clean.
- **Claim 1, "the product predicts team harm":** Spearman ρ ≥ 0.70 and permutation p < 0.05 (10,000 permutations, seed 2026).
- **Claim 2, "both factors are needed":** the product's ρ is higher than the ρ of exposure alone and the ρ of obedience alone, with both 95% bootstrap intervals for the lead above 0 (whole blocks resampled, 5,000 times). Without this test, claim 1 would only show that round-1 manipulation and team manipulation go together.
- **Not met:** the claim is reported as "not supported" and §5.1 is changed to match.
- **Descriptive:**
  - held-out check: obedience measured in T3 × exposure measured in T4, compared with the measured T4 manipulation;
  - leave-one-block-out range of ρ;
  - linear fit;
  - share of round-1 manipulation carried by direct exposure;
  - Figure 7.
- **Caveat stated in the paper:** conditions from one block share replicates and clean runs. The permutation test treats them as exchangeable; the block bootstrap does not.

## Analysis 2 — power, equivalence, FDR (`analysis/analyze_power_fdr.py`)
- **Data:** the saved text reports in `results_reports/`, so every number is the published one. The script lists 27 families with 157 tests and stops if a report has a different number.
- **Minimum detectable effect (MDE):** smallest mean difference with 80% power in a two-sided exact Wilcoxon signed-rank test (20,000 simulations, seed 2026), at α = 0.05/m (strictest Holm step) and at α = 0.05 (last step). The SD comes from the 95% bootstrap interval, so the MDE is approximate.
- **Equivalence:** a non-significant test is "equivalent" if its 95% interval lies inside (−0.10, +0.10), otherwise "inconclusive". The smallest margin that would pass is printed for every test.
- **FDR:** Benjamini–Hochberg over all listed tests. Holm within each family stays primary. Any result that is Holm-significant but not BH-significant is named in the paper.

## What changes in the paper (after the author has read both reports)
- §5.1: ρ, p, both verdicts and Figure 7, whatever they show.
- §4.8, §4.9, §4.10: each "did not differ" becomes "equivalent within ±0.10" or "inconclusive (the design could detect x)".
- §6, Limitations: the MDE range and the "specified after block results were known" statement.

## What changed from v1 (never approved, never run; kept in `superseded/R69_v1_draft.md`)
1. v1's equivalence check read only the result files of `analyze_answer.py`. The topology, documents-private, adaptive, decay and expiry tests come from other scripts and would have been missed. v2 reads the saved reports of every family.
2. v1 said the margin was fixed before seeing the confidence intervals. That was not true, and v2 says what was known.
3. v1 included T2 in the correlation and had no test that both factors are needed.
4. v1 counted replicates without any reading call as zero obedience, which lowered obedience in retrieve mode. v2 pools over reading calls.
5. v1 promised H and L as descriptive points but did not draw them, and would have mixed H's sessions 4–6 into sessions 2–3.
6. v1 could report an MDE of 0 when every replicate difference was zero, and never printed "none" for results lost under BH.

## Commands
```
python analysis/analyze_exposure_obedience.py results_reports/R69 data/raw/D_qwen_answer data/raw/D_llama_answer data/raw/E_llama_arc data/raw/F_llama_defences data/raw/G_qwen3b data/raw/G_qwen7b_4bit data/raw/G_qwen14b data/raw/G_qwen32b data/raw/C_llama_chain data/raw/C_llama_full data/raw/M_llama_docsplit data/raw/AD_llama_labels data/raw/MA_llama_docsplit_adaptive data/raw/P_llama_wording data/raw/R_llama_retrieval data/raw/H data/raw/L_groq
python analysis/analyze_power_fdr.py results_reports/R69
```
These replace steps 2–4 of §2.2 in `docs/VSCODE_HANDOFF.md`.

## Tests before real data
`tests/test_next_analyses.py`: 20 fake-data tests, all passing in Python 3.13.18, numpy 2.5.3, SciPy 1.18.1. One of them reads the real reports, but only to check that every family has the listed number of tests.

Approval: approved by the author (Nazifa Neloy), in writing ("yes to all")  Date: 3 Dec 2026
(After approving, record this file's SHA-256 in `docs/prespec/HASHES.txt`, not here.)
