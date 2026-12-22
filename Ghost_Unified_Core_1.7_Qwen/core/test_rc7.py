import json, tempfile, time, unittest
from pathlib import Path
import test_rc3
from inquiry import routes

# Reuse the setup helpers, not the inherited test suite.
class InquiryTests(unittest.TestCase):
    setUp=test_rc3.CoreTests.setUp; tearDown=test_rc3.CoreTests.tearDown
    open=test_rc3.CoreTests.open; close=test_rc3.CoreTests.close; drain=test_rc3.CoreTests.drain; obs=test_rc3.CoreTests.obs
    def diamond(self):
        for a,b in [('a','b'),('b','d'),('a','c'),('c','d')]:self.obs(a,'is_a',b)
        self.drain()
    def result(self,a='a',b='d'):
        row=self.db.execute("SELECT result FROM rc7_inquiry WHERE graph_kind='is_a' AND source=? AND target=? AND state='answered'",(a,b)).fetchone()
        return json.loads(row[0]) if row else None
    def test_alternative_route_is_computed(self):
        self.diamond();r=self.result();self.assertIsNotNone(r)
        self.assertTrue(all(c['reachable'] for c in r['checks']))
        self.assertTrue(all(c['alternative_path']==['a','c','d'] for c in r['checks']))
        self.assertEqual(len(r['evidence']),4)
        self.assertIsNotNone(r['parent_experience'])
    def test_required_links_in_chain(self):
        self.obs('a','is_a','b');self.obs('b','is_a','d');self.drain()
        self.assertTrue(all(not c['reachable'] for c in self.result()['checks']))
    def test_contradiction_revises(self):
        self.diamond();self.obs('b','not_is_a','d');self.drain()
        self.assertTrue(all(not c['reachable'] for c in self.result()['checks']))
        self.assertGreater(self.core.inquiry.metrics()['superseded'],0)
        self.obs('a','not_is_a','d');self.drain();self.assertTrue(self.result()['endpoint_conflict'])
    def test_no_duplicates_after_unrelated_evidence(self):
        self.diamond();r=self.result();self.obs('x','is_a','y');self.drain()
        self.assertEqual(self.result()['parent_experience'],r['parent_experience'])
        self.obs('a','is_a','b');self.drain();self.assertEqual(self.result()['parent_experience'],r['parent_experience'])
    def test_resume_open_question(self):
        self.obs('a','is_a','b');self.obs('b','is_a','d')
        for _ in range(500):
            self.bus.pump(); self.core.step()
            row=self.db.execute("SELECT question_eid FROM rc7_inquiry WHERE state='open' AND question_eid IS NOT NULL").fetchone()
            if row:break
        else:self.fail('question missing')
        identity=self.mem.identity; eid=row[0];self.close();self.open();self.drain()
        self.assertEqual(identity,self.mem.identity);self.assertEqual(self.result()['parent_experience'],eid)
    def test_conjecture_never_training_sample(self):
        self.diamond();n=self.core.net.metrics()['samples'];self.drain();self.assertEqual(self.core.net.metrics()['samples'],n)
        self.assertEqual(self.db.execute("SELECT count(*) FROM rc4_samples JOIN l2_experience ON eid=id WHERE source LIKE 'L1.internal.inquiry%'").fetchone()[0],0)
    def test_real_import_snapshot(self):
        self.drain();report={'files':[{'file':'a.py','imports':[{'module':'b'}]},{'file':'b.py','imports':[{'module':'c'}]},{'file':'c.py','imports':[]}], 'issues':[]}
        with self.db:
            self.core.record('observation',{'report':report},'L1.internal.self_inspection',1.)
        self.core.inquiry.dirty=True;self.drain()
        row=self.db.execute("SELECT result FROM rc7_inquiry WHERE graph_kind='imports' AND state='answered'").fetchone();self.assertIsNotNone(row)
        r=json.loads(row[0]);self.assertEqual(r['path'],['a.py','b.py','c.py']);self.assertIn('graph reachability only',r['scope'])
    def test_graph_cycle_finishes(self):
        self.assertEqual(routes({'a':{'b':[]},'b':{'a':[]}},'a'),{'a':['a'],'b':['a','b']})

if __name__=='__main__':unittest.main()
