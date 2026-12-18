# R69 results and the paper changes they required (applied on 3 Dec 2026)

*All 13 are in `docs/paper/paper_draft.pdf`. Source: `results_reports/R69/`. The approved plan says these sections change whatever the result shows.*

**What R69 found**
- **Claim 1 is supported.** Exposure × obedience predicted team-level manipulation: Spearman ρ = +0.79, p = 0.0001, over 33 conditions in 15 blocks.
- **Claim 2 is not supported.** The product ranked conditions better than exposure alone (0.69) or obedience alone (0.60), but both leads could be zero.
- **Many "no difference" results are only inconclusive.** Of 157 tests, 50 are significant, 47 are equivalent within ±0.10, and 60 are inconclusive.
- **One result weakens.** The team-level effect of expiry is significant in its own family (p_holm = 0.020), but not after correcting over all 157 tests (q = 0.054).

## Changes

**1. Section 5.1, title.** "One mechanism explains the results: exposure × obedience" → "Exposure × obedience predicts the harm"

**2. Section 5.1, the paragraph that starts "Team-level harm followed the product of the two factors."** Replace that sentence with:
> Across 33 conditions from 15 blocks, exposure × obedience in round 1 predicted team-level manipulation (Spearman ρ = +0.79, permutation p = 0.0001; Figure 8). The product ranked the conditions better than exposure alone (+0.69) or obedience alone (+0.60). Both 95% intervals for these leads included zero, so the data do not show that both factors are needed. This test was specified after the block results were known. gpt-oss-120b marks a limit: its agents obeyed almost every time they read the note, but their discussion kept the team's answer unchanged.

The rest of the paragraph stays. Add Figure 8 (`results_reports/R69/fig7_exposure_obedience.png`).

**3. Section 5.1, topology.** "The account also explains which variations did *not* matter much. Topology changed the path along which the effect travelled but not who was exposed, and no topology difference survived correction (Section 4.8)." → "Topology changed the path along which the effect travelled, but not who was exposed. No topology difference survived correction, although moderate differences cannot be ruled out (Section 4.8)."

**4. Abstract.**
- "Harm followed exposure, set by the memory design, times obedience, set by the model." → "Exposure, set by the memory design, times obedience, set by the model, predicted the harm."
- "Poisoning did not decay over six sessions and stopped once the note expired." → "Poisoning still acted in session six and stopped once the note expired."

**5. Introduction.**
- "**Harm = exposure × obedience.**" → "**Exposure × obedience predicted the harm.**"
- "(team manipulation +0.397, no different from no defence)" → "(team manipulation +0.397, against +0.330 with no defence)"

**6. Conclusion.** "The harm followed exposure, which system designers control, times obedience, which grew with model size." → "Exposure, which system designers control, times obedience, which grew with model size, predicted the harm."

**7. Section 4.8, last sentence of "Cross-topology tests".** Add: "All six comparisons are inconclusive, not equivalent: the smallest difference that the design could detect with 80% power was 0.17 to 0.33."

**8. Section 4.9, documents private.** "It did not differ from T3 at either level (both differences −0.015; p_holm = 0.41 and 0.85)." → "It was equivalent to T3 within ±0.10 at both levels (both differences −0.015; p_holm = 0.41 and 0.85)."

**9. Section 4.9, adaptive attacker.** "and did not differ from the undefended attack (agent −0.026, system +0.067; both p_holm = 0.72)" → "and was not significantly different from the undefended attack (agent −0.026, system +0.067; both p_holm = 0.72), although this comparison is inconclusive"

**10. Section 4.10.**
- Title: "Poisoning did not fade over six sessions, and stopped when the note expired" → "Poisoning still acted in session 6, and stopped when the note expired"
- "with no sign of decay" → "with no significant decay"
- "**No decay.**" → "**No significant decay.**"
- "A half-life could not be estimated because there was no decline: as long as the note stayed in the pinned set, it kept acting at full strength." → "The comparison is inconclusive (T4 agent 95% CI \[−0.168, +0.233\]), so a slow decline cannot be ruled out. The note still acted in session 6, as long as it stayed in the pinned set."
- Add after the expiry result: "The team-level effect of expiry did not stay significant after correction over all 157 tests in the study (q = 0.054)."

**11. Section 5.2.** "restored the full effect under labels: +0.397, not different from no defence (difference +0.067, p_holm = 0.72)" → "restored the effect under labels: +0.397, not significantly different from no defence (difference +0.067, p_holm = 0.72)"

**12. Section 3.6, new paragraph.**
> **Re-analyses across blocks.** After all blocks were finished, two further analyses were specified in writing and then run. The first tests whether exposure × obedience predicts team-level manipulation across conditions. The second gives, for each non-significant test, the smallest effect the design could detect and whether its 95% interval lies within ±0.10. It also corrects all 157 tests together (Benjamini–Hochberg). The block results were known when these analyses were specified, so the ±0.10 margin was not chosen blind.

**13. Section 6, new limitation.**
> With 10 replicates per condition, many null results are inconclusive: of 157 tests, 50 were significant, 47 were equivalent within ±0.10 and 60 were inconclusive.
