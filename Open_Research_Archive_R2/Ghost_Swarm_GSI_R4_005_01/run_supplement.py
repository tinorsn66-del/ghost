"""Independent arithmetic reproductions, shared-error lineage, fair role fixture cycles."""
import pathlib,os,json,random,sqlite3,collections,time,hashlib
from epistemic import Memory,need
from roles_graph import FourRoleCoordinator,assignment,graph,dot,ROLES
ROOT=pathlib.Path(__file__).parent.resolve()
plan=json.loads((ROOT/"SUPPLEMENT_PLAN.json").read_text())
seed_cases=[];rot_cases=[]
start=time.monotonic()
def save_graph(m,path):
    g=graph(m.c);path.write_text(json.dumps(g,ensure_ascii=False,indent=2)+"\n")
    path.with_suffix(".dot").write_text(dot(g))
    return g
def check(m):
    need(m.summary()["integrity"]=="ok" and m.get("PRAGMA foreign_key_check") is None,"DB integrity")
    need(m.summary()["STOP"]==1 and not m.summary()["external_enabled"],"STOP")
def arithmetic_direct(a,b):return a+b
def arithmetic_counting(a,b):
    # Independent implementation: append one token for each source operand; measure length.
    tokens=[]
    for _ in range(a):tokens.append("a")
    for _ in range(b):tokens.append("b")
    return len(tokens)
for seed in plan["shared_error_seeds"]:
    d=ROOT/"shared_error_runs"/str(seed);d.mkdir(parents=True,exist_ok=False);os.chdir(d)
    m=Memory("shared.sqlite3")
    agents=list("abcdefg")
    for a in agents+["lab"]:m.agent(a,"family-"+a)
    rng=random.Random(seed); a=rng.randrange(5,10);b=rng.randrange(10-a,10)
    bad=(a+b)%10
    correct1=arithmetic_direct(a,b);correct2=arithmetic_counting(a,b)
    need(correct1==correct2 and bad!=correct1,"preregistered carries")
    def source(s,actor,data,kind="fixture_measurement",parent=None):
        return m.source(s,actor,"fixture:"+s,"synthetic",json.dumps(data,sort_keys=True).encode(),kind,parent)
    # The proposer records a statement, separate from the mistaken measurement source.
    source("proposal","b",{"claim":f"{a}+{b} equals {bad}"},"fixture_proposal")
    m.claim("h","b","proposal",f"{a}+{b} equals {bad}")
    # Deliberately flawed root. Two other families copy that same measurement, not independent evidence.
    source("bad-root","lab",{"method":"intentionally flawed last-digit-only","input":[a,b],"value":bad})
    for actor in ("e","f"):
        sid=actor+"-copied"
        source(sid,actor,{"copy_of":"bad-root","actor":actor,"value":bad},parent="bad-root")
        m.review("h",actor,sid,"support","shared erroneous fixture result")
    before=m.evaluate("h")[0]
    need(before=="uncertain","shared root promoted")
    m.open_debate("votes",agents)
    votes={actor:{"position":"agree","claim":"h","evidence":"e-copied" if i%2==0 else "f-copied","challenge":None}
           for i,actor in enumerate(agents)}
    unanimous=m.round("votes",votes)
    need("unsupported_unanimity:h" in unanimous["flags"] and "correlated_citations:h" in unanimous["flags"],"shared-error warning missing")
    # Two explicitly executed, separate local algorithms use matched inputs and own source roots.
    source("direct","c",{"method":"direct integer addition","input":[a,b],"value":correct1})
    source("counting","g",{"method":"token count; no arithmetic sum of operands","input":[a,b],"value":correct2})
    m.review("h","c","direct","refute","direct sum differs from claim")
    m.review("h","g","counting","refute","counting independent result differs")
    contradicted=m.evaluate("h")[0]
    need(contradicted=="uncertain","contradiction should retain uncertainty until root invalidation")
    # Causal invalidation documents actual mismatch and preserves false root and original copies.
    m.invalidate("bad-root",f"last-digit truncation: matched independent methods {correct1},{correct2} vs {bad}")
    after=m.evaluate("h")[0];need(after=="rejected","invalidated error not rejected")
    need(not m.source_valid("e-copied") and not m.source_valid("f-copied"),"derivative invalidation")
    coord=FourRoleCoordinator(m);coord.start("roles",agents)
    turns={"falsifier":{"actor":"a","outcome":"submitted","claim":"h","evidence":None,"note":"counterexample: carry cannot be dropped"},
           "proposer":{"actor":"b","outcome":"submitted","claim":"h","evidence":None,"note":"retain original false proposal for audit"},
           "reproducer":{"actor":"c","outcome":"submitted","claim":"h","evidence":"direct","note":"separate direct arithmetic reproduction"},
           "archiver":{"actor":"d","outcome":"submitted","claim":"h","evidence":None,"note":"archive computed status without voting"}}
    role_round=coord.record("roles",1,turns)
    need(role_round["archive"]["claims"]["h"]["layer"]=="rejected","archiver mismatch")
    g=save_graph(m,pathlib.Path("CLAIM_GRAPH.json"))
    need(any(e["relation"]=="derives_from" and e["to"]=="source:bad-root" for e in g["edges"]),"missing root lineage")
    need(any(e["relation"]=="invalidates" and e["to"]=="source:bad-root" for e in g["edges"]),"missing invalidation")
    check(m);m.close(); os.chdir(ROOT)
    seed_cases.append({"seed":seed,"operands":[a,b],"flawed_value":bad,"direct_value":correct1,"counting_value":correct2,
                       "before":before,"unanimity_flags":unanimous["flags"],"contradiction":contradicted,"after_invalidation":after,
                       "archived":role_round,"graph_nodes":len(g["nodes"]),"graph_edges":len(g["edges"])})
