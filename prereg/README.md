# The pre-registration

`spec-excerpt.md` is the study's pre-registration as it stood when it was frozen: the spec file, kept in a private
repository, at signed commit `99ecf0b0ce85d54998cefb08560d793a4fc150e5` (2026-10-19 17:10 −04:00), made before any outcome was
loaded into an analysis. It is an excerpt, not an edit. Its lines are the full file's lines 1 to 250 and 357 to
370, byte for byte, with nothing reworded, reflowed or corrected.

| File | What it is |
|---|---|
| `spec-excerpt.md` | The kept lines: front matter, introduction, §1 to §5 (ground truth, the paper's claims, the three questions, the critic pass, the pre-registration and its verdict rules), and the Log with every dated pre-data addendum |
| `spec-full.sha256` | The sha256 of the full 370-line file at the freeze commit (`deba1ebe…`; git blob `e0a5f120`) |
| `check_excerpt.py` | Checks a copy of the full file against that sha256 and checks that the excerpt is exactly its lines 1 to 250 and 357 to the end |

## The addenda are the rules that ran

The Log at the bottom holds the dated pre-data addenda. They were made after the data was fetched and reconciled
against the paper, and before any test statistic was computed. Where an addendum and the body differ, the
addendum is what ran:

- the data source: both matrices from scaffold_eval at `e7ec464`, replacing §5.1's upstream-source wording (S1-5);
- replicated cells: the earliest run, with the latest run as a sensitivity (S1-1);
- the same-agent rerun baseline and rule (c) for compensating churn (S1-1);
- the 54 model levels kept unmerged, alias groups merged as a sensitivity (S1-2);
- Harbor Index as one pooled 82-task panel (S1-3);
- the alphabetical tie-break (S1-4);
- AssistantBench kept on the paper's binary outcomes (S1-6);
- the three-tier rule for Q3b (R5), and the Q1 and Q2 reporting rules (R3, R4).

Everything decided after outcome data was loaded is in `../DEVIATIONS.md`, dated, with its effect on the verdicts.

## What was left out, and why

Lines 251 to 356, three sections:

- **§6, post outlines and the outreach draft.** Outlines for social posts and a draft note to the paper's
  authors. They are drafts of communications, not part of the design, and the note is correspondence.
- **§7, open design questions.** The six questions R1 to R6 as they stood before they were settled. The answers
  that set a rule are the dated addenda in the Log (R3, R4, R5). R1, on where to take the data from, was superseded
  by S1-5 once the authors' repository turned out to be public. R2 kept both datasets, HAL in the main tables and
  Harbor Index as the corroboration table, as §5.1 describes. R6 concerned when to write to the authors.
- **Related.** Links to internal notes, which are not public.

Nothing else was removed. The kept text still carries what it said at the time: links in `[[double brackets]]`
to internal notes that are not public, the local path of a Prove checkout, Prove's commit as `98dc6af` (its id in
Prove's repository at the time; the public repository replays that history and its copy is `79d7469`, which the
analysis pins, with the package byte for byte the same), `OWED` (the list of what Prove
could not do yet, named in §5.4), and a front-matter status line written before the open questions were settled.

## How to check it

The full file is kept privately. With a copy of it, either of these confirms it is the frozen file and
that the excerpt was cut from it unchanged:

```bash
python3 -I prereg/check_excerpt.py "/path/to/2026-10-19 Leaderboard Reliability Read — Spec.md"
```

```bash
shasum -a 256 "/path/to/2026-10-19 Leaderboard Reliability Read — Spec.md"
```
