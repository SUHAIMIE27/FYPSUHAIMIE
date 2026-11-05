"""Place reviewed floats after their first textual callout, once."""
from pathlib import Path
root=Path(__file__).resolve().parent
path=root/'section_results.tex'
text=path.read_text(encoding='utf-8')
for marker, insertion in [
    ('Random Forest macro-F1 rose',r'\input{tables/performance}'+'\n\n'),
    ('The original A4 MLP performance summary',r'\input{tables/statistics}'+'\n\n'),
    ('Similar subset counts did not imply',r'\input{tables/selection}'+'\n\n'),
    ('T1 had the lowest class-specific',r'''\begin{figure}[!hb]
\centering
\includegraphics[width=\columnwidth]{figures/confusion_matrix.pdf}
\caption{Pooled held-out FeatureWiz--Random Forest confusion counts for 1,962 observations in ten stratified folds. Rows are reference labels, columns are predictions, and all cells show counts. The largest directional confusion is D2 predicted as D1 (56 observations); T1 recall is 55/107. Darker shading indicates larger counts.}
\label{fig:confusion}
\end{figure}

'''),
    ('Rogers resolved 615',r'\input{tables/conventional}'+'\n\n'),
    ('Safe-ratio constructions accounted',r'\input{tables/shap}'+'\n\n'),
]:
    guard=r'\label{fig:confusion}' if 'fig:confusion' in insertion else insertion.strip()
    if guard not in text:text=text.replace(marker,insertion+marker,1)
path.write_text(text,encoding='utf-8')
print('Float integration complete.')
