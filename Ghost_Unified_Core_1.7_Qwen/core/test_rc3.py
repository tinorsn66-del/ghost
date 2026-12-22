import json,sqlite3,tempfile,time,unittest,threading
from contextlib import closing
from pathlib import Path
from L2_cognitive.memory import Memory
from L2_cognitive.async_brainstem import AsyncBrainstem
from red_core import RedCore,FEATURES
from plastic_network import PlasticNetwork
from red_runtime import Runtime,InstanceBusy
from L3_self_evolution.model_lab import evaluate
from migrate_memory import migrate

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'db';self.open()
    def open(self):
        self.db=sqlite3.connect(self.path);self.mem=Memory(self.db);self.bus=AsyncBrainstem(self.mem)
        self.bus.register('L3.rc3.structure',lambda _: {'architecture':{'files':[],'issues':[]}})
        self.bus.register('L3.rc3.model_lab',evaluate)
        from passive_processing import analyze_text
        self.bus.register('L4.rc3.text',analyze_text);self.core=RedCore(self.mem,self.bus)
    def close(self):self.bus.close();self.db.close()
    def tearDown(self):self.close();self.tmp.cleanup()
    def drain(self):
        end=time.monotonic()+8
        while time.monotonic()<end:
            self.bus.pump();changed=self.core.step()
            if not changed and not self.bus.running and not self.core.status()['pending_gnb']:return
            if not changed:time.sleep(.002)
        self.fail('test workload did not converge')
    def obs(self,s,r,o):return self.core.observe(s,r,o,'synthetic.test')
    def paths(self):return [json.loads(p)['path'] for (p,) in self.db.execute('SELECT payload FROM rc3_thought WHERE valid=1')]
    def test_empty_self_model(self):
        self.drain();s=self.core.status();self.assertEqual(s['identity'],self.mem.identity);self.assertEqual(s['self_model']['identity'],self.mem.identity);self.assertGreater(s['network']['neurons'],0)
        self.assertIn('simulate',[r['payload'].get('action') for r in self.mem.poll(0,1000) if r['topic']=='cognition'])
    def test_branches_kept(self):
        for a,b in [('a','b'),('b','c'),('b','d'),('d','e')]:self.obs(a,'is_a',b)
        self.drain();self.assertIn(['a','b','c'],self.paths());self.assertIn(['a','b','d','e'],self.paths())
    def test_long_path(self):
        for i in range(12):self.obs(str(i),'is_a',str(i+1))
        self.drain();self.assertIn([str(i) for i in range(13)],self.paths())
    def test_late_edge(self):
        self.obs('a','is_a','b');self.drain();self.obs('b','is_a','c');self.drain();self.obs('c','is_a','d');self.drain();self.assertIn(['a','b','c','d'],self.paths())
    def test_reverse_ingestion(self):
        self.obs('c','is_a','d');self.obs('b','is_a','c');self.drain();self.obs('a','is_a','b');self.drain();self.assertIn(['a','b','c','d'],self.paths())
    def test_direct_contradiction_revises(self):
        self.obs('a','is_a','b');self.obs('b','is_a','c');self.drain();self.assertIn(['a','b','c'],self.paths());self.obs('a','not_is_a','c');self.drain();self.assertNotIn(['a','b','c'],self.paths());self.assertGreater(self.db.execute('SELECT count(*) FROM l2_experience WHERE revision_of IS NOT NULL').fetchone()[0],0)
    def test_edge_contradiction(self):
        self.obs('a','is_a','b');self.obs('b','is_a','c');self.drain();self.obs('b','not_is_a','c');self.drain();self.assertNotIn(['a','b','c'],self.paths())
    def test_hypothesis_not_fact(self):
        self.obs('a','related','b');self.obs('b','related','c');self.drain();self.assertEqual(self.db.execute("SELECT kind FROM l2_experience WHERE source='L1.internal.reasoning'").fetchone()[0],'reflection')
    def test_cycle(self):
        self.obs('a','is_a','b');self.obs('b','is_a','a');self.drain();self.assertEqual(self.paths(),[])
    def test_restart_agenda(self):
        for a,b in [('a','b'),('b','c'),('b','d')]:self.obs(a,'is_a',b)
        for _ in range(4):self.core.step()
        identity=self.mem.identity;self.close();self.open();self.drain();self.assertEqual(identity,self.mem.identity);self.assertIn(['a','b','c'],self.paths());self.assertIn(['a','b','d'],self.paths())
    def test_no_self_training_on_simulated_data(self):
        self.obs('a','is_a','b');self.drain();n=self.core.net.metrics()['samples'];self.drain();self.assertEqual(n,self.core.net.metrics()['samples']);self.assertEqual(n,3)
    def test_no_fake_repetitions(self):
        self.drain();n=self.db.execute("SELECT count(*) FROM l2_bus WHERE topic='cognition'").fetchone()[0]
        for _ in range(30):self.core.step()
        self.assertEqual(n,self.db.execute("SELECT count(*) FROM l2_bus WHERE topic='cognition'").fetchone()[0])
    def test_feedback_adapts(self):
        self.core.feedback('derive',False);self.core.feedback('derive',True);self.drain();self.assertEqual(self.core.status()['action_feedback']['derive'],{'success':1,'failure':1})
    def test_l4_gnb(self):
        self.core.observe_text('one two one','synthetic.text');self.drain();row=self.db.execute("SELECT payload FROM l2_experience WHERE source='L1.internal.text_analysis'").fetchone();self.assertEqual(json.loads(row[0])['measurements']['terms'],{'one':2,'two':1});self.assertTrue(any(r['payload'].get('from')=='L4.rc3.text' for r in self.mem.poll(0,1000) if r['topic']=='gnb.response'))
    def test_model_jobs_no_duplicates(self):
        for i in range(32):self.obs(str(i),'abc'[i%3],'x')
        self.drain();n=self.db.execute("SELECT count(*) FROM rc3_commands WHERE port='L3.rc3.model_lab'").fetchone()[0];self.assertGreaterEqual(n,1);self.assertLessEqual(n,4);self.assertEqual(self.core.status()['pending_gnb'],0)
    def test_features(self):self.drain();self.assertEqual(set(self.core.status()['activity']),set(FEATURES))
    def test_gnb_atomic_failure(self):
        def bad(_):raise ValueError('reject transaction')
        with self.assertRaises(ValueError):self.bus.submit('L4.rc3.text',{'text':'x'},on_submit=bad)
        self.assertEqual(self.db.execute('SELECT count(*) FROM gnb_jobs').fetchone()[0],0)
    def test_gnb_failed_handler(self):
        self.bus.register('L3.bad',lambda _:1/0);rid=self.bus.submit('L3.bad',{});self.drain();self.assertFalse(self.bus.result(rid)['ok'])
    def test_memory_copy(self):
        self.drain();identity=self.mem.identity;dest=Path(self.tmp.name)/'copy';self.assertEqual(migrate(self.path,dest),identity)
        with closing(sqlite3.connect(dest)) as db:self.assertEqual(db.execute('PRAGMA quick_check').fetchone()[0],'ok')
        with self.assertRaises(FileExistsError):migrate(self.path,dest)

