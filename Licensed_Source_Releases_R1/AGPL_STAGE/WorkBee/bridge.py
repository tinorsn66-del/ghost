#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 Ray Mikael Puolakanaho (own contributions; AI-assisted development)
"""WorkBee MultiAgent R1. Standalone local queue; no external service calls."""
import argparse
import contextlib
import datetime as dt
import hashlib
import hmac
import html
import json
import os
import re
import secrets
import sqlite3
import sys
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).absolute().parent
DB = ROOT / 'data' / 'messages.sqlite3'
BASE_ACTORS = ('Operator', 'AgentA', 'AgentB')
MODES = ('local', 'simulated')
MAX_BYTES = 16384
MAX_HOPS = 6
MAX_MESSAGES = 10000
SOURCE_ID = re.compile(r'[A-Za-z0-9._:-]{1,160}\Z')
ACTOR_ID = re.compile(r'[A-Za-zÄÖÅäöå0-9_-]{1,32}\Z')


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='milliseconds')


def clean_text(value):
    if not isinstance(value, str) or not value.strip() or len(value.encode('utf-8')) > MAX_BYTES or any(ord(c) < 32 and c not in '\n\r\t' for c in value):
        raise ValueError('Viestin on oltava 1–16384 tavun teksti ilman ohjausmerkkejä.')
    return value


