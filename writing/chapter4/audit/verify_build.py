"""Verify the final QA build against recorded PDF/source hashes; no training."""
from pathlib import Path
import hashlib,json,re
R=Path(__file__).resolve().parents[3]
A=R/'writing/chapter4/audit'
q=json.loads((A/'final_qa_build_verification.json').read_text(encoding='utf-8'))
assert hashlib.sha256((R/q['pdf']).read_bytes()).hexdigest()==q['pdf_sha256'],'PDF differs from final QA build'
for name,digest in q['final_qa_source_hashes'].items():
    assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
old=json.loads((A/'chapter_scientific_checks.json').read_text(encoding='utf-8-sig'))
for name,digest in old['files'].items():
    assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
log=(R/'writing/out/main.log').read_text(encoding='utf-8',errors='replace')
assert 'Output written' in log
assert not re.search(r'^!|Emergency stop|Fatal error|Citation .*undefined|Reference .*undefined',log,re.M)
assert all(code==0 for code in q['build_exit_codes'])
assert q['visual_review'].startswith('PASS')
status=json.loads((A/'build_status.json').read_text(encoding='utf-8'))
assert status['pdf_sha256']==q['pdf_sha256'] and status['pdf_pages']==q['pdf_pages']
print(json.dumps({'status':'PASS','pdf':q['pdf'],'pages':q['pdf_pages'],'bytes':q['pdf_bytes'],'verified_current_manuscript_files':len(q['final_qa_source_hashes']),'unchanged_chapter4_sources':len(old['files']),'chapter4_pdf_pages':q['chapter4_physical_pages'],'undefined_citations':[],'undefined_references':[],'visual_review':'PASS'},indent=2))
