#!/usr/bin/env python3
"""NC10: matched-seed, reset-state learning and recovery suite."""
import argparse,csv,datetime,fcntl,hashlib,json,math,os,re,signal,statistics,subprocess,sys,tempfile,time
from pathlib import Path
from run_nc06 import archive,download_dir,stop_child,Interrupted
from run_nc08 import atomic_json
from nc10_validate import analyze,check
ROOT=Path(__file__).resolve().parent
CONFIGS=[('control',0,.02),('signed002',3,.02),('signed010',3,.1),('signed030',3,.3),('positive010',1,.1),('positive030',1,.3)]
PLAN=[dict(id=f'{seed}-{name}',name=name,exp='plastic',variant=variant,strength=rate,seed=seed,scenario='probe',cycles=2400,status='NOT_RUN') for seed in (250,251,252,253) for name,variant,rate in CONFIGS]
TRIALS=[(0,0.,0.),(1,0.,0.),(0,.005,0.),(1,.005,0.),(1,.015,.014),(0,.015,.014),(0,.025,.02),(1,.025,.02),(1,.05,0.),(0,.05,0.),(0,.1,0.),(1,.1,0.)]
CONDITIONS=['weak5','competition-close','competition','half','full']
BUDGET=24*360+180+300

def learning_metrics(s,case):
    cp=re.findall(r'^NC10 CHECKPOINT: (\d+) FIELD: (\d+) EMA: (\d+)$',s,re.M)
    tpl=re.findall(r'^NC10 TEMPLATES: (\d+) (\d+) SHAM: (\d+)$',s,re.M)
    check(len(cp)==len(tpl)==1 and tpl[0][0]!=tpl[0][1],'checkpoint/templates')
    starts=re.findall(r'^NC10 PROBE START: (\d+) STATE: (\d+) FIELD: (\d+) EMA: (\d+)$',s,re.M)
    check([int(x[0]) for x in starts]==[100,200,300]+list(range(1000,1360,30)) and all(x[1]==cp[0][0] and x[1:]==starts[0][1:] for x in starts),'probe reset equality')
    sh=re.findall(r'^NC10 SHAM: (\d+) HASH: (\d+) CHANGE: (\S+)$',s,re.M)
    check(len(sh)==2 and [x[0] for x in sh]==['0','1'] and sh[0][1]==sh[1][1] and float(sh[1][2])==0 and math.isfinite(float(sh[0][2])) and float(sh[0][2])>=0,'sham repeat')
    if case['variant']==0:check(sh[0][1]==tpl[0][2] and float(sh[0][2])==0,'control sham changed')
    rows=re.findall(r'^NC10 REPLAY: (\d+) LABEL: (\d+) AMP: (\S+) DISTRACTOR: (\S+) CA: (\S+) CB: (\S+) MARGIN: (\S+) HASH: (\d+)$',s,re.M)
    check([int(x[0]) for x in rows]==list(range(2,12)),'replay coverage')
    margins=[];hashes=[]
    for i,label,amp,dist,ca,cb,margin,h in rows:
        i,label=int(i),int(label);amp,dist,ca,cb,margin=map(float,(amp,dist,ca,cb,margin));expected=TRIALS[i]
        check(label==expected[0] and abs(amp-expected[1])<1e-6 and abs(dist-expected[2])<1e-6,'trial identity')
        check(all(map(math.isfinite,(ca,cb,margin))) and max(abs(ca),abs(cb))<=1.00001 and abs(margin-(ca-cb if label==0 else cb-ca))<=1e-5,'cosine metric')
        margins.append(margin);hashes.append(h)
    rec=re.findall(r'^NC10 RECOVERY START: (\S+)$',s,re.M);check(len(rec)==1 and math.isfinite(float(rec[0])),'recovery sample')
    acts=[(int(t),float(a)) for t,a in re.findall(r'^STEP: (\d+) ACTIVITY: (\S+)',s,re.M)]
    near=[(int(t),int(lo)) for t,lo in re.findall(r'^NC06 SCALE STEP: (\d+) SCALE: \S+ NEAR_HIGH: \d+ NEAR_LOW: (\d+)',s,re.M)]
    plastic=re.findall(r'^NC07 PLASTIC STEP: (\d+) ERROR: (\S+) CHANGES: (\d+) REWARD: (\S+)',s,re.M)
    expected_steps=[t+1 for p in (400,500,700,800) for t in range(p,p+16)] if case['variant'] else []
    check([int(x[0]) for x in plastic]==expected_steps,'training window coverage')
    for t,err,ch,reward in plastic:
        label=0 if int(t)<=416 or 700<int(t)<=716 else 1
        expected=1 if case['variant']==1 or label==0 else -1
        check(float(reward)==expected,'reward schedule')
    recovery=[a for t,a in acts if t>=1400];check(len(recovery)==11 and len(near)==24,'recovery coverage')
    return dict(checkpoint=cp[0],templates=tpl[0],probe_start=starts[0][1:],sham_change=float(sh[0][2]),nc10_accuracy=sum(x>0 for x in margins)/10,nc10_mean_margin=statistics.mean(margins),nc10_hard_margin=statistics.mean(margins[:6]),nc10_margins=margins,nc10_response_hashes=hashes,condition_margins={k:statistics.mean(margins[i*2:i*2+2]) for i,k in enumerate(CONDITIONS)},recovery_start=float(rec[0]),recovery_activity=recovery,recovery_last300_mean=statistics.mean(recovery[-3:]),recovery_near_low=near[-1][1])