class Queue:
    def __init__(self, path=DB):
        self.path = Path(path)
        os.umask(0o077)
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        if self.path.parent.is_symlink() or self.path.is_symlink() or (self.path.exists() and self.path.stat().st_nlink != 1):
            raise ValueError('Tietokannan linkki kielletty.')
        with self.tx() as c:
            c.execute('CREATE TABLE IF NOT EXISTS actors(name TEXT PRIMARY KEY)')
            c.executemany('INSERT OR IGNORE INTO actors VALUES(?)', [(x,) for x in BASE_ACTORS])
            c.execute('CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL)')
            c.execute("INSERT OR IGNORE INTO meta VALUES('stopped','1')")
            c.execute('''CREATE TABLE IF NOT EXISTS messages(
                id INTEGER PRIMARY KEY, source_id TEXT UNIQUE NOT NULL, sender TEXT NOT NULL REFERENCES actors,
                recipient TEXT NOT NULL REFERENCES actors, created_at TEXT NOT NULL, content TEXT NOT NULL,
                mode TEXT NOT NULL CHECK(mode IN ('local','simulated')),
                parent INTEGER UNIQUE REFERENCES messages, hop INTEGER NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('pending','dispatching','delivered','answered')),
                digest TEXT NOT NULL)''')
            c.execute('''CREATE TABLE IF NOT EXISTS events(
                id INTEGER PRIMARY KEY, ts TEXT NOT NULL, action TEXT NOT NULL, message_id INTEGER REFERENCES messages)''')
            if c.execute("SELECT count(*) FROM messages WHERE mode NOT IN ('local','simulated')").fetchone()[0]:
                raise ValueError('Public release accepts only local and simulated data.')
        self.path.chmod(0o600)

    @contextlib.contextmanager
    def tx(self):
        c = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        c.row_factory = sqlite3.Row
        try:
            c.execute('PRAGMA foreign_keys=ON')
            c.execute('BEGIN IMMEDIATE')
            yield c
            c.execute('COMMIT')
        except BaseException:
            if c.in_transaction:
                c.execute('ROLLBACK')
            raise
        finally:
            c.close()

    @staticmethod
    def _active(c):
        if c.execute("SELECT value FROM meta WHERE key='stopped'").fetchone()[0] == '1':
            raise ValueError('STOP: viestitys pysäytetty.')

    @staticmethod
    def _event(c, action, msg_id=None):
        c.execute('INSERT INTO events(ts,action,message_id) VALUES(?,?,?)', (now(),action,msg_id))

    @staticmethod
    def _get(c, msg_id):
        row = c.execute('SELECT * FROM messages WHERE id=?',(msg_id,)).fetchone()
        if row is None:
            raise ValueError('Viestitunnistetta ei löydy.')
        return row

    def _insert(self, c, sender, recipient, content, parent=None, source_id=None, mode='local'):
        content = clean_text(content)
        source_id = source_id or uuid.uuid4().hex
        if not SOURCE_ID.fullmatch(source_id):
            raise ValueError('Virheellinen lähdetunniste.')
        if mode not in MODES:
            raise ValueError('Virheellinen viestitila.')
        old = c.execute('SELECT * FROM messages WHERE source_id=?',(source_id,)).fetchone()
        if old is not None:
            if (old['sender'],old['recipient'],old['content'],old['parent'],old['mode']) != (sender,recipient,content,parent,mode):
                raise ValueError('Lähdetunniste on jo käytössä eri viestillä.')
            return dict(old)
        self._active(c)
        names = {r[0] for r in c.execute('SELECT name FROM actors')}
        if sender not in names or recipient not in names or sender == recipient:
            raise ValueError('Tuntematon tai sama lähettäjä/vastaanottaja.')
        digest = hashlib.sha256(content.encode('utf-8')).hexdigest()
        hop = 0
        if parent is not None:
            p = self._get(c, parent)
            if (sender,recipient) != (p['recipient'],p['sender']):
                raise ValueError('Vastausreitti ei vastaa alkuperäistä viestiä.')
            if p['state'] != 'delivered':
                raise ValueError('Vastattavan viestin on oltava toimitettu ja vastaamaton.')
            hop = p['hop'] + 1
            if hop > MAX_HOPS:
                raise ValueError('Keskusteluketjun kierrosraja saavutettu; Operator voi aloittaa uuden ketjun.')
            if p['mode'] == 'simulated' and mode != 'simulated':
                raise ValueError('Simuloitua ketjua ei voi merkitä oikeaksi.')
            while p is not None:
                if p['sender'] == sender and p['recipient'] == recipient and p['digest'] == digest:
                    raise ValueError('Viestisilmukka: sama teksti samaan suuntaan ketjussa.')
                p = self._get(c,p['parent']) if p['parent'] is not None else None
        if c.execute('SELECT count(*) FROM messages').fetchone()[0] >= MAX_MESSAGES:
            raise ValueError('Viestihistorian kokoraja; ei automaattista poistoa.')
        cur = c.execute('INSERT INTO messages(source_id,sender,recipient,created_at,content,mode,parent,hop,state,digest) VALUES(?,?,?,?,?,?,?,?,?,?)', (source_id,sender,recipient,now(),content,mode,parent,hop,'pending',digest))
        if parent is not None:
            c.execute("UPDATE messages SET state='answered' WHERE id=?",(parent,))
            self._event(c,'answered',parent)
        self._event(c,'queued',cur.lastrowid)
        return dict(self._get(c,cur.lastrowid))

    def send(self,sender,recipient,content,**kw):
        with self.tx() as c:
            return self._insert(c,sender,recipient,content,**kw)

    def reply(self,parent,content,source_id=None,mode=None):
        with self.tx() as c:
            p = self._get(c,parent)
            return self._insert(c,p['recipient'],p['sender'],content,parent,source_id,mode or p['mode'])

    def transition(self,msg_id,target):
        with self.tx() as c:
            self._active(c)
            p = self._get(c,msg_id)
            allowed = {'dispatching':('pending',),'delivered':('pending','dispatching')}
            if p['state']==target:
                if target == 'dispatching':
                    raise ValueError('Viestille on jo aloitettu toimitus; älä lähetä uudelleen varmistamatta tulosta.')
                return dict(p)
            if p['state'] not in allowed[target]:
                raise ValueError('Virheellinen tilasiirtymä.')
            c.execute('UPDATE messages SET state=? WHERE id=?',(target,msg_id))
            self._event(c,target,msg_id)
            return dict(self._get(c,msg_id))

    def halted(self, state=None):
        with self.tx() as c:
            if state is not None:
                c.execute("UPDATE meta SET value=? WHERE key='stopped'",('1' if state else '0',))
                self._event(c,'STOP' if state else 'RESUME')
            return c.execute("SELECT value FROM meta WHERE key='stopped'").fetchone()[0]=='1'

    def list(self,recipient=None,pending=False):
        with self.tx() as c:
            if pending:
                self._active(c)
                return [dict(r) for r in c.execute("SELECT * FROM messages WHERE state='pending' AND recipient=? ORDER BY id",(recipient,))]
            return [dict(r) for r in c.execute('SELECT * FROM messages ORDER BY id')]

    def events(self):
        with self.tx() as c:
            return [dict(r) for r in c.execute('SELECT * FROM events ORDER BY id')]

    def actors(self,add=None):
        with self.tx() as c:
            if add:
                self._active(c)
                if not ACTOR_ID.fullmatch(add):
                    raise ValueError('Virheellinen toimijan nimi.')
                c.execute('INSERT OR IGNORE INTO actors VALUES(?)',(add,))
                self._event(c,'actor_added')
            return [r[0] for r in c.execute('SELECT name FROM actors ORDER BY name')]


