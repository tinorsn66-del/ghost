"""M36: isolated sparse associative memory, sleep-like replay ablation."""
import argparse, os, sys, json, time, hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--threads',type=int,choices=range(1,17),default=2);p.add_argument('--self-test',action='store_true');p.add_argument('--academy-candidate',type=Path,default=Path.home()/'Lataukset/Ghost_Neural_Academy_2.11.1/runs/1797442694358319682');p.add_argument('--academy-access',type=Path,default=Path.home()/'Lataukset/Ghost_Neural_Academy_2.12/runs/1797443778655329670');a=p.parse_args()
for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'): os.environ[env]=str(a.threads)
import numpy as np
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'reference'))
from epistemic_M33 import Ledger
METHODS=('idle','wake_extra','replay','spontaneous','random_sham','hybrid','hybrid_anchor')
def require(c,m):
    if not c: raise RuntimeError(m)
def stop():
    for q in (ROOT/'STOP',Path.home()/'.config/ghost-ai/STOP'):
        if q.exists(): raise InterruptedError(str(q))
def sha(q):
    h=hashlib.sha256()
    with q.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
def load():
    if a.self_test: return None,{},None
    ca=(a.academy_candidate/'candidate.npz').resolve();cs=(a.academy_candidate/'summary.json').resolve();ga=(a.academy_access/'access_state.npz').resolve();gs=(a.academy_access/'summary.json').resolve()
    hashes={str(q):sha(q) for q in (ca,cs,ga,gs)};c=json.loads(cs.read_text());g=json.loads(gs.read_text())
    require(c['version']=='2.11.1' and c['gate_pass'] and not c['self_test'],'candidate not approved')
    require(g['version']=='2.12' and g['gate_pass'] and not g['self_test'] and all(g['checks'].values()),'access not approved')
    require(g['source_hashes'].get(str(ca))==hashes[str(ca)] and g['source_hashes'].get(str(cs))==hashes[str(cs)],'source lineage')
    with np.load(ca,allow_pickle=False) as z: patterns=z['patterns'].astype('f')
    with np.load(ga,allow_pickle=False) as z:
        gain=z['gain'];require(str(z['source_candidate_sha256'])==hashes[str(ca)],'gain lineage')
    require(patterns.shape==(96,30000) and gain.shape==(96,) and np.all(np.abs(patterns)==1),'pattern shape')
    ids=np.flatnonzero(gain>=.5);require(len(ids)>=16,'need 16 accessible patterns')
    return patterns,hashes,ids

def dynamics(w,idx,x,steps,mask=None):
    x=x.copy();clamp=x.copy()
    for _ in range(steps):
        x=np.sign(np.sum(w*x[idx],axis=1,dtype=np.float32))
        if mask is not None: x[mask]=clamp[mask]
    return x

def dream(w,idx,rng):
    # No memory bank, task index, labels or external cues in this path.
    x=rng.choice(np.array([-1,1],dtype='f'),size=w.shape[0]);x[rng.random(len(x))<.90]=0
    return dynamics(w,idx,x,6)
def update(w,idx,x,anchor=None,importance=None):
    # Decaying Hebbian rule: same learning rule in wake and offline conditions.
    delta=x[:,None]*x[idx]/np.sqrt(idx.shape[1]);w*=.96;w+=.04*delta
    if anchor is not None: w+=.015*importance*(anchor-w)
    require(np.isfinite(w).all(),'nonfinite weight')
