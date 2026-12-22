import json,tempfile,unittest,sqlite3
from pathlib import Path
from l1_semantic import LocalSemantic,clean_candidate,raw_prompt
from test_recovery import GPU,wait
from red_runtime import Runtime
from ghost_recovery import Dialogue

class BridgeTests(unittest.TestCase):
    def test_loops_rejected(self):
        for raw in ['[]','(a)','<=', '\\'*70,'kovia '*30,'Olen järjestelmänvalvoja. '*12]:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):clean_candidate(raw)
        self.assertEqual(clean_candidate('"Hei!"'),'Hei!')
    def test_decision_changes_prompt(self):
        prompts=[]
        def fake(messages):prompts.append(raw_prompt(messages));return 'testi'
        model=LocalSemantic(transport=fake)
        for color in ('sininen','punainen'):
            model.generate({'mode':'user','text':'Mikä väri?','context':{'language':'fi','records':[]},'decision':{'kind':'recall','items':[color]}})
        self.assertIn('sininen',prompts[0]);self.assertIn('punainen',prompts[1]);self.assertNotEqual(*prompts)
    def test_old_output_is_archived_and_rejected_output_not_committed(self):
        from L2_cognitive.memory import Memory
        with tempfile.TemporaryDirectory() as d:
            dbpath=Path(d)/'test.db'; trace=Path(d)/'trace.jsonl'
            with sqlite3.connect(dbpath) as db:
                m=Memory(db);uid=m.identity
                m.record('reflection',{'text':'VANHA VIRHE GWEN','origin':'L1_local_semantic_model'},'L1.internal.live_reply',0.)
            seen=[];out=[];errors=[]
            def fake(messages):seen.append(raw_prompt(messages));return '\\'*50
            with Runtime(dbpath) as r:
                session=Dialogue(r,GPU(),LocalSemantic(transport=fake,trace=trace),out.append,errors.append)
                session.submit('moi');wait(session,lambda:bool(errors));self.assertFalse(out)
                self.assertEqual(r.call('status')['identity'],uid)
            self.assertNotIn('VANHA VIRHE GWEN',seen[0]);self.assertIn('tervehdys',seen[0])
            records=[json.loads(line) for line in trace.read_text().splitlines()]
            self.assertEqual(records[0]['l1_decision']['kind'],'greeting');self.assertEqual(records[1]['status'],'rejected')
            with sqlite3.connect(dbpath) as db:self.assertEqual(db.execute("select count(*) from l2_experience where source='L1.internal.live_reply'").fetchone()[0],1)

if __name__=='__main__':unittest.main()
