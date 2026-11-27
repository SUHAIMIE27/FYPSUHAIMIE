# Final submitted journal: source and validation

The author confirmed that writing/FYP_Journal_Final_Submission.pdf was reviewed
and submitted to the lecturer. Its SHA-256 is
29c80d0265f4aec50f44739791a39fbf74b73648fec5cabbfff1dcfc79fd3b72.
paper/main.pdf contains identical bytes. Publication does not rebuild or edit
either PDF, its LaTeX sources, its bibliography or any scientific findings.

## Source build

From the repository root, with Python 3 and an installed TeX distribution providing
pdfLaTeX, BibTeX, latexmk and the required packages/fonts, run:

    python paper/build_final_submission.py --label new_document_build

Use a new label. latexmk requires Perl; on Windows the helper can use an existing
Git for Windows usr/bin. It installs nothing and changes no permanent settings.
This command rebuilds the document and writes paper/main.pdf and the named PDF
under writing/. Preserve the submitted PDF before any future rebuild. Build
timestamps/IDs and TeX versions can change PDF bytes; the recorded checksum
identifies the submitted artifact, not all future recompilations. No research
pipeline or thesis build is run by this helper.

## Published validation records

final_validation/validation_2 records the fresh 31 automated checks and eight-page
visual review against the exact submitted PDF. Final build metadata is copied
byte-for-byte to final_validation/final_build.json. The prior validation report
documents the state at validation time; its no-commit/no-push statements describe
that earlier stage. The author subsequently authorized this final publication.

LaTeX sources and all required styles, tables and the aggregate confusion figure
are provided directly. The optional local ZIP, raw compiler scratch files,
superseded drafts, HTML bounding-box dump, and rendered page PNGs are excluded
from Git. Their local inspection records/hashes remain historical evidence;
they were not relabeled or regenerated for publication. Local backup/audit paths
refer to intentionally private files outside the published source package.

The original validation manifest hashes raw build-input bytes. Git can normalize
text line endings. publication_manifest.json additionally records the committed
source bytes and verifies source-text identity using only CRLF-to-LF normalization;
PDF and other binary identity remains strict. Frozen validation hashes are not
replaced with checkout-dependent hashes.

The full-workspace validate_final_submission.py also needs the private protected-
file snapshot and historical/reproduced evidence. It is retained as validation
provenance, not represented as a public dataset-free retraining test. Do not
silently substitute historical selections or fabricate results to make it pass.

No raw dataset, private case SHAP PNG, environment, model cache, credential or
handover archive is published. Authorized private data access is still required
for experimental retraining. Reported MLP differences and the original SHAP
additivity/provenance/grouping/independent-machine limitations remain disclosed.
The manuscript is unchanged from the reviewed submission; venue metadata were
not invented. Earlier iteration scorecards remain historical, not final-PDF QA.
