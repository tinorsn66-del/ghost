import re,struct,pathlib as P,csv,json,math
o=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('src/release_layout.h').read_text()))
load=lambda p:struct.unpack('<'+'I'*o['WORDS'],P.Path(p).read_bytes())
g=[('native_cell',6300,'NATIVE_CELL'),('native_release',600,'NATIVE_RELEASE'),('native_invalid',30,'NATIVE_INVALID'),('en_cell',6300,'EN_CELL'),('en_release',600,'EN_RELEASE'),('en_diff',600,'EN_DIFF'),('en_decay',600,'EN_FINAL_FIELD'),('en_after_release_state',18354,'EN_AFTER_RELEASE'),('en_final_state',18354,'EN_FINAL'),('en_invalid',1,'EN_INVALID')]
names='GLU GABA ACH GLY ADO DA HT5 END AEA ENK OXT AVP PRL SP DYN NE EPI CORT ORX MEL'.split()
mass=[{'native_accepted':0,'extra_accepted':0,'events':0,'synth':0,'refill':0,'loss':0}for _ in names]
summary={}
with open('lane_comparison.csv','w',newline='')as f,open('channel_release.csv','w',newline='')as cf:
 w=csv.writer(f);w.writerow(['root','lane_group','lanes','mismatches'])
 cw=csv.writer(cf);cw.writerow(['root','channel','name','native_accepted','extra_accepted','events','synth','refill','loss'])
 for r in range(8):
  na=load(f'fixtures/r{r}-native-cpu.bin');nb=load(f'fixtures/r{r}-native-vk.bin');assert na==nb
  a=load(f'fixtures/r{r}-en-cpu.bin');b=load(f'fixtures/r{r}-en-vk.bin');assert a==b
  for key,n,k in g:
   x,y=(na,nb)if key.startswith('native_')else(a,b)
   d=sum(x[o[k]+i]!=y[o[k]+i]for i in range(n));assert d==0;w.writerow([r,key,n,d])
  assert all(x==0 for x in b[o['NATIVE_INVALID']:o['NATIVE_INVALID']+30]) and b[o['EN_INVALID']]==0
  raw=P.Path(f'fixtures/r{r}-en-cpu.bin').read_bytes();a0=o['EN_IN']*4;a1=o['EN_AFTER_RELEASE']*4;a2=o['EN_FINAL']*4
  t=lambda off:struct.unpack_from('<Q',raw,off+8)[0]
  assert t(a0)==t(a1) and t(a2)==t(a0)+1
  for k in range(20):
   l=lambda off,arr:struct.unpack_from('<d',raw,off+26496+(arr*20+k)*8)[0]
   ev=lambda off:struct.unpack_from('<Q',raw,off+26496+2560+k*8)[0]
   vals={'native_accepted':l(a1,6)-l(a0,6),'extra_accepted':l(a1,8)-l(a0,8),'events':ev(a1)-ev(a0),'synth':l(a1,9)-l(a0,9),'refill':l(a1,10)-l(a0,10),'loss':l(a1,11)-l(a0,11)}
   assert all(math.isfinite(x) for x in vals.values())
   for p,v in vals.items():mass[k][p]+=v
   cw.writerow([r,k,names[k],*vals.values()])
  # Verify all after-release/final FP32 module record and FP64 ledger lanes finite.
  for off in (a1,a2):
   for j in range(100):
    assert all(math.isfinite(x) for x in struct.unpack_from('<32f',raw,off+16+j*132))
    assert all(math.isfinite(x) for x in struct.unpack_from('<25f',raw,off+13216+j*104+4))
   for j in range(30):assert all(math.isfinite(x) for x in struct.unpack_from('<24f',raw,off+23616+j*96))
   assert all(math.isfinite(x)for x in struct.unpack_from('<320d',raw,off+26496))
   assert all(math.isfinite(x)for x in struct.unpack_from('<2600d',raw,off+26496+2720+20800))
  summary[str(r)]={'native_cell_modified_words':sum(na[o['POSTCELL']+i]!=na[o['NATIVE_CELL']+i]for i in range(6300)),'en_cell_modified_words':sum(a[o['NATIVE_CELL']+i]!=a[o['EN_CELL']+i]for i in range(6300)),'en_state_modified_words':sum(a[o['EN_IN']+i]!=a[o['EN_AFTER_RELEASE']+i]for i in range(18354))}
out={'roots':summary,'release_totals':dict(zip(names,mass)),'channels_nonzero_accepted':[names[i]for i,v in enumerate(mass)if v['native_accepted']+v['extra_accepted']>0]}
print(json.dumps(out,indent=2));P.Path('summary.json').write_text(json.dumps(out,indent=2)+'\n')
