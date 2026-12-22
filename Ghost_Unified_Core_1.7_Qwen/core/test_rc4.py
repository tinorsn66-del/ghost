import json,sqlite3,tempfile,time,unittest,math
from pathlib import Path
from contextlib import closing
from plastic_network import PlasticNetwork
from red_runtime import Runtime
from L2_cognitive.memory import Memory

class RecurrentTests(unittest.TestCase):
    def setUp(self):self.db=sqlite3.connect(':memory:');self.net=PlasticNetwork(self.db)
    def tearDown(self):self.db.close()
    def seed(self):
        self.net.train(1,'first',['concept:a','concept:b'])
        self.net.train(2,'second',['concept:b','concept:c'])
    def test_recurrent_propagation(self):
        self.seed();self.db.execute('UPDATE rc4_unit SET activation=0');self.net._advance({'concept:a':1.});state,_=self.net._advance();self.assertGreater(state['concept:b'],0);state,_=self.net._advance();self.assertGreater(state['concept:c'],0)
    def test_independent_association(self):
        self.seed();results=[]
        for _ in range(10):
            r=self.net.reflect();results.extend(r['hypotheses'] if r else [])
        self.assertEqual(len(results),1);self.assertEqual(results[0]['path'],['concept:a','concept:b','concept:c']);self.assertEqual(set(results[0]['evidence']),{1,2});self.assertEqual(self.net.metrics()['samples'],2)
    def test_no_repetition_after_convergence(self):
        self.seed()
        for _ in range(1000):self.net.reflect()
        old=self.net.metrics();self.assertEqual(old['hypotheses'],1)
        for _ in range(10):self.assertIsNone(self.net.reflect())
        new=self.net.metrics();self.assertGreater(new['recall_visits'],old['recall_visits']);self.assertGreater(new['recurrent_steps'],old['recurrent_steps']);self.assertEqual(old['hypotheses'],new['hypotheses']);self.assertEqual(old['samples'],new['samples'])
    def test_growth_and_strength(self):
        self.seed();w=self.db.execute("SELECT weight FROM rc4_link WHERE src='concept:a' AND dst='concept:b'").fetchone()[0]
        self.net.train(3,'first',['concept:a','concept:b','concept:d']);self.assertEqual(self.net.metrics()['neurons'],4);self.assertGreater(self.db.execute("SELECT weight FROM rc4_link WHERE src='concept:a' AND dst='concept:b'").fetchone()[0],w)
    def test_no_duplicate_learning(self):
        self.seed();old=self.net.metrics();self.assertIsNone(self.net.train(1,'fake',['concept:z']));self.assertEqual(old,self.net.metrics())
    def test_bounded_activation(self):
        self.seed()
        for _ in range(100):
            state,_=self.net._advance({'concept:a':1.});self.assertTrue(all(math.isfinite(x) and abs(x)<=1 for x in state.values()))
    def test_state_restart(self):
        self.seed();before=self.net.metrics();active=self.net._active();self.db.commit();n=PlasticNetwork(self.db);self.assertEqual(n.metrics(),before);self.assertEqual(n._active(),active)
    def test_repeated_reports_not_independent(self):
        self.net.train(1,'report',['file:a','file:b'],origin='L1.internal.self_inspection')
        self.net.train(2,'report',['file:b','file:c'],origin='L1.internal.self_inspection')
        self.assertTrue(all(not (self.net.reflect() or {}).get('hypotheses') for _ in range(10)))
    def test_generic_collection_not_association(self):
        self.net.train(1,'report',['file:a','concept:source_structure'],[('file:a','concept:source_structure')])
        self.net.train(2,'report',['file:b','concept:source_structure'],[('file:b','concept:source_structure')])
        self.assertTrue(all(not (self.net.reflect() or {}).get('hypotheses') for _ in range(10)))
    def test_explicit_report_links(self):
        self.net.train(1,'report',['file:a','file:b','file:c'],[('file:a','file:b')])
        self.assertEqual(self.net.metrics()['synapses'],2)
        self.assertIsNone(self.db.execute("SELECT 1 FROM rc4_link WHERE src='file:a' AND dst='file:c'").fetchone())
    def test_no_association_from_one_event(self):
        self.net.train(1,'single',['concept:a','concept:b','concept:c']);self.assertTrue(all(not (self.net.reflect() or {}).get('hypotheses') for _ in range(8)))

class IntegrationTests(unittest.TestCase):
    def test_free_boot_learns_tool_report(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'db'
            with Runtime(p) as r:
                end=time.monotonic()+8
                while time.monotonic()<end:
                    s=r.call('status')
                    if s['network']['hypotheses']>0 and s['network']['samples']>=2:break
                    time.sleep(.025)
                self.assertGreater(s['network']['hypotheses'],0);self.assertGreaterEqual(s['network']['samples'],2);self.assertEqual(s['failures'],0)
            with closing(sqlite3.connect(p)) as db:
                self.assertEqual(db.execute('PRAGMA quick_check').fetchone()[0],'ok')
                self.assertGreater(db.execute("SELECT count(*) FROM l2_experience WHERE source='L1.internal.recurrent_hypothesis' AND kind='reflection' AND confidence=0").fetchone()[0],0)
    def test_new_input_after_quiet(self):
        with tempfile.TemporaryDirectory() as d:
            with Runtime(Path(d)/'db') as r:
                r.call('observe','alpha','related','beta','test');r.call('observe','beta','related','gamma','test')
                end=time.monotonic()+5
                while time.monotonic()<end:
                    rows=r.call('poll',0,1000)
                    if any(x['payload'].get('path')==['concept:alpha','concept:beta','concept:gamma'] for x in rows):break
                    time.sleep(.025)
                else:self.fail('new input did not produce association')
if __name__=='__main__':unittest.main()
