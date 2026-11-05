# Journal architecture and budgets

Target: at most eight pages including references, using the supplied unmodified `ieeecolor` class and generic style. The requested journal is an unfilled placeholder; use a generic IEEE Transactions and Journals manuscript and log the unresolved name rather than inventing journal acceptance requirements. Budgets are planning targets, not permission to reduce template sizes or insert spacing hacks.

## Central claim

Training-fold feature selection substantially reduces the algebraically expanded representation while retaining similar observed Random Forest performance; error diagnostics and bounded held-out attribution reveal weaknesses hidden by aggregate accuracy. No new learning algorithm, causal gas mechanism, universal superiority, operational readiness or external validation is claimed.

## Core contributions

1. A common within-dataset comparison of five classifiers across raw gases, ratios, five-gas total/shares, algebraic expansion and two training-only selection tracks.
2. Joint predictive and selection analysis: dimensions, variability, within-method stability and between-selector overlap, with corrected exploratory representation tests.
3. Held-out diagnostic analysis linking aggregate metrics to weak T1 recognition, directional discharge confusion and deliberately chosen confident errors.
4. Global and local attribution reporting with explicit boundaries concerning redundant features, unavailable additivity reconstruction and unverified equipment-level independence.

## Section and page plan

| Section | Words (target) | Pages (target, including its floats) | Required content |
|---|---:|---:|---|
| Title, abstract, keywords | 190–240 abstract; 30 keywords/title | 0.55 | Single-paragraph 150–250-word abstract, self-contained; numerical findings repeated in Results |
| I. Introduction and related work | 650–800 | 0.95 | DGA motivation, existing ML/XAI work, precise gap and contributions; avoid tutorial survey |
| II. Materials and Methods | 1,050–1,250 | 1.65 | Provenance boundary, class distribution, A1–A5 definitions and safe division, training-only selectors/scalers, fixed learners, folds/metrics/tests, SHAP aggregation |
| III. Results | 950–1,150 | 2.30 | A. classification/representation finding; B. dimensionality and stability; C. class/error diagnostics; D. attribution and chosen local errors. Objective evidence-first paragraphs |
| IV. Discussion | 650–800 | 1.10 | Interpret dimensionality vs gain; task-qualified comparison to prior work; weaker classes and practical implications; full limitations and specific next experiments |
| V. Conclusion | 120–160 | 0.20 | Supported empirical contribution; conditional benefit and independent evaluation requirement |
| References | 12–18 relevant verified entries, approximately 500–700 words | 0.90 | IEEE numbered order of first citation, only actually cited records |
| Float/layout reserve | — | 0.35 | Accommodate class-native float behavior without shrinking |
| **Total** | **approximately 3,700–4,400 body words** | **8.00** | Actual compiled pagination overrides estimates |

## Chosen visuals and tables

Preferred compact package: one methods representation table; one merged macro-F1 table for five learners × six representations with fold SD; one two-row selection/stability table; one legible confusion matrix; one compact top-feature SHAP display if it adds information beyond prose. This leaves room for the comparison design and limitations. Principal RF accuracy remains in Results. Avoid plotting the same performance numbers and tabulating them as separate full objects.

Secondary conventional-rule comparisons may be reduced to a short paragraph or dropped if full applicability, coverage and taxonomy caveats cannot fit. No selected subset is presented as one final deployable list. Per-class table can be replaced by T1 metrics in text alongside the confusion matrix. Raw 30-variable SHAP chart, top-20 heatmap, ten-row fold overlap and full local top-15 figure are dropped or condensed; original data remain in the read-only FYP.

## Coherence and iteration rules

Use one vocabulary: representation, outer fold, selected variables, mean fold macro-F1, pooled out-of-fold metric, exploratory paired comparison, attribution. Define all abbreviations in body even when expanded in abstract. Keep Results separate from interpretation. Use direct contribution order rather than thesis chapter order. Write the abstract last and trace every abstract number to Results and `claims.md`.

If oversized, remove redundant prose first, then broad related work, secondary floats, excess caption detail, and least relevant references. Preserve conditions, statistical denominators and limitations. Never reduce fonts/margins/spacing below the supplied class defaults. If quality falls, root will preserve the prior committed version and choose another edit. Checkers report fixes without editing manuscript text; root/writers apply them before the next build.
