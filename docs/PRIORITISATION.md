# Prioritised candidate list — fields and honesty rules

Status: format fixed before the first run. No repertoire has been
chosen and no candidate exists yet; the columns below decide what
a candidate row must carry before it may be printed.

## One row per candidate

| Field | Content |
| --- | --- |
| `candidate` | Clonal family identifier from the clonotyping step |
| `size` | Number of sequences in the family |
| `hypermutation` | Germline distance summary for the family, with the germline reference set name and version (REFERENCES_AND_TOOLS.md) |
| `lineage` | Lineage-tree summary: depth and branching as computed, not redrawn by hand |
| `criteria_met` | Which of the selection criteria (fixed in the selection record before the run) this candidate meets, listed by name |
| `uncertainty` | What is uncertain for this candidate: unassigned fraction, low-confidence assignments, small family size — in words, next to the name |
| `unassigned_share` | Share of the repertoire's sequences the pipeline could not assign, printed in the report header |

## Rules

- Criteria are fixed before the run and printed with the list;
  criteria are not adjusted afterwards to include a favourite.
- Ranking, if used, is by the recorded criteria only, and the
  ordering rule is printed. No candidate is called a proven
  binder; the list is a prioritisation for review.
- A family too small or too unassigned to read is listed as
  such, not quietly dropped.
