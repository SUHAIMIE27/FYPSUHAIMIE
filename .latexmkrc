# Keep all build products next to the selected manuscript, including when
# invoked as latexmk -pdf ./paper/main.tex from the repository root.
$do_cd = 1;
$pdflatex = 'pdflatex --disable-installer -interaction=nonstopmode -halt-on-error %O %S';
$bibtex = 'bibtex --disable-installer %O %S';
