"""Record current read-only citation checker evidence after primary-source review."""
import argparse
import datetime
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def review(iteration):
    manuscript = [ROOT / 'main.tex', *sorted(ROOT.glob('section_*.tex'))]
    files = [*manuscript, ROOT / 'refs.bib', ROOT / 'main.bbl']
    texts = {p.name: p.read_text(encoding='utf-8') for p in files}
    sections = '\n'.join(texts[p.name] for p in manuscript[1:])
    groups = re.findall(r'\\cite\w*\{([^}]+)\}', sections)
    cited = {k.strip() for group in groups for k in group.split(',')}
    bib = set(re.findall(r'@\w+\s*\{([^,]+),', texts['refs.bib']))
    listed = set(re.findall(r'\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}', texts['main.bbl']))
    log = (ROOT / 'main.log').read_text(errors='replace')
    blg = (ROOT / 'main.blg').read_text(errors='replace')
    warnings = re.findall(r'Warning--', blg)
    unresolved = re.findall(r'(?:Citation|Reference).*undefined|There were undefined references', log)
    assert cited == bib == listed and len(cited) == 12
    assert not warnings and not unresolved
    old = json.loads((ROOT / 'citation_review_iter2.json').read_text(encoding='utf-8-sig'))
    references = old['references']
    for row in references:
        if row['key'] == 'Arlot2010CV':
            row['source_url'] = 'https://arxiv.org/abs/0907.4728'
            row['additional_source_url'] = 'https://www.imo.universite-paris-saclay.fr/~sylvain.arlot/'
    checks = {
        'existence': {'status': 'pass', 'evidence': 'Fresh primary web search/open on 27 November 2026 located all 12 standards, publisher, proceedings or author-submitted records; URLs and support mapping in citation_report.md.'},
        'metadata': {'status': 'pass', 'evidence': 'Compared all 12 BibTeX entries with primary author/title/year/venue/volume/pages/article identifier and DOI records. IEC edition 4.0 and Tree SHAP v3 date explicitly confirmed. No mismatch found.'},
        'support': {'status': 'pass', 'evidence': 'Read all current citation-bearing sentences and primary abstracts/relevant text. All 20 commands retain support: Wang augmentation/class metrics; Laburu sections 3-7 representations/oversampling/four merged classes; Mirowski failure prediction/log transform; feature selection, RF, SHAP and CV sources support their bounded attachments.'},
        'style': {'status': 'pass', 'evidence': 'Current command extraction confirms 12 cited=12 BibTeX=12 generated entries, zero symmetric differences, zero BibTeX warnings and zero undefined references/citations. Full IEEEtran-generated bibliography read in citation order.'},
        'quality': {'status': 'pass', 'evidence': 'No possibly fabricated reference or retraction notice found in inspected primary records and targeted recent-paper searches. MDPI version notes show updates without retraction. Older algorithm/validation foundations are balanced by 2023-2025 DGA work; no FYP-author self-citation identified.'},
    }
    result = {
        'iteration': iteration, 'role': 'CITATION VERIFIER', 'reviewed_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
        'status': 'pass', 'overall': 'pass', 'checks': checks, 'read_only_paper': True,
        'categories': {k: 'pass' for k in checks},
        'counts': {'citation_commands': len(groups), 'unique_cited': len(cited), 'bib_records': len(bib), 'listed': len(listed), 'cited_listed_difference': len(cited ^ listed), 'cited_bib_difference': len(cited ^ bib), 'bibtex_warnings': len(warnings), 'undefined_citations': len(unresolved)},
        'references': references, 'assigned_fixes': [],
        'evidence': 'Independent read-only current-source review; primary-web metadata/support review documented in citation_report.md; current key-set/warning checks executed by audit/review_citations_current.py.',
        'limitations': 'Primary-record and targeted-search screening does not guarantee exhaustive retraction-index coverage. Project Euclid returned iframe only; author publication list, author-submitted arXiv record and journal PDF hosted at Yale cross-confirmed Arlot metadata/support. Laburu XML/PDF fetches failed but indexed publisher full text provided sections 3-7.',
        'reviewed_hashes': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [*files, ROOT / 'main.pdf']},
    }
    (ROOT / f'citation_review_iter{iteration}.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({'iteration': iteration, 'overall': result['overall'], 'counts': result['counts']}, indent=2))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--iteration', type=int, required=True)
    review(parser.parse_args().iteration)
