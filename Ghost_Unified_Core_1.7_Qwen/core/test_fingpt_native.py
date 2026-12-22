import json, threading, unittest, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from l1_semantic import LocalSemantic, MODEL_STEM
from ghost_recovery import check_stop, model_service

class NativeTests(unittest.TestCase):
    def setUp(self):
        self.name='koboldcpp/'+MODEL_STEM; self.requests=[]; self.answer='Tämä on testivastaus.'
        owner=self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*a):pass
            def send_json(self,d):
                b=json.dumps(d).encode(); self.send_response(200); self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
            def do_GET(self):
                owner.requests.append((self.path,None));self.send_json({'value':16000} if self.path=='/api/extra/true_max_context_length' else {'result':owner.name})
            def do_POST(self):
                payload=json.loads(self.rfile.read(int(self.headers['Content-Length'])));owner.requests.append((self.path,payload));self.send_json({'results':[{'text':owner.answer,'finish_reason':'stop'}]})
        self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.addCleanup(self.server.server_close);self.addCleanup(self.thread.join,2);self.addCleanup(self.server.shutdown)
        self.model=LocalSemantic(self.server.server_port)
    def job(self,mode='user'):
        return {'mode':mode,'text':'Mitä muistat omenasta?' if mode=='user' else '{"action":"derive","subject":"omena"}', 'context':{'language':'fi','records':[{'text':'sininen omena'}], 'history':[{'role':'user','content':'Hei'},{'role':'assistant','content':'Moi'}]}}
    def test_native_endpoint_and_history(self):
        self.assertEqual(self.model.generate(self.job()),self.answer)
        self.assertEqual([x[0] for x in self.requests],['/api/v1/model','/api/extra/true_max_context_length','/api/v1/generate'])
        p=self.requests[-1][1];self.assertNotIn('messages',p);self.assertEqual(p['max_context_length'],16000)
        self.assertIn('sininen omena',p['prompt']);self.assertNotIn('Tekoäly: Moi',p['prompt']);self.assertNotIn('Ghost: Moi',p['prompt']);self.assertTrue(p['prompt'].endswith('Käyttäjän nykyinen viesti: Mitä muistat omenasta?\nTekoälyn vastaus:'))
    def test_wrong_model_refused(self):
        self.name='koboldcpp/Qwen3-4B-Q4_K_M';self.assertRaises(ValueError,self.model.generate,self.job());self.assertEqual(len(self.requests),1)
    def test_event_is_not_user(self):
        self.answer='[SILENCE]';self.assertIsNone(self.model.generate(self.job('event')));p=self.requests[-1][1]['prompt'];self.assertIn('L1:n sisäinen tapahtuma (ei Rayn viesti)',p);self.assertNotIn('Ray: "[Internal',p)
    def test_external_model_remains_running(self):
        with model_service(self.model,self.server.server_port,external=True) as m:self.assertIs(m,self.model)
        self.assertEqual(self.model.models(),self.name)
    def test_external_stop(self):
        with tempfile.TemporaryDirectory() as d,patch('ghost_recovery.STOP_FILE',Path(d)/'STOP'):
            check_stop();(Path(d)/'STOP').touch();self.assertRaises(KeyboardInterrupt,check_stop)
if __name__=='__main__':unittest.main()
