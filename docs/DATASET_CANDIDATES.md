# Dataset candidates — public AIRR-seq repertoires

Status: candidate shortlist for the first small dataset. No dataset
has been chosen yet and nothing has been downloaded. The choice below
is presented for the project owner's decision; the chosen dataset will
be recorded here with its exact study reference before any pipeline
code is built around it.

## Candidates

| Field | Mor et al. study via iReceptor Gateway | Nielsen et al. study via iReceptor Gateway | VDJServer studies |
| --- | --- | --- | --- |
| Study reference | Mor et al., multi-clonal SARS-CoV-2 neutralisation study, in the AIRR COVID-19 repository | Nielsen et al., B cell clonal expansion and convergent antibody responses to SARS-CoV-2, in the AIRR COVID-19 repository | Individual AIRR-seq studies curated by VDJServer (UT Southwestern), federated in the AIRR Data Commons |
| Material and place | Annotated antibody sequences from severe COVID-19 convalescent donors | Annotated sequences from the Nielsen et al. COVID-19 repertoire study | Multiple public repertoire studies from different groups |
| Data available | Source-reported 212K annotated sequences loaded for search and download through the iReceptor Gateway | Source-reported 8.9 million annotated sequences loaded for search and download through the iReceptor Gateway | Public access to MiARR-compliant studies for query and download |
| Metadata quality | Annotated sequences in the federated archive; exact fields to confirm at download step | Annotated sequences in the federated archive; exact fields to confirm at download step | MiARR-compliant metadata in the federated archive |
| Size | Source-reported 212K annotated sequences | Source-reported 8.9 million annotated sequences | Varies by study; choose one small study |
| Decision | **Proposed first dataset** — smallest of the verified routes, if Gateway access works without friction | Reserve — well documented but much larger than needed first | Reserve route — pick one small study there if Gateway access blocks the first choice |

## Access caveat

The iReceptor Gateway states that an account is required for some
repertoire downloads. Whether the Mor et al. study downloads freely
or needs an account is checked at the download step and recorded
here before any code depends on it.

## How this was verified

- iReceptor Gateway study announcements (Nielsen et al. 8.9M
  annotated sequences; Mor et al. 212K annotated sequences) and the
  AIRR Community description of the federated repositories
  (iReceptor Public Archive and VDJServer), checked 2026-12-16.
- Exact file formats, sample fields and download sizes are confirmed
  at the download step for whichever dataset is chosen; they are not
  guessed here.

## Proposed first dataset for decision

Start with the Mor et al. study through the iReceptor Gateway if it
downloads cleanly, at 212K annotated sequences. If the Gateway
account blocks it, choose one small VDJServer study instead and
record the same fields here. The exact study ID is fixed after the
owner decides on this proposal.
