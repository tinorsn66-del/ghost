#!/usr/bin/env python3
"""Read-only local RC7 report/event monitor. No control endpoints or cloud services."""
import argparse, json, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

FEATURES=['Ajattelu','Oppiminen','Muisti','Päättely','Mielikuvitus','Olotilat','Uteliaisuus','Motivaatio','Päätökset','Persoonallisuus','Itsearviointi','Mukautuminen']

def snapshot(output):
    report=output/'report.json'
    try:
        d=json.loads(report.read_text()); age=max(0,time.time()-report.stat().st_mtime)
    except (OSError,ValueError) as exc:
        return {'status':'no_report','error':str(exc),'now':time.time(),'events':[]}
    r=d.get('runtime',{}); events=[]; session=''; truncated=False; err=None
    try:
        dirs=[p for p in (output/'sessions').iterdir() if p.is_dir() and p.name.isdigit() and (p/'events.jsonl').is_file()]
        if dirs:
            latest=next((p for p in dirs if p.name==d.get('session')),max(dirs,key=lambda p:(p/'events.jsonl').stat().st_mtime)); session=latest.name
            log=latest/'events.jsonl'
            with log.open('rb') as f:
                f.seek(0,2); size=f.tell(); start=max(0,size-2_000_000); f.seek(start); truncated=bool(start)
                if start:f.readline()
                for line in f:
                    try:e=json.loads(line)
                    except (ValueError,UnicodeError):continue
                    p=e.get('payload',{}); topic=e.get('topic',''); detail={k:p[k] for k in ('action','features','from','to','ok','port','path','predictions','error','question','question_key','checks','status','graph_kind','source','target','modality','labels','description','family','scope','evidence','experience') if k in p}
                    if topic=='experience':detail['experience']=p.get('id')
                    if topic=='affect':detail['values']=p.get('values',{})
                    events.append({'id':e['id'],'topic':topic,'stamp':e['stamp'],'detail':detail})
            truncated=truncated or len(events)>150
    except (OSError,ValueError,KeyError,TypeError) as exc:err=str(exc)
    return {'status':d.get('status','unknown'),'age':age,'now':time.time(),'session':session,'elapsed':d.get('elapsed_seconds'),'cognition_timing':d.get('cognition_timing',{}),'fixture':d.get('fixture'),'events':events[-150:],'tail_limited':truncated,'log_error':err,'totals':d.get('events',{}),'actions':d.get('actions',{}),'runtime':{k:r[k] for k in ('sensory_inquiry','inquiry','activity','network','appraisal','agenda','thoughts','failures','pending_gnb','cognitive_cycles','last_action','identity') if k in r}}

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('runs/free5'));p.add_argument('--port',type=int,default=8765);a=p.parse_args();output=a.output.resolve(); html=Path(__file__).with_name('brain_monitor.html').read_bytes()
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path=urlsplit(self.path).path
            if path=='/':data=html;kind='text/html; charset=utf-8'
            elif path=='/senses':data=Path(__file__).with_name('senses.html').read_bytes();kind='text/html; charset=utf-8'
            elif path=='/api/senses':
                from preview_store import read_state
                data=json.dumps(read_state(output),ensure_ascii=False).encode()
                kind='application/json; charset=utf-8'
            elif path=='/api/state':data=json.dumps(snapshot(output),ensure_ascii=False,allow_nan=False).encode();kind='application/json; charset=utf-8'
            else:self.send_error(404);return
            self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src data:; base-uri 'none'; frame-ancestors 'none'");self.end_headers();self.wfile.write(data)
        def log_message(self,*args):pass
    with ThreadingHTTPServer(('127.0.0.1',a.port),Handler) as server:
        print(f'Ghost Brain Monitor: http://127.0.0.1:{a.port}\nData: {output}\nCtrl+C sulkee vain monitorin.',flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
if __name__=='__main__':main()