def metrics(path,case):
    s=path.read_text();head=re.findall(r'^NC08 EXP: plastic VARIANT: (\d+) STRENGTH: (\S+) SEED: (\d+)$',s,re.M)
    check(len(head)==1 and int(head[0][0])==case['variant'] and abs(float(head[0][1])-case['strength'])<1e-6 and int(head[0][2])==case['seed'],'case identity')
    check('NC10 INPUT WIDTH: 8192 DOWNSTREAM: 1983616' in s and 'MODE: soft GAIN: 2.45 CYCLES: 2400 SCENARIO: probe' in s,'network configuration')
    m=analyze(path,case);m.update(learning_metrics(s,case));return m

def pair(c,baseline):
    m=c['metrics'];b=baseline['metrics'];check(m['checkpoint']==b['checkpoint'] and m['templates']==b['templates'] and m['probe_start']==b['probe_start'],'paired checkpoint mismatch')
    m.update(paired_accuracy_delta=m['nc10_accuracy']-b['nc10_accuracy'],paired_hard_margin_delta=m['nc10_hard_margin']-b['nc10_hard_margin'],paired_margin_delta=m['nc10_mean_margin']-b['nc10_mean_margin'],paired_response_changed=m['nc10_response_hashes']!=b['nc10_response_hashes'],paired_recovery_delta=m['recovery_last300_mean']-b['recovery_last300_mean'])

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--plan',action='store_true');p.add_argument('--resume',action='store_true');args=p.parse_args()
    if args.plan:
        for c in PLAN:print(c)
        print('24 x 2400 cycles, 57,600 cycles; 6 min/run; 2 h 32 min budget plus ZIP/cleanup.');return 0
    logs=ROOT/'logs';logs.mkdir(exist_ok=True)
    lock=(logs/'nc10.lock').open('a')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:p.error('NC10 already running')
    fingerprint=hashlib.sha256(b''.join(f.read_bytes() for f in sorted([*ROOT.glob('*.hpp'),*ROOT.glob('*.py'),*ROOT.glob('*.cpp')]))).hexdigest()
    if args.resume:
        dirs=sorted((d for d in logs.glob('NC10-Mega-*') if (d/'status.json').is_file()),key=lambda x:x.stat().st_mtime)
        if not dirs:p.error('no resumable run')
        log=dirs[-1];status=json.loads((log/'status.json').read_text());check(status['fingerprint']==fingerprint,'resume requires same source');records=status['records']
        check([c['id'] for c in records]==[c['id'] for c in PLAN],'resume plan mismatch')
        for c in records:
            if c['status']=='NUMERICAL_PASS':c['metrics']=metrics(log/(c['id']+'.txt'),c)
            else:c['status']='NOT_RUN';c.pop('metrics',None);c.pop('seconds',None)
        for i,c in enumerate(records):
            if c['variant'] and c['status']=='NUMERICAL_PASS':pair(c,records[i-i%6])
    else:
        log=Path(tempfile.mkdtemp(prefix='NC10-Mega-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-',dir=logs));records=[dict(c) for c in PLAN];status=dict(version='NC10-Mega',records=records,started=datetime.datetime.now().astimezone().isoformat(),fingerprint=fingerprint)
    status['status']='RUNNING';status.pop('error',None);t0=time.monotonic();deadline=t0+BUDGET
    def save():
        atomic_json(log/'status.json',status)
        cols=['id','name','seed','variant','strength','cycles','status','seconds','activity','active','gsyn_s','sample_weight_changes','plastic_sample_updates','nc10_accuracy','nc10_mean_margin','nc10_hard_margin','nc10_margins','condition_margins','sham_change','paired_accuracy_delta','paired_hard_margin_delta','paired_margin_delta','paired_response_changed','recovery_start','recovery_last300_mean','recovery_near_low','paired_recovery_delta']
        tmp=log/'results.csv.tmp'
        with tmp.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader()
            for c in records:w.writerow({**c,**c.get('metrics',{})})
        os.replace(tmp,log/'results.csv')
        summary=[]
        for name,_,_ in CONFIGS[1:]:
            ms=[c['metrics'] for c in records if c['name']==name and c['status']=='NUMERICAL_PASS' and 'paired_hard_margin_delta' in c['metrics']]
            if ms:summary.append(dict(name=name,pairs=len(ms),mean_hard_delta=statistics.mean(m['paired_hard_margin_delta'] for m in ms),positive_hard_pairs=sum(m['paired_hard_margin_delta']>0 for m in ms),mean_accuracy_delta=statistics.mean(m['paired_accuracy_delta'] for m in ms),mean_recovery_delta=statistics.mean(m['paired_recovery_delta'] for m in ms)))
        atomic_json(log/'paired_summary.json',summary)
    def run(cmd,name,limit,env=None):
        end=min(deadline,time.monotonic()+limit)
        if end<=time.monotonic():raise TimeoutError(name)
        with (log/name).open('w') as f:
            child=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                while child.poll() is None:
                    if time.monotonic()>=end:raise TimeoutError(name)
                    time.sleep(.2)
                if child.returncode:raise RuntimeError(f'{name}: exit {child.returncode}')
            finally:stop_child(child)
    def interrupted(sig,frame):raise Interrupted(sig)
    for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):signal.signal(sig,interrupted)
    binary=log/'ghost_nn_nc10';rc=1
    try:
        save();print('LOGDIR',log,flush=True);build_end=time.monotonic()+180
        for name in ('nc08_selftest','nc09_selftest','nc10_selftest'):
            b=log/name;run(['g++','-O2','-std=c++17',name+'.cpp','-o',str(b)],name+'-build.txt',build_end-time.monotonic());run([str(b)],name+'.txt',build_end-time.monotonic());b.unlink()
        run(['g++','-O3','-std=c++17','-ffp-contract=off','ghost_nn_nc10.cpp','-o',str(binary),'-lOpenCL'],'gpu-build.txt',build_end-time.monotonic())
        env=os.environ.copy();env.pop('OCL_ICD_FILENAMES',None);env.update(OCL_ICD_VENDORS='/etc/OpenCL/vendors/',RUSTICL_ENABLE='radeonsi')
        for i,c in enumerate(records):
            if c['status']=='NUMERICAL_PASS':continue
            c['status']='RUNNING';save();t=time.monotonic();print(f'[{i+1}/24] {c["id"]}',flush=True)
            name=c['id']+'.txt';run(['stdbuf','-oL','-eL',str(binary),'soft','2.45','2400','probe','chem8','plastic',str(c['variant']),str(c['strength']),str(c['seed'])],name,360,env)
            c['metrics']=metrics(log/name,c);c['seconds']=round(time.monotonic()-t,3)
            if c['variant']:pair(c,records[i-i%6])
            c['status']='NUMERICAL_PASS';m=c['metrics'];print('  accuracy',m['nc10_accuracy'],'hard margin',m['nc10_hard_margin'],'paired delta',m.get('paired_hard_margin_delta'),'final activity',m['activity'],flush=True);save()
        status['status']='SERIES_COMPLETED';rc=0
    except Interrupted as e:status['status']='INTERRUPTED';rc=128+e.signum
    except Exception as e:status.update(status='FAILED',error=str(e));print('FAILED',e,flush=True)
    finally:
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):signal.signal(sig,signal.SIG_IGN)
        for c in records:
            if c['status']=='RUNNING':c['status']=status['status']
        for name in ('ghost_nn_nc10','nc08_selftest','nc09_selftest','nc10_selftest'):(log/name).unlink(missing_ok=True)
        status.update(seconds=round(time.monotonic()-t0,3),end=datetime.datetime.now().astimezone().isoformat(),exit_code=rc);save()
        try:print('TULOSPAKETTI:',archive(log,download_dir()),flush=True)
        except Exception as e:print('ZIP FAILED:',e,'logs:',log,file=sys.stderr);rc=1
    return rc
if __name__=='__main__':sys.exit(main())
