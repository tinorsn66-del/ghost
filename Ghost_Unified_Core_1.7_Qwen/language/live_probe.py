"""Read-only Recovery 5.1 telemetry probe; no semantic inference from chemistry."""
import argparse,json,time,math
from pathlib import Path
CHANNELS=set('GLU GABA ACh GLY ADO DA 5HT END AEA ENK OXT AVP PRL SP DYN NE EPI CORT ORX MEL'.split())
def validate(s,now):
    if set(s['chemistry'])!=CHANNELS:raise ValueError('chemistry channels')
    for v in [s[k] for k in ('activity','input_activity','other_activity')]+list(s['chemistry'].values()):
        if type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1:raise ValueError('invalid activity')
    for k,lim in [('cycle',2**64-1),('ack',2**64-1),('active',2000000),('saturated',2000000),('group',2000000//8192-1)]:
        if type(s[k]) is not int or not 0<=s[k]<=lim:raise ValueError('invalid count')
    if s['saturated'] or not 0<=now-s['wall_time']<=15:raise ValueError('saturation or stale snapshot')
    return s

def main():
    p=argparse.ArgumentParser();p.add_argument('--state',type=Path,required=True);p.add_argument('--samples',type=int,default=5);p.add_argument('--out',type=Path,required=True);a=p.parse_args();last=-1;count=0
    if not 2<=a.samples<=1000:p.error('samples 2..1000')
    if not a.state.is_file():p.error('live_state.json missing; no live connection verified')
    with a.out.open('x') as f:
        deadline=time.monotonic()+max(30,a.samples*15)
        while count<a.samples and time.monotonic()<deadline:
            if (Path.home()/'.config/ghost-ai/STOP').exists():raise RuntimeError('external STOP')
            s=validate(json.loads(a.state.read_text()),time.time());c=s['cycle']
            if c<last:raise ValueError('cycle reset')
            if c>last:
                r={'source':'recovery51_telemetry_file','snapshot':s,'semantic_label':None,'publication':False};line=json.dumps(r);f.write(line+'\n');f.flush();print(line,flush=True);count+=1;last=c
            time.sleep(.5)
    if count!=a.samples:raise RuntimeError('insufficient changing snapshots')
    print('PASS: fresh advancing telemetry; GPU provenance not independently verified; no L1 writes')
if __name__=='__main__':main()
