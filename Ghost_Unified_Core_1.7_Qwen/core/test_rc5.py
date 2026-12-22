import math, sqlite3, unittest, tempfile, time
from pathlib import Path
from plastic_network import PlasticNetwork
from red_runtime import Runtime

class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');self.net=PlasticNetwork(self.db)
    def tearDown(self):self.db.close()
    def seed(self):
        for i,(a,b) in enumerate(zip('abcd','bcde'),1):self.net.train(i,str(i),['concept:'+a,'concept:'+b])
    def test_new_neurons_at_baseline(self):
        self.net.neuron('a');self.net.neuron('b')
        self.assertEqual(self.net._active(),{'a':PlasticNetwork.BASELINE,'b':PlasticNetwork.BASELINE})
        self.assertEqual(self.net.metrics()['active_units'],0)
    def test_stable_baseline_without_drive(self):
        self.seed()
        for _ in range(1000):self.net._advance()
        self.assertTrue(all(abs(v-PlasticNetwork.BASELINE)<1e-8 for v in self.net._active().values()))
        self.assertEqual(self.net.metrics()['baseline_units'],5)
    def test_inhibition_is_signed_and_bounded(self):
        self.net.neuron('a');self.net.neuron('b');self.net.inhibit('a','b')
        self.net._advance({'a':1});state,_=self.net._advance()
        self.assertLess(state['b'],PlasticNetwork.BASELINE);self.assertEqual(self.net.metrics()['inhibitory_links'],2)
        for _ in range(100):
            state,_=self.net._advance({'a':1})
            self.assertTrue(all(math.isfinite(v) and -1<=v<=1 for v in state.values()))
    def test_revisit_does_not_fake_thoughts(self):
        self.seed()
        for _ in range(100):self.net.reflect()
        old=self.net.metrics();self.assertGreater(old['hypotheses'],0)
        for _ in range(200):self.net.reflect()
        new=self.net.metrics();self.assertGreater(new['recall_visits'],old['recall_visits']);self.assertEqual(new['hypotheses'],old['hypotheses']);self.assertEqual(new['samples'],4);self.assertGreater(new['active_units'],0);self.assertGreater(new['replay_steps'],old['replay_steps'])
        self.assertGreater(self.db.execute('SELECT min(visits) FROM rc5_recall').fetchone()[0],1)
    def test_multihop_has_provenance(self):
        self.seed()
        for _ in range(20):self.net.reflect()
        import json
        rows=[json.loads(r[0]) for r in self.db.execute('SELECT payload FROM rc4_hypothesis')]
        h=next(h for h in rows if h['path']==['concept:'+a for a in 'abcde'])
        self.assertEqual(h['evidence'],[1,2,3,4]);self.assertEqual(h['status'],'untested_association')
    def test_new_data_after_revisits(self):
        self.seed()
        for _ in range(100):self.net.reflect()
        old=self.net.metrics()['hypotheses'];self.net.train(5,'5',['concept:e','concept:f'])
        for _ in range(30):self.net.reflect()
        self.assertGreater(self.net.metrics()['hypotheses'],old)
    def test_migration_from_zero(self):
        self.seed();self.db.execute('UPDATE rc4_unit SET activation=0');self.db.execute("DELETE FROM rc4_model WHERE key IN ('rc5_baseline_initialized','rc6_baseline_initialized')");self.db.commit()
        n=PlasticNetwork(self.db);self.assertEqual(n.metrics()['samples'],4);self.assertTrue(all(v==PlasticNetwork.BASELINE for v in n._active().values()))
    def test_repeated_runtime_not_independent(self):
        self.net.train(1,'boot',['concept:a','concept:b'],origin='L1.runtime')
        self.net.train(2,'boot',['concept:b','concept:c'],origin='L1.runtime')
        for _ in range(10):self.net.reflect()
        self.assertEqual(self.net.metrics()['hypotheses'],0)
    def test_filter_invalid_evidence(self):
        self.seed()
        for _ in range(30):self.net.reflect(lambda e:e!=2)
        import json
        for (raw,) in self.db.execute('SELECT payload FROM rc4_hypothesis'):
            self.assertNotIn(2,json.loads(raw)['evidence'])

class RuntimeBaselineTests(unittest.TestCase):
    def test_runtime_keeps_updating_without_fake_events(self):
        with tempfile.TemporaryDirectory() as d:
            with Runtime(Path(d)/'db') as r:
                time.sleep(.8);a=r.call('status');time.sleep(.4);b=r.call('status')
                self.assertEqual(b['network']['baseline'],PlasticNetwork.BASELINE)
                self.assertGreater(b['network']['recurrent_steps'],a['network']['recurrent_steps'])
                self.assertGreater(b['network']['recall_visits'],a['network']['recall_visits'])
                self.assertEqual(b['failures'],0)
    def test_contradiction_adds_inhibition(self):
        with tempfile.TemporaryDirectory() as d:
            with Runtime(Path(d)/'db') as r:
                r.call('observe','a','is_a','b','test');r.call('observe','a','not_is_a','b','test')
                end=time.monotonic()+3
                while time.monotonic()<end:
                    if r.call('status')['network']['inhibitory_links']==2:break
                    time.sleep(.02)
                else:self.fail('inhibitory connections absent')
if __name__=='__main__':unittest.main()
