# Supplied template specification (iteration 0)

Authority: `C:/Users/USER/Downloads/JBHI_LaTex_Template_f/IEEE-TJ-color-latex-template/main.tex`, `ieeecolor.cls`, and `generic.sty`, explicitly supplied for the JBHI paper. The supplied example selects `journal,twoside,web`; this exact class configuration is retained. The downloaded bundle contains the generic IEEE Transactions/Journals layout. The journal target is JBHI; no additional journal-specific layout rule is inferred beyond this supplied bundle. On 2026-11-27 the independent template reviewer compared the downloaded class and style byte-for-byte against the paper copies: both match. The class SHA-256 is `C7487D9130B5617874F8933911727834235855C9115D43E0589EDC9C9DADEDBB` and the style SHA-256 is `D9A5538427803AD2F6E3059ACFE72B24EE93392B4C40AC7C22D34DFD3C843B30`; `audit/check_visual_numbers.py` repeats this comparison by command.

## Measured geometry

Measurements come from `PROBE` records in `template_probe.log`; PDF size comes from `pdfinfo paper/template_probe.pdf`.

| Element | Template value |
|---|---|
| Paper | US Letter, 8.5 × 11 in; PDF 612 × 792 PostScript pt |
| TeX paper dimensions | 614.295 × 794.96999 TeX pt |
| Columns | Two |
| Text block | 43 pc × 58 pc = 516 × 696 TeX pt |
| Column width / gap | 21 pc / 1 pc = 252 / 12 TeX pt |
| Left margin, odd and even | 0.680 in (TeX offset `oddsidemargin=evensidemargin=-23.12692pt`) |
| Right margin | Approximately 0.680 in; class rounds the nominal equal side margin |
| Top margin parameter | −42 TeX pt; LaTeX adds its standard 1 in origin |
| Header height / separation | 6 / 18 TeX pt |
| Body top from physical edge | 54.27 TeX pt = approximately 0.751 in |
| Body bottom clearance | Approximately 44.70 TeX pt = 0.619 in |
| Footer separation | 0.4 in = 28.90755 TeX pt |
| Paragraph indent | 1 em = 10 TeX pt |
| Paragraph skip | 0 pt plus 0.89998 pt minus 0.45001 pt |

TeX points are 1/72.27 in; PDF/PostScript points are 1/72 in. Do not compare their numeric dimensions without conversion.

## Fonts, headings and spacing

| Element | Supplied class behavior |
|---|---|
| Body | Times (`ptm`), 10 pt, 12 pt baseline |
| Title | Helvetica/sans (`phv`), 24 pt, 28 pt baseline; blue in web mode; centered |
| Authors | Helvetica/sans, 11 pt, 13.4 pt baseline; centered |
| Abstract and index terms | Helvetica/sans bold, 9 pt, 10 pt baseline; bold italic labels |
| Abstract length | 150–250 words, one paragraph, self-contained; no references, footnotes, displayed equations or tables (example instructions, lines 40–65) |
| Keywords | Alphabetical, comma-separated |
| Main headings | Centered blue Helvetica, 10 pt/12 pt, small-cap request; Roman section numbers |
| Main heading spacing | Before 3 ex plus 1.5 ex minus 1.5 ex; after 0.7 ex plus 1 ex |
| Subheadings | Left aligned italic Helvetica, 10 pt/12 pt; lettered |
| Subheading spacing | Before 3.5 ex plus 1.5 ex minus 1.5 ex; after 0.7 ex plus 0.5 ex |
| Subsubheadings | Indented, italic Helvetica 9 pt/11 pt; run in |
| Footnotes and references | 8 pt/9 pt; reference list uses numbered bracket labels |
| Figure caption | Below figure; `Fig. N.` label; Helvetica 8 pt (caption starts at 8/10 and inner footnotesize uses 8/9); multiline captions use hanging label |
| Table caption | Above table, centered `TABLE` plus Roman numeral and small-cap heading; Helvetica 8 pt |
| Table body | Class defaults to footnotesize 8 pt; `tablefont` is Helvetica 8 pt/10 pt |
| Plot/diagram labels | At least 8 pt at final print size, matching caption minimum |
| Equations | Consecutive Arabic numbers in parentheses, right aligned |
| Figure/table numbering | Arabic for figures; Roman for tables |

