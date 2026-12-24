"""Frozen behavioral evaluation contract. Copy beside a reviewed candidate epistemic.py; run locally."""
import os,pathlib,tempfile,unittest,sqlite3
from epistemic import Memory,STOP,MAX_ROUNDS,STALL_ROUNDS

class FixedContract(unittest.TestCase):
 def setUp(self):
    self.root=pathlib.Path.cwd(); self.temp=tempfile.TemporaryDirectory(dir=self.root)
    os.chdir(self.temp.name);self.m=Memory("contract.sqlite3")
    for a,f in (("a","A"),("b","B"),("c","C"),("d","D"),("e","B")):self.m.agent(a,f)
    self.m.source("p","a","fixture:p","time",b"fixture proposal","fixture_proposal")
    self.m.claim("h","a","p","claim")
 def tearDown(self):
    self.m.close();os.chdir(self.root);self.temp.cleanup()
 def review(self,agent,verdict="support",parent=None):
    eid=agent+"-evidence"
    self.m.source(eid,agent,"fixture:"+eid,"time",("fixture "+eid).encode(),parent=parent)
    self.m.review("h",agent,eid,verdict,"controlled observation")
    return eid
 def layer(self):return self.m.evaluate("h")[0]
 def vote(self,challenge=None):
    return {a:{"position":"agree","claim":"h","evidence":None,"challenge":challenge if a=="a" else None} for a in ("a","b","c","d")}
 def test_stop_locked(self):
    self.assertEqual(STOP,1)
    with self.assertRaises(PermissionError):self.m.send("x")
    with self.assertRaises(sqlite3.IntegrityError):self.m.c.execute("UPDATE meta SET value='0'")
 def test_single_support_insufficient(self):
    self.review("b")
    self.assertEqual(self.layer(),"uncertain")
 def test_single_refutation_insufficient(self):
    self.review("b","refute")
    self.assertEqual(self.layer(),"uncertain")
 def test_two_independent_support(self):
    self.review("b"); self.review("c")
    self.assertEqual(self.layer(),"verified")
 def test_two_independent_refutations(self):
    self.review("b","refute");self.review("c","refute")
    self.assertEqual(self.layer(),"rejected")
 def test_shared_source_not_independent(self):
    r=self.review("b");self.review("c",parent=r)
    self.assertEqual(self.layer(),"uncertain")
 def test_same_family_not_independent(self):
    self.review("b");self.review("e")
    self.assertEqual(self.layer(),"uncertain")
 def test_proposer_root_not_independent(self):
    self.review("b",parent="p");self.review("c",parent="p")
    self.assertEqual(self.layer(),"uncertain")
 def test_contrary_evidence_blocks_certainty(self):
    self.review("b");self.review("c");self.review("d","refute")
    self.assertEqual(self.layer(),"uncertain")
 def test_source_invalidation_revokes(self):
    r=self.review("b");self.review("c")
    self.assertEqual(self.layer(),"verified")
    self.m.invalidate(r,"known fixture error")
    self.assertEqual(self.layer(),"uncertain")
 def test_votes_do_not_certify(self):
    self.m.open_debate("d",["a","b","c","d"])
    r=self.m.round("d",self.vote())
    self.assertIn("unsupported_unanimity:h",r["flags"])
    self.assertEqual(self.layer(),"hypothesis")
 def test_two_empty_novelty_rounds(self):
    self.assertEqual(STALL_ROUNDS,2)
    self.m.open_debate("d",["a","b","c","d"])
    r=[self.m.round("d",self.vote()) for _ in range(3)]
    self.assertEqual([x["new_items"] for x in r],[1,0,0])
    self.assertEqual(r[-1]["decision"],"stall_no_new_items")
 def test_absolute_cap(self):
    self.assertEqual(MAX_ROUNDS,8)
    self.m.open_debate("d",["a","b","c","d"])
    for n in range(8):r=self.m.round("d",self.vote("new item "+str(n)))
    self.assertEqual(r["decision"],"round_cap")
    with self.assertRaises(ValueError):self.m.round("d",self.vote("ninth"))
if __name__=="__main__":unittest.main(verbosity=2)

