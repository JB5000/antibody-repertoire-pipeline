# Repertoire metadata — MiAIRR field sets to confirm at acquisition

Status: checklist fixed before any repertoire is chosen. At the
acquire step (FIRST_RUN.md step 1), the downloaded metadata is
checked against these sets; what is missing becomes a written
limitation, not an assumption.

## The six MiAIRR sets (AIRR Community standard)

The MiAIRR standard (minimal information about adaptive immune
receptor repertoires, ~60 metadata fields) organises reporting
into six sets. For this pipeline, acquisition confirms:

1. **Study, subject, diagnosis and intervention** — study
   identity, subject identifiers, diagnosis/intervention fields
   as provided by the source.
2. **Sample collection** — tissue/material and collection fields
   per sample.
3. **Sample processing and sequencing** — library and sequencing
   fields per run.
4. **Raw sequencing data** — file accessions/routes as published.
5. **Data processing** — processing applied before publication,
   as documented by the source; anything undocumented is
   recorded as unknown.
6. **Processed sequences with basic analysis results** —
   rearrangement annotations as provided, if any; this pipeline
   recomputes assignments itself (REFERENCES_AND_TOOLS.md) and
   never trusts provided annotations blindly.

## Rule at acquisition

The selection record lists, per set, what the source actually
provides. A set that is absent or partial is carried into the
report's limitations (PRIORITISATION.md uncertainty fields),
not invented from the sequence files.
