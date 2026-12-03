# 2 Related Work

*Draft, 1 Dec 2026. Papers already in the draft's reference list were checked on their primary pages in the Stage 1 review (2 Nov 2026), according to the draft. The six 2026 papers marked ✔ were opened on their arXiv or ACL Anthology pages on 1 Dec 2026, and only their abstract pages were read. The five papers on benchmarks and model scale were added on 3 Dec 2026 after reading the cited parts of each full paper (see the table at the end).*

---

Our study sits where three lines of work meet: prompt injection that spreads between agents, poisoning of agent memory, and defences and governance for memory that persists. We also draw on work about how attack success is measured.

**Prompt injection that spreads between agents.**
- Indirect prompt injection showed that instructions hidden in content a model processes, such as a retrieved document, can take over an LLM-integrated application (Greshake et al., 2023).
- In multi-agent systems such instructions can replicate. They spread through conversation as self-replicating prompts (Lee and Tiwari, 2024; Cohen et al., 2024) and through attacks on the communication channel between agents (He et al., 2025).
- Infection can also travel through memory:
  - through per-agent memory, at very large scale (Gu et al., 2024) or in simulated communities (Men et al., 2025);
  - through a shared store of past interactions, where manipulated knowledge spreads from a fine-tuned agent (Ju et al., 2024).
- Topology changes how far an attack spreads (Yu et al., 2025; Wang et al., 2025).
- Whether agents share memory within a single run changes multi-agent security outcomes (Hagag et al., 2026).

Each of these studies examines one memory setting, with its own models, attacks and metrics. None varies how long memory lasts while holding everything else fixed. Only Ju et al. follow agents into later use, through a stored chat history.

**Poisoned agent memory.**
- A second line attacks the memory of single agents. Memory or knowledge-base entries can be poisoned so that a trigger later retrieves them (Chen et al., 2024). An attacker can also write malicious records using only ordinary queries (Dong et al., 2025).
- AMIA makes such query-only injection more query-efficient and stealthier. It scales from question-answering agents to multi-agent shared memory, to production memory architectures (Mem0, A-MEM, MemoryOS) and to clinical, code and shopping agents, and evaluates defences across these settings (Tan and Zhang, 2026). ✔
- Dash et al. (2026) systematise memory poisoning. They describe four memory write channels, nine structural vulnerabilities and six attack classes, and introduce a benchmark, MPBench. They find that agents which write and retrieve memory more aggressively are more exploitable, and that existing prompt-injection defences do not cover memory poisoning. ✔
- MemSecBench follows poisoned memory through a Write–Execute–Forget lifecycle in 310 cases from 48 contexts, across agent harnesses, memory backends and LLMs. It reports that malicious memory persisted in 84.2% of cases, and measures selective repair after poisoning (Chen et al., 2026). ✔

These studies establish that poisoned entries persist and act later. Our attacker never writes to memory: the system itself carries the payload from a document into memory. We compare memory regimes under one fixed design.

**Memory over time.**
- Al-Tawaha et al. (2026) study how the safety of a single memory-equipped agent changes as memory accumulates over many unrelated tasks, with no attacker. ✔
  - Violation rates rose with exposure length across eight memory architectures, compared with a no-memory baseline.
  - The risk was detectable from the retrieval state before generation, by a high-recall monitor.
- Our horizon block asks a complementary question: one injected entry in a shared multi-agent memory, with retention as a controlled factor. The injected entry acted at constant strength for five sessions and stopped when it expired, even though conclusions written under its influence remained.
- Our memory-read alarm shares their observation that retrieval logs reveal memory-borne risk. We do not claim that idea as new. We add a test of whether such an alarm names the poisoned entry in time.

**Defences and governance for agent memory.**
- Delimiting untrusted input with provenance markers (Hines et al., 2024) and screening content with injection classifiers (ProtectAI, 2024) are common first defences.
- Proposals for memory security add data management and access control for multi-agent systems (Mao et al., 2025) and enforcement against memory-link poisoning (Xiong et al., 2026).
- Governed Shared Memory formalises failure modes of memory shared by a fleet of agents, including unauthorised leakage, stale propagation and provenance collapse. It implements scoped retrieval, temporal supersession, provenance tracking and policy-governed propagation in a production memory service (Margalit et al., 2026). ✔
- A survey of long-term memory security organises attacks and defences around a six-phase memory lifecycle. It argues for provenance, versioning and policy-aware retention (Lin et al., 2026). ✔

Our defence results give controlled evidence for two of these primitives against a measured attack, including an adaptive one: scoping externally sourced content to the agent that read it, and limiting retention. They also show that text-based defences, a classifier and provenance labels, fail or are bypassed when the payload is a plain, task-framed instruction.

**Benchmarks for prompt injection in agents.** Widely used benchmarks test one tool-using agent at a time.
- InjecAgent has 1,054 test cases in which a tool returns text written by an attacker (Zhan et al., 2024).
- AgentDojo has 97 tasks and 629 security test cases in which the agent itself decides which tools to call (Debenedetti et al., 2024). It also evaluates the ProtectAI classifier that we use as a write-time filter. Applied to tool outputs, the classifier reduced attack success but lowered utility through false positives. In our setting it flagged none of the poisoned notes (Section 4.6).

Neither benchmark studies teams of agents or memory that persists across sessions. Our testbed covers these two elements with simpler tasks and no tools, so it complements them.

