"""Read-only source/input integrity and interpreter import check; standard library only."""
from pathlib import Path
import argparse
import ast
import collections
import csv
import hashlib
import json
import subprocess


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--dataset',type=Path,required=True)
    parser.add_argument('--environments',type=Path,required=True)
    args=parser.parse_args();root=args.root.resolve();checks=[]
    manifest=json.loads((root/'SOURCE_MANIFEST.json').read_text())
    for row in manifest['scientific_sources']:
        p=root/row['path'];checks.append({'check':row['path']+' normalized-LF identity','pass':p.is_file() and hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==row['sha256_normalized_lf']})
        if p.exists():ast.parse(p.read_text(encoding='utf-8-sig'))
    data=args.dataset.resolve()
    checks.append({'check':'Exact private input SHA-256','pass':data.is_file() and hashlib.sha256(data.read_bytes()).hexdigest()==manifest['dataset_sha256']})
    if data.is_file():
        with data.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
        counts=collections.Counter(r['Fault_Class'] for r in rows)
        checks.append({'check':'1962 rows, 10 columns, seven expected class counts','pass':len(rows)==1962 and len(rows[0])==10 and counts==dict(Normal=707,PD=111,D1=273,D2=221,T1=107,T2=108,T3=435)})
    config=json.loads(args.environments.read_text(encoding='utf-8-sig'))
    modules={'baseline':['numpy','pandas','scipy','sklearn'],'featurewiz':['numpy','pandas','featurewiz','xgboost'],
             'mljar':['numpy','pandas','supervised.automl','xgboost','lightgbm'],'analysis':['numpy','pandas','sklearn','shap','matplotlib','openpyxl']}
    for role,imports in modules.items():
        executable=Path(config[role]);executable=executable if executable.is_absolute() else root/executable
        command=[str(executable),'-c','import importlib; '+ '; '.join(f'importlib.import_module({m!r})' for m in imports)]
        result=subprocess.run(command,capture_output=True,text=True,errors='replace')
        checks.append({'check':role+' required imports','pass':result.returncode==0,'error':result.stderr[-1000:] if result.returncode else ''})
        result=subprocess.run([str(executable),'-m','pip','check'],capture_output=True,text=True,errors='replace')
        checks.append({'check':role+' pip check','pass':result.returncode==0,'detail':result.stdout.strip()})
    print(json.dumps({'scope':'Integrity/import checks; not full training reproduction','checks':checks,'all_pass':all(c['pass'] for c in checks)},indent=2))
    raise SystemExit(0 if all(c['pass'] for c in checks) else 1)


if __name__=='__main__':main()
