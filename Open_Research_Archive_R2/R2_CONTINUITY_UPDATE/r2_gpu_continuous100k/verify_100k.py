#!/usr/bin/env python3
"""Independent offline check of the preregistered continuation; never runs a model."""
import csv,statistics,json,pathlib as P,hashlib,subprocess,re
root=P.Path(__file__).resolve().parent
prior=root.parent/'r2_gpu_continuous1000'
def table(p): 
    with p.open(newline='') as f:return list(csv.DictReader(f))
a=table(prior/'checkpoints/r0-l1-ticks.csv')
b=table(root/'checkpoints/r0-l1-long-ticks.csv')
rr=table(root/'checkpoints/r0-l1-long-resources.csv')
log=(root/'logs/r0-l1-long-run.log').read_text()
assert len(a)==1000 and len(b)==99000
rows=a+b
assert all(int(x['ordinal'])==i and int(x['clock'])==int(a[0]['clock'])+i-1 and x['exact']=='1' and x['cpu_FNV']==x['gpu_FNV'] for i,x in enumerate(rows,1))
assert [int(x['ordinal_before']) for x in rr]==list(range(1000,100000,100))
assert all(x['pass']=='1' and int(x['streak'])<2 and int(x['available_kib'])>=1212416 and int(x['swap_free_kib'])*2>=int(x['swap_total_kib']) and max(int(x['gpu_mC']),int(x['cpu_mC']))<=85000 and int(x['disk_free_B'])>=1073741824 for x in rr)
assert 'COMPLETE count=99000 ' in log and 'VK_COMPLETE' in log and 'FIRST_MISMATCH' not in log and 'RESOURCE_STOP' not in log and 'STOP_FILE' not in log
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cp=[]
for i in range(10000,100001,10000):
    paths={s:root/f'checkpoints/r0-l1-long-t{i}-{s}' for s in ('cpu.bin','gpu.bin','cpu.en','gpu.en','gpu.buf')}
    for s in ('bin','en'):assert paths[f'cpu.{s}'].read_bytes()==paths[f'gpu.{s}'].read_bytes()
    assert paths['gpu.buf'].stat().st_size==599928
    cp.append({'ordinal':i,'canonical_sha256':sha(paths['gpu.bin']),'EN_sha256':sha(paths['gpu.en']),'raw_gpu_sha256':sha(paths['gpu.buf'])})
def stats(rs):
    return {'ticks':len(rs),'spikes':sum(int(x['spikes'])for x in rs),'last256_spikes':sum(int(x['spikes'])for x in rs[-256:]), **{n+'_mean_us':statistics.mean(int(x[n+'_ns'])for x in rs)/1000 for n in ('gpu','cpu','compare')}}
d={'native_gpu_full_exact':True,'previous_prefix':stats(a),'continued':stats(b),'total':stats(rows),'resource_samples':len(rr),'min_available_kib':min(int(x['available_kib'])for x in rr),'min_swap_free_percent':min(100*int(x['swap_free_kib'])/int(x['swap_total_kib'])for x in rr),'max_gpu_mC':max(int(x['gpu_mC'])for x in rr),'max_cpu_mC':max(int(x['cpu_mC'])for x in rr),'swapout_delta_sum':sum(int(x['delta_pswpout'])for x in rr),'min_disk_free_B':min(int(x['disk_free_B'])for x in rr),'maxrss_kib':int(re.search(r'maxrss_kib=(\d+)',log)[1]),'checkpoint_pairs':cp,'first_clock':int(rows[0]['clock']),'last_clock':int(rows[-1]['clock']),'start_state_confirmed_against_prior':True}
for file in ('protocol.sha256','IMPLEMENTATION_PRE.sha256','PRIOR_SHADERS.sha256','START_CHECKPOINT.sha256'):
    subprocess.run(['sha256sum','-c',file],cwd=root,check=True)
(root/'summary_100k.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2))
