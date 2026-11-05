"""Apply the monitor's optional spelling consistency refinement, without changing claims."""
from pathlib import Path
root=Path(__file__).resolve().parent
changes={}
for path in root.glob('section_*.tex'):
    original=path.read_text(encoding='utf-8');text=original
    for before,after in [('behaviour','behavior'),('generalisation','generalization'),('labelled','labeled'),('labelling','labeling')]:text=text.replace(before,after)
    if text!=original:
        path.write_text(text,encoding='utf-8');changes[path.name]='American English spelling normalized; numerical content unchanged.'
print(changes)
