# One command per job. Analysis needs the exact versions in requirements.txt:
#   python3.13 -m venv .venv-repro && .venv-repro/bin/pip install -r requirements.txt
PY       ?= .venv-repro/bin/python
PAPER_PY ?= python3

.PHONY: help test numbers reproduce figures paper checksums

help:        ## list the commands
	@grep -E '^[a-z]+: .*##|^[a-z]+:  *##' $(MAKEFILE_LIST) | sed -E 's/:[^#]*## /\t/'

test:        ## all tests (fake data, no GPU, no raw logs)
	$(PY) -m pytest -q tests

numbers:     ## every number in the submitted paper must come from a report
	$(PY) tools/check_numbers.py docs/paper/springer/main.tex results_reports --allow docs/number_sources.md

reproduce:   ## rerun every analysis on data/raw and compare with results_reports/
	$(PY) tools/reproduce.py

figures:     ## rebuild all figures into out/figures
	$(PY) analysis/make_figures.py out/figures
	$(PY) analysis/make_figures_456.py out/figures
	$(PY) analysis/make_figure_overview.py out/figures

paper:       ## build the PDF (needs: pip install markdown, and Google Chrome)
	$(PAPER_PY) docs/paper/build_paper.py

checksums:   ## SHA-256 of every raw log, for the data release
	cd data/raw && find . -type f ! -name '.*' | LC_ALL=C sort | xargs shasum -a 256 > ../SHA256SUMS
