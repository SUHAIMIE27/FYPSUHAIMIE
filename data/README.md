# Private dataset access

The author has not established redistribution permission for the cleaned DGA
input and explicitly chose to exclude it from GitHub. This directory contains
schema metadata only. No public source URL, licence, raw-data provenance or
upstream cleaning procedure has been verified; none is invented here.

For lecturer verification, supply the exact file through an authorized private
course/institutional channel. Keep it outside the Git working tree, for example
`C:/private-fyp/DGA_clean_combined_1962.csv`, and pass that path with `--dataset`.
Provision the approved copy before the lecturer starts; access remains an author
handover requirement rather than an undocumented download step.

Required SHA-256:
`f3c573edeb4b7bff2deb09f07a9908333f2e4347b819c88db8834355d8c11ba0`.

The input has 1,962 rows, ten columns and seven classes; see SCHEMA.json. The
runner rejects a checksum mismatch. Do not substitute synthetic data or another
internet DGA dataset and claim reproduction of the manuscript. RELEVANT.csv is a
literature-screening export, not this experimental input.

Do not force-add the CSV to Git. Remove its publication exclusion only after a
separate explicit rights/permission decision. Generated runs copy the private
input into ignored run directories and must not be committed.
