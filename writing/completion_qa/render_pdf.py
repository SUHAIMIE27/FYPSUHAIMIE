"""Render the complete manuscript and retain per-page QA evidence."""
from pathlib import Path
import json
import hashlib
import math
import re
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageChops

WRITING = Path(__file__).resolve().parents[1]
QA = WRITING / 'completion_qa'
PDF = WRITING / 'out/main.pdf'
pages_dir = QA / 'pages'
pages_dir.mkdir(exist_ok=True)

info = subprocess.run(['pdfinfo', str(PDF)], capture_output=True, text=True, check=True).stdout
(QA / 'pdfinfo.txt').write_text(info, encoding='utf-8')
dests = subprocess.run(['pdfinfo', '-dests', str(PDF)], capture_output=True, text=True, check=True).stdout
(QA / 'pdf_destinations.txt').write_text(dests, encoding='utf-8')
fonts = subprocess.run(['pdffonts', str(PDF)], capture_output=True, text=True, check=True).stdout
(QA / 'pdf_fonts.txt').write_text(fonts, encoding='utf-8')
page_count = int(re.search(r'Pages:\s+(\d+)', info).group(1))
subprocess.run(['pdftotext', '-layout', str(PDF), str(QA / 'pdf_text.txt')], check=True)
subprocess.run(['pdftotext', '-bbox-layout', str(PDF), str(QA / 'pdf_bbox.html')], check=True)
subprocess.run(['pdftoppm', '-scale-to', '1200', '-png', str(PDF), str(pages_dir / 'page')], check=True)

texts = (QA / 'pdf_text.txt').read_text(encoding='utf-8').split('\f')
tree = ET.parse(QA / 'pdf_bbox.html')
ns = {'x': 'http://www.w3.org/1999/xhtml'}
records = []
for number, page in enumerate(tree.findall('.//x:page', ns), 1):
    words = page.findall('.//x:word', ns)
    width, height = float(page.attrib['width']), float(page.attrib['height'])
    outside = [w.text for w in words if float(w.attrib['xMin']) < 0 or float(w.attrib['yMin']) < 0 or float(w.attrib['xMax']) > width or float(w.attrib['yMax']) > height]
    records.append({'physical_page': number, 'words': len(words), 'outside_page_words': outside, 'text_start': texts[number - 1].strip()[:140]})

# Four pages per sheet, numbered by physical PDF page.
paths = sorted(pages_dir.glob('page-*.png'))
assert len(paths) == page_count, (len(paths), page_count)
for first in range(0, len(paths), 4):
    sheet = Image.new('RGB', (1200, 1760), 'white')
    draw = ImageDraw.Draw(sheet)
    for offset, path in enumerate(paths[first:first + 4]):
        page = Image.open(path).convert('RGB')
        page.thumbnail((590, 840))
        x, y = (offset % 2) * 600, (offset // 2) * 880
        draw.text((x + 12, y + 8), f'Physical PDF page {first + offset + 1}', fill='black')
        sheet.paste(page, (x + (600 - page.width) // 2, y + 30))
    sheet.save(QA / f'contact_{first // 4 + 1:02d}.jpg', quality=92)

report = {'pdf_sha256': hashlib.sha256(PDF.read_bytes()).hexdigest(), 'pdf_pages': page_count, 'rendered_pages': len(paths), 'contact_sheets': math.ceil(page_count / 4), 'pages': records}
(QA / 'pdf_inventory.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps({k: v for k, v in report.items() if k != 'pages'}, indent=2))
print('Words outside physical pages:', sum(len(p['outside_page_words']) for p in records))

# Verify that all 18 Chapter 4 page bodies preserve the initial PDF layout.
baseline_pdf = QA / 'before/out/main.pdf'
baseline_text_file = QA / 'baseline_pdf_text.txt'
subprocess.run(['pdftotext', '-layout', str(baseline_pdf), str(baseline_text_file)], check=True)
baseline_texts = baseline_text_file.read_text(encoding='utf-8').split('\f')
find_ch4 = lambda items: next(i for i, text in enumerate(items, 1) if re.search(r'^\s*CHAPTER\s+4\s*\n\s*RESULTS\s*\n', text))
old_start, new_start = find_ch4(baseline_texts), find_ch4(texts)
baseline_dir = QA / 'baseline_chapter4_verified_pages'
baseline_dir.mkdir(exist_ok=True)
subprocess.run(['pdftoppm', '-f', str(old_start), '-l', str(old_start + 17), '-scale-to', '1200', '-png', str(baseline_pdf), str(baseline_dir / 'page')], check=True)
old_paths = sorted(baseline_dir.glob('page-*.png'))
comparisons = []
for index, old_path in enumerate(old_paths):
    old_image = Image.open(old_path).convert('RGB')
    new_image = Image.open(paths[new_start - 1 + index]).convert('RGB')
    # Page numbers necessarily change; leave manuscript body and float area intact.
    area = (0, 0, old_image.width, old_image.height - 120)
    bbox = ImageChops.difference(old_image.crop(area), new_image.crop(area)).getbbox()
    comparisons.append({'original_physical_page': old_start + index, 'final_physical_page': new_start + index, 'body_pixels_identical': bbox is None, 'difference_bbox': bbox})
comparison = {'compared_pages': len(comparisons), 'excluded_region': 'bottom 120 pixels at 1200px page height, containing printed page number', 'pages': comparisons}
(QA / 'chapter4_layout_preservation.json').write_text(json.dumps(comparison, indent=2), encoding='utf-8')
print('Chapter 4 page bodies pixel-identical:', sum(p['body_pixels_identical'] for p in comparisons), '/', len(comparisons))
