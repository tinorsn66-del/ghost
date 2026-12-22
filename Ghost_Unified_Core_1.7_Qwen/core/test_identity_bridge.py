import json,sqlite3,tempfile,unittest
from pathlib import Path
from L2_cognitive.memory import Memory
from red_runtime import Runtime
from ghost_live import prepare_memory
from ghost_recovery import Dialogue
from l1_semantic import LocalSemantic,raw_prompt
from test_recovery import GPU,wait

class IdentityTests(unittest.TestCase):
    def test_historical_name_requires_confirmation_and_preserves_uuid(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'old.db';dst=Path(d)/'new.db'
            with sqlite3.connect(src) as db:
                m=Memory(db);uid=m.identity
                eid=m.record('reflection',{'text':'SILVENSE on nimeni. Olen täällä.'},'L1.internal.live_reply',0.)
                m.record('observation',{'text':'nimeni on Ray'},'user.live.text',1.)
            self.assertEqual(prepare_memory(src,dst),uid)
            with Runtime(dst) as r:
                p=r.call('identity_profile');self.assertIsNone(p['chosen_name']);self.assertEqual(p['interlocutor']['name'],'Ray');self.assertEqual(p['historical_candidates'][0]['name'],'SILVENSE')
                with self.assertRaises(ValueError):r.call('identity_confirm',eid,'Bill Ward')
                self.assertEqual(r.call('identity_confirm',eid,'SILVENSE')['chosen_name']['name'],'SILVENSE')
            with Runtime(dst) as r:
                p=r.call('identity_profile');self.assertEqual(p['uuid'],uid);self.assertEqual(p['chosen_name']['name'],'SILVENSE')
            with sqlite3.connect(src) as db:self.assertEqual(db.execute('select count(*) from l2_experience').fetchone()[0],2)
    def test_separate_user_and_self_identity(self):
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
            r.call('text_language','fi')
            r.call('live_prepare','Minun nimeni on Ray.','user.live.text')
            r.call('live_prepare','Bill Ward on rumpali.','user.live.text')
            p=r.call('identity_profile');self.assertEqual(p['interlocutor']['name'],'Ray');self.assertIsNone(p['chosen_name'])
            for question,expected in [('Kuka oikeasti olet?','Olen Ghost.'),('Kuka minä olen?','Kerroit nimeksesi Ray.')]:
                eid=r.call('live_prepare',question,'user.live.text')['experience'];packet=r.call('dialogue_decide',eid)
                result=LocalSemantic(transport=lambda _:self.fail('identity must not call model')).generate({'mode':'user','id':eid,'text':question,'context':{},'decision':packet})
                self.assertTrue(result.startswith(expected))
                with self.assertRaises(ValueError):r.call('dialogue_commit','user',eid,0,'Olen Bill Ward',packet)
                r.call('dialogue_commit','user',eid,0,result,packet)
    def test_model_biography_does_not_change_identity_or_replay(self):
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
            out=[];errors=[];prompts=[]
            def fake(messages):
                prompts.append(raw_prompt(messages));return 'Olen Bill Ward.' if len(prompts)==1 else 'En tiedä.'
            s=Dialogue(r,GPU(),LocalSemantic(transport=fake),out.append,errors.append)
            s.submit('Kerro musiikista');wait(s,lambda:bool(errors));self.assertFalse(out)
            s.submit('Mitä ajattelet?');wait(s,lambda:len(out)==1)
            self.assertNotIn('Olen Bill Ward.',prompts[-1]);self.assertIsNone(r.call('identity_profile')['chosen_name'])
    def test_provenance_fields_in_actual_prompt(self):
        prompts=[]
        m=LocalSemantic(transport=lambda messages:prompts.append(raw_prompt(messages)) or 'Testi')
        m.generate({'mode':'user','text':'Mitä tiedät?','context':{'language':'fi','records':[{'source':'user.cli','text':'Bill Ward on rumpali'}],'identity_profile':{'chosen_name':{'name':'SILVENSE'},'interlocutor':{'name':'Ray'}}}})
        self.assertIn('Järjestelmän vahvistettu nimi: SILVENSE',prompts[0]);self.assertIn('Keskustelukumppanin itse ilmoittama nimi: Ray',prompts[0]);self.assertIn('lähde user.cli',prompts[0])

if __name__=='__main__':unittest.main()
