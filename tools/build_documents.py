"""Build reported documents in a new private copy using authenticated SHAP assets.

Does not regenerate tables or edit reported numerical values. Private SHAP PNGs
are supplied separately; they are not included in the proposed GitHub payload.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from PIL import Image


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shap-figures',type=Path,required=True,help='Authorized private assets or a regenerated run/outputs/SHAP_FeatureWiz_RF folder')
    parser.add_argument('--name',required=True,help='New private document-build directory name')
    args=parser.parse_args();root=Path(__file__).resolve().parents[1]
    if Path(args.name).name!=args.name or args.name in {'.','..'}:parser.error('--name must be one directory name')
    manifest=json.loads((root/'PRIVATE_FIGURE_MANIFEST.json').read_text())
    figure_checks=[]
    for row in manifest['figures']:
        path=args.shap_figures/row['filename']
        byte_match=path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
        pixel_match=False
        if path.is_file() and not byte_match and 'rgba_sha256' in row:
            with Image.open(path) as picture:
                pixel_match=list(picture.size)==row['size'] and hashlib.sha256(picture.convert('RGBA').tobytes()).hexdigest()==row['rgba_sha256']
        if not (byte_match or pixel_match):
            parser.error('Private figure differs from reported reference: '+row['filename']+'. Compare numerical/raster evidence; do not silently replace a reported figure.')
        figure_checks.append({'filename':row['filename'],'verification':'byte-identical' if byte_match else 'pixel-identical; encoding/metadata differs'})
    for program in ['xelatex','biber','latexmk']:
        if not shutil.which(program):parser.error('Required TeX tool is not installed/on PATH: '+program)
    dest=root/'document_builds'/args.name;dest.mkdir(parents=True,exist_ok=False)
    for directory in ['writing','paper']:shutil.copytree(root/directory,dest/directory)
    shutil.copy2(root/'.latexmkrc',dest/'.latexmkrc')
    figures=dest/'outputs/SHAP_FeatureWiz_RF';figures.mkdir(parents=True)
    for row in manifest['figures']:shutil.copy2(args.shap_figures/row['filename'],figures/row['filename'])
    (dest/'writing/out').mkdir(exist_ok=True)
    env=dict(os.environ,PYTHONIOENCODING='utf-8')
    if os.name=='nt' and Path(r'C:\Program Files\Git\usr\bin').is_dir():env['PATH']=r'C:\Program Files\Git\usr\bin;'+env['PATH']
    records=[]
    commands=[([sys.executable,str(dest/'writing/completion_qa/build_thesis.py')],dest,'thesis'),
              (['latexmk','-pdf','./paper/main.tex'],dest,'paper')]
    for command,cwd,label in commands:
        with (dest/f'{label}_build.log').open('w',encoding='utf-8') as log:
            result=subprocess.run(command,cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT)
        records.append({'document':label,'exit_code':result.returncode,'command':command})
        (dest/'build_status.json').write_text(json.dumps({'scope':'Reported numerical text/tables preserved; private figure identity checked; compilation only, not model retraining','figure_hashes_verified':True,'figure_checks':figure_checks,'steps':records},indent=2))
        if result.returncode:raise SystemExit(result.returncode)
    print(dest)


if __name__=='__main__':main()
