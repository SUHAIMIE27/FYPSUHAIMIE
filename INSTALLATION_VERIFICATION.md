> Targeted follow-up: all 22 original stages subsequently passed in one new
> clean-clone run outside the Windows IPC-restricting sandbox. See
> [REPRODUCIBILITY_REPORT.md](REPRODUCIBILITY_REPORT.md) for execution, comparison
> evidence and remaining limits. Earlier failure/recovery scopes below remain
> historical evidence; the uninterrupted Windows execution requirement is now
> met for that documented environment, while another machine/install is untested.

# Installation and execution verification

Audit platform: Windows 11 AMD64, eight physical/16 logical cores. These are
fresh virtual environments on the author's computer, not a second physical
computer or a completed GitHub clone verification.

| Role | Python | Fresh install | pip check and imports | Functional check |
|---|---|---|---|---|
| baseline | 3.14.5 | PASS | PASS | A1 RF first CV fold: all 197 predictions match |
| featurewiz | 3.12.10 | PASS after fixes below | PASS | Original stage 10 technical smoke passes; 91 selected rows/order match |
| mljar | 3.12.10 | PASS | PASS | Original stage 12 technical smoke passes |
| analysis | 3.12.10 | PASS | PASS | Original stage 16 runs with freshly generated upstream inputs; SHAP CSVs and figure pixels match |

The initial deep-path TensorFlow install failed on a 269-character Windows path;
a new short environment installed successfully. XGBoost 1.7.6's inspected official
Windows wheel required the documented metadata-only correction. PyArrow 26 failed
against the required NumPy 1.26 at import; the tested profile pins PyArrow 25.0.1
and the observed Dask/Distributed versions. Failed attempts were preserved in
private audit evidence. The locks record successful installed distributions;
they have not received a further full reinstall-and-22-stage run from this exact
proposed repository.

The portable runner completed stages 01–02 in new workspaces, including an LF
checkout simulation. The proposed comparison tool correctly returns exit 1 for
the known 18 MLP statistical discrepancies (1,399 other numeric fields match).
Both reported document builds pass in a new private copy using authenticated
private SHAP figures. No private observations or case PNGs are in this candidate.

The original 22-stage audit attempt had 18 successes and four failures. A separate
documented checkpoint recovery completed MLJAR folds 8–10 and downstream stages;
all 120 headline fields match. Recovery is not an uninterrupted clean execution.
MLP refit statistics remain different and must not be edited to force agreement.

Required release verification: after approved publication, clone the exact commit
into a short new directory, provision the authorized private input, install all
four locked environments, run preflight and all 22 stages, and retain comparisons
and logs. Different operating systems/hardware remain untested.