for n in plan["rotation_sizes"]:
    d=ROOT/"role_rotation_runs"/str(n);d.mkdir(parents=True,exist_ok=False);os.chdir(d)
    m=Memory("rotation.sqlite3"); agents=[f"agent-{i}" for i in range(n)]
    for a in agents:m.agent(a,"family-"+a)
    s=FourRoleCoordinator(m);s.start("rounds",list(reversed(agents)))
    counts={role:collections.Counter() for role in ROLES}
    results=[]
    for turn in range(1,n+1):
        _,r=s.next_assignment("rounds");cid=f"claim-{turn}";eid=f"evidence-{turn}"
        m.source(f"proposal-{turn}",r["proposer"],f"fixture:proposal-{turn}","synthetic",f"fixture claim {turn}".encode(),"fixture_proposal")
        m.claim(cid,r["proposer"],f"proposal-{turn}",f"fixture claim {turn}")
        m.source(eid,r["reproducer"],f"fixture:evidence-{turn}","synthetic",f"separate fixture observation {turn}".encode())
        m.review(cid,r["reproducer"],eid,"support","single reproduction only")
        turns={role:{"actor":actor,"outcome":"submitted","claim":cid,"evidence":eid if role=="reproducer" else None,
                     "note":"fixture "+role} for role,actor in r.items()}
        saved=s.record("rounds",turn,turns);need(saved["archive"]["claims"][cid]["layer"]=="uncertain","role is not proof")
        results.append(saved)
        for role,actor in r.items():counts[role][actor]+=1
    need(all(set(v)==set(agents) and all(c==1 for c in v.values()) for v in counts.values()),"full-cycle unfair")
    check(m);m.close();os.chdir(ROOT)
    rot_cases.append({"agents":n,"rounds":n,"role_counts":{r:dict(c) for r,c in counts.items()},"round_details":results})
# Read-only actual historical graph; protect original archive/data. Raw responses excluded from graph.
p=(ROOT.parent/"Ghost_Swarm_GSI_R4_005/historical_contributions.sqlite3").resolve()
c=sqlite3.connect(p.as_uri()+"?mode=ro&immutable=1",uri=True)
g=graph(c);c.close()
(ROOT/"HISTORICAL_CLAIM_GRAPH.json").write_text(json.dumps(g,ensure_ascii=False,indent=2)+"\n")
(ROOT/"HISTORICAL_CLAIM_GRAPH.dot").write_text(dot(g))
need(sum(n["kind"]=="claim" and n["layer"]=="hypothesis" for n in g["nodes"])==10,"historical claims changed")
summary={"classification":"only local synthetic reproduction and historical provider-recorded opinions; no new model calls",
         "STOP":1,"external_calls":0,"shared_error_cases":seed_cases,"rotation_cases":rot_cases,
         "role_rotation_rounds":sum(r["rounds"] for r in rot_cases),
         "historical_graph_nodes":len(g["nodes"]),"historical_graph_edges":len(g["edges"]),
         "wall_s":time.monotonic()-start}
(ROOT/"SUPPLEMENT_RESULTS.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
print("shared errors",len(seed_cases),"full rotation cycles",len(rot_cases),"rotation rounds",summary["role_rotation_rounds"])

