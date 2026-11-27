from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3]; C=R/'writing/chapter4'; O=R/'outputs'
sheets=pd.read_excel(O/'FINAL_RESULTS/FYP_Final_Results_Tables.xlsx',sheet_name=None)
def esc(x): return str(x).replace('&',r'\&').replace('%',r'\%').replace('_',r'\_\allowbreak{}')
def table(name,caption,label,headers,rows,spec=None,note=''):
    spec=spec or ('l'+'r'*(len(headers)-1))
    txt=r'\begin{table}[!htbp]'+'\n'+r'\centering\small'+'\n'+r'\caption{'+caption+'}\n'+r'\label{'+label+'}\n'+r'\begin{tabular}{'+spec+'}\n'+r'\toprule'+'\n'+' & '.join(headers)+r' \\'+'\n'+r'\midrule'+'\n'
    txt+='\n'.join(' & '.join(map(str,row))+r' \\' for row in rows)+'\n'+r'\bottomrule'+'\n'+r'\end{tabular}'+'\n'
    if note: txt+='\n'+r'\par\smallskip\begin{minipage}{0.98\linewidth}\footnotesize '+note+r'\end{minipage}'+'\n'
    txt+=r'\end{table}'+'\n';(C/'tables'/f'{name}.tex').write_text(txt,encoding='utf-8')
p=sheets['A1-A5 Performance']
# Each representation has a separate compact table for readable full reporting.
for i,(rep,df) in enumerate(p.groupby('Representation',sort=False),1):
    rows=[[esc(r.Model),f'{r.Accuracy_Mean:.4f} $\\pm$ {r.Accuracy_SD:.4f}',f'{r.Macro_F1_Mean:.4f} $\\pm$ {r.Macro_F1_SD:.4f}'] for r in df.itertuples()]
    table(f'performance_{i}',f'Classification performance: {esc(rep)}.',f'tab:ch4:perf{i}',['Classifier','Accuracy','Macro-F1'],rows,note='Mean $\\pm$ fold standard deviation. A1--A4 use the saved original summary; A5 uses the final workbook aggregation of fold records. These values are descriptive cross-validation results.')
s=sheets['FS Stability']
rows=[]
for r in s.itertuples(index=False):
    rows.append([r.Method,f'{r.Mean_Selected_Features:.1f} $\\pm$ {r.SD_Selected_Features:.2f}',f'{int(r.Min_Selected_Features)}--{int(r.Max_Selected_Features)}',f'{r.Mean_Jaccard:.4f}',str(int(r.Intersection_All_10_Folds)),str(int(r.Union_Across_10_Folds))])
