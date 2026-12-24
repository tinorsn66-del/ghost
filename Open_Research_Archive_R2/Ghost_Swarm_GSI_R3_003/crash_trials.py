"""Actual SIGKILL tests against independent copies; never target another process."""
import dataclasses, json, os, pathlib, resource, select, signal, subprocess, sys,time,uuid
from reliability import *
def child(path,request_json,when):
 d=DurableTransport(path);r=Request(**json.loads(request_json));a=FixtureTransport(r.provider);result=a.normalize(r,a.reply(r))
 if when=="mid":
  def hook(sql):
   # receipt INSERT has executed when UPDATE is traced; overall transaction is not committed.
   if sql.startswith("UPDATE req SET state='received'"):
    print("MID_TRANSACTION",flush=True);time.sleep(60)
  d.db.set_trace_callback(hook)
 x=d.accept(r,result)
 if x!="accepted":raise RuntimeError(x)
 print("COMMITTED",flush=True);time.sleep(60)
def main():
 rows=[]
 for seed in (101,271,509):
  for provider in PROVIDERS:
   for when in ("mid","post"):
    path=pathlib.Path("runs")/f"crash_{seed}_{provider}_{when}.sqlite"
    if path.exists():raise RuntimeError("no overwrite")
    r=Request(str(uuid.uuid5(uuid.NAMESPACE_OID,f"{seed}:{provider}:{when}")),provider,f"sim://{provider}/crash",1,{"request":"fixture"},"sim://crash")
    d=DurableTransport(path);d.scope(provider,"simulation","test_approved");d.register(r);require(d.dispatch_fixture(r),"dispatch");d.close()
    begin=time.perf_counter();p=subprocess.Popen([sys.executable,__file__,"child",str(path),canon(dataclasses.asdict(r)),when],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
     readable,_,_=select.select([p.stdout],[],[],10);require(readable,"child deadline")
     mark=p.stdout.readline().strip();require(mark==("MID_TRANSACTION" if when=="mid" else "COMMITTED"),"unexpected marker "+mark)
     p.kill();p.wait(timeout=10);require(p.returncode==-signal.SIGKILL,"not SIGKILL")
    finally:
     if p.poll() is None:p.kill();p.wait(timeout=10)
     p.stdout.close();err=p.stderr.read();p.stderr.close()
    d=DurableTransport(path);before=d.status();recovered=d.recover_interrupted();after=d.status()
    require(before["integrity"]==after["integrity"]=="ok","integrity")
    require(before["receipts"]==(0 if when=="mid" else 1),"partial commit")
    require(recovered==(1 if when=="mid" else 0),"recovery count")
    require(not d.dispatch_fixture(r),"blind retry")
    a=FixtureTransport(provider);res=a.normalize(r,a.reply(r));received=d.accept(r,res)
    require(received==("accepted" if when=="mid" else "duplicate"),"receipt")
    require(d.accept(r,res)=="duplicate","durable duplicate")
    final=d.status();require(final["receipts"]==1 and final["stop"]=="1","final")
    d.close()
    row=dict(seed=seed,provider=provider,phase=when,signal=p.returncode,marker=mark,before=before,recovered=recovered,after=after,receipt=received,final=final,stderr=err,wall_s=time.perf_counter()-begin,db_bytes=path.stat().st_size)
    rows.append(row);print(json.dumps(row),flush=True)
 with open("CRASH_RAW.jsonl","x") as f:
  for row in rows:f.write(json.dumps(row)+"\n")
 print("PASS",len(rows),"RSS_KiB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=="__main__":
 if len(sys.argv)>1:child(*sys.argv[2:])
 else:main()
