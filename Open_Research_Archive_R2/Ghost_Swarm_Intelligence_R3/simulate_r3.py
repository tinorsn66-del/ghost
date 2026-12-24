#!/usr/bin/env python3
"""Scaling and persistent synthetic-evidence stress study."""
import argparse,concurrent.futures,json,pathlib,random,resource,time
from swarm_r3 import R3
def run(path,n,seed,count,endurance=False):
 start=time.perf_counter();cpu=time.process_time();rng=random.Random(seed);d=R3(path)
 agents=[d.register(f"agent{i}",f"sim://{seed}/{n}/a{i}",["compute","review"],2,0) for i in range(n)]
 tick=0;metrics=dict(correct=0,bad_quarantined=0,race_winners=0,stale_rejected=0,late_cascade=0,new_dependents_blocked=0,leave_recovered=0,duplicates_blocked=0,restarts=0,priority_tests=0,proof_gate_tests=0,shared_hypotheses=0)
 def new(i,key,deps=(),source=None):
  return d.propose(agents[i%n],f"{seed}:{n}:{key}",source or f"sim://source/{seed}/{n}/{key}","synthetic fixture","compute",deps=deps,tick=tick)[0]
 def prove_result(t,a,e,truth,out=None):
  nonlocal tick
  d.submit(t,a,e,{"value":truth if out is None else out},tick)
  h=d.publish_fixture(t,1,truth,f"sim://fixture/{t}/v1",tick)
  ix=agents.index(a) if a in agents else 0
  revs=[x for x in agents if x!=a and d.agent(x)["status"]=="online"][:2]
  assert len(revs)==2
  first=d.prove(t,revs[0],1,truth,h,tick);assert first["state"]=="review";metrics["proof_gate_tests"]+=1
  second=d.prove(t,revs[1],1,truth,h,tick)
  d.memory(a,t,"measurement",f"fixture result {truth if out is None else out}",f"sim://result/{t}",tick)
  if out is not None and out!=truth:
   assert second["state"]=="disputed" and d.is_quarantined(t);metrics["bad_quarantined"]+=1
  else:assert second["state"]=="complete";metrics["correct"]+=1
 def complete(t,a,truth,out=None):
  e=d.claim(t,a,tick,lease=1000);assert e is not None;prove_result(t,a,e,truth,out)
 def parallel(pairs):
  def f(pair):
   t,a=pair;x=R3(path)
   try:return t,a,x.claim(t,a,tick,lease=1000)
   finally:x.close()
  with concurrent.futures.ThreadPoolExecutor(max_workers=min(n,32)) as ex:return list(ex.map(f,pairs))
 # Competition of all registered agents, bounded worker pool.
 t=new(0,"race");wins=[r for r in parallel([(t,a) for a in agents]) if r[2] is not None];assert len(wins)==1;metrics["race_winners"]=1
 t,a,e=wins[0];prove_result(t,a,e,0)
 t2,state=d.propose(agents[0],f"{seed}:{n}:race",f"sim://source/{seed}/{n}/race","synthetic fixture","compute",tick=tick);assert t2==t and state=="duplicate_source";metrics["duplicates_blocked"]+=1
 # Causal task dependency fixture, not physical/neural causal inference.
 r=new(0,"root");complete(r,agents[0],1);branch=[new(i+1,f"child{i}",(r,)) for i in range(3)]
 for i,c in enumerate(branch):complete(c,agents[(i+1)%n],2)
 grandchildren=[new(i+4,f"grand{i}",(branch[i],)) for i in range(3)]
 for i,c in enumerate(grandchildren):complete(c,agents[(i+4)%n],3)
 independent=new(8,"unrelated");complete(independent,agents[8%n],4)
 active=new(9,"active",(grandchildren[1],));epoch=d.claim(active,agents[9%n],tick,lease=1000);assert epoch
 h=d.publish_fixture(r,2,99,f"sim://fixture/{r}/v2",tick)
 pending=new(10,"pending",(grandchildren[0],));assert d.claim(pending,agents[10%n],tick) is None
 x=d.prove(r,agents[1],2,99,h,tick);assert x["state"]=="review";x=d.prove(r,agents[2],2,99,h,tick);assert x["quarantined"]==9
 metrics["late_cascade"]=x["quarantined"];assert not d.is_quarantined(independent)
 newdep=new(11,"future",(grandchildren[2],));assert d.is_quarantined(newdep) and d.claim(newdep,agents[11%n],tick) is None;metrics["new_dependents_blocked"]=1
 try:d.submit(active,agents[9%n],epoch,{"value":2},tick)
 except ValueError:metrics["stale_rejected"]+=1
 else:raise AssertionError("quarantine stale result")
 # Decentralized priority ordering: three proposals, two tasks, no evidence bypass.
 p0=new(1,"p0");p1=new(2,"p1")
 for a in agents[:3]:d.preference(p0,a,1,tick);d.preference(p1,a,9,tick)
 assert d.candidates(agents[0],tick)[0]==p1;metrics["priority_tests"]+=1
 complete(p1,agents[1],1);complete(p0,agents[2],1)
 # Join/leave recovery with epoch fencing.
 lost=new(0,"lost");e=d.claim(lost,agents[0],tick,lease=100);assert e
 d.leave(agents[0],tick)
 fresh=d.register("replacement",f"sim://{seed}/{n}/replacement",["compute","review"],2,tick);f=d.claim(lost,fresh,tick,lease=100);assert f>e
 try:d.submit(lost,agents[0],e,{"value":5},tick)
 except ValueError:metrics["stale_rejected"]+=1
 else:raise AssertionError("stale epoch accepted")
 d.heartbeat(agents[0],tick);prove_result(lost,fresh,f,5);metrics["leave_recovered"]=1
 d.memory(agents[0],"conflict","hypothesis","alpha possibility","sim://hyp/a",tick)
 d.memory(agents[1],"conflict","hypothesis","beta possibility","sim://hyp/b",tick)
 assert len([r for r in d.search("possibility") if r["key"]=="conflict"])==2;metrics["shared_hypotheses"]=2
 # Long workload: all agents alternate tasks in waves; real parallel claim operations.
 for offset in range(0,count,n):
  tick+=1;chunk=[]
  for j in range(offset,min(count,offset+n)):
   t=new(j,f"task{j}");chunk.append((t,agents[j%n],rng.randrange(100000),j))
  claims=parallel([(t,a) for t,a,truth,j in chunk]) if not endurance or offset==0 else [(t,a,d.claim(t,a,tick,lease=1000)) for t,a,truth,j in chunk]
  assert all(e is not None for t,a,e in claims)
  reference={t:(truth,j) for t,a,truth,j in chunk}
  for t,a,e in claims:
   truth,j=reference[t];prove_result(t,a,e,truth,truth+1 if j%17==0 else None)
  assert all(d.load(a)==0 for a in agents)
  if endurance and offset and offset%256==0:
   d.close();d=R3(path);metrics["restarts"]+=1;assert d.r3status()["integrity"]=="ok"
 status=d.r3status();assert status["integrity"]=="ok" and status["outbound_stop"]=="1"
 assert status["quarantined"]==metrics["bad_quarantined"]+10
 assert status["tasks"]["complete"]+status["tasks"]["disputed"]+status["tasks"]["uncertain"]==count+15
 d.close()
 return {"registered_before_join":n,"seed":seed,"regular_tasks":count,"endurance":endurance,"max_parallel_threads":min(n,32),"wall_s":time.perf_counter()-start,"cpu_s":time.process_time()-cpu,"max_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"sqlite_bytes":pathlib.Path(path).stat().st_size,"metrics":metrics,"status":status,"external_calls":0,"simulated":True}
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--db",required=True);p.add_argument("--agents",type=int,required=True,choices=[16,32,64,128]);p.add_argument("--seed",type=int,required=True);p.add_argument("--tasks",type=int,default=128);p.add_argument("--endurance",action="store_true");a=p.parse_args()
 if pathlib.Path(a.db).exists():raise SystemExit("refusing existing DB")
 print(json.dumps(run(a.db,a.agents,a.seed,a.tasks,a.endurance),ensure_ascii=False,indent=2))

