import sqlite3,tempfile,unittest
from pathlib import Path
from L2_cognitive.memory import Memory
from restore_memory import restore
from unicode_text import safe_text
from red_runtime import Runtime
from l1_semantic import LocalSemantic,raw_prompt
from ghost_recovery import Dialogue
from test_recovery import GPU,wait

class MemoryBridgeTests(unittest.TestCase):
    def test_prefix_restored_without_derived_state(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'source.db'; dst=Path(d)/'new.db'
            with sqlite3.connect(src) as db:
                m=Memory(db); uid=m.identity
                m.record('observation',{'text':'Vanha muisto omena'},'user.live.text',1.)
                cutoff=m.record('reflection',{'text':'SILVENSE on nimeni. Olen täällä.'},'L1.internal.live_reply',0.)
                m.record('observation',{'text':'Bill Ward'},'user.live.text',1.)
                db.execute('create table rc4_unit(name text)');db.execute("insert into rc4_unit values ('term:bill')")
            info=restore(src,dst,cutoff,'SILVENSE');self.assertEqual(info['excluded'],1);self.assertEqual(info['identity'],uid)
            with sqlite3.connect(dst) as db:
                self.assertEqual(db.execute('select max(id) from l2_experience').fetchone()[0],cutoff)
                self.assertFalse(db.execute("select name from sqlite_master where name='rc4_unit'").fetchone())
            with Runtime(dst) as r:
                self.assertEqual(r.call('identity_profile')['historical_candidates'][0]['name'],'SILVENSE')
                self.assertEqual(r.call('identity_profile')['restored_name_proposal']['name'],'SILVENSE')
                self.assertIsNone(r.call('identity_profile')['chosen_name'])
                self.assertEqual(r.call('status')['identity'],uid)
                eid=r.call('live_prepare','Mitä muistat omenasta?','user.live.text')['experience']
                ctx=r.call('dialogue_context','user','Mitä muistat omenasta?',eid,cutoff)
                self.assertTrue(any('Vanha muisto' in x['text'] for x in ctx['records']))
                self.assertFalse(any('Bill Ward' in x['text'] for x in ctx['records']))
            with sqlite3.connect(src) as db:self.assertEqual(db.execute('select count(*) from l2_experience').fetchone()[0],3)
            with self.assertRaises(FileExistsError):restore(src,dst,cutoff,'SILVENSE')
            with self.assertRaises(ValueError):restore(src,Path(d)/'bad.db',cutoff,'Bill Ward')
    def test_unicode_live_input(self):
        self.assertEqual(safe_text('a\udcc3\udca4'),'aä')
        self.assertEqual(safe_text('a\udcc3a'),'a\ufffda')
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
            out=[];errors=[];s=Dialogue(r,GPU(),LocalSemantic(transport=lambda _: 'Hyvä'),out.append,errors.append)
            s.submit('et taid\udcc3a olla valmis');wait(s,lambda:bool(out));self.assertFalse(errors)
    def test_history_and_memory(self):
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
            out=[];errors=[];prompts=[]
            def fake(messages):prompts.append(raw_prompt(messages));return 'Muistan omenan.'
            s=Dialogue(r,GPU(),LocalSemantic(transport=fake),out.append,errors.append)
            s.submit('Omena on hedelmä.');wait(s,lambda:len(out)==1)
            s.submit('Mitä sanoin?');wait(s,lambda:len(out)==2)
            self.assertNotIn('Tekoäly: Muistan omenan.',prompts[-1]);self.assertIn('Omena on hedelmä.',prompts[-1]);self.assertIn('muistissa: 1',prompts[-1]);self.assertFalse(errors)
