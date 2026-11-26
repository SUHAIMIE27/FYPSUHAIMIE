# Citation verification: current review, 27 November 2026

Iteration 4: PASS after iteration 3 commit `bc0a974` and the iteration 4 rebuild. The checker reread all current citation-bearing Introduction, Methods and Discussion text, checked no manuscript/bibliography diff from that commit, reran citation/key/warning checks and verified that all reviewed source, bibliography and PDF hashes match iteration 3. The final PDF SHA256 is `7743c8c3072cc47af0f900b115c404d7dc871f12c38e8ae3f0ebcb72d84229be`. Counts remain 20 citation commands, 12 cited/BibTeX/listed entries and zero warnings or unresolved references/citations. `citation_review_iter4.json` binds this second review to that final artifact. Same-session primary evidence below remains applicable; fresh IEEE/arXiv retrieval confirmed records again, while repeated MDPI notes requests returned HTTP 429, so the earlier same-session version-note results were retained. No checker edits to paper or bibliography were needed.

Iteration 3: PASS. The independent citation checker reread all 20 current citation commands, the 12 cleaned BibTeX records and the generated IEEE bibliography. Fresh web search and primary-record retrieval confirmed existence, metadata and sentence support for all 12 retained references. No manuscript or bibliography was edited. `citation_review_iter3.json` records current file hashes; `audit/review_citations_current.py --iteration 3` records executable completeness and warning checks.

