from pathlib import Path
from itertools import combinations
import json
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'outputs'
AUDIT = Path(__file__).resolve().parent
checks = []
def check(name, condition):
    checks.append({'check': name, 'pass': bool(condition)})
book = pd.ExcelFile(OUT / 'FINAL_RESULTS/FYP_Final_Results_Tables.xlsx')
for sheet, file in zip(book.sheet_names, sorted((OUT/'FINAL_RESULTS').glob('Table_*.csv'))):
    a, b = pd.read_excel(book, sheet), pd.read_csv(file)
    try:
        pd.testing.assert_frame_equal(a, b, check_dtype=False, atol=1e-12, rtol=1e-10)
        ok = True
    except AssertionError:
        ok = False
    check('Workbook matches CSV: '+sheet, ok)
sets, stats = {}, {}
universe = set(pd.read_csv(OUT/'A4_feature_names.csv').Feature)
check('A4 has 651 distinct names', len(universe)==651)
for method in ['FeatureWiz', 'MLJAR']:
    frame = pd.read_csv(OUT/f'A5_{method}_features_by_fold.csv')
    check(method+' no duplicated rows', not frame.duplicated().any())
    fs = {int(k): set(v.Feature) for k,v in frame.groupby('Fold')}
    sets[method] = fs
    check(method+' ten folds',set(fs)==set(range(1,11)))
    check(method+' all features in A4',set.union(*fs.values())<=universe)
    counts=[len(v) for v in fs.values()]
    jac=[len(a&b)/len(a|b) for a,b in combinations(fs.values(),2)]
    freq=frame.groupby('Feature').size()
    stats[method]=dict(counts=counts,mean=float(np.mean(counts)),sd=float(np.std(counts,ddof=1)),mean_jaccard=float(np.mean(jac)),sd_jaccard=float(np.std(jac,ddof=1)),intersection=sorted(set.intersection(*fs.values())),union=sorted(set.union(*fs.values())),at_least_eight=int((freq>=8).sum()),mean_reduction_percent=float((1-np.mean(counts)/651)*100))
    saved=pd.read_csv(OUT/'Feature_Selection_Stability_Summary.csv').set_index('Method').loc[method]
    for field,value in [('Mean_Selected_Features',np.mean(counts)),('SD_Selected_Features',np.std(counts,ddof=1)),('Mean_Jaccard',np.mean(jac)),('SD_Jaccard',np.std(jac,ddof=1)),('Union_Across_10_Folds',len(stats[method]['union'])),('Intersection_All_10_Folds',len(stats[method]['intersection']))]:
        check(method+' recomputed '+field,np.isclose(saved[field],value))
    savedfreq=pd.read_csv(OUT/f'A5_{method}_feature_stability.csv').set_index('Feature').Selected_Folds
    check(method+' feature frequencies',savedfreq.sort_index().equals(freq.sort_index()))
    folds=pd.read_csv(OUT/f'A5_{method}_fold_results.csv')
    check(method+' counts match fold results',all(int(row.Selected_Features)==len(fs[int(row.Fold)]) for _,row in folds.iterrows()))
    if method=='MLJAR':
        for fold,selected in fs.items():
            dropped=json.loads((OUT/f'MLJAR_nested_cv_work/fold_{fold}/drop_features.json').read_text())
            if isinstance(dropped,dict):
                dropped=dropped.get('drop_features',dropped.get('features',[]))
            check(f'MLJAR fold {fold} matches drop JSON',selected==universe-set(dropped))
same=[]
saved=pd.read_csv(OUT/'FeatureWiz_MLJAR_SameFold_Jaccard.csv').set_index('Fold')
for fold in range(1,11):
    a,b=sets['FeatureWiz'][fold],sets['MLJAR'][fold]
    row=dict(fold=fold,fw=len(a),mljar=len(b),intersection=len(a&b),union=len(a|b),jaccard=len(a&b)/len(a|b))
    same.append(row)
    check(f'Same-fold Jaccard {fold}',np.isclose(saved.loc[fold,'Jaccard'],row['jaccard']))
f,m=set(stats['FeatureWiz']['union']),set(stats['MLJAR']['union'])
d=pd.read_csv(ROOT/'data/DGA_clean_combined_1962.csv')
gas=['H2_ppm','CH4_ppm','C2H6_ppm','C2H4_ppm','C2H2_ppm']
report=dict(checks=checks,methods=stats,same_fold=same,mean_cross_method_jaccard=float(np.mean([x['jaccard'] for x in same])),union_overlap=dict(shared=len(f&m),fw_only=len(f-m),mljar_only=len(m-f),neither=len(universe-f-m)),stable_shared=sorted(set(stats['FeatureWiz']['intersection'])&set(stats['MLJAR']['intersection'])),data=dict(shape=list(d.shape),columns=list(d.columns),class_counts=d.Fault_Class.value_counts().to_dict(),duplicates_all=int(d.duplicated().sum()),duplicate_gases=int(d.duplicated(gas).sum()),duplicate_gases_and_label=int(d.duplicated(gas+['Fault_Class']).sum()),missing=int(d.isna().sum().sum())))
(AUDIT/'selection_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='methods'},indent=2))
print('Failed checks:',[c for c in checks if not c['pass']])
# Directly reconstruct A4 using only function definitions from the original source.
import ast
source = ast.parse((ROOT/'src/09_a4_feature_expansion.py').read_text())
functions = [n for n in source.body if isinstance(n, ast.FunctionDef)]
namespace = dict(np=np, pd=pd, combinations=combinations)
exec(compile(ast.Module(body=functions, type_ignores=[]), '<original expansion functions>', 'exec'), namespace)
expanded_data = d.copy()
expanded_data['Total_5Gas'] = expanded_data[gas].sum(axis=1)
shares = [g.replace('_ppm', '_share') for g in gas]
for g, share in zip(gas, shares):
    expanded_data[share] = (expanded_data[g]/expanded_data.Total_5Gas.replace(0,np.nan)).fillna(0)
base = gas + ['Ratio_CH4_H2','Ratio_C2H2_C2H4','Ratio_C2H4_C2H6','Total_5Gas'] + shares
x = namespace['expand_features'](expanded_data, base)
check('A4 reconstructed shape is 1962 by 651', x.shape == (1962,651))
check('A4 names match saved names in order', x.columns.tolist() == pd.read_csv(OUT/'A4_feature_names.csv').Feature.tolist())
check('Reconstructed A4 has no missing/infinite values', not x.isna().any().any() and not np.isinf(x.to_numpy()).any())
report['expansion'] = dict(shape=list(x.shape), exact_duplicate_columns=int(x.T.duplicated().sum()),operator_counts=pd.Series(['base' if '__' not in c else c.split('__')[1] for c in x]).value_counts().to_dict())
(AUDIT/'selection_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('Expansion checks:', checks[-3:])
