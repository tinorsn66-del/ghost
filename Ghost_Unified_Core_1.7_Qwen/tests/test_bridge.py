import sys,tempfile,time,unittest,sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'core'),str(ROOT/'language')]
from ghost_live import CHANNELS,identity,prepare_memory
from red_runtime import Runtime
from cortex_gate import authorize
from cortex_vocab import VOCAB

class BridgeTests(unittest.TestCase):
 def test_l1_shadow_and_identity(self):
    with tempfile.TemporaryDirectory() as d:
      source=Path(d)/'source.db'; dest=Path(d)/'copy.db'
      with Runtime(source) as r:uid=r.call('status')['identity']
      self.assertEqual(identity(source),uid);before_bytes=source.read_bytes()
      prepare_memory(source,dest);self.assertEqual(identity(dest),uid)
      with Runtime(dest) as r:
       packet=dict(kind='describe',lang='fi',color='punainen',object='pallo')
       with self.assertRaises(ValueError):r.call('cortex_authorize',dict(kind='identity',name='bad'))
       self.assertIsNone(r.call('cortex_input','sininen pallo',packet))
       self.assertIsNone(r.call('cortex_input','unknown',None))
       decision=r.call('cortex_input','punainen pallo',packet)
       self.assertIsNotNone(decision)
       s=dict(cycle=1,ack=0,active=1,saturated=0,group=decision['group'],activity=.1,input_activity=.1,other_activity=.1,chemistry={k:.1 for k in CHANNELS},wall_time=time.time())
       after=dict(s,cycle=9,ack=1)
       result=r.call('cortex_assess',s,after,'punainen pallo',packet)
       self.assertEqual(result['accepted'],True);self.assertFalse(result['publication']);self.assertFalse(result['memory_write'])
       with self.assertRaises(ValueError):r.call('cortex_assess',s,after,'punainen pallo',packet)
       r.call('cortex_authorize',packet);self.assertFalse(r.call('cortex_assess',s,after,'sininen pallo',packet)['accepted'])
       r.call('cortex_authorize',packet)
       with self.assertRaises(ValueError):r.call('cortex_assess',s,dict(after,wall_time=time.time()-100),'punainen pallo',packet)
      self.assertEqual(source.read_bytes(),before_bytes);self.assertEqual(identity(dest),uid)
 def test_vocab_matches_training(self):
    from academy import curriculum
    from cortex_vocab import canonical
    for group in curriculum()[:3]:
      for p,s in group:self.assertEqual(canonical(p),s)
 def test_model_adapter_small(self):
    import torch
    from semantic import Semantic,Mega,ids,packet,fit
    from cortex_adapter import Cortex
    from random import Random
    torch.set_num_threads(2);torch.manual_seed(7)
    m=Semantic(Mega(32));c=Cortex.__new__(Cortex);c.model=m.eval()
    p=dict(kind='describe',lang='fi',color='punainen',object='pallo');s='punainen pallo'
    expected,pred=m.predict([(p,s)])
    self.assertEqual(c.produce(p,{'saturated':0}),expected[0]);self.assertEqual(c.interpret(s),packet(pred[0].tolist()))
    self.assertIsNone(c.interpret(''));self.assertIsNone(c.interpret('a'*129))
    with self.assertRaises(ValueError):c.produce(p,{'saturated':1})
if __name__=='__main__':unittest.main(verbosity=2)
