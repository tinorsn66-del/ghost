"""Disk-streamed decoder practice, epoch checkpoints, no live publication."""
import argparse,sqlite3,json,random,math
from pathlib import Path
import torch
from torch import nn
from school5 import Dialogue,Mega,BOS,PAD,target_bytes
from academy06 import guard,save
from mega500k import report
p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--resume',type=Path,required=True);p.add_argument('--continue-from',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--epochs',type=int,default=1);p.add_argument('--batch',type=int,default=4);p.add_argument('--threads',type=int,default=4);p.add_argument('--goal',type=int,default=500000);p.add_argument('--pilot',action='store_true');p.add_argument('--limit',type=int,default=0)
def main(a):
 guard();assert 1<=a.batch<=8 and 1<=a.threads<=12 and a.epochs>0 and a.limit>=0
 db=sqlite3.connect(a.data.resolve().as_uri()+'?mode=ro',uri=True);assert db.execute("SELECT value FROM meta WHERE key='complete'").fetchone()==('1',)
 r=report(db,a.goal)
 if not a.pilot and (not r['goal_met'] or a.limit):raise SystemExit('500K goal missing or limited run; use --pilot for partial practice')
 torch.set_num_threads(a.threads);torch.manual_seed(606)
 meta=torch.load(a.resume,map_location='cpu',weights_only=True);assert meta['format']==7;m=Dialogue(Mega(meta['width'],meta['layers']));m.load_state_dict(meta['weights'],strict=True);width,layers=meta['width'],meta['layers'];del meta
 dec,emb,out=m.base.decoder,m.base.embedding,m.base.output;del m
 opt=torch.optim.AdamW([*dec.parameters(),*emb.parameters(),*out.parameters()],lr=5e-5,foreach=False);start=0
 if a.continue_from:
  c=torch.load(a.continue_from,map_location='cpu',weights_only=True);assert c['width']==width and c['layers']==layers;dec.load_state_dict(c['decoder']);emb.load_state_dict(c['embedding']);out.load_state_dict(c['output']);opt.load_state_dict(c['optimizer']);start=c['epoch'];del c
 a.out.mkdir(parents=True,exist_ok=False)
 def loss(lines):
  y=[torch.tensor(target_bytes(s)) for s in lines];t=nn.utils.rnn.pad_sequence(y,batch_first=True,padding_value=PAD);x=nn.utils.rnn.pad_sequence([torch.cat([torch.tensor([BOS]),z[:-1]]) for z in y],batch_first=True,padding_value=PAD);return nn.functional.cross_entropy(out(dec(emb(x))[0]).flatten(0,1),t.flatten(),ignore_index=PAD,reduction='sum'),int(t.ne(PAD).sum())
 def log(**v):
  print(json.dumps(v),flush=True)
  with (a.out/'progress.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
 def exam():
  total=n=0;cur=db.execute("SELECT text FROM rows WHERE split='test' LIMIT 1000")
  with torch.no_grad():
   while b:=cur.fetchmany(a.batch):
    guard();l,k=loss([x[0] for x in b]);total+=float(l);n+=k
  return total/n if n else None
 log(stage='start',heldout_byte_loss=exam(),pilot=a.pilot,publication=False)
 for e in range(start,start+a.epochs):
  total=n=seen=0;cur=db.execute("SELECT text FROM rows WHERE split='train' ORDER BY ((rowid * 1103515245 + ?) % 2147483647) LIMIT ?",(e*12345,a.limit or -1))
  while b:=cur.fetchmany(a.batch):
   guard();opt.zero_grad(set_to_none=True);l,k=loss([x[0] for x in b]);(l/k).backward();nn.utils.clip_grad_norm_([p for g in opt.param_groups for p in g['params']],1.,error_if_nonfinite=True);opt.step();total+=float(l.detach());n+=k;seen+=len(b)
   if seen%1000==0:log(stage='batch',epoch=e+1,rows=seen,byte_loss=total/n)
  assert seen;save(a.out/'latest.pt',dict(width=width,layers=layers,decoder=dec.state_dict(),embedding=emb.state_dict(),output=out.state_dict(),optimizer=opt.state_dict(),epoch=e+1,source_format=7));log(stage='epoch',epoch=e+1,rows=seen,byte_loss=total/n,heldout_byte_loss=exam(),publication=False)
 log(stage='final',meaning_verified=False,live_integration=False,publication=False)
if __name__=='__main__':main(p.parse_args())
