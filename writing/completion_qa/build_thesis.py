"""Run the complete thesis build and retain all command outputs."""
from pathlib import Path
import json
import subprocess
import sys

WRITING = Path(__file__).resolve().parents[1]
QA = WRITING / 'completion_qa'
commands = [
    ['xelatex', '-interaction=nonstopmode', '-halt-on-error', '-file-line-error', '-output-directory=out', 'main.tex'],
    ['biber', '--input-directory=out', '--output-directory=out', 'main'],
    ['xelatex', '-interaction=nonstopmode', '-halt-on-error', '-file-line-error', '-output-directory=out', 'main.tex'],
    ['xelatex', '-interaction=nonstopmode', '-halt-on-error', '-file-line-error', '-output-directory=out', 'main.tex'],
]
records = []
for name, command in zip(('xelatex_pass1', 'biber', 'xelatex_pass2', 'xelatex_pass3'), commands):
    print(f'Running {name}', flush=True)
    with (QA / f'{name}.txt').open('w', encoding='utf-8') as output:
        result = subprocess.run(command, cwd=WRITING, stdout=output, stderr=subprocess.STDOUT, text=True)
    records.append({'step': name, 'command': command, 'exit_code': result.returncode})
    (QA / 'build_results.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
    print(f'{name}: exit {result.returncode}', flush=True)
    if result.returncode:
        sys.exit(result.returncode)
print('Four-command sequence complete.', flush=True)
