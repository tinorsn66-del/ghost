#!/usr/bin/env python3
"""NC10 numerical log validation adapted from NC08."""
import argparse, csv, datetime, fcntl, hashlib, json, math, os, re, signal, statistics, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
from run_nc06 import archive, download_dir, stop_child, Interrupted
ROOT=Path(__file__).resolve().parent
CHANNELS=['GLU','GABA','ACh','GLY','ADO','DA','5HT','END','AEA','ENK','OXT','AVP','PRL','SP','DYN','NE','EPI','CORT','ORX','MEL']
TARGET=[1,0,5,0,18,14,15,12,17,13,17,10,5,10,5,17,1,6,19,18]
def atomic_json(path,obj):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n');os.replace(tmp,path)

def check(ok,msg):
    if not ok: raise ValueError(msg)

def analyze(path,case):
    s=path.read_text(errors='replace');cycles=case['cycles'];steps=list(range(100,cycles+1,100))
    check('SAMPLED REFERENCE: PASS' in s and 'NUMERICAL SAMPLE PASS' in s,'missing completion/reference')
    rows=re.findall(r'^STEP: (\d+) ACTIVITY: (\S+).*?RMS_STEP_CHANGE: (\S+).*?ACTIVE: (\d+) SATURATED: (\d+).*?CHANGED_SAMPLE: (\d+) MEAN_WEIGHT_DELTA: (\S+)',s,re.M)
    check([int(x[0]) for x in rows]==steps,'missing or duplicate samples')
    for _,a,rms,n,sat,w,d in rows:
        check(all(math.isfinite(float(x)) for x in (a,rms,d)) and 0<=float(a)<=.05 and 0<=float(rms)<=2 and 0<=int(n)<=2000000 and int(sat)==0 and 0<=int(w)<=25600 and float(d)>=0,'state/guard')
        if case['exp']!='plastic' or case['variant']%4==0:check(int(w)==0 and float(d)==0,'unexpected weight changes')
    gains=re.findall(r'^NC EFFECTIVE GAIN: (\S+) R0: (\S+) MIN_BOUND: (\S+) MAX_BOUND: (\S+)',s,re.M)
    check(len(gains)==len(steps),'gain count')
    for g,r,lo,hi in gains:
        g,r,lo,hi=map(float,(g,r,lo,hi));check(all(map(math.isfinite,(g,r,lo,hi))) and 2.43-1e-5<=lo<=g+1e-5 and g<=hi+1e-5<=2.45802,'gain limits')
    fields=re.findall(r'^NC04 FIELD: (\d+) (\S+) R0: (\S+) R1: (\S+) R2: (\S+) LAST: (\S+) MASS: (\S+) SPREAD: (\d+) MIN: (\S+) MAX: (\S+)',s,re.M)
    check(len(fields)==20*len(steps) and {(int(t),k) for t,k,*_ in fields}=={(t,k) for t in steps for k in CHANNELS},'field coverage')
    for _,_,*v in fields:
        check(all(math.isfinite(float(x)) for x in v) and 0<=float(v[-2])<=float(v[-1])<=1 and 0<=int(v[-3])<=2000,'field range')
    refs=[float(x) for x in re.findall(r'^NC06 LIVE REFERENCE ERROR: (\S+)',s,re.M)]
    check(len(refs)>=len(steps) and all(math.isfinite(x) and 0<=x<=1e-4 for x in refs),'live reference')
    hashes=re.findall(r'^STATE HASH: (\d+)',s,re.M);check(len(hashes)==len(steps),'hash count')
    scale=re.findall(r'^NC06 SCALE STEP: (\d+) SCALE: (\S+) NEAR_HIGH: (\d+) NEAR_LOW: (\d+)',s,re.M)
    check([int(x[0]) for x in scale]==steps and all(float(x[1])==8 and 0<=int(x[2])+int(x[3])<=2000000 for x in scale),'chem8 scale')
    probes=re.findall(r'^PROBE STEP: (\d+) A: (\S+) B: (\S+) REST: (\S+) REWARD: (\S+)',s,re.M)
    if case['scenario']=='probe':check(len(probes)==6 and all(all(math.isfinite(float(v)) for v in x) for x in probes),'probe count')
    interventions=re.findall(r'^NC07 INTERVENTION STEP: (\d+) COUNT: (\d+) DELTA: (\S+) ABS: (\S+) RECEPTOR_CHANGE: (\S+)',s,re.M)
    check([int(x[0]) for x in interventions]==steps and all(all(math.isfinite(float(v)) for v in x) for x in interventions),'intervention reports')
    expected_count={'interaction':(cycles-1)//10,'production':(cycles-1)//10,'receptor':(cycles-1)//100,'state':1,'allprod':(cycles-1)//10,'allcouple':(cycles-1)//10,'integrated':(cycles-1)//10,'receptor08':(cycles-1)//10+(cycles-1)//100}.get(case['exp'],0)
    check(int(interventions[-1][1])==expected_count,'intervention count mismatch')
    check(all(float(x[3])>=0 and float(x[4])>=0 for x in interventions),'intervention sign')
    plastic=re.findall(r'^NC07 PLASTIC STEP: (\d+) ERROR: (\S+) CHANGES: (\d+) REWARD: (\S+)',s,re.M)
    if case['exp']=='plastic' and case['variant']%4!=0:check(len(plastic)==64 and all(0<=float(x[1])<=.0005 for x in plastic),'plastic reference')
    else:check(not plastic,'unexpected plastic intervention')
    tail=rows[-max(3,len(rows)//4):];a=[float(x[1]) for x in tail];rms=statistics.mean(float(x[2]) for x in tail)
    intervention=float(interventions[-1][3]);receptor=float(interventions[-1][4]);changes=sum(int(x[2]) for x in plastic)
    if case['exp'] in ('interaction','production','state'):effect=intervention>1e-8
    elif case['exp']=='receptor':effect=receptor>1e-8
    elif case['exp']=='plastic':effect=changes>0 if case['variant']%4 else True
    else:effect=True
    if case['exp']=='ei':
        er=re.findall(r'^NC08 EI BLOCK: (\d+) DEGENERATE: (\d+) BALANCE_ERROR: (\S+) NORM_ERROR: (\S+)',s,re.M)
        check(len(er)==8 and all(int(x[1])==0 and 0<=float(x[2])<=.002 and 0<=float(x[3])<=.002 for x in er),'E/I row normalization')
    reffect=[float(x) for x in re.findall(r'^NC08 RECEPTOR_GAIN_EFFECT: (\S+)',s,re.M)]
    check(len(reffect)==len(steps) and all(math.isfinite(x) and x>=0 for x in reffect),'receptor gain samples')
    if case['exp']=='receptor08' and case['strength']==0:check(receptor==0 and reffect[-1]==0,'frozen receptor changed')
    replay=re.findall(r'^NC08 REPLAY: (\d+) MARGIN: (\S+) DA: (\S+) DB: (\S+)',s,re.M)
    check(not replay,'legacy replay unexpected')
    if case['exp'] in ('allprod','allcouple','integrated','receptor08'):
        effect=case['strength']>0 and (reffect[-1]>0 if case['exp']=='receptor08' else intervention>1e-8)
    contrast=[];residual=[]
    if probes:
        for i,k in ((0,1),(3,2)):
            pre,on,post=probes[i:i+3];other=3-k
            contrast.append(float(on[k])-float(on[other])-float(pre[k])+float(pre[other]));residual.append(float(post[k])-float(pre[k]))
    mae=statistics.mean(abs(v-.012) for v in a);drift=a[-1]-a[0]
    # Screening criteria are provisional, not proof of stability or learning.
    eligible=effect and .006<=a[-1]<=.020 and drift>=-.002 and rms>=1e-6 and int(scale[-1][2])+int(scale[-1][3])<=200000
    if case['scenario']=='probe':eligible=eligible and min(contrast)>0.01
    if case['exp']=='plastic' and case['variant']%4==0:eligible=False # negative control, never promote
    if cycles==6000:eligible=eligible and mae<=.002 and abs(drift)<=.001 and max(a)-min(a)<=.002
    speed=re.findall(r'GSYNAPSES/s: (\S+)',s);check(len(speed)==1 and math.isfinite(float(speed[0])) and float(speed[0])>0,'speed')
    return dict(activity=a[-1],active=int(rows[-1][3]),tail_mae=mae,tail_drift=drift,tail_range=max(a)-min(a),tail_rms=rms,max_near_high=max(int(x[2]) for x in scale),final_near_high=int(scale[-1][2]),gsyn_s=float(speed[0]),sample_weight_changes=int(rows[-1][5]),plastic_sample_updates=changes,intervention_abs=intervention,receptor_change=receptor,probe_contrast=contrast,probe_residual=residual,eligible=eligible,hashes=hashes,receptor_gain_effect=reffect[-1],replay_margin=[float(x[1]) for x in replay],replay_accuracy=sum(float(x[1])>0 for x in replay)/2 if replay else None)
