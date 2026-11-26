"""Command-based manuscript checks. Does not assign editorial review verdicts."""
import argparse, collections, csv, hashlib, json, os, re, subprocess
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent; REPO=ROOT.parent
TEMPLATE=Path(r'C:\Users\USER\Downloads\JBHI_LaTex_Template_f\IEEE-TJ-color-latex-template')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(iteration):
    audit=ROOT/'audit';audit.mkdir(exist_ok=True)
    env=os.environ.copy();env['PATH']=r'C:\Program Files\Git\usr\bin;'+env['PATH']
    build=subprocess.run(['latexmk','-pdf','./paper/main.tex'],cwd=REPO,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',timeout=120)
    (audit/f'build_iter{iteration}.txt').write_text(build.stdout,encoding='utf-8')
    info=subprocess.run(['pdfinfo','./paper/main.pdf'],cwd=REPO,capture_output=True,text=True,timeout=30)
    (audit/f'pdfinfo_iter{iteration}.txt').write_text(info.stdout,encoding='utf-8')
    log=(ROOT/'main.log').read_text(errors='replace')
    sections=list(ROOT.glob('section_*.tex'))
    text='\n'.join(p.read_text() for p in sections)
    tables='\n'.join(p.read_text() for p in (ROOT/'tables').glob('*.tex'))
    main=(ROOT/'main.tex').read_text();bib=(ROOT/'refs.bib').read_text();bbl=(ROOT/'main.bbl').read_text()
    cited={key.strip() for group in re.findall(r'\\cite\w*\{([^}]+)\}',text) for key in group.split(',')}
    keys=set(re.findall(r'@\w+\s*\{([^,]+),',bib));listed=set(re.findall(r'\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}',bbl))
    overfull=[float(x) for x in re.findall(r'Overfull \\[hv]box \(([\d.]+)pt',log)]
    errors=re.findall(r'^! .*|(?:Citation|Reference) .*undefined|There were undefined references|Rerun to get',log,re.M)
    bbox=subprocess.run(['pdftotext','-bbox-layout',str(ROOT/'main.pdf'),str(audit/'pdf_bbox.html')],capture_output=True,text=True,timeout=30)
    assert bbox.returncode==0,bbox.stderr
    xml=re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]','',(audit/'pdf_bbox.html').read_text(encoding='utf-8'))
    tree=ET.ElementTree(ET.fromstring(xml));ns={'x':'http://www.w3.org/1999/xhtml'}
    doc=tree.findall('.//x:page',ns)
    sizes=[[round(float(p.attrib['width']),3),round(float(p.attrib['height']),3)] for p in doc]
    fonts=collections.Counter()
    for page in doc:
        for word in page.findall('.//x:word',ns):
            height=round(float(word.attrib['yMax'])-float(word.attrib['yMin']),2)
            fonts[('extracted_word_height',height)]+=len(word.text or '')
    source_manifest=json.loads((ROOT/'source_hashes.json').read_text())
    changed=[name for name,value in source_manifest.items() if sha(REPO/name)!=value]
    current_writing={p.relative_to(REPO).as_posix() for p in (REPO/'writing').rglob('*') if p.is_file()}
    added_writing=sorted(current_writing-set(source_manifest))
    abstract=(ROOT/'section_abstract.tex').read_text();body=re.sub(r'\\(?:begin|end)\{abstract\}','',abstract)
    abstract_words=len(re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*",re.sub(r'\\[A-Za-z]+','',body)))
    forbidden=re.findall(r'\\(?:vspace\*?|enlargethispage|geometry|fontsize|linespread|baselinestretch)\b',text+tables+main)
    source='\n'.join(p.read_text(errors='replace') for p in (ROOT/'source_snapshot').rglob('*.tex'))
    decimals=set(re.findall(r'(?<![\w.])\d+\.\d+(?!\w|\.\d)',source))
    for path in (ROOT/'evidence').glob('*.csv'):
        with path.open(encoding='utf-8-sig') as stream:
            for row in csv.reader(stream):
                for value in row:
                    try:
                        num=float(value)
                        for places in range(1,7):decimals.add(f'{num:.{places}f}')
                    except ValueError:pass
    paper_decimals=set(re.findall(r'(?<![\w.])\d+\.\d+(?!\w|\.\d)',text+tables))
    untraced=sorted(paper_decimals-decimals)
    checks={
      'latexmk_exit_zero':build.returncode==0,
      'pdfinfo_exit_zero':info.returncode==0,
      'no_errors_or_undefined_references_citations':not errors,
      'no_overfull_box_above_5pt':max(overfull,default=0)<=5,
      'page_limit':len(doc)<=8,
      'template_paper_size':all(s==[612.0,792.0] for s in sizes),
      'class_unchanged':sha(ROOT/'ieeecolor.cls')==sha(TEMPLATE/'ieeecolor.cls'),
      'generic_style_unchanged':sha(ROOT/'generic.sty')==sha(TEMPLATE/'generic.sty'),
      'no_layout_compression_commands':not forbidden,
      'writing_unchanged':not changed and not added_writing,
      'cited_bib_list_equality':cited==keys==listed,
      'abstract_word_limit':150<=abstract_words<=250,
      'no_abstract_citations':r'\cite' not in abstract,
      'all_manuscript_decimals_trace':not untraced,
      'no_thesis_style_leftovers':not re.search(r'\bthis chapter\b|\bChapter~|\\chapter\{',text,re.I),
      'all_deliverables_exist':all((ROOT/p).exists() for p in ['main.tex','section_abstract.tex','section_introduction.tex','section_methods.tex','section_results.tex','section_discussion.tex','section_conclusion.tex','refs.bib','figures','tables','main.pdf','scorecard.json','progress.md','issues.md','citation_report.md','visuals_report.md','claims_used.md','report.md','dashboard.html']),
    }
    aux=(ROOT/'main.aux').read_text();starts={k:int(v) for k,v in re.findall(r'\\newlabel\{sec:([^}]+)\}\{\{[^}]*\}\{(\d+)\}',aux)}
    result={'iteration':iteration,'pages':len(doc),'page_sizes_pdf_pt':sizes,'checks':checks,'build_returncode':build.returncode,'errors':errors,'overfull_pt':overfull,'abstract_word_count':abstract_words,'untraced_decimals':untraced,'changed_writing':changed,'citation_keys':sorted(cited),'section_start_pages':starts,'font_spans':[{'font':k[0],'pdf_pt':k[1],'characters':v} for k,v in fonts.most_common()]}
    result.update(pdf_sha256=sha(ROOT/'main.pdf'), template_authority=str(TEMPLATE), source_file_count=len(source_manifest), added_writing=added_writing)
    (audit/f'checks_iter{iteration}.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    subprocess.run(['pdftotext','-layout',str(ROOT/'main.pdf'),str(audit/'pdf_text.txt')],check=True,timeout=30)
    subprocess.run(['pdftoppm','-scale-to','1200','-png',str(ROOT/'main.pdf'),str(audit/'page')],check=True,timeout=60)
    print(json.dumps({k:v for k,v in result.items() if k not in ['font_spans','citation_keys','page_sizes_pdf_pt']},indent=2))
    return all(checks.values())
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--iteration',type=int,required=True);args=parser.parse_args()
    raise SystemExit(0 if run(args.iteration) else 1)
