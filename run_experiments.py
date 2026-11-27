"""Run byte-preserved scientific scripts in a NEW workspace with private input.

No reference result, retained selection, API credential, or previous model is
copied into a fresh run. Scientific arguments remain in the original scripts.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time

DATA_SHA='f3c573edeb4b7bff2deb09f07a9908333f2e4347b819c88db8834355d8c11ba0'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--environments',type=Path,required=True)
    parser.add_argument('--dataset',type=Path,required=True,help='Privately supplied authorized exact input CSV')
    parser.add_argument('--name',required=True,help='New output directory name; existing directories are never reused')
    parser.add_argument('--through',type=int,choices=range(1,23),default=22)
    args=parser.parse_args()
    if Path(args.name).name!=args.name or args.name in {'.','..'}:parser.error('--name must be one directory name')
    root=Path(__file__).resolve().parent
    data=args.dataset.expanduser().resolve()
    if not data.is_file():parser.error('Private dataset not found; see data/README.md')
    if hashlib.sha256(data.read_bytes()).hexdigest()!=DATA_SHA:parser.error('Dataset checksum differs; refusing to represent a substitute as manuscript replication')
    config=json.loads(args.environments.read_text(encoding='utf-8-sig'))
    roles={n:'baseline' if n<=9 or n==14 else 'featurewiz' if n<=11 else 'mljar' if n<=13 else 'analysis' for n in range(1,23)}
    active=sorted({roles[n] for n in range(1,args.through+1)})
    for role in active:
        path=Path(config[role]).expanduser()
        path=path if path.is_absolute() else root/path
        if not path.is_file():parser.error(f'{role}: configured Python executable does not exist')
        config[role]=str(path.resolve())
    manifest=json.loads((root/'SOURCE_MANIFEST.json').read_text(encoding='utf-8'))
    for row in manifest['scientific_sources']:
        path=root/row['path']
        if not path.is_file() or hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=row['sha256_normalized_lf']:
            parser.error(f'Scientific source checksum changed: {row["path"]}; review and regenerate a versioned manifest before claiming replication')
    dest=root/'runs'/args.name
    dest.mkdir(parents=True,exist_ok=False)
    (dest/'src').mkdir();(dest/'data').mkdir();(dest/'outputs').mkdir();(dest/'logs').mkdir()
    for row in manifest['scientific_sources']:shutil.copy2(root/row['path'],dest/row['path'])
    shutil.copy2(data,dest/'data/DGA_clean_combined_1962.csv')
    state={'started':datetime.now(timezone.utc).isoformat(),'status':'running','stages':[],
           'scope':'Fresh workspace, private exact input, no historical outputs substituted',
           'platform':platform.platform(),'logical_cpus':os.cpu_count(),'dataset_sha256':DATA_SHA,
           'native_thread_environment':{k:os.environ.get(k) for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']}}
    def save():(dest/'execution.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
    save()
    env=dict(os.environ,PYTHONIOENCODING='utf-8',PYTHONUNBUFFERED='1',MPLBACKEND='Agg')
    try:
        for role in active:
            for arguments,label in [(['--version'],'python'),(['-m','pip','freeze'],'freeze'),(['-m','pip','check'],'pip_check')]:
                result=subprocess.run([config[role],*arguments],capture_output=True,text=True,errors='replace')
                (dest/f'{role}_{label}.txt').write_text(result.stdout+result.stderr,encoding='utf-8')
                if result.returncode:raise RuntimeError(f'{role} {label} failed; inspect the saved log')
        for n in range(1,args.through+1):
            script=next((dest/'src').glob(f'{n:02d}_*.py'))
            stage={'script':script.name,'environment':roles[n],'status':'running'}
            state['stages'].append(stage);save();print('Running',script.name,flush=True)
            start=time.monotonic()
            with (dest/'logs'/f'{script.stem}.log').open('w',encoding='utf-8') as log:
                result=subprocess.run([config[roles[n]],str(script)],cwd=dest,env=env,stdout=log,stderr=subprocess.STDOUT)
            stage.update(exit_code=result.returncode,seconds=round(time.monotonic()-start,3),status='completed' if result.returncode==0 else 'failed');save()
            if result.returncode:raise RuntimeError(f'{script.name} failed; dependent stages were not executed')
        state['status']='completed' if args.through==22 else 'partial_requested'
    except (Exception,KeyboardInterrupt) as exc:
        state.update(status='incomplete',error=str(exc));raise
    finally:
        state['updated']=datetime.now(timezone.utc).isoformat();save()


if __name__=='__main__':main()
