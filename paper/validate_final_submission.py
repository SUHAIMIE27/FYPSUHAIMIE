"""Validate the exact final journal PDF without running research experiments.

Every invocation creates a new evidence directory; earlier validation hashes stay
historical. Uses installed Poppler/MiKTeX utilities and Python standard library.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,collections,csv,hashlib,json,math,os,re,subprocess,xml.etree.ElementTree as ET

P=Path(__file__).resolve().parent;R=P.parent
BACK=R/'reproducibility_audit/journal_final_submission_20261127'
F=R/'writing/FYP_Journal_Final_Submission.pdf'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with Path(p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--label',required=True)
    args=parser.parse_args()
    if Path(args.label).name!=args.label:parser.error('Use one directory name')
    dest=P/'final_validation'/args.label;dest.mkdir(exist_ok=False)
    env=dict(os.environ,PYTHONIOENCODING='utf-8',GIT_OPTIONAL_LOCKS='0')
    checks=[]
    def check(name,passed,detail=None):checks.append({'check':name,'pass':bool(passed),'detail':detail})
    def tool(command,name):
        result=subprocess.run(command,cwd=R,env=env,capture_output=True)
        (dest/name).write_bytes(result.stdout)
        if result.stderr:(dest/(name+'.stderr')).write_bytes(result.stderr)
        if result.returncode:raise RuntimeError(f'{command[0]} failed: {result.stderr.decode(errors="replace")}')
        return result.stdout.decode('utf-8',errors='replace')
    layout=tool(['pdftotext','-layout',str(F),'-'],'pdf_text.txt')
    raw=tool(['pdftotext','-raw',str(F),'-'],'pdf_raw.txt')
    bbox=tool(['pdftotext','-bbox-layout',str(F),'-'],'pdf_bbox.html')
    info=tool(['pdfinfo',str(F)],'pdfinfo.txt')
    urls=tool(['pdfinfo','-url',str(F)],'hyperlinks.txt')
    fonts=tool(['pdffonts',str(F)],'fonts.txt')
    pdf_sha=sha(F)
    check('Named final PDF byte-identical to source-built paper/main.pdf',pdf_sha==sha(P/'main.pdf'))
    current_sources=[P/'main.tex',*sorted(P.glob('section_*.tex'))]
    source='\n'.join(p.read_text(encoding='utf-8-sig') for p in current_sources)
    bib=(P/'refs.bib').read_text(encoding='utf-8-sig');bbl=(P/'main.bbl').read_text(encoding='utf-8-sig')
    aux=(P/'main.aux').read_text(encoding='utf-8-sig');log=(P/'main.log').read_text(errors='replace')
    cited=set(k.strip() for c in re.findall(r'\\cite\w*\{([^}]+)\}',source) for k in c.split(','))
    keys=set(re.findall(r'@\w+\s*\{([^,]+),',bib));listed=set(re.findall(r'\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}',bbl))
    expected=['IEEEC57104','IEC60599','Ali2023ConventionalDGA','Mirowski2012DGA','Dladla2025SLR','Wang2023Imbalanced','Laburu2024Insights','Guyon2003FS','Breiman2001RF','Lundberg2017SHAP','Lundberg2020TreeSHAP','Arlot2010CV']
    numbering={k:int(n) for k,n in re.findall(r'\\bibcite\{([^}]+)\}\{(\d+)\}',aux)}
    check('All 12 citation/BibTeX/generated entry sets agree',cited==keys==listed==set(expected))
    check('Exact reference numbering [1] through [12], including published [11]',all(numbering.get(k)==i for i,k in enumerate(expected,1)),numbering)
    check('Published [11] metadata printed in final PDF',all(s in raw for s in ['global understanding','Nature Machine Intelligence','56\u201367','10.1038/s42256-019-0138-9']) and '1802.03888' not in raw)
    missing=re.findall(r'(?:Citation|Reference)[^\n]*undefined|There were undefined references|There were undefined citations|Rerun to get cross-references right|^! .+',log,re.M)
    check('No unresolved citations/cross-references or LaTeX errors',not missing,missing)
    blg=(P/'main.blg').read_text(errors='replace')
    check('No BibTeX warnings',not re.search(r'Warning--|error message',blg))
    defined=set(re.findall(r'\\label\{([^}]+)\}',source+'\n'+'\n'.join(p.read_text() for p in (P/'tables').glob('*.tex'))))
    used=set(re.findall(r'\\(?:ref|eqref|pageref)\{([^}]+)\}',source))
    check('All source cross-reference targets exist',used<=defined,{'used':sorted(used),'missing':sorted(used-defined)})
    check('Exactly five tables, one figure, three equation environments',source.count('\\begin{figure}')==1 and source.count('\\begin{equation}')==3 and len(list((P/'tables').glob('*.tex')))==5)
    old_methods=(BACK/'backup/paper/section_methods.tex').read_text(encoding='utf-8-sig')
    equations=lambda x:re.findall(r'\\begin\{equation\}.*?\\end\{equation\}',x,re.S)
    check('Equations (1)-(3) unchanged from backed-up verified source',equations(source)==equations(old_methods))
    check('No unresolved manuscript placeholders',not re.search(r'\?\?|\b(?:TODO|TBD|PLACEHOLDER)\b|INSERT (?:TITLE|AUTHOR|AFFILIATION)',layout))
    # Exact revised abstract comparison against the intended PDF, not a new draft.
    intended=tool(['pdftotext','-raw',str(R/'writing/FYP_Journal_Abstract_Updated (1).pdf'),'-'],'intended_pdf_raw.txt')
    normalize=lambda s:re.sub(r'\s+','',re.sub(r'(?<=\w)-\s*\n\s*(?=\w)','',s)).replace('\u2212','-')
    abstract=lambda s:s.split('Abstract\u2014',1)[1].split('Index Terms\u2014',1)[0]
    check('Revised abstract matches intended PDF wording',normalize(abstract(raw))==normalize(abstract(intended)))
    keywords=lambda s:s.split('Index Terms\u2014',1)[1].split('I.',1)[0]
    check('Revised index terms match intended PDF',normalize(keywords(raw))==normalize(keywords(intended)))
    check('Title and author preserved',all(x in normalize(raw) for x in [normalize('Explainable Machine Learning for Power Transformer Fault Classification Using Dissolved Gas Analysis'),normalize('Mohamad Suhaimie bin Abdul Gafar Hussin')]))
    # All Table I macro-F1 mean/SD cells against both independently retained scopes.
    historical=rows(R/'outputs/FINAL_RESULTS/Table_1_A1_to_A5_Model_Performance.csv')
    fresh=R/'reproducibility_audit/targeted_mljar_20261127/clone/runs/targeted_full_22'
    regenerated=rows(fresh/'outputs/FINAL_RESULTS/Table_1_A1_to_A5_Model_Performance.csv')
    model_names={'RF':'Random Forest','SVM-RBF':'SVM-RBF','Decision Tree':'Decision Tree','kNN':'kNN','MLP':'MLP'}
    numeric=[]
    for line in layout.splitlines():
        m=re.match(r'\s*(RF|SVM-RBF|Decision Tree|kNN|MLP)\s+',line)
        vals=re.findall(r'(0\.\d{4})\s*\u00b1\s*(0\.\d{4})',line)
        if m and len(vals)==6:
            for table,scope in [(historical,'historical'),(regenerated,'clean_clone')]:
                selected=[r for r in table if r['Model']==model_names[m[1]]]
                for pair,row in zip(vals,selected):
                    for val,key in zip(pair,['Macro_F1_Mean','Macro_F1_SD']):numeric.append({'scope':scope,'model':m[1],'representation':row['Representation'],'metric':key,'PDF':val,'reference':format(float(row[key]),'.4f'),'match':val==format(float(row[key]),'.4f')})
    check('All 60 Table I values match historical and clean-clone outputs',len(numeric)==120 and all(n['match'] for n in numeric),{'comparisons':len(numeric),'mismatches':[n for n in numeric if not n['match']]})
    (dest/'table_I_comparison.json').write_text(json.dumps(numeric,indent=2))
    stat=rows(R/'outputs/A4_FeatureWiz_MLJAR_statistical_comparison.csv');statchecks=[]
    labels={('A4','FeatureWiz'):'A4 vs FeatureWiz',('A4','MLJAR'):'A4 vs MLJAR',('FeatureWiz','MLJAR'):'FeatureWiz vs MLJAR'}
    for row in stat:
        if row['Model']!='Random Forest':continue
        label=labels[row['Representation_A'],row['Representation_B']]
        match=re.search(re.escape(label)+r'\s+(-?\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)',layout)
        expected_values=[format(float(row[k]),fmt) for k,fmt in [('Mean_Difference_B_minus_A','.6f'),('Wilcoxon_p','.6f'),('Wilcoxon_p_Holm','.4f')]]
        statchecks.append(bool(match) and list(match.groups())==expected_values)
    check('Table II RF statistics retain verified values',len(statchecks)==3 and all(statchecks))
    fresh_stat=rows(fresh/'outputs/A4_FeatureWiz_MLJAR_statistical_comparison.csv')
    fresh_rf=[r for r in fresh_stat if r['Model']=='Random Forest']
    fresh_svm=next(r for r in fresh_stat if r['Model']=='SVM-RBF' and r['Representation_A']=='A4' and r['Representation_B']=='FeatureWiz')
    check('RF and SVM statistical conclusions supported by clean-clone evidence',len(fresh_stat)==15 and len(fresh_rf)==3 and all(float(r['Wilcoxon_p_Holm'])==1 for r in fresh_rf) and math.isclose(float(fresh_svm['Wilcoxon_p_Holm']),0.029296875,rel_tol=1e-10,abs_tol=0))
    stable=[]
    for row in rows(R/'outputs/Feature_Selection_Stability_Summary.csv'):
        match=re.search(re.escape(row['Method'])+r'\s+(\d+\.\d+)\s*\u00b1\s*(\d+\.\d+)\s+(\d+)[\u2013-](\d+)\s+(\d+\.\d+)',layout)
        vals=[format(float(row['Mean_Selected_Features']),'.1f'),format(float(row['SD_Selected_Features']),'.2f'),str(int(float(row['Min_Selected_Features']))),str(int(float(row['Max_Selected_Features']))),format(float(row['Mean_Jaccard']),'.4f')]
        stable.append(bool(match) and list(match.groups())==vals)
    check('Table III size/range/stability fields match verified outputs',len(stable)==2 and all(stable))
    top5=rows(R/'outputs/SHAP_FeatureWiz_RF/global_shap_importance.csv')[:5]
    shapchecks=[bool(re.search(r'\b'+re.escape(r['Selected_Folds'])+r'\s+'+re.escape(format(float(r['Mean_Abs_SHAP_All_OOF']),'.6f'))+r'\b',layout)) for r in top5]
    check('Table V five leading SHAP values and selection counts printed correctly',len(shapchecks)==5 and all(shapchecks))
    cond=rows(R/'outputs/Conventional_vs_RF_summary.csv');conditional=[]
    for row in cond:
        n=int(row['N_Same_Cases']);den=1962 if row['Method'].startswith('Rogers') else 1255
        match=re.search(re.escape(row['Method'])+r'\s+(\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)',layout)
        vals=[str(n),format(n/den,'.4f'),format(float(row['Conventional_Accuracy']),'.4f'),format(float(row['RF_Accuracy']),'.4f')]
        conditional.append(bool(match) and list(match.groups())==vals)
    check('Table IV matched-case counts/coverage/accuracies correct',len(conditional)==3 and all(conditional))
    mlp_claims=['0.725887\u00b10.021831','0.723461\u00b10.021834','0.726461\u00b10.020590','0.704716','0.729608','0.713928','0.719044']
    # Raw reading order keeps column text separate when an inline formula wraps;
    # layout extraction can interleave unrelated right-column words between it.
    check('Three separate MLP mean/SD records and two changed fold scores printed',all(x in normalize(raw) for x in mlp_claims) and '16 derived MLP statistical fields' in re.sub(r'\s+',' ',raw),{'missing_from_reading_order':[x for x in mlp_claims if x not in normalize(raw)]})
    # Parse all 49 vector-text entries of the actually generated confusion figure.
    cleaned=re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]','',bbox);tree=ET.fromstring(cleaned)
    pages=[e for e in tree.iter() if e.tag.endswith('page')]
    figure_page=int(re.search(r'\\newlabel\{fig:confusion\}\{\{[^}]+\}\{(\d+)\}',aux)[1])
    candidates=[]
    for word in pages[figure_page-1].iter():
        if word.tag.endswith('word') and (word.text or '').isdigit():
            x,y=float(word.attrib['xMin']),float(word.attrib['yMin'])
            if 75<x<310 and y>150:candidates.append((y,x,int(word.text)))
    groups=[]
    for item in sorted(candidates):
        if not groups or abs(item[0]-groups[-1][0][0])>2:groups.append([item])
        else:groups[-1].append(item)
    seven=[g for g in groups if len(g)==7]
    cells=[n for g in seven for y,x,n in sorted(g,key=lambda w:w[1])]
    cm=rows(R/'outputs/A5_FeatureWiz_RF_confusion_matrix.csv');classes=['D1','D2','Normal','PD','T1','T2','T3']
    expected_cm=[int(row[c]) for row in cm for c in classes]
    check('Figure 1 all 49 counts equal historical confusion matrix',cells==expected_cm,{'cells_found':len(cells),'sum':sum(cells),'figure_page':figure_page})
    # DOI/repository annotations: correct destinations, including shortened commit labels.
    old_bib=(BACK/'backup/paper/refs.bib').read_text(encoding='utf-8-sig')
    dois=set(re.findall(r'doi=\{([^}]+)\}',bib));required_urls={'https://doi.org/'+d for d in dois}
    required_urls|={'https://webstore.iec.ch/en/publication/66491','https://jmlr.org/papers/v3/guyon03a.html','https://papers.nips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html','https://github.com/SUHAIMIE27/FYPSUHAIMIE','https://github.com/SUHAIMIE27/FYPSUHAIMIE/commit/72e6c4c63ca22243935be40a90bd9d2a85d17d9a','https://github.com/SUHAIMIE27/FYPSUHAIMIE/commit/772e0e5e6ce5beb6cd481d00d3c7c08c67db210c'}
    check('All DOI/reference/repository/commit hyperlinks present',all(u in urls for u in required_urls),{'required_destinations':sorted(required_urls),'missing':[u for u in required_urls if u not in urls]})
    assessment=json.loads((R/'reproducibility/targeted_20261127/assessment.json').read_text())
    check('Reproduction statements bound to completed evidence',assessment['all_22_uninterrupted'] and assessment['headline_comparison']=={'MATCH':120} and assessment['detailed_comparison']=={'MATCH':53669,'DIFFERENT':19} and len(assessment['SHAP_figures'])==10 and all(f['bytes_match'] for f in assessment['SHAP_figures']) and next(x for x in assessment['MLJAR_fold_execution'] if x['fold']==8)['AutoML_fit_seconds']==432.88)
    before=json.loads((BACK/'preservation_before.json').read_text())
    changed=[p for p,h in before['protected_files'].items() if not (R/p).exists() or sha(R/p)!=h]
    check('Research scripts/input/results/thesis/intended PDF/tables/figures unchanged',not changed,changed)
    check('Existing IEEE class, generic style and header compatibility preserved',all(sha(P/n)==sha(BACK/'backup/paper'/n) for n in ['ieeecolor.cls','generic.sty','paper_header.sty']))
    check('No commit or Git staging changes',subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,env=env).decode().strip()==before['initial_HEAD'] and sha(R/'.git/index')==before['initial_index_sha256'])
    overfull=[float(x) for x in re.findall(r'Overfull \\[hv]box \(([\d.]+)pt',log)]
    check('No overfull boxes',not overfull,overfull)
    outside=[];numbers=[];sizes=[];column_counts=[]
    for n,page in enumerate(pages,1):
        width,height=float(page.attrib['width']),float(page.attrib['height']);sizes.append([width,height]);cols=[0,0]
        for w in page.iter():
            if not w.tag.endswith('word'):continue
            x1,y1,x2,y2=[float(w.attrib[k]) for k in ['xMin','yMin','xMax','yMax']]
            if min(x1,y1)<0 or x2>width or y2>height:outside.append({'page':n,'word':w.text,'box':[x1,y1,x2,y2]})
            if y1<45 and (w.text or '').isdigit() and int(w.text)==n:numbers.append(n)
            if 50<y1<750:cols[0 if (x1+x2)/2<width/2 else 1]+=1
        column_counts.append(cols)
    check('No text glyph boxes outside physical page',not outside,outside)
    check('Consistent visible page numbering',set(numbers)==set(range(1,len(pages)+1)),numbers)
    check('IEEE letter size and two-column class retained',all(s==[612.0,792.0] for s in sizes) and '\\documentclass[journal,twoside,web]{ieeecolor}' in source,{'page_sizes':sizes,'words_by_half_page':column_counts})
    font_rows=[line.split() for line in fonts.splitlines()[2:] if line.strip()]
    check('All PDF fonts embedded',bool(font_rows) and all(r[-5]=='yes' for r in font_rows))
    abstract_words=len(re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*",abstract(raw)))
    source_paths=[*current_sources,P/'refs.bib',P/'IEEEtran.bst',P/'ieeecolor.cls',P/'generic.sty',P/'paper_header.sty',P/'build_final_submission.py',P/'validate_final_submission.py',R/'.latexmkrc',*sorted((P/'tables').glob('*.tex')),*sorted((P/'figures').glob('*'))]
    manifest={p.relative_to(R).as_posix():sha(p) for p in source_paths if p.is_file()}
    (dest/'source_manifest.json').write_text(json.dumps(manifest,indent=2))
    tool(['pdftoppm','-scale-to','1400','-png',str(F),str(dest/'page')],'render_stdout.txt')
    result={'validated_at_UTC':datetime.now(timezone.utc).isoformat(),'PDF':str(F),'PDF_sha256':pdf_sha,'pages':len(pages),'abstract_word_count_regex':abstract_words,'checks':checks,'all_automated_checks_pass':all(c['pass'] for c in checks),'citation_command_count':len(re.findall(r'\\cite\w*\{([^}]+)\}',source)),'citation_numbering':numbering,'bibliography_metadata_scope':'Current records checked against unchanged verified bibliography; published [11] rechecked against publisher/indexed record. No direct Scopus verification.','nonfatal_template_warnings':{'class_alias_warning':'requested ieeecolor, template provides IEEEtran','color_stack_warnings':log.count('pop empty color page stack'),'underfull_boxes':log.count('Underfull \\hbox')},'protected_original_files':len(before['protected_files']),'original_research_changes':changed,'visual_review':'Pending manual inspection of this exact PDF hash; automated bbox tests do not establish absence of all visual collisions.','limitations':['Author affiliation/correspondence information not supplied','Target journal requirements not supplied; no venue-specific page/word-limit certification','Dataset provenance/access and MLP historical/refit discrepancies retained','Cross-machine/further-fresh-install reproducibility untested; original full SHAP/additivity artifacts unavailable']}
    (dest/'checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'PDF_sha256':pdf_sha,'pages':len(pages),'checks':len(checks),'all_pass':result['all_automated_checks_pass'],'failures':[c for c in checks if not c['pass']],'nonfatal_template_warnings':result['nonfatal_template_warnings']},indent=2))
    raise SystemExit(0 if result['all_automated_checks_pass'] else 1)

if __name__=='__main__':main()
