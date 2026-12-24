import csv,statistics,json,pathlib as P
out={}
for r in(0,2):
 for l in(0,1):
  p=f'r{r}-l{l}';rows=list(csv.DictReader(open(f'checkpoints/{p}-ticks.csv')));assert len(rows)==1000
  assert all(q['exact']=='1' and q['cpu_FNV']==q['gpu_FNV'] for q in rows)
  assert all(int(rows[i]['clock'])==int(rows[i-1]['clock'])+1 for i in range(1,len(rows)))
  for k in (100,500,1000):
   for suf in ('bin','en'):assert P.Path(f'checkpoints/{p}-t{k}-cpu.{suf}').read_bytes()==P.Path(f'checkpoints/{p}-t{k}-gpu.{suf}').read_bytes()
  out[p]={'ticks':1000,'spikes':sum(int(q['spikes'])for q in rows),'last256':sum(int(q['spikes'])for q in rows[-256:]),'cpu_mean_us':statistics.mean(int(q['cpu_ns'])for q in rows)/1000,'gpu_mean_us':statistics.mean(int(q['gpu_ns'])for q in rows)/1000,'comparator_mean_us':statistics.mean(int(q['compare_ns'])for q in rows)/1000}
a={x['ordinal']:x for x in csv.DictReader(open('checkpoints/r0-l1-ticks.csv'))}
b=list(csv.DictReader(open('checkpoints/restore-r0-l1-ticks.csv')));assert len(b)==64 and all(x['exact']=='1'and x['cpu_FNV']==a[x['ordinal']]['cpu_FNV']and x['gpu_FNV']==a[x['ordinal']]['gpu_FNV']and x['EN_FNV']==a[x['ordinal']]['EN_FNV']for x in b)
out['restored_exact_64']=True
P.Path('summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
