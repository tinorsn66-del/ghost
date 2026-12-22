import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.parse import urlencode
from workbee.browser import BrowserJobs, handler, render_job
from workbee.storage import Project, load

CONFIG=Path(__file__).resolve().parents[1]/"config.example.json"
class BrowserTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
        self.store=BrowserJobs(self.base,load(CONFIG),True)
    def tearDown(self):
        if self.store.worker:self.store.worker.join(10)
        self.temp.cleanup()
    def create(self,rounds=1):
        return self.store.create("lab","test",rounds,["chatgpt","gemini","grok"])
    def to_approval(self,s):
        for name in s["providers"]:self.store.demo_answer(s["id"],name,"advice")
        self.store.demo_answer(s["id"],"chatgpt","plan")
    def test_end_to_end_and_resume(self):
        s=self.create(2);job=s["id"]
        self.to_approval(s)
        self.store.approve(job)
        self.store.worker.join(10)
        s=self.store.get(job)
        self.assertEqual(s["phase"],"review")
        self.assertTrue(s["feedback"]["tests_passed"])
        self.assertIn("WORKBEE_OK",self.store.prompts(s)["grok"])
        self.store.demo_answer(job,"grok","review")
        # Reload from disk, including previous result.
        self.store=BrowserJobs(self.base,load(CONFIG),True)
        s=self.store.get(job)
        self.assertEqual(s["round"],2)
        self.assertIn("WORKBEE_OK",self.store.prompts(s)["gemini"])
        self.to_approval(s);self.store.approve(job);self.store.worker.join(10)
        self.store.demo_answer(job,"grok","review")
        s=self.store.get(job)
        self.assertEqual(s["phase"],"done");self.assertEqual(len(s["history"]),2)
    def test_no_execution_until_approval(self):
        s=self.create();self.to_approval(s)
        self.assertIsNone(self.store.worker)
        self.assertEqual(Project(self.base,s["project"]).current().name,s["revision"])
        self.store.reject(s["id"])
        self.assertEqual(self.store.get(s["id"])["phase"],"plan")
    def test_bad_plan_never_executes(self):
        s=self.create()
        for name in s["providers"]:self.store.demo_answer(s["id"],name,"advice")
        with self.assertRaises(ValueError):
            self.store.answer(s["id"],"chatgpt",'{"summary":"bad","actions":[{"op":"HOST_EXEC"}]}',"plan")
        self.assertIsNone(self.store.worker)
    def test_stop(self):
        s=self.create();self.to_approval(s);self.store.stop()
        with self.assertRaises(RuntimeError):self.store.approve(s["id"])
        self.store.clear_stop();self.store.approve(s["id"]);self.store.worker.join(10)
        self.assertTrue(self.store.get(s["id"])["feedback"]["tests_passed"])
    def test_escape_prompt(self):
        s=self.store.create("lab","</textarea><script>alert(1)</script>",1,["grok"])
        rendered=render_job(self.store,s,"token")
        self.assertNotIn("<script>alert",rendered)
        self.assertIn("&lt;script&gt;",rendered)
    def test_real_mode_no_demo_answer(self):
        store=BrowserJobs(self.base,load(CONFIG),False)
        s=store.create("real","test",1,["grok"])
        with self.assertRaises(ValueError):store.demo_answer(s["id"],"grok","advice")
    def test_http_loopback_auth_and_submission(self):
        server=ThreadingHTTPServer(("127.0.0.1",0),handler(self.store,"token"))
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        p=server.server_port
        try:
            def request(method,path,body=None,headers=None):
                c=http.client.HTTPConnection("127.0.0.1",p,timeout=5)
                c.request(method,path,body,headers or {})
                r=c.getresponse();data=r.read();status=r.status;location=r.getheader("Location");c.close()
                return status,data,location
            self.assertEqual(request("GET","/")[0],403)
            self.assertEqual(request("GET","/?t=token")[0],200)
            self.assertEqual(request("GET","/?t=token",headers={"Host":"evil.test"})[0],403)
            payload=urlencode({"token":"token","action":"create","project":"lab","goal":"test","rounds":"1","provider":"grok","consent":"yes"})
            headers={"Content-Type":"application/x-www-form-urlencoded","Origin":f"http://127.0.0.1:{p}"}
            self.assertEqual(request("POST","/action",payload,{"Content-Type":headers["Content-Type"],"Origin":"https://evil.test"})[0],403)
            privacy_headers={"Content-Type":headers["Content-Type"],"Origin":"null","Sec-Fetch-Site":"same-origin"}
            self.assertEqual(request("POST","/action",payload,privacy_headers)[0],303)
            self.assertEqual(request("POST","/action",payload,{"Content-Type":headers["Content-Type"],"Origin":"null","Sec-Fetch-Site":"cross-site"})[0],403)
            self.assertEqual(request("POST","/action",payload,{"Content-Type":headers["Content-Type"],"Origin":"null"})[0],303)
            self.assertEqual(request("POST","/action",payload,{"Content-Type":headers["Content-Type"],"Sec-Fetch-Site":"same-origin"})[0],303)
            self.assertEqual(request("POST","/action",payload.replace("token=token","token=bad"),privacy_headers)[0],403)
            self.assertEqual(request("POST","/action",payload,{"Content-Type":headers["Content-Type"]})[0],303)
            self.assertEqual(request("POST","/action",payload+"&provider=",headers)[0],303)
            status,_,loc=request("POST","/action",payload,headers)
            self.assertEqual(status,303)
            status,body,_=request("GET",loc);self.assertEqual(status,200)
            self.assertIn(b"grok.com",body)
            self.assertEqual(request("POST","/action",b"token=%FF",headers)[0],403)
        finally:server.shutdown();server.server_close();thread.join()
