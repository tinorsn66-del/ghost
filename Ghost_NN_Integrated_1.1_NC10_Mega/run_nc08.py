#!/usr/bin/env python3
"""NC08 Mega: resumable isolated experiments with bounded runtime and automatic archives."""
import argparse, csv, datetime, fcntl, hashlib, json, math, os, re, signal, statistics, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
from run_nc06 import archive, download_dir, stop_child, Interrupted
ROOT=Path(__file__).resolve().parent
TOTAL_BUDGET=6*3600+46*60
CHANNELS=['GLU','GABA','ACh','GLY','ADO','DA','5HT','END','AEA','ENK','OXT','AVP','PRL','SP','DYN','NE','EPI','CORT','ORX','MEL']
TARGET=[1,0,5,0,18,14,15,12,17,13,17,10,5,10,5,17,1,6,19,18]
def plan():
    out=[]
    def add(id,exp,variant=0,strength=0,seed=250,scenario='free',cycles=1200):
        out.append(dict(id=id,exp=exp,variant=variant,strength=strength,seed=seed,scenario=scenario,cycles=cycles,status='NOT_RUN'))
    add('001-baseline-chem8','base',cycles=6000)
    for i in range(20):add(f'{len(out)+1:03}-ei-{i:02}','ei',i)
    for i in range(10):add(f'{len(out)+1:03}-allprod-{i:02}','allprod',i,0 if i%2==0 else [.00005,.0001,.0002,.0004,.0008][i//2],250+i//2)
    for i in range(10):add(f'{len(out)+1:03}-allcouple-{i:02}','allcouple',i,0 if i%2==0 else [.0005,.001,.002,.004,.008][i//2])
    for i in range(10):add(f'{len(out)+1:03}-receptor-{i:02}','receptor08',i,0 if i%2==0 else .03)
    for i in range(20):add(f'{len(out)+1:03}-plastic-{i:02}','plastic',i,.002 if i//4%2==0 else .005,250+i//4,scenario='probe')
    for i in range(10):add(f'{len(out)+1:03}-integrated-{i:02}','integrated',i,0 if i%2==0 else .0002,scenario='probe')
    for i in range(4):add(f'{len(out)+1:03}-long-selected-{i+1}','selected',cycles=6000)
    assert len(out)==85 and sum(x['cycles']==6000 for x in out)==5
    return out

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
    if case['exp']=='plastic' and case['variant']%4!=0:check(len(plastic)==16 and all(0<=float(x[1])<=.0005 for x in plastic),'plastic reference')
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
    if case['exp']=='plastic':check([x[0] for x in replay]==['0','1'] and all(math.isfinite(float(v)) for x in replay for v in x),'replay metrics')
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

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--resume',nargs='?',const='latest');ap.add_argument('--plan',action='store_true');a=ap.parse_args()
    if a.plan:
        for x in plan():print(x['id'],x['cycles'],x['exp'],x['variant'],x['strength'],x['seed'],x['scenario'])
        print('85 ajoa; enimmäisbudjetti 6 h 46 min per suoritus, normaalilla käyttöjärjestelmällä.');return 0
    logs=ROOT/'logs';logs.mkdir(exist_ok=True)
    if a.resume:
        if a.resume=='latest':
            options=sorted((p for p in logs.glob('NC08-Mega-*') if (p/'status.json').is_file()),key=lambda p:p.stat().st_mtime)
            if not options:ap.error('no resumable run')
            log=options[-1]
        else:log=(logs/a.resume).resolve()
        if log.parent!=logs.resolve() or not (log/'status.json').is_file():ap.error('invalid resume path')
    else:log=Path(tempfile.mkdtemp(prefix='NC08-Mega-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-',dir=logs))
    lock=(logs/'nc08-gpu.lock').open('a');
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:ap.error('another NC08 run already active')
    fingerprint=hashlib.sha256(b''.join(f.read_bytes() for f in sorted([*ROOT.glob('*.hpp'),ROOT/'run_nc08.py',ROOT/'run_nc06.py',ROOT/'ghost_nn_nc08.cpp']))).hexdigest()
    if a.resume:
        status=json.loads((log/'status.json').read_text());check(status['fingerprint']==fingerprint,'resume requires same code')
        for x in status['records']:
            if x['status'] in ('RUNNING','INTERRUPTED','TIMEOUT','FAILED','VALIDATION_FAILED'):x['status']='NOT_RUN';x.pop('metrics',None);x.pop('reason',None)
    else:status=dict(version='NC08',fingerprint=fingerprint,records=plan(),started=datetime.datetime.now().astimezone().isoformat())
    status.pop('error',None);status['status']='RUNNING';start=time.monotonic();deadline=start+TOTAL_BUDGET
    summary=(log/'summary.txt').open('a',buffering=1)
    def emit(msg):print(msg,flush=True);summary.write(msg+'\n')
    def save():
        atomic_json(log/'status.json',status)
        cols=['id','exp','variant','strength','seed','scenario','cycles','status','seconds','activity','active','tail_mae','tail_drift','tail_range','tail_rms','max_near_high','final_near_high','gsyn_s','sample_weight_changes','plastic_sample_updates','intervention_abs','receptor_change','probe_contrast','probe_residual','eligible','selected_from','reason','receptor_gain_effect','replay_margin','replay_accuracy','paired_control','paired_activity_delta','paired_replay_margin_delta','paired_state_changed','control_case']
        with (log/'results.csv.tmp').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader()
            for x in status['records']:w.writerow({**x,**x.get('metrics',{})})
        os.replace(log/'results.csv.tmp',log/'results.csv')
    def handle(sig,frame):raise Interrupted(sig)
    for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):signal.signal(sig,handle)
    def run(cmd,out,limit,env=None):
        until=min(deadline,time.monotonic()+limit)
        if until<=time.monotonic():return 124
        p=None
        with out.open('w',buffering=1) as f:
            try:
                p=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
                while p.poll() is None:
                    if time.monotonic()>=until:stop_child(p);return 124
                    time.sleep(.2)
                return p.returncode
            finally:
                if p is not None:stop_child(p)
    binary=log/'ghost_nn_nc08';rc=1
    try:
        save();emit('LOGDIR '+str(log));emit('RESULT DIRECTORY '+str(download_dir()))
        compile_deadline=time.monotonic()+180
        for name in ('nc04_selftest','nc05_selftest','nc06_selftest','nc07_selftest','nc08_selftest'):
            b=log/name
            check(run(['g++','-O2','-std=c++17',name+'.cpp','-o',str(b)],log/(name+'-build.txt'),max(0,compile_deadline-time.monotonic()))==0,name+' build failed')
            check(run([str(b)],log/(name+'.txt'),max(0,compile_deadline-time.monotonic()))==0,name+' failed');b.unlink()
        check(run(['g++','-O3','-std=c++17','-ffp-contract=off','ghost_nn_nc08.cpp','-o',str(binary),'-lOpenCL'],log/'gpu-build.txt',max(0,compile_deadline-time.monotonic()))==0,'GPU build failed/timeout')
        env=os.environ.copy();env.pop('OCL_ICD_FILENAMES',None);env.update(OCL_ICD_VENDORS='/etc/OpenCL/vendors/',RUSTICL_ENABLE='radeonsi')
        records=status['records']
        if records[0]['status']=='NUMERICAL_PASS':
            with zipfile.ZipFile(next((ROOT/'research_original').glob('*chem8*tulokset.zip'))) as z:old=re.findall(r'^STATE HASH: (\d+)',z.read('chem8.txt').decode(),re.M)
            status['historical_hash_match']=old==records[0]['metrics']['hashes'];save()
            check(status['historical_hash_match'],'baseline differs from historical NC06')
        for i,c in enumerate(records):
            if c['status']!='NOT_RUN':continue
            if time.monotonic()>=deadline:raise RuntimeError('overall time budget reached; resume possible')
            if i>0 and not(records[0]['status']=='NUMERICAL_PASS' and records[0].get('metrics',{}).get('eligible') and status.get('historical_hash_match')):
                c.update(status='SKIPPED',reason='baseline did not pass provisional stability gate');save();continue
            if c['exp']=='selected':
                candidates=sorted((x for x in records[1:81] if x['status']=='NUMERICAL_PASS' and x['metrics']['eligible']),key=lambda x:(x['metrics']['tail_mae'],abs(x['metrics']['tail_drift']),x['id']))
                used={x.get('selected_from') for x in records[81:] if x.get('selected_from')};families={x['exp'] for x in records[81:] if x.get('selected_from')}
                winner=next((x for x in candidates if x['id'] not in used and x['exp'] not in families),None)
                if not winner:c.update(status='SKIPPED',reason='no eligible distinct-family candidate');save();continue
                for k in ('exp','variant','strength','seed','scenario'):c[k]=winner[k]
                c['selected_from']=winner['id']
            c.update(status='RUNNING');save();t=time.monotonic();emit(f'[{i+1}/85] {c["id"]} {c["cycles"]} cycles; {c["exp"]}')
            out=log/(c['id']+'.txt')
            if out.exists():out.rename(log/(c['id']+f'.previous-{time.time_ns()}.txt'))
            code=run(['stdbuf','-oL','-eL',str(binary),'soft','2.45',str(c['cycles']),c['scenario'],'chem8',c['exp'],str(c['variant']),str(c['strength']),str(c['seed'])],out,900 if c['cycles']==6000 else 240,env)
            c['seconds']=round(time.monotonic()-t,3);c['returncode']=code
            if code==7:c.update(status='GUARD_STOP',reason='sampled activity/saturation or E/I normalization guard');emit('GUARD_STOP '+c['id']);save();continue
            if code==124:c.update(status='TIMEOUT',reason='per-run or overall timeout');save();raise RuntimeError('timeout; stop series to inspect GPU')
            if code!=0:c.update(status='FAILED',reason=f'GPU exit {code}');save();raise RuntimeError('GPU error; inspect logs')
            try:c['metrics']=analyze(out,c)
            except Exception as e:c.update(status='VALIDATION_FAILED',reason=str(e));save();raise
            c['status']='NUMERICAL_PASS'
            if c['exp'] in ('allprod','allcouple','integrated','receptor08','plastic'):
                group=4 if c['exp']=='plastic' else 2
                control=next((x for x in records[:81] if x['exp']==c['exp'] and x['variant']==c['variant']//group*group and x['seed']==c['seed'] and x['cycles']==c['cycles'] and x['status']=='NUMERICAL_PASS'),None)
                if control and control is not c:
                    m=c['metrics'];b=control['metrics'];m['paired_control']=control['id'];m['paired_activity_delta']=m['activity']-b['activity'];m['paired_state_changed']=m['hashes']!=b['hashes']
                    if m['replay_margin']:m['paired_replay_margin_delta']=statistics.mean(m['replay_margin'])-statistics.mean(b['replay_margin'])
                    if not m['paired_state_changed']:m['eligible']=False
                    if c['exp']=='plastic' and m['paired_replay_margin_delta']<=0:m['eligible']=False
                elif c['cycles']==1200 and c['variant']%group!=0:
                    c['metrics']['eligible']=False
                c['metrics']['control_case']=c['variant']%group==0
            emit(f'  activity {c["metrics"]["activity"]:.8f}; active {c["metrics"]["active"]}; provisional eligibility {c["metrics"]["eligible"]}');save()
            if i==0:
                with zipfile.ZipFile(next((ROOT/'research_original').glob('*chem8*tulokset.zip'))) as z:old=re.findall(r'^STATE HASH: (\d+)',z.read('chem8.txt').decode(),re.M)
                status['historical_hash_match']=old==c['metrics']['hashes'];emit('NC06 BASELINE HASH MATCH: '+str(status['historical_hash_match']));save()
                if not status['historical_hash_match']:raise RuntimeError('baseline differs from historical NC06; inspect before further experiments')
        status['status']='SERIES_COMPLETED' if records[0].get('metrics',{}).get('eligible') and status.get('historical_hash_match') else 'BASELINE_GATE_FAILED';rc=0 if status['status']=='SERIES_COMPLETED' else 1
    except Interrupted as e:
        rc=128+e.signum;status['status']='INTERRUPTED';emit('Interrupted; packing partial results.')
        for x in status['records']:
            if x['status']=='RUNNING':x['status']='INTERRUPTED'
    except Exception as e:
        status['status']='FAILED';status['error']=str(e);emit('FAILED: '+str(e))
        for x in status['records']:
            if x['status']=='RUNNING':x['status']='FAILED'
    finally:
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):signal.signal(sig,signal.SIG_IGN)
        for name in ('ghost_nn_nc08','nc04_selftest','nc05_selftest','nc06_selftest','nc07_selftest','nc08_selftest'):(log/name).unlink(missing_ok=True)
        status['last_session_seconds']=round(time.monotonic()-start,3);status['end']=datetime.datetime.now().astimezone().isoformat();status['exit_code']=rc
        save();emit('FINAL STATUS '+status['status']);summary.close()
        try:print('TULOSPAKETTI: '+str(archive(log,download_dir())),flush=True)
        except Exception as e:print('ZIP FAILED: '+str(e)+'; logs '+str(log),file=sys.stderr);rc=1
    return rc
if __name__=='__main__':sys.exit(main())
