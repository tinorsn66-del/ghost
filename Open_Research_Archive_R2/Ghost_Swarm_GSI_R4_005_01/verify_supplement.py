"""Read-only final supplement audit; no model/connector calls."""
from pathlib import Path
import json,sqlite3,hashlib,collections
P=Path(__file__).parent.resolve()
def need(x,msg):
    if not x:raise RuntimeError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def db(path):
    c=sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    need(c.execute("PRAGMA integrity_check").fetchone()[0]=="ok","sqlite")
    need(c.execute("PRAGMA foreign_key_check").fetchall()==[],"FK")
    need(c.execute("SELECT value FROM meta WHERE key='global_stop'").fetchone()[0]=="1","STOP")
    for d,b in c.execute("SELECT digest,content FROM sources"):need(hashlib.sha256(b).hexdigest()==d,"source")
    return c
summary=json.loads((P/"SUPPLEMENT_RESULTS.json").read_text())
plan=json.loads((P/"SUPPLEMENT_PLAN.json").read_text())
need([r["seed"] for r in summary["shared_error_cases"]]==plan["shared_error_seeds"],"coverage")
need([r["agents"] for r in summary["rotation_cases"]]==plan["rotation_sizes"],"rot coverage")
counts=collections.Counter()
for r in summary["shared_error_cases"]:
    d=P/"shared_error_runs"/str(r["seed"]);a,b=r["operands"]
    need(a+b==r["direct_value"]==r["counting_value"] and a+b!=r["flawed_value"],"numeric check")
    c=db(d/"shared.sqlite3")
    need(c.execute("SELECT layer FROM layered_memory WHERE id='h'").fetchone()[0]=="rejected","layer")
    need(c.execute("SELECT source FROM invalidations").fetchall()==[("bad-root",)],"invalidation")
    need(c.execute("SELECT id,root FROM sources WHERE id IN ('e-copied','f-copied') ORDER BY id").fetchall()==[("e-copied","bad-root"),("f-copied","bad-root")],"lineage")
    need(c.execute("SELECT count(*) FROM role_turns").fetchone()[0]==4,"role count")
    g=json.loads((d/"CLAIM_GRAPH.json").read_text())
    need(len(g["nodes"])==r["graph_nodes"] and len(g["edges"])==r["graph_edges"],"graph count")
    for e in [{"relation":"authored","from":"agent:b","to":"claim:h"},
              {"relation":"derives_from","from":"source:e-copied","to":"source:bad-root"},
              {"relation":"derives_from","from":"source:f-copied","to":"source:bad-root"},
              {"relation":"invalidates","from":"invalidation:bad-root","to":"source:bad-root"}]:
        need(e in g["edges"],"graph lineage")
    c.close();counts["shared_error_sqlite"]+=1;counts["shared_error_turns"]+=4
for r in summary["rotation_cases"]:
    c=db(P/"role_rotation_runs"/str(r["agents"])/"rotation.sqlite3")
    rc=c.execute("SELECT role,actor,count(*) FROM role_turns GROUP BY role,actor").fetchall()
    need(len(rc)==4*r["agents"] and all(n==1 for _,_,n in rc),"fairness")
    need(c.execute("SELECT count(*) FROM role_rounds").fetchone()[0]==r["rounds"],"rotation rounds")
    c.close();counts["rotation_sqlite"]+=1;counts["rotation_turns"]+=len(rc)
frozen=json.loads((P/"REGRESSION_BASELINE.json").read_text())
need(sha(P/"epistemic.py")==frozen["trusted_baseline_source_sha256"] and sha(P/"regression_contract.py")==frozen["contract_sha256"],"frozen hashes")
r=json.loads((P/"REGRESSION_RESULTS.json").read_text());need(len(r)==9 and r[0]["returncode"]==0 and r[0]["name"]=="baseline","baseline")
for row in r:
    d=P/"regression_trials"/row["name"]
    need(sha(d/"epistemic.py")==row["source_sha256"],"trial source digest")
    need(sha(d/"regression_contract.py")==frozen["contract_sha256"],"contract changed")
    log=(d/"TEST_RESULTS.txt").read_text()
    if row["name"]!="baseline":
        need(row["returncode"]==1 and row["assertion_failures"]>=1 and row["errors"]==0 and "\nFAIL:" in log,"mutation detection")
        counts["intentional_rule_mutations_detected"]+=1
g=json.loads((P/"HISTORICAL_CLAIM_GRAPH.json").read_text())
need(sum(n["kind"]=="claim" and n["layer"]=="hypothesis" for n in g["nodes"])==10,"historical claims")
need(sum(n["kind"]=="agent" and n["world"]=="recorded_external" for n in g["nodes"])==2,"historical recorded agents")
counts["historical_graph_nodes"]=len(g["nodes"]);counts["historical_graph_edges"]=len(g["edges"])
print(json.dumps(dict(counts),indent=2))

