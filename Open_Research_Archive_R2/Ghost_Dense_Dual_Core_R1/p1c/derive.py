#!/usr/bin/env python3
import csv,statistics,json,struct
from collections import defaultdict
from pathlib import Path
r=list(csv.DictReader(open('logs/parity.csv')))
p=list(csv.DictReader(open('logs/perf.csv')))
a=list(csv.DictReader(open('logs/actions.csv')))
assert len(r)==72 and len(p)==72 and all(x['parity']=='1' for x in r)
actions=defaultdict(list)
for x in a:actions[tuple(int(x[k]) for k in ('root','learning','task','layout'))].append(int(x['action']))
assert len(actions)==64*3
for rt,l,task,layout in actions:assert actions[rt,l,task,0]==actions[rt,l,task,layout]
parity_ticks=sum(int(x['ticks']) for x in r)
assert parity_ticks==14380
# v4 checkpoint 24-byte header + 33 metadata bytes + 100x320 bytes cell state.
# Source raw slot bytes 14: weight,eligibility,target,branch,inhibitory.
off=24+33+100*320
raw_matches=[0,0]
for rt in range(4):
 for l in range(2):
  b=Path(f'logs/r{rt}-l{l}-layout0.bin').read_bytes()
  e=Path(f'logs/r{rt}-l{l}-layout0.en').read_bytes()
  assert b[:8]==b'R15CKPT\x04'
  for layout,slot_size in ((1,12),(2,11)):
   name=Path(f'logs/r{rt}-l{l}-layout{layout}')
   assert name.with_suffix('.bin').read_bytes()==b and name.with_suffix('.en').read_bytes()==e
   s=name.with_suffix('.slots').read_bytes()
   assert len(s)==9900*slot_size
   for j in range(9900):
    q=s[j*slot_size:(j+1)*slot_size]
    ref=b[off+j*14:off+(j+1)*14]
    assert q[:8]==ref[:8]
    target,branch,inh=struct.unpack('<IBB',ref[8:])
    bits=int.from_bytes(q[8:],'little')
    if layout==1:assert bits==(target|(branch<<28)|(inh<<31))
    else:assert bits==(target|(branch<<17)|(inh<<20)) and bits>>21==0
    raw_matches[layout-1]+=1
out={'tasks':64,'commits_per_layout':int(len(a)/3),'task_ticks_per_layout':sum(int(x['ticks']) for x in r if x['task']!='-1'),'neutral_ticks_per_layout':sum(int(x['ticks']) for x in r if x['task']=='-1'),'restore_ticks_per_layout':8*64,'physical_slot_matches_p12_p11':raw_matches,'timed_ticks_all_layouts':sum(int(x['ticks']) for x in p),'active_neutral_last256':[(int(x['root']),int(x['learning']),int(x['last256']))for x in r if x['task']=='-1'],'medians_us_tick':{}}
for cohort,roots in [('active',(0,1)),('quiet',(2,3))]:
 for l in (0,1):
  out['medians_us_tick'][f'{cohort}_{l}']=[statistics.median(float(x['ns_tick'])/1000 for x in p if int(x['root']) in roots and int(x['learning'])==l and int(x['layout'])==layout)for layout in range(3)]
print(json.dumps(out,indent=2))
Path('summary.json').write_text(json.dumps(out,indent=2)+'\n')
