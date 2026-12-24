import csv,json
from collections import defaultdict
s=list(csv.DictReader(open('logs/summary.csv')))
a=defaultdict(list)
for r in csv.DictReader(open('logs/actions.csv')): a[tuple(int(r[k]) for k in ('seed','learning','task','layout'))].append(int(r['action']))
assert len(s)==36
out={}
for mode in (0,1):
 d=[r for r in s if int(r['learning'])==mode and int(r['task'])>=0]
 p=[r for r in s if int(r['learning'])==mode and int(r['task'])==-1]
 z={'tasks':len(d),'wide_ticks':sum(int(r['wide_ticks']) for r in d),'half_ticks':sum(int(r['half_ticks']) for r in d),'neutral_ticks':sum(int(r['wide_ticks']) for r in p)}
 for k in ('success','stop','outcome','ticks','spikes','last_action'):z[k+'_diff']=sum(r['wide_'+k]!=r['half_'+k] for r in d)
 z['action_sequence_diff']=sum(a[tuple(int(r[k]) for k in ('seed','learning','task'))+(0,)]!=a[tuple(int(r[k]) for k in ('seed','learning','task'))+(2,)] for r in d)
 z['packed_action_sequence_diff']=sum(a[tuple(int(r[k]) for k in ('seed','learning','task'))+(0,)]!=a[tuple(int(r[k]) for k in ('seed','learning','task'))+(1,)] for r in d)
 for k in ('max_abs_w','max_abs_e','max_rel_w','max_rel_e','max_chem'):z[k]=max(float(r[k]) for r in d+p)
 for k in ('underflow_w','underflow_e','stagnation_w','stagnation_e','ref_nonzero_half_zero_w','ref_nonzero_half_zero_e','sign_diff_w','sign_diff_e','sat_diff','roundsign_w','roundsign_e','sat_round'): z[k]=sum(int(r[k]) for r in d+p)
 z['neutral_spikes']=[(int(r['wide_spikes']),int(r['half_spikes']))for r in p]
 out[str(mode)]=z
assert out['0']['packed_action_sequence_diff']==out['1']['packed_action_sequence_diff']==0
out['FP16_gate']='FAIL'
out['FP32_packed12_small_comparator']='exact in recorded complete test lanes; no full-scale acceptance'
open('summary.json','w').write(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
