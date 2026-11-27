"""Compare regenerated aggregate outputs to retained references without altering either."""
from pathlib import Path
import argparse
import collections
import csv
import math


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args();root=Path(__file__).resolve().parents[1];out=[]
    for reference in sorted((root/'reference_outputs').rglob('*.csv')):
        relative=reference.relative_to(root/'reference_outputs');target=args.run/'outputs'/relative
        if not target.exists():
            out.append({'Result/Parameter':str(relative),'Reported Result':'reference exists','Rerun Result':'missing','Difference':'not generated','Status':'NOT REPRODUCIBLE'});continue
        a,b=read(reference),read(target)
        if not a or not b:continue
        keys=[k for k in ['Representation','Fold','Model','Class','Feature','Method','Comparison','Test','Representation_A','Representation_B'] if k in a[0] and k in b[0]]
        def index(rows):
            candidate={tuple(r[k] for k in keys):r for r in rows} if keys else {}
            return candidate if len(candidate)==len(rows) else {(str(n),):r for n,r in enumerate(rows)}
        left,right=index(a),index(b)
        if set(left)!=set(right):
            out.append({'Result/Parameter':str(relative)+' row identifiers','Reported Result':len(left),'Rerun Result':len(right),'Difference':'identifier set differs','Status':'DIFFERENT'})
        for key in left.keys()&right.keys():
            for column in left[key].keys()&right[key].keys():
                try:x,y=float(left[key][column]),float(right[key][column])
                except (ValueError,TypeError):continue
                name=column.lower();is_p=name.endswith('_p') or '_p_' in name or 'p_value' in name
                match=(math.isnan(x) and math.isnan(y)) or math.isclose(x,y,rel_tol=1e-10,abs_tol=0 if is_p else 1e-12)
                status='MATCH' if match else 'MATCH WITH ROUNDING DIFFERENCE' if not is_p and math.isfinite(x) and math.isfinite(y) and round(x,4)==round(y,4) else 'DIFFERENT'
                out.append({'Result/Parameter':f'{relative} | {key} | {column}','Reported Result':x,'Rerun Result':y,'Difference':y-x,'Status':status})
    args.report.parent.mkdir(parents=True,exist_ok=True)
    with args.report.open('x',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['Result/Parameter','Reported Result','Rerun Result','Difference','Status']);writer.writeheader();writer.writerows(out)
    counts=collections.Counter(r['Status'] for r in out);print(dict(counts))
    raise SystemExit(1 if counts['DIFFERENT'] or counts['NOT REPRODUCIBLE'] else 0)


if __name__=='__main__':main()
