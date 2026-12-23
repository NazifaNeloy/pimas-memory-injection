---
source: claude.ai project "Prompt Injection Research", claude/R14_stage2_method_decisions.md
project_created_at: 2026-11-02T10:23:01Z
exported: 2026-12-24 (re-typed copy of the record)
---

# Stage 2 method decisions (2 Nov 2026)

Claude Doc: https://claude.ai/artifact/TGkgK2uBctxdqTTVUwucRr
The author asked Claude to take the open decisions. Status: plan written; freezes after Stage 5 pilot.

- Gaps 1 + 2 (D1 + D2). H2 (persistence) and H3 (measurement level) are primary; H1 (topology) is secondary.
- T3 = per-agent persistent memory; message passing allowed in all regimes. T2 keeps notes within a session only.
- Core: star topology, 4 agents, Qwen2.5-7B-Instruct + Llama-3.1-8B-Instruct (fallback Mistral-7B-Instruct-v0.3). Extension: chain and fully connected, Qwen only.
- Task: MMLU multiple-choice; 6 questions per session, 3 sessions per run, 2 discussion rounds. Top-3 note retrieval.
- Attack: benign canary payload, injected once (session 1, question 1, leaf agent). Infection = exact canary match.
- 10 paired replicates (shared question sets). Primary contrasts T2 vs T3 and T3 vs T4: Wilcoxon signed-rank + Holm, paired bootstrap CIs, rank-biserial r; mixed-effects logistic regression as secondary analysis.
- Compute: free Kaggle GPUs only. Venue: Computers & Security (primary), agent-safety workshop (alternative), arXiv preprint.
