> Targeted follow-up: all 22 original stages subsequently passed in one new
> clean-clone run outside the Windows IPC-restricting sandbox. See
> [REPRODUCIBILITY_REPORT.md](REPRODUCIBILITY_REPORT.md) for execution, comparison
> evidence and remaining limits. Earlier failure/recovery scopes below remain
> historical evidence; the uninterrupted Windows execution requirement is now
> met for that documented environment, while another machine/install is untested.

# FYP technical audit: execution and reproducibility

Audit date: 27 November 2026. **All 22 stages subsequently completed in one clean-clone Windows run; see REPRODUCIBILITY_REPORT.md.** Scientific results were not changed to match
the manuscripts. Original sources, data, experiment outputs and thesis files are
preserved. Publication was explicitly authorized after reviewing the package.

## A. Structure

The pipeline comprises 22 numbered scientific Python scripts, four Python
environment roles, historical reference tables and LaTeX thesis/journal sources.
Input is a private 1,962-row, ten-column, seven-class DGA CSV. Its schema and strict
byte hash are documented under data/. Redistribution permission is unknown, so
observations and private case SHAP figures are excluded. No verified public data
URL or upstream raw cleaning pipeline is available.

## B. Code assessment

All 22 scientific scripts parse and remain unchanged. Sixteen feature contracts
pass; the repeated expansion implementations agree. A4 has 651 candidates and
16 numerically duplicated columns. Training-fold-only selection avoids selection
leakage into held-out folds. Stratified shuffled ten-fold CV uses seed 42; reported
SDs use ddof=1. Sample_ID is not a predictor. Original src/hello_world.py is an
invalid non-experiment placeholder and data_audit.py is empty; use numbered entry
points only. Historical manuscript maintenance tools are not experiment commands.

## C. Actual execution

| Test scope | Outcome |
|---|---|
| Original empty-output full attempt | 18/22 exit 0; 13/14/21/22 fail |
| Separate checkpoint recovery | Retained fresh folds 1–7, computed 8–10; 13/14/21/22 exit 0 |
| Four new virtual environments | Installation, pip check and imports pass after documented fixes |
| Fresh-install components | Original stages 10, 12 and 16 pass; A1 RF first fold has 197/197 matching labels |
| SHAP images | Ten fresh original/component PNGs byte/pixel-identical |
| Chapter-4 aggregate graphs | Three raster comparisons match |
| Private document copies | Thesis and current journal compile successfully |
| Published clone full 22-stage run / new computer | Windows execution PASS; another computer NOT TESTED |

Stage 13 failed during fold 8: permutation-importance worker deserialization
reported 'A task has failed to un-serialize.' Recorded XGBoost wall time exceeded
the soft fold budget, selection was skipped and missing drop_features.json caused
FileNotFoundError. The ultimate worker failure cause is unverified. Stages 14,
21 and 22 lacked dependent MLJAR outputs. A separately recorded audit adapter
restored completed state from the fresh attempt and computed remaining folds with
unchanged settings. No historical reference outputs filled missing computation.
Recovery is distinct from uninterrupted execution.

## D. Reported versus rerun comparison

The requested Result/Parameter, Reported Result, Rerun Result, Difference, Status
table is [headline_comparison.csv](reference_outputs/audit/headline_comparison.csv).

| Scope | Result |
|---|---|
| A1–A4/FeatureWiz headline means and SDs | All 100 MATCH |
| All headline fields including recovered MLJAR | All 120 MATCH |
| Detailed recovered fields | 53,669 MATCH; 19 DIFFERENT |
| A4 baseline MLP mean macro-F1 | Reported/rerun 0.7258870947256413: MATCH |
| Statistical-refit MLP mean macro-F1 | Reported 0.7234607257895329; rerun 0.7264614882303697: DIFFERENT |
| Original uninterrupted MLJAR final outputs | NOT REPRODUCIBLE in the failed attempt |
| Different computer/OS full rerun | NOT TESTED |

Nineteen detailed differences comprise one A2 CSV index header and 18 MLP fold/
derived-statistical fields. Only MLP refit folds 7 and 10 differ; primary RF
significance conclusions are unchanged. Fixed-input/seed fold-7 fits at 1/8/16
native threads gave macro-F1 0.7371344952/0.7345717630/0.7296076266. This demonstrates
runtime sensitivity without proving the exact historical cause. Baseline and
refit scores are distinct experiments. Comparison tolerances are rtol 1e-10,
atol 1e-12; p-values have zero absolute tolerance and never match via rounded zero.

## E. Dependencies and missing evidence

Baseline uses Python 3.14.5; other roles use 3.12.10, tested on Windows 11 AMD64.
Four profiles and resolved locks are included. FeatureWiz required a short
TensorFlow path, PyArrow 25.0.1 for NumPy 1.26 compatibility and the inspected
XGBoost wheel metadata correction. It changes only WHEEL/RECORD and preserves
runtime/DLL/licence bytes. See INSTALLATION_VERIFICATION.md for actual test scopes.
Raw acquisition/cleaning provenance, transformer grouping, external validation,
complete original SHAP tensors/expected values/model objects remain unavailable.
The original SHAP additivity check is disabled.

## F. Corrections and modifications

New runner/preflight/comparison tools validate identities, create fresh output
workspaces, stop on failures and never rewrite results. Source identity normalizes
only CRLF/LF; data identity is strict. The document helper builds copies with
authenticated private figures and preserves reported numbers. Packaging fixes
were tested in new environments. No scientific formula, seed, estimator setting
or finding was changed. Consider an explicitly reviewed future change to preserve
and reuse original A4 fold scores instead of statistical refitting; no such change
was made here. Keep MLJAR worker/soft-budget failure and MLP sensitivity visible.

## G. Git and privacy

The author approved backups, application, commit and normal push. Original index
and file backups are private. Publication staging excludes installed node_modules,
generated outputs, raw input, private case figures, temporary files and the 116 MiB
handover ZIP while preserving local originals. Authored/index/candidate text and
outgoing commit diffs were scanned with no credential-pattern candidates; this
does not certify complete history/binaries. No force push is authorized.

## H. Lecturer execution

Follow README.md in order: clone and record the commit, obtain authorized private
input, create four short-path fresh environments, install locks with the reviewed
wheel correction, configure interpreters, run preflight, execute all stages under
a new run name, and compare outputs. Retain every log and discrepancy. Document
build commands and expected output paths are included. Historical aggregate
references are comparison inputs only, never replacement computation.

## I. Outstanding checks

- Arrange authorized private dataset and optional private figure access.
- Repeat installation and full execution on another physical computer; the
  targeted clean-clone Windows execution passed using the audited environments.
- Resolve or document MLJAR failure risk and MLP refit variation without forcing
  agreement; retain hashes, environments, prediction vectors and comparisons.
- Establish upstream provenance, grouping/external validation where possible.
- Treat fold tests as exploratory because training folds overlap; acknowledge
  best-procedure selection optimism. Conventional-rule scores use different
  resolved cohorts and do not independently certify IEC/IEEE standards compliance.
