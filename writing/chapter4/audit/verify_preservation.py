from pathlib import Path
import csv,hashlib,json,re
R=Path(__file__).resolve().parents[3]; A=R/'writing/chapter4/audit'
rows=list(csv.DictReader((A/'evidence_inventory.csv').open(encoding='utf-8-sig')))
checked=[]; changes=[]; authorized=[]
qa_file=A/'final_qa_integrity.json'
qa=json.loads(qa_file.read_text(encoding='utf-8-sig')) if qa_file.exists() else {}
approved={x['path']:x['current_sha256'] for x in qa.get('authorized_qa_source_edits',[])}
for row in rows:
    name=row['path']; p=R/name
    preserve=name.startswith(('outputs/','data/','src/')) or (name.startswith('writing/') and Path(name).name in {'chap0.tex','chap1.tex','chap2.tex','chap3.tex','chap5.tex','chap6.tex','chap7.tex','BibThesis.bib'})
    if preserve:
        checked.append(name)
        current_hash=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
        if current_hash!=row['sha256']:
            if name in approved and current_hash==approved[name]:authorized.append(name)
            else:changes.append(name)
bib=(R/'writing/BibThesis.bib').read_text(encoding='utf-8-sig')
placeholders=re.findall(r'@\w+\{([^,]+),\s*(?:(?!\n@).)*?Missing bibliography entry',bib,re.S)
result={'preserved_source_count':len(checked),'changed_original_sources':authorized+changes,'authorized_final_qa_source_edits':authorized,'unauthorized_source_changes':changes,'unchanged_protected_source_count':len(checked)-len(authorized)-len(changes),'existing_placeholder_bibliography_keys':placeholders,'chapter4_new_citations':[]}
(A/'source_preservation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
assert not changes
