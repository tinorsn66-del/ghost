"""M37: distinguish weight consolidation, passive rest and modeled short-term depression."""
import sys, json, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'reference'))
import sleep_M36 as m
m.ROOT=ROOT
import numpy as np
METHODS=('idle','wake_extra','replay','homeostasis','abstract_frozen','replay_homeostasis')
def mean(x): return float(np.mean(x))
def metrics(w,idx,patterns,cues,phase):
    z=m.evaluate(w,idx,patterns,cues,phase)
    return dict(bit=mean([v['bit'] for v in z]),top1=mean([v['top1'] for v in z]),weight_rms=float(np.sqrt(np.mean(w*w))),row_abs_mean=mean(np.sum(np.abs(w),axis=1)),row_abs_max=float(np.max(np.sum(np.abs(w),axis=1))))
def scale(w,target):
    norms=np.sum(np.abs(w),axis=1,keepdims=True)
    factor=np.clip(target/np.maximum(norms,1e-8),.75,1.25)
    w*=factor.astype('f')
def abstract(w,idx,rng,x):
    # Low-amplitude state dynamics, no permanent weight updates.
    noise=rng.normal(0,.04,len(x)).astype('f')
    return np.tanh(.25*np.sum(w*x[idx],axis=1)+noise).astype('f')
def step(w,idx,x,r,mask,clamp,gain,enabled):
    y=np.tanh(gain*np.sum(w*(x*r)[idx],axis=1,dtype=np.float32)).astype('f')
    if mask is not None: y[mask]=clamp[mask]
    if enabled: r=np.clip(r+.04*(1-r)-.12*np.abs(y)*r,0,1).astype('f')
    return y,r
def probe(w,idx,r,cues,patterns,enabled):
    acc=[];amp=[]
    for j in range(12):
        for cue,mask in cues[j]:
            x=cue.copy();rr=r.copy()
            for _ in range(5): x,rr=step(w,idx,x,rr,mask,cue,2.,enabled)
            z=x[~mask]*patterns[j,~mask]
            acc.append(mean((z>0)+.5*(z==0)));amp.append(mean(np.abs(x[~mask])))
    return dict(bit=mean(acc),amplitude=mean(amp),resource=mean(r))
def fatigue_diagnostic(w,idx,patterns,cues,rng):
    # Presynaptic resource shared by outgoing synapses; NOT measured biological fatigue.
    # Both active and quiet paths use same resource equation, only drive/gain differ.
    out=[]; n=len(w);schedule=rng.integers(0,12,64)
    for enabled in (False,True):
        r=np.ones(n,'f');x=np.zeros(n,'f');fresh=probe(w,idx,r,cues,patterns,enabled)
        for j in schedule:
            cue,mask=cues[j][0];x,r=step(w,idx,x,r,mask,cue,2.,enabled)
        tired=probe(w,idx,r,cues,patterns,enabled)
        for mode in ('quiet','autonomous','continued'):
            xx=x.copy();rr=r.copy();trace=[]
            for t in range(1,65):
                if mode=='continued':
                    cue,mask=cues[schedule[(t-1)%64]][0];xx,rr=step(w,idx,xx,rr,mask,cue,2.,enabled)
                else:
                    xx,rr=step(w,idx,xx,rr,None,None,.15 if mode=='quiet' else 2.,enabled)
                if t in (1,4,16,64): trace.append(dict(step=t,activity=mean(np.abs(xx)),**probe(w,idx,rr,cues,patterns,enabled)))
            out.append(dict(resource_enabled=enabled,mode=mode,fresh=fresh,loaded=tired,trace=trace))
    return out

