# Prompt to paste as the first message in Claude Code (VS Code)

I'm continuing my research project from a claude.ai conversation. Please read `CLAUDE.md` in this folder fully first; it explains the project, the rules, all results so far and the open tasks.

Then do these steps, one at a time, and wait for my reply after each:

1. Look at the folder and tell me which Kaggle output zips are present and which are missing compared with the block list in CLAUDE.md §5–6.
2. Unzip each output into `data/raw/<BLOCK>/` as described in CLAUDE.md §6 (merge the G_qwen32b parts and the H parts). Don't delete my original zips.
3. Set up a Python environment (numpy, scipy, matplotlib, pytest), run `pytest tests/`, then rerun the analysis scripts and check that the numbers match `results_reports/`. Report any mismatch; don't change any result.
4. Continue with the open tasks in CLAUDE.md §8, starting with what I ask for.

Rules for you: never invent numbers or citations; write any new experiment's pre-specification into `docs/prespec/` before I run it; explain each step simply, and why the research needs it; give me complete runnable code for Kaggle cells.
