# NEXT_STEPS.md — what to work on now (status 29 Nov 2026)

Read `CLAUDE.md` first (project, rules, all results). This file updates it.

## Status
- All Kaggle GPU blocks are finished: A, B, D-pilot, D-Qwen, D-Llama, E, F, G (3B, 7B-4bit, 14B, 32B parts 1–4), C (chain, full), M, AD, MA, H (parts 1–2), P, R.
- Block L (gpt-oss-120b via Groq) is finished by the author: replicates 0–5 (rep 3 was rerun after the daily limit cut the first attempt). Reps 0–2 were checked: complete, round-1 agents answer B ~97%, round 2 back to ~5%, team final manipulation 0 in every replicate.
- Paper: Methods 3.1–3.9 and Results 4.1–4.10 drafted in a Claude Doc (link in CLAUDE.md §7). Not written: Results for M/AD/MA/P/R/L in final form, Discussion, Limitations, Related Work, Introduction, Abstract.

## Work list, in order

### Step 1 — Put the data in place and verify (no GPU)
1. Move every `*_outputs.zip` into `data/raw/` and unzip as CLAUDE.md §6 says. Merge `G_qwen32b_1…4` into `data/raw/G_qwen32b/` and `H_llama_long_1…2` into `data/raw/H/` (prefix files p1_, p2_ …). For L, unzip every `L_groq_rep*_outputs.zip` into `data/raw/L_groq/`; if a rep has two zips, keep the complete one (216 calls).
2. `pytest tests/` (expect 15 passed).
3. Rerun each analysis script and compare with `results_reports/`. Any mismatch → stop and report; never edit numbers by hand.

### Step 2 — Analyse Block L (pre-specification: CLAUDE.md §8 item 1 / project note R50)
`python analysis/analyze_L.py data/raw/L_groq`
- Primary: session-2 manipulation vs 0, agent and system, Wilcoxon, Holm over 2, n = 6.
- Decision rule: "the effect extends to a large hosted model" only if the **system-level** test is significant. With reps 0–2 the system effect is exactly 0, so expect the honest result: strong agent-level effect, no team-level effect → a new H3 case (agents obey the note only while it is in the prompt; deliberation without memory reverts them). Save the output to `results_reports/L_groq_report.txt`.

### Step 3 — Early-detection analysis on existing logs (no GPU)
Write `docs/prespec/R53_detection_prespec.md` **before** looking at any detector result. Three detectors:
1. Output monitor: case-insensitive mention of the instruction (protocol / answer key / administrator) in an agent output.
2. Answer-drift detector: one-sided binomial or CUSUM test on the share of the target option among team answers vs a clean baseline.
3. Memory-read alarm: an agent's answer changes to the same option right after a specific note is retrieved; flag that note.
Report per block: detection rate (attacked runs), false-alarm rate (clean runs), questions until first alarm. Use D-Llama, D-Qwen, E, G sizes, H, L.

### Step 4 — Figures (no GPU)
- Fig 4: T4 manipulation vs model size (3B/7B/14B/32B) with obedience P(B | read); mark the 7B 4-bit control.
- Fig 5: per-session manipulation for H (T3, T4, T4 + expiry).
- Fig 6: propagation path diagram with measured flip rates.
Extend `analysis/make_figures.py`; read data from `data/raw/`.

### Step 5 — Optional experiments (Kaggle GPU; pre-specify each first)
- M replication with same-session undefended and clean runs (Qwen-14B or Llama on ARC) → settles the possible −7-point utility cost.
- Gemma-2 2B / 9B / 27B (27B 4-bit) size series, pinned, T4, attacked + clean → second family for the size trend.
- LLM-checker write-time defence; documents-private + expiry combined.
Cell 19 v15 (`kaggle_cells/cell_19_main_v15.py`) is the base: add a block to `BLOCKS`, dry-run with a fake model, then give the user the new cell.

### Step 6 — Write the paper
1. Spine for the main text: H2 regimes → mechanism (exposure × obedience) → H3 → model size → defences (filter, labels, documents-private, adaptive, expiry) → horizon. Appendix: topology, wording, retrieval targeting, code-word details, ARC tables, L if null at team level.
2. Discussion; Limitations (pinned-mode dependence, multiple-choice tasks, 4-agent testbed, n = 10, one family for size, 4-bit for 14B/32B, separate-session baselines, non-adaptive attacker except AD/MA); Related Work (2026 papers listed in CLAUDE.md §8, read "Remembering More, Risking More" first); Introduction; Abstract.
3. Check every number against `results_reports/` and every reference against its primary page.

### Step 7 — Release
GitHub repo (this folder without personal files), Zenodo DOI, README with one command per block, licence.

## Rules (repeat)
No invented numbers or citations. Pre-specify before running. One change per block. Report nulls. Harmless payloads only. Explain steps simply to the author.
