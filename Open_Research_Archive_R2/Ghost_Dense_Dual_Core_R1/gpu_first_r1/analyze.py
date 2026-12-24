import re,struct,pathlib as P,csv,json,collections
o=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('src/layout.h').read_text()))
load=lambda p:struct.unpack('<'+'I'*o['WORDS'],P.Path(p).read_bytes())
ranges=[('drive','OUT_DRIVE','D'),('dendrite','OUT_H','D'),('phi','OUT_PHI','D'),('weight','OUT_W','S'),('eligibility','OUT_E','S'),('field','OUT_FIELD','C'),('stress','OUT_STRESS','Q')]
modes={'vk_native':'fixtures/vk-r{}.bin','cl_native':'fixtures/cl-r{}.bin','vk_integer':'division_diag/vk-soft-r{}.bin','cl_integer':'division_diag/cl-soft-r{}.bin'}
tot=collections.defaultdict(collections.Counter)
diffs=collections.Counter()
with open('bit_comparison.csv','w',newline='') as f,open('differing_lanes.csv','w',newline='') as ff:
 w=csv.writer(f);w.writerow(['mode','root','section','lanes','mismatches'])
 z=csv.writer(ff);z.writerow(['mode','root','section','index','cpu_hex','gpu_hex','abs_bits'])
 for mode,path in modes.items():
  for r in range(4):
   a=load(f'fixtures/cpu-r{r}.bin');b=load(path.format(r));assert a[:o['OUT_DRIVE']]==b[:o['OUT_DRIVE']]
   for key,start,size in ranges:
    n=o[size];k=o[start];d=0
    for i in range(n):
     x,y=a[k+i],b[k+i]
     if x!=y:d+=1;diffs[mode,abs(x-y)]+=1;z.writerow([mode,r,key,i,f'{x:08x}',f'{y:08x}',abs(x-y)])
    w.writerow([mode,r,key,n,d]);tot[mode][key]+=d
 for mode,path in [('preserve_vk','division_diag/preserve-vk-r0.bin'),('preserve_cpu_vs_ftz','fixtures/cpu-r0.bin')]:
  a=load('division_diag/preserve-cpu-r0.bin');b=load(path)
  for key,start,size in ranges:
   n=o[size];k=o[start];d=sum(a[k+i]!=b[k+i] for i in range(n));w.writerow([mode,0,key,n,d]);tot[mode][key]+=d
p=struct.unpack('<'+'I'*(32768*3),P.Path('division_diag/pairs-cpu.bin').read_bytes());q=struct.unpack('<'+'I'*(32768*3),P.Path('division_diag/pairs-vk.bin').read_bytes());assert p==q
Q=32768
pair={'total':Q,'mismatches':sum(x!=y for x,y in zip(p[2*Q:],q[2*Q:])), 'zero_result':sum((x&0x7fffffff)==0 for x in p[2*Q:]),'negative_zero':sum(x==0x80000000 for x in p[2*Q:]),'infinity_result':sum((x&0x7fffffff)==0x7f800000 for x in p[2*Q:]),'subnormal_operand_pairs':sum((0<(p[i]&0x7fffffff)<0x800000)or(0<(p[Q+i]&0x7fffffff)<0x800000)for i in range(Q))}
out={'mismatch_by_section':{m:dict(v)for m,v in tot.items()},'bit_distance_counts':{m:{str(d):v for (mm,d),v in diffs.items() if mm==m}for m in modes},'direct_division_pairs':pair}
assert all(v==0 for m in ('vk_integer','cl_integer') for v in tot[m].values())
assert all(P.Path(f'fixtures/vk-r{r}.bin').read_bytes()==P.Path(f'fixtures/cl-r{r}.bin').read_bytes() for r in range(4))
P.Path('summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
