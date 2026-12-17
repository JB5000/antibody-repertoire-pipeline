# First run plan (once the owner decides the repertoire)

Status: plan only. No repertoire is chosen and nothing has been
downloaded yet. This page fixes the steps of the first end-to-end
run so the result is decided step by step.

## Steps

| Step | Input | Output | Check before moving on |
| --- | --- | --- | --- |
| 1. Acquire | Chosen small public AIRR-seq repertoire | Rearranged sequences + sample metadata under `data/raw/` (never committed), with the source record copied in | Fields needed below are present in the metadata as downloaded, not assumed |
| 2. VDJ assignment | Sequences from step 1 | V/J/D assignments against the germline reference set | Unassigned sequences are counted and reported, never silently dropped |
| 3. Clonotyping | Assigned sequences | Clonal families | Family rule (genes + junction similarity) written in the output, same for every sample |
| 4. Hypermutation and lineages | Clonal families | Germline distance per sequence; lineage trees within families | Distances computed from the same germline reference for all families |
| 5. Prioritised list | Steps 2–4 | Candidate list with selection criteria and uncertainty per candidate | No candidate is presented as a proven binder; uncertainty is printed next to every name |

## Rules for the first run

- One command reruns the chain; tables and figures come from code.
- Small first: one repertoire end to end before any comparison.
- Anything the metadata cannot support is written as a limitation
  in the report, in the same place where the claim would have been.
