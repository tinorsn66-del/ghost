import json, math, sqlite3, tempfile, time, unittest
from pathlib import Path
from test_semantic140 import snapshot, FakeWorker
from semantic_transport import GROUPS, clean_snapshot, send
from neural_learning16 import Learning, quiet_readout
from red_runtime import Runtime
from unified_dialogue import reported_answer
from school5 import make
from neural_learning16 import dump

# Explicitly simulated quiet-state data, never used by the live program.
def quiet(cycle, seq=0, idle=None, index=0, value=.1):
    s=snapshot(0,cycle,0);vals=[0.]*GROUPS;vals[index]=value
    s['free_state']={'stimulus_seq':seq,'quiet_cycles':cycle if idle is None else idle,'groups':vals}
    return s

class FakeCore:
    def __init__(self, path):
        self.db=sqlite3.connect(path);self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('CREATE TABLE IF NOT EXISTS l2_experience(id INTEGER PRIMARY KEY,stamp REAL,kind TEXT,payload TEXT,source TEXT,confidence REAL)');self.db.commit()
    def record(self,kind,payload,source,confidence):
        return self.db.execute('INSERT INTO l2_experience(stamp,kind,payload,source,confidence) VALUES(?,?,?,?,?)',(time.time(),kind,json.dumps(payload),source,confidence)).lastrowid
    def label(self, serial, color, cycle, seq, raw=None):
        # Fixture models a previously committed measured user-reported answer;
        # transport itself is verified independently in test_semantic140.py.
        v,context,text=make((color,(serial//2)%10,(serial//20)%4),2,0,0,0)
        with self.db:
            evidence=self.record('observation',{'text':raw or context.split('\n')[0]},'user.live.text',1.)
            mid=self.record('reflection',{'after':{'ack':seq,'cycle':cycle}},'L1.internal.live_measure',1.)
            delivery=self.record('reflection',{'origin':'L1_unified_neural_v14','neural_accepted':True,'measurement':mid,'decision':{'kind':'neural_report','concepts':v,'evidence':[evidence],'semantic_transport':{'verified':True,'decoded':v,'expected':v}},'text':'Käyttäjän ilmoittamasta havainnosta: «'+text+'»'},'L1.internal.live_reply',0.)
        return delivery

class LearningTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'state.db';self.core=FakeCore(self.path)
    def tearDown(self):
        self.core.db.close();self.tmp.cleanup()
    def boot(self):return Learning(self.core)
    def pair(self,learner,serial,color,index,cycle,seq,raw=None):
        d=self.core.label(serial,color,cycle-40,seq,raw=raw)
        return learner.sample(quiet(cycle,seq,40,index),d)['pair']
    def train(self):
        a=self.boot();cycle=100;seq=1
        for i in range(6):
            p=self.pair(a,i,i%2,i%2,cycle,seq);self.assertEqual(p['partition'],'train');cycle+=100;seq+=1
        self.assertTrue(a.trained());self.assertFalse(a.ready());return a
    def validate(self, wrong=False):
        b=self.boot();b.set_mode('validate');cycle=100;seq=1
        for i in range(6):
            p=self.pair(b,i+10,i%2,(1-i%2) if wrong else i%2,cycle,seq);self.assertEqual(p['partition'],'validation');self.assertEqual(p['correct'],not wrong);cycle+=100;seq+=1
        self.assertEqual(b.ready(),not wrong);return b
    def test_quiet_readout_shape_age_and_pulse(self):
        for mutate in [lambda s:s.update(ack=1),lambda s:s['free_state'].update(quiet_cycles=39),lambda s:s['free_state']['groups'].append(0),lambda s:s['free_state']['groups'].__setitem__(0,math.nan),lambda s:s.update(wall_time=time.time()-60)]:
            s=quiet(100);mutate(s)
            with self.assertRaises(ValueError):quiet_readout(s)
        self.assertEqual(len(quiet_readout(quiet(100))['groups']),GROUPS)
        self.assertNotIn('free_state',clean_snapshot(quiet(100)))
    def test_continuous_forecast_persists_and_is_prequential(self):
        a=self.boot()
        for i in range(40):
            r=a.sample(quiet(100+i*20,index=0,value=.1+i*.001));self.assertIsNone(r['candidate'])
        s=a.status();self.assertEqual(s['forecast_pairs'],39);self.assertLess(s['prediction_mse'],s['persistence_mse'])
        with self.assertRaises(ValueError):a.sample(quiet(880))
        b=self.boot();self.assertEqual(b.status()['forecast_samples'],40)
        b.sample(quiet(900));self.assertEqual(b.status()['forecast_pairs'],39) # no cross-boot transition
        b.sample(quiet(940));self.assertEqual(b.status()['forecast_pairs'],39) # different horizon
    def test_training_requires_independent_validation(self):
        a=self.train()
        with self.assertRaises(ValueError):a.set_mode('validate')
        self.assertIsNone(a.sample(quiet(900,6,340))['candidate'])
        self.assertFalse(a.ready())
    def test_readout_only_then_decoder_and_persistence(self):
        a=self.train();b=self.validate();self.assertTrue(b.ready());self.assertEqual(b.revision,a.revision)
        c=self.boot();self.assertTrue(c.ready());self.assertEqual(c.status()['validation_correct'],6)
        for i in range(2):self.assertIsNone(c.sample(quiet(300+i*20,index=0))['candidate'])
        p=c.sample(quiet(340,index=0))['candidate'];self.assertEqual(p['concepts'],[2,0,0,0,0]);self.assertNotIn('expected',p)
        self.assertFalse(c.commit(p,'wrong decoder output')['accepted'])
        p=c.sample(quiet(360,index=0))['candidate'];res=c.commit(p,'Se on punainen.');self.assertTrue(res['accepted']);self.assertIn('ei varmennettu ajatus',res['text'])
        raw,kind,source,confidence=self.core.db.execute('SELECT payload,kind,source,confidence FROM l2_experience WHERE id=?',(res['eid'],)).fetchone()
        self.assertEqual((kind,source,confidence),('reflection','L1.experimental.state_association',0.));self.assertEqual(json.loads(raw)['concepts'],[2,0,0,0,0]);self.assertEqual(json.loads(raw)['readout_sha256'],__import__('hashlib').sha256(dump(json.loads(raw)['free_readout']).encode()).hexdigest())
        self.assertIsNone(c.sample(quiet(380,index=0))['candidate']);self.assertTrue(c.feedback(res['eid'],'wrong')['blocked_current_revision'])
        d=self.boot();self.assertTrue(d.status()['classes'][0]['blocked'])
        with self.assertRaises(ValueError):c.commit(p,'Se on punainen.')
    def test_failed_validation_never_expresses(self):
        self.train();b=self.validate(wrong=True)
        self.assertEqual(b.status()['validation_correct'],0)
        for i in range(8):self.assertIsNone(b.sample(quiet(800+i*20,6,240+i*20))['candidate'])
    def test_duplicate_label_and_no_evidence(self):
        a=self.boot();p=self.pair(a,1,0,0,100,1,raw='Havainto: punainen pallo, pöydällä.')
        self.assertTrue(p['accepted']);p=self.pair(a,2,0,0,200,2,raw='HAVAinto: punainen pallo, pöydällä!');self.assertFalse(p['accepted'])
        self.assertFalse(a.sample(quiet(300,3,40),999999)['pair']['accepted']);self.assertEqual(a.status()['training_pairs'],1)
    def test_new_training_invalidates_old_validation(self):
        self.train();b=self.validate();c=self.boot();c.set_mode('train')
        self.assertTrue(c.ready());self.assertTrue(self.pair(c,30,1,0,100,1)['accepted']);self.assertFalse(c.ready());self.assertEqual(c.status()['validation_pairs'],0)
        self.assertEqual(self.core.db.execute("SELECT count(*) FROM l1_neural_pair_v16 WHERE partition='validation'").fetchone()[0],6)
    def test_no_candidate_for_unknown_or_nonconsecutive_pattern(self):
        self.train();self.validate();c=self.boot()
        for cycle in (300,340,380,420):self.assertIsNone(c.sample(quiet(cycle,index=0))['candidate'])
        for cycle in (440,460,480):self.assertIsNone(c.sample(quiet(cycle,index=3))['candidate'])
    def test_runtime_accepts_only_committed_measurement(self):
        path=Path(self.tmp.name)/'runtime.db';w=FakeWorker()
        with Runtime(path) as r:
            uid=r.call('identity_profile')['uuid'];r.call('text_language','fi')
            p=r.call('live_prepare','Havainto: punainen pallo, pöydällä.','user.live.text');eid=p['experience'];dec=r.call('unified_decide',eid,{'status':'unavailable'});before,after=w.pulse(p['group']);mid=r.call('live_measure',eid,clean_snapshot(before),clean_snapshot(after));r.call('unified_commit',eid,mid,dec['reply'])
            p=r.call('live_prepare','Minkä värinen se on?','user.live.text');eid=p['experience'];dec=r.call('unified_decide',eid,{'status':'unavailable'});p=dec['packet'];self.assertEqual(p['kind'],'neural_report');before,after,receipts=send(w,p['concepts']);mid=r.call('live_measure',eid,clean_snapshot(before),clean_snapshot(after));result=r.call('unified_commit',eid,mid,p['expected'],p['concepts'],receipts)
            self.assertTrue(result['neural_accepted']);q=quiet(after['cycle']+40,after['ack'],40)
            self.assertTrue(r.call('learning_sample',q,result['delivery'])['pair']['accepted']);self.assertEqual(r.call('learning_status')['training_pairs'],1)
        with Runtime(path) as r:
            self.assertEqual(r.call('identity_profile')['uuid'],uid);self.assertEqual(r.call('learning_status')['training_pairs'],1)

if __name__=='__main__':unittest.main(verbosity=2)
