# One command regenerates every table, figure and the check sheet from data/canonical/.
PY ?= .venv/bin/python

.PHONY: all read ranges figures render test venv clean paper paper-source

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

# Paper-format PDF of the post. `make paper-source POST_NOTE=...` copies the "## Post" section of the
# post's markdown source to paper/post.md (only when the text changes; the captions are the "*Figure n.*"
# paragraphs in it);
# `make paper` builds from that copy, the figures exported from the published page in paper/figures/ (with
# their manifest) and the references in paper/references.md, then prints with headless Chromium and reads
# the text back out of the PDF to check it against paper/post.md.
# `make paper AUTHORS_COPY=1` builds the copy for the paper's authors, with one extra line under the date,
# as <stem>-authors.pdf.
POST_NOTE ?=
PAPER_PY ?= python3.11
# playwright's cached headless shell on a Mac, the newest build present; pass CHROMIUM=... for any other binary
CHROMIUM ?= $(lastword $(sort $(wildcard $(HOME)/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac-arm64/chrome-headless-shell)))
PAPER_STEM ?= paper/kolasinski-2026-leaderboard-neighbors
AUTHORS_COPY ?=
PAPER_PDF ?= $(PAPER_STEM)$(if $(filter 1,$(AUTHORS_COPY)),-authors).pdf

paper-source:
	@test -n "$(POST_NOTE)" || { echo "make paper-source needs POST_NOTE=<the post's markdown source>"; exit 2; }
	$(PY) -m lbread.paper source --note "$(POST_NOTE)"

paper:
	$(PY) -m lbread.paper html $(if $(filter 1,$(AUTHORS_COPY)),--authors-copy)
	$(PAPER_PY) scripts/print_paper.py --chromium "$(CHROMIUM)" paper/build/paper.html $(PAPER_PDF)
	$(PAPER_PY) scripts/check_paper_text.py paper/post.md $(PAPER_PDF)

clean:
	rm -rf store results figures CHECK.md
