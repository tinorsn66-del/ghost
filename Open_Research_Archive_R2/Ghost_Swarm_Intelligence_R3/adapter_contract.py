import dataclasses, json, pathlib
from adapter import PROVIDERS,Request,SimulationAdapter,Inbox
from swarm_r3 import R3
p=pathlib.Path('runs/adapter_contract.sqlite')
if p.exists():raise SystemExit("refusing existing")
d=R3(p);agents=[d.register(x,f"sim://{x}/r3",["compute","review"],1,0) for x in PROVIDERS];inbox=Inbox();rows=[]
for i,pv in enumerate(PROVIDERS):
 t,s=d.propose(agents[i],f"contract:{pv}",f"sim://source/{pv}","provider contract fixture","compute",tick=0);e=d.claim(t,agents[i],0)
 q=Request(t,f"sim://{pv}/test",pv,e,{"x":8,"y":3},f"sim://source/{pv}")
 a=SimulationAdapter(pv);r=a.normalize(q,a.generate_fixture(q,"incorrect" if i==3 else "ok"))
 assert inbox.accept(r)=="accepted";assert inbox.accept(r)=="duplicate"
 d.submit(t,agents[i],e,r.data,1);h=d.publish_fixture(t,1,11,f"sim://fixture/{pv}",1)
 rev=[x for x in agents if x!=agents[i]]
 first=d.prove(t,rev[0],1,11,h,2);second=d.prove(t,rev[1],1,11,h,2)
 assert first["state"]=="review" and second["state"]==("disputed" if i==3 else "complete")
 rows.append({"provider":pv,"request_id":q.request_id,"task_id":t,"epoch":e,"result":dataclasses.asdict(r),"first":first,"second":second})
status=d.r3status();assert status["tasks"]=={"complete":3,"disputed":1} and status["outbound_stop"]=="1";d.close()
print(json.dumps({"rows":rows,"status":status,"external_calls":0,"simulated":True},ensure_ascii=False,indent=2))

