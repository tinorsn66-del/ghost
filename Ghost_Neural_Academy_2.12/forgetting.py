#!/usr/bin/env python3
"""2.12: reversible associative access decay, frozen recurrent content."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','8')
import argparse, ctypes as C, hashlib, json, subprocess, time
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--threads',type=int,default=8);p.add_argument('--seed',type=int,default=21201);p.add_argument('--self-test',action='store_true');a=p.parse_args()
if not 1<=a.threads<=16:p.error('threads 1–16')
root=Path(__file__).resolve().parent;run=root/'runs'/str(time.time_ns());run.mkdir(parents=True);start=time.monotonic();print('RUN',run,flush=True)
def check():
 if (root/'STOP').exists():raise InterruptedError('STOP')
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
files=[a.source/'candidate.npz',a.source/'summary.json'];hashes={str(x.resolve()):digest(x) for x in files};s=json.loads(files[1].read_text());assert s['version']=='2.11.1' and s['gate_pass'] and bool(s['self_test'])==a.self_test
with np.load(files[0],allow_pickle=False) as z:
 idx=np.ascontiguousarray(z['indices'],dtype=np.int32);w=np.ascontiguousarray(z['weights'],dtype=np.float32);mask=z['cue_mask'];patterns=z['patterns'].astype(np.float32);H=z['confidence_head'].astype(np.float32);proto=z['prototypes'].astype(np.float32);floor=float(z['threshold']);margin=float(z['margin_threshold']);assert str(z['projection_mode'])=='positive_fourth_power'
m,n=patterns.shape;k=idx.shape[1];d=proto.shape[1];assert a.self_test or (m,n,k)==(96,30000,200);assert H.shape==(d,m) and mask.dtype==np.bool_ and np.isfinite(w).all();cue=patterns[:,mask];target=patterns[:,~mask];norm=np.sqrt(d);rng=np.random.default_rng(a.seed)
subprocess.run(['g++','-O3','-march=native','-ffp-contract=off','-fopenmp','-shared','-fPIC',str(root/'native.cpp'),'-o',str(run/'native.so')],check=True)
lib=C.CDLL(str(run/'native.so'));f=lib.ghost_recall;ptr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');iptr=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');f.argtypes=[ptr,iptr,ptr,ptr,C.c_int,C.c_int,C.c_int];f.restype=None

def noise(x,r):
 x=x.copy();x[r.random(x.shape)<.15]*=-1;x[r.random(x.shape)<.1]=0;return x/norm

def encode(z,g):
 score=z@H;raw=score@cue;ss=np.sort(score,axis=1);ok=(np.mean(np.abs(raw),axis=1)>=floor)&(ss[:,-1]-ss[:,-2]>=margin)
 pos=np.maximum(score,0);scaled=pos/np.maximum(pos.max(axis=1,keepdims=True),1e-8);v=((scaled**4)*g[None,:])@cue
 # Separate access threshold: weak signals are unavailable, not guessed.
 available=ok&(np.max((scaled**4)*g[None,:],axis=1)>=.38)
 return v,ok,available,scaled**4

def recall(v):
 x=np.zeros(n,np.float32);x[mask]=np.clip(v,-1,1)*.8;y=np.empty_like(x);f(w,idx,x,y,n,k,a.threads);return y[~mask]

# Fixed, held-out observations; test labels never used in reinforcement.
pr=np.random.default_rng(a.seed+1);test=noise(proto,pr);unk=pr.choice(np.array([-1,1],np.float32),(m*2,d))/norm;amb=noise((proto+np.roll(proto,1,axis=0))/2,pr)
# Experimental schedule, not a required forgetting fraction.
perm=rng.permutation(m);used=perm[:max(1,m//4)];idle=perm[max(1,m//4):];late=idle[:max(1,len(idle)//3)];other=idle[len(late):]

def evaluate(g,label):
 v,ok,access,_=encode(test,g);bits=np.zeros(m);correct=np.zeros(m,bool);wrong=0
 for j in np.flatnonzero(access):
  check();y=recall(v[j]);bits[j]=np.mean(y*target[j]>1e-5);correct[j]=int(np.argmax(target@y))==j;wrong+=int(not correct[j])
 out={'phase':label,'access_count':int(access.sum()),'wrong_returned':wrong,'unknown_rejection':float(np.mean(~encode(unk,g)[2])),'ambiguous_rejection':float(np.mean(~encode(amb,g)[2])),'groups':{}}
 for name,ids in [('used',used),('idle',idle),('late',late),('other',other)]:
  out['groups'][name]={'n':len(ids),'gain_mean':float(g[ids].mean()),'available':float(access[ids].mean()),'correct':float(correct[ids].mean()),'worst_bits_available':float(bits[ids][access[ids]].min()) if access[ids].any() else None}
 print('PHASE',json.dumps(out),flush=True);return out

def reinforce(g,observations):
 # Continuous graded coactivation, no target IDs, no full memory targets, no argmax.
 _,ok,_,activation=encode(observations,g);strength=activation[ok].max(axis=0) if ok.any() else np.zeros(m,np.float32)
 g[:]=g+(1-g)*(.65*strength)
 return int(ok.sum())

g=np.ones(m,np.float32);baseline=evaluate(g,'baseline');trace=[]
for t in range(1,13):
 check();g*=np.float32(np.exp(-.13));reinforce(g,noise(proto[used],rng));trace.append({'tick':t,'used_mean':float(g[used].mean()),'idle_mean':float(g[idle].mean())})
 print('TICK',trace[-1],flush=True)
 if t in (4,8):evaluate(g,f'decay_{t}')
decayed=evaluate(g,'decayed');control=g.copy();revived=g.copy()
# Same number of observations in both conditions. Context supplies new sensory
# exposure, not a privileged index to the memory update mechanism.
for _ in range(4):
 reinforce(revived,noise(proto[late],rng));reinforce(control,noise(proto[used[:1]].repeat(len(late),axis=0),rng))
after=evaluate(revived,'relevant_reexposure');ctrl=evaluate(control,'unrelated_reexposure');direct=[]
for j in range(m):
 check();direct.append(float(np.mean(recall(cue[j])*target[j]>1e-5)))
# Gain state is separate from unchanged source weights. Save and verify exact reload.
np.savez(run/'access_state.npz',gain=revived,source_candidate_sha256=np.array(hashes[str(files[0].resolve())]),projection_mode=np.array('positive_fourth_power_with_access_gain'))
with np.load(run/'access_state.npz',allow_pickle=False) as z:reload_equal=bool(np.array_equal(z['gain'],revived))
unchanged=all(digest(Path(x))==h for x,h in hashes.items());G=lambda row,name,key:row['groups'][name][key]
quality=lambda row,group:G(row,group,'worst_bits_available') is not None and G(row,group,'worst_bits_available')>=.90
checks={'baseline_all':baseline['access_count']==m and all(quality(baseline,k) for k in ('used','idle')),'used_preserved':G(decayed,'used','correct')>=.95 and quality(decayed,'used'),'idle_weakened':G(decayed,'idle','gain_mean')<G(baseline,'idle','gain_mean') and G(decayed,'idle','available')<G(baseline,'idle','available'),'recovery':G(after,'late','correct')>=.95 and quality(after,'late') and G(after,'late','correct')>G(ctrl,'late','correct'),'unrelated_not_revived':G(ctrl,'late','available')<=G(decayed,'late','available')+.05,'negative_controls':all(x['wrong_returned']==0 and x['unknown_rejection']>=.95 and x['ambiguous_rejection']>=.95 for x in (baseline,decayed,after,ctrl)),'direct_content_preserved':min(direct)>=.90,'source_unchanged':unchanged,'reload_equal':reload_equal}
out={'version':'2.12','self_test':a.self_test,'neurons':n,'synapses':w.size,'memories':m,'baseline':baseline,'trace':trace,'decayed':decayed,'recovered':after,'control':ctrl,'direct_worst':min(direct),'checks':checks,'gate_pass':all(checks.values()),'source_hashes':hashes,'elapsed_seconds':round(time.monotonic()-start,2),'scope':'Frozen recurrent weights and learned projection; engineered per-association access gains, simulated idle ticks, externally scheduled synthetic exposures; not synaptic erasure, autonomous salience or learned forgetting. Access state only; no live integration.'}
(run/'summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2));raise SystemExit(0 if out['gate_pass'] else 2)
