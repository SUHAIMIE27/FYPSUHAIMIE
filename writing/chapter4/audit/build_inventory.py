from pathlib import Path
import os,csv,hashlib,json,datetime
import pandas as pd
from PIL import Image
ROOT=Path(__file__).resolve().parents[3]
DEST=ROOT/'writing/chapter4/audit'
SKIP={'.git','.idea','node_modules','.venv','.venv312','.venv_mljar','.venv_shap','chapter4'}
rows=[]
for directory,dirs,files in os.walk(ROOT):
    dirs[:]=[d for d in dirs if d not in SKIP]
    for name in sorted(files):
        p=Path(directory)/name
        row=dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),detail='')
        try:
            if p.suffix.lower()=='.csv':
                df=pd.read_csv(p); row['detail']=json.dumps({'rows':len(df),'columns':list(df.columns)})
            elif p.suffix.lower() in {'.png','.jpg','.jpeg'}:
                with Image.open(p) as im: row['detail']=f'{im.width}x{im.height}; {im.mode}'
            elif p.suffix.lower()=='.xlsx' and not name.startswith('~$'):
                sheets=pd.read_excel(p,sheet_name=None)
                row['detail']=json.dumps({k:{'rows':len(v),'columns':list(v.columns)} for k,v in sheets.items()})
                if name=='FYP_Final_Results_Tables.xlsx':
                    (DEST/'workbook_contents.json').write_text(json.dumps({k:v.to_dict(orient='records') for k,v in sheets.items()},indent=2),encoding='utf-8')
        except Exception as exc: row['detail']=f'INSPECTION ERROR: {exc}'
        rows.append(row)
with (DEST/'evidence_inventory.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['path','bytes','sha256','detail']);w.writeheader();w.writerows(rows)
(DEST/'inventory_summary.md').write_text('# Evidence inventory\n\n'+f'{len(rows)} files inventoried with SHA-256 hashes, CSV dimensions/headers, workbook sheets and image dimensions. Dependency environments, node_modules, Git/IDE internals and generated chapter4 files excluded. Sources were read only.\n\nBuild: XeLaTeX, local fin-fyp/fin-common, Tahoma, biblatex APA/Biber. Existing build.sh specifies three XeLaTeX passes and one Biber pass with writing/out output.\n',encoding='utf-8')
print(f'Inventoried {len(rows)} files')
