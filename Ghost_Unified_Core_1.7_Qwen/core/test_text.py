import json,sqlite3,tempfile,time,unittest
from pathlib import Path
from L2_cognitive.memory import Memory
from red_runtime import Runtime
from ghost_live import prepare_memory
from ghost_recovery import symbolic_command

class MockGPU:
    def pulse(self,group):return {'activity':.01},{'activity':.012}
    def snapshot(self):return {'activity':.012}

class TextTests(unittest.TestCase):
    def test_explicit_memory_command(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'old.db';dst=Path(d)/'new.db'
            with sqlite3.connect(src) as db:
                m=Memory(db);uid=m.identity;m.record('observation',{'text':'Vanha muisto: sininen omena'},'user.cli',1.)
            self.assertEqual(prepare_memory(src,dst),uid)
            with Runtime(dst) as r:
                r.call('text_language','fi');p=json.loads(symbolic_command(r,MockGPU(),'/recall omena'))
                self.assertEqual(p['lang'],'fi');self.assertIn('sininen omena',p['items'][0]);self.assertEqual(r.call('status')['identity'],uid)
                with self.assertRaises(ValueError):symbolic_command(r,MockGPU(),'moi')
            with sqlite3.connect(src) as db:self.assertEqual(db.execute('select count(*) from l2_experience').fetchone()[0],1)
    def test_l1_content_enforced(self):
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
            eid=r.call('live_prepare','/recall omena','user.live.text')['experience'];p=r.call('text_decide',eid)
            text=json.dumps(p,ensure_ascii=False,sort_keys=True)
            with self.assertRaises(ValueError):r.call('text_commit',eid,0,'invented response')
            r.call('text_commit',eid,0,text)
            with self.assertRaises(ValueError):r.call('text_commit',eid,0,text)
    def test_structured_reasoning(self):
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
            nn=MockGPU();r.call('text_language','en')
            self.assertEqual(json.loads(symbolic_command(r,nn,'/observe "lynx" "is_a" "cat"'))['kind'],'learned_claim')
            symbolic_command(r,nn,'/observe "cat" "is_a" "animal"')
            until=time.monotonic()+8
            while time.monotonic()<until:
                if r.call('infer','lynx'):break
                time.sleep(.025)
            else:self.fail('inference not created')
            out=json.loads(symbolic_command(r,nn,'/infer lynx'));self.assertEqual(out['kind'],'knowledge');self.assertIn(['lynx','is_a','animal'],out['deductions'])
    def test_missing_memory_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'missing';dest=Path(d)/'new.db'
            with self.assertRaises(FileNotFoundError):prepare_memory(p,dest)
            self.assertFalse(dest.exists())
if __name__=='__main__':unittest.main()
