"""Copy evidence, record source hashes and generate publication assets from saved values."""
import csv, hashlib, json, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent

def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:return list(csv.DictReader(stream))

def prepare():
    for name in ['figures','tables','evidence','source_snapshot']:(ROOT/name).mkdir(exist_ok=True)
    manifest={str(p.relative_to(REPO)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in (REPO/'writing').rglob('*') if p.is_file()}
    target=ROOT/'source_hashes.json'
    if not target.exists():target.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    else:assert json.loads(target.read_text())==manifest,'writing source changed during conversion'
    for name in ['chap0.tex','chap1.tex','chap2.tex','chap3.tex','chap4.tex','chap5.tex','BibThesis.bib','main.tex']:
        shutil.copy2(REPO/'writing'/name,ROOT/'source_snapshot'/name)
    shutil.copytree(REPO/'writing/chapter4/sections',ROOT/'source_snapshot/chapter4/sections',dirs_exist_ok=True)
    shutil.copytree(REPO/'writing/chapter4/tables',ROOT/'source_snapshot/chapter4/tables',dirs_exist_ok=True)
    for name in ['Table_1_A1_to_A5_Model_Performance.csv','Table_3_Feature_Selection_Stability.csv','Table_5_Statistical_Significance.csv','Table_7_Top_SHAP_Features.csv']:
        shutil.copy2(REPO/'outputs/FINAL_RESULTS'/name,ROOT/'evidence'/name)
    for name in ['A5_FeatureWiz_RF_confusion_matrix.csv','A5_FeatureWiz_RF_classification_report.csv','fault_class_distribution.csv','A4_FeatureWiz_MLJAR_statistical_comparison.csv']:
        shutil.copy2(REPO/'outputs'/name,ROOT/'evidence'/name)
    data=rows(ROOT/'evidence/Table_1_A1_to_A5_Model_Performance.csv')
    models=['Random Forest','SVM-RBF','Decision Tree','kNN','MLP']
    reps=list(dict.fromkeys(x['Representation'] for x in data))
    text=r'''\begin{table*}[!t]
\caption{Macro-F1 across representations (1,962 observations; mean $\pm$ sample standard deviation over ten stratified held-out folds). Bold identifies the largest mean within each representation. These are descriptive comparisons, not confidence intervals. A1--A4 retain original summaries; A5 uses saved fold aggregation.}
\label{tab:performance}
\centering
\begin{tabular}{lcccccc}
\hline
Classifier & A1 (5) & A2 (8) & A3 (14) & A4 (651) & A5 FeatureWiz & A5 MLJAR \\
\hline
'''
    for model in models:
        vals=[]
        for rep in reps:
            row=next(x for x in data if x['Model']==model and x['Representation']==rep)
            val=f"{float(row['Macro_F1_Mean']):.4f} \\pm {float(row['Macro_F1_SD']):.4f}"
            vals.append('$'+('\\mathbf{'+val+'}' if model=='Random Forest' else val)+'$')
        text+=('RF' if model=='Random Forest' else model)+' & '+' & '.join(vals)+r' \\'+'\n'
    text+=r'\hline'+'\n'+r'\end{tabular}'+'\n'+r'\end{table*}'+'\n'
    (ROOT/'tables/performance.tex').write_text(text,encoding='utf-8')
    for source,out,label,caption in [
        ('stability','selection','tab:selection','Selection size and stability across ten outer training folds. Jaccard similarity averages the 45 distinct fold pairs; core and union count variables present in all or any folds. FeatureWiz used fewer variables with greater identifier stability.'),
        ('statistics','statistics','tab:statistics','Exploratory paired Random Forest macro-F1 comparisons over ten folds. Differences are second method minus first. Wilcoxon signed-rank tests use Holm correction over 15 comparisons across five classifiers. No displayed comparison is significant.'),
        ('conventional','conventional','tab:conventional','Conditional accuracy on resolved cases: implemented rules versus held-out FeatureWiz--Random Forest. Duval and IEC denominators are 1,255 non-Normal cases; Rogers uses 1,962 cases and merges D1/D2. Rows have different cohorts and taxonomies.'),
    ]:
        old=(REPO/'writing/chapter4/tables'/f'{source}.tex').read_text()
        if source=='stability':
            old=old.replace(r'\begin{tabular}{lrrrrr}',r'\begin{tabular}{lrrr}').replace('Method & Features (mean $\\pm$ SD) & Range & $\\overline{J}$ & Core & Union',r'Method & Count (mean $\pm$ SD) & Range & $\overline{J}$').replace(' & 16 & 228','').replace(' & 6 & 493','')
            caption='Selected-variable count and identifier stability over ten outer training folds. Counts report mean $\\pm$ sample standard deviation; $\\overline{J}$ averages Jaccard similarity across all 45 dependent fold pairs. No stability significance test was performed.'
        a=old.index(r'\begin{tabular}'); b=old.index(r'\end{tabular}')+len(r'\end{tabular}')
        tab=old[a:b].replace(r'\toprule',r'\hline').replace(r'\midrule',r'\hline').replace(r'\bottomrule',r'\hline')
        if source=='conventional':
            caption=caption.replace('Rows have different cohorts and taxonomies.','Bold marks the higher matched-row accuracy; rows have different cohorts and taxonomies.')
            for value in ['0.8058','0.8443','0.8650']:tab=tab.replace(value,r'\textbf{'+value+'}')
        (ROOT/'tables'/f'{out}.tex').write_text('\\begin{table}[!hb]\n\\caption{'+caption+'}\n\\label{'+label+'}\n\\centering\n'+tab+'\n\\end{table}\n')
    shap=rows(ROOT/'evidence/Table_7_Top_SHAP_Features.csv')
    print('SHAP evidence columns:',list(shap[0]))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    matrix=rows(ROOT/'evidence/A5_FeatureWiz_RF_confusion_matrix.csv')
    labels=list(matrix[0])[1:]
    values=np.array([[int(r[k]) for k in labels] for r in matrix])
    assert values.sum()==1962 and np.trace(values)==1681
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42})
    fig,ax=plt.subplots(figsize=(3.55,3.25),layout='constrained')
    ax.imshow(values,cmap='Blues',vmin=0,vmax=values.max())
    for i in range(7):
        for j in range(7):ax.text(j,i,str(values[i,j]),ha='center',va='center',fontsize=9,color='white' if values[i,j]>340 else 'black')
    ax.set_xticks(range(7),labels,fontsize=9);ax.set_yticks(range(7),labels,fontsize=9)
    ax.set_xlabel('Predicted class',fontsize=9);ax.set_ylabel('Reference class',fontsize=9)
    fig.savefig(ROOT/'figures/confusion_matrix.pdf');fig.savefig(ROOT/'figures/confusion_matrix.png',dpi=180);plt.close(fig)
    print('Source files hashed:',len(manifest),'assets generated; confusion matrix counts checked.')
if __name__=='__main__':prepare()
