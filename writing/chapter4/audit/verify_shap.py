from pathlib import Path
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[3]
O=ROOT/'outputs'; S=O/'SHAP_FeatureWiz_RF'
g=pd.read_csv(S/'global_shap_importance.csv'); c=pd.read_csv(S/'class_specific_shap_importance.csv'); f=pd.read_csv(S/'feature_family_shap_importance.csv'); l=pd.read_csv(S/'local_shap_cases.csv'); ls=pd.read_csv(S/'local_case_summary.csv'); folds=pd.read_csv(S/'shap_fold_summary.csv'); sel=pd.read_csv(O/'A5_FeatureWiz_features_by_fold.csv'); oof=pd.read_csv(O/'A5_FeatureWiz_RF_OOF_predictions.csv')
checks=[]
def check(name,condition):
 checks.append(dict(check=name,passed=bool(condition)))
 assert condition,name
check('651 global features and 4557 class output feature rows',len(g)==651 and len(c)==651*7)
check('1962 held out observations in fold summary',folds.Test_Samples.sum()==1962)
check('selected counts match original selections',np.array_equal(folds.Selected_Features,sel.groupby('Fold').size().values))
check('global equals mean over seven class outputs',np.allclose(g.set_index('Feature').Mean_Abs_SHAP_All_OOF.sort_index(),c.groupby('Feature').Mean_Abs_SHAP_All_OOF.mean().sort_index(),atol=1e-14))
check('selected fold counts match source',np.array_equal(g.Selected_Folds,sel.groupby('Feature').Fold.nunique().reindex(g.Feature,fill_value=0).to_numpy()))
check('family totals match individual features',np.allclose(f.set_index('Feature_Family').Mean_Abs_SHAP_All_OOF.sort_index(),g.groupby('Feature_Family').Mean_Abs_SHAP_All_OOF.sum().sort_index(),atol=1e-14))
check('family relative shares recalculate',np.allclose(f.Relative_Contribution,f.Mean_Abs_SHAP_All_OOF/f.Mean_Abs_SHAP_All_OOF.sum(),atol=1e-14))
check('local absolute values equal absolute signed values',np.allclose(l.Abs_SHAP,l.SHAP_Value.abs()))
check('seven local explanations with fifteen features each',len(l)==105 and l.groupby(['Case_Type','Explained_Class']).size().eq(15).all())
for _,row in ls.iterrows():
 ref=oof.set_index('Row_Index').loc[row.Row_Index]
 check('OOF case metadata: '+row.Case_Type+'/'+row.Explained_Class,all(row[k]==ref[k] for k in ['Sample_ID','Fold','True_Class','Predicted_Class','Prediction_Confidence','True_Class_Probability']))
 check('local figure exists: '+row.Case_Type+'/'+row.Explained_Class,(S/Path(row.Plot_File.replace(chr(92),'/')).name).is_file())
# Reconstruct only data-derived local feature values, no training/output script execution.
df=pd.read_csv(ROOT/'data/DGA_clean_combined_1962.csv'); gases=['H2_ppm','CH4_ppm','C2H6_ppm','C2H4_ppm','C2H2_ppm']; df['Total_5Gas']=df[gases].sum(axis=1)
for gas in gases: df[gas.replace('_ppm','_share')]=(df[gas]/df.Total_5Gas.replace(0,np.nan)).replace([np.inf,-np.inf],np.nan).fillna(0)
def feature_value(row):
 feature=row.Feature; idx=int(row.Row_Index)
 for op in ['__PLUS__','__MINUS__','__ABSDIFF__','__DIV__','__MUL__']:
  if op in feature:
   left,right=feature.split(op); a,b=float(df.loc[idx,left]),float(df.loc[idx,right])
   if op=='__PLUS__': return a+b
   if op=='__MINUS__': return a-b
   if op=='__ABSDIFF__': return abs(a-b)
   if op=='__DIV__': return a/b if abs(b)>1e-8 else 0
   if op=='__MUL__': return a*b
 return float(df.loc[idx,feature])
check('local feature values match actual data expansion',all(np.isclose(row.Feature_Value,feature_value(row),rtol=1e-10,atol=1e-10) for _,row in l.iterrows()))
for sheet,original,keys in [('Global SHAP',g,['Feature']),('Class SHAP',c,['Class','Feature'])]:
 b=pd.read_excel(O/'FINAL_RESULTS/FYP_Final_Results_Tables.xlsx',sheet_name=sheet); j=b.merge(original,on=keys,suffixes=('_book','_source'),validate='one_to_one'); check(sheet+' workbook all rows traced',len(j)==len(b))
 for col in b.columns:
  if col in keys: continue
  left,right=j[col+'_book'],j[col+'_source']; check(sheet+' workbook '+col,np.allclose(left,right,atol=1e-14) if pd.api.types.is_numeric_dtype(left) else left.equals(right))
report=dict(checks=checks,scope='Saved aggregate and local evidence. Full SHAP arrays and RF model objects absent. No additivity or full SHAP recomputation claimed.')
(Path(__file__).parent/'shap_verification.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
print(c[c.Class_Rank.eq(1)].to_string(index=False))
