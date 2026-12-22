import http.server, importlib.util, json, os, subprocess, sys, threading, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("phone_api",ROOT/"scripts/phone_api.py")
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path!="/v1/chat/completions" or self.headers.get("Authorization")!="Bearer test":
            self.send_error(403);return
        body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        result={"model":body["model"],"choices":[{"message":{"content":"mock only"}}],"usage":{"completion_tokens":2}}
        b=json.dumps(result).encode();self.send_response(200);self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
    def log_message(self,*args):pass
class Tests(unittest.TestCase):
    def test_syntax(self):
        for f in (ROOT/"scripts").glob("*.py"):compile(f.read_text(),str(f),"exec")
        for f in (ROOT/"scripts").glob("*.sh"):subprocess.run(["bash","-n",str(f)],check=True)
    def test_api_contract(self):
        with http.server.HTTPServer(("127.0.0.1",0),Handler) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                result=api.complete(f"http://127.0.0.1:{server.server_port}","test","test-model","Hello")
                self.assertEqual(result["reported_model"],"test-model")
                self.assertEqual(result["text"],"mock only")
            finally:server.shutdown();thread.join()
    def test_gate_blocks_unreviewed(self):
        out=subprocess.check_output([sys.executable,str(ROOT/"scripts/compare_quality.py"),str(ROOT/"fixtures/quality_review.json")],text=True)
        self.assertEqual(out.count("NOT ACCEPTED"),2)
    def test_native_host(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            exe=Path(d)/"probe"
            subprocess.run(["g++","-std=c++17","-O2",str(ROOT/"native/probe.cpp"),"-ldl","-o",str(exe)],check=True)
            out=subprocess.check_output([str(exe)],text=True)
            self.assertIn("PASS",out);self.assertIn("Host only",out)
if __name__=="__main__":unittest.main(verbosity=2)
