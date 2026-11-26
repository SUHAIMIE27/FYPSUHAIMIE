# Conversion report

## Paper and source scope

The compiled paper, **Explainable Machine Learning for Power Transformer Fault Classification Using Dissolved Gas Analysis**, is **7 pages including references**, within the requested maximum of eight pages, on **US Letter (612 × 792 PDF points)**. It follows the exact template at `C:/Users/USER/Downloads/JBHI_LaTex_Template_f/IEEE-TJ-color-latex-template`. Class and generic style are byte-identical to that bundle. The bundle uses the generic IEEE Transactions and Journals layout; journal-specific submission requirements beyond that supplied template are not inferred. The author is taken from the FYP front matter; no coauthor, affiliation, funding or submission date has been invented.

The paper focuses on training-fold feature selection, dimensionality and selection stability, held-out classification errors, and bounded SHAP interpretation. It preserves the result that feature selection did not establish a significant Random Forest improvement or equivalence. The report makes no external-validation or deployment claim.

## Pagination

| Material | Physical pages | Span length |
|---|---|---:|
| Title, abstract and index terms | 1 | 1 shared page |
| Introduction | 1 | 1 shared page |
| Materials and Methods | 2–3 | 2 shared pages |
| Results, including all five tables and the figure | 3–5 | 3 shared pages |
| Discussion | 6 | 1 page |
| Conclusion | 7 | 1 shared page |
| References | 7 | 1 shared page |

Spans overlap because sections share pages; these are observed PDF locations, not additive page budgets. Compiler labels, extracted text and `audit/pdfinfo_iter*.txt` provide command evidence. Natural pagination keeps Discussion with its opening text; no font, margin or spacing compression is used.

## Kept, merged and dropped

- Kept: dataset and provenance boundary; five measured gases; A1–A5 definitions and safe division; training-only feature selection/scaling; fixed learner configurations; validation/metric/test definitions; all 30 macro-F1 means and fold standard deviations; RF accuracy; selection counts, stability and overlap; corrected comparisons; class weaknesses; matched conventional comparisons with their differing cohorts; global and selected local attribution findings; all major limitations and concrete future experiments.
- Merged: six classifier-performance tables into one table; FeatureWiz/MLJAR count and stability summaries into one table; leading global SHAP variables into a five-row symbolic table. The confusion matrix was redrawn from saved counts with print-readable vector labels. Statistical and conventional tables retain their distinct test/coverage context.
- Dropped or shortened: thesis front matter, Malay abstract, declarations and chapter framing; broad classifier/tutorial survey; repeated numerical narration; duplicate performance line chart and feature-count plot; complete per-class table (the matrix and key metrics retain the diagnostic finding); long selector lists, overlap tables, full 30-feature SHAP plot, 20-feature heatmap and local top-15 plots; lower-ranked SHAP tables. Unused legacy chapters and placeholders were excluded. No source result was altered to make the paper shorter.

## Format compliance

| Requirement | Evidence |
|---|---|
| Paper size and two-column geometry | Unchanged supplied class; measured probe and PDF size |
| Margins, text block and gutter | Class-native 43 pc × 58 pc text block, 21 pc columns and 1 pc gap |
| Body/title/headings/abstract/captions/references | Native class sizes and styles; full specification in `template_spec.md` |
| Abstract | Single paragraph, 216 counted words; no citations; every number repeated in Results |
| Reference style | `cite` plus official unmodified `IEEEtran.bst`; 12 cited and listed records |
| Readable visuals | Five native-size tables and one vector matrix; final matrix labels exceed the 8 pt caption minimum |
| Page limit | Seven pages including references |
| No errors, undefined references/citations or overfull boxes above 5 pt | Command logs and `audit/checks_iter*.json` |
| No content fitting hacks | No smaller body/margins/spacing or `vspace` commands; source scan and unchanged template hashes |

