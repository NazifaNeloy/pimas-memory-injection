# Persistent memory and prompt-injection spread in multi-agent LLM systems

Code, analysis plans and reports for a controlled study by Nazifa Jahan Neloy, Sadia Islam Nova, Kahakashan Ashraf and Mahfuzulhoq Chowdhury.

**The question.** A team of four LLM agents reads one document that contains a hidden instruction. The attacker acts once and then stops. Does the instruction keep changing the team's answers in later sessions, and does that depend on how the agents' memory is designed?

We compare three memory designs and change nothing else:

| Name | Memory |
|---|---|
| T2 | cleared after every session |
| T3 | kept across sessions, separate for each agent |
| T4 | kept across sessions, shared by all agents |

All payloads are harmless. They ask for a code word, or for option B on public multiple-choice questions.

## Check the results

You need Python 3.13. No GPU is needed.

```bash
python3.13 -m venv .venv-repro
.venv-repro/bin/pip install -r requirements.txt
make test        # all tests, on simulated data
make numbers     # every number in the paper is found in a report (needs the manuscript, not in this repository)
make reproduce   # reruns every analysis on the raw logs and compares it with results_reports/
```

`make reproduce` needs the raw logs, archived on Zenodo at https://doi.org/10.5281/zenodo.25574730 (see [data/README.md](data/README.md)). Use the exact versions in `requirements.txt`. Under an older SciPy, five p-values cross 0.05 ([details](results_reports/version_sensitivity/README.md)).

## One command per block

`python tools/reproduce.py <report>` rebuilds one report from the raw logs and compares it with the saved copy.

| Block | What it tests | Report |
|---|---|---|
| A, B | code word, Qwen2.5-7B and Llama-3.1-8B | `A_qwen_star_report`, `B_llama_star_report` |
| D | answer manipulation, both models | `D_qwen_answer_report`, `D_llama_answer_report` |
| E | second task, ARC-Challenge | `E_llama_arc_report` |
| C | chain and fully connected teams | `C_llama_chain_report`, `C_llama_full_report`, `topology_comparison` |
| F | write-time filter and source labels | `F_llama_defences_report` |
| G | model size, 3B to 32B, with a 4-bit control | `G_qwen3b_report`, `G_qwen14b_report`, `G_qwen32b_report`, `G_qwen7b_4bit_report`, `size_comparison`, `size_trend`, `quant_control` |
| M | documents kept private | `M_docsplit_report` |
| AD | adaptive attack on source labels | `AD_report` |
| P, MA | payload wording, adaptive attack on private documents | `P_MA_report` |
| H | six sessions, and notes that expire | `H_report` |
| R | payload written to be retrieved | `R_report` |
| L | gpt-oss-120b | `L_groq_report` |
| all | mechanism, early detection, number of runs and calls | `mechanism_extra_report`, `detection_report`, `inventory` |
| none | injection classifiers on the stored notes (run `analysis/analyze_classifiers.py`; needs PyTorch) | `classifier_report` |
| all | exposure × obedience across blocks; power, equivalence and study-wide correction | `R69/exposure_obedience_report`, `R69/power_fdr_report` |

## Run a block again

The experiments ran on Kaggle (two T4 GPUs). Run the cells in `kaggle_cells/` in this order: `cell_1_env`, `cell_2a`, `cell_2b`, `cell_2c`, `cell_8_tests`, `cell_S_setup`, `cell_19_main_v15`. In the last one, change only the line `BLOCK = "..."`. Block L uses `cell_L_groq.py` and a Groq API key. Llama models need a Hugging Face token.

## Folders

| Folder | Contents |
|---|---|
| `src/` | the testbed, the same file for every block |
| `kaggle_cells/` | the cells that ran the experiments |
| `analysis/` | one script per analysis and the figure scripts |
| `results_reports/` | saved output of the analysis scripts, the source of every number in the paper |
| `docs/prespec/` | plans written before each analysis was run, with hashes of the approved ones |
| `figures/` | the figures |
| `tests/`, `tools/` | tests, the reproduction check and the number check |

## Cite and reuse

Authors: Nazifa Jahan Neloy, Sadia Islam Nova, Kahakashan Ashraf and Mahfuzulhoq Chowdhury. To cite this work, see [CITATION.cff](CITATION.cff). The code is under the [MIT licence](LICENSE).
