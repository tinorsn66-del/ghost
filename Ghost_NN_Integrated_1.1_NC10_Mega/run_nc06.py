#!/usr/bin/env python3
"""NC06 test orchestration and automatic result archive, Python stdlib only."""
import argparse, csv, datetime, json, os, re, signal, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
SCREEN = ['chem4', 'chem6', 'chem8', 'dual4', 'dual6', 'adaptive']
PROBE = [x+'-probe' for x in SCREEN]
CASES = {'screen': SCREEN, 'probe': PROBE, 'all': ['off','neutral']+SCREEN+PROBE,
         'regression': ['off','neutral']}
CASES.update({x:[x] for x in ['off','neutral']+SCREEN+PROBE})

class Interrupted(Exception):
    def __init__(self, signum): self.signum = signum

def download_dir():
    override = os.environ.get('GHOST_RESULTS_DIR')
    if override: return Path(override).expanduser().resolve()
    home = Path.home()
    # Distrobox normally shares host HOME; use its XDG setting first.
    try:
        val = subprocess.check_output(['xdg-user-dir','DOWNLOAD'], text=True, timeout=3).strip()
        if val and Path(val).is_absolute() and Path(val) != home: return Path(val)
    except (OSError, subprocess.SubprocessError): pass
    cfg = Path(os.environ.get('XDG_CONFIG_HOME', str(home/'.config')))/'user-dirs.dirs'
    try:
        m = re.search(r'^XDG_DOWNLOAD_DIR="([^"\n]+)"',cfg.read_text(),re.M)
        if m:
            val = m[1].replace('${HOME}',str(home)).replace('$HOME',str(home))
            if Path(val).is_absolute() and Path(val) != home: return Path(val)
    except OSError: pass
    for d in (home/'Lataukset',home/'Downloads'):
        if d.is_dir(): return d
    return home/'Lataukset'

def stop_child(p):
    if p.poll() is not None: return
    try: os.killpg(p.pid,signal.SIGTERM)
    except ProcessLookupError: pass
    try: p.wait(timeout=5)
    except subprocess.TimeoutExpired:
        try: os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError: pass
        p.wait()

def archive(logdir,destination):
    destination.mkdir(parents=True,exist_ok=True)
    target=destination/('Ghost_'+logdir.name+'_tulokset.zip')
    fd, tmp=tempfile.mkstemp(prefix='.'+target.name+'.',suffix='.tmp',dir=destination)
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for f in sorted(logdir.rglob('*')):
                if f.is_file(): z.write(f,f.relative_to(logdir))
        with zipfile.ZipFile(tmp) as z:
            if z.testzip() is not None: raise OSError('ZIP CRC check failed')
        os.replace(tmp,target)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return target

