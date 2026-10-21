#!/usr/bin/env python3
"""Check prereg/spec-excerpt.md against a full copy of the spec as it stood at the freeze commit.

Passes if the full file's sha256 equals the one in prereg/spec-full.sha256, and the excerpt is exactly
the full file's lines 1 to 250 followed by its lines 357 to the end (prereg/README.md says what lies
between). Standard library only.

    python3 -I prereg/check_excerpt.py "/path/to/2026-10-19 Leaderboard Reliability Read — Spec.md"
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEEP_HEAD, CUT_FROM, CUT_TO = 250, 251, 356  # 1-based, inclusive: lines 251 to 356 are left out


def main() -> int:
    full = Path(sys.argv[1]).read_bytes()
    expected = (HERE / "spec-full.sha256").read_text().split()[0]
    actual = hashlib.sha256(full).hexdigest()
    if actual != expected:
        print(f"full file sha256 {actual} is not the recorded {expected}")
        return 1
    lines = full.splitlines(keepends=True)
    rebuilt = b"".join(lines[:KEEP_HEAD] + lines[CUT_TO:])
    excerpt = (HERE / "spec-excerpt.md").read_bytes()
    if rebuilt != excerpt:
        print("the excerpt is not lines 1-250 and 357-end of the full file")
        return 1
    print(f"ok: full file sha256 {actual}; excerpt = lines 1-{KEEP_HEAD} and {CUT_TO + 1}-{len(lines)}, "
          f"{CUT_TO - CUT_FROM + 1} lines left out")
    return 0


if __name__ == "__main__":
    sys.exit(main())
