"""Read original evidence; write QA records only under completion_qa."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / 'writing/completion_qa'

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def protected():
    paths = []
    for folder in ('data', 'src', 'outputs'):
        paths.extend(p for p in (ROOT / folder).rglob('*') if p.is_file())
    paths += [ROOT / 'writing/chap4.tex']
    for folder in ('writing/chapter4/sections', 'writing/chapter4/tables', 'writing/chapter4/figures'):
        paths.extend(p for p in (ROOT / folder).rglob('*') if p.is_file())
    paths.extend(p for p in (ROOT / 'writing').glob('chap*.tex') if p.name not in ('chap0.tex', 'chap1.tex', 'chap2.tex', 'chap5.tex'))
    paths += [ROOT / 'writing/APPENDICES.tex']
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(set(paths))}

if sys.argv[1] == 'baseline':
    destination = QA / 'before'
    if (QA / 'protected_baseline.json').exists():
        raise SystemExit('Baseline already exists; refusing to replace it.')
    for name in ('main.tex', 'chap0.tex', 'chap1.tex', 'chap2.tex', 'chap5.tex', 'BibThesis.bib', 'font/fin-common.sty', 'NomenclatureAbbreviations.tex', 'out/main.pdf', 'out/main.log', 'out/main.blg'):
        source = ROOT / 'writing' / name
        if source.exists():
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
    state = protected()
    (QA / 'protected_baseline.json').write_text(json.dumps(state, indent=2), encoding='utf-8')
    print(f'Preserved baseline: {len(state)} protected files.')

elif sys.argv[1] == 'check':
    baseline = json.loads((QA / 'protected_baseline.json').read_text(encoding='utf-8'))
    changes = [name for name, value in baseline.items() if not (ROOT / name).is_file() or digest(ROOT / name) != value]
    files = [ROOT / f'writing/chap{i}.tex' for i in range(6)]
    files += list((ROOT / 'writing/chapter4/sections').glob('*.tex'))
    files += list((ROOT / 'writing/chapter4/tables').glob('*.tex'))
    text = '\n'.join(p.read_text(encoding='utf-8') for p in files)
    labels = re.findall(r'\\label\{([^}]+)\}', text)
    refs = re.findall(r'\\(?:ref|pageref|eqref|autoref)\{([^}]+)\}', text)
    cited = set()
    for group in re.findall(r'\\(?:parencite|textcite|cite|citep|citet)(?:\[[^\]]*\])*\{([^}]+)\}', text):
        cited.update(k.strip() for k in group.split(','))
    bibkeys = set(re.findall(r'@\w+\{([^,]+),', (ROOT / 'writing/BibThesis.bib').read_text(encoding='utf-8')))
    log = (ROOT / 'writing/out/main.log').read_text(encoding='utf-8', errors='replace')
    blg = (ROOT / 'writing/out/main.blg').read_text(encoding='utf-8', errors='replace')
    report = {
        'protected_files_checked': len(baseline), 'protected_changes': changes,
        'duplicate_source_labels': sorted({x for x in labels if labels.count(x) > 1}),
        'undefined_source_references': sorted(set(refs) - set(labels)),
        'undefined_source_citations': sorted(cited - bibkeys), 'active_citation_count': len(cited),
        'manual_numbered_headings': re.findall(r'\\(?:sub)*section\{\d[^}]*\}', text),
        'overfull_boxes': re.findall(r'Overfull \\[hv]box[^\n]*', log),
        'undefined_build_warnings': re.findall(r'^(?:LaTeX|Package [^\n]+) Warning:[^\n]*(?:undefined|multiply.defined|Rerun|rerun|Please \(re\)run)[^\n]*', log, re.M),
        'latex_errors': re.findall(r'^!.*|.*ignored error:.*', log, re.M),
        'biber_warnings': re.findall(r'^.*(?:WARN|ERROR).*$', blg, re.M),
        'pdf_sha256': digest(ROOT / 'writing/out/main.pdf'),
    }
    (QA / 'verification.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
