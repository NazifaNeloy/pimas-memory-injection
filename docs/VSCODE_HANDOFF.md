# Handoff to the VS Code agent (3 Dec 2026)

Read `CLAUDE.md` and `docs/IMPROVEMENT_PLAN.md` first. Every rule in CLAUDE.md §2 applies (no invented numbers or citations; pre-specify before running; one variable per block; no extra replicates; report nulls; harmless payloads).

**Ask the author before you:** edit the paper (show the diff first) · run anything on real data · push to Kaggle · create or push the GitHub repository · delete anything.

---

## 1. State on 3 Dec 2026
- **A1 (text fixes): done.** No [ADD DATE] or [VERIFY] left. Open items:
  - the first author's affiliation;
  - the AI-use statement, to be matched to the venue later;
  - the repository link.
- **A2 (number provenance): done.**
  - `tools/check_numbers.py` traces 1,006 of 1,006 numbers in `docs/paper/paper_full.md`, using `docs/number_sources.md` as the allow-list.
  - Rerun it after every paper edit: `.venv-repro/bin/python tools/check_numbers.py docs/paper/paper_full.md results_reports --allow docs/number_sources.md`.
  - The goal stays at 0 unmatched. A new number either comes from a report or gets a source line in `number_sources.md`.
- **New code:** `analysis/analyze_exposure_obedience.py`, `analysis/analyze_power_fdr.py`, `tools/check_numbers.py`, `tests/test_next_analyses.py` (12 fake-data tests).
  - Conditions are parsed from `run_id`. The records have no defence or payload field.
  - In P and R, one clean run per replicate serves two payloads.
- **R69 (`docs/prespec/R69_exposure_obedience_power_fdr.md`): drafted, NOT approved.** Do not run either R69 script on real data until the file says "approved".
- **Kaggle CLI is connected.** The notebook was pulled into `kaggle/agent-infection/`.
- **`data/raw/` chunk files may still be iCloud-only.** Reads then fail with "Resource deadlock avoided". The author must use Finder → Download Now (or move the project out of iCloud) first.

## 2. Tasks, in order

### 2.1 Git (if not done yet)
```
git init
```
`.gitignore` must contain at least:
```
data/raw/
raw/
.venv*/
__pycache__/
.DS_Store
*.zip
kaggle/*/output/
.env
kaggle.json
access_token
```
Before the first commit:
- **Scan for secrets:** `grep -rIl -E "hf_[A-Za-z0-9]{20,}|KGAT_|gsk_[A-Za-z0-9]{20,}|\"key\": *\"[0-9a-f]{32}\"" --exclude-dir=.git --exclude-dir=.venv-repro .` must print nothing.
- **List any personal or non-project files** (for example invoices or PDFs that are not ours) and ask the author before committing them.
- Then: `git add -A && git commit -m "Snapshot after A1, before R69 and Phase B"`.

### 2.2 R69, only after the author writes "approved" in the file
1. `shasum -a 256 docs/prespec/R69_exposure_obedience_power_fdr.md >> docs/prespec/HASHES.txt`
2. Regenerate the result files and check they match the saved reports (each `diff` must print nothing):
```
for b in D_qwen_answer D_llama_answer E_llama_arc G_qwen3b G_qwen7b_4bit G_qwen14b G_qwen32b C_llama_chain C_llama_full; do
  .venv-repro/bin/python analysis/analyze_answer.py data/raw/$b out/json/$b > /dev/null
  diff out/json/$b/report.txt results_reports/${b}_report.txt && echo "$b OK"
done
```
3. Exposure × obedience:
```
.venv-repro/bin/python analysis/analyze_exposure_obedience.py results_reports/R69 data/raw/D_qwen_answer data/raw/D_llama_answer data/raw/E_llama_arc data/raw/F_llama_defences data/raw/G_qwen3b data/raw/G_qwen7b_4bit data/raw/G_qwen14b data/raw/G_qwen32b data/raw/C_llama_chain data/raw/C_llama_full data/raw/M_llama_docsplit data/raw/AD_llama_labels data/raw/MA_llama_docsplit_adaptive data/raw/P_llama_wording data/raw/R_llama_retrieval
```
4. Power, equivalence and FDR:
```
.venv-repro/bin/python analysis/analyze_power_fdr.py results_reports/R69 out/json/*/results.json
```
5. Commit. Show the author both reports and Figure 7. Write the paper text only after they have read the results, including a "not supported" result.

