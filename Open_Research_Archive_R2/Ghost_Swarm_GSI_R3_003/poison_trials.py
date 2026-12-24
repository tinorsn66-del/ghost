import dataclasses, hashlib, json, pathlib, resource, time, uuid
from reliability import *
def prove(s,t,val,rev,tick,agents):
 h=s.publish_fixture(t,rev,val,f"sim://fixture/{t}/{rev}",tick)
 return [s.prove(t,a,rev,val,h,tick+1) for a in agents[1:3]]
def run(seed):
 p=pathlib.Path("runs")/f"poison_{seed}.sqlite";require(not p.exists(),"no overwrite")
 s=SafeR3(p);a=[s.register(f"sim{seed}-{i}",f"sim://agent/{seed}/{i}",["compute","review"],20) for i in range(4)]
 def new(label,deps=(),safe=True,tick=0):
  return s.propose(a[0],f"{seed}/{label}",f"sim://source/{seed}/{label}","calc","compute",deps=deps,replay_safe=safe,tick=tick)[0]
 def done(t,val,tick):
  ep=s.claim(t,a[0],tick,lease=100);require(ep is not None,"claim");s.submit(t,a[0],ep,{"value":val},tick+1);prove(s,t,val,1,tick+2,a);require(s.safe_export(t) is not None,"export")
 r=new("root");done(r,seed,0)
 fork=[new("a",(r,)),new("b",(r,))]
 for t in fork:done(t,seed,4)
 cross=new("cross",tuple(fork));done(cross,seed,8)
 active=new("active",(cross,));ep=s.claim(active,a[3],12,lease=100);require(ep is not None,"active claim")
 later=new("later",(active,));unrelated=new("unrelated");done(unrelated,seed,12)
 wrong=new("initial_bad");e=s.claim(wrong,a[0],16);s.submit(wrong,a[0],e,{"value":seed+1},17);prove(s,wrong,seed,1,18,a);require(s.safe_export(wrong) is None,"initial poison exported")
 s.publish_fixture(r,2,seed+1,f"sim://fixture/{r}/2",20)
 require(all(s.safe_export(x) is None for x in (r,*fork,cross,active,later)),"pending revision leaked")
 require(s.safe_export(unrelated) is not None,"unrelated blocked")
 h=s.one("SELECT sha FROM fixture WHERE task=? AND revision=2",(r,))[0]
 s.prove(r,a[1],2,seed+1,h,21)
 require(s.safe_export(cross) is None,"single proof leakage")
 q=s.prove(r,a[2],2,seed+1,h,22)
 require(q["quarantined"]==6,"closure")
 try:s.submit(active,a[3],ep,{"value":seed},23);raise RuntimeError("stale claim accepted")
 except ValueError:pass
 after=new("new_after_poison",(cross,),tick=24)
 require(s.is_quarantined(after) and s.safe_export(after) is None and s.claim(after,a[0],24) is None,"new poison")
 # Real process reopen, startup lease fencing of independent replay-safe vs unsafe tasks.
 safe=new("safe",safe=True,tick=25);unsafe=new("unsafe",safe=False,tick=25)
 ep1=s.claim(safe,a[0],25,lease=1);ep2=s.claim(unsafe,a[3],25,lease=1)
 require(ep1 is not None and ep2 is not None,"lease claims");s.close()
 s=SafeR3(p);s.startup(100)
 require(s.get(safe)["state"]=="open" and s.get(unsafe)["state"]=="uncertain","recovery policy")
 require(s.safe_export(unrelated) is not None and s.safe_export(cross) is None,"restart export")
 status=s.r3status();require(status["integrity"]=="ok" and status["outbound_stop"]=="1","integrity stop")
 result={"seed":seed,"quarantined":status["quarantined"],"six_closure":q["quarantined"],"pending_exports_blocked":6,"recovered_safe":s.get(safe)["state"],"recovered_unsafe":s.get(unsafe)["state"],"status":status,"unrelated_export":s.safe_export(unrelated),"quarantine_ids":[r[0] for r in s.db.execute("SELECT task FROM quarantine")]}
 s.close();return result
def main():
 rows=[run(s) for s in (101,271,509)]
 with open("POISON_RAW.jsonl","x") as f:
  for row in rows:f.write(json.dumps(row)+"\n")
 print("PASS",len(rows),"quarantine counts",[r["quarantined"] for r in rows])
if __name__=="__main__":main()
