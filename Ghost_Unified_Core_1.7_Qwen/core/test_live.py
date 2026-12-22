import json, tempfile, unittest, sqlite3, sys
from pathlib import Path
from unittest.mock import patch
from L2_cognitive.memory import Memory
from ghost_live import NeuralWorker, prepare_memory, identity, validate_snapshot, CHANNELS
from red_runtime import Runtime

class LiveTests(unittest.TestCase):
    def test_existing_identity_and_owner(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'old.db';dst=Path(d)/'new.db'
            db=sqlite3.connect(src);m=Memory(db);uid=m.identity
            eid=m.record('observation',{'text':'Vanha muisto omena'},'user.cli',1.);db.close()
            self.assertEqual(prepare_memory(src,dst),uid)
            self.assertEqual(identity(src),uid)
            with Runtime(dst) as r:
                self.assertEqual(r.call('status')['identity'],uid)
                x=r.call('live_prepare','Omena on tuttu','user.live.text')
                self.assertTrue(0<=x['group']<244)
                self.assertIn(eid,[a['id'] for a in r.call('live_context','omena')['recent']])
                mid=r.call('live_measure',x['experience'],{'a':0},{'a':1})
                rid=r.call('live_reply',x['experience'],mid,'Mittaustieto','native_measurement')
            with sqlite3.connect(dst) as db:
                self.assertEqual(db.execute('select source from l2_experience where id=?',(rid,)).fetchone()[0],'L1.internal.live_reply')
            with sqlite3.connect(src) as db:
                self.assertEqual(db.execute('select count(*) from l2_experience').fetchone()[0],1)
            self.assertEqual(prepare_memory(src,dst),uid)
    def test_no_new_identity(self):
        with tempfile.TemporaryDirectory() as d:
            dst=Path(d)/'new.db'
            with self.assertRaises(ValueError):prepare_memory(None,dst)
            self.assertFalse(dst.exists())
    def test_worker_protocol(self):
        with tempfile.TemporaryDirectory() as d:
            script=Path(d)/'mock.py';state=Path(d)/'state.json'
            sample={'cycle':0,'ack':0,'activity':.01,'active':10,'saturated':0,'group':0,'input_activity':.01,'other_activity':.01,'chemistry':{k:.2 for k in CHANNELS}}
            script.write_text('import sys,json\ns='+repr(sample)+'\nprint("LIVE "+json.dumps(s),flush=True)\nfor line in sys.stdin:\n if line.strip()=="STOP":break\n _,seq,group,amp,steps=line.split();s.update(ack=int(seq),group=int(group),cycle=s["cycle"]+int(steps),activity=.012);print("LIVE "+json.dumps(s),flush=True)\n')
            with NeuralWorker([sys.executable,'-u',str(script)],state) as worker:
                b,a=worker.pulse(42);self.assertEqual(a['group'],42);self.assertEqual(a['ack'],1);self.assertEqual(b['activity'],.01)
                self.assertEqual(worker.pulse(0)[1]['ack'],2)
            self.assertEqual(worker.p.returncode,0)
            self.assertTrue(state.exists())
            sample['saturated']=1
            with self.assertRaises(RuntimeError):validate_snapshot(sample)
if __name__=='__main__':unittest.main()
