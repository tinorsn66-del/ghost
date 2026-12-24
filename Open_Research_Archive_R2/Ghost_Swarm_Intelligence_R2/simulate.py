#!/usr/bin/env python3
"""Deterministic fixtures; local parallel SQLite claims, not real LLM agents."""
import argparse,concurrent.futures,hashlib,json,pathlib,random,resource,time
from swarm_r2 import Swarm,js,digest
def run(path,n,seed):
 start=time.perf_counter();cpu=time.process_time();rng=random.Random(seed)
 d=Swarm(path)
 agents=[d.register(f"agent{i}",f"sim://run/{seed}/{n}/agent/{i}",["compute","review"],2,0) for i in range(n)]
 tick=0;marks={"duplicates_rejected":0,"conflicts_rejected":0,"stale_results_rejected":0,"bad_disputed":0,"correct_completed":0,"capacity_rejections":0,"recovery":0,"uncertain_not_replayed":0,"same_task_claim_winners":0,"memory_versions":0,"shared_reads":0}
 def proposal(i,key,body,**opts):
  return d.propose(agents[i%n],f"{seed}:{n}:{key}",f"sim://fixture/{seed}/{n}/{key}",body,"compute",tick=tick,**opts)[0]
 def heart():
  for a in agents:d.heartbeat(a,tick)
 def outcome(t,a,e,expected,wrong=False):
  out={"value":expected+(1 if wrong else 0)}
  h=d.submit(t,a,e,out,tick)
  reviewer=agents[(agents.index(a)+1)%n]
  d.request_review(t,a,reviewer,tick)
  d.memory(a,d.get(t)["key"],"measurement",f"fixture result {out['value']}",f"sim://result/{t}/{e}",tick)
  mem=d.search('"fixture result"',10000);assert any(x["key"]==d.get(t)["key"] for x in mem)
  marks["shared_reads"]+=1
  state=d.review(t,reviewer,h,"reject" if wrong else "accept","independent deterministic fixture expected="+str(expected),tick)
  if wrong:
   assert state=="disputed";marks["bad_disputed"]+=1
   d.memory(reviewer,d.get(t)["key"],"review",f"contradiction expected {expected}",f"sim://review/{t}/{e}",tick)
  else:assert state=="complete";marks["correct_completed"]+=1
 def parallel_claim(pairs):
  def f(pair):
   t,a=pair;s=Swarm(path)
   try:return t,a,s.claim(t,a,tick,lease=5)
   finally:s.close()
  with concurrent.futures.ThreadPoolExecutor(max_workers=n) as ex:return list(ex.map(f,pairs))
 # all agents contend for the same task from the same state
 t=proposal(0,"race","same task")
 winners=[(t,a,e) for t,a,e in parallel_claim([(t,a) for a in agents]) if e is not None]
 assert len(winners)==1;marks["same_task_claim_winners"]=len(winners)
 t,a,e=winners[0];tick+=1;outcome(t,a,e,1)
 # repeated source and conflicting identifier
 src=f"sim://fixture/{seed}/{n}/race";key=f"{seed}:{n}:race"
 assert d.propose(agents[0],key,src,"same task","compute",tick=tick)[1]=="duplicate_source";marks["duplicates_rejected"]+=1
 try:d.propose(agents[0],key,src,"changed","compute",tick=tick)
 except ValueError:marks["conflicts_rejected"]+=1
 else:raise AssertionError("conflict accepted")
 # capacity: send two concurrent unit-size tasks and third for one worker
 cs=[proposal(0,f"capacity{i}",f"cap{i}") for i in range(3)]
 results=parallel_claim([(t,agents[0]) for t in cs])
 accepted=[(t,a,e) for t,a,e in results if e is not None];assert len(accepted)==2 and d.load(agents[0])==2
 marks["capacity_rejections"]+=1
 tick+=1
 for t,a,e in accepted:outcome(t,a,e,2)
 rest=[t for t,a,e in results if e is None][0]
 e=d.claim(rest,agents[0],tick);assert e;tick+=1;outcome(rest,agents[0],e,2)
 # disappearance, lease fencing and unsafe non-replay
 heart();lost=proposal(0,"lost","replay safe")
 e=d.claim(lost,agents[0],tick,lease=3);assert e
 tick+=11
 for a in agents[1:]:d.heartbeat(a,tick)
 assert d.expire(tick,10)==1 and d.agent(agents[0])["status"]=="offline"
 rec=d.claim(lost,agents[1],tick);assert rec and rec>e
 try:d.submit(lost,agents[0],e,{"value":100},tick)
 except ValueError:marks["stale_results_rejected"]+=1
 else:raise AssertionError("stale result accepted")
 d.heartbeat(agents[0],tick);tick+=1;outcome(lost,agents[1],rec,3);marks["recovery"]+=1
 unsafe=proposal(0,"unsafe","non replay task fixture",replay_safe=False);assert d.claim(unsafe,agents[0],tick,lease=1)
 tick+=1;assert d.expire(tick,100)==1 and d.get(unsafe)["state"]=="uncertain";assert d.claim(unsafe,agents[1],tick) is None;marks["uncertain_not_replayed"]+=1
 # decomposed task and dependency
 root=proposal(0,"root","parent");children=[proposal(i+1,f"child{i}","child",parent=root,deps=(root,)) for i in range(2)]
 assert d.claim(children[0],agents[1],tick) is None
 e=d.claim(root,agents[0],tick);tick+=1;outcome(root,agents[0],e,4)
 for i,t in enumerate(children):
  a=agents[(i+1)%n];e=d.claim(t,a,tick);assert e;tick+=1;outcome(t,a,e,5)
 # thirty-two independent tasks in actual parallel scheduling waves
 total=32; tasks=[(proposal(i,f"work{i}",f"fixture {i}"),rng.randrange(1000),i) for i in range(total)]
 for offset in range(0,total,n*2):
  heart()
  chunk=tasks[offset:offset+n*2];pairs=[(t,agents[j%n]) for j,(t,_,_) in enumerate(chunk)]
  claims=parallel_claim(pairs);assert all(e is not None for t,a,e in claims)
  assert all(d.load(a)<=2 for a in agents)
  tick+=1;expected={t:(v,i) for t,v,i in chunk}
  for t,a,e in claims:
   v,i=expected[t];outcome(t,a,e,v,i%8==0)
 # contradictory findings retained, dedup immutable versions
 m1=d.memory(agents[0],"conflict","measurement","hypothesis measurement 7","sim://conflict/a",tick)
 m2=d.memory(agents[1],"conflict","measurement","hypothesis measurement 8","sim://conflict/b",tick)
 assert m1[1]==1 and m2[1]==2 and d.memory(agents[0],"conflict","measurement","hypothesis measurement 7","sim://conflict/a",tick)==m1
 assert len([m for m in d.search("hypothesis") if m["key"]=="conflict"])==2;marks["memory_versions"]=2
 status=d.status();owners=d.db.execute("SELECT COUNT(DISTINCT proposer) FROM task").fetchone()[0]
 assert status["integrity"]=="ok" and not status["outbound_enabled"] and status["outbound_stop"]=="1"
 assert status["tasks"]=={"complete":36,"disputed":4,"uncertain":1},status # race1 + capacity3 + recovered1 + root1 + children2 + regular28 =36
 assert all(d.load(a)==0 for a in agents)
 db_page_bytes=d.db.execute("PRAGMA page_size").fetchone()[0]*d.db.execute("PRAGMA page_count").fetchone()[0]
 d.close()
 return {"agents":n,"seed":seed,"logical_ticks":tick,"proposers":owners,**marks,**status,"wall_s":time.perf_counter()-start,"cpu_s":time.process_time()-cpu,"max_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"logical_db_bytes":db_page_bytes,"file_bytes":pathlib.Path(path).stat().st_size,"simulated":True}
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--agents",type=int,choices=[2,4,8],required=True);p.add_argument("--seed",type=int,required=True);p.add_argument("--db",required=True);a=p.parse_args()
 if pathlib.Path(a.db).exists():raise SystemExit("refusing existing DB")
 print(json.dumps(run(a.db,a.agents,a.seed),ensure_ascii=False,indent=2))