class NetworkTests(unittest.TestCase):
    def test_learning(self):
        db=sqlite3.connect(':memory:');n=PlasticNetwork(db);loss=[n.train(i,'a' if i%2 else 'b')['loss'] for i in range(1,81)];self.assertLess(sum(loss[-10:])/10,sum(loss[:10])/10);self.assertGreater(n.metrics()['prediction_weights'],0);db.close()
    def test_structure_growth(self):
        db=sqlite3.connect(':memory:');n=PlasticNetwork(db);n.activate_order(2)
        for i,x in enumerate('ababcbabcb',1):n.train(i,x)
        self.assertGreater(db.execute("SELECT count(*) FROM rc4_head WHERE src LIKE 'pair:%'").fetchone()[0],0);db.close()
    def test_lab_same_samples(self):
        a=evaluate({'labels':list('abac')*20});self.assertEqual(a['evaluated'],78);self.assertLess(a['losses']['2'],a['losses']['1'])

class RuntimeTests(unittest.TestCase):
    def test_lock_and_restart(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'db'
            with Runtime(p) as r:
                identity=r.call('status')['identity'];r.call('observe','a','is_a','b','test');r.call('observe','b','is_a','c','test')
                with self.assertRaises(InstanceBusy):Runtime(p)
            with Runtime(p) as r:
                end=time.monotonic()+3
                while time.monotonic()<end and not r.call('infer','a'):time.sleep(.01)
                self.assertEqual(r.call('status')['identity'],identity);self.assertTrue(r.call('infer','a'))
    def test_no_network_by_default(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):Runtime(Path(d)/'db',network=True)
    def test_bad_user_request_does_not_stop(self):
        with tempfile.TemporaryDirectory() as d:
            with Runtime(Path(d)/'db') as r:
                with self.assertRaises(ValueError):r.call('observe','','r','x','test')
                self.assertTrue(r.call('status')['identity'])

if __name__=='__main__':unittest.main()