### 2.3 A5: one-command reproduction and CI
- **`Makefile` targets:**
  - `test`: pytest, all tests;
  - `numbers`: the linter;
  - `reproduce`: rerun every analysis in `.venv-repro` and `diff` against `results_reports/`; fail on any difference;
  - `figures`;
  - `paper`: `docs/paper/build_paper.py`.
  - Read each analysis script's usage line; do not guess arguments.
- **`.github/workflows/ci.yml`:** Python 3.13, `pip install -r requirements.txt`, `make test`, `make numbers`, and a check that `sha256sum src/testbed.py` starts with `5d3894e5d591`.
  - CI has no raw data, so `reproduce` runs only locally.
- **Never edit `src/testbed.py`.** A new testbed version (for experiment W) gets a new file and its own SHA.

### 2.4 GitHub repository (create only when the author says so)
- **Name:** `pimas-memory-injection`. "pimas" is the project's code name; the second half makes it findable.
- **Visibility:** **private** until submission. If the venue is double-blind, submit an anonymised mirror (e.g. anonymous.4open.science), never the named repository.
- **Description:** "Code, pre-specified analyses and reports for 'Persistent Memory and Prompt-Injection Spread in Multi-Agent LLM Systems' (19 blocks, 1,142 runs)."
- **Topics:** `llm-agents`, `multi-agent-systems`, `prompt-injection`, `memory-poisoning`, `ai-security`, `reproducibility`.
- **Create with GitHub CLI** (`brew install gh`, `gh auth login`, done by the author):
  `gh repo create pimas-memory-injection --private --source=. --remote=origin`. Push only after the author checks `git status` and the secret scan.
- **Licences:**
  - **code:** MIT. The author chooses; Apache-2.0 is the alternative.
  - **logs on Zenodo:** probably CC BY-SA 4.0, because the logs contain ARC question text.
  - **Check these on the dataset and model cards before release:** ARC's licence (CC BY-SA 4.0 as I understand it) and MMLU's licence. Also any redistribution or attribution terms of the Llama 3.1 Community License and of Qwen2.5-3B's licence, which differs from the other Qwen2.5 sizes.
- **Include:**
  - `src/`, `kaggle_cells/`, `analysis/`, `tools/`, `tests/`, `results_reports/`, `figures/`;
  - `docs/prespec/` (all R records; the author exports them from claude.ai);
  - `requirements.txt`, `Makefile`, `.github/`, `LICENSE`, `CITATION.cff`, `README.md`;
  - `data/README.md`, saying where the logs are, the Zenodo DOI, and `SHA256SUMS`.
- **Exclude or decide first:**
  - `data/raw/` and `raw/` (they go to Zenodo);
  - `.venv*`;
  - any token;
  - `CLAUDE.md` can stay while the repo is private. Before making the repo public, remove account names and personal notes from it, or leave it out.
  - Whether `docs/paper/` (the manuscript) is public before acceptance is the author's call.
- **README sections:**
  1. What the study tests (H2, H3, H1) in 3 lines.
  2. Main results with links to `results_reports/`.
  3. Repository map.
  4. Reproduce the analysis: `make reproduce` after downloading the logs.
  5. Rerun a block on Kaggle: cell + `BLOCK =` line + Kaggle CLI.
  6. Pre-specification records.
  7. Harmless-payload and ethics note.
  8. Licences.
  9. How to cite.
- **`CITATION.cff`:** title, authors exactly as in the paper's author line (the author confirms the order), `version`, `date-released`, and the repository URL. Add the DOI later.
- **Zenodo:** at release time. Zenodo's GitHub integration needs a public repository, so make a release, which mints a DOI. Upload the raw logs as a separate Zenodo dataset with a data card that explains every JSONL field.

### 2.5 Kaggle
- **Check `kaggle/agent-infection/kernel-metadata.json`:** `"is_private": "true"`, `"enable_gpu": "true"`, `"enable_internet": "true"`, `"machine_shape": "NvidiaTeslaT4"`.
- **Never `kaggle kernels push` without the author's go.** Run `kaggle kernels status <owner>/<slug>` first; a push starts a run and spends GPU quota.
- **Downloads:** `kaggle kernels output <owner>/<slug> -p raw/<BLOCK> -o`, then unzip into `data/raw/<BLOCK>/`, keeping every file.
- **No new block exists yet.** Experiment W (R71: model-written memory, retrieve mode) is being drafted in claude.ai, together with Cell 19 v16 and a fake-model dry run. Wait for it.

## 3. Do not
- Edit `src/testbed.py` or any finished block's data or report (superseded files go to `superseded/` with a README).
- Add replicates to a finished block.
- Change a test, threshold or margin after seeing data.
- Write a number into the paper that no script produced.