Default float separation is 12 pt plus 2.39996 minus 2.39996; float-to-text separation is 20.39996 pt plus 2.39996 minus 4.79993; in-text float separation is 12 pt plus 2.39996 minus 2.39996. Above-caption skip is 6 pt; below-caption skip is 0 pt. Preserve these defaults. No user-added spacing compression, font reduction, margin reduction, or negative vertical spacing is required.

## Citation and reference format

Use `cite` and `IEEEtran` BibTeX style: numeric bracket citations ordered by first citation, compressed ranges where appropriate; author initials and family names; article title in quotation marks; abbreviated italic venue; volume, issue, page range or article number, year and DOI where available. References must contain only cited records. The class's bibliography environment deliberately suppresses its own heading (class lines 3649–3653), so an explicit unnumbered `References` heading may be supplied immediately before `\bibliography` using the class heading style.

## Compatibility and unchanged assets

Copied `ieeecolor.cls`, `generic.sty`, and `logo.eps` are byte-identical to the supplied files. SHA-256:

- Class: `C7487D9130B5617874F8933911727834235855C9115D43E0589EDC9C9DADEDBB`.
- Generic style: `D9A5538427803AD2F6E3059ACFE72B24EE93392B4C40AC7C22D34DFD3C843B30`.
- Logo EPS: `E48D5B6389DDC42BEA7CFDC5E9115904371401BB5492C4AEB7F54C181817BDF3`.

The original supplied example log already reports a 295 pt overfull title-page header and a 22.5621 pt overfull vertical box. The unchanged probe reproduces the fault (301 pt horizontally and 16.5621 pt vertically). In `web` mode, class lines 3485–3488 force the EPS logo at scale 0.65 despite the generic style declaring a zero-width logo, and build a table wider than the text block. `paper_header.sty` expresses the same generic logo-free running header and 1 pt rule inside `textwidth`, with the same scriptsize sans font. It changes no text-block dimension, margin, body font, line spacing, caption, heading, or float setting. It contains no vertical-spacing hack. This fixes template defects that would otherwise violate the user's overfull-box requirement.

The class also inserts the separate notice `\centerline` into the still-open author paragraph, splitting a multiword author across its title construction and producing an overfull author box. `paper_header.sty` patches the journal branch of `\@maketitle` to end the author paragraph before this notice centerline. This retains the author font and centered alignment without spacing compression. The class advertises itself internally as `IEEEtran`, causing a benign class-name warning. The copied class is intentionally unchanged. Two benign pdfTeX color-stack warnings arise from the original caption macros; they do not represent undefined references or layout errors. Use `\hypersetup{hidelinks}` rather than the example's invalid `hidelinks=true`.

On this machine, `latexmk` needs `C:/Program Files/Git/usr/bin` prepended to `PATH` to locate the existing Perl. MiKTeX's on-demand installer can display a GUI; `pdflatex --disable-installer` avoids that prompt. No package or template substitution was needed for the probe.

## Compiled capacity probe

`template_probe.tex` contains clearly labeled synthetic typesetting text, not manuscript evidence. It compiles with pdfLaTeX and with `latexmk -pdf -interaction=nonstopmode -halt-on-error template_probe.tex` after the PATH adjustment. Final probe: 6 Letter pages, no overfull boxes. Pages 3–5 are uninterrupted body text: approximately 970 extracted words per full page (967, 973, 967 tokens including a short running header). Plan approximately 850–950 words per text-only page once headings and equations are present, and budget separately for figures, tables, title, abstract and references. This is an empirical capacity estimate, not a target to fill with redundant prose. The probe's first two pages include controlled title/caption material and an explicit page break, so they are excluded from body-capacity estimation.
