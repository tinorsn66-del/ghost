import json
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from workbee.browser import BrowserJobs, render_job
from workbee.providers import Mock
from workbee.runner import DemoRunner
from workbee.storage import load
from workbee.localmodel import LocalModel

CONFIG=Path(__file__).resolve().parents[1]/"config.example.json"
class LocalTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
        self.cfg=load(CONFIG)
    def tearDown(self):
        self.temp.cleanup()
    def test_autodemo_two_rounds(self):
        store=BrowserJobs(self.base,self.cfg,True)
        s=store.create("lab","test",2,["chatgpt","gemini","grok"])
        store.start_auto(s["id"])
        store.auto_worker.join(10)
        state=store.get(s["id"])
        self.assertEqual(state["phase"],"done")
        self.assertEqual(len(state["history"]),2)
        self.assertTrue(state["feedback"]["tests_passed"])
        self.assertIn("WORKBEE_OK",state["feedback"]["results"][-1]["output"])
    def test_real_browser_refuses_auto(self):
        store=BrowserJobs(self.base,self.cfg)
        s=store.create("lab","test",1,["chatgpt"])
        with self.assertRaises(ValueError):store.start_auto(s["id"])
    def test_local_http_complete_round(self):
        requests=[]
        class Fake(BaseHTTPRequestHandler):
            def log_message(self,*a):pass
            def do_POST(self):
                assert self.path=="/v1/chat/completions"
                data=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                requests.append(data)
                prompt=data["messages"][0]["content"]
                phase="PLAN" if "Vastaa vain JSON-objektina" in prompt else "REVIEW" if "Arvioi mitatut tulokset" in prompt else "ADVISE"
                reply,_=Mock("chatgpt").ask(phase,prompt)
                raw=json.dumps({"choices":[{"message":{"content":reply},"finish_reason":"stop"}]}).encode()
                self.send_response(200);self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
        server=ThreadingHTTPServer(("127.0.0.1",0),Fake)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            self.cfg["local_role_models"]={"gemini":"research-model","grok":"critic-model"}
            store=BrowserJobs(self.base,self.cfg,False,runner_factory=lambda stop:DemoRunner(stop))
            s=store.create("lab","test",1,["chatgpt","gemini","grok"],"main-model",server.server_port)
            store.start_auto(s["id"]);store.auto_worker.join(10)
            state=store.get(s["id"])
            self.assertEqual(state["phase"],"approval")
            self.assertIsNone(store.worker)
            self.assertEqual(len(requests),4)
            self.assertNotIn("grok.com",render_job(store,state,"token"))
            store.approve(s["id"])
            store.start_auto(s["id"]);store.auto_worker.join(10)
            state=store.get(s["id"])
            self.assertEqual(state["phase"],"done")
            self.assertEqual(len(requests),5)
            self.assertEqual(state["local_calls"],5)
            self.assertTrue(state["feedback"]["tests_passed"])
            self.assertIn("WORKBEE_OK",requests[-1]["messages"][0]["content"])
            self.assertEqual([x["model"] for x in requests],["main-model","research-model","critic-model","main-model","critic-model"])
        finally:server.shutdown();server.server_close();thread.join()
    def test_local_failure_pauses_and_keeps_attempt(self):
        class Fail:
            def ask(self,prompt,phase):raise RuntimeError("offline")
        store=BrowserJobs(self.base,self.cfg,False,local_factory=lambda p,m:Fail())
        s=store.create("lab","test",1,["chatgpt"],"local",11434)
        store.start_auto(s["id"]);store.auto_worker.join(5)
        state=store.get(s["id"])
        self.assertEqual(state["phase"],"advice")
        self.assertEqual(state["local_calls"],1)
        self.assertIn("offline",state["error"])
    def test_local_cloud_name_rejected(self):
        with self.assertRaises(ValueError):LocalModel(11434,"model:cloud")
    def test_automatic_stop(self):
        store=BrowserJobs(self.base,self.cfg,True)
        s=store.create("lab","test",1,["chatgpt"])
        store.stop()
        with self.assertRaises(RuntimeError):store.start_auto(s["id"])
        self.assertEqual(store.get(s["id"])["phase"],"advice")
