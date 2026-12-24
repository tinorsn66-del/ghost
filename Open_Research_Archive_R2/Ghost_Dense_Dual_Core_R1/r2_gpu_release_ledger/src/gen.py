import re,struct,pathlib as P,hashlib,math
N=100;L=63;C=600;EN=73416//4
sizes={'PRECELL':N*L,'POSTCELL':N*L,'FIELD':C,'DELTA':C,'MASK':30,'EN_IN':EN,'NATIVE_CELL':N*L,'NATIVE_RELEASE':C,'NATIVE_INVALID':30,'EN_CELL':N*L,'EN_RELEASE':C,'EN_DIFF':C,'EN_FINAL_FIELD':C,'EN_AFTER_RELEASE':EN,'EN_FINAL':EN,'EN_INVALID':1}
o={};pos=0
for k,n in sizes.items():o[k]=pos;pos+=n
with open('src/release_layout.h','w') as f:
 for k,v in o.items():print('#define',k,v,file=f)
 for k,v in [('WORDS',pos),('N',N),('L',L),('C',C),('EN_WORDS',EN),('ITEMS',30)]:print('#define',k,v,file=f)
old=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('../r2_gpu_reference/src/cell_layout.h').read_text()))
load=lambda p:struct.unpack('<'+'I'*old['WORDS'],p.read_bytes())
lab=P.Path.home()/'Ghost_Micro_Lab'
roots=[lab/f'EN_R1/results/s{s}-{typ}-l0-all/state-100000.en' for typ in ('native','locked') for s in (0,1)]+[P.Path(f'../p1d/logs/r{r}-l1-layout0.en').resolve() for r in range(4)]
def fnv(b):
 h=14695981039346656037
 for x in b:h=((h^x)*1099511628211)&((1<<64)-1)
 return h
with open('fixtures/SOURCE.sha256','w')as mf:
 for rid,path in enumerate(roots):
  en=path.read_bytes();assert len(en)==73424 and struct.unpack_from('<Q',en)[0]==fnv(en[8:]);en=struct.unpack('<'+'I'*EN,en[8:])
  assert en[0]==0x454e5231
  cpu=P.Path(f'../r2_gpu_reference/fixtures/r{rid}-cpu.bin').resolve();vk=P.Path(f'../r2_gpu_reference/fixtures/r{rid}-vk.bin').resolve();assert cpu.read_bytes()==vk.read_bytes()
  a=load(cpu);v=[0]*pos
  for dst,src,n in [('PRECELL','CELL',6300),('POSTCELL','OUT_CELL',6300),('FIELD','FIELD',600),('DELTA','OUT_DELTA',600),('MASK','OUT_MASK',30)]:v[o[dst]:o[dst]+n]=a[old[src]:old[src]+n]
  v[o['EN_IN']:o['EN_IN']+EN]=en
  # all prior EN float record lanes finite, all FP64 ledger finite; 16 aggregate arrays+source_mass
  raw=struct.pack('<'+'I'*EN,*en)
  for off in range(16,16+13200,132):assert all(math.isfinite(x)for x in struct.unpack_from('<32f',raw,off))
  for off in range(13216,23616,104):assert all(math.isfinite(x)for x in struct.unpack_from('<25f',raw,off+4))
  for off in range(23616,26496,96):assert all(math.isfinite(x)for x in struct.unpack_from('<24f',raw,off))
  assert all(math.isfinite(x)for x in struct.unpack_from('<320d',raw,26496))
  assert all(math.isfinite(x)for x in struct.unpack_from('<2600d',raw,26496+2720+20800))
  for p in (path,cpu,vk):print(hashlib.sha256(p.read_bytes()).hexdigest(),str(p),sep='  ',file=mf)
  P.Path(f'fixtures/r{rid}-input.bin').write_bytes(struct.pack('<'+'I'*pos,*v));print(rid,len(v)*4,en[1])
