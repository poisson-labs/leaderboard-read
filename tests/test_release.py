"""The release names its third-party terms, makes no archive claim, and its text is plain.

The study is published as the page, this repository and the pre-registration: no file a reader sees
cites a DOI, points at an archive or says one is pending, and the repository carries no paper build or
citation file. NOTICE holds the upstream terms and DATA.md points to it. The text files also carry no
notes-only wording (the frozen pre-registration excerpt is kept byte for byte and is not scanned).
"""

from __future__ import annotations

import re

import lbread
from lbread import ROOT

TEXT_FILES = (
    [ROOT / ".gitignore", ROOT / "README.md", ROOT / "Makefile", ROOT / "NOTICE", ROOT / "pyproject.toml",
     ROOT / "CHECK.md", ROOT / "DATA.md", ROOT / "DEVIATIONS.md", ROOT / "requirements.txt",
     ROOT / "results" / "RESULTS.md", ROOT / "results" / "prove_gaps.md", ROOT / "reports" / "reconciliation.md",
     ROOT / "prereg" / "README.md", ROOT / "prereg" / "check_excerpt.py", ROOT / "data" / "canonical" / "README.md"]
    + sorted((ROOT / "lbread").glob("*.py")) + sorted((ROOT / "scripts").glob("*.py"))
    + sorted(p for p in (ROOT / "tests").glob("*.py") if p.name != "test_release.py")  # this file names the patterns
)

DOI_OR_ARCHIVE = re.compile(r"\bdoi\b|doi\.org|zenodo|10\.5281/|archived (at|with|under|together)|the archive\b", re.I)
PENDING = re.compile(r"NNNNNNN|to be filled", re.I)
NOTES_ONLY = re.compile(r"\bvault\b|\bsessions?\b|\bdispatch|Taylor's|Decisions note|\bevidence[ -]?0\d|\bbrief\b|\bprompt\b"
                        r"|\brul(ing|ings|ed)\b|yes/no", re.I)


def test_every_scanned_file_exists():
    missing = [str(p.relative_to(ROOT)) for p in TEXT_FILES if not p.exists()]
    assert not missing, missing


def test_no_doi_or_archive_claim_anywhere():
    hits = []
    for p in TEXT_FILES:
        for i, line in enumerate(p.read_text().splitlines(), 1):
            if DOI_OR_ARCHIVE.search(line) or PENDING.search(line):
                hits.append(f"{p.relative_to(ROOT)}:{i}: {line.strip()[:80]}")
    assert not hits, "\n".join(hits)


def test_package_and_makefile_name_no_doi():
    assert not hasattr(lbread, "DOI")
    assert not re.search(r"^DOI\s*\?=", (ROOT / "Makefile").read_text(), re.M)


def test_no_archive_paper_or_citation_files():
    for name in ("zenodo/README.md", "zenodo/metadata.json", "zenodo/build.sh", "CITATION.cff", "paper",
                 "lbread/paper.py", "scripts/print_paper.py", "scripts/check_paper_text.py"):
        assert not (ROOT / name).exists(), name


def test_notice_names_the_upstream_terms_and_data_md_points_to_it():
    notice = (ROOT / "NOTICE").read_text()
    for needle in ("hardy-education/scaffold_eval", "e7ec46439b68badb3f87e55230bcf128c76a992a",
                   "poisson-labs/prove", "79d7469b3454a00f1c2382e57aac4fb962810a9b", "EEE_datastore",
                   "razam2/hal-response-matrix", "hal-harness", "harbor-index", "arXiv:2610.00651"):
        assert needle in notice, needle
    for line in (ROOT / "requirements.txt").read_text().splitlines():
        if line and not line.startswith("#"):
            name, version = line.split("==")
            assert f"{name} {version}" in notice, line
    assert "[NOTICE](NOTICE)" in (ROOT / "DATA.md").read_text()


def test_no_notes_only_wording():
    hits = []
    for p in TEXT_FILES:
        for i, line in enumerate(p.read_text().splitlines(), 1):
            if NOTES_ONLY.search(line):
                hits.append(f"{p.relative_to(ROOT)}:{i}: {line.strip()[:80]}")
    assert not hits, "\n".join(hits)
