"""Generate self-refreshing local execution dashboards; no external dependencies."""
import argparse, datetime, html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def update(agent, status, detail):
    path = ROOT / 'execution.json'
    data = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'agents': {}, 'events': []}
    now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    data['agents'][agent] = {'status': status, 'detail': detail, 'updated': now}
    data['events'].append({'agent': agent, 'status': status, 'detail': detail, 'time': now})
    path.write_text(json.dumps(data, indent=2), encoding='utf-8')
    render(data)

def render(data):
    score = ROOT / 'scorecard.json'
    scores = json.loads(score.read_text(encoding='utf-8')) if score.exists() else {'status': 'Setup underway; no monitor verdict yet.'}
    style = 'body{background:#101924;color:#edf2f7;font:16px system-ui;margin:0;padding:36px;max-width:1300px}h1{font-size:32px}p{color:#b6c5d6}a{color:#70cfff} .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}.card{background:#1c2b3b;border:1px solid #385169;border-radius:12px;padding:20px}.tag{color:#7ce3bb;text-transform:uppercase;font-size:12px;letter-spacing:1px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}table{width:100%;border-collapse:collapse}td,th{padding:12px;border-bottom:1px solid #385169;text-align:left}small{color:#a8b9ca}'
    def page(title, body):
        return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><style>'+style+'</style></head><body>'+body+'</body></html>'
    cards=[]
    folder=ROOT/'agent_runs'; folder.mkdir(exist_ok=True)
    for name, row in data['agents'].items():
        content='<div class="tag">'+html.escape(row['status'])+'</div><h2>'+html.escape(name)+'</h2><p>'+html.escape(row['detail'])+'</p><small>'+html.escape(row['updated'])+'</small>'
        cards.append('<article class="card">'+content+'<p><a href="agent_runs/'+name+'.html">Execution history →</a></p></article>')
        events=[x for x in data['events'] if x['agent']==name]
        (folder/(name+'.html')).write_text(page(name,'<a href="../dashboard.html">← All agents</a><h1>'+html.escape(name)+'</h1>'+content+'<pre>'+html.escape(json.dumps(events,indent=2))+'</pre>'),encoding='utf-8')
    rows=''.join('<tr><td>'+html.escape(e['time'])+'</td><td>'+html.escape(e['agent'])+'</td><td>'+html.escape(e['status'])+'</td><td>'+html.escape(e['detail'])+'</td></tr>' for e in reversed(data['events']))
    body='<div class="tag">FYP → journal paper · live local monitor</div><h1>Paper execution dashboard</h1><p>Refreshes every 8 seconds. Status reflects recorded agent milestones; checker verdicts appear only after review.</p><p><a href="main.pdf">Paper PDF</a> · <a href="progress.md">Progress log</a> · <a href="issues.md">Issues</a> · <a href="report.md">Final report</a></p><div class="grid">'+''.join(cards)+'</div><h2>Monitor scorecard</h2><pre>'+html.escape(json.dumps(scores,indent=2))+'</pre><h2>Execution history</h2><table><tr><th>Time</th><th>Agent / role</th><th>Status</th><th>Activity</th></tr>'+rows+'</table>'
    (ROOT/'dashboard.html').write_text(page('Paper execution dashboard',body),encoding='utf-8')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('agent');parser.add_argument('status');parser.add_argument('detail');args=parser.parse_args()
    update(args.agent,args.status,args.detail)