def page(q,csrf):
    esc=html.escape
    stopped=q.halted()
    status='PYSÄYTETTY' if stopped else 'KÄYTÖSSÄ (paikallinen jono)'
    source_id=uuid.uuid4().hex
    options=''.join(f'<option>{esc(a)}</option>' for a in q.actors() if a!='Operator')
    rows=''.join(f"<article><header>#{r['id']} • {esc(r['sender'])} → {esc(r['recipient'])} • {esc(r['created_at'])}</header><small>{esc(r['mode'])} / {esc(r['state'])} / kierros {r['hop']}</small><pre>{esc(r['content'])}</pre></article>" for r in reversed(q.list()[-200:]))
    disabled='disabled' if stopped else ''
    return f'''<!doctype html><html lang="fi"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>WorkBee · MultiAgent R1</title><style>body{{margin:0 auto;padding:24px;max-width:950px;background:#111827;color:#e5e7eb;font:16px system-ui}}h1{{color:#fbbf24}}article{{background:#1f2937;border-radius:12px;padding:14px;margin:12px 0}}small{{color:#9ca3af}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}}textarea,select,button{{font:inherit;margin:6px;padding:9px;border-radius:8px}}textarea{{display:block;width:94%;min-height:110px}}button{{cursor:pointer}}a{{color:#93c5fd}}.stop{{background:#b91c1c;color:white}}</style><h1>🐝 WorkBee · MultiAgent R1</h1><p id="status">Operator, AgentA ja AgentB | {status}</p><p>Paikallinen viestijono ilman ulkoista viestireittiä. <code>simulated</code> tarkoittaa testiviestiä; toimitustila on paikallinen merkintä, ei ulkoisen palvelun kuittaus.</p><form method="post" action="/send"><input type="hidden" name="csrf" value="{esc(csrf)}"><input type="hidden" name="source_id" value="{source_id}"><label>Vastaanottaja <select name="recipient" {disabled}>{options}</select></label><textarea name="content" placeholder="Kirjoita viesti Operatorna" required maxlength="16384" {disabled}></textarea><button {disabled}>Lisää jonoon</button></form><form method="post" action="/stop"><input type="hidden" name="csrf" value="{esc(csrf)}"><button class="stop" {disabled}>STOP – pysäytä viestit</button> <a href="/">Päivitä näkymä</a></form><h2>Viestit (viimeiset 200)</h2><section id="messages">{rows or '<p>Ei viestejä.</p>'}</section><script src="/refresh.js"></script></html>'''


