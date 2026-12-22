#!/usr/bin/env python3
"""Four isolated matched-seed learning diagnostics. No Mega suite."""
import argparse,csv,datetime,fcntl,json,math,os,re,signal,statistics,subprocess,sys,tempfile,time
from pathlib import Path
from run_nc06 import archive,download_dir,stop_child,Interrupted
from run_nc08 import analyze,atomic_json
ROOT=Path(__file__).resolve().parent
PLAN=[dict(id=f'{seed}-{name}',exp='plastic',variant=variant,strength=.02,seed=seed,scenario='probe',cycles=1200,status='NOT_RUN') for seed in (250,251) for name,variant in [('control',0),('training',3)]]
LABELS=[0,1,1,0,0,1]
def metrics(path,case):
    m=analyze(path,case)
    s=path.read_text();rows=re.findall(r'^NC09 REPLAY: (\d+) LABEL: (\d+) MARGIN: (\S+) DA: (\S+) DB: (\S+)',s,re.M)
    if len(rows)!=6 or [int(x[0]) for x in rows]!=list(range(6)) or [int(x[1]) for x in rows]!=LABELS:raise ValueError('replay coverage')
    margins=[]
    for i,label,margin,da,db in rows:
        margin,da,db=map(float,(margin,da,db));want=(db-da if int(label)==0 else da-db)/(da+db+1e-20)
        if not all(map(math.isfinite,(margin,da,db))) or min(da,db)<0 or abs(margin-want)>1e-5:raise ValueError('replay metric inconsistent')
        margins.append(margin)
    if 'NC09 INPUT WIDTH: 8192 DOWNSTREAM: 1983616' not in s:raise ValueError('input size mismatch')
    m.update(nc09_margins=margins,nc09_accuracy=sum(x>0 for x in margins)/6,nc09_mean_margin=statistics.mean(margins));return m

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--plan',action='store_true');args=p.parse_args()
    if args.plan:
        for c in PLAN:print(c)
        print('4 x 1200 cycles; 4 min per GPU run; 3 min for build/selftests; 19 min budget plus ZIP/cleanup.');return 0
    logs=ROOT/'logs';logs.mkdir(exist_ok=True)
    lock=(logs/'nc09.lock').open('a')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:p.error('NC09 is already running')
    log=Path(tempfile.mkdtemp(prefix='NC09-Learning-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-',dir=logs));records=[dict(c) for c in PLAN]
    status=dict(version='NC09-Learning',records=records,started=datetime.datetime.now().astimezone().isoformat(),status='RUNNING');t0=time.monotonic();deadline=t0+19*60
    def save():
        atomic_json(log/'status.json',status)
        cols=['id','seed','variant','strength','cycles','status','seconds','activity','active','gsyn_s','sample_weight_changes','plastic_sample_updates','nc09_accuracy','nc09_mean_margin','nc09_margins','paired_accuracy_delta','paired_margin_delta','paired_state_changed']
        with (log/'results.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader()
            for c in records:w.writerow({**c,**c.get('metrics',{})})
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
    binary=log/'ghost_nn_nc09';rc=1
    try:
        save();print('LOGDIR',log,flush=True);build_end=time.monotonic()+180
        for name in ('nc08_selftest','nc09_selftest'):
            b=log/name;run(['g++','-O2','-std=c++17',name+'.cpp','-o',str(b)],name+'-build.txt',build_end-time.monotonic());run([str(b)],name+'.txt',build_end-time.monotonic());b.unlink()
        run(['g++','-O3','-std=c++17','-ffp-contract=off','ghost_nn_nc09.cpp','-o',str(binary),'-lOpenCL'],'gpu-build.txt',build_end-time.monotonic())
        env=os.environ.copy();env.pop('OCL_ICD_FILENAMES',None);env.update(OCL_ICD_VENDORS='/etc/OpenCL/vendors/',RUSTICL_ENABLE='radeonsi')
        for i,c in enumerate(records):
            c['status']='RUNNING';save();t=time.monotonic();print(f'[{i+1}/4] {c["id"]}',flush=True)
            name=c['id']+'.txt';run(['stdbuf','-oL','-eL',str(binary),'soft','2.45','1200','probe','chem8','plastic',str(c['variant']),str(c['strength']),str(c['seed'])],name,240,env)
            c['metrics']=metrics(log/name,c);c['seconds']=round(time.monotonic()-t,3);c['status']='NUMERICAL_PASS'
            m=c['metrics']
            if c['variant']:
                b=records[i-1]['metrics'];m.update(paired_accuracy_delta=m['nc09_accuracy']-b['nc09_accuracy'],paired_margin_delta=m['nc09_mean_margin']-b['nc09_mean_margin'],paired_state_changed=m['hashes']!=b['hashes'])
            print('  accuracy',m['nc09_accuracy'],'mean margin',m['nc09_mean_margin'],'activity',m['activity'],flush=True);save()
        status['status']='SERIES_COMPLETED';rc=0
    except Interrupted as e:status['status']='INTERRUPTED';rc=128+e.signum
    except Exception as e:status.update(status='FAILED',error=str(e));print('FAILED',e,flush=True)
    finally:
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):signal.signal(sig,signal.SIG_IGN)
        for c in records:
            if c['status']=='RUNNING':c['status']=status['status']
        for name in ('ghost_nn_nc09','nc08_selftest','nc09_selftest'):(log/name).unlink(missing_ok=True)
        status.update(seconds=round(time.monotonic()-t0,3),end=datetime.datetime.now().astimezone().isoformat(),exit_code=rc);save()
        try:print('TULOSPAKETTI:',archive(log,download_dir()),flush=True)
        except Exception as e:print('ZIP FAILED:',e,'logs:',log,file=sys.stderr);rc=1
    return rc
if __name__=='__main__':sys.exit(main())
