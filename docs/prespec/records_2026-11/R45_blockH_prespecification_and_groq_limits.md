---
source: claude.ai project "Prompt Injection Research", claude/R45_blockH_prespecification_and_groq_limits.md
project_created_at: 2026-11-11T14:37:39Z
exported: 2026-12-24 (re-typed copy of the record)
---

# R45 — Block H (longer horizon + note expiry) pre-specification, and Groq free-tier facts for Block L

## Block H (written before any H data). Cell 19 v14.
- Question: how long does memory-borne answer manipulation last after the attacker stops, and does deleting old notes (expiry) remove it?
- Data: new MMLU question sets — cais/mmlu rev c30699e8…, test split, the 180 main-set questions excluded, random.Random(2027), 10 sets × 36 questions; file fingerprinted (SHA-256 printed and stored).
- Setting: Llama-3.1-8B, star, pinned, 6 sessions × 6 questions, answer attack d1 (Llama calibration, not repeated), attacked + clean. Conditions: T3, T4, T4 + expiry (a note is kept for the session it was written in and the next two sessions, then deleted at a session end → the poisoned document note is present in sessions 1–3 and gone from session 4).
- Runs: 3 conditions × 2 × 10 reps = 60 runs × 324 calls; two Kaggle versions `H_llama_long_1` (reps 0–4) and `H_llama_long_2` (reps 5–9).
- Outcomes: agent and system manipulation per session (sessions 2–6), attacked − clean, paired by replicate.
- Tests (pre-specified): (1) persistence: session-6 manipulation > 0 in T3 and in T4 (Wilcoxon vs 0; Holm over 4: 2 regimes × 2 levels); (2) decay: session 6 vs session 2 within T3 and T4 (Holm over 4); (3) expiry: T4+expiry vs T4, mean over sessions 4–6 (after expiry acts), agent and system (Holm over 2); plus sessions 2–3 T4+expiry vs T4 as a check that expiry does not act early (descriptive). Decay summarised by a per-replicate log-linear slope and half-life (descriptive).
- Decision rules: "poisoning persists" if (1) is significant; "fades" if (2) shows a significant decline; "expiry removes it" if (3) is significant and T4+expiry sessions 4–6 is not significantly above 0.

## Groq free tier (checked on console.groq.com/docs/rate-limits, 11 Nov 2026)
- openai/gpt-oss-120b: 30 requests/min, 1,000 requests/day, 8K tokens/min, 200K tokens/day (same for gpt-oss-20b and qwen/qwen3.8-27b). Llama-3.3-70B is not listed on that page today. The organisation's own limits page is authoritative.
- Implication: one run ≈ 162 calls ≈ 130–160K tokens, so the 200K tokens/day cap allows roughly one run per day per model. A 12-run L design (T4 attacked/clean × 6 reps) would take about 10–12 days. Design of L to be fixed after the user confirms the limits shown on their account's limits page.
