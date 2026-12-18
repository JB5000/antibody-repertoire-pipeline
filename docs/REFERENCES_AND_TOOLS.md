# Germline references and tooling routes (verified candidates)

Status: candidates recorded for the owner's decision. No repertoire
has been chosen, nothing has been downloaded, and no tool has been
run yet. This page pins where the germline reference will come
from, because VDJ assignment is only as honest as its reference.

## Germline reference route

- **AIRR-C IG Reference Sets (proposed):** curated, version-tracked
  human immunoglobulin germline gene sets published with the AIRR
  Community and available through OGRDB (ogrdb.airr-community.org).
  They include only alleles confirmed by evidence from multiple
  high-quality sources, which is the property this pipeline needs:
  an assignment should never rest on a germline allele that may
  not exist.
- The exact set name and version are recorded in the selection
  step, before any assignment run, and printed in every output.

## Tooling routes still to fix at build time

- VDJ assignment against the reference set above; the chosen tool
  and version are recorded before the first run, not after seeing
  results.
- Clonotyping and lineage inference: the grouping rule and tree
  method are likewise fixed and written in the output (see
  FIRST_RUN.md steps 3–4).

## How this was verified

- Existence, curation rule and OGRDB availability of the AIRR-C IG
  Reference Sets from the AIRR-C reference-set publications and
  the OGRDB germline_sets pages; checked 2026-12-16. Exact set
  files and versions are re-confirmed at the selection step.
