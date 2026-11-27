from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon,ttest_rel,binomtest
from sklearn.metrics import accuracy_score,f1_score,classification_report,confusion_matrix
R=Path.cwd(); O=R/'outputs'; H=R/'writing/chapter4/audit'; C=[]
def rd(p): return pd.read_csv(O/p)
def eq(a,b): return bool(np.allclose(a,b,rtol=1e-10,atol=0,equal_nan=True))
def ck(n,b,d=''): C.append(dict(check=n,passed=bool(b),detail=d))
def holm(p):
 p=np.array(p); j=np.argsort(p); q=np.empty(len(p)); q[j]=np.minimum(1,np.maximum.accumulate(p[j]*(len(p)-np.arange(len(p))))); return q
B=pd.ExcelFile(O/'FINAL_RESULTS/FYP_Final_Results_Tables.xlsx'); W={}
for s,p in zip(B.sheet_names,sorted((O/'FINAL_RESULTS').glob('Table_*.csv'))):
 a=pd.read_excel(B,sheet_name=s); b=pd.read_csv(p); W[s]=dict(rows=len(a),csv=p.name)
 try: pd.testing.assert_frame_equal(a,b,check_dtype=False,check_exact=False,rtol=1e-10,atol=1e-12); ck('Workbook '+s,True)
 except AssertionError as e: ck('Workbook '+s,False,str(e))
T=rd('FINAL_RESULTS/Table_1_A1_to_A5_Model_Performance.csv'); F={}
for name in ['FeatureWiz','MLJAR']:
 F[name]=rd('A5_'+name+'_fold_results.csv')
 for model,g in F[name].groupby('Model'):
  t=T[(T.Representation=='A5 - '+name)&(T.Model==model)].iloc[0]
  ck(name+' '+model+' 10 folds',sorted(g.Fold)==list(range(1,11)))
  for m in ['Accuracy','Macro_F1']:
   ck(name+' '+model+' '+m,eq([g[m].mean(),g[m].std(ddof=1)],[t[m+'_Mean'],t[m+'_SD']]))
Q={}
for p,f in [('A1','A1_RF_out_of_fold_predictions.csv'),('A2','A2_RF_out_of_fold_predictions.csv'),('A3','A3_RF_out_of_fold_predictions.csv'),('A5_FeatureWiz','A5_FeatureWiz_RF_OOF_predictions.csv')]:
 d=rd(f); y=d.True_Class if 'True_Class' in d else d.Actual; z=d.Predicted_Class if 'Predicted_Class' in d else d.Predicted
 report=classification_report(y,z,output_dict=True,zero_division=0)
 Q[p]=dict(n=len(d),correct=int((y==z).sum()),accuracy=accuracy_score(y,z),macro_f1=f1_score(y,z,average='macro'),report=report)
 cr=rd(p+'_RF_classification_report.csv'); cr=cr.set_index(cr.columns[0])
 for label in sorted(y.unique()):
  ck(p+' class '+label,eq([report[label][c] for c in ['precision','recall','f1-score','support']],cr.loc[label,['precision','recall','f1-score','support']].to_numpy(dtype=float)))
 cm=rd(p+'_RF_confusion_matrix.csv'); cm=cm.set_index(cm.columns[0]); ck(p+' confusion',eq(confusion_matrix(y,z,labels=list(cm.columns)),cm.to_numpy()))
 if 'Fold' in d:
  ck('OOF IDs unique',d.Sample_ID.nunique()==len(d))
  for fold,g in d.groupby('Fold'):
   v=F['FeatureWiz']; v=v[(v.Model=='Random Forest')&(v.Fold==fold)].iloc[0]
   ck('OOF fold '+str(fold),eq([accuracy_score(g.True_Class,g.Predicted_Class),f1_score(g.True_Class,g.Predicted_Class,average='macro')],[v.Accuracy,v.Macro_F1]))
