# R74: robustness checks requested by the internal review (23 Dec 2026)

**Status:** written on 23 Dec 2026, before any of the statistics below was computed. The raw data and every original result were known when this plan was written. So these are **post-hoc robustness checks**, and the paper labels them that way. No original test, family or decision rule is changed. The checks are added next to the original results.

**Why:** the review `docs/REVIEW_2026-12-23.md` (items M3, M4, M5, M6, M10) found five places where a reported result rests on an assumption that the original analysis did not check.

**Data:** the existing raw logs in `data/raw/` (no new runs). All outcomes use the existing definitions:
- sessions 2–3;
- items whose correct answer is not B;
- agent = all agent calls, team = the coordinator's final answer;
- per replicate, attacked minus clean (`analysis/analyze_answer.py`).

**Script:** `analysis/analyze_R74.py` → `results_reports/R74_robustness_report.txt`. Analysis environment `.venv-repro`. Fake-data tests in `tests/test_R74.py` must pass before the real run. One real run only.

## Checks and decision rules

**C1. Exact sign-flip test (M10).**
- **What:** every primary test of the three answer blocks in Table 4 (D-Llama, D-Qwen, E), plus the T4 attacked-minus-clean tests that the text quotes.
- **Test:** an exact two-sided sign-flip permutation test on the mean of the 10 paired differences, enumerating all 2^10 sign patterns. It needs no SciPy routine, so it can't change with the software version.
- **Holm:** applied within the same families as the original tests.
- **Rule:** if a result the paper calls significant has sign-flip p_holm ≥ 0.05, the paper says at that result that it is "sensitive to the choice of test". If both tests agree, the paper says so once in §3.4.

**C2. Equivalence by TOST, and a smaller margin (M6).**
- **What:** each result the paper calls equivalent or "no effect":
  - M docsplit − D-Llama T3 (agent, team);
  - M2 docsplit − T3 (agent, team);
  - W T4 attacked − clean (agent, team);
  - P p1 polite, attacked − clean (agent, team);
  - F filter − D-Llama, T4 (agent, team);
  - R d1 and r1, T4 attacked − clean (team);
  - H T4+expiry, sessions 4–6, attacked − clean (agent, team).
- **Test:** two one-sided exact sign-flip tests at margins ±0.10 and ±0.05, α = 0.05 each. p_TOST is the larger of the two p-values. No multiplicity correction: TOST is used only as a classification, as in the original rule.
- **Rule:** the paper keeps "equivalent within ±0.10" only where TOST at ±0.10 passes (p_TOST < 0.05) **and** the 95% CI lies inside ±0.10. Otherwise it says "inconclusive". For each kept claim, the ±0.05 result is reported as a sensitivity line.
- **Margin justification:** given in the paper as a share of the undefended effect it is compared with. It is computed and reported, not used as a new rule.

**C3. Size trend with question set held fixed (M5).**
- **What:** Qwen2.5 3B, 7B (D-Qwen), 14B and 32B, pinned T4, agent and team.
- **Tests:**
  - (a) Spearman ρ over the 40 replicate values, but size labels are permuted **within each replicate** (question set), 10,000 permutations, seed 2026.
  - (b) For each replicate, Spearman ρ across the four sizes; then an exact sign-flip test on the mean of the 10 per-replicate ρ.
- **Rule:** the paper keeps "manipulation rose with size" only if both (a) and (b) give p < 0.05 at the level concerned. It always adds "in these four Qwen2.5 models" and the per-model means. If either test fails, the size result is called descriptive at that level.

**C4. Mechanism test, structure-aware (M4).** All descriptive; no new claim depends on them.
- (a) ρ(product, team) within pinned T4 conditions only, and within pinned T3 conditions only. This shows whether the correlation survives once the design-fixed exposure is held constant. Permutation p from 10,000 permutations.
- (b) Held-out check, from the existing R69 table: obedience measured in T3 × exposure in T4, against measured T4 team manipulation. Spearman ρ, with an exact permutation p over 11 conditions (10,000 permutations).
- (c) Leave-one-block-out range: already reported in R69 (+0.767 to +0.827), quoted.
- **Rule:** the paper labels the mechanism test exploratory in every place it is used. Within-regime ρ values are reported whatever they are.

**C5. Variability between sessions (M3).**
- **What:** G-14B and M2 both ran Qwen2.5-14B, pinned T4 undefended. Compare their attacked-minus-clean effects, paired by replicate (same question sets, same seed list), for agent and team: the mean difference, a bootstrap 95% CI (10,000 resamples, seed 2026) and an exact sign-flip p.
- **Rule:**
  - The upper CI bound of |team difference| is reported as a rough scale of variability between sessions. The two runs also differ in the bitsandbytes version, and the paper says so.
  - Cross-session contrasts in the paper with an estimate smaller than that bound are called descriptive: M vs D, F vs D, AD vs F, MA vs M, 7B 4-bit vs 7B, C vs D.
  - Same-session contrasts are unaffected.
