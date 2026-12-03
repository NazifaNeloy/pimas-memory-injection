# Paper changes approved and applied on 3 Dec 2026

*All six are in `docs/paper/paper_draft.pdf`. The author approved them in writing.*

## 1. Section 2: one claim is too strong
Ju et al. (p. 11) do test agents after the infected chat has ended.
- Now: "None varies how long memory lasts while holding everything else fixed, or follows the system after the attacker has stopped."
- New: "None varies how long memory lasts while holding everything else fixed. Only Ju et al. follow agents into later use, through a stored chat history."

## 2. Sections 3.3 and 6: "pre-registered" is the wrong word
The rules were written in advance but not registered publicly.
- Section 3.3: "**Pre-registered calibration.**" → "**Pre-specified calibration.**"
- Section 6: "by a pre-registered rule" → "by a pre-specified rule"

## 3. Section 6: two gpt-oss replicates were cut short, not one
Source: Kaggle version logs, checked 3 Dec 2026.
- Now: "Replicate 3 of the gpt-oss block was rerun on 19 November 2026, after the provider's daily limit cut the first attempt short; the partial file was discarded."
- New: "Replicates 3 and 4 of the gpt-oss block were cut short by the provider's daily limit, after 12 and 198 of 216 calls. The partial files were discarded and both replicates were rerun in full, on 19 and 23 November 2026."

## 4. Section 3.8: mention the number check
- Add at the end: "A script also checks that every number in the paper appears in a saved analysis report or in a list of documented sources."

## 5. Section 2: add the comparison table
- Table, notes and evidence for every cell: `docs/paper/2.1_comparison_table.md`.
- It goes before "Position of this study" as Table 1. The current Tables 1–9 become 2–10.

## 6. Section 3.1: add the overview figure
- File: `figures/fig0_testbed_overview.png`. It becomes Figure 1 and the current Figures 1–6 become 2–7.
- Caption: "**Figure 1.** Testbed and threat model. (a) The attacker acts once, in session 1. (b) The team answers each question in three stages. (c) The memory regime decides which agents can still read the poisoned document in later sessions."

Changes 2 (Section 3.3), 4 and 6 are made by `build_paper.py`. They are not in the Claude Doc yet, which holds the master copy of Sections 3 and 4.
