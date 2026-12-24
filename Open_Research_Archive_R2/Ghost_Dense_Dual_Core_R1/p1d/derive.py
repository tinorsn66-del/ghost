#!/usr/bin/env python3
import csv,statistics,json,struct
from collections import defaultdict,Counter
from pathlib import Path
r=list(csv.DictReader(open('logs/parity.csv')))
p=list(csv.DictReader(open('logs/perf.csv')))
a=list(csv.DictReader(open('logs/actions.csv')))
assert len(r)==72 and len(p)==120 and all(x['parity']=='1' for x in r)
actions=defaultdict(list)
for x in a:actions[tuple(int(x[k]) for k in ('root','learning','task','layout'))].append(int(x['action']))
assert len(actions)==64*5
for rt,l,task,layout in actions:assert actions[rt,l,task,0]==actions[rt,l,task,layout]
parity_ticks=sum(int(x['ticks']) for x in r);assert parity_ticks==14380
off=24+33+100*320; S=9900; N=100; F=99
raw_matches=[0]*4
row_width=Counter();row_flag=Counter()
payloads={int(x['layout']):int(x['slot_payload_B']) for x in p}
def getbits(buf,pos,n):
    i=pos//8
    return (int.from_bytes(buf[i:i+4],'little')>>(pos%8))&((1<<n)-1)
for rt in range(4):
 for l in range(2):
  b=Path(f'logs/r{rt}-l{l}-layout0.bin').read_bytes()
  e=Path(f'logs/r{rt}-l{l}-layout0.en').read_bytes()
  assert b[:8]==b'R15CKPT\x04'
  for layout in range(1,5):
   name=Path(f'logs/r{rt}-l{l}-layout{layout}')
   assert name.with_suffix('.bin').read_bytes()==b and name.with_suffix('.en').read_bytes()==e
   s=name.with_suffix('.slots').read_bytes()
   assert len(s)==payloads[layout]
   if layout>=3:
    ws=s[:4*S];es=s[4*S:8*S]
    if layout==3:
     routes=s[8*S:];assert len(routes)==(S*21+7)//8+3
     nbits=S*21
    else:
     rows=s[-16*N:];routes=s[8*S:-16*N];meta=[];nbits=0
     for i in range(N):
      bo,base,w,flag,res=struct.unpack_from('<QIBB2s',rows,16*i)
      assert bo==nbits and res==b'\0\0'
      rref=[struct.unpack('<IBB',b[off+14*(i*F+q)+8:off+14*(i*F+q+1)]) for q in range(F)]
      targets=[x[0] for x in rref];flags={x[2] for x in rref}
      assert base==min(targets) and w==(max(targets)-base).bit_length() and flag==(next(iter(flags)) if len(flags)==1 else 2)
      row_width[w]+=1;row_flag[flag]+=1
      meta.append((bo,base,w,flag));nbits+=F*(w+3+(flag==2))
     assert len(routes)==(nbits+7)//8+3
    if nbits%8:assert routes[nbits//8]>>(nbits%8)==0
    assert routes[(nbits+7)//8:]==b'\0\0\0'
   for j in range(S):
    ref=b[off+j*14:off+(j+1)*14]
    target,branch,inh=struct.unpack('<IBB',ref[8:])
    if layout in (1,2):
     slot_size=12 if layout==1 else 11;q=s[j*slot_size:(j+1)*slot_size]
     assert q[:8]==ref[:8]
     bits=int.from_bytes(q[8:],'little')
     assert bits==(target|(branch<<(28 if layout==1 else 17))|(inh<<(31 if layout==1 else 20)))
    else:
     assert ws[4*j:4*j+4]==ref[:4] and es[4*j:4*j+4]==ref[4:8]
     if layout==3:assert getbits(routes,j*21,21)==target|(branch<<17)|(inh<<20)
     else:
      bo,base,w,flag=meta[j//F];nb=w+3+(flag==2)
      val=getbits(routes,bo+(j%F)*nb,nb)
      assert base+(val&((1<<w)-1))==target and (val>>w)&7==branch and (val>>(w+3) if flag==2 else flag)==inh
    raw_matches[layout-1]+=1
out={'tasks':64,'commits_per_layout':int(len(a)/5),'task_ticks_per_layout':10284,'neutral_ticks_per_layout':4096,'restore_ticks_per_layout':8*64,'physical_slot_matches_p12_p11_soa21_soarow':raw_matches,'timed_ticks_all_layouts':sum(int(x['ticks']) for x in p),'slot_payload_B':payloads,'row_width_counts':dict(row_width),'row_flag_counts':dict(row_flag),'medians_us_tick':{}}
for cohort,roots in [('active',(0,1)),('quiet',(2,3))]:
 for l in (0,1):
  out['medians_us_tick'][f'{cohort}_{l}']=[statistics.median(float(x['ns_tick'])/1000 for x in p if int(x['root']) in roots and int(x['learning'])==l and int(x['layout'])==layout)for layout in range(5)]
print(json.dumps(out,indent=2));Path('summary.json').write_text(json.dumps(out,indent=2)+'\n')
