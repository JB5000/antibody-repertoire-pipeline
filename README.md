# Antibody Repertoire Pipeline

**Status: design stage.** No AIRR-seq dataset has been chosen yet and
no pipeline code exists in this repository yet. Verified public
candidate routes are listed in `docs/DATASET_CANDIDATES.md`, pending
the project owner's decision. This file records the
question and the selection criteria the first version will follow, and
it will be replaced by the full plain-language README (question, data,
command, results, limitations) once the first version runs end to end
on the chosen data.

Design documents prepared so far: `docs/DATASET_CANDIDATES.md`,
`docs/DATASET_SELECTION.md`, `docs/DESIGN_NOTE.md`, `docs/FIRST_RUN.md`,
`docs/REFERENCES_AND_TOOLS.md`, `docs/METADATA_FIELDS.md` and
`docs/PRIORITISATION.md`, plus the tested input checkers in
`scripts/` (`check_metadata.py`, `summarize_metadata.py`). No data
has been downloaded and no pipeline has run yet.

Scripts prepared so far (all tested, none run on real data yet):
`scripts/check_metadata.py`, `scripts/summarize_metadata.py`,
`scripts/check_candidate_list.py`, `scripts/summarize_candidates.py`,
`scripts/check_rearrangements.py`, `scripts/summarize_rearrangements.py`
and `scripts/freeze_block.py`.

## Question

From a small public AIRR-seq repertoire, can VDJ assignment,
clonotyping, hypermutation and lineage inference be run in one
reproducible command, ending in a prioritised candidate list whose
criteria and uncertainty a non-specialist can read?

## How the dataset will be chosen

- A small public AIRR-seq dataset with rearranged antibody
  sequences, usable metadata, and a stable public reference
  (accession or DOI) that can be cited.
- Small enough to run end to end first; the chosen dataset, with its
  source references, is documented in this repository before pipeline
  code is built around it.

## Planned approach

- One command from input repertoire to prioritised list, with
  containers and green tests before anything is presented as a result.
- VDJ assignment, clonotypes, hypermutation and lineages.
- A prioritised candidate list with the criteria and the uncertainty
  written next to each candidate.

## Limitations

- No dataset has been selected and no analysis has been run yet.
  Nothing in this repository is a result.
