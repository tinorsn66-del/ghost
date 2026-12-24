import tempfile,unittest,os,pathlib,sqlite3
from epistemic import Memory
from roles_graph import FourRoleCoordinator,assignment,graph,ROLES
class TestRoles(unittest.TestCase):
 def setUp(self):
    self.root=pathlib.Path.cwd();self.temp=tempfile.TemporaryDirectory(dir=self.root);os.chdir(self.temp.name)
    self.m=Memory("test.sqlite3")
    for a,f in (("a","A"),("b","B"),("c","C"),("d","D"),("e","A")):self.m.agent(a,f)
    self.s=FourRoleCoordinator(self.m)
    self.s.start("x",["d","b","a","c"])
    self.m.source("p","b","fixture:p","time",b"fixture proposal","fixture_proposal")
    self.m.claim("h","b","p","claim")
    self.m.source("evidence","c","fixture:evidence","time",b"fixture measurement")
    self.m.review("h","c","evidence","support","fixture support")
 def tearDown(self):
    self.m.close();os.chdir(self.root);self.temp.cleanup()
 def turns(self):
    return {"falsifier":{"actor":"a","outcome":"submitted","claim":"h","evidence":None,"note":"try counterexample"},
            "proposer":{"actor":"b","outcome":"submitted","claim":"h","evidence":None,"note":"test claim"},
            "reproducer":{"actor":"c","outcome":"submitted","claim":"h","evidence":"evidence","note":"one fixture reproduction"},
            "archiver":{"actor":"d","outcome":"submitted","claim":"h","evidence":None,"note":"snapshot"}}
 def test_record(self):
    r=self.s.record("x",1,self.turns());self.assertEqual(r["archive"]["claims"]["h"]["layer"],"uncertain")
    self.assertEqual(self.m.get("SELECT count(*) FROM role_turns")[0],4)
    self.assertEqual(self.s.next_assignment("x"),(2,assignment(list("abcd"),2)))
 def test_rotation(self):
    for n in range(4,9):
        a=[f"agent-{i}" for i in range(n)]
        got={role:set() for role in ROLES}
        for turn in range(1,n+1):
            m=assignment(a,turn); self.assertEqual(len(set(m.values())),4)
            self.assertEqual(m,assignment(list(reversed(a)),turn))
            for role,actor in m.items():got[role].add(actor)
        for g in got.values():self.assertEqual(g,set(a))
 def test_wrong_actor(self):
    t=self.turns();t["falsifier"]["actor"]="b"
    with self.assertRaises(ValueError):self.s.record("x",1,t)
    self.assertEqual(self.m.get("SELECT count(*) FROM role_rounds")[0],0)
 def test_invalid_claim_author(self):
    self.m.source("p2","a","fixture:p2","time",b"other claim","fixture_proposal")
    self.m.claim("h2","a","p2","other claim")
    t=self.turns();t["proposer"]["claim"]="h2"
    with self.assertRaises(ValueError):self.s.record("x",1,t)
 def test_borrowed_evidence(self):
    t=self.turns();t["reproducer"]["evidence"]="p"
    with self.assertRaises(ValueError):self.s.record("x",1,t)
 def test_missing_role(self):
    t=self.turns();del t["archiver"]
    with self.assertRaises(ValueError):self.s.record("x",1,t)
 def test_replay(self):
    self.s.record("x",1,self.turns())
    with self.assertRaises(ValueError):self.s.record("x",1,self.turns())
 def test_same_family(self):
    with self.assertRaises(ValueError):self.s.start("y",["a","b","c","e"])
 def test_abstain_and_cap(self):
    for i in range(1,9):
        _,a=self.s.next_assignment("x")
        v={r:{"actor":actor,"outcome":"abstain","claim":None,"evidence":None,"note":"explicit abstention"} for r,actor in a.items()}
        self.s.record("x",i,v)
    with self.assertRaises(ValueError):self.s.next_assignment("x")
 def test_no_external_role(self):
    self.m.agent("Gemini-recorded","Google","recorded_external")
    with self.assertRaises(ValueError):self.s.start("y",["a","b","c","Gemini-recorded"])
 def test_immutable_role_history(self):
    self.s.record("x",1,self.turns())
    with self.assertRaises(sqlite3.IntegrityError):self.m.c.execute("DELETE FROM role_turns")
 def test_graph(self):
    g=graph(self.m.c)
    self.assertIn({"relation":"authored","from":"agent:b","to":"claim:h"},g["edges"])
    self.assertIn({"relation":"review_of","from":"review:h:c","to":"claim:h"},g["edges"])
    self.assertIn({"relation":"uses_evidence","from":"review:h:c","to":"source:evidence"},g["edges"])
    self.m.invalidate("evidence","known error")
    g=graph(self.m.c)
    self.assertIn({"relation":"invalidates","from":"invalidation:evidence","to":"source:evidence"},g["edges"])
if __name__=="__main__":unittest.main(verbosity=2)

