#!/usr/bin/env python3
"""Read only existing raw files. No neural simulation. Run in new audit directory."""
import csv, collections as C, pathlib as P, hashlib, json
ROOT=P.Path.home()/'Ghost_Micro_Lab'
files=set()
def rows(p):
    files.add(p)
    with p.open(newline='') as f: yield from csv.DictReader(f)
def add(d,k,v): d[k]+=v
def sums():return C.defaultdict(float)
def counts():return C.defaultdict(sums)
def f(r,k):return float(r[k])
def i(r,k):return int(r[k])
def save(name,d,keynames):
    ks=sorted({k for v in d.values() for k in v})
    with open(name,'w',newline='') as out:
        w=csv.writer(out);w.writerow(keynames+ks)
        for k,v in sorted(d.items()):w.writerow([*k,*[v.get(x,0) for x in ks]])
rgcounts=C.Counter(t*3//10 for t in range(100))
r4=ROOT/'Neural_Repair_R4/branches/chemical/logs/run-20261223-111739'
slot=counts();regional=counts();gate=counts();gate_window=counts()
for p in sorted(r4.glob('s*/c*-k*/a*/slots.csv')):
    kind=int(p.parent.parent.name.split('-k')[1]);arm=int(p.parent.name[1:])
    gd=C.defaultdict(list); ct=0
    for r in rows(p.parent/'chem.csv'):
        if i(r,'channel')!=5:continue
        d=f(r,'pre_delta'); g=d-.045 if d>.045 else d+.045 if d<-.045 else 0
        gd[i(r,'region')].append(abs(g))
        z=gate[kind,arm];z['region_ticks']+=1;z['positive_region_ticks']+=g>0;z['negative_region_ticks']+=g<0;z['open_target_slot_ticks']+=99*rgcounts[i(r,'region')]*(g!=0);z['all_target_slot_ticks']+=99*rgcounts[i(r,'region')]
        z['positive_integral']+=max(g,0);z['negative_integral']+=max(-g,0)
    assert len(gd)==30 and all(len(v)==16 for v in gd.values())
    g=gate_window[kind,arm];g['windows']+=1;g['ever_open_regions']+=sum(any(x>0 for x in v) for v in gd.values());g['all_regions']+=30
    for r in rows(p):
        ct+=1; region=i(r,'target')*3//10; ei='I' if i(r,'inhibitory') else 'E'; exp='delivered' if i(r,'delivered_nonzero') else 'no_delivery_whole_window'
        ga=f(r,'gate_abs_sum'); elig=f(r,'elig_abs_sum'); actual=f(r,'actual_l1')
        assert abs(ga-sum(gd[region]))<2e-6,(p,r,ga,sum(gd[region]))
        for z in (slot[kind,arm,ei,exp],regional[kind,arm,region,ei]):
            z['slot_windows']+=1;z['gate_open_ever']+=ga>0;z['elig_nonzero_ever']+=elig>0;z['updated_slots']+=actual>0;z['gate_and_elig_ever']+=ga>0 and elig>0
            z['gate_and_elig_but_no_update']+=ga>0 and elig>0 and actual==0
            for k in ('actual_l1','attempted_l1','changed_ticks','changed_without_delivery','changed_without_local_effect','elig_abs_sum','gate_abs_sum','delivered_nonzero','zero_formed_ticks'):z[k]+=f(r,k)
            net=f(r,'w_end')-f(r,'w_start');z['net_strengthen_slots']+=net>0 if ei=='E' else net<0;z['net_weaken_slots']+=net<0 if ei=='E' else net>0
    assert ct==9900
    # Slot counts above are actual within-window exposure, not causal classification.
save('R4_slots_by_exposure.csv',slot,['anchor_kind','arm','EI','delivery'])
save('R4_regions.csv',regional,['anchor_kind','arm','target_region','EI'])
for k,v in gate_window.items(): gate[k].update(v)
save('R4_gate_coverage.csv',gate,['anchor_kind','arm'])
# Phase1 captured field before/after, not kernel pre-delta (external injection may intervene).
phase=counts()
for seed in range(2):
    p=ROOT/f'Causal_Learning_R1/logs/da_timing/s{seed}'
    raw={}
    for r in rows(p/'chemistry_windows.csv'):
        if i(r,'channel')!=5:continue
        key=(i(r,'arm'),i(r,'slot'),i(r,'step'),i(r,'region'));assert key not in raw
        raw[key]=(f(r,'before'),f(r,'after'))
    assert len(raw)==9*4*8*30
    for arm in range(1,9):
        slotn=(arm-1)%4+1; z=phase[seed,arm,slotn]
        for (a,s,t,rg),(before,after) in raw.items():
            if (a,s)!=(arm,slotn):continue
            base_before,base_after=raw[0,s,t,rg]
            z['region_ticks']+=1;z['field_before_different']+=before!=base_before;z['field_after_different']+=after!=base_after
            z['field_after_lower']+=after<base_after;z['field_after_higher']+=after>base_after
            z['field_after_abs_diff']+=abs(after-base_after)
            z['native_after_min']=min(z.get('native_after_min',1),base_after);z['native_after_max']=max(z.get('native_after_max',0),base_after)
            z['off_after_min']=min(z.get('off_after_min',1),after);z['off_after_max']=max(z.get('off_after_max',0),after)
            z['affected_target_slot_ticks']+=99*rgcounts[rg]*(after!=base_after)
        assert z['region_ticks']==240
        z['regions_ever_changed']=sum(any(raw[arm,slotn,t,rg][1]!=raw[0,slotn,t,rg][1] for a,s,t,r in raw if a==arm and s==slotn and r==rg) for rg in range(30))
    for r in rows(p/'ticks.csv'):
        a=i(r,'arm');s=i(r,'slot')
        if a and i(r,'source_off'):
            z=phase[seed,a,s]
            for k in ('external_pos_requested','external_neg_requested','external_pos_actual','external_neg_abs_actual','endog_accepted','endog_debit','da_emitter_fires'):z[k]+=f(r,k)
save('P1_DA_field_coverage.csv',phase,['seed','arm','timing_slot'])
# Exact single omission physical effect, not outcome classification.
r6=counts()
for p in sorted((ROOT/'Neural_Repair_R6/branches/causal/logs').glob('causal-*/*/immediate.csv')):
    label=p.parent.name.split('-')[1];z=r6[label,]
    for r in rows(p):
        z['rows']+=1;z['nonzero_phi']+=f(r,'phi_effect')!=0;z['nonzero_voltage']+=f(r,'v_effect')!=0;z['firing_changed']+=i(r,'actual_fired')!=i(r,'omitted_fired');z['mask_changed']+=i(r,'mask_hamming')!=0
save('R6_immediate.csv',r6,['mechanism'])
# Source-off vs native historical neutral active-vs-quiet trajectories; no per-edge exposure linkage.
r6auto=counts()
for p in sorted((ROOT/'Neural_Repair_R6/branches/autonomous/logs').glob('historical-b*-s*/learned-dynamics.csv')):
    arm=int(p.parent.name.split('-b')[1].split('-')[0]);z=r6auto[arm,]
    r=next(r for r in rows(p) if i(r,'tick')==100000)
    z['roots']+=1
    for k in ('sustained','actual_l1','exc_l1','inh_l1','gate_pos','gate_neg','gate_abs_integral','release_accepted','mass_e_weaken','mass_e_strengthen','mass_i_weaken','mass_i_strengthen','saturated'):z[k]+=f(r,k)
save('R6_historical_neutral.csv',r6auto,['source_arm'])
hold=counts()
for p in sorted((ROOT/'Causal_Learning_R1/logs/holdout').glob('m*-s*/summary.csv')):
    data=list(rows(p));base={r['anchor']:r for r in data if i(r,'arm')==0}
    for r in data:
        if i(r,'arm')<2:continue
        exp='exposed' if i(r,'window_omitted_nonzero') else 'no_exposure';z=hold[exp,];b=base[r['anchor']]
        z['arms']+=1
        for k in ('first_action','outcome','success','stop','next_success','next_stop'):z[k+'_diff']+=r[k]!=b[k]
save('P1_holdout.csv',hold,['exposure'])
ret=counts()
for p in sorted((ROOT/'Causal_Learning_R1/logs/retention').glob('*/summary.csv')):
    for r in rows(p):
        z=ret[i(r,'mode'),i(r,'trial')]
        for k in ('ticks','weight_mass','eligibility_mass','success','stop','spikes'):z[k]+=f(r,k)
        z['rows']+=1
save('P1_retention.csv',ret,['mode','trial'])
for q in ('Causal_Learning_R1/engine/chemical/scale_kernel.c','Causal_Learning_R1/engine/chemical/bn09.c','Causal_Learning_R1/engine/chemical/bn09.h','Causal_Learning_R1/engine/chemical/r15_causal_driver.c','Causal_Learning_R1/src/da_timing.c','Neural_Repair_R4/branches/chemical/route.c','Neural_Repair_R6/branches/autonomous/PROTOCOL.md'):
    p=ROOT/q
    if p.exists():files.add(p)
with open('SOURCE_SHA256SUMS','w') as out:
    for p in sorted(files):
        h=hashlib.sha256()
        with p.open('rb') as ff:
            for b in iter(lambda:ff.read(1024*1024),b''):h.update(b)
        print(h.hexdigest(),p.relative_to(ROOT),sep='  ',file=out)
print('sources',len(files),'R4 slot windows',sum(v['slot_windows'] for v in slot.values()),'R4 region ticks',sum(v['region_ticks'] for v in gate.values()))
