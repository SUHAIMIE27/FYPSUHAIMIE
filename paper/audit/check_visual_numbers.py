"""Read-only comparison of publication tables and figure inputs with FYP data."""
import csv, hashlib, json, re
from pathlib import Path

P = Path(__file__).resolve().parents[1]
R = P.parent

def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

checks = {}
data = rows(P/'evidence/Table_1_A1_to_A5_Model_Performance.csv')
reps = list(dict.fromkeys(r['Representation'] for r in data))
performance = (P/'tables/performance.tex').read_text()
for model, short in [('Random Forest','RF'),('SVM-RBF','SVM-RBF'),('Decision Tree','Decision Tree'),('kNN','kNN'),('MLP','MLP')]:
    line = next(line for line in performance.splitlines() if line.startswith(short+' &'))
    got = re.findall(r'-?\d+\.\d+', line)
    want = [f'{float(next(r for r in data if r["Model"]==model and r["Representation"]==rep)[key]):.4f}' for rep in reps for key in ['Macro_F1_Mean','Macro_F1_SD']]
    checks['performance_'+short] = got == want

shap = rows(P/'evidence/Table_7_Top_SHAP_Features.csv')[:5]
lines = [line for line in (P/'tables/shap.tex').read_text().splitlines() if re.search(r' & (9|10) & ', line)]
checks['shap_5_values_and_selected_folds'] = all(re.findall(r' & (\d+) & (\d+\.\d+)', line)[0] == (r['Selected_Folds'],f'{float(r["Mean_Abs_SHAP_All_OOF"]):.6f}') for line,r in zip(lines,shap)) and len(lines)==5
cm = rows(P/'evidence/A5_FeatureWiz_RF_confusion_matrix.csv')
labels = list(cm[0])[1:]
matrix = [[int(row[k]) for k in labels] for row in cm]
checks['confusion_total'] = sum(map(sum,matrix)) == 1962
checks['confusion_correct'] = sum(matrix[i][i] for i in range(7)) == 1681
checks['confusion_error_caption'] = matrix[1][0]==56 and matrix[4][4]==55 and sum(matrix[4])==107
for paper, source in [('selection','stability'),('statistics','statistics'),('conventional','conventional')]:
    current=(P/f'tables/{paper}.tex').read_text()
    original=(R/f'writing/chapter4/tables/{source}.tex').read_text()
    data_rows=[line for line in current.splitlines() if ' & ' in line][1:]
    source_rows=[line for line in original.splitlines() if ' & ' in line][1:]
    checks[paper+'_rows_match_current_writing'] = all(re.findall(r'-?\d+(?:\.\d+)?', a)==re.findall(r'-?\d+(?:\.\d+)?', b)[:len(re.findall(r'-?\d+(?:\.\d+)?',a))] for a,b in zip(data_rows,source_rows)) and len(data_rows)==len(source_rows)
for name in ['Table_1_A1_to_A5_Model_Performance.csv','Table_7_Top_SHAP_Features.csv']:
    checks[name+'_matches_retained_source']=(P/'evidence'/name).read_bytes()==(R/'outputs/FINAL_RESULTS'/name).read_bytes()
checks['confusion_matches_retained_source']=(P/'evidence/A5_FeatureWiz_RF_confusion_matrix.csv').read_bytes()==(R/'outputs/A5_FeatureWiz_RF_confusion_matrix.csv').read_bytes()
template=Path(r'C:\Users\USER\Downloads\JBHI_LaTex_Template_f\IEEE-TJ-color-latex-template')
for name in ['ieeecolor.cls','generic.sty']:
    checks[name+'_matches_downloaded_template']=(P/name).read_bytes()==(template/name).read_bytes()
result={'checks':checks,'all_pass':all(checks.values()),'performance_cells':60,'shap_magnitudes':5,'confusion_total':sum(map(sum,matrix)),'confusion_diagonal':sum(matrix[i][i] for i in range(7)),'pdf_sha256':hashlib.sha256((P/'main.pdf').read_bytes()).hexdigest()}
(P/'audit/visual_numeric_checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
raise SystemExit(0 if result['all_pass'] else 1)
