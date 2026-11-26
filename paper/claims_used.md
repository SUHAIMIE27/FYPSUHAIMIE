# Results and discussion claim trace

Every numerical Results claim is drawn from `claims.md`; the ledger there preserves the source lines verbatim. This document maps paragraph topics to claim IDs and source evidence. Values are dimensionless unless stated as observation/variable counts, percentages, gas concentrations (ppm), probabilities or configured training parameters. Fold variability is sample SD, never a confidence interval. The source remains read-only.

| Manuscript location/topic | Register IDs | Exact FYP source |
|---|---|---|
| Results opening: dataset reference-class counts | C01,C02 | `writing/chapter4/sections/4_1_feature_expansion.tex:7`; no synthetic balancing at `writing/chap3.tex:16` |
| Results: RF leading score and MLJAR comparison | C16,C17 | `writing/chapter4/tables/performance_5.tex:9`; `performance_6.tex:9`; all six performance tables |
| Results: A1–A4 RF sequence | C15 | `writing/chapter4/sections/4_1_feature_expansion.tex:43`; four original performance tables |
| Results: classifier dependence and MLP best summary | C18,C19 | `writing/chapter4/tables/performance_3.tex:10`; `performance_4.tex:10`; `performance_5.tex:10`; `performance_6.tex:10`; `performance_3.tex:13`; `writing/chapter4/sections/4_3_mljar.tex:10` |
| Results: RF and SVM Wilcoxon tests | C20,C21,C22 | `writing/chapter4/tables/statistics.tex:9`–15; `writing/chapter4/sections/4_5_classification_performance.tex:32`–36 |
| Results: MLP original/rerun discrepancy | C19 | `writing/chapter4/sections/4_5_classification_performance.tex:36` |
| Results: dimensionality reduction and ranges | C09,C10 | `writing/chapter4/sections/4_2_featurewiz.tex:6`; `4_3_mljar.tex:6` |
| Results: within-method stability, cores/unions | C11,C12 | `writing/chapter4/tables/stability.tex:9`–15; `writing/chapter4/sections/4_2_featurewiz.tex:10`; `4_3_mljar.tex:8` |
| Results: between-method overlap | C13,C14 | `writing/chapter4/sections/4_4_feature_overlap.tex:8`–12 |
| Results: pooled performance and correct/error counts | C23 | `writing/chapter4/sections/4_5_classification_performance.tex:42` |
| Results: T1 weakness and directional confusion | C24,C25 | `writing/chapter4/sections/4_5_classification_performance.tex:53`–59; `writing/chapter4/tables/per_class.tex:9`–15 |
| Results: conventional matched subsets, coverage and accuracy | C26,C27 | `writing/chapter4/tables/conventional.tex:9`–15; `writing/chapter4/sections/4_5_classification_performance.tex:63` |
| Results: conventional exact McNemar/Holm tests | C28 | `writing/chapter4/sections/4_5_classification_performance.tex:65` |
| Results: leading global attribution values/fold presence | C29 | `writing/chapter4/sections/4_6_shap_interpretation.tex:14`; `writing/chapter4/tables/global_shap.tex:9`–13 |
| Results: SHAP family percentages | C30 | `writing/chapter4/tables/shap_family.tex:9`–17 |
| Results: thermal class-output leader and aggregation scope | C29,C34 | `writing/chapter4/sections/4_6_shap_interpretation.tex:6` and 37; `writing/chapter4/tables/class_shap.tex:13`–15 |
| Results: selected observations 17,366,6 | C32,C33 | `writing/chapter4/sections/4_6_shap_interpretation.tex:54` and 63; `writing/chapter4/tables/local_cases.tex:9`–12 |
| Results: top-15 and incomplete replay boundary | C34 | `writing/chapter4/sections/4_6_shap_interpretation.tex:69`; `writing/chap3.tex:98`–102 |
| Discussion: reduced dimensions vs unproven RF gain/equivalence | C09,C10,C16,C20,C21 | Same selection/performance/statistics source rows; interpretation bounded by `writing/chap5.tex:48`–56 |
| Discussion: classifier-dependent representation | C15,C18,C19,C22 | `writing/chap5.tex:40`–46; inference identified as possible mechanism, not experimental cause |
| Discussion: low overlap and redundancy | C11–C14 | `writing/chap5.tex:50`–54; no unique-necessity claim |
| Discussion: case errors and conventional comparison limits | C24–C28 | `writing/chap5.tex:21`–35; cause unestablished, cohorts differ |
| Discussion: attribution and confident errors | C29–C34 | `writing/chap5.tex:58`–69; no physical-causality, calibration or prevalence claim |
| Discussion: data provenance, grouping and model-choice limits | C01,C06,C19,C34 | `writing/chap3.tex:14`, 71–75, 100–102; `writing/chap5.tex:79`–88 |
| Discussion: proposed validation experiments | No new results asserted | `writing/chap5.tex:90`–100; future work expressly described as unperformed |

## Bibliographic support boundary

Methods and abstract trace: dataset size, gases, class counts and feature dimensions use C01--C08 and `writing/chap3.tex` (Dataset and Feature Representations). The safe-division threshold, seven operations, configured folds/seed, 80:20 internal split, 10,000-second budget, 300 trees, 100-unit hidden layer and 3,000-iteration maximum reproduce the Feature Selection and Classifier Training sections of that source. These are procedure settings, not newly measured outcomes. Macro-F1's seven-class formula and zero convention reproduce its Performance Measures section. The abstract's 1,962, 96.1/651, 85.24%, 0.7795 +/- 0.0264 and 0.8568 +/- 0.0230 all also occur in Results and map to C01, C09 and C16. The conclusion introduces no new quantitative finding. All table cells are copied/rounded from the corresponding mapped FYP tables and the immutable evidence CSVs; the confusion matrix is drawn directly from saved integer counts.

Discussion keys are drawn from the existing bibliography: `Guyon2003FS`, `Mirowski2012DGA`, `Dladla2025SLR`, `Ali2023ConventionalDGA`, `Lundberg2017SHAP`, `Lundberg2019TreeSHAP`, and `Arlot2010CV`. Metadata and sentence support require the independent citation auditor's web verification. No numerical cross-study performance comparisons are asserted. The comparison with Mirowski concerns a different failure-prediction task and is explicitly qualified. Descriptions of prospective experiments do not assert measured outcomes.