table('stability','Feature selection size and within-method stability.','tab:ch4:stability',['Method','Features (mean $\\pm$ SD)','Range','$\\overline{J}$','Core','Union'],rows,spec='lrrrrr',note='Core is the intersection across all ten folds. The Jaccard mean uses all 45 distinct fold pairs; selected-feature SD is the sample SD.')
j=pd.read_csv(O/'FeatureWiz_MLJAR_SameFold_Jaccard.csv')
table('overlap','Selected-feature counts and between-method overlap on matching folds.','tab:ch4:overlap',['Fold','FeatureWiz','MLJAR','Intersection','Union','Jaccard'],[[int(r.Fold),int(r.FeatureWiz_Count),int(r.MLJAR_Count),int(r.Intersection),int(r.Union),f'{r.Jaccard:.4f}'] for r in j.itertuples()])
r=sheets['Per-Class RF']
table('per_class','Pooled out-of-fold FeatureWiz--Random Forest performance by class.','tab:ch4:class',['Class','Precision','Recall','F1','Support'],[[x.Class,f'{x.precision:.4f}',f'{x.recall:.4f}',f'{getattr(x,"_3"):.4f}',int(x.support)] for x in r.itertuples(index=False,name='ClassResult')])
g=sheets['Global SHAP'].head(10)
table('global_shap','Ten highest global mean absolute SHAP contributions.','tab:ch4:globalshap',['Feature','Folds','Mean $|\\mathrm{SHAP}|$'],[[r'\texttt{'+esc(r.Feature)+'}',int(r.Selected_Folds),f'{r.Mean_Abs_SHAP_All_OOF:.6f}'] for r in g.itertuples()],spec=r'p{0.70\linewidth}rr',note='Averages cover all held-out samples and all seven model outputs; features absent from a fold contribute zero. Feature names reproduce the saved output identifiers.')
cl=sheets['Class SHAP'];cl=cl[cl.Class_Rank==1]
table('class_shap','Highest-ranked feature for each class output.','tab:ch4:classshap',['Output','Feature','Mean $|\\mathrm{SHAP}|$'],[[r.Class,r'\texttt{'+esc(r.Feature)+'}',f'{r.Mean_Abs_SHAP_All_OOF:.6f}'] for r in cl.itertuples()],spec=r'lp{0.63\linewidth}r',note='Class-specific means are calculated across all held-out samples for the indicated class output, rather than only samples with that true class.')
f=pd.read_csv(O/'SHAP_FeatureWiz_RF/feature_family_shap_importance.csv')
table('shap_family','Global SHAP contribution by feature family.','tab:ch4:family',['Family','Summed mean $|\\mathrm{SHAP}|$','Share (\\%)'],[[r.Feature_Family,f'{r.Mean_Abs_SHAP_All_OOF:.6f}',f'{100*r.Relative_Contribution:.2f}'] for r in f.itertuples()])
loc=pd.read_csv(O/'SHAP_FeatureWiz_RF/local_case_summary.csv').drop_duplicates('Sample_ID')
table('local_cases','Selected held-out cases for local SHAP inspection.','tab:ch4:local',['Sample ID','Fold','True class','Prediction','Max. probability'],[[int(r.Sample_ID),int(r.Fold),r.True_Class,r.Predicted_Class,f'{r.Prediction_Confidence:.4f}'] for r in loc.itertuples()],note='Sample IDs and folds follow the saved diagnostic outputs. Probabilities are model probability estimates and have not been established as calibrated probabilities.')
st=sheets['Statistics'].iloc[:3]
table('statistics','Saved paired Random Forest macro-F1 comparisons.','tab:ch4:stats',['Comparison','Mean difference','Raw $p$','Holm $p$'],[[esc(r.Comparison),f'{r.Effect:.6f}',f'{r.Raw_p:.6f}',f'{r.Holm_Adjusted_p:.4f}'] for r in st.itertuples()],note='Wilcoxon signed-rank tests use ten paired fold scores. Differences are second method minus first. Holm correction covers 15 comparisons across five classifiers; this table displays only the Random Forest subset; folds have overlapping training sets, which limits inferential strength.')
conv=sheets['Conventional vs RF']
table('conventional','Comparison with conventional diagnoses on covered cases.','tab:ch4:conventional',['Method','$n$','Coverage','Conv. acc.','RF acc.'],[[esc(r.Method),int(r.N_Same_Cases),f'{r.Conventional_Coverage:.4f}',f'{r.Conventional_Accuracy:.4f}',f'{r.RF_Accuracy:.4f}'] for r in conv.itertuples()],note='Coverage denominators differ: Duval and IEC use 1,255 non-Normal records; Rogers uses all 1,962 records. Accuracy is conditional on each method producing a diagnosis. RF is evaluated on the same covered cases as the respective conventional method.')
# Plots derived only from saved numerical evidence.
plt.rcParams.update({'font.size':10,'savefig.bbox':'tight'})
fig,ax=plt.subplots(figsize=(7.4,3.6))
for model,df in p.groupby('Model',sort=False):
    ax.plot(range(len(df)),df.Macro_F1_Mean,marker='o',label=model)
ax.set_xticks(range(6),['A1','A2','A3','A4','A5\nFeatureWiz','A5\nMLJAR']);ax.set_ylabel('Mean macro-F1');ax.set_ylim(0.15,0.9);ax.legend(ncol=3,fontsize=8);ax.grid(axis='y',alpha=.25)
fig.savefig(C/'figures/performance_comparison.pdf');plt.close(fig)
fig,ax=plt.subplots(figsize=(7.4,3.3));ax.plot(j.Fold,j.FeatureWiz_Count,'o-',label='FeatureWiz');ax.plot(j.Fold,j.MLJAR_Count,'s-',label='MLJAR');ax.set(xlabel='Outer fold',ylabel='Selected features',xticks=list(range(1,11)));ax.legend();ax.grid(alpha=.2);fig.savefig(C/'figures/feature_counts.pdf');plt.close(fig)
cm=pd.read_csv(O/'A5_FeatureWiz_RF_confusion_matrix.csv',index_col=0)
fig,ax=plt.subplots(figsize=(6.5,5));im=ax.imshow(cm.values,cmap='Blues');ax.set_xticks(range(7),cm.columns);ax.set_yticks(range(7),cm.index);ax.set(xlabel='Predicted class',ylabel='True class')
for i in range(7):
    for k in range(7):ax.text(k,i,str(cm.iloc[i,k]),ha='center',va='center',color='white' if cm.iloc[i,k]>cm.values.max()/2 else 'black')
fig.colorbar(im,ax=ax,label='Records');fig.savefig(C/'figures/confusion_matrix.pdf');plt.close(fig)
# Preserve exact table source values for reviewer traceability.
(C/'audit/table_sources.json').write_text(json.dumps({k:v.to_dict('records') for k,v in sheets.items()},indent=2),encoding='utf-8')
print('Tables and three evidence-derived vector figures generated.')
