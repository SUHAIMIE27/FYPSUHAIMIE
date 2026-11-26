"""Repair inherited text encoding and stale claim locations, under paper only."""
import re
import difflib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MARKER = ROOT / 'audit/claim_locations_repaired.json'
if MARKER.exists():
    print('Claim-location migration already applied.')
    raise SystemExit(0)
def repair(line):
    for _ in range(3):
        if not any(c in line for c in ['\u00c3', '\u00c2', '\u00e2']):
            break
        try:
            decoded = line.encode('cp1252').decode('utf-8')
        except (UnicodeEncodeError, UnicodeDecodeError):
            break
        line = decoded
    return line

for name in ['claims.md', 'claims_used.md']:
    path = ROOT / name
    text = '\n'.join(repair(line) for line in path.read_text(encoding='utf-8').splitlines()) + '\n'
    corrections = {
        'writing/chap3.tex:13`\u201319': 'writing/chap3.tex:12`\u201316',
        'writing/chap3.tex:29`\u201353': 'writing/chap3.tex:24`\u201343',
        'writing/chap3.tex:49`\u201353': 'writing/chap3.tex:39`\u201343',
        'writing/chap3.tex:81`\u201387': 'writing/chap3.tex:71`\u201375',
        'writing/chap3.tex:67`\u201371': 'writing/chap3.tex:57`\u201359',
        'writing/chap3.tex:119`\u2013125': 'writing/chap3.tex:94`\u2013100',
        '4_6_shap_interpretation.tex:6` and 33': '4_6_shap_interpretation.tex:6` and 37',
        '4_6_shap_interpretation.tex:54` and 57': '4_6_shap_interpretation.tex:54` and 63'}
    for before, after in corrections.items():
        text = text.replace(before, after)
    # Range ends in the historical register used misencoded en dashes and need
    # their own translation. Starts were already refreshed by the baseline step.
    for source in sorted((ROOT.parent/'writing/chapter4/sections').glob('*.tex')):
        historical = subprocess.run(['git', 'show', '288c6da:paper/source_snapshot/chapter4/sections/' + source.name],
                                    cwd=ROOT.parent, capture_output=True, check=True).stdout.decode('utf-8-sig').splitlines()
        current = source.read_text(encoding='utf-8-sig').splitlines()
        mapping = {}
        for _, a, b, c, d in difflib.SequenceMatcher(a=historical, b=current).get_opcodes():
            for i in range(a, b):
                mapping[i+1] = c + min(i-a, max(d-c-1, 0)) + 1
        pattern = re.compile('(' + re.escape(source.name) + r':\d+`?[\u2013\u2014-])(\d+)')
        text = pattern.sub(lambda m: m[1] + str(mapping.get(int(m[2]), int(m[2]))), text)
    path.write_text(text, encoding='utf-8')
MARKER.write_text('{"historical_commit":"288c6da","current_source_date":"2026-11-27","applied":true}\n', encoding='utf-8')
print('Repaired claim register text encoding and current method/local-case locations.')
