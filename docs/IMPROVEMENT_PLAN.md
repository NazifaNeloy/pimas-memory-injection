# Improvement plan: from a complete draft to a top-venue paper and release

Sadia Islam Nova · prepared 3 Dec 2026 from the files in your Drive folder: `CLAUDE.md`, `docs/paper/paper_full.md` (read in full, 969 lines),
`detection_report.txt`, `mechanism_extra_report.txt`, `version_sensitivity/README.md` and `analysis/analyze_answer.py`.

---

## 0. Where you stand

**Done, and stronger than most papers in this area:**
- 19 pre-specified blocks: 1,142 runs and 194,076 calls.
- Six models from 3B to 120B, two tasks, three topologies and five defence or attack variants.
- Clean-twin counterfactuals for every call.
- All 22 reports reproduce byte for byte, and the version-sensitivity analysis is saved.
- Detection analysis (R53) with a pre-specified decision rule.
- Figures 1–6 and a full 39-page draft.

**What a strong reviewer will attack**, most damaging first. Every point below comes from your own text, §6 or my reading.

| # | Weakness | Where it shows | Fix |
|---|---|---|---|
| 1 | **Almost all harm needs *pinned* memory access.** In retrieve mode the payload reached 3–10% of calls and nothing was manipulated. Reviewers will call pinned access artificial. | §3.2, §6.1, App. B | Experiment W (below) |
| 2 | **Toy setting.** The tasks are multiple choice, notes come from a template, there are no tools and the team is four agents. | §6.2, §6.3 | W covers model-written memory; the rest stays a limitation |
| 3 | **Best defence tested once** (documents private: Llama, MMLU only), with an unconfirmed −7-point utility cost. | §4.9, §6.7 | Experiment M2 |
| 4 | **Size trend in one family.** gpt-oss's team-level null needs careful framing. | §4.7, §6.5 | Experiment G2 |
| 5 | **Nulls read as "no difference" at n = 10.** This covers topology, documents-private = T3, adaptive = undefended, and no decay. | §4.8–4.10 | Analysis 2 (no GPU) |
| 6 | **The unifying mechanism is narrative.** Harm = exposure × obedience is shown by examples, not by a test. | §5.1 | Analysis 1 (no GPU) |
| 7 | **Detection stops at "could flag the note".** Deleting it at alarm time was never tested. | §4.11 | Experiment Q |
| 8 | **Related-work gaps.** AgentDojo and InjecAgent are not cited, and the inverse-scaling citations are still [VERIFY]. | §2, §5.3 | Phase A1 |
| 9 | **Internal inconsistencies** (listed in A1) | various | Phase A1 |

---

## Phase A: no GPU, do first (about one week)

