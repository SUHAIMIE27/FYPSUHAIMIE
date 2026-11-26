# Issues and working decisions

1. The requested journal name was left as `<<JOURNAL NAME>>`. The supplied template is the generic IEEE Transactions and Journals color template, not a journal-specific variant. Use the supplied class unchanged and label the manuscript as a journal submission draft. No journal-specific acceptance or submission readiness is claimed. A journal name and any additional journal instructions remain an author decision.
2. The repository already contains extensive staged and unstaged user work. Iteration commits will include only `paper/` paths, leaving the existing index and writing sources intact.
3. The source begins with a cleaned dataset and does not establish original provenance, label verification or transformer-level independence. These limitations must be retained.
4. The dashboard is a local HTML artifact, with individual execution pages, because it monitors local files. It will not publish report content externally.

## Resolved implementation issues

5. The supplied generic web header and author-paragraph construction overflowed even in the template probe. A documented compatibility package repairs the header and author paragraph without changing geometry, font sizes, spacing or original class/style files.
6. MiKTeX lacked the official `IEEEtran.bst`; an unchanged copy was downloaded from the CTAN IEEEtran distribution into `paper/`. The installed Git Perl supplies latexmk's runtime. Interactive installation is disabled in the build configuration. MiKTeX cache access required the environment's native approval mechanism for PDF checks.
7. The first rendered draft orphaned the Discussion heading. A normal page break keeps it with its opening text while preserving seven pages. Conventional matched-row best accuracies are highlighted and the caption explains the highlight.
8. The saved original A4 MLP summary differs from a later fold-level statistical rerun. The paper discloses both and does not infer a cause or combine them to make an MLP significance claim. This source discrepancy remains a disclosed evidence limit.

## Final disposition

No unresolved issue blocks the supplied-template paper, its compilation or its checks. Journal selection and author/submission metadata remain author decisions before an actual submission. All source limitations are disclosed in the manuscript and final report. No external submission has been made.

## 2026-11-27 source revalidation

The current source predates this execution with 19 differences from the historical manifest: six Chapter 4 section introductions/framing paragraphs and 13 generated build/QA files. No numerical result table or methods chapter changed. `audit/source_drift_20261127.json` records both hashes for each difference; `source_hashes_original.json` preserves the historical baseline. The refreshed `source_hashes.json` records all 338 current files before this execution edits anything. All subsequent preservation checks compare against this execution baseline. Only copies under `paper/source_snapshot` and claim line references were refreshed. No writing file was modified.
