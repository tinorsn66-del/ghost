"""RC6 regression tests: distinguish real evidence replay from new reasoning."""
import json, sqlite3, tempfile, time, unittest
from pathlib import Path
from plastic_network import PlasticNetwork
from red_runtime import Runtime

class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');self.net=PlasticNetwork(self.db)
    def tearDown(self):self.db.close()
    def seed(self):
        self.net.train(1,'first',['concept:a','concept:b'])
        self.net.train(2,'second',['concept:b','concept:c'])
    def test_settled_network_reactivates_real_memory(self):
        self.seed();self.db.execute('UPDATE rc4_unit SET activation=?',(self.net.BASELINE,))
        self.net.reflect();m=self.net.metrics();self.assertGreater(m['active_units'],0)
        self.assertTrue(set(m['last_replay']['evidence'])<= {1,2})
        self.assertIn(m['last_replay']['cue'],m['last_replay']['drive'])
        self.assertEqual(m['samples'],2)
    def test_no_evidence_no_artificial_drive(self):
        self.net.neuron('concept:unobserved')
        for _ in range(100):self.assertIsNone(self.net.reflect())
        m=self.net.metrics();self.assertEqual(m['replay_steps'],0);self.assertEqual(m['active_units'],0)
        self.assertIsNone(m['last_replay']);self.assertEqual(m['hypotheses'],0)
    def test_replay_revisits_different_cues_without_new_samples(self):
        self.seed();cues=set()
        for _ in range(600):
            self.net.reflect();cues.add(self.net.metrics()['last_replay']['cue'])
        m=self.net.metrics();self.assertEqual(cues,{'concept:a','concept:b','concept:c'})
        self.assertEqual(m['samples'],2);self.assertEqual(m['hypotheses'],1)
        self.assertGreater(m['active_units'],0);self.assertEqual(m['replay_steps'],600)
    def test_invalid_edges_do_not_drive_recall(self):
        self.seed()
        for _ in range(30):self.net.reflect(lambda e:e==1)
        m=self.net.metrics();self.assertEqual(m['last_replay']['evidence'],[1]);self.assertEqual(m['hypotheses'],0)
        for _ in range(600):self.net.reflect(lambda e:False)
        self.assertEqual(self.net.metrics()['active_units'],0);self.assertIsNone(self.net.metrics()['last_replay'])
    def test_hypothesis_withdrawal_is_idempotent(self):
        self.seed()
        for _ in range(8):self.net.reflect()
        self.assertEqual(self.net.metrics()['hypotheses'],1)
        self.assertEqual(len(self.net.review_hypotheses(lambda e:e!=2)),1)
        self.assertEqual(self.net.review_hypotheses(lambda e:e!=2),[])
        self.assertEqual(self.net.metrics()['hypotheses'],0);self.assertEqual(self.net.metrics()['withdrawn_hypotheses'],1)
    def test_baseline_migration_preserves_relative_activity(self):
        self.seed();self.net.set('baseline',.15);self.db.execute("DELETE FROM rc4_model WHERE key='rc6_baseline_initialized'")
        self.db.execute("UPDATE rc4_unit SET activation=.35 WHERE name='concept:a'");self.db.commit()
        n=PlasticNetwork(self.db);self.assertAlmostEqual(n._active()['concept:a'],.30)
        self.assertEqual(n.metrics()['samples'],2);self.assertEqual(n.metrics()['synapses'],4)
        again=PlasticNetwork(self.db);self.assertAlmostEqual(again._active()['concept:a'],.30)

class CoreReplayTests(unittest.TestCase):
    def test_contradiction_withdraws_existing_neural_hypothesis(self):
        with tempfile.TemporaryDirectory() as d:
            with Runtime(Path(d)/'db') as r:
                r.call('observe','alpha','is_a','beta','test');r.call('observe','beta','is_a','gamma','test')
                deadline=time.monotonic()+5
                while time.monotonic()<deadline:
                    if any(x['payload'].get('path')==['concept:alpha','concept:beta','concept:gamma'] for x in r.call('poll',0,1000)):break
                    time.sleep(.02)
                else:self.fail('association absent')
                r.call('observe','beta','not_is_a','gamma','test')
                deadline=time.monotonic()+5
                while time.monotonic()<deadline:
                    if any(x['payload'].get('action')=='revise_association' and x['payload'].get('path')==['concept:alpha','concept:beta','concept:gamma'] for x in r.call('poll',0,1000)):break
                    time.sleep(.02)
                else:self.fail('withdrawal absent')
                self.assertGreater(r.call('status')['network']['withdrawn_hypotheses'],0)
    def test_quiet_replay_is_not_new_cognition(self):
        with tempfile.TemporaryDirectory() as d:
            with Runtime(Path(d)/'db') as r:
                time.sleep(2);a=r.call('status');time.sleep(1);b=r.call('status')
                self.assertGreater(b['network']['replay_steps'],a['network']['replay_steps'])
                self.assertGreater(b['network']['active_units'],0)
                self.assertEqual(b['network']['samples'],a['network']['samples'])
                self.assertEqual(b['network']['hypotheses'],a['network']['hypotheses'])
                self.assertEqual(b['failures'],0)
if __name__=='__main__':unittest.main()
