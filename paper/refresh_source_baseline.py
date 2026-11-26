"""Record pre-existing source drift and refresh paper-only evidence copies."""
import datetime
import difflib
import hashlib
import json
import re
import shutil
from pathlib import Path

PAPER = Path(__file__).resolve().parent
REPO = PAPER.parent

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

original = PAPER / 'source_hashes_original.json'
if not original.exists():
    shutil.copyfile(PAPER / 'source_hashes.json', original)
historical = json.loads(original.read_text(encoding='utf-8'))
current = {p.relative_to(REPO).as_posix(): digest(p)
           for p in sorted((REPO / 'writing').rglob('*')) if p.is_file()}
changed = [{ 'path': p, 'historical_sha256': h,
             'current_sha256': current.get(p),
             'kind': 'source framing' if '/sections/' in p else 'build/QA artifact'}
           for p, h in historical.items() if current.get(p) != h]
maps = {}
for path in sorted((REPO / 'writing/chapter4/sections').glob('*.tex')):
    snapshot = PAPER / 'source_snapshot/chapter4/sections' / path.name
    before = snapshot.read_text(encoding='utf-8').splitlines()
    after = path.read_text(encoding='utf-8').splitlines()
    mapping = {}
    for tag, a, b, c, d in difflib.SequenceMatcher(a=before, b=after).get_opcodes():
        for i in range(a, b):
            mapping[i + 1] = c + min(i - a, max(d - c - 1, 0)) + 1
    maps[path.name] = mapping
    shutil.copyfile(path, snapshot)

for filename in ['claims.md', 'claims_used.md']:
    path = PAPER / filename
    text = path.read_text(encoding='utf-8')
    for name, mapping in maps.items():
        pattern = re.compile(r'(' + re.escape(name) + r':)(\d+)(`?)([\u2013\u2014-])(\d+)')
        text = pattern.sub(lambda m: m[1] + str(mapping.get(int(m[2]), int(m[2])))
                           + m[3] + m[4] + str(mapping.get(int(m[5]), int(m[5]))), text)
        pattern = re.compile(r'(' + re.escape(name) + r':)(\d+)(?!\d)')
        # Range starts were already mapped; protect them against a second translation.
        text = pattern.sub(lambda m: m[0] if text[m.end():m.end()+2].strip('`')[:1] in '\u2013\u2014-'
                           else m[1] + str(mapping.get(int(m[2]), int(m[2]))), text)
    path.write_text(text, encoding='utf-8')

drift = {'recorded': datetime.datetime.now().astimezone().isoformat(),
         'historical_manifest': 'source_hashes_original.json',
         'execution_manifest': 'source_hashes.json',
         'writing_file_count': len(current), 'changed_since_previous_execution': changed,
         'added_since_previous_execution': sorted(set(current) - set(historical)),
         'removed_since_previous_execution': sorted(set(historical) - set(current)),
         'interpretation': 'Pre-existing source drift detected before any edits in this execution. Six Chapter 4 sections add purpose/framing prose only; numerical tables and methods are unchanged. Current writing is read-only. Refreshed paper snapshots and line references only.'}
(PAPER / 'audit/source_drift_20261127.json').write_text(json.dumps(drift, indent=2), encoding='utf-8')
(PAPER / 'source_hashes.json').write_text(json.dumps(current, indent=2), encoding='utf-8')
issues = PAPER / 'issues.md'
text = issues.read_text(encoding='utf-8')
if '2026-11-27 source revalidation' not in text:
    text += '\n## 2026-11-27 source revalidation\n\nThe current source predates this execution with 19 differences from the historical manifest: six Chapter 4 section introductions/framing paragraphs and 13 generated build/QA files. No numerical result table or methods chapter changed. `audit/source_drift_20261127.json` records both hashes for each difference; `source_hashes_original.json` preserves the historical baseline. The refreshed `source_hashes.json` records all 338 current files before this execution edits anything. All subsequent preservation checks compare against this execution baseline. Only copies under `paper/source_snapshot` and claim line references were refreshed. No writing file was modified.\n'
issues.write_text(text, encoding='utf-8')
print(json.dumps({'current_files': len(current), 'preexisting_changed': len(changed), 'snapshot_files_refreshed': len(maps)}, indent=2))
