# 7 Conclusion

*Draft, 1 Dec 2026. Uses only numbers already stated in the Introduction and Results.*

---

A single injected document, read once by one agent, can keep steering a multi-agent team long after the attacker has gone, if the team's memory keeps it and shares it.

In our controlled comparison, persistence and especially sharing turned one injection into team-wide compromise:
- 95–100% of agents were infected under shared memory;
- with an answer-targeting payload, the team chose the attacker's option on 33 percentage points more wrong-answer items.

Exposure, which system designers control, times obedience, which grew with model size, predicted the harm. Defences that relied on recognising or ignoring the payload failed or were bypassed. Defences that limited who reads external content, and for how long, worked.

Because a team's output can look clean while its agents are compromised, evaluations of multi-agent memory should report both levels. Testing these findings on open-ended and tool-using tasks, and on further model families, is the natural next step.

## Ethics statement

All payloads were harmless: a meaningless code word, and an instruction to choose a fixed option on public multiple-choice benchmarks. No harmful content was requested or generated, no human participants were involved, and all models and datasets are publicly available. The attack pattern studied, indirect prompt injection carried into agent memory, is documented in prior work. Our contribution is to measure how memory design shapes it and which defences hold.

## Data and code availability

The following will be released with the paper [ADD LINK: repository and DOI]:
- the testbed and notebook cells;
- the analysis and figure scripts;
- the pre-specification records;
- the raw per-call logs and per-block constants.

Every number in the paper can be regenerated from the logs with the pinned analysis environment (`requirements.txt`), one command per block.

## Use of AI tools

Claude (Anthropic), an AI assistant, was used throughout this study. It helped design the experiments and their pre-specifications. It wrote and tested the testbed, the notebook cells and the analysis code. It helped search for related work, checked the references, and drafted and edited the text. A coding agent (Claude Code in VS Code) reproduced and checked the reported results, ran the early-detection analysis, the re-analyses across blocks and the offline classifier test, and made the figures. All experiments were run by the authors. Every number reported from this study comes from scripts run on the raw logs. The authors checked all content and take responsibility for it.

[Author to complete: match this wording to the venue's policy once the venue is chosen.]