def metrics(logdir,records):
    fields=['case','status','cycles_completed','activity','active','max_sampled_sat','tail_mae','tail_rms','tail_drift','final_scale','max_near_high','max_near_low','max_clipped','gsyn_s']
    with (logdir/'results.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for rec in records:
            row={'case':rec['case'],'status':rec['status']}; path=logdir/(rec['case']+'.txt')
            if path.exists():
                s=path.read_text(errors='replace')
                steps=re.findall(r'^STEP: (\d+) ACTIVITY: (\S+).*?RMS_STEP_CHANGE: (\S+).*?ACTIVE: (\d+) SATURATED: (\d+)',s,re.M)
                if steps:
                    import statistics
                    tail=steps[len(steps)//2:]; last=steps[-1]
                    row.update(cycles_completed=last[0],activity=last[1],active=last[3],max_sampled_sat=max(int(x[4]) for x in steps),tail_mae=statistics.mean(abs(float(x[1])-.012) for x in tail),tail_rms=statistics.mean(float(x[2]) for x in tail),tail_drift=float(last[1])-float(tail[0][1]))
                scales=re.findall(r'^NC06 SCALE STEP: \d+ SCALE: (\S+) NEAR_HIGH: (\d+) NEAR_LOW: (\d+)',s,re.M)
                if scales: row.update(final_scale=scales[-1][0],max_near_high=max(int(x[1]) for x in scales),max_near_low=max(int(x[2]) for x in scales))
                clips=re.findall(r'^NC06 AGC STEP: .* CAPPED: (\d+)',s,re.M)
                if clips: row['max_clipped']=max(map(int,clips))
                speed=re.findall(r'GSYNAPSES/s: (\S+)',s)
                if speed: row['gsyn_s']=speed[-1]
            w.writerow(row)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cycles',type=int,nargs='?',default=1200)
    ap.add_argument('gain',type=float,nargs='?',default=2.45)
    ap.add_argument('selection',choices=CASES,nargs='?',default='screen')
    a=ap.parse_args()
    if not 300<=a.cycles<=99900 or a.cycles%300: ap.error('cycles: 300..99900, divisible by 300')
    if abs(a.gain-2.45)>1e-8 or not __import__('math').isfinite(a.gain): ap.error('NC06 calibrated only at gain 2.45')
    logs=ROOT/'logs'; logs.mkdir(exist_ok=True)
    logdir=Path(tempfile.mkdtemp(prefix='NC06-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+a.selection+'-',dir=logs))
    status={'version':'NC06','start':datetime.datetime.now().astimezone().isoformat(),'cycles':a.cycles,'gain':a.gain,'selection':a.selection,'records':[{'case':c,'status':'NOT_RUN'} for c in CASES[a.selection]],'status':'RUNNING'}
    summary=(logdir/'summary.txt').open('w',encoding='utf-8',buffering=1)
    def emit(msg):
        summary.write(msg+'\n');print(msg,flush=True)
    def run(cmd, filename=None, env=None):
        emit('$ '+' '.join(str(x) for x in cmd))
        out=(logdir/filename).open('w',encoding='utf-8',buffering=1) if filename else None
        p=None
        try:
            p=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace',bufsize=1,start_new_session=True)
            for line in p.stdout:
                if out: out.write(line)
                emit(line.rstrip('\n'))
            return p.wait()
        finally:
            if p is not None:
                stop_child(p)
                if p.stdout: p.stdout.close()
            if out: out.close()
    def handle(sig,frame): raise Interrupted(sig)
    for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP): signal.signal(sig,handle)
    rc=1
    try:
        emit('LOGDIR: '+str(logdir));emit('RESULT DIRECTORY: '+str(download_dir()))
        # Compile under unique run directory, keeping old executables untouched.
        for name in ('nc04_selftest','nc05_selftest','nc06_selftest'):
            binary=logdir/name
            if run(['g++','-O2','-std=c++17',name+'.cpp','-o',str(binary)]) or run([str(binary)]): raise RuntimeError(name+' failed')
            binary.unlink()
        binary=logdir/'ghost_nn_nc06'
        if run(['g++','-O3','-std=c++17','-ffp-contract=off','ghost_nn_nc06.cpp','-o',str(binary),'-lOpenCL']): raise RuntimeError('OpenCL build failed')
        env=os.environ.copy(); env.pop('OCL_ICD_FILENAMES',None);env.update(OCL_ICD_VENDORS='/etc/OpenCL/vendors/',RUSTICL_ENABLE='radeonsi')
        for rec in status['records']:
            c=rec['case'];rec['status']='RUNNING';t=time.monotonic()
            emit(f'=== NC06 {c}; {a.cycles} cycles; gain={a.gain} ===')
            scenario='probe' if c.endswith('-probe') else 'free'; kind=c.removesuffix('-probe')
            result=run(['stdbuf','-oL','-eL',str(binary),'soft',str(a.gain),str(a.cycles),scenario,kind],c+'.txt',env)
            rec['returncode']=result;rec['seconds']=round(time.monotonic()-t,3)
            if result:
                rec['status']='GUARD_STOP' if result==7 else 'FAILED';emit(f'{rec["status"]}: {c} (exit {result})')
                # Guard is a measured outcome, not a reason to run more aggressive variants automatically.
                raise RuntimeError('GPU run stopped: '+c)
            if run([sys.executable,'validate_nc06.py',str(logdir),str(a.cycles),c]): rec['status']='VALIDATION_FAILED';raise RuntimeError('validation failed: '+c)
            rec['status']='NUMERICAL_PASS'
        binary.unlink()
        if run([sys.executable,'validate_nc06.py',str(logdir),str(a.cycles),'summary'],'validation_summary.txt'): raise RuntimeError('summary validation failed')
        status['status']='NUMERICAL_PASS';rc=0
    except Interrupted as e:
        status['status']='INTERRUPTED';rc=128+e.signum
        for rec in status['records']:
            if rec['status']=='RUNNING':rec['status']='INTERRUPTED'
        emit('Test interrupted; packaging partial results.')
    except Exception as e:
        status['status']='FAILED';status['error']=str(e)
        for rec in status['records']:
            if rec['status']=='RUNNING':rec['status']='FAILED'
        emit('NC06 FAILED: '+str(e))
    finally:
        # A second Ctrl-C should not interrupt ZIP finalization.
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP): signal.signal(sig,signal.SIG_IGN)
        status['end']=datetime.datetime.now().astimezone().isoformat()
        status['exit_code']=rc
        try:
            for name in ('nc04_selftest','nc05_selftest','nc06_selftest','ghost_nn_nc06'):
                f=logdir/name
                if f.exists(): f.unlink()
            (logdir/'status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n')
            metrics(logdir,status['records'])
        except Exception as e:
            emit('Result summary error: '+str(e));rc=1
        emit('FINAL STATUS: '+status['status']);summary.close()
        try:
            target=archive(logdir,download_dir());print('TULOSPAKETTI: '+str(target),flush=True)
        except Exception as e:
            print('ZIP FAILED: '+str(e)+'; original logs: '+str(logdir),file=sys.stderr,flush=True);rc=1
    return rc

if __name__=='__main__': sys.exit(main())
