"""Consolidate completed checks without altering manuscript or evidence."""
from pathlib import Path
import hashlib
import json

QA = Path(__file__).resolve().parent
WRITING = QA.parent
read = lambda name: json.loads((QA / name).read_text(encoding='utf-8'))
checks = read('verification.json')
pdf = read('pdf_inventory.json')
nav = read('navigation_verification.json')
layout = read('chapter4_layout_preservation.json')
build = read('build_results.json')
actual_hash = hashlib.sha256((WRITING / 'out/main.pdf').read_bytes()).hexdigest()
assert actual_hash == checks['pdf_sha256'] == pdf['pdf_sha256']
assert len(build) == 4 and all(x['exit_code'] == 0 for x in build)
for key in ('protected_changes', 'duplicate_source_labels', 'undefined_source_references', 'undefined_source_citations', 'manual_numbered_headings', 'overfull_boxes', 'undefined_build_warnings', 'latex_errors', 'biber_warnings'):
    assert not checks[key], (key, checks[key])
assert not nav['navigation_mismatches'] and not nav['caption_failures']
assert len(layout['pages']) == 18 and all(x['body_pixels_identical'] for x in layout['pages'])
assert not any(x['outside_page_words'] for x in pdf['pages'])

report = f'''# Thesis completion and final quality report

Date: 5 November 2026. The approved manuscript-completion work is complete. **The thesis is not certified submission-ready:** current faculty requirements and institutional/author sign-off remain unverified.

## Final artifact

- PDF: `C:/Users/USER/IdeaProjects/FYPSUHAIMIE/writing/out/main.pdf`
- Pages: **{pdf['pdf_pages']} physical A4 pages** (12 preliminary pages and 55 Arabic-numbered pages).
- File size: {(WRITING / 'out/main.pdf').stat().st_size:,} bytes.
- SHA-256: `{actual_hash}`.
- Chapter 5: `writing/chap5.tex`, Discussion and Conclusion; physical pages 57–65, printed pages 45–53.
- Chapters 1/2/3/4 begin on physical pages 13/19/32/39; bibliography begins on physical page 66, printed page 54.

The earlier archived 60-page scientific audit describes an older PDF. At the start of this completion task the actual current PDF was a later, incomplete 59-page build. Neither was used as a required pagination target. The final file above is the verified integrated five-chapter manuscript.

## Work completed

1. Reviewed all six verified results sections, reconciled methodology, objectives, hypotheses and existing concluding-chapter templates. Chapter 1 contains no separately enumerated research-question list; none was invented.
2. Completed Chapter 5 with systematic discussion of each objective and hypothesis, scientific literature context, class-specific weaknesses, dimensionality/stability findings, SHAP interpretation, contributions, limitations, recommendations and conclusion. Descriptive comparisons, exploratory tests and possible explanations remain distinct.
3. Enabled Chapter 5 in main.tex and updated Chapter 1 organisation. Original chap6/chap7/chap2_0/APPENDICES files were retained and remain excluded.
4. Preserved the completed 32-item Chapter 2 numerical/source review. Narrowed residual unsupported adoption, prevalence and preference statements; retained supported published values and task qualifications. BibThesis.bib is unchanged. See chapter5_evidence_review.md for primary sources and finding-to-evidence mapping.
5. Replaced four short Chapter 2 longtables with ordinary tables, retaining captions, labels and all cells; this removed the ignored infinite-glue split errors and stale duplicate-label behaviour. Fixed the abbreviation-list width calculation and two trailing-space signature-box overflows. No global body typography or Chapter 4 float settings were altered.
6. Corrected declaration/abstract/acknowledgment TOC entries that pointed one page late, corrected the bibliography TOC entry that pointed to its last page, and added distinct PDF anchors. Removed an empty List of Symbols heading while retaining the populated abbreviation list.
7. Updated the AI-use declaration to disclose drafting/integration and evidence-checking assistance. Both abstracts retain their existing verified results and restricted significance statement.

## Compilation and reference verification

The final sequence was XeLaTeX → Biber → XeLaTeX → XeLaTeX. **Exit codes: 0, 0, 0, 0.** Exact commands and outputs are in build_results.json, xelatex_pass1.txt, biber.txt, xelatex_pass2.txt and xelatex_pass3.txt.

- Zero fatal/ignored TeX errors, overfull boxes, undefined citations/references, duplicate source labels or manually prefixed heading numbers.
- Zero Biber WARN/ERROR records. All {checks['active_citation_count']} active citation keys resolve and have destinations in the printed bibliography.
- {nav['navigation_entries_checked']} TOC/list navigation entries checked against PDF page destinations: zero mismatches.
- All 20 tables and six figures have captions on their declared destination pages: zero caption failures.
- Tables 2.1–2.4 and 4.1–4.16, and Figures 4.1–4.6, retain coherent numbering. Existing Chapter 4 labels remain unchanged.
- All ten listed font resources are embedded, including Tahoma and the mathematics fonts. Font details are retained in pdf_fonts.txt. Original vector-figure font resources were preserved.

## PDF inspection and preservation

All {pdf['rendered_pages']} pages were rendered at 1200px height. All 17 contact sheets were visually reviewed, including every chapter, table, figure and bibliography page; affected front/end-matter pages were reinspected after navigation correction. The final residual Chapter 2 change was checked again after rebuilding. No clipped text, missing figures, overlapping tables or visible unresolved citations were observed. Text bounding-box checks found zero words outside physical page bounds. Rendered evidence is in pages/, contact_01.jpg–contact_17.jpg, pdf_text.txt and pdf_bbox.html.

All **{checks['protected_files_checked']:,} protected baseline files are byte-for-byte unchanged**, including the experimental datasets, outputs, original scripts, figures and all **22 audited Chapter 4 LaTeX files**. No model training or result-regeneration script was run. The 18 Chapter 4 page bodies are also pixel-identical to the preserved initial PDF after excluding the bottom 120px footer band containing changed page numbers. Chapter 4 now occupies physical pages 39–56; its content and layouts are unchanged. Records: protected_baseline.json, verification.json and chapter4_layout_preservation.json.

## Unresolved institutional and author decisions

1. **Faculty requirements are not established by the repository.** No authoritative current handbook/rubric was found. The style identifies itself as pending approval and contains UTP comments alongside UMS branding. Required margins/fonts/spacing, chapter conventions, separate approval page, Malay title, appendices, final deposit format and submission process need faculty/supervisor confirmation. No university requirement was invented.
2. **Personal and institutional sign-off remains incomplete.** Confirm author/supervisor particulars and official degree wording; the displayed award phrase is hardcoded in fin-common.sty. Confirm the approved submission date/year: the template uses the build date/year. Confidentiality/access boxes, signatures and dates remain uncompleted; none was fabricated or selected automatically.
3. **Final author review remains necessary.** Review the new Discussion and Conclusion, technical Malay abstract translation and expanded AI-use declaration. This report does not substitute for author/supervisor approval of the submitted thesis.
4. **Appendix necessity remains unverified.** No appendix is compiled. chap7 contains unrelated participant/ethics placeholders; APPENDICES.tex contains unsupported methodological descriptions and an unmatched conditional. Both remain preserved and excluded. If an appendix is required, it needs a verified replacement rather than enabling these templates unchanged.

## Scientific limitations retained openly

- Original data collection, reference-label validity, cleaning history and upstream ratio conventions are incompletely traceable; equipment/source grouping is insufficient to establish transformer-level independence. These cannot be repaired by manuscript editing.
- No independent external evaluation exists. Configuration selection used the same CV results, training folds overlap, and formal between-classifier superiority/equivalence has not been established. Reported fold SDs are not confidence intervals.
- The A4 MLP original macro-F1 summary (0.725887) and later statistical rerun mean (0.723461) differ without a retained explanation. The records remain distinct; no new MLP significance claim was inferred.
- Full SHAP arrays, expected values and serialized selected RF models were not retained, and the original additivity check was disabled. Complete replay/additive reconstruction remains unavailable. Deliberately selected examples cannot establish error prevalence or calibrated confidence.
- Some earlier non-RF A1–A4 comparisons lack complete fold/sample-level records. The retained comparison is not a complete computational replay of every experiment.
- Conventional-method comparisons use different covered cohorts/taxonomies and have not undergone independent full standards-compliance validation. Their significant paired-correctness results do not diagnose unresolved cases.
- Runtime/memory, repeated-seed robustness, optimized hyperparameters and deployment performance were not established. Future-work recommendations are proposals, not completed experiments.

## Nonblocking template notices

Existing package-path notices for font/fin-fyp and font/fin-common, a tocloft starttoc compatibility notice, a changed parboxrestore notice and a fontspec maths-adjustment notice remain. Seven underfull horizontal-box diagnostics remain in front matter/lists and Chapter 2. They were inspected visually and do not produce clipping or unresolved references. They are disclosed rather than suppressed; they are not a certification of faculty formatting compliance.

## Files changed

- writing/chap5.tex — complete new chapter.
- writing/main.tex — Chapter 5 inclusion.
- writing/chap1.tex — five-chapter organisation.
- writing/chap2.tex — narrow residual claim corrections and four table-environment repairs; validated numerical literature content retained.
- writing/chap0.tex — AI-use disclosure.
- writing/font/fin-common.sty — scoped front/end-matter widths, whitespace, headings and navigation corrections.
- writing/out/ — regenerated manuscript/build artifacts.
- writing/completion_qa/ — new progress log, baseline snapshots, evidence review, QA helpers, logs, renders and verification reports.

Chapters 3/4, bibliography, experimental files and unused original source templates remain unchanged. No original source file was deleted.
'''
(QA / 'final_report.md').write_text(report, encoding='utf-8')
print('Final report written; all required automated checks passed.')
