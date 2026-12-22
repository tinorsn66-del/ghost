import json,tempfile,unittest,urllib.request,urllib.error,threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from l1_semantic import LocalSemantic,raw_prompt,MODEL_STEM
from ghost_recovery import Dialogue
from red_runtime import Runtime
from mobile_gateway import Gateway
from live_chat import LiveChat
from test_recovery import GPU,wait

class EvidenceTests(unittest.TestCase):
    def test_bad_output_not_replayed(self):
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
            out=[];errors=[];prompts=[]
            def fake(messages):prompts.append(raw_prompt(messages));return '0=0' if len(prompts)==1 else 'Hyvä kuulla.'
            s=Dialogue(r,GPU(),LocalSemantic(transport=fake),out.append,errors.append)
            s.submit('1-2=');wait(s,lambda:len(out)==1)
            s.submit('kaikki hyvin');wait(s,lambda:len(out)==2)
            self.assertNotIn('0=0',prompts[-1]);self.assertNotIn('1-2=',prompts[-1]);self.assertFalse(errors)
    def test_context_limit_and_wire(self):
        seen=[];cap=[16000]
        class H(BaseHTTPRequestHandler):
            def log_message(self,*a):pass
            def send(self,p):
                b=json.dumps(p).encode();self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
            def do_GET(self):self.send({'result':MODEL_STEM} if self.path=='/api/v1/model' else {'value':cap[0]})
            def do_POST(self):
                seen.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))));self.send({'results':[{'text':'Hei.\nToinen rivi.','finish_reason':'stop'}]})
        server=ThreadingHTTPServer(('127.0.0.1',0),H);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        try:
            with tempfile.TemporaryDirectory() as d:
                log=Path(d)/'trace';m=LocalSemantic(server.server_port,trace=log)
                j={'mode':'user','text':'Mitä muistat omenasta?','decision':{'kind':'recall','items':['omena']},'context':{'language':'fi','records':[{'id':i,'source':'user.test','text':'omena '+str(i)+' x'*500} for i in range(20)]}}
                self.assertEqual(m.generate(j),'Hei.\nToinen rivi.')
                self.assertEqual(seen[-1]['max_context_length'],16000);self.assertGreater(len(seen[-1]['prompt']),2048);self.assertNotIn('\n',seen[-1]['stop_sequence'])
                cap[0]=2048;m.generate(j);self.assertEqual(seen[-1]['max_context_length'],2048);self.assertLessEqual(len(seen[-1]['prompt'].encode()),2048-256-64)
                wires=[x for x in map(json.loads,log.read_text().splitlines()) if x['phase']=='wire'];self.assertEqual(wires[-1]['prompt'],seen[-1]['prompt'])
        finally:server.shutdown();t.join();server.server_close()
    def test_user_identity_combined(self):
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
            r.call('live_prepare','minun nimeni on alex ja sinun nimesi on silvense','user.live.text')
            p=r.call('identity_profile');self.assertEqual(p['interlocutor']['name'],'alex');self.assertIsNone(p['chosen_name'])
    def test_no_model_generated_identity_as_user(self):
        j={'mode':'user','text':'moi','context':{'language':'fi','records':[],'identity_profile':{'interlocutor':{'name':'Ray'}}}}
        with self.assertRaises(ValueError):LocalSemantic(transport=lambda _: 'Hei, olen Ray.').generate(j)
    def test_event_requires_new_evidence(self):
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
            out=[];errors=[];seen=[]
            s=Dialogue(r,GPU(),LocalSemantic(transport=lambda m:seen.append(raw_prompt(m)) or '[SILENCE]'),out.append,errors.append)
            r.call('observe','alpha','is_a','beta','user.test');r.call('observe','beta','is_a','gamma','user.test')
            wait(s,lambda:any('alpha' in p and 'gamma' in p for p in seen))
            self.assertFalse(errors);self.assertTrue(any('L1:n sisäinen tapahtuma' in p or 'Internal L1 event' in p for p in seen));self.assertFalse(out)
    def test_mobile_same_session(self):
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
            chat=LiveChat();errors=[];s=Dialogue(r,GPU(),LocalSemantic(transport=lambda _: 'Terve!'),lambda text:chat.publish('assistant',text),errors.append)
            stop=[False];g=Gateway(r,'a'*48,0,chat=chat,telemetry=GPU().snapshot,stop_check=lambda:stop[0]);base='http://127.0.0.1:'+str(g.server.server_port)
            def req(path,data=None,token='a'*48):
                q=urllib.request.Request(base+path,data=None if data is None else json.dumps(data).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
                try:
                    with urllib.request.urlopen(q,timeout=4) as z:return z.status,json.load(z)
                except urllib.error.HTTPError as e:return e.code,json.load(e)
            try:
                self.assertEqual(req('/chat',token='bad')[0],401);self.assertEqual(req('/health')[1]['chat'],True)
                self.assertEqual(req('/chat',{'text':'Moi mobiilista'})[0],202)
                msg=chat.incoming.get_nowait();s.submit(msg);chat.publish('user',msg);wait(s,lambda:len(chat.snapshot()['messages'])==2)
                self.assertEqual(req('/chat')[1]['messages'][-1]['text'],'Terve!');self.assertEqual(req('/telemetry')[1]['network']['active'],800000)
                self.assertEqual(req('/touch',{'region':'head','intensity':.2,'duration_ms':100,'gesture':'tap'})[0],200)
                self.assertEqual(req('/observe',{'kind':'vision','light':.8})[0],200)
                stop[0]=True;self.assertEqual(req('/chat',{'text':'moi'})[0],503);self.assertFalse(errors)
            finally:g.close()
            self.assertEqual(len(chat.snapshot()['messages']),2)
if __name__=='__main__':unittest.main()
