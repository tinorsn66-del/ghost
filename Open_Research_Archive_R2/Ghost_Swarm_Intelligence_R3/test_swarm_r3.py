import concurrent.futures,sqlite3,tempfile,unittest
from pathlib import Path
from swarm_r3 import R3
class TestR3(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)/"r3.sqlite";self.s=R3(self.p)
  self.a=[self.s.register(str(i),"sim://agent"+str(i),["compute","review"],2) for i in range(4)]
 def tearDown(self):self.s.close();self.tmp.cleanup()
 def new(self,key="root",deps=(),tick=0):return self.s.propose(self.a[0],key,"sim://source/"+key,"calc","compute",deps=deps,tick=tick)[0]
 def start(self,t,val=1,tick=0):
  e=self.s.claim(t,self.a[0],tick);self.assertIsNotNone(e);self.s.submit(t,self.a[0],e,{"value":val},tick+1)
  digest=self.s.publish_fixture(t,1,val,"sim://fixture/"+t,tick+1);return digest
 def complete(self,t,val=1,tick=0):
  d=self.start(t,val,tick);self.s.prove(t,self.a[1],1,val,d,tick+2);self.s.prove(t,self.a[2],1,val,d,tick+2)
  self.assertEqual(self.s.get(t)["state"],"complete")
 def challenge(self,t,val=2,tick=4):
  d=self.s.publish_fixture(t,2,val,"sim://fixture/revised/"+t,tick)
  self.s.prove(t,self.a[1],2,val,d,tick+1);return self.s.prove(t,self.a[2],2,val,d,tick+1)
 def test_two_independent_proofs(self):
  t=self.new();d=self.start(t);self.assertEqual(self.s.prove(t,self.a[1],1,1,d,2)["state"],"review");self.assertTrue(self.s.prove(t,self.a[1],1,1,d,2)["duplicate"]);self.assertEqual(self.s.prove(t,self.a[2],1,1,d,2)["state"],"complete")
 def test_no_plain_vote(self):
  t=self.new();self.start(t);self.assertRaises(ValueError,self.s.review,t,self.a[1],"irrelevant","accept","majority",2)
 def test_self_reviewer(self):
  t=self.new();d=self.start(t);self.assertRaises(ValueError,self.s.prove,t,self.a[0],1,1,d,2)
 def test_wrong_observation_or_hash(self):
  t=self.new();d=self.start(t);self.assertRaises(ValueError,self.s.prove,t,self.a[1],1,2,d,2);self.assertRaises(ValueError,self.s.prove,t,self.a[1],1,1,"fake",2)
 def test_initial_wrong_result(self):
  t=self.new();e=self.s.claim(t,self.a[0],0);self.s.submit(t,self.a[0],e,{"value":1},1);d=self.s.publish_fixture(t,1,2,"sim://fixture/a",1)
  self.s.prove(t,self.a[1],1,2,d,2);r=self.s.prove(t,self.a[2],1,2,d,2);self.assertEqual(r["quarantined"],1);self.assertEqual(self.s.get(t)["state"],"disputed")
 def test_transitive_quarantine(self):
  r=self.new();self.complete(r);a=self.new("a",(r,));self.complete(a,tick=3);b=self.new("b",(a,));self.complete(b,tick=6);unrelated=self.new("unrelated");self.complete(unrelated,tick=6)
  x=self.challenge(r,tick=10);self.assertEqual(x["quarantined"],3);self.assertTrue(all(self.s.is_quarantined(t) for t in (r,a,b)));self.assertFalse(self.s.is_quarantined(unrelated));self.assertEqual(self.s.get(unrelated)["state"],"complete");self.assertIsNotNone(self.s.get(r)["outcome_hash"])
 def test_revision_pending_blocks_indirect_claim(self):
  r=self.new();self.complete(r);a=self.new("a",(r,));self.complete(a,tick=3);b=self.new("b",(a,));self.s.publish_fixture(r,2,2,"sim://fixture/revision",7);self.assertIsNone(self.s.claim(b,self.a[0],7))
 def test_quarantine_open_and_claimed(self):
  r=self.new();self.complete(r);a=self.new("a",(r,));e=self.s.claim(a,self.a[3],3,lease=20);b=self.new("b",(a,));self.challenge(r,tick=4);self.assertRaises(ValueError,self.s.submit,a,self.a[3],e,{"value":1},6);self.assertIsNone(self.s.claim(b,self.a[1],6));self.assertTrue(self.s.is_quarantined(a) and self.s.is_quarantined(b))
 def test_new_dependency_after_quarantine(self):
  r=self.new();self.complete(r);self.challenge(r);n=self.new("new",(r,),tick=8);self.assertTrue(self.s.is_quarantined(n));self.assertIsNone(self.s.claim(n,self.a[0],8))
 def test_prioritize_independent(self):
  a=self.new("a");b=self.new("b")
  for x in self.a[:3]:self.s.preference(a,x,2,0)
  for x in self.a[:3]:self.s.preference(b,x,8,0)
  self.assertEqual(self.s.candidates(self.a[2],1)[0],b)
  self.assertEqual(self.s.get(b)["state"],"open") # preference is not evidence
 def test_join_leave_fence(self):
  t=self.new();e=self.s.claim(t,self.a[0],0);self.assertEqual(self.s.leave(self.a[0],1),1)
  a=self.s.register("new","sim://new",["compute","review"],1,1);f=self.s.claim(t,a,1);self.assertGreater(f,e);self.assertRaises(ValueError,self.s.submit,t,self.a[0],e,{"value":1},2);self.s.submit(t,a,f,{"value":1},2)
 def test_conflict_retention(self):
  a=self.s.memory(self.a[0],"hyp","hypothesis","alpha","sim://hyp/a",1);b=self.s.memory(self.a[1],"hyp","hypothesis","beta","sim://hyp/b",2)
  self.assertEqual((a[1],b[1]),(1,2))
 def test_stale_fixture_and_revision_conflict(self):
  t=self.new();d=self.start(t);self.s.publish_fixture(t,2,2,"sim://fixture/revised",3);self.assertRaises(ValueError,self.s.prove,t,self.a[1],1,1,d,3);self.assertRaises(ValueError,self.s.publish_fixture,t,2,99,"sim://fixture/revised",4)
 def test_immutable_proofs(self):
  t=self.new();d=self.start(t);self.s.prove(t,self.a[1],1,1,d,2);self.assertRaises(sqlite3.IntegrityError,self.s.db.execute,"delete from proof")
 def test_same_task_parallel(self):
  t=self.new()
  def f(a):
   s=R3(self.p)
   try:return s.claim(t,a,0)
   finally:s.close()
  with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: self.assertEqual(sum(r is not None for r in ex.map(f,self.a)),1)
 def test_stop_integrity(self):self.assertEqual(self.s.r3status()["integrity"],"ok");self.assertFalse(self.s.r3status()["outbound_enabled"]);self.assertEqual(self.s.r3status()["outbound_stop"],"1")
if __name__=="__main__":unittest.main(verbosity=2)

