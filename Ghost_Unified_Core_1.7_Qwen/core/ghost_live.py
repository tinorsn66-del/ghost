#!/usr/bin/env python3
"""Local integration preview. L1 owns memory; OpenCL worker is a subordinate sensor/compute component."""
import json, math, os, sqlite3, subprocess, threading, time
from pathlib import Path
from contextlib import closing
from red_runtime import Runtime
from migrate_memory import migrate

ROOT=Path(__file__).resolve().parent
DB=ROOT/'runs/live/ghost_test.db'
CHANNELS=set('GLU GABA ACh GLY ADO DA 5HT END AEA ENK OXT AVP PRL SP DYN NE EPI CORT ORX MEL'.split())

def validate_snapshot(s):
    if not isinstance(s,dict) or set(s.get('chemistry',{}))!=CHANNELS: raise ValueError('invalid chemistry')
    for key in ('activity','input_activity','other_activity'):
        v=s[key]
        if type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1: raise ValueError('invalid activity')
    for v in s['chemistry'].values():
        if type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1: raise ValueError('invalid concentration')
    for key,limit in [('cycle',2**64-1),('ack',2**64-1),('active',2000000),('saturated',2000000),('group',2000000//8192-1)]:
        if type(s[key]) is not int or not 0<=s[key]<=limit: raise ValueError('invalid count')
    if s['saturated']: raise RuntimeError('GPU sampled saturation; stopped')
    return s

class NeuralWorker:
    def __init__(self,command,state_path):
        self.cv=threading.Condition(); self.latest=None; self.ack=None; self.seq=0; self.error=None
        self.state_path=Path(state_path);self.state_path.parent.mkdir(parents=True,exist_ok=True)
        self.state_path.unlink(missing_ok=True)
        env=os.environ.copy();env.pop('OCL_ICD_FILENAMES',None);env.update(OCL_ICD_VENDORS='/etc/OpenCL/vendors/',RUSTICL_ENABLE='radeonsi')
        self.p=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1,env=env,start_new_session=True,cwd=ROOT)
        self.thread=threading.Thread(target=self._read,daemon=True);self.thread.start()
        try:self._wait(lambda:self.latest,120)
        except BaseException:self.close();raise
    def _read(self):
        try:
            for line in self.p.stdout:
                if not line.startswith('LIVE '):
                    with self.state_path.with_name('gpu_diagnostics.log').open('a',encoding='utf-8') as log:log.write(line)
                    continue
                snap=validate_snapshot(json.loads(line[5:]));snap['wall_time']=time.time()
                with self.cv:
                    if self.latest and snap['cycle']<self.latest['cycle']: raise ValueError('nonmonotonic worker cycle')
                    self.latest=snap
                    if snap['ack']:self.ack=snap
                    self.cv.notify_all()
                tmp=self.state_path.with_suffix('.tmp');tmp.write_text(json.dumps(snap,ensure_ascii=False),encoding='utf-8');tmp.replace(self.state_path)
        except Exception as e:
            with self.cv:self.error=e;self.cv.notify_all()
        finally:
            with self.cv:
                if self.error is None:self.error=RuntimeError('GPU worker ended')
                self.cv.notify_all()
    def _wait(self,fn,timeout):
        with self.cv:
            until=time.monotonic()+timeout
            while True:
                if self.error:raise RuntimeError('GPU worker unavailable') from self.error
                result=fn()
                if result:return result
                remaining=until-time.monotonic()
                if remaining<=0:raise TimeoutError('GPU response timeout')
                self.cv.wait(remaining)
    def snapshot(self):
        snap=self._wait(lambda:self.latest,10)
        if time.time()-snap['wall_time']>15:raise RuntimeError('stale GPU measurement')
        return snap
    def pulse(self,group):
        if type(group) is not int or not 0<=group<2000000//8192:raise ValueError('invalid group')
        before=self.snapshot();self.seq+=1
        self.p.stdin.write(f'P {self.seq} {group} 0.025 8\n');self.p.stdin.flush()
        after=self._wait(lambda:self.ack if self.ack and self.ack['ack']==self.seq else None,20)
        return before,after
    def close(self):
        try:
            if self.p.poll() is None:
                try:self.p.stdin.write('STOP\n');self.p.stdin.flush()
                except (OSError,ValueError):pass
                self.p.stdin.close()
                try:self.p.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    self.p.terminate()
                    try:self.p.wait(timeout=4)
                    except subprocess.TimeoutExpired:self.p.kill();self.p.wait(timeout=4)
        finally:
            self.thread.join(timeout=3)
            if not self.p.stdin.closed:self.p.stdin.close()
            if not self.thread.is_alive():self.p.stdout.close()
    def __enter__(self):return self
    def __exit__(self,*_):self.close()

def identity(path):
    if not path.is_file():raise FileNotFoundError(path)
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        if db.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise ValueError('database integrity')
        row=db.execute("SELECT value FROM l2_meta WHERE key='identity'").fetchone()
        if not row or not row[0]:raise ValueError('no existing Ghost identity')
        return row[0]

def prepare_memory(source,destination=DB):
    if destination.exists():
        existing=identity(destination)
        if source and identity(source)!=existing:raise ValueError('different UUID; existing Live database not overwritten')
        return existing
    if source is None:raise ValueError('No Live memory yet: specify --source existing ghost_test.db')
    return migrate(source,destination)

