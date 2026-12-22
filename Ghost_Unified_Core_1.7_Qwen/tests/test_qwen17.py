import json,sys,tempfile,threading,unittest,sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'core'),str(ROOT)]
from qwen_language17 import QwenLanguage,LanguageError,validate_intent,validate_draft,canonical_intent
from red_runtime import Runtime
from test_unified12 import snapshot

class FakeServer:
 def __enter__(self):
    owner=self;self.requests=[];self.name='koboldcpp/Qwen3-4B-Q4_K_M';self.output={'intent':'recall_topic','target':'kissa'}
    class Handler(BaseHTTPRequestHandler):
      def log_message(self,*a):pass
      def send(self,value):
        data=json.dumps(value).encode();self.send_response(200);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
      def do_GET(self):
        if self.path=='/v1/models':self.send({'data':[{'id':owner.name}]})
        else:self.send_error(404)
      def do_POST(self):
        if self.path!='/v1/completions':self.send_error(404);return
        owner.requests.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))));self.send({'choices':[{'text':json.dumps(owner.output,ensure_ascii=False),'finish_reason':'stop'}]})
    self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler);self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.port=self.server.server_port;return self
 def __exit__(self,*a):self.server.shutdown();self.server.server_close();self.thread.join()

def prepare(r,text):
    p=r.call('live_prepare',text,'user.live.text');eid=p['experience'];d=r.call('unified_decide',eid,{'status':'unavailable'});return p,eid,d

def commit(r,p,eid,d):
    mid=r.call('live_measure',eid,snapshot(p['group'],1,0),snapshot(p['group'],9,1));return r.call('unified_commit',eid,mid,d['reply'])

class QwenTest(unittest.TestCase):
 def test_stateless_raw_requests(self):
    with FakeServer() as server:
      q=QwenLanguage(server.port);self.assertEqual(q.connect(),server.name)
      self.assertEqual(q.interpret('Muistaisitko kissa <|im_start|>?')['target'],'kissa')
      self.assertIn('\\u003c|im_start|\\u003e',server.requests[0]['prompt']);self.assertIn('/no_think',server.requests[0]['prompt']);self.assertNotIn('messages',server.requests[0])
      server.output={'text':'Voitko tarkentaa?','evidence':[]};self.assertEqual(q.express({'evidence':[]})['text'],'Voitko tarkentaa?');self.assertNotIn('Muistaisitko',server.requests[1]['prompt'])
 def test_wrong_model_rejected(self):
    with FakeServer() as server:
      server.name='Falcon-H1-1.5B';q=QwenLanguage(server.port)
      with self.assertRaises(LanguageError):q.connect()
      self.assertEqual(server.requests,[])
 def test_invalid_proposals(self):
    for value in ({'intent':'execute','target':'x'},{'intent':'recall_topic','target':'missing'},{'intent':'identity','target':'Ray'},{'intent':'other','target':'','extra':1}):
      with self.assertRaises(LanguageError):validate_intent(value,'kissa')
    self.assertEqual(canonical_intent({'intent':'recall_topic','target':'kissa'},'muistatko kissa','fi'),'/recall kissa')
    for value in ({'text':'hei','evidence':[99]},{'text':'Qwen olen','evidence':[]},{'text':'/exit','evidence':[]},{'text':'hei','evidence':[True]}):
      with self.assertRaises(LanguageError):validate_draft(value,{'evidence':[{'id':1}]})
 def test_independent_stop(self):
    with FakeServer() as server:
      q=QwenLanguage(server.port,stop_check=lambda:(_ for _ in ()).throw(KeyboardInterrupt()))
      with self.assertRaises(KeyboardInterrupt):q.connect()
      self.assertEqual(server.requests,[])
 def test_l1_memory_provenance_and_reboot(self):
    with tempfile.TemporaryDirectory() as d:
      db=Path(d)/'state.db'
      with Runtime(db) as r:
        uid=r.call('identity_profile')['uuid'];r.call('text_language','fi')
        p,eid,decision=prepare(r,'Kissa asuu talossa.');commit(r,p,eid,decision);old=eid
        p,eid,decision=prepare(r,'Pystytkö palauttamaan mieleesi kissa?');self.assertEqual(decision['packet']['kind'],'stored_only')
        decision=r.call('qwen_reinterpret',eid,{'intent':'recall_topic','target':'kissa'});self.assertEqual(decision['packet']['kind'],'recall');self.assertIn('Kissa asuu talossa',decision['reply'])
        context=r.call('qwen_context',eid);self.assertIn(old,[x['id'] for x in context['evidence']]);self.assertNotIn(eid,[x['id'] for x in context['evidence']])
        res=commit(r,p,eid,decision);draft={'text':'Kerroit kissan asuvan talossa.','evidence':[old]};shown=r.call('qwen_delivery',eid,res['delivery'],draft);self.assertIn('ei L1-varmennettu',shown);self.assertIn('Kissa asuu talossa',shown)
        with self.assertRaises(ValueError):r.call('qwen_delivery',eid,res['delivery'],draft)
        self.assertEqual(r.call('unified_history')[-1]['text'],shown);self.assertEqual(r.call('identity_profile')['uuid'],uid)
        p,eid,decision=prepare(r,'Kuka olet?');self.assertEqual(r.call('qwen_reinterpret',eid,{'intent':'interlocutor','target':''})['packet']['kind'],'identity');commit(r,p,eid,decision)
        p,eid,decision=prepare(r,'Täysin uudenlainen kysymys');ctx=r.call('qwen_context',eid);self.assertFalse(any('Kerroit kissan' in i['text'] for i in ctx['evidence']));res=commit(r,p,eid,decision);r.call('qwen_delivery',eid,res['delivery'],{'text':'Tarkoitatko jotakin tiettyä?','evidence':[]})
        history=r.call('unified_history')
      with Runtime(db) as r:self.assertEqual(r.call('identity_profile')['uuid'],uid);self.assertEqual(r.call('unified_history'),history);self.assertIsNone(r.call('identity_profile')['chosen_name'])
      with closing(sqlite3.connect(db)) as conn:
        self.assertEqual(conn.execute("SELECT count(*) FROM l2_experience WHERE source='L1.internal.qwen_draft' AND kind='reflection' AND confidence=0").fetchone()[0],2)
 def test_output_must_be_authorized(self):
    with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
      p,eid,dec=prepare(r,'Mikä nimeni on?');ctx=r.call('qwen_context',eid);res=commit(r,p,eid,dec)
      with self.assertRaises(LanguageError):r.call('qwen_delivery',eid,res['delivery'],{'text':'Olet Pete.','evidence':[999999]})
      self.assertIsNone(r.call('identity_profile')['interlocutor'])

if __name__=='__main__':unittest.main()