| Reference | Exists | Metadata | Supports claim | Style | Fresh primary evidence / fix |
|---|---|---|---|---|---|
| IEEEC57104 | pass | pass | pass | pass | [IEEE standard owner](https://standards.ieee.org/ieee/C57.104/7476/): 2019 title and interpretation/limitations scope; no fix. |
| IEC60599 | pass | pass | pass | pass | [IEC owner](https://webstore.iec.ch/en/publication/66491): 2022, edition 4.0; explicit engineering-judgment requirement; no fix. |
| Ali2023ConventionalDGA | pass | pass | pass | pass | [Elsevier article](https://www.sciencedirect.com/science/article/pii/S0378779622011130): five authors, 216, 109064, DOI and review of conventional applicability; no fix. |
| Mirowski2012DGA | pass | pass | pass | pass | [Author-hosted published PDF](https://research.engineering.nyu.edu/power/sites/engineering.nyu.edu.power/files/uploads/DGOA%20predictive.pdf): authors, 27(4), 1791-1799; failure-prediction task and logarithmic preprocessing match the qualified attachment; no fix. |
| Dladla2025SLR | pass | pass | pass | pass | [Publisher article](https://www.mdpi.com/2076-3417/15/5/2395): two authors, 15(5), 2395, DOI; abstract supports breadth and metrics beyond accuracy; no fix. |
| Wang2023Imbalanced | pass | pass | pass | pass | [Wiley article](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/rpg2.12733): three authors, 17(8), 1912-1922, DOI; abstract and section 4.2 support augmentation comparison and class-aware metrics; no fix. |
| Laburu2024Insights | pass | pass | pass | pass | [Publisher article](https://www.mdpi.com/1996-1073/17/12/2889): six authors, 17(12), 2889, DOI; indexed full text sections 3-7 confirm merged four-class task, alternative representations, oversampling and evaluation; no fix. |
| Guyon2003FS | pass | pass | pass | pass | [JMLR record](https://jmlr.org/papers/v3/guyon03a.html): authors, 3, 1157-1182; three feature-selection objectives support attached discussion; no fix. |
| Breiman2001RF | pass | pass | pass | pass | [Springer record](https://link.springer.com/article/10.1023/A:1010933404324): author, 45, 5-32, DOI and randomized tree-ensemble definition; no fix. |
| Lundberg2017SHAP | pass | pass | pass | pass | [Official proceedings](https://papers.nips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html) and [metadata](https://papers.nips.cc/paper_files/paper/2017/file/8a20a8621978632d76c43dfd28b67767-Metadata.json): two authors, volume 30, 4765-4774; individual additive attribution; no fix. |
| Lundberg2019TreeSHAP | pass | pass | pass | pass | [Author-submitted v3](https://arxiv.org/abs/1802.03888v3): three authors, exact title, 7 March 2019, DOI; tree-attribution algorithm support and preprint status preserved; no fix. |
| Arlot2010CV | pass | pass | pass | pass | [Author publication list](https://www.imo.universite-paris-saclay.fr/~sylvain.arlot/), [author-submitted record](https://arxiv.org/abs/0907.4728), [published PDF at Yale](https://www.stat.yale.edu/~jtc5/312_612/readings/cross-validation-survey_Arlot-Celisse_Statistics-Surveys_2010.pdf): authors, 4, 40-79, DOI and risk-estimation/model-selection distinction; no fix. |

Command checks: 20 citation commands; 12 unique cited keys; 12 BibTeX records; 12 generated entries; zero key-set differences, BibTeX warnings or undefined references/citations. Native IEEEtran bibliography order and numeric style were inspected. All paper claims concern these references' actual scope; no reference is used as evidence for this experiment's numerical results. Abstract, Results and Conclusion contain no external citations.

Quality screening found no possibly fabricated entry, retraction notice or positive evidence of a predatory venue. Targeted DOI/retraction searches covered the recent DGA papers; [Dladla version notes](https://www.mdpi.com/2076-3417/15/5/2395/notes) and [Laburu version notes](https://www.mdpi.com/1996-1073/17/12/2889/notes) show updates without a retraction notice. This is bounded screening, not an exhaustive guarantee across all indexes. Older works serve standards, algorithm and validation foundations; four DGA sources date from 2023-2025. No FYP-author self-citation was identified. Tree SHAP remains explicitly a preprint.

Retrieval limits: Project Euclid returned an iframe; Arlot's author records and published PDF cross-confirmed its metadata and support. Laburu XML/PDF retrieval failed, while web-search retrieval of publisher full text supplied the relevant sections. No claim of access to inaccessible content is made.

The following historical audit is retained for provenance.

## Historical citation verification: iteration 2 (with iteration 1 evidence)

Date: 5 November 2026. Auditor: reference_auditor. Verdict: PASS in iterations 1 and 2.

## Independent iteration 2 verification

The checker reread every current citation-bearing paragraph and the complete current generated bibliography, inspected the manuscript diff from iteration 1 commit `303452e`, and reran key extraction, set comparison, BibTeX warning and unresolved-reference checks. Current counts remain 20 citation commands, 12 distinct cited keys, 12 BibTeX records and 12 listed entries, with zero cited/listed or cited/BibTeX differences, zero BibTeX warnings and zero undefined references/citations. Editorial spelling changes did not change citation support. All five categories independently pass again. `citation_review_iter2.json` records fresh checks and reviewed-file hashes; the iteration 1 JSON remains intact. Primary-source metadata and URLs below remain unchanged. No fixes were assigned, and no manuscript or bibliography was edited by the checker.

This checker read every citation-bearing sentence in all section files, refs.bib and generated main.bbl. No manuscript, bibliography or source file was edited during verification. Primary-source retrieval occurred during setup on the same date; metadata is unchanged. Some direct publisher fetches returned 403/429; indexed publisher records and abstracts were accessible through web search. Crawl dates were not treated as publication dates.

| Key | Exists | Metadata | Supports attached claim | IEEE style | Primary evidence and attachment |
|---|---|---|---|---|---|
| IEEEC57104 | pass | pass | pass | pass | [IEEE owner record](https://standards.ieee.org/ieee/C57.104/7476/) confirms title, IEEE C57.104-2019 and guidance including limitations. Introduction:3 attaches it to interpretive guidance, not certification of experimental code. Verified DOI added at setup: 10.1109/IEEESTD.2019.8890040. |
| IEC60599 | pass | pass | pass | pass | [IEC owner record](https://webstore.iec.ch/en/publication/66491) confirms title, edition 4.0, 2022 and engineering-judgment requirement. Introduction:3 respects this scope; no DOI invented. |
| Ali2023ConventionalDGA | pass | pass | pass | pass | [Elsevier abstract](https://www.sciencedirect.com/science/article/abs/pii/S0378779622011130) confirms five listed authors, 2023, Electric Power Systems Research 216, article 109064 and DOI 10.1016/j.epsr.2022.109064. Introduction:3; Discussion:14 use conventional methods/applicability/context, not proof of code compliance. |
| Mirowski2012DGA | pass | pass | pass | pass | [Author-hosted published article](https://research.engineering.nyu.edu/power/sites/engineering.nyu.edu.power/files/uploads/DGOA%20predictive.pdf) confirms Mirowski and LeCun, IEEE Transactions on Power Delivery 27(4), 1791-1799, 2012, DOI 10.1109/TPWRD.2012.2197868. Introduction:5; Discussion:12 correctly describe statistical learning/logarithmic transformation and distinguish failure-prediction tasks. |
| Dladla2025SLR | pass | pass | pass | pass | [Publisher article](https://www.mdpi.com/2076-3417/15/5/2395), [metadata](https://www.mdpi.com/2076-3417/15/5/2395/notes) confirm Dladla and Thango, Applied Sciences 15(5), article 2395, 2025, DOI 10.3390/app15052395. Introduction:5; Discussion:12 correctly describe varied DGA evaluation and metrics beyond accuracy. Two-author narrative citation is correct. |
| Wang2023Imbalanced | pass | pass | pass | pass | [Wiley full text](https://ietresearch.onlinelibrary.wiley.com/doi/full/10.1049/rpg2.12733) confirms Wang, Littler and Liu, IET Renewable Power Generation 17(8), 1912-1922, 2023, DOI 10.1049/rpg2.12733. Introduction:7 correctly describes augmentation comparison and limits of accuracy for minority faults; no implication that this study used augmentation. |
| Laburu2024Insights | pass | pass | pass | pass | [Publisher article](https://www.mdpi.com/1996-1073/17/12/2889) confirms six listed authors, Energies 17(12), article 2889, 2024, DOI 10.3390/en17122889. Introduction:7 correctly describes representations, oversampling and metrics, explicitly preserving its different merged-label task. |
| Guyon2003FS | pass | pass | pass | pass | [JMLR record](https://jmlr.org/papers/v3/guyon03a.html) confirms Guyon and Elisseeff, JMLR 3, 1157-1182, 2003. Introduction:9; Discussion:7 correctly use feature-selection objectives and purpose-dependent utility without guaranteeing improvement. |
| Breiman2001RF | pass | pass | pass | pass | [Springer record](https://doi.org/10.1023/A:1010933404324) confirms Leo Breiman, Machine Learning 45(1), 5-32, 2001, DOI 10.1023/A:1010933404324. Introduction:11 correctly defines randomized tree ensembles; missing metadata completed at setup. |
| Lundberg2017SHAP | pass | pass | pass | pass | [Official abstract](https://papers.nips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html), [official metadata](https://papers.nips.cc/paper_files/paper/2017/file/8a20a8621978632d76c43dfd28b67767-Metadata.json) confirm Lundberg and Lee, Advances in Neural Information Processing Systems 30, 4765-4774, 2017. Introduction:11; Methods:44; Discussion:17 correctly use additive individual-output attribution, not causality or label verification. |
| Lundberg2019TreeSHAP | pass | pass | pass | pass | [Author-submitted version](https://arxiv.org/abs/1802.03888v3) confirms Lundberg, Erion and Lee; version 3 revised 7 March 2019 (original 2018); DOI 10.48550/arXiv.1802.03888. Introduction:11; Methods:44; Discussion:17 correctly use efficient tree attribution; source explicitly remains a preprint. |
| Arlot2010CV | pass | pass | pass | pass | [Journal version of record](https://projecteuclid.org/journals/statistics-surveys/volume-4/issue-none/A-survey-of-cross-validation-procedures-for-model-selection/10.1214/09-SS054.pdf) confirms Arlot and Celisse, Statistics Surveys 4, 40-79, 2010, DOI 10.1214/09-SS054. Introduction:13; Methods:37; Discussion:24 correctly distinguish selection and risk estimation; no independence claim for overlapping training folds. |

All available metadata fields (authors, title, year, venue, volume, pages/article number and DOI where applicable) match primary records. Classic journal fields replace journaltitle; accents and organizational names are preserved. DOI fields remain in refs.bib; omission from rendered output is native IEEEtran bibliography behavior. Entries without a DOI use verified primary URLs.

## Sentence support and completeness

The table covers all 20 citation commands and 12 distinct references. Abstract, Results and Conclusion contain no external citations. The Methods attribution sentence cites SHAP/Tree SHAP for the algorithm; experiment-specific reconstruction and agreement statements trace separately to the FYP. No external paper is presented as evidence for this experiment's scores. Literature comparisons preserve task and dataset differences. No misattribution, causal overstatement or unsupported external-validation claim was identified. Applications of validation principles to the present design are explicitly interpretation, not a claim that prior authors investigated this dataset. No fixes are assigned.

Command verification used PowerShell regular-expression extraction of citation, BibTeX and generated bibliography keys followed by Compare-Object:

| Check | Result |
|---|---|
| Citation commands | 20 |
| Unique cited keys | 12 |
| Cleaned BibTeX records | 12 |
| Generated bibliography entries | 12 |
| Cited/listed symmetric difference | 0 |
| Cited/BibTeX symmetric difference | 0 |
| BibTeX warnings in main.blg | 0 |
| Undefined citations/references in main.log | 0 |

Generated main.bbl identifies IEEEtran.bst version 1.14, lists references in first-citation order and uses the template's numeric reference format. Article numbers and preprint status are explicit. Every cited key is listed and every listed key cited. The class-name warning is unrelated to citation resolution.

## Quality and integrity screening

Every retained reference has a primary record: none is possibly fabricated. No retraction notice appeared on inspected records. DOI plus retraction searches for the four recent DGA papers (Wang, Dladla, Ali, Laburu) found no notice. [Dladla's version notes](https://www.mdpi.com/2076-3417/15/5/2395/notes) and [Laburu's version notes](https://www.mdpi.com/1996-1073/17/12/2889/notes) show updates, including Laburu's updated June 2024 version of record, without a retraction notice. This screening is documented, not claimed exhaustive across all indexes.

The retained venues are identifiable established publishers, proceedings and standards organizations; no positive evidence of a predatory venue was identified. This is not a blanket endorsement of every article from a publisher. Tree SHAP is labelled a preprint. Older references serve foundational algorithm/validation definitions; recent DGA application sources cover 2023-2025. No known FYP-author self-citation occurs. No corrective quality flag remains.

## Setup fixes and omitted entries

The source bibliography contains 36 records; 12 relevant cited records remain. The other 24 are omitted background/tutorial or secondary literature, not declared fabricated. Incomplete CoverThomasMI and abbreviated Kohavi1995CV records were not needed or copied. No literature result was imported as new experimental data. Setup completed RF and SHAP metadata, identified Tree SHAP's version/preprint status, added the verified IEEE standard DOI, converted classic BibTeX fields and labelled article identifiers. The formal checker made no manuscript or bibliography edits.
