# Dataset selection protocol

Status: no dataset has been chosen yet. This document fixes how the
first small public AIRR-seq dataset will be chosen, so the choice is
auditable before any pipeline code is written around it.

## Selection criteria

A candidate dataset only enters the first version when all of these
hold:

- Public antibody repertoire sequencing data (AIRR-seq) with a stable
  public reference (accession or DOI) that can be cited.
- Rearranged sequences downloadable without a private request, with
  enough annotation for VDJ assignment and clonotyping.
- Usable sample metadata: donor or cohort label, tissue or sort
  context when available, and library strategy.
- Small enough to run end to end first: one dataset, not a census.

## Record for each candidate

For every candidate considered, record here before choosing:

| Field | What to write |
| --- | --- |
| Dataset reference | Accession or DOI, with link |
| Cohort and tissue | Donor or cohort label and sample context |
| Data available | Rearranged sequences, format, and download route |
| Metadata quality | Which annotation fields are present or missing |
| Size | Number of sequences and approximate download size |
| Decision | First-choice, reserve, or out, with the reason |

## Next step after this protocol

Fill one row per candidate from the actual public records, choose the
first dataset, and only then build the minimal end-to-end pipeline
(VDJ and clonotypes first) around it.
