# Explainable Transformer Fault Classification from Dissolved Gas Analysis

This FYP evaluates feature engineering, feature selection and machine learning
for seven-class transformer fault classification. Python experiments compare raw
gases (A1), gases plus existing ratios (A2), totals/shares (A3), 651 algebraic
candidates (A4), and training-fold-only FeatureWiz or MLJAR selection (A5).

**Reproducibility status:** all 22 original experimental stages completed in
one fresh-output run from a clean GitHub clone on Windows using the authorized
local dataset and the four audited environments. No checkpoint recovery or
historical outputs were substituted. The targeted joblib IPC diagnosis, stage
times, numerical comparisons and remaining discrepancies are recorded in
[REPRODUCIBILITY_REPORT.md](REPRODUCIBILITY_REPORT.md). Raw data remains excluded
because redistribution permission is unknown; arrange authorized private access.
Another physical computer and a further fresh installation remain untested.

## Research Objectives

1. To evaluate the performance of different machine learning models and compare their effectiveness with conventional diagnostic methods in power transformer fault classification using Dissolved Gas Analysis (DGA).

2. To assess the effectiveness of different feature engineering and feature selection techniques in improving classification performance, reducing feature dimensionality, and maintaining feature selection stability.

3. To analyse and interpret the contribution of selected features to power transformer fault classification using Explainable Artificial Intelligence (XAI), specifically SHAP.

The historical FeatureWiz–Random Forest mean macro-F1 is 0.7794670543 and mean
accuracy is 0.8567725060. These are ten-fold means; pooled metrics are different.
Reference values are examples to compare against, not guarantees or substitutes
for computation.

## Software and environments

The experiments use Python. LaTeX is required only to rebuild the existing thesis
or journal document. Node.js/OpenAI API packages are not used by the scientific
scripts; no API key, token or password is required for them.

| Environment | Observed Python | Scientific stages | Profile |
|---|---|---|---|
| baseline | CPython 3.14.5 | 01–09 and 14 | requirements/baseline.txt |
| featurewiz | CPython 3.12.10 | 10–11 | requirements/featurewiz.txt |
| mljar | CPython 3.12.10 | 12–13 | requirements/mljar.txt |
| analysis | CPython 3.12.10 | 15–22 | requirements/analysis.txt |

Separate profiles preserve the observed NumPy/pandas/scikit-learn versions;
merging them can change results. The profiles list direct and version-sensitive
runtime dependencies, not the author's IDE/notebook environment. FeatureWiz's
own metadata requires TensorFlow and Jupyter, and MLJAR declares extra model/report
libraries. Those transitive packages cannot be removed while using the unchanged
upstream packages. Installation tests and resolved locks are separate evidence;
do not infer a tested new-machine installation from an observed freeze alone.

The tested operating platform is Windows 11 AMD64, eight physical/16 logical
cores. Other platforms/hardware and Python patch versions need their own checks.
Record native BLAS/OpenMP libraries and thread settings: A4 MLP predictions and
macro-F1 changed with thread count despite a fixed seed.

## Installation on Windows

The URL below is the actual configured repository. Record the checked-out commit
with `git rev-parse HEAD` and retain it with the run logs.

```powershell
Set-Location $env:USERPROFILE
git clone https://github.com/SUHAIMIE27/FYPSUHAIMIE.git dga-fyp
cd dga-fyp
py -3.14 -m venv .venv-baseline
py -3.12 -m venv .venv-featurewiz
py -3.12 -m venv .venv-mljar
py -3.12 -m venv .venv-analysis
.venv-baseline/Scripts/python.exe -m pip install -r requirements/locks/baseline.txt
.venv-mljar/Scripts/python.exe -m pip install -r requirements/locks/mljar.txt
.venv-analysis/Scripts/python.exe -m pip install -r requirements/locks/analysis.txt
```

Use a **new** directory for each setup attempt. Do not copy the author's virtual
environment binaries. Dependencies come from PyPI; experiment input remains local.
Use a short checkout/environment path on Windows: TensorFlow installation failed
in an audit environment when a header path reached 269 characters. The equivalent
short environment path was 229 characters. Do not bury this checkout inside the
audit/handover directories. A long-path error is an installation failure, not a
successful environment; the audit does not silently change Windows registry policy.

### XGBoost 1.7.6 metadata correction for FeatureWiz

The official Windows wheel has a `py3-none-win_amd64` filename but an internal
`cp39-cp39-win_amd64` tag. This makes pip check reject it under Python 3.12 even
though the observed experiments load its runtime. Keep the original download;
the reviewed standard-library tool verifies its SHA-256 and changes only WHEEL
and RECORD in a new wheel. All runtime and licence files stay byte-identical.
No algorithm, binary, version number or experimental result is changed.