def main():
    m.stop();source,hashes,eligible=m.load();run=ROOT/'runs'/str(time.time_ns());run.mkdir(parents=True)
    n,k,seeds,reps=(384,48,2,2) if m.a.self_test else (2048,96,6,4)
    print('RUN',run,flush=True); records=[];states=[];checks={'passive_identical':True,'frozen_abstract_identical':True,'no_resource_null':True,'source_unchanged':True,'finite':True}
    for seed in range(37001,37001+seeds):
        m.stop();r=np.random.default_rng(seed);idx=r.integers(0,n,(n,k),dtype=np.int32);rows=np.arange(n)[:,None];idx=np.where(idx==rows,(idx+1)%n,idx).astype('i')
        if source is None: patterns=r.choice(np.array([-1,1],'f'),(16,n));ids=np.arange(16);coords=np.arange(n)
        else: ids=r.choice(eligible,16,replace=False);coords=r.choice(source.shape[1],n,replace=False);patterns=source[np.ix_(ids,coords)].copy()
        cues=[]
        for t in patterns:
            cs=[]
            for _ in range(reps):
                mask=r.random(n)<.30;x=np.zeros(n,'f');x[mask]=t[mask];x[mask&(r.random(n)<.10)]*=-1;cs.append((x,mask))
            cues.append(cs)
        w=np.zeros((n,k),'f');target=None
        for phase in range(3):
            for j in r.permutation(np.tile(np.arange(phase*4,phase*4+4),6)):
                m.update(w,idx,patterns[j])
            if phase==0: target=np.sum(np.abs(w),axis=1,keepdims=True).copy()
        base=w.copy();base_metric=metrics(base,idx,patterns,cues,2)
        replay=r.permutation(np.tile(np.arange(12),2));extra=r.permutation(np.tile(np.arange(8,12),6));novel=r.permutation(np.tile(np.arange(12,16),6))
        np.savez_compressed(run/f'world_{seed}.npz',indices=idx,patterns=patterns,source_ids=ids,source_coordinates=coords,cues=np.array([[x for x,mk in cs] for cs in cues]),cue_masks=np.array([[mk for x,mk in cs] for cs in cues]),base_weights=base,replay_schedule=replay,wake_extra_schedule=extra,novel_schedule=novel)
        for method in METHODS:
            m.stop();w=base.copy();rng=np.random.default_rng(seed+100000);x=np.zeros(n,'f');activities=[];updates=0;scales=0
            for slot in range(24):
                m.stop()
                if method=='wake_extra': m.update(w,idx,patterns[extra[slot]]);updates+=1
                elif method in ('replay','replay_homeostasis'): m.update(w,idx,patterns[replay[slot]]);updates+=1
                if method in ('homeostasis','replay_homeostasis') and slot==23: scale(w,target);scales+=1
                if method=='abstract_frozen': x=abstract(w,idx,rng,x);activities.append(mean(np.abs(x)))
            if method=='idle': checks['passive_identical'] &= np.array_equal(w,base)
            if method=='abstract_frozen': checks['frozen_abstract_identical'] &= np.array_equal(w,base)
            post=metrics(w,idx,patterns,cues,2);trajectory=[];drift=float(np.sqrt(np.mean((w-base)**2)))
            np.savez_compressed(run/f'after_{seed}_{method}.npz',weights=w)
            for step_i,j in enumerate(novel,1):
                m.update(w,idx,patterns[j]);
                if step_i in (1,4,8,16,24):
                    q=m.evaluate(w,idx,patterns,cues,3);trajectory.append(dict(updates=step_i,old=mean([v['bit'] for v in q[:3]]),new=q[3]['bit'],all=mean([v['bit'] for v in q])))
            row=dict(seed=seed,method=method,before=base_metric,after=post,weight_drift_rms=drift,offline_updates=updates,scaling_steps=scales,abstract_activity=mean(activities) if activities else None,novel=trajectory)
            records.append(row);print('RESULT',seed,method,json.dumps(row),flush=True)
        state=fatigue_diagnostic(base,idx,patterns,cues,r);states.extend([dict(seed=seed,**s) for s in state]);null=[s for s in state if not s['resource_enabled']];checks['no_resource_null'] &= all(s['fresh']==s['loaded'] and all(abs(t['bit']-s['fresh']['bit'])<1e-12 and t['resource']==1 for t in s['trace']) for s in null)
        print('RESOURCE',seed,json.dumps(state),flush=True)
    checks['source_unchanged']=all(m.sha(Path(q))==h for q,h in hashes.items());checks['finite']=all(np.isfinite(x['novel'][-1]['all']) for x in records);m.require(all(checks.values()),str(checks))
    summary={}
    for method in METHODS:
        rs=[x for x in records if x['method']==method];summary[method]=dict(before=mean([x['before']['bit'] for x in rs]),after=mean([x['after']['bit'] for x in rs]),weight_drift_rms=mean([x['weight_drift_rms'] for x in rs]),old_after_novel=mean([x['novel'][-1]['old'] for x in rs]),new_after_novel=mean([x['novel'][-1]['new'] for x in rs]),new_after_4=mean([x['novel'][1]['new'] for x in rs]),all_after_novel=mean([x['novel'][-1]['all'] for x in rs]))
    resource={}
    for mode in ('quiet','autonomous','continued'):
        ss=[s for s in states if s['resource_enabled'] and s['mode']==mode];resource[mode]={key:mean([s['fresh'][key] for s in ss]) for key in ('bit','amplitude','resource')};resource[mode]={'fresh':resource[mode],'loaded':{k:mean([s['loaded'][k] for s in ss]) for k in ('bit','amplitude','resource')},'after64':{k:mean([s['trace'][-1][k] for s in ss]) for k in ('bit','amplitude','resource','activity')}}
    result=dict(status='SELF_TEST_COMPLETE' if m.a.self_test else 'DIAGNOSTIC_COMPLETE',self_test=m.a.self_test,neurons=n,synapse_slots=n*k,seeds=seeds,checks=checks,source_sha256=hashes,summary=summary,resource_summary=resource,records=records,resource_records=states,notes='Isolated M36-derived graph; not production. Equal wake and novel training schedules, offline slots equal but number and cost of updates differ. Resource model is explicitly imposed, not proof of natural fatigue. No SSD integration.')
    (run/'summary.json').write_text(json.dumps(result,indent=2,allow_nan=False));print('SUMMARY',json.dumps(summary),flush=True);print('RESOURCE_SUMMARY',json.dumps(resource),flush=True);print('CONTROLS',json.dumps(checks),flush=True);print(result['status'],run/'summary.json',flush=True)
if __name__=='__main__':main()