def serve(q, port):
    csrf=secrets.token_urlsafe(32)
    host=f'127.0.0.1:{port}'
    origin='http://'+host
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def valid_host(self): return self.headers.get('Host') == host
        def respond(self,status,body='',location=None,content_type='text/html; charset=utf-8'):
            data=body.encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type',content_type)
            self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('X-Frame-Options','DENY')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; script-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
            if location: self.send_header('Location',location)
            self.end_headers(); self.wfile.write(data)
        def do_GET(self):
            if not self.valid_host(): return self.respond(403,'Forbidden')
            if self.path == '/refresh.js':
                return self.respond(200, """setInterval(async()=>{try{const r=await fetch('/',{cache:'no-store'});if(!r.ok)return;const d=new DOMParser().parseFromString(await r.text(),'text/html');for(const id of ['status','messages']){const fresh=d.getElementById(id);if(fresh)document.getElementById(id).replaceChildren(...fresh.childNodes);}const stopped=document.getElementById('status').textContent.includes('PYSÄYTETTY');for(const el of document.querySelectorAll('textarea,select,button'))el.disabled=stopped;}catch(_){}},3000);""",content_type='application/javascript; charset=utf-8')
            if self.path != '/': return self.respond(404,'Not found')
            return self.respond(200,page(q,csrf))
        def do_POST(self):
            if not self.valid_host() or self.headers.get('Origin') not in (origin,) or self.headers.get('Content-Type','').split(';')[0] != 'application/x-www-form-urlencoded':
                return self.respond(403,'Forbidden')
            try:
                n=int(self.headers.get('Content-Length','0'))
                if n<=0 or n>MAX_BYTES*4+1024: raise ValueError('Virheellinen koko.')
                form=parse_qs(self.rfile.read(n).decode(),strict_parsing=True,max_num_fields=4)
                if not hmac.compare_digest(form.get('csrf',[''])[0],csrf): return self.respond(403,'Forbidden')
                if self.path=='/send':
                    q.send('Operator',form['recipient'][0],form['content'][0],source_id=form['source_id'][0])
                elif self.path=='/stop': q.halted(True)
                else: return self.respond(404,'Not found')
                return self.respond(303,location='/')
            except (ValueError,KeyError,UnicodeError) as e:
                return self.respond(400,html.escape(str(e)))
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    print(origin,flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db',type=Path,default=DB)
    sub=p.add_subparsers(dest='cmd',required=True)
    s=sub.add_parser('send'); s.add_argument('sender'); s.add_argument('recipient'); s.add_argument('content'); s.add_argument('--parent',type=int); s.add_argument('--source-id'); s.add_argument('--mode',choices=MODES,default='local')
    s=sub.add_parser('reply'); s.add_argument('parent',type=int); s.add_argument('content'); s.add_argument('--source-id'); s.add_argument('--mode',choices=MODES)
    s=sub.add_parser('pending'); s.add_argument('recipient')
    for cmd in ('claim','delivered'):
        s=sub.add_parser(cmd); s.add_argument('id',type=int)
    for cmd in ('history','events','stop','resume','status','actors'): sub.add_parser(cmd)
    s=sub.add_parser('add-actor'); s.add_argument('name')
    s=sub.add_parser('serve'); s.add_argument('--port',type=int,default=8766)
    a=p.parse_args(argv); q=Queue(a.db)
    if a.cmd=='serve': return serve(q,a.port)
    if a.cmd=='send': r=q.send(a.sender,a.recipient,a.content,parent=a.parent,source_id=a.source_id,mode=a.mode)
    elif a.cmd=='reply': r=q.reply(a.parent,a.content,a.source_id,a.mode)
    elif a.cmd=='pending': r=q.list(a.recipient,True)
    elif a.cmd=='claim': r=q.transition(a.id,'dispatching')
    elif a.cmd=='delivered': r=q.transition(a.id,'delivered')
    elif a.cmd=='history': r=q.list()
    elif a.cmd=='events': r=q.events()
    elif a.cmd=='actors': r=q.actors()
    elif a.cmd=='add-actor': r=q.actors(a.name)
    else: r={'stopped':q.halted({'stop':True,'resume':False,'status':None}[a.cmd])}
    print(json.dumps(r,ensure_ascii=False))


if __name__=='__main__':
    try: main()
    except (ValueError,sqlite3.Error,OSError) as exc:
        print(f'VIRHE: {exc}',file=sys.stderr); sys.exit(1)
