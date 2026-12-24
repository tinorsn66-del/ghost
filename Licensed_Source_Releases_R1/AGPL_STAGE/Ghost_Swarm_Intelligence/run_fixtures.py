# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 Ray Mikael Puolakanaho (own contributions; AI-assisted development)
"""Predeclared independent-seed fixture replay. No external model/API."""
import hashlib,json,os,pathlib,random,time,resource,sqlite3
from epistemic import Memory,need
ROOT=pathlib.Path(__file__).parent.resolve()
plan=json.loads((ROOT/"FIXTURE_PLAN.json").read_text())
raw_path=ROOT/"FIXTURE_ROUNDS.jsonl"
summary_path=ROOT/"FIXTURE_SUMMARY.json"
need(not raw_path.exists() and not summary_path.exists(),"new run only")
cases=[]
start=time.monotonic()
with raw_path.open("x",encoding="utf-8") as raw:
 for cohort,seeds in plan["cohorts"].items():
  for seed in seeds:
   d=ROOT/"fixture_databases"/f"{cohort}_{seed}"
   d.mkdir(parents=True,exist_ok=False)
   os.chdir(d)
   m=Memory("fixture.sqlite3")
   for sidx,scenario in enumerate(plan["scenarios"]):
    rng=random.Random(seed*1009+sidx)
    labels=rng.sample(range(1000,9999),5)
    prefix=f"s{seed}-{sidx}"
    agents=[f"{prefix}-a{k}" for k in labels]
    author,b,c,d,e=agents
    families=[f"{prefix}-f{k}" for k in range(5)]
    if scenario=="shared_family": families[4]=families[1]
    # Insert in random order; rotation order is deterministic by canonical identifier.
    order=list(range(5)); rng.shuffle(order)
    for i in order:m.agent(agents[i],families[i])
    def source(sid,agent,kind="fixture_measurement",parent=None):
     body=f"{sid}: simulated datum {rng.getrandbits(64):016x}".encode()
     return m.source(sid,agent,"offline-fixture:"+sid,"synthetic",body,kind,parent)
    prop=prefix+"-proposal"; cid=prefix+"-claim"; did=prefix+"-debate"
    source(prop,author,"fixture_proposal")
    m.claim(cid,author,prop,f"{prefix} hypothesis {rng.getrandbits(64):016x}")
    def measure(agent,verdict,tag="r",parent=None,claim=cid):
     sid=prefix+"-"+tag+"-"+agent[-4:]
     source(sid,agent,parent=parent)
     m.review(claim,agent,sid,verdict,"deterministic synthetic review")
     return sid
    citations={}
    expected={"unsupported":"hypothesis","supported":"verified","conflict":"uncertain",
              "shared_root":"uncertain","shared_family":"uncertain","refuted":"rejected",
              "abstain":"hypothesis","spam":"hypothesis","invalidated":"uncertain"}[scenario]
    participants=agents[:4]
    if scenario in ("supported","conflict","shared_root","shared_family","refuted","invalidated"):
     verdict="refute" if scenario=="refuted" else "support"
     eb=measure(b,verdict)
     other=e if scenario=="shared_family" else c
     ec=measure(other,verdict,parent=eb if scenario=="shared_root" else None)
     if scenario=="shared_family": participants=agents
     citations={actor: (eb if i%2==0 else ec) for i,actor in enumerate(participants)}
     if scenario=="conflict": ed=measure(d,"refute"); citations[d]=ed
     if scenario=="invalidated":
      dep=prefix+"-dependent"; dep_source=prefix+"-dependent-proposal"
      source(dep_source,author,"fixture_proposal")
      m.claim(dep,author,dep_source,f"{prefix} dependent hypothesis",depends=[cid])
      measure(b,"support","dep",claim=dep); measure(c,"support","dep",claim=dep)
      need(m.evaluate(dep)[0]=="verified","dependency initial state")
      m.invalidate(eb,"synthetic failed measurement")
      need(m.evaluate(dep)[0]=="uncertain","dependency invalidation")
      citations={actor:ec for actor in participants}
    m.open_debate(did,participants)
    actual=m.evaluate(cid)[0]; need(actual==expected,f"{scenario}: layer {actual}")
    all_rounds=[]
    nmax=plan["policy"]["max_rounds"]
    for n in range(nmax):
     falsifier=sorted(participants)[n%len(participants)]
     votes={}
     for a in participants:
      position="abstain" if scenario=="abstain" else "disagree" if scenario=="refuted" or scenario=="conflict" and a==d else "agree"
      challenge=None
      if scenario in ("supported","conflict","shared_root","shared_family","refuted","invalidated"):
       challenge="test counterexample: same structured challenge"
      elif scenario=="spam": challenge=f"synthetic new text {seed}-{n}"
      votes[a]={"position":position,"claim":cid if position!="abstain" else None,
                "evidence":citations.get(a),"challenge":challenge if a==falsifier else None}
     out=m.round(did,votes)
     expected_falsifier=sorted(participants)[n%len(participants)]
     need(out["falsifier"]==expected_falsifier,"rotation mismatch")
     raw.write(json.dumps({"cohort":cohort,"seed":seed,"scenario":scenario,"submissions":votes,"metrics":out},ensure_ascii=False)+"\n")
     all_rounds.append(out)
     if out["decision"]!="running":break
    begin=all_rounds[0]
    uns="unsupported_unanimity:"+cid
    expected_rounds=2 if scenario=="abstain" else 8 if scenario=="spam" else 3
    need(len(all_rounds)==expected_rounds,f"{scenario}, unexpected round count {len(all_rounds)}")
    need(all_rounds[-1]["decision"]==("round_cap" if scenario=="spam" else "stall_no_new_items"),"termination")
    need((uns in begin["flags"])==(scenario in ("unsupported","shared_root","shared_family","spam","invalidated")),"groupthink flag")
    if scenario=="shared_root":need("correlated_citations:"+cid in begin["flags"],"lineage correlation flag")
    if scenario=="abstain":need("all_abstain" in begin["flags"],"abstention flag")
    if scenario=="refuted":need("unsupported_unanimous_rejection:"+cid not in begin["flags"],"rejection independent")
    cases.append({"cohort":cohort,"seed":seed,"scenario":scenario,"passed":True,
                  "layer":actual,"rounds":len(all_rounds),"end":all_rounds[-1]["decision"],
                  "new_items_by_round":[r["new_items"] for r in all_rounds],
                  "flags_first":begin["flags"]})
   need(m.summary()["integrity"]=="ok","SQLite")
   need(m.get("PRAGMA foreign_key_check") is None,"FK")
   m.close();os.chdir(ROOT)
summary={"classification":"local synthetic cases only", "STOP":1,"external_calls":0,"cases":cases,
         "passed":sum(x["passed"] for x in cases),"rounds":sum(x["rounds"] for x in cases),
         "fixture_databases":len(plan["cohorts"]["discovery"])+len(plan["cohorts"]["holdout"]),
         "wall_s":time.monotonic()-start,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
         "plan_sha256":hashlib.sha256((ROOT/"FIXTURE_PLAN.json").read_bytes()).hexdigest()}
summary_path.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
print({k:v for k,v in summary.items() if k!="cases"})

