"""Convert four short Chapter 2 tables to ordinary floats; preserve cells."""
from pathlib import Path
import re

path = Path(__file__).resolve().parents[1] / 'chap2.tex'
text = path.read_text(encoding='utf-8')
pattern = re.compile(r'\\begingroup\\small\\begin\{longtable\}(.*?)\n(\\caption\{[^\n]+)\\\\\n(.*?)\\end\{longtable\}\\endgroup', re.S)

def replace(match):
    spec, caption, content = match.groups()
    content = content.replace(r'\midrule\endhead', r'\midrule').replace('\\bottomrule\\endlastfoot\n', '')
    return ('\\begin{table}[!htbp]\n\\centering\\small\n'
            + caption + '\n\\begin{tabular}' + spec + '\n'
            + content + '\\bottomrule\n\\end{tabular}\n\\end{table}')

updated, count = pattern.subn(replace, text)
assert count == 4, count
path.write_text(updated, encoding='utf-8')
print('Converted four short tables; captions, labels and cells retained.')
