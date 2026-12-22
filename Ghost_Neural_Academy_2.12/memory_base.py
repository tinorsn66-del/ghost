#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'): os.environ.setdefault(k,'2')
import argparse, hashlib, json, time
from pathlib import Path
import numpy as np

def digest(p):
 with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def recall(w,idx,mask,cue):
 x=np.zeros(len(mask),np.float32); x[mask]=cue*.8
 for _ in range(20): x=np.tanh(.15*x+(w*x[idx]).sum(axis=1))
 return x
def update(w,idx,pat):
 x=pat*.8; pre=x[idx]; err=np.float32(np.arctanh(.8))*pat-(w*pre).sum(axis=1)
 w+=np.float32(.2/(idx.shape[1]*.64))*err[:,None]*pre

def main():
 p=argparse.ArgumentParser(); p.add_argument('run',type=Path,nargs='?'); p.add_argument('--self-test',action='store_true'); p.add_argument('--seed',type=int,default=1801); p.add_argument('--epochs',type=int,default=8); a=p.parse_args(); t=time.monotonic(); rng=np.random.default_rng(a.seed)
 if a.epochs<1 or (not a.self_test and a.run is None): p.error('run required, epochs positive')
 signs=lambda shape:rng.choice(np.array([-1,1],np.float32),size=shape)
 if a.self_test:
  n=1000; idx=rng.integers(0,n,(n,200),dtype=np.int32); mask=rng.random(n)<.2; old=signs((24,n)); base=np.zeros(idx.shape,np.float32)
  for _ in range(16):
   for pat in old: update(base,idx,pat)
  source=None; h=None
 else:
  source=a.run/'continual_module.npz'; h=digest(source)
  summary=json.loads((a.run/'summary.json').read_text()); assert summary['gate_pass'] and not summary['synthetic_self_test']
  with np.load(source,allow_pickle=False) as z: idx=z['indices']; mask=z['cue_mask']; old=z['patterns'].astype(np.float32); base=z['weights'].astype(np.float32)
  n=len(mask)
 if idx.shape!=base.shape or mask.dtype!=np.bool_ or len(idx)!=n or idx.min()<0 or idx.max()>=n or not np.isfinite(base).all() or old.shape!=(24,n): raise ValueError('invalid module')
 novel=signs((24,n)); controls=signs((4,n)); bank=np.concatenate([old,novel,controls]); cues=bank[:,mask].copy(); cases=[]
 for i in range(len(bank)):
  for _ in range(2):
   cue=cues[i].copy(); cue[rng.random(len(cue))<.15]*=-1; cue[rng.random(len(cue))<.1]=0; cases.append((i,cue))
 def evaluate(w,upto):
  scores=[[] for _ in bank]
  for i,cue in cases:
   if i>=upto and i<48: continue
   x=recall(w,idx,mask,cue); scores[i].append(float(np.mean(x[~mask]*bank[i,~mask]>1e-5)))
  means=[float(np.mean(s)) if s else None for s in scores]
  return dict(old_mean=float(np.mean(means[:24])),old_worst=min(means[:24]),new_mean=float(np.mean(means[24:upto])) if upto>24 else None,new_worst=min(means[24:upto]) if upto>24 else None,control_mean=float(np.mean(means[48:])),per_pattern=means)
 # Equal total updates; control spends second update on new example. Replay uses current weights.
 baseline=evaluate(base,48); results={}; dest=Path('runs')/(time.strftime('%Y%m%d_%H%M%S')+'_'+str(time.time_ns()%1000000)); dest.mkdir(parents=True)
 for mode in ('no_replay','self_replay'):
  w=base.copy(); stages=[]; rejected=0; replayed=0
  for stage in range(3):
   start=24+stage*8; end=start+8; tr=np.random.default_rng(a.seed+100+stage)
   for epoch in range(a.epochs):
    for i in tr.permutation(np.arange(start,end)):
     update(w,idx,novel[i-24])
     if mode=='no_replay':
      update(w,idx,novel[i-24])
     else:
      j=(epoch*8+i-start)%start; x=recall(w,idx,mask,cues[j]);
      if np.mean(np.abs(x[~mask]))>=.20:
       pat=np.where(x>=0,1.,-1.).astype(np.float32); pat[mask]=cues[j]; update(w,idx,pat); replayed+=1
      else:
       rejected+=1; update(w,idx,novel[i-24])
    print(mode,'stage',stage+1,'epoch',epoch+1,flush=True)
   stages.append(evaluate(w,end)); print('STAGE',mode,stage+1,stages[-1],flush=True)
  results[mode]=dict(stages=stages,replayed=replayed,rejected=rejected,changed_weights=int(np.count_nonzero(w!=base)), total_updates=3*8*a.epochs*2)
  if mode=='self_replay':
   np.savez(dest/'continual_module.npz',indices=idx,weights=w,cue_mask=mask,patterns=bank[:48]);
   with np.load(dest/'continual_module.npz',allow_pickle=False) as z: reloaded=evaluate(z['weights'],48)
  del w
 unchanged=source is None or digest(source)==h; final=results['self_replay']['stages'][-1]; gate=bool(unchanged and results['self_replay']['replayed']>0 and final==reloaded and all(s['old_worst']>=.75 and s['new_worst']>=.75 and s['new_mean']-s['control_mean']>=.20 for s in results['self_replay']['stages']) and final['new_mean']-baseline['new_mean']>=.20)
 out=dict(version='1.8',synthetic_self_test=a.self_test,baseline=baseline,arms=results,reloaded=reloaded,source_unchanged=unchanged,gate_pass=gate,elapsed_seconds=round(time.monotonic()-t,2),scope='supervised new random patterns, externally stored old cue bank and scheduled self-generated replay; not autonomous learning or live integration; equal update budget; control repeats new examples; rejected replay replaced by new update')
 (dest/'summary.json').write_text(json.dumps(out,indent=2)); print(json.dumps(out,indent=2)); print('RUN',dest.resolve()); return 0 if gate else 2
if __name__=='__main__':raise SystemExit(main())