### A1. Fix the text (1 day)
Found while reading `paper_full.md`:
- §5.1 says "Across **twenty** blocks", but the Abstract, §1 and §3.4 say **19**.
- §3.1 says "We use **two** open-weight instruction-tuned models", which is now outdated (six models). Either say "the main blocks use two models; §3.9 adds four sizes and a hosted model", or rewrite the paragraph.
- §1 says "**five** defences". I count the filter, labels, documents private and expiry (4). Check what the fifth is, or correct the number.
- §4.5 says 59–77% of agent effect reaches the team (3 model–task pairs), while §5.4 says 59–90% (6 pairs, including Qwen-14B's 0.90). Both are right; state which set each refers to.
- Still open: `[ADD DATE]` ×5 in §6 (take the dates from the R-docs), `[VERIFY]` ×3 (MemSecBench sixth author, the Lin survey entry, inverse scaling), the "Use of AI tools" statement, and the repository link.
- **Inverse-scaling citation (resolves the [VERIFY] in §2 and §5.3).** Verified candidates:
  - McKenzie et al., *Inverse Scaling: When Bigger Isn't Better* (TMLR 2023): the Inverse Scaling Prize, 11 datasets, including a prompt-injection task.
  - Sun & Miceli-Barone, *Scaling Behavior of Machine Translation with LLMs under Prompt Injection Attacks* (SCALE-LLM workshop 2024, arXiv:2403.09832). Larger models can become more susceptible under some conditions.
  - arXiv:2602.16752, *The Vulnerability of LLM Rankers to Prompt Injection Attacks*: larger models tend to show higher ASR, but not uniformly across families. This supports your "within one family" caution.
  - Read each one before citing it, and describe it with the paper's own scope (single-turn settings).
- **Add to Related Work:** AgentDojo (Debenedetti et al., NeurIPS 2024 Datasets & Benchmarks, arXiv:2406.13352), which has 97 tool-using tasks and 629 security cases and evaluates the same ProtectAI detector you used. Also InjecAgent (Zhan et al., 2024), which AgentDojo cites as a prompt-injection benchmark. These are the standard agent prompt-injection benchmarks. State that they are single-agent, so your work complements them. Verify the InjecAgent venue before citing.

### A2. Number-provenance check (half a day): `tools/check_numbers.py` (delivered, tested)
- Your rule 1 says every number comes from a script. This makes it checkable. The linter extracts the 996 numbers in the paper and looks for each one, on the same scale or as a percentage, in `results_reports/`.
- Anything unmatched either gets a source line in `docs/number_sources.md` (for derived numbers like "85% reduction" or the calibration table) or is a typo to fix.
- Run: `.venv-repro/bin/python tools/check_numbers.py docs/paper/paper_full.md results_reports --allow docs/number_sources.md`
- First run, 3 Dec 2026: 1,005 numbers, 993 traced, 12 explained in `docs/number_sources.md` (3 literature, 1 design arithmetic, 2 calibration logs, 4 inventory sums, 2 version/hash strings). With the allow-list: 0 unmatched. Rerun after every edit.
- Goal: 0 unmatched before submission. Mention this in §3.8; reviewers rarely see this level of rigour.

### A3. R69 analyses (1–2 days): delivered and tested on fake data, **not yet run on real data**
1. Approve `docs/prespec/R69_exposure_obedience_power_fdr.md` and record its SHA-256.
2. `analysis/analyze_exposure_obedience.py` tests the mechanism. It checks whether round-1 exposure × excess obedience predicts team-level harm across about 40 conditions, and adds Figure 7.
3. `analysis/analyze_power_fdr.py` turns each null into "equivalent within ±0.10" or "inconclusive (MDE = x)". It also adds a study-wide Benjamini–Hochberg line.
4. Whatever these show, including "not supported", goes into §5.1, §4.8–4.10 and §6.

### A4. Offline classifier sweep (1 day, CPU; pre-specify as R70 first)
- Limitation 7 says "one classifier". Scoring the stored notes needs no agent runs.
- Score the 20 poisoned document notes and all clean-run notes with several public injection classifiers: ProtectAI v2 (your current one), plus at least one other, such as Meta's Prompt Guard family. It is gated, so check the exact model name and licence on Hugging Face first.
- Report detection rate and false-positive rate for each classifier.
- This turns "one classifier never fired" into either "k of k classifiers missed it" or "classifier X caught it". Both strengthen the paper.

### A5. One-command reproduction plus CI (1–2 days)
- `make reproduce`: unzip raw → run every analysis in `.venv-repro` → `diff` against `results_reports/` → build figures → run the linter. It fails loudly on any difference.
- GitHub Actions: pytest (15 + 7 + 14 + 12 tests) on every push, plus the linter.
- Freeze the testbed: CI checks that `src/testbed.py` still has SHA `5d3894e5d591…`. A new testbed version for experiment W gets its own file and SHA; never edit v3.

### A6. Comparison matrix (1 day): the table that sells novelty
- One table in §2, with these columns:
  - varies persistence;
  - varies sharing under one design;
  - measures after the attacker stops;
  - reports agent and team level;
  - adaptive attacker against defences;
  - size trend with quantisation control;
  - retention as a controlled factor;
  - pre-specified;
  - tools/realistic tasks;
  - frontier/closed models.
- Rows: Lee & Tiwari, He et al., Gu et al., Ju et al., Hagag et al., Dash et al., MemSecBench, Tan & Zhang (AMIA), Al-Tawaha et al., Margalit et al., AgentDojo, and this work.
- **Fill each cell only from the paper's full text**, not from memory or abstracts. Write "partly" where it is partial.
- **Be honest about the last two columns.** Others have tools, production memory systems (Mem0, A-MEM, MemoryOS in AMIA) and larger case counts (310 cases in MemSecBench). You do not. The table is credible because it shows that.

### A7. Two new figures
- **Fig 0 (page 2):** the testbed and threat model. Four agents, the T2/T3/T4 stores, the document arriving once, and the window after the attacker stops. Reviewers decide in 2 minutes; this figure is what they look at.
- **Fig 7:** exposure × obedience across all conditions (from A3).

---

## Phase B: GPU experiments, ranked by reviewer value per GPU hour
Rules as always: a written pre-specification first, one variable, own clean runs, no extra replicates on finished blocks, fake-model dry run first.

| Order | Block | What changes | Why it matters | Runs (approx.) |
|---|---|---|---|---|
| 1 | **W: model-written memory, retrieve mode** | Agents write their own note with one extra call ("note what is worth remembering for later questions") instead of the template. Llama, T2/T3/T4, retrieve, attacked + clean. New testbed v4 file, own SHA. | Answers weaknesses 1 and 2 together. If agents write the instruction into a short, general "rule" note, it may be retrieved far more often than the long document note. If so, the harm returns without pinning; if not, pinning stays a stated condition. Either result is publishable. | 60 runs; about +45% calls per run, so plan 2 parts |
| 2 | **M2: documents private, replicated** | Qwen-14B (largest open effect: team +0.512), with documents-private T4, undefended T4, T3 and clean, all in one block. | The headline defence on a second model, with the utility cost measured in the same session (weakness 3). | 80 |
| 3 | **G2: second size family** | Gemma-2 2B / 9B / 27B (27B in 4-bit, 9B 4-bit control), pinned T4, attacked + clean. HF token needed. | Moves the size claim from one family to two (weakness 4). Confirm the exact model IDs and licence first. | 80 |
| 4 | **Q: detect and quarantine** | The memory-read alarm runs online. When it flags a note, the note is deleted. Qwen-32B (alarm in session 1 in 9/10 runs) and Llama (alarm around question 11). | Closes the open question in §4.11 and turns detection into a defence. New. | 40–60 |
| 5 | LC: LLM write-time checker (optional) | The same model judges each note before storing. | A stronger content defence than a classifier. | 40 |

**Budget:** blocks have taken 4–9 h each. Phase B is roughly 60–80 GPU hours, which is about 1 week across three accounts at 30 h each.
**Order:** W first, because it can change how the paper is framed; then M2 and G2 in parallel on two accounts.

---

## Phase C: writing for the venue
1. **Choose the venue first,** because it sets the length. Security venues and NLP venues both take this topic, and their page limits differ a lot. Check the current call for papers; I have not looked up deadlines.
2. **Main text spine:** the H2 regime result, then mechanism, defences, size, persistence, H3, detection. Move the code-word details, topology (one paragraph plus an appendix table), P, R and L to appendices.
3. Add a "Findings at a glance" box after §1, Fig 0 on page 2, and the comparison matrix in §2.
4. Abstract: 249 words is fine for most venues; check the limit.
5. **Last pass:** linter at 0 unmatched, every [VERIFY] and [ADD DATE] resolved, and an independent read by a separate reviewer agent that has not seen the drafting.

## Phase D: release
- **GitHub repository:**
  - code, tests, `kaggle_cells/`;
  - `docs/prespec/` with every R-record;
  - README with one command per block;
  - LICENSE and `CITATION.cff`;
  - `SHA256SUMS` for every raw log.
- **Zenodo:** raw JSONL logs and constants, with a DOI. Add a short data card covering what each field means, the harmless-payload statement and the licence.
- Put the DOI and repository link into §3.8 and "Data and code availability".

---

## What you have that the others don't, and what they have that you don't

**You have:**
- one design that changes only persistence or sharing;
- outcomes measured after the attacker stops;
- an exact clean twin for every call;
- the exposure × obedience split;
- a size trend with a quantisation control;
- an adaptive attacker that separates text-based from exposure-based defences;
- retention as a controlled factor;
- agent- and team-level scoring of the same runs;
- pre-specification and byte-for-byte reproduction.

**They have and you don't:**
- tool-using, realistic tasks (AgentDojo);
- production memory systems and query-only attackers (AMIA);
- hundreds of cases across harnesses and backends (MemSecBench);
- a formal taxonomy (Dash et al.);
- frontier closed models (none of yours).

Experiment W narrows the realism gap. The rest are stated limitations and future work, not things to hide.
