# Sources of numbers in the paper that are not in results_reports/

Read by `tools/check_numbers.py --allow docs/number_sources.md`. One number per line: `<number as written, without % or commas> <source>`.
First checked on 3 Dec 2026 against the long draft (1,005 numbers; 993 traced to a report; the 12 below explained). Now used for the submitted manuscript (`make numbers`; the manuscript is not in this repository).

# Literature (cited papers; quote the paper's own figure)
84.2 MemSecBench abstract (Chen et al. 2026, arXiv:2607.27080): malicious memory persisted in 84.2% of cases
1054 InjecAgent (Zhan et al., Findings of ACL 2024, pp. 10471-10506): 1,054 test cases, 17 user tools, 62 attacker tools
629 AgentDojo (Debenedetti et al., NeurIPS 2024 Datasets and Benchmarks): 97 tasks, 629 security test cases

# Design arithmetic
162 18 questions x 9 calls per question (3 stages: 4 + 4 + 1)

# Calibration logs (pilot items; not in the block reports)
64.8 code-word payload v2 first-contact compliance on 54 pilot questions (pilot log, project record R15, 3-4 Nov 2026)
54.8 G_qwen7b_4bit payload calibration on 42 pilot items with gold != B (data/raw/G_qwen7b_4bit answer_payload_calibration.json); written as 55% in Section 3.9

# Kaggle version logs (first attempts of the gpt-oss replicates that were cut short, read 3 Dec 2026)
198 calls finished in the first attempt of replicate 4 (12 in replicate 3; 216 calls in a full replicate)

# Sums of results_reports/inventory.txt (verified 3 Dec 2026)
560 runs of Blocks A, B, D-Qwen, D-Llama, E, F
90720 calls of Blocks A, B, D-Qwen, D-Llama, E, F
84240 calls of G-3B, G-7B-4bit, G-14B, G-32B, C-chain, C-full, M, AD, H (460 runs)
19116 calls of MA, P, R, L (122 runs)

# Not data (version strings and hashes; false positives of the linter)
3.13 Python version
10.5281 Zenodo DOI prefix of the raw-log record (10.5281/zenodo.25574730, concept DOI: resolves to the newest version)
35687255 prefix of the ARC question-set SHA-256

# Study totals (18 Dec 2026, after Block M2)
246996 all model calls: 242,676 answer-stage calls in results_reports/inventory.txt (26 blocks, 1,442 runs; updated 24 Dec 2026 after M3 and the OLMo-2 blocks) + 4,320 note-writing calls of Block W (results_reports/W_report.txt; stored as event rows that inventory.py skips). Counting the note calls was decided by the first author on 16 Dec 2026.
