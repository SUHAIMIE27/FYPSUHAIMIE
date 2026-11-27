"""Compare Chapter 4 page bodies after locating actual chapter openings."""
from pathlib import Path
import json
import re
import subprocess
from PIL import Image, ImageChops

QA = Path(__file__).resolve().parent
old_texts = (QA / 'baseline_pdf_text.txt').read_text(encoding='utf-8').split('\f')
new_texts = (QA / 'pdf_text.txt').read_text(encoding='utf-8').split('\f')
def start(items):
    return next(i for i, text in enumerate(items, 1) if re.search(r'^\s*CHAPTER\s+4\s*\n\s*RESULTS\s*\n', text))

old_start, new_start = start(old_texts), start(new_texts)
folder = QA / 'baseline_chapter4_verified_pages'
folder.mkdir(exist_ok=True)
if not all((folder / f'page-{old_start + i:02d}.png').exists() for i in range(18)):
    subprocess.run(['pdftoppm', '-f', str(old_start), '-l', str(old_start + 17), '-scale-to', '1200', '-png', str(QA / 'before/out/main.pdf'), str(folder / 'page')], check=True)
records = []
for index in range(18):
    old = Image.open(folder / f'page-{old_start + index:02d}.png').convert('RGB')
    new = Image.open(QA / f'pages/page-{new_start + index:02d}.png').convert('RGB')
    area = (0, 0, old.width, old.height - 120)
    bbox = ImageChops.difference(old.crop(area), new.crop(area)).getbbox()
    records.append({'original_physical_page': old_start + index, 'final_physical_page': new_start + index, 'body_pixels_identical': bbox is None, 'difference_bbox': bbox})
report = {'compared_pages': 18, 'excluded_region': 'bottom 120 pixels of 1200px page height, containing printed page number', 'pages': records}
(QA / 'chapter4_layout_preservation.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print('Chapter 4 page bodies pixel-identical:', sum(r['body_pixels_identical'] for r in records), '/ 18')