F['A4']=rd('A4_fold_results_for_statistics.csv'); S=rd('A4_FeatureWiz_MLJAR_statistical_comparison.csv'); pw=[]; pt=[]
for _,r in S.iterrows():
 a=F[r.Representation_A]; a=a[a.Model==r.Model].sort_values('Fold').Macro_F1.to_numpy(); b=F[r.Representation_B]; b=b[b.Model==r.Model].sort_values('Fold').Macro_F1.to_numpy()
 w=wilcoxon(b,a,alternative='two-sided',zero_method='wilcox'); t=ttest_rel(b,a); pw.append(w.pvalue); pt.append(t.pvalue)
 ck('Statistics '+r.Model+' '+r.Representation_A+' '+r.Representation_B,eq([a.mean(),b.mean(),(b-a).mean(),(b-a).std(ddof=1),w.statistic,w.pvalue,t.statistic,t.pvalue],[r.Mean_A,r.Mean_B,r.Mean_Difference_B_minus_A,r.SD_Difference,r.Wilcoxon_Statistic,r.Wilcoxon_p,r.Paired_t_Statistic,r.Paired_t_p]))
ck('15 Wilcoxon Holm',eq(holm(pw),S.Wilcoxon_p_Holm)); ck('15 t Holm',eq(holm(pt),S.Paired_t_p_Holm))
D=[]
for model,g in F['A4'].groupby('Model'):
 t=T[(T.Representation=='A4 - Expanded features')&(T.Model==model)].iloc[0]
 D.append(dict(model=model,original_mean=t.Macro_F1_Mean,rerun_mean=g.Macro_F1.mean(),match=eq(t.Macro_F1_Mean,g.Macro_F1.mean())))
RF=rd('A5_FeatureWiz_RF_OOF_predictions.csv'); CS=rd('Conventional_vs_RF_summary.csv'); MC=rd('Conventional_vs_RF_McNemar.csv'); V=[]; ps=[]
fault=['PD','D1','D2','T1','T2','T3']; rogers=['Normal','PD','Discharge','T1','T2','T3']
for name,file,col in [('Duval Triangle 1','Duval_Triangle1_predictions.csv','Duval_Prediction'),('IEC 60599','IEC60599_predictions.csv','IEC60599_Prediction'),('Rogers Ratio Method','Rogers_Ratio_predictions.csv','Rogers_Prediction')]:
 d=rd(file).merge(RF[['Sample_ID','True_Class','Predicted_Class']],on='Sample_ID',validate='one_to_one')
 if name.startswith('Rogers'):
  d=d[d[col].isin(rogers)]; y=d.Reference_Class_Rogers; labels=rogers; z=d.Predicted_Class.replace({'D1':'Discharge','D2':'Discharge'})
 else:
  d=d[d.Reference_Class.isin(fault)&d[col].isin(fault)]; y=d.Reference_Class; labels=fault; z=d.Predicted_Class
 c=d[col]; x=c==y; q=z==y; counts=[int((x&q).sum()),int((~x&~q).sum()),int((~x&q).sum()),int((x&~q).sum())]
 pv=binomtest(min(counts[2:]),sum(counts[2:]),p=.5).pvalue; ps.append(pv)
 vals=[accuracy_score(y,c),accuracy_score(y,z),f1_score(y,c,labels=labels,average='macro',zero_division=0),f1_score(y,z,labels=labels,average='macro',zero_division=0)]
 s=CS[CS.Method==name].iloc[0]; m=MC[MC.Method==name].iloc[0]
 ck(name+' metrics',eq(vals,[s.Conventional_Accuracy,s.RF_Accuracy,s.Conventional_Macro_F1,s.RF_Macro_F1])); ck(name+' N',len(d)==s.N_Same_Cases==m.N)
 ck(name+' McNemar counts',eq(counts,[m.Both_Correct,m.Both_Wrong,m.RF_Correct_Conventional_Wrong,m.Conventional_Correct_RF_Wrong])); ck(name+' p',eq(pv,m.McNemar_Exact_p))
 V.append(dict(method=name,n=len(d),metrics=vals,counts=counts,p=pv))
ck('3 McNemar Holm',eq(holm(ps),MC.McNemar_p_Holm))
result=dict(checks=C,workbook=W,OOF=Q,A4_rerun_comparison=D,conventional=V)
(H/'performance_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('CHECKS',len(C),'FAILED',[c for c in C if not c['passed']]); print('WORKBOOK',W); print('OOF',{k:{a:b for a,b in v.items() if a!='report'} for k,v in Q.items()}); print('A4_RERUN',D)

