# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 Ray Mikael Puolakanaho (own contributions; AI-assisted development)
import json, os, re, socket, subprocess, sys, tempfile, time, unittest
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, Request, HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from bridge import Queue, MAX_HOPS, MAX_BYTES

class QueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.db=Path(self.tmp.name)/'q.sqlite'; self.q=Queue(self.db); self.assertTrue(self.q.halted()); self.q.halted(False)
    def tearDown(self): self.tmp.cleanup()
    def test_public_release_no_live_mode(self):
        with self.assertRaises(ValueError): self.q.send('AgentA','AgentB','synthetic',mode='live')
        self.assertEqual(self.q.list(),[])
    def test_roundtrip(self):
        first=self.q.send('AgentB','AgentA','simuloitu testi',mode='simulated')
        self.q.transition(first['id'],'dispatching'); self.q.transition(first['id'],'delivered')
        back=self.q.reply(first['id'],'simuloitu vastaus')
        self.assertEqual((back['sender'],back['recipient'],back['mode']),('AgentA','AgentB','simulated'))
        self.assertEqual(self.q.list('AgentB',True)[0]['id'],back['id'])
        self.q.transition(back['id'],'delivered')
        self.assertEqual([x['state'] for x in Queue(self.db).list()],['answered','delivered'])
        self.assertTrue(all(x['created_at'].endswith('+00:00') for x in self.q.list()))
    def test_stop_persistent(self):
        r=self.q.send('Operator','AgentA','test')
        self.q.halted(True); q=Queue(self.db)
        for f in (lambda:q.send('Operator','AgentB','test'),lambda:q.transition(r['id'],'dispatching'),lambda:q.list('AgentA',True)):
            with self.assertRaises(ValueError): f()
        self.assertTrue(q.halted()); q.halted(False); self.assertFalse(Queue(self.db).halted())
    def test_replay_and_claim(self):
        a=self.q.send('Operator','AgentA','x',source_id='one')
        b=self.q.send('Operator','AgentA','x',source_id='one'); self.assertEqual(a,b)
        with self.assertRaises(ValueError): self.q.send('Operator','AgentA','different',source_id='one')
        self.q.transition(a['id'],'dispatching')
        with self.assertRaises(ValueError): self.q.transition(a['id'],'dispatching')
        self.q.transition(a['id'],'delivered')
        b=self.q.reply(a['id'],'y','two'); self.assertEqual(b,self.q.reply(a['id'],'y','two'))
        with self.assertRaises(ValueError): self.q.reply(a['id'],'z')
        self.assertEqual(len(self.q.list()),2)
    def test_repeat_loop(self):
        a=self.q.send('AgentA','AgentB','x'); self.q.transition(a['id'],'delivered')
        b=self.q.reply(a['id'],'y'); self.q.transition(b['id'],'delivered')
        with self.assertRaises(ValueError): self.q.reply(b['id'],'x')
    def test_hop_limit(self):
        r=self.q.send('AgentB','AgentA','first')
        for i in range(MAX_HOPS):
            self.q.transition(r['id'],'delivered'); r=self.q.reply(r['id'],str(i))
        self.q.transition(r['id'],'delivered')
        with self.assertRaises(ValueError): self.q.reply(r['id'],'last')
    def test_invalid(self):
        for sender,recipient,content in [('Operator','Operator','x'),('Operator','unknown','x'),('Operator','AgentA',''),('Operator','AgentA','x'*(MAX_BYTES+1)),('Operator','AgentA','x\x00')]:
            with self.assertRaises(ValueError): self.q.send(sender,recipient,content)
        x=self.q.send('Operator','AgentA','x',mode='simulated')
        self.q.transition(x['id'],'delivered')
        with self.assertRaises(ValueError): self.q.reply(x['id'],'fake',mode='live')
    def test_extension(self):
        self.q.actors('AgentC'); self.assertIn('AgentC',self.q.actors())
        self.assertEqual(self.q.send('Operator','AgentC','manual')['recipient'],'AgentC')
    def test_concurrent_idempotency(self):
        with ThreadPoolExecutor(4) as ex:
            ids=list(ex.map(lambda _:self.q.send('Operator','AgentA','same',source_id='concurrent')['id'],range(12)))
        self.assertEqual(len(set(ids)),1)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): return None

class HTTPTests(unittest.TestCase):
    def test_ui(self):
        with tempfile.TemporaryDirectory() as t:
            with socket.socket() as s:
                s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
            db=Path(t)/'q.sqlite'; q=Queue(db); self.assertTrue(q.halted()); q.halted(False)
            q.send('AgentA','AgentB','<script>alert(1)</script>',mode='simulated')
            proc=subprocess.Popen([sys.executable,str(Path(__file__).with_name('bridge.py')),'--db',str(db),'serve','--port',str(port)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            try:
                origin=proc.stdout.readline().strip(); self.assertEqual(origin,f'http://127.0.0.1:{port}')
                opener=build_opener(ProxyHandler({}),NoRedirect())
                with opener.open(origin+'/',timeout=2) as res:
                    body=res.read().decode(); self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;',body); self.assertIn('Content-Security-Policy',res.headers)
                csrf=re.search(r'name="csrf" value="([^"]+)"',body)[1]; sid=re.search(r'name="source_id" value="([^"]+)"',body)[1]
                data=urlencode({'csrf':csrf,'source_id':sid,'recipient':'AgentB','content':'Operator test'}).encode()
                for expected,headers in [(403,{'Origin':'https://example.com'}),(403,{'Origin':origin,'Host':'bad.local'}),(303,{'Origin':origin}),(303,{'Origin':origin})]:
                    with self.assertRaises(HTTPError) as err: opener.open(Request(origin+'/send',data=data,headers=headers),timeout=2)
                    self.assertEqual(err.exception.code,expected); err.exception.close()
                self.assertEqual(len(q.list()),2)
                self.assertEqual(q.list()[1]['sender'],'Operator')
                with opener.open(origin+'/refresh.js',timeout=2) as res: self.assertIn(b'setInterval',res.read())
                with self.assertRaises(HTTPError) as err: opener.open(Request(origin+'/stop',data=urlencode({'csrf':csrf}).encode(),headers={'Origin':origin}),timeout=2)
                self.assertEqual(err.exception.code,303); err.exception.close(); self.assertTrue(q.halted())
            finally:
                proc.terminate(); proc.wait(timeout=3); proc.stdout.close(); proc.stderr.close()

if __name__=='__main__': unittest.main(verbosity=2)