**How attack success is measured.**
- Safety evaluations of multi-agent systems report results at different levels or with different aggregations (Zhang et al., 2024).
- The level at which an attack success rate is computed is rarely stated, and different measures can rank attacks differently (Rahman et al., 2026).
- We test whether agent-level and team-level outcomes agree across memory regimes, and identify when they diverge: the attacker's goal, the number of agents exposed, the task, and the deliberation step.

**Model scale.** Larger models can be more susceptible to prompt injection, but not uniformly.
- The Inverse Scaling Prize includes a task in which a model must repeat or capitalise a sentence that contains an instruction. Performance first improved with scale and then worsened, as larger models began to follow the injected instruction (McKenzie et al., 2023).
- In machine translation, larger models became more susceptible in some model series and prompting setups (Sun and Miceli-Barone, 2024).
- Among LLM document rankers, larger models tended to be attacked more successfully. The rise was largely monotonic in Gemma-3 and irregular in Qwen3 (Yin et al., 2026).
- In AgentDojo, more capable agents also tended to be easier to attack (Debenedetti et al., 2024).

In these studies a single model or agent reads the injected text within one task. We examine the same question for instructions delivered through a team's memory, within one model family, with a quantisation control and a measured obedience mechanism.

**Position of this study.** Each element of our setting has precedents: persistence of poisoned memory, spread through per-agent and shared memory, and the effect of memory visibility and topology. What we add is a single-variable comparison of session-bound, per-agent persistent and shared persistent memory under one fixed design, measured after the attacker has stopped. On top of that comparison we provide:
- an exposure × obedience account with exact clean-twin counterfactuals;
- a size trend within one model family with a quantisation control;
- a comparison of defences that includes an adaptive attacker;
- a controlled retention test;
- an analysis of when agent-level and team-level measurements disagree.

---

## New reference entries (to add to the reference list)

| Entry | Checked |
|---|---|
| Al-Tawaha, A., Gu, S., Niu, P., Jia, R., Jin, M. (2026). Remembering more, risking more: Longitudinal safety risks in memory-equipped LLM agents. arXiv:2605.17830. | ✔ arXiv page, v1, 18 May 2026 (abstract only) |
| Tan, Y., Zhang, Y. (2026). Query-efficient memory injection attacks on LLM agents. *Findings of EMNLP 2026*, 27766–27797. ACL Anthology 2026.findings-emnlp.1312. | ✔ ACL Anthology page (the DOI string shown there looked malformed; use the Anthology ID) |
| Dash, P., Ge, T., Jain, A., Shah, T., Shang, Z. (2026). From untrusted input to trusted memory: A systematic study of memory poisoning attacks in LLM agents. arXiv:2606.04329. | ✔ arXiv page, v2, 18 Jun 2026 |
| Chen, X., Xie, X., Fu, W., Zhou, J., Yu, S., Xuan, Q. (2026). MemSecBench: Tracking agent memory poisoning from persistence to consequence and repair. arXiv:2607.27080. | ✔ arXiv page, v1, 29 Jul 2026; all six authors checked 3 Dec 2026 |
| Margalit, Y., Cohen-Inger, N., Avram, E., Taig, R., Margalit, O. (2026). Governed shared memory for multi-agent LLM systems. arXiv:2606.24535. | ✔ arXiv page, v1, 23 Jun 2026 |
| Lin, Z., Hao, X., Fu, R., Cui, S., Chen, K., Li, C., Li, Z., Xiong, F. (2026). A survey on long-term memory security in LLM agents: Attacks, defenses, and governance across the memory lifecycle. *EMNLP 2026*, 52221–52235. ACL Anthology 2026.emnlp-main.2296 (expanded version: arXiv:2604.16548). | ✔ arXiv page, v6, 20 Nov 2026; authors and EMNLP entry checked on the ACL Anthology, 3 Dec 2026 |
| McKenzie, I. R., Lyzhov, A., Pieler, M., et al. (2023). Inverse scaling: When bigger isn't better. *TMLR*, 10/2023. arXiv:2306.09479. | ✔ PDF, 3 Dec 2026: abstract, §3.1.4 (prompt injection, inverted-U) and §5.1–5.4 |
| Sun, Z., Miceli-Barone, A. V. (2024). Scaling behavior of machine translation with large language models under prompt injection attacks. *SCALE-LLM 2024*, 9–23. doi:10.18653/v1/2024.scalellm-1.2. | ✔ PDF, 3 Dec 2026: main text; venue on the ACL Anthology |
| Yin, Y., Wang, S., Koopman, B., Zuccon, G. (2026). The vulnerability of LLM rankers to prompt injection attacks. *SIGIR 2026*. arXiv:2602.16752. | ✔ PDF, 3 Dec 2026: abstract, introduction, §6.1.2 and the opening of §6.2.2; SIGIR 2026 is as stated on the arXiv page |
| Debenedetti, E., Zhang, J., Balunović, M., Beurer-Kellner, L., Fischer, M., Tramèr, F. (2024). AgentDojo: A dynamic environment to evaluate prompt injection attacks and defenses for LLM agents. *NeurIPS 2024 Datasets and Benchmarks Track*, 82895–82920. arXiv:2406.13352. | ✔ PDF, 3 Dec 2026: abstract, §1–2, §4.1, §4.3, Table 5; venue on the NeurIPS proceedings page |
| Zhan, Q., Liang, Z., Ying, Z., Kang, D. (2024). InjecAgent: Benchmarking indirect prompt injections in tool-integrated large language model agents. *Findings of ACL 2024*, 10471–10506. doi:10.18653/v1/2024.findings-acl.624. | ✔ PDF, 3 Dec 2026: abstract and introduction; venue on the ACL Anthology |

All other citations in this section are already in the draft's reference list.
