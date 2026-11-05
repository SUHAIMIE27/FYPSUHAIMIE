# FYP source map

Read-only source entry point: `writing/main.tex`. Its active body includes Chapters 1–5 and the front matter. Source author: Mohamad Suhaimie bin Abdul Gafar Hussin (`writing/chap0.tex:35`). Supervisor identification is not evidence of journal coauthorship. No author affiliation or contact information should be invented.

| FYP source | Scope | Paper destination |
|---|---|---|
| `writing/chap0.tex` | English/Malay abstracts, title, author and front matter | Title/author evidence; rewrite English abstract after main sections |
| `writing/chap1.tex:15`–88 | DGA context, existing methods, ML motivation and research gap | Condensed Introduction, with externally verified citation support |
| `writing/chap1.tex:90`–119 | Three hypotheses/objectives and experimental scope | Paper contributions and study questions; omit thesis hypothesis exposition |
| `writing/chap2.tex:6`–114 | DGA, conventional methods, representations/selection literature | Selective Introduction context; experimental definitions belong in Methods |
| `writing/chap2.tex:116`–254 | Tutorial classifier descriptions | Drop tutorial taxonomy; retain implemented configuration detail in Methods |
| `writing/chap2.tex:256`–340 | Evaluation challenges, prior XAI and gap | Targeted Introduction and Discussion comparisons |
| `writing/chap3.tex:10`–43 | Dataset boundary, feature definitions and safe division | Materials and Methods |
| `writing/chap3.tex:47`–67 | Fold-specific selectors, stability and overlap | Materials and Methods |
| `writing/chap3.tex:69`–90 | Fixed classifiers, CV, metrics and exploratory tests | Materials and Methods |
| `writing/chap3.tex:92`–102 | Held-out SHAP aggregation and replay limits | Methods and Discussion limitations |
| `writing/chapter4/sections/4_1_feature_expansion.tex` | Counts and first representation comparisons | Methods definitions and objective Results |
| `writing/chapter4/sections/4_2_featurewiz.tex`, `4_3_mljar.tex`, `4_4_feature_overlap.tex` | Selected sizes/stability/overlap | Results dimensionality/stability subsection |
| `writing/chapter4/sections/4_5_classification_performance.tex` | Full model scores, tests, errors, conventional matched cohorts | Results, reorganized by contribution |
| `writing/chapter4/sections/4_6_shap_interpretation.tex` | Attribution, local examples and limits | Results attribution and Discussion boundaries |
| `writing/chap5.tex:8`–77 | Objective-linked interpretation and contributions | Discussion |
| `writing/chap5.tex:79`–100 | Provenance, model-choice, replay, grouping limitations and future work | Discussion |
| `writing/chap5.tex:102`–106 | Source conclusion | Condensed journal conclusion |

`claims.md` contains all numerical source lines and complete figure/table inventory. `outline.md` records budgets and visual selection. `claims_used.md` maps the drafted Results and Discussion claims.

## Evidence limits to preserve

The original cleaned data/labels/ratios lack fully reconstructable provenance. Equipment-level independence and external generalisation are unverified. Fixed configurations and the selected top score share the reported cross-validation evidence; no locked external evaluation exists. Fold tests are exploratory due to overlapping training sets. The A4 MLP original/rerun discrepancy is unresolved. Conventional rule cohorts and taxonomies differ and implementations lack independent standards certification. SHAP full tensors, baselines and fitted objects are missing, and additivity was disabled. Runtime/memory, calibration and causal mechanisms were not established.

Archived audit prose can be stale: for example, older `writing/chapter4/audit_report.md` says later chapters are excluded, while the current entry point includes Chapter 5. Current executable sources take precedence. Old inactive `chap2_0.tex`, `chap6.tex`, `chap7.tex` and generic appendix content do not establish supported current manuscript claims.