```powershell
.venv-featurewiz/Scripts/python.exe -m pip download --only-binary=:all: --no-deps xgboost==1.7.6 --dest .downloads/xgboost-original
py -3.12 tools/prepare_xgboost_wheel.py --source-wheel .downloads/xgboost-original/xgboost-1.7.6-py3-none-win_amd64.whl --output-dir .downloads/xgboost-corrected
.venv-featurewiz/Scripts/python.exe -m pip install .downloads/xgboost-corrected/xgboost-1.7.6-py3-none-win_amd64.whl -r requirements/locks/featurewiz.txt
```

This inspected correction supports that exact Windows wheel only. An unexpected
hash or different platform must stop for review. Do not ignore compatibility
errors or relabel arbitrary native wheels. Keep wheel downloads out of Git.

The four short profile files describe direct/version-sensitive requirements;
the commands use the resolved locks from successful fresh installations so future
transitive releases do not silently change the setup. PyArrow is pinned to
25.0.1 with Dask/Distributed 2026.8.0: PyArrow 26 rejected the required NumPy 1.26
at runtime even when pip check passed. See INSTALLATION_VERIFICATION.md for tested
and untested components. Official package installation references are the
[XGBoost 1.7.6 guide](https://xgboost.readthedocs.io/en/release_1.7.0/install.html)
and [LightGBM guide](https://lightgbm.readthedocs.io/en/stable/Installation-Guide.html).

## Dataset and configuration

The exact cleaned input has 1,962 rows and ten columns. It contains five gases
(ppm), three existing ratios, Sample_ID and Fault_Class. The seven classes are
Normal, PD, D1, D2, T1, T2 and T3; Sample_ID is never a predictor.

**The CSV is excluded from GitHub because redistribution permission is unknown.**
Provision an authorized private copy before the lecturer runs the project; see
data/README.md and data/SCHEMA.json. There is no verified public download URL.
Pass its path explicitly. The required SHA-256 is
`f3c573edeb4b7bff2deb09f07a9908333f2e4347b819c88db8834355d8c11ba0`.
The runner refuses a different input. No synthetic substitute is presented as
the original experiment.

Source identity checks normalize only CRLF to LF to accommodate Git's line-ending
conversion; code/parameter changes still fail verification. The dataset checksum
is strictly byte-for-byte. `.gitattributes` keeps source checkouts at LF and does
not normalize private input/reference CSV bytes. Original working-tree scientific
files were not rewritten by this preparation.

Copy environments.example.json to a **new** environments.local.json. Its relative
paths match the environment names above; change paths only if the installations
are elsewhere. Local path configuration is ignored by Git and contains no
credentials. EXPERIMENT_CONFIGURATION.json documents original settings; editing
that document does not override the scientific scripts. Seeds are 42, CV has ten
stratified shuffled folds, RF has 300 trees, and MLJAR allows 10,000 seconds per
outer fold. Do not change them to obtain preferred scores.

```powershell
Copy-Item environments.example.json environments.local.json
py -3.12 tools/preflight.py --environments environments.local.json --dataset C:/private-fyp/DGA_clean_combined_1962.csv
```

Preflight checks source/input identity, schema/class counts, imports and pip check.
It is not a model-training test. A failure must be resolved before claiming a
reproduction.

## Execute and compare

From the repository root, first verify a short input/ontology run:

```powershell
py -3.12 run_experiments.py --environments environments.local.json --dataset C:/private-fyp/DGA_clean_combined_1962.csv --name input_check --through 2
```

Then perform the full scientific run with a different new name:

```powershell
py -3.12 run_experiments.py --environments environments.local.json --dataset C:/private-fyp/DGA_clean_combined_1962.csv --name full_rerun
py -3.12 tools/compare_run.py --run runs/full_rerun --report comparisons/full_rerun.csv
```

The runner copies only the original scientific scripts and exact private input,
starts with empty outputs, saves environment/thread metadata and per-stage logs,
and stops at the first failed stage. It never copies historical selected features
or predictions into a fresh run. Existing run directories are rejected. A partial
`--through` run is explicitly incomplete. Original outputs and references are not
overwritten.

Order: 01–09 audit/A1–A4; 10–11 FeatureWiz; 12–13 MLJAR; 14 paired statistics;
15–16 selected RF diagnostics/SHAP; 17–20 conventional comparisons/tests; 21
selection stability; 22 consolidated tables/workbook. Smoke-test holdout scores
are not the manuscript's ten-fold metrics. A full run can take hours. MLJAR's
budget is not a hard process timeout; an in-flight operation can exceed it.
The original scripts save checkpoints but do not implement automatic resume.
Preserve a failed run; do not hide missing feature-selection output by copying
historical drop lists. Recovery, if used, needs explicit provenance and comparison.

Expected outputs under runs/full_rerun/outputs include:

- A1_raw_gas_baseline_results.csv, A2_raw_plus_ratios_results.csv,
  A3_physical_features_results.csv and A4_expanded_features_results.csv.
- A5_FeatureWiz_results.csv / fold_results.csv / features_by_fold.csv and the
  corresponding A5_MLJAR files.
- A5_FeatureWiz_RF_OOF_predictions.csv and per-class/confusion diagnostics.
- SHAP_FeatureWiz_RF CSV summaries and PNG figures.
- Duval/IEC/Rogers predictions, coverage summaries and matched-case tests.
- FINAL_RESULTS/Table_1…Table_8 CSVs and FYP_Final_Results_Tables.xlsx.

comparison CSV columns are Result/Parameter, Reported Result, Rerun Result,
Difference and Status. Numeric agreement uses rtol 1e-10 / atol 1e-12; p-values
use zero absolute tolerance and are never accepted because both round to zero.
MATCH WITH ROUNDING DIFFERENCE and DIFFERENT remain distinct. Missing outputs
are NOT REPRODUCIBLE in the attempted run. No comparison command rewrites results.

## Repository structure and supporting documents

```text
src/                         22 original scientific scripts
requirements/                four environment profiles
tools/                       preflight, comparison and reviewed wheel correction
data/                        schema/access instructions; no public observations
reference_outputs/           historical aggregate/fold sample results
runs/<new-name>/             generated private workspaces (ignored)
environments.example.json    portable interpreter-path template
EXPERIMENT_CONFIGURATION.json documented settings, not parameter overrides
SOURCE_MANIFEST.json         scientific source/input identity
SUBMISSION_REVIEW.md         approval and readiness checklist
paper/, writing/             reported manuscript/thesis and supporting sources
```

The scientific core needs no MATLAB or JavaScript tooling. Optional document
builds require a TeX distribution with latexmk, pdfLaTeX/BibTeX and
XeLaTeX/Biber, plus the packages used by the supplied styles (including fontspec,
biblatex APA, siunitx and booktabs). The supplied relative font/style files are
included. Private case-level SHAP PNGs are excluded from this public candidate;
PRIVATE_FIGURE_MANIFEST.json records only their identity metadata.

Build reported documents in a **new ignored private copy** using either the
authorized original private figure bundle or matching figures regenerated by
your run:

```powershell
.venv-analysis/Scripts/python.exe tools/build_documents.py --shap-figures runs/full_rerun/outputs/SHAP_FeatureWiz_RF --name document_check
```

The tool checks the reported private figure identities (exact bytes or identical
decoded pixels), copies sources/assets into document_builds/document_check, and
runs XeLaTeX/Biber and latexmk. It does not regenerate tables, alter reported
numbers, overwrite source documents or silently substitute different figures.
PDF build dates/metadata can vary. Raw input and private case figures must never
be added to the public commit. Historical manuscript-editing/QA utilities are
included as source, but they are not experiment entry points or a replacement
for this supported build procedure.

## Runtime note: Windows joblib workers

Use a normal authorized terminal with working Python multiprocessing/IPC. The
audit reproduced joblib's un-serialize error inside a restricted Windows sandbox;
the nested cause was an invalid queue semaphore handle (WinError 6). The identical
fold-8 permutation workload and the complete 22-stage run passed outside that
restriction, with unchanged scientific settings. Administrator privileges are
not a documented research requirement. The historical nested cause was not
captured, so it cannot be proved retrospectively. Do not bypass missing selection
outputs or fill them with historical artifacts. See REPRODUCIBILITY_REPORT.md.
Allow the long run to finish without suspending the computer: MLJAR uses a wall-
clock budget. The audit used a temporary keep-awake request and released it after
execution; no permanent system policy or scientific budget was changed.

## Known limitations

- The earlier audit failed at MLJAR fold 8. The targeted follow-up completed
  all 22 stages uninterrupted outside the IPC-restricting sandbox. The historical
  nested cause remains unverified because that first run omitted its traceback.
- A4 MLP is sensitive to native thread configuration. Historical original-summary
  mean macro-F1 is 0.7258870947, historical statistical-refit mean is 0.7234607258,
  and the new full-run statistical refit gave 0.7264614882. Keep this discrepancy;
  a seed alone does not guarantee identical optimization trajectories.
- Full clean-machine and different-OS reproducibility must be demonstrated, not
  inferred from local installed environments or from document-format reviews.
- Data acquisition, labeling and upstream cleaning provenance are unavailable;
  transformer/source grouping and external validation are not established.
- Choosing the best procedure using the same CV results introduces selection
  optimism. Fold-level tests are exploratory because training folds overlap.
- Only retained prediction vectors can be compared exactly. Complete SHAP tensors,
  expected values and selected RF objects were not originally preserved; the
  original SHAP script disables its additivity check.
- Conventional procedures have different resolved cohorts/taxonomies; their
  accuracies are not a common-cohort ranking or independent standards certification.

No new licence or public dataset permission has been assigned by this audit.
Keep private observations, credentials, virtual environments, generated caches
and handover archives out of Git. See SUBMISSION_REVIEW.md before any commit/push.
