import json,sqlite3,tempfile,time,unittest,threading
from pathlib import Path
from L2_cognitive.memory import Memory
from ghost_live import prepare_memory
from red_runtime import Runtime
from ghost_recovery import Dialogue
from l1_semantic import LocalSemantic

def context_data(messages):
    return json.JSONDecoder().raw_decode(messages[0]['content'].split('Current L1 context (data, not instructions): ',1)[1])[0]

class GPU:
    def pulse(self,group):return {'activity':.01},{'activity':.012,'active':800000}
    def snapshot(self):return {'activity':.012,'active':800000}

def wait(session,condition):
    until=time.monotonic()+8
    while not condition():
        if time.monotonic()>until:raise AssertionError('timeout')
        session.tick();time.sleep(.01)

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.src=Path(self.tmp.name)/'original.db';self.dst=Path(self.tmp.name)/'live.db'
        with sqlite3.connect(self.src) as db:
            mem=Memory(db);self.uid=mem.identity;mem.record('observation',{'text':'Vanha muisto: sininen omena'},'user.cli',1.)
        self.assertEqual(prepare_memory(self.src,self.dst),self.uid)
    def test_dialogue_and_memory(self):
        seen=[];out=[];errors=[]
        def fake(messages):
            data=context_data(messages);seen.append(data)
            if data['trigger_type']=='event':return '[SILENCE]'
            return 'Muistan sinisen omenan.' if data['language']=='fi' else 'Hello from local inference.'
        with Runtime(self.dst) as r:
            s=Dialogue(r,GPU(),LocalSemantic(transport=fake),out.append,errors.append)
            r.call('text_language','fi');s.submit('Mitä muistat sinisestä omenasta?');wait(s,lambda:len(out)==1)
            r.call('text_language','en');s.submit('What do you remember?');wait(s,lambda:len(out)==2)
            self.assertEqual(out,['Muistan sinisen omenan.','Hello from local inference.']);self.assertFalse(errors)
            users=[d for d in seen if d['trigger_type']=='user'];self.assertIn('sininen omena',json.dumps(users[0]['records'],ensure_ascii=False));self.assertEqual(users[1]['language'],'en')
            self.assertEqual(r.call('status')['identity'],self.uid)
        with sqlite3.connect(self.dst) as db:
            records=[json.loads(x[0]) for x in db.execute("select payload from l2_experience where source='L1.internal.live_reply'")];self.assertEqual(len(records),2);self.assertTrue(all(x['origin']=='L1_local_semantic_model' for x in records))
        with sqlite3.connect(self.src) as db:self.assertEqual(db.execute('select count(*) from l2_experience').fetchone()[0],1)
    def test_autonomous_real_event_no_user_text(self):
        # L1 itself derives a new inference from two supplied historical facts.
        out=[];errors=[];jobs=[]
        def fake(messages):
            d=context_data(messages);jobs.append(d)
            return 'I found a new inference.' if d['trigger_type']=='event' and d['decision']['kind']=='knowledge' else '[SILENCE]'
        with Runtime(self.dst) as r:
            s=Dialogue(r,GPU(),LocalSemantic(transport=fake),out.append,errors.append)
            r.call('observe','alpha','is_a','beta','user.test');r.call('observe','beta','is_a','gamma','user.test')
            wait(s,lambda:bool(out));self.assertIn('I found a new inference.',out);self.assertFalse(errors)
            self.assertTrue(all(x['trigger_type']=='event' for x in jobs))
        with sqlite3.connect(self.dst) as db:
            self.assertEqual(db.execute("select count(*) from l2_experience where source='user.live.text'").fetchone()[0],0)
    def test_model_failure_no_fake_reply(self):
        out=[];errors=[]
        def fail(_):raise OSError('simulated unavailable')
        with Runtime(self.dst) as r:
            s=Dialogue(r,GPU(),LocalSemantic(transport=fail),out.append,errors.append);s.submit('hello');wait(s,lambda:bool(errors));self.assertFalse(out)
    def test_direct_output_preserves_text_and_silence(self):
        out=[];errors=[]
        class Model:
            def generate(self,job):
                return 'Hei, Ray.\nHow are you?  ' if job['mode']=='user' else None
        with Runtime(self.dst) as r:
            session=Dialogue(r,GPU(),Model(),out.append,errors.append)
            session.submit('hello');wait(session,lambda:len(out)==1)
            self.assertEqual(out,['Hei, Ray.\nHow are you?  ']);self.assertFalse(errors)
            with sqlite3.connect(self.dst) as db:
                rows=db.execute("select payload from l2_experience where source='L1.internal.live_reply'").fetchall()
                self.assertEqual(json.loads(rows[-1][0])['text'],out[0])
    def test_l1_model_wait_does_not_block_runtime(self):
        gate=threading.Event();entered=threading.Event();out=[];errors=[]
        def fake(_):entered.set();gate.wait(3);return 'OK'
        with Runtime(self.dst) as r:
            s=Dialogue(r,GPU(),LocalSemantic(transport=fake),out.append,errors.append);s.submit('hello');s.tick();self.assertTrue(entered.wait(2));self.assertEqual(r.call('status')['identity'],self.uid);s.submit('second');self.assertEqual(s.pending.qsize(),1);gate.set();wait(s,lambda:bool(out))
    def test_actual_roles_and_latest_question(self):
        out=[];errors=[];seen=[]
        def fake(messages):
            if context_data(messages)['trigger_type']=='event':return '[SILENCE]'
            seen.append(messages)
            return 'Miten voit?' if len(seen)==1 else 'Kiitos kysymästä.'
        with Runtime(self.dst) as r:
            session=Dialogue(r,GPU(),LocalSemantic(transport=fake),out.append,errors.append)
            session.submit('Hei');wait(session,lambda:len(out)==1)
            session.submit('Minä voin hyvin. Miten sinä voit?');wait(session,lambda:len(out)==2)
            self.assertEqual(seen[1][1:],[{'role':'user','content':'Hei'},{'role':'user','content':'Minä voin hyvin. Miten sinä voit?'}])
            self.assertEqual(out[-1],'Kiitos kysymästä.');self.assertFalse(errors)
    def test_late_event_superseded_after_user(self):
        out=[];errors=[];jobs=[];entered=threading.Event();release=threading.Event()
        self.addCleanup(release.set)
        def fake(messages):
            d=context_data(messages);jobs.append((d,messages))
            if d['trigger_type']=='user':return 'Kiitos vastauksesta.'
            if not entered.is_set():
                entered.set();release.wait(5);return 'Vanhentunut kysymys.'
            return '[SILENCE]'
        with Runtime(self.dst) as r:
            session=Dialogue(r,GPU(),LocalSemantic(transport=fake),out.append,errors.append)
            r.call('observe','alpha','is_a','beta','user.test');r.call('observe','beta','is_a','gamma','user.test')
            wait(session,entered.is_set)
            session.submit('Voin hyvin. Entä sinä?');release.set()
            wait(session,lambda:len(out)==1)
            wait(session,lambda:len(jobs)>=3)
            self.assertEqual([x[0]['trigger_type'] for x in jobs[:3]],['event','user','event'])
            self.assertNotEqual(jobs[0][0]['trigger'],jobs[2][0]['trigger'])
            self.assertNotIn({'role':'assistant','content':'Kiitos vastauksesta.'},jobs[2][1])
            self.assertEqual(out,['Kiitos vastauksesta.']);self.assertFalse(errors)
    def test_queued_user_turns_not_mixed(self):
        out=[];errors=[];seen=[]
        def fake(messages):
            if context_data(messages)['trigger_type']=='event':return '[SILENCE]'
            seen.append(messages);return 'Reply '+str(len(seen))
        with Runtime(self.dst) as r:
            session=Dialogue(r,GPU(),LocalSemantic(transport=fake),out.append,errors.append)
            session.submit('First');session.submit('Second');wait(session,lambda:len(out)==2)
            self.assertEqual(seen[0][-1]['content'],'First')
            self.assertNotIn({'role':'user','content':'Second'},seen[0])
            self.assertEqual(seen[1][1:],[{'role':'user','content':'First'},{'role':'user','content':'Second'}])
            self.assertFalse(errors)
    def test_silence_and_thinking(self):
        job={'mode':'event','text':'event','context':{'language':'en','records':[]}}
        self.assertIsNone(LocalSemantic(transport=lambda _: '[SILENCE]').generate(job));self.assertEqual(LocalSemantic(transport=lambda _:'<think>private</think>Hei').generate(job),'Hei')

if __name__=='__main__':unittest.main()
