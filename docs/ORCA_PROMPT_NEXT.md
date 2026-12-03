Paste into Orca (opened in the project folder):

---
Read CLAUDE.md fully, then docs/IMPROVEMENT_PLAN.md. Follow every rule in CLAUDE.md §2. Do not invent numbers or citations.

Step 1. The new files are already in place (copied 3 Dec): analysis/analyze_exposure_obedience.py,
analysis/analyze_power_fdr.py, tools/check_numbers.py, tests/test_next_analyses.py, docs/number_sources.md,
docs/prespec/R69_exposure_obedience_power_fdr.md, docs/IMPROVEMENT_PLAN.md. The folder pimas_next_steps/ is an older
duplicate and can be deleted. Run `.venv-repro/bin/python -m pytest -q tests/` and show me the result (expect all pass,
12 of them in test_next_analyses.py). Change nothing else.

Step 2. Phase A1 text fixes in docs/paper/ (list each change before making it; I approve first):
"twenty blocks" in 5.1 -> 19; §3.1 "two open-weight models" wording; check "five defences" in §1;
state which model-task set "59–77%" (4.5) and "59–90%" (5.4) refer to; fill [ADD DATE] from the R-docs I give you.

Step 3. Run the number linter (expected now: 0 unmatched with the allow-list; rerun after every text edit):
`.venv-repro/bin/python tools/check_numbers.py docs/paper/paper_full.md results_reports --allow docs/number_sources.md`
Group the unmatched numbers into (a) derived from reported values (write the formula into docs/number_sources.md),
(b) from another source (name it), (c) possible errors. Show me (c) before fixing anything.

Step 4. Do NOT run the R69 analyses on real data until I write "approved" in the R69 file. (The field check is already
done: conditions are parsed from run_id.) After approval: append the SHA-256 of R69 to docs/prespec/HASHES.txt,
regenerate results.json for the 9 analyze_answer blocks into out/json/<BLOCK> with the pinned environment (diff each
report.txt against results_reports), run both scripts once, and save the reports in results_reports/R69/.
Note: data/raw chunk files are in iCloud ("Optimise Mac Storage"); download the folder first (Finder: right-click
data/raw -> Download Now) or reads fail with "Resource deadlock avoided".

Step 5. Build `make reproduce` (unzip -> all analyses -> diff with results_reports -> figures -> linter) and a GitHub
Actions workflow for pytest + linter + testbed SHA check. Do not edit src/testbed.py.
---
