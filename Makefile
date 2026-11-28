# One command regenerates every table, figure and the check sheet from data/canonical/.
PY ?= .venv/bin/python

.PHONY: all read ranges figures render test venv clean

all: read ranges figures render

read:
	$(PY) -W ignore::FutureWarning -m lbread.run_all

figures:
	$(PY) -m lbread.figures
	$(PY) -m lbread.rank_range_figures

# Exploratory rank ranges (2026-10-20): re-displays results/*/q1_pairs.csv; run after `read`, before `figures` and `render`.
ranges:
	$(PY) -m lbread.rank_ranges

render:
	$(PY) -m lbread.render

test:
	$(PY) -m pytest -q tests

# Python 3.11 venv: the package versions the results were built with (requirements.txt), and Prove installed
# unmodified from its public repository at 79d7469, its copy of the commit the pre-registration names (98dc6af in
# the repository's earlier history; same package bytes). PROVE=file:///path/to/a/checkout
# installs it from a local checkout of that commit instead; `make all` refuses any other commit.
PYTHON ?= python3.11
PROVE ?= git+https://github.com/poisson-labs/prove.git@79d7469b3454a00f1c2382e57aac4fb962810a9b
venv:
	$(PYTHON) -m venv .venv
	.venv/bin/pip install --quiet -r requirements.txt "proofload @ $(PROVE)"

clean:
	rm -rf store results figures CHECK.md
