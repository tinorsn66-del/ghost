import sys,unittest,copy,tempfile,time,json,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'core'),str(ROOT/'school05'),str(ROOT),str(ROOT/'bridge')]
from ghost_live import CHANNELS
from semantic_transport import CODEBOOK,GROUPS,SYMBOL_GROUPS,decode_snapshot,send,receive,verify,selftest,clean_snapshot,vector
from red_runtime import Runtime
from unified_dialogue import practice
from school5 import make
from adapter05 import SchoolCortex

# Deliberately simulated test backend; never used by the live program.
def snapshot(group,cycle,ack):
 return dict(cycle=cycle,ack=ack,group=group,active=1,saturated=0,activity=.1,input_activity=.1,other_activity=.1,chemistry={k:.1 for k in CHANNELS},wall_time=time.time())
class FakeWorker:
 def __init__(self):self.cycle=100;self.seq=0;self.last=snapshot(0,100,0);self.fail=False
 def pulse(self,g,amplitude=.025):
  before=self.last;start=self.cycle;self.cycle+=8;self.seq+=1
  pre=[-.005]*GROUPS;post=pre.copy()
  if amplitude and not self.fail:post[g]+=.12
  after=snapshot(g,self.cycle,self.seq);after['semantic_readout']={'start':start,'steps':8,'pre':pre,'post':post};self.last=after
  return before,after
class FakeCortex:
 def __init__(self):
  self.by_text={};self.by_vector={}
  for g,k,l,q,z in [((2,7,3),0,0,2,1),((8,4,1),1,1,1,3),((5,1,2),2,0,1,2),((3,8,0),5,1,2,0)]:
   v,t,a=make(g,k,l,q,z);self.by_text[t]=v;self.by_vector[tuple(v)]=a
 def encode(self,text):return self.by_text[text]
 def express(self,v):return self.by_vector[tuple(v)]

class Transport(unittest.TestCase):
 def test_all_symbols_and_zero_dose(self):
  w=FakeWorker()
  for g in SYMBOL_GROUPS:
   _,s=w.pulse(g);self.assertEqual(decode_snapshot(s)['group'],g)
   _,s=w.pulse(g,0.);self.assertIsNone(decode_snapshot(s)['group'])
 def test_blind_readout_not_echo(self):
  w=FakeWorker();_,s=w.pulse(CODEBOOK[0,2]);s['group']=CODEBOOK[0,3]
  self.assertEqual(decode_snapshot(s)['value'],2)
  self.assertIsNone(receive([s])[0])
 def test_complete_frame(self):
  w=FakeWorker();v=[0,5,8,0,1];b,a,rx=send(w,v)
  self.assertEqual(receive(rx)[0],v);self.assertTrue(verify(rx,v,b,a)['verified'])
  self.assertFalse(verify(rx,[0,6,8,0,1],b,a)['verified'])
 def test_missing_weak_ambiguous_wrong_field(self):
  w=FakeWorker();v=[2,2,0,0,0];b,a,rx=send(w,v)
  self.assertFalse(verify([],v,b,a)['verified'])
  self.assertIsNone(receive(rx[:4])[0])
  bad=copy.deepcopy(rx);bad[0]['semantic_readout']['post']=bad[0]['semantic_readout']['pre'][:]
  self.assertFalse(verify(bad,v,b,a)['verified'])
  bad=copy.deepcopy(rx);bad[0]['semantic_readout']['post'][CODEBOOK[0,3]]=.115
  self.assertIsNone(receive(bad)[0])
  bad=copy.deepcopy(rx);bad[0]['semantic_readout']['post']=[0.]*GROUPS;bad[0]['semantic_readout']['post'][CODEBOOK[1,2]]=.1
  self.assertIsNone(receive(bad)[0])
 def test_replay_and_measurement_binding(self):
  w=FakeWorker();v=[0,0,0,0,0];b,a,rx=send(w,v)
  bad=copy.deepcopy(rx);bad[1]['ack']=bad[0]['ack']
  with self.assertRaises(ValueError):receive(bad)
  with self.assertRaises(ValueError):verify(rx,v,b,dict(a,cycle=a['cycle']+1))
  with self.assertRaises(ValueError):verify(rx,v,dict(b,cycle=rx[0]['cycle']+1),a)
 def test_malformed_and_nonfinite(self):
  w=FakeWorker();_,s=w.pulse(CODEBOOK[0,0])
  for transform in (lambda a:a.pop('semantic_readout'),lambda a:a['semantic_readout']['pre'].pop(),lambda a:a['semantic_readout']['post'].__setitem__(0,float('nan')),lambda a:a['semantic_readout'].__setitem__('start',a['cycle'])):
   bad=copy.deepcopy(s);transform(bad)
   with self.assertRaises(ValueError):decode_snapshot(bad)
  with self.assertRaises(ValueError):vector([0,10,0,0,1])
  with self.assertRaises(ValueError):vector([True,0,0,0,1])
 def test_selftest_gate(self):
  w=FakeWorker();c=FakeCortex();r=selftest(w,c);self.assertTrue(r['ready']);self.assertEqual(r['symbol_correct'],32);self.assertEqual(r['sham_correct'],8);self.assertEqual(r['frame_correct'],4)
  w=FakeWorker();w.fail=True;r=selftest(w,c);self.assertFalse(r['ready']);self.assertEqual(r['symbol_correct'],0);self.assertEqual(r['frame_correct'],0)
 def test_stop(self):
  w=FakeWorker();n=[0]
  def stop():
   n[0]+=1
   if n[0]==3:raise KeyboardInterrupt
  with self.assertRaises(KeyboardInterrupt):send(w,[0,0,0,0,0],stop)
  self.assertEqual(w.seq,2)
 def test_l1_requires_measured_transport_and_preserves_identity(self):
  w=FakeWorker()
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'state.db'
   with Runtime(path) as r:
    uid=r.call('identity_profile')['uuid'];r.call('text_language','fi')
    p=r.call('live_prepare','Havainto: punainen pallo, pöydällä.','user.live.text');eid=p['experience'];dec=r.call('unified_decide',eid,{'status':'unavailable'});b,a=w.pulse(p['group']);mid=r.call('live_measure',eid,clean_snapshot(b),clean_snapshot(a));r.call('unified_commit',eid,mid,dec['reply'])
   # A previous experience is read from existing memory after a restart.
   with Runtime(path) as r:
    self.assertEqual(uid,r.call('identity_profile')['uuid'])
    def turn(wrong=False,no_rx=False):
     p=r.call('live_prepare','Minkä värinen se on?','user.live.text');eid=p['experience'];d=r.call('unified_decide',eid,{'status':'unavailable'});p=d['packet'];self.assertEqual(p['kind'],'neural_report');self.assertTrue(p['evidence']);b,a,rx=send(w,p['concepts']);mid=r.call('live_measure',eid,clean_snapshot(b),clean_snapshot(a));return r.call('unified_commit',eid,mid,'WRONG' if wrong else p['expected'],p['concepts'],[] if no_rx else rx)
    self.assertFalse(turn(no_rx=True)['neural_accepted']);self.assertFalse(turn(wrong=True)['neural_accepted']);out=turn();self.assertTrue(out['neural_accepted']);self.assertIn('punainen',out['reply']);self.assertTrue(out['transport']['verified']);self.assertEqual(uid,r.call('identity_profile')['uuid'])
    self.assertTrue(any('[GPU-varmennettu]' in x['text'] for x in r.call('unified_history')))
if __name__=='__main__':unittest.main(verbosity=2)