The supplied generic web header overflowed even in its original example. `paper_header.sty` fixes that logo-free header and an author-paragraph defect while retaining the class geometry and type sizes. `ieeecolor.cls` and `generic.sty` are byte-identical to the supplied originals. The official bibliography style was downloaded from [CTAN's IEEEtran distribution](https://ctan.org/tex-archive/macros/latex/contrib/IEEEtran/bibtex); it is vendored for reproducibility.

## Bibliography changes

Retained 12 of the source bibliography's 36 records. Converted `journaltitle` to classic BibTeX `journal`, completed Random Forest volume/issue/pages/DOI, completed official SHAP proceedings metadata, retained the explicit Tree SHAP preprint version, corrected article identifiers and protected acronyms/accents. Removed 24 uncited entries rather than treating them as fabricated; the full key-by-key audit and primary-source evidence are in `citation_report.md`. No new scientific reference was introduced from outside the FYP bibliography. Every retained reference was checked for existence, metadata and sentence support.

## Evidence preservation and reproduction

`source_snapshot/` contains copies of the active source text and result tables. `evidence/` contains the saved numerical inputs. The current `source_hashes.json` records all 338 files under `writing` at the start of this execution; validation verifies every hash and file membership remain unchanged. `source_hashes_original.json` preserves the historical baseline. `audit/source_drift_20261127.json` documents 19 changes predating this execution: six revised Chapter 4 introductions and thirteen generated build/QA files. Numerical tables and reported findings were unchanged. Snapshot text and claim line references were refreshed to the current source. Existing staged/unstaged user work outside this conversion is excluded from iteration commits.

From the repository root on this Windows machine:

```powershell
$env:PATH = 'C:\Program Files\Git\usr\bin;' + $env:PATH
latexmk -pdf ./paper/main.tex
pdfinfo ./paper/main.pdf
.venv_shap/Scripts/python.exe paper/validate.py --iteration 4
.venv_shap/Scripts/python.exe paper/monitor.py --iteration 4 --require-done
```

The PATH addition uses the installed Git Perl needed by latexmk. `.latexmkrc` changes into the manuscript directory and disables interactive package installation for pdfLaTeX/BibTeX. MiKTeX tools need access to their existing user cache; this session's sandbox required approval for the checker. Page renders and exact command output are retained under `audit/`.

## Final review status

Historical iterations 1 and 2 passed all **68 scorecard items**, with MONITOR quality 8.5/10 and 8.6/10. Current-source revalidation uses iterations **3 and 4**, with independent citation, visual and MONITOR reviews bound to the current manuscript/PDF SHA-256 hashes; aggregation rejects stale reviews. Command evidence is retained in `audit/checks_iter3.json` and `audit/checks_iter4.json`, with final verdicts in `scorecard.json` and `progress.md`. Validation checks `latexmk -pdf ./paper/main.tex` exits 0, seven Letter pages including references, no undefined references/citations, no overfull boxes, equality of the 12 cited/BibTeX/listed reference sets, complete deliverables, and all 338 source files unchanged against this execution's baseline. Setup and each complete iteration are committed separately.

## Open author decisions and evidence limits

Final aggregation command `paper/monitor.py --iteration 4 --require-done` exited 0: all 68 scorecard items pass; current iterations 3 and 4 each score **8.6/10**. All four Definition of Done flags are true. Historical iterations 1 and 2 remain in the progress record, giving four consecutive passes overall. The two current-source reviews independently bind the final PDF hash `7743c8c3072cc47af0f900b115c404d7dc871f12c38e8ae3f0ebcb72d84229be`.

The supplied JBHI template is followed. Confirm author affiliation, any coauthorship or funding, and journal submission metadata before submission; none has been inferred.

Source limitations remain disclosed: unknown original provenance/label verification and ratio safeguards; no equipment-grouped or external validation; model choice using the reported cross-validation results; overlapping training folds; an unresolved original/rerun A4 MLP discrepancy; absent runtime/calibration measurements; disabled SHAP additivity check and incomplete retained model/attribution artifacts. These are evidence limits, not fabricated fixes or reasons to hide findings. No remaining human decision blocks compiling or reviewing this generic-template paper.

The local monitoring dashboard is `dashboard.html`, with a page for each agent execution under `agent_runs/`. It was opened in the default browser during this execution. The self-refreshing HTML is local and requires no server or external publication.
