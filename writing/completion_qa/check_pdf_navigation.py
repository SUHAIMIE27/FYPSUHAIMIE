"""Check generated navigation against the destinations in the final PDF."""
from pathlib import Path
import json
import re

QA = Path(__file__).resolve().parent
WRITING = QA.parent
text = (QA / 'pdf_destinations.txt').read_text(encoding='utf-8')
destinations = {name: int(page) for page, name in re.findall(r'^\s*(\d+)\s+\[[^\n]+\]\s+"([^"]+)"', text, re.M)}
pages = (QA / 'pdf_text.txt').read_text(encoding='utf-8').split('\f')
entries = []
for filename in ('main.toc', 'main.lof', 'main.lot'):
    for line in (WRITING / 'out' / filename).read_text(encoding='utf-8').splitlines():
        match = re.search(r'\}\{([\divxlc]+)\}\{([^{}]+)\}%$', line)
        if not match:
            continue
        number, anchor = match.groups()
        actual = destinations.get(anchor)
        expected = destinations.get('page.' + number)
        entries.append({'file': filename, 'printed_page': number, 'anchor': anchor, 'actual_physical_page': actual, 'expected_physical_page': expected, 'matches': actual is not None and actual == expected})
float_captions = []
for filename, kind in (('main.lof', 'Figure'), ('main.lot', 'Table')):
    for line in (WRITING / 'out' / filename).read_text(encoding='utf-8').splitlines():
        num = re.search(r'\\numberline \{([\d.]+)\}', line)
        target = re.search(r'\}\{(\d+)\}\{([^{}]+)\}%$', line)
        if num and target:
            physical = destinations[target.group(2)]
            present = bool(re.search(kind + r'\s+' + re.escape(num.group(1)) + r'\b', pages[physical - 1]))
            float_captions.append({'caption': kind + ' ' + num.group(1), 'physical_page': physical, 'present': present})
source_verification = json.loads((QA / 'verification.json').read_text(encoding='utf-8'))
citation_destinations = sorted(k for k in destinations if k.startswith('cite.0@'))
report = {'navigation_entries_checked': len(entries), 'navigation_mismatches': [x for x in entries if not x['matches']], 'caption_count': len(float_captions), 'caption_failures': [x for x in float_captions if not x['present']], 'bibliography_citation_destinations': len(citation_destinations), 'active_citation_count': source_verification['active_citation_count'], 'entries': entries, 'captions': float_captions}
(QA / 'navigation_verification.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps({k: v for k, v in report.items() if k not in ('entries', 'captions')}, indent=2))
