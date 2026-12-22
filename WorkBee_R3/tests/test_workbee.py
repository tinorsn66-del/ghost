import copy
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import unittest
import urllib.error
import zipfile
from pathlib import Path
from unittest.mock import patch
from workbee.storage import Project, safe, put, extract, load, atomic_json, check_tree
from workbee.engine import Engine, parse_plan, apply_actions
from workbee.providers import API, Mock, PROVIDERS, ProviderError
from workbee.runner import capture, validate_argv, PodmanRunner

CONFIG=Path(__file__).resolve().parents[1]/"config.example.json"


class Temp(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.base=Path(self.tmp.name)
        self.p=Project(self.base,"lab")
    def tearDown(self):
        self.tmp.cleanup()


class StorageTests(Temp):
    def test_revision_and_restore(self):
        old=self.p.current().name
        stage=self.p.stage()
        put(stage,"a/file.txt",b"hello")
        new=self.p.commit(stage,"test")
        self.assertEqual(self.p.current().name,new)
        self.p.restore(old)
        self.assertFalse((self.p.current()/"a").exists())
        self.p.restore(new)
        self.assertEqual((self.p.current()/"a/file.txt").read_bytes(),b"hello")
    def test_unsafe_paths(self):
        root=self.p.current()
        for name in ("../escape","/etc/passwd","a/../../b","a//b","a/./b","a\\b",".env","foo/api_key.txt","secret.pem"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                safe(root,name)
    def test_symlink_hardlink(self):
        root=self.p.current()
        outside=self.base/"outside";outside.write_text("KEEP")
        (root/"link").symlink_to(outside)
        with self.assertRaises(ValueError):safe(root,"link")
        (root/"link").unlink()
        os.link(outside,root/"hard")
        with self.assertRaises(ValueError):check_tree(root)
        self.assertEqual(outside.read_text(),"KEEP")
    def test_zip_tar(self):
        root=self.p.stage()
        with zipfile.ZipFile(root/"good.zip","w") as z:z.writestr("a/b.txt","zip")
        with tarfile.open(root/"good.tar","w") as t:
            i=tarfile.TarInfo("file.txt");i.size=3;t.addfile(i,io.BytesIO(b"tar"))
        extract(root,"good.zip","zipout");extract(root,"good.tar","tarout")
        self.assertEqual((root/"zipout/a/b.txt").read_text(),"zip")
        self.assertEqual((root/"tarout/file.txt").read_text(),"tar")
    def test_archive_traversal(self):
        root=self.p.stage()
        with zipfile.ZipFile(root/"bad.zip","w") as z:z.writestr("../escaped.txt","NO")
        with self.assertRaises(ValueError):extract(root,"bad.zip","out")
        self.assertFalse((root/"escaped.txt").exists())
    def test_tar_link(self):
        root=self.p.stage()
        with tarfile.open(root/"bad.tar","w") as t:
            i=tarfile.TarInfo("link");i.type=tarfile.SYMTYPE;i.linkname="/etc/passwd";t.addfile(i)
        with self.assertRaises(ValueError):extract(root,"bad.tar","out")
    def test_size_limits(self):
        with self.assertRaises(ValueError):put(self.p.current(),"big",b"x"*(8*1024*1024+1))


class APItests(unittest.TestCase):
    def test_all_adapters(self):
        class Fake:
            def open(self,req,timeout):
                self.req=req
                return io.BytesIO(json.dumps({"choices":[{"message":{"content":"ok"},"finish_reason":"stop"}],"usage":{"total_tokens":9}}).encode())
        for name,(url,key,field) in PROVIDERS.items():
            f=Fake()
            with patch.dict(os.environ,{key:"FAKE"}):
                result=API(name,{"model":"test-model","max_tokens":123},5,f).ask("role","goal")
            self.assertEqual(result,("ok",{"total_tokens":9}))
            self.assertEqual(f.req.full_url,url)
            self.assertEqual(f.req.get_header("Authorization"),"Bearer FAKE")
            self.assertEqual(json.loads(f.req.data)[field],123)
    def test_http_failure(self):
        class Fake:
            def open(self,req,timeout):
                raise urllib.error.HTTPError(req.full_url,429,"secret",{},None)
        with patch.dict(os.environ,{"OPENAI_API_KEY":"FAKE"}):
            with self.assertRaisesRegex(ProviderError,"HTTP 429"):
                API("chatgpt",{"model":"test","max_tokens":128},5,Fake()).ask("a","b")
    def test_missing_key(self):
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaises(ProviderError):
                API("grok",{"model":"test","max_tokens":128},5).ask("a","b")


class EngineTests(Temp):
    def make(self,rounds=1,calls=5,adapters=None,runner=None):
        cfg=load(CONFIG);cfg["rounds"]=rounds;cfg["max_calls"]=calls
        job=self.base/"job.json"
        atomic_json(job,{"goal":"test","round":0,"rounds":rounds,"calls":0,"max_calls":calls,"messages":[],"history":[]})
        return Engine(self.base,self.p,cfg,job,False,runner,adapters)
    def test_full_two_rounds(self):
        e=self.make(2,10);s=e.run()
        self.assertEqual(s["status"],"done");self.assertEqual(s["calls"],10)
        self.assertEqual(len(s["history"]),2)
        self.assertIn("WORKBEE_OK",s["history"][1]["results"][-1]["output"])
        self.assertEqual(len(s["messages"]),10)
        self.assertEqual(load(e.job)["round"],2)
    def test_parallel_and_forwarding(self):
        barrier=threading.Barrier(3)
        seen=[]
        class Spy(Mock):
            def ask(self,system,prompt):
                if system.startswith("ADVISE"):barrier.wait(2)
                if system.startswith("PLAN"):seen.append(prompt)
                if system.startswith("REVIEW"):seen.append(prompt)
                return super().ask(system,prompt)
        e=self.make(adapters={n:Spy(n) for n in PROVIDERS})
        self.assertEqual(e.run()["status"],"done")
        self.assertIn("gemini:",seen[0]);self.assertIn("grok:",seen[0])
        self.assertIn("WORKBEE_OK",seen[1])
    def test_error_no_commit(self):
        class Fail:
            def run(self,root,argv):return {"exit_code":1,"reason":None,"output":"FAIL"}
        old=self.p.current()
        e=self.make(runner=Fail());s=e.run()
        self.assertFalse(s["feedback"]["tests_passed"]);self.assertEqual(self.p.current(),old)
    def test_invalid_plan_no_commit(self):
        class Bad(Mock):
            def ask(self,system,prompt):
                if system.startswith("PLAN"):return '{"summary":"bad","actions":[{"op":"WRITE","path":"../outside","content":"bad"}]}',{}
                return super().ask(system,prompt)
        old=self.p.current();e=self.make(adapters={n:Bad(n) for n in PROVIDERS})
        self.assertEqual(e.run()["status"],"paused")
        self.assertEqual(self.p.current(),old)
    def test_budget_and_resume(self):
        e=self.make(2,5);s=e.run()
        self.assertEqual(s["round"],1);self.assertEqual(s["calls"],5);self.assertEqual(s["status"],"paused")
        e.state["max_calls"]=10;e.save()
        self.assertEqual(e.run()["status"],"done")
    def test_stop(self):
        (self.base/"STOP").touch()
        e=self.make();s=e.run()
        self.assertEqual(s["calls"],0);self.assertEqual(s["status"],"paused")
    def test_schema_rejected(self):
        with self.assertRaises(ValueError):parse_plan('{"summary":"x","actions":[{"op":"HOST_EXEC","argv":["id"]}]}')
    def test_no_exec_no_commit(self):
        class NoTest(Mock):
            def ask(self,system,prompt):
                if system.startswith("PLAN"):return '{"summary":"x","actions":[{"op":"WRITE","path":"x","content":"x"}]}',{}
                return super().ask(system,prompt)
        old=self.p.current();e=self.make(adapters={n:NoTest(n) for n in PROVIDERS})
        self.assertFalse(e.run()["feedback"]["tests_passed"]);self.assertEqual(self.p.current(),old)


class RunnerTests(unittest.TestCase):
    def test_output(self):
        r=capture([sys.executable,"-c","print('ok')"],3,lambda:False)
        self.assertEqual(r["exit_code"],0);self.assertEqual(r["output"],"ok\n")
    def test_timeout(self):
        r=capture([sys.executable,"-c","import time;time.sleep(10)"],0.2,lambda:False)
        self.assertEqual(r["reason"],"TIMEOUT")
    def test_running_stop(self):
        start=time.monotonic()
        r=capture([sys.executable,"-c","import time;time.sleep(10)"],3,lambda:time.monotonic()-start>0.2)
        self.assertEqual(r["reason"],"STOP")
    def test_output_limit(self):
        r=capture([sys.executable,"-c","print('x'*100000)"],3,lambda:False)
        self.assertEqual(r["reason"],"OUTPUT_LIMIT");self.assertLessEqual(len(r["output"]),32768)
    def test_no_host_command(self):
        with self.assertRaises(ValueError):validate_argv(["sudo","id"])
    def test_podman_command_safety(self):
        cfg=load(CONFIG)
        with patch("workbee.runner.shutil.which",return_value="/usr/bin/podman"),patch("workbee.runner.os.getuid",return_value=1000),patch("workbee.runner.subprocess.run") as run:
            run.return_value.returncode=0;run.return_value.stdout="true"
            r=PodmanRunner(cfg,lambda:False)
            with tempfile.TemporaryDirectory() as d,patch("workbee.runner.capture",return_value={"exit_code":0}) as cap:
                r.run(Path(d),["python3","test.py"])
                cmd=cap.call_args.args[0]
                for arg in ("--network=none","--read-only","--cap-drop=ALL","--pull=never","--userns=keep-id","--http-proxy=false"):
                    self.assertIn(arg,cmd)
                self.assertIn(str(Path(d).resolve())+":/work:ro,Z",cmd)
                self.assertNotIn("OPENAI_API_KEY",cap.call_args.args[3])


if __name__=="__main__":unittest.main()
