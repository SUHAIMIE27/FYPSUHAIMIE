"""Compile the synchronized IEEE journal and copy the exact named submission PDF.

Does not train models, update scientific tables, edit thesis sources or use Git.
"""
from pathlib import Path
import argparse,datetime,hashlib,json,os,shutil,subprocess,time

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--label',required=True,help='New build-log directory name')
    args=parser.parse_args()
    if Path(args.label).name!=args.label:parser.error('Use one directory name')
    paper=Path(__file__).resolve().parent;root=paper.parent
    record=paper/'final_validation'/args.label;record.mkdir(parents=True,exist_ok=False)
    env=dict(os.environ,PYTHONIOENCODING='utf-8')
    git_bin=Path(r'C:\Program Files\Git\usr\bin')
    if os.name=='nt' and git_bin.is_dir():env['PATH']=str(git_bin)+os.pathsep+env['PATH']
    if not shutil.which('perl',path=env['PATH']):raise SystemExit('latexmk needs Perl on PATH (Git for Windows supplies it).')
    command=['latexmk','-g','-pdf','./paper/main.tex']
    started=time.monotonic()
    result=subprocess.run(command,cwd=root,env=env,capture_output=True)
    (record/'build.log').write_bytes(result.stdout+result.stderr)
    state={'started_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),
           'command':command,'exit_code':result.returncode,'seconds':round(time.monotonic()-started,3),
           'perl':shutil.which('perl',path=env['PATH']),'scope':'Document build only; no experimental pipeline or thesis build'}
    if result.returncode==0:
        final=root/'writing/FYP_Journal_Final_Submission.pdf'
        shutil.copy2(paper/'main.pdf',final)
        state.update(final_PDF=str(final),final_PDF_sha256=hashlib.sha256(final.read_bytes()).hexdigest())
    (record/'build.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
    print(json.dumps(state,indent=2))
    raise SystemExit(result.returncode)

if __name__=='__main__':main()
