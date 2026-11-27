# Targeted full-clone reproducibility check

**All 22 original experimental stages completed successfully in one new run.**
Tested scientific commit: `772e0e5e6ce5beb6cd481d00d3c7c08c67db210c`.
The follow-up publication changes documentation and aggregate evidence only;
scientific scripts, parameters, historical results and manuscripts remain unchanged.

## Execution scope

A new clean GitHub clone started with no tracked modifications and empty generated
outputs. The exact authorized local dataset was supplied privately; its SHA-256 is
`f3c573edeb4b7bff2deb09f07a9908333f2e4347b819c88db8834355d8c11ba0`. No historical outputs, selections, checkpoint
state or retained model were used in the full pipeline. All ten MLJAR folds were
computed from the beginning. Four previously fresh-installed audited environments
were reused; this was not an additional environment installation or another computer.
Platform: Windows-11-10.0.26200-SP0, 16 logical CPUs.
Run start: 2026-11-27T10:01:37.903366+00:00; finish: 2026-11-27T11:59:46.930322+00:00.
Sum of stage wall times: 1.966 hours.

The run used a normal unrestricted process context in this managed audit, because
the restricted sandbox broke Windows multiprocessing semaphore handles. This does
not imply that the lecturer must run Windows as administrator. No joblib backend,
worker count, estimator setting, feature, random seed, validation split, MLJAR time
budget or scientific formula was changed. A thread-scoped Windows sleep-prevention
request was enabled only for the run and released afterward; it did not change
permanent system settings or the scientific computation.

## Fold-8 diagnosis and operational correction

The retained failed-attempt fold-8 model reproduced validation logloss
0.5300371646881104 exactly before the diagnostic. Its original permutation workload
used 651 features, five repeats, random_state=12, n_jobs=-1 and the original MLJAR
scorer. Restricted execution failed with the same outer joblib un-serialize error;
the newly captured cause was `OSError: [WinError 6] The handle is invalid` at
`multiprocessing.queues.Queue.get` during semaphore release. The unchanged workload
outside that sandbox passed in 48.484 seconds with finite 651×5
importance values. No pickle, training algorithm or package version was modified.

The diagnostic's loaded learner initially lacked classes_, which MLJAR's loader
does not restore. The diagnostic alone reconstructed that fitted attribute from
the exact original training labels, matching the original fit() implementation;
that harness error is preserved separately and is not a pipeline defect. The full
22-stage run never loaded this retained model or used that diagnostic adjustment.

The old run omitted its nested exception chain, so its exact underlying cause
cannot be proven retrospectively. The controlled reproduction establishes an IPC
failure in this restricted environment, and the new full unrestricted run shows
that it does not require a scientific code change to complete successfully.
In the new full run, fold 8 completed AutoML in
**432.88 seconds**, including
**9 completed model fits**. All ten fold
execution summaries are preserved in assessment.json.
Run the lecturer workflow in a normal authorized terminal with working Python
multiprocessing. Preserve failures; do not skip selection or substitute old outputs.

## Actual stage execution

| Original script | Environment | Exit code | Seconds |
|---|---|---:|---:|
| 01_dataset_audit.py | baseline | 0 | 1.281 |
| 02_fault_ontology.py | baseline | 0 | 1.359 |
| 03_baseline_models.py | baseline | 0 | 58.094 |
| 04_a1_diagnostics.py | baseline | 0 | 13.656 |
| 05_a2_raw_plus_ratios.py | baseline | 0 | 48.969 |
| 06_a2_diagnostics.py | baseline | 0 | 11.938 |
| 07_a3_physical_features.py | baseline | 0 | 46.000 |
| 08_a3_diagnostics.py | baseline | 0 | 13.141 |
| 09_a4_feature_expansion.py | baseline | 0 | 88.891 |
| 10_featurewiz_smoke_test.py | featurewiz | 0 | 70.547 |
| 11_a5_featurewiz_nested_cv.py | featurewiz | 0 | 545.719 |
| 12_mljar_smoke_test.py | mljar | 0 | 482.407 |
| 13_a5_mljar_nested_cv.py | mljar | 0 | 5379.188 |
| 14_statistical_comparison.py | baseline | 0 | 165.969 |
| 15_featurewiz_rf_diagnostics.py | analysis | 0 | 19.109 |
| 16_featurewiz_rf_shap.py | analysis | 0 | 119.360 |
| 17_duval_triangle1_comparison.py | analysis | 0 | 2.468 |
| 18_rogers_ratio_comparison.py | analysis | 0 | 2.391 |
| 19_iec60599_comparison.py | analysis | 0 | 2.531 |
| 20_conventional_statistical_comparison.py | analysis | 0 | 2.203 |
| 21_feature_selection_stability.py | analysis | 0 | 1.047 |
| 22_final_results_summary.py | analysis | 0 | 2.031 |

Machine-readable execution and comparison evidence is under
[reproducibility/targeted_20261127](reproducibility/targeted_20261127).
Private raw logs, model artifacts and row-level outputs remain local and ignored.

## Results, without forced agreement

All **120 headline accuracy/macro-F1 means and SDs MATCH**. The detailed
comparison contains **53,669 MATCH and 19 DIFFERENT** fields/checks.
MLJAR worker/permutation/time-budget failure messages in stages 12/13:
**0**;
any such messages are retained in assessment.json rather than hidden.
The full requested aggregate comparison table is
[reported_vs_rerun.csv](reproducibility/targeted_20261127/reported_vs_rerun.csv).
Comparisons do not edit regenerated or historical values. Numerical tolerances
are rtol=1e-10 and atol=1e-12; p-values have zero absolute tolerance.

Nonmatching detailed checks:

- `A2_RF_classification_report.csv schema/row identifiers`: 1 nonmatching fields/checks.
- `A4_FeatureWiz_MLJAR_statistical_comparison.csv`: 16 nonmatching fields/checks.
- `A4_fold_results_for_statistics.csv`: 2 nonmatching fields/checks.

The A2 difference is a CSV index header; its numerical report values agree.
The other 18 differences are two MLP refit fold scores (folds 7 and 10) and 16
derived statistical fields. Historical statistical-refit mean macro-F1 is
0.7234607257895329; the new full-run refit mean is 0.7264614882303697.
These discrepancies remain visible in
[statistical_and_header_discrepancies.csv](reproducibility/targeted_20261127/statistical_and_header_discrepancies.csv).
Primary RF statistical conclusions are unchanged. Baseline headline and statistical
refit scores are separate experiments;
native-thread sensitivity was demonstrated in the earlier audit. The exact
historical optimization trajectory is not reconstructed merely by a passing run.
SHAP raster results are recorded individually in assessment.json; no differing
image or prediction has been replaced by a historical artifact.

## Remaining limitations and lecturer procedure

Follow README.md for four environments, the inspected XGBoost wheel metadata
correction, authorized private input, preflight, a new full run and comparisons.
The dataset remains excluded because redistribution permission is unknown; arrange
authorized private lecturer access before submission. Never upload raw observations
or private case figures. An independently installed second machine/OS remains
untested. Upstream raw-data provenance, transformer grouping/external validation,
complete original SHAP artifacts and original additivity evidence remain unavailable.
The Windows clean-clone execution is demonstrated within the scope above; it does
not erase documented discrepancies or guarantee every software/hardware platform.