def evaluate(w,idx,patterns,cues,phase):
    rows=[]
    for j in range((phase+1)*4):
        for x,m in cues[j]:
            y=dynamics(w,idx,x,5,m);h=~m;v=y[h];t=patterns[j,h];signed=v*t
            sim=patterns[:(phase+1)*4,h]@v
            rows.append((j,float(np.mean((signed>0)+.5*(signed==0))),int(np.argmax(sim)==j and np.count_nonzero(sim==sim.max())==1)))
    return [{'task':i,'bit':float(np.mean([b for j,b,_ in rows if j//4==i])),'top1':float(np.mean([t for j,_,t in rows if j//4==i]))} for i in range(phase+1)]
def main():
    stop();source,hashes,eligible=load();run=ROOT/'runs'/str(time.time_ns());run.mkdir(parents=True);print('RUN',run,flush=True)
    n,k,seeds,reps=(384,48,2,3) if a.self_test else (2048,96,6,6)
    ledger=Ledger(run/'dream_hypotheses.jsonl');records=[];dream_meta=[];dream_arrays=[];allcounts=[];checks={}
    for seed in range(36001,36001+seeds):
        stop();r=np.random.default_rng(seed);idx=r.integers(0,n,(n,k),dtype=np.int32)
        # Avoid self connections (replacement may repeat neighbors; same topology for all arms).
        rows=np.arange(n)[:,None];idx=np.where(idx==rows,(idx+1)%n,idx).astype('i')
        if source is None: patterns=r.choice(np.array([-1,1],'f'),(16,n));ids=np.arange(16);coords=np.arange(n)
        else: ids=r.choice(eligible,16,replace=False);coords=r.choice(source.shape[1],n,replace=False);patterns=source[np.ix_(ids,coords)].copy()
        cues=[]
        for t in patterns:
            cs=[]
            for _ in range(reps):
                mask=r.random(n)<.30;x=np.zeros(n,'f');x[mask]=t[mask];x[mask&(r.random(n)<.10)]*=-1;cs.append((x,mask))
            cues.append(cs)
        # Pair wake and replay schedules across arms. Offline random seeds reset per arm.
        wake=[r.permutation(np.tile(np.arange(i*4,i*4+4),6)) for i in range(4)]
        extra=[r.permutation(np.tile(np.arange(i*4,i*4+4),6)) for i in range(4)]
        replay=[np.concatenate([r.choice(np.unique(np.concatenate([np.arange(i*4),wake[i][:(b+1)*8]])),8,replace=True) for b in range(3)]) for i in range(4)]
        np.savez_compressed(run/f'world_{seed}.npz',indices=idx,patterns=patterns,source_ids=ids,source_coordinates=coords,cues=np.array([[x for x,m in cs] for cs in cues]),cue_masks=np.array([[m for x,m in cs] for cs in cues]))
        for method in METHODS:
            w=np.zeros((n,k),'f');rr=np.random.default_rng(seed+100000);counts={'wake':0,'offline':0,'replay':0,'dream':0,'sham':0};history=[];anchor=None;importance=None
            for phase in range(4):
                for block in range(3):
                    stop()
                    for j in wake[phase][block*8:(block+1)*8]:
                        update(w,idx,patterns[j],anchor,importance);counts['wake']+=1
                    before=evaluate(w,idx,patterns,cues,phase) if block==2 else None
                    for t in range(block*8,(block+1)*8):
                        stop()
                        if method=='idle': continue
                        if method=='wake_extra': x=patterns[extra[phase][t]]
                        elif method=='replay' or (method.startswith('hybrid') and t%2==0): x=patterns[replay[phase][t]];counts['replay']+=1
                        else:
                            x=rr.choice(np.array([-1,1],'f'),size=n) if method=='random_sham' else dream(w,idx,rr)
                            if method=='random_sham': counts['sham']+=1
                            else:
                                counts['dream']+=1
                                # Post-hoc diagnostic only; not used in training or selection.
                                signed=patterns[:(phase+1)*4]@x/n;sim=np.abs(signed);best=int(np.argmax(sim));meta=dict(seed=seed,method=method,phase=phase,slot=t,vector_index=len(dream_arrays),nearest_similarity=float(sim[best]),nearest_signed=float(signed[best]),nearest_pattern=best,nonzero=float(np.mean(x!=0)))
                                dream_arrays.append(x.astype('i1'));dream_meta.append(meta)
                                if t in (0,1):
                                    cid=f'{seed}:{method}:{phase}';ledger.claim(cid,'Sisäisesti muodostunut muistokuvio; merkitys varmentamatta.','dream_hypothesis',meta) if cid not in ledger.claims else None
                        update(w,idx,x,anchor,importance);counts['offline']+=1
                after=evaluate(w,idx,patterns,cues,phase);history.append(dict(phase=phase,before_last_offline=before,after=after))
                if method=='hybrid_anchor':
                    anchor=w.copy();importance=np.minimum(1,np.abs(anchor)/(float(np.mean(np.abs(anchor)))+1e-8)).astype('f')
                np.savez_compressed(run/f'checkpoint_{seed}_{method}_{phase}.npz',weights=w)
            diag=[history[i]['after'][i]['bit'] for i in range(4)];final=[x['bit'] for x in history[-1]['after']];forget=float(np.mean([max(0,max(h['after'][j]['bit'] for h in history[j:])-final[j]) for j in range(3)]));bwt=float(np.mean([final[j]-diag[j] for j in range(3)]))
            record=dict(seed=seed,method=method,history=history,final_old=float(np.mean(final[:3])),final_new=final[-1],final_all=float(np.mean(final)),forgetting=forget,backward_transfer=bwt,acquisition=float(np.mean(diag)),counts=counts)
            records.append(record);allcounts.append(counts);print('RESULT',seed,method,json.dumps({k:v for k,v in record.items() if k!='history'}),flush=True)
    checks['wake_budget']=all(c['wake']==96 for c in allcounts);checks['offline_budget']=all(x['counts']['offline']==(0 if x['method']=='idle' else 96) for x in records)
    checks['replay_dream_counts']=all(x['counts']['replay']==(96 if x['method']=='replay' else 48 if x['method'].startswith('hybrid') else 0) and x['counts']['dream']==(96 if x['method']=='spontaneous' else 48 if x['method'].startswith('hybrid') else 0) for x in records)
    checks['dreams_no_evidence']=bool(ledger.claims) and all(ledger.state(c)['confidence']==.5 and ledger.state(c)['status']=='uncertain' and ledger.state(c)['events']==0 for c in ledger.claims)
    reload=Ledger(ledger.path);checks['dream_ledger_restart']=reload.events==ledger.events;checks['sources_unchanged']=all(sha(Path(q))==h for q,h in hashes.items());checks['finite_metrics']=all(np.isfinite(x['final_all']) for x in records)
    require(all(checks.values()),str(checks));np.savez_compressed(run/'dream_vectors.npz',vectors=np.array(dream_arrays,dtype='i1'));(run/'dream_index.json').write_text(json.dumps(dream_meta,indent=2));summary={}
    for m in METHODS:
        rs=[x for x in records if x['method']==m];summary[m]={key:float(np.mean([x[key] for x in rs])) for key in ('final_old','final_new','final_all','forgetting','backward_transfer','acquisition')};summary[m]['dream_similarity']=float(np.mean([x['nearest_similarity'] for x in dream_meta if x['method']==m])) if any(x['method']==m for x in dream_meta) else None
    dream_groups=[]
    for seed in range(36001,36001+seeds):
        for method in ('spontaneous','hybrid','hybrid_anchor'):
            for phase in range(4):
                ds=[x for x in dream_meta if x['seed']==seed and x['method']==method and x['phase']==phase];counts=np.bincount([x['nearest_pattern'] for x in ds],minlength=(phase+1)*4);dream_groups.append(dict(seed=seed,method=method,phase=phase,dominant_fraction=float(counts.max()/len(ds)),distinct_nearest=int(np.count_nonzero(counts)),inverted_fraction=float(np.mean([x['nearest_signed']<0 for x in ds]))))
    result=dict(dream_groups=dream_groups,status='SELF_TEST_COMPLETE' if a.self_test else 'DIAGNOSTIC_COMPLETE',self_test=a.self_test,neurons=n,synapses=n*k,seeds=seeds,checks=checks,source_sha256=hashes,summary=summary,records=records,dream_vectors=len(dream_arrays),dream_hypotheses=len(ledger.claims),notes='Fresh isolated graph, not production network. No SSD integration; offline update counts matched except idle. Synthetic pattern task; not subjective dreams.')
    stop();(run/'summary.json').write_text(json.dumps(result,indent=2,allow_nan=False));print('SUMMARY',json.dumps(summary),flush=True);print('CONTROLS',json.dumps(checks),flush=True);print(result['status'],run/'summary.json',flush=True)
if __name__=='__main__':main()
