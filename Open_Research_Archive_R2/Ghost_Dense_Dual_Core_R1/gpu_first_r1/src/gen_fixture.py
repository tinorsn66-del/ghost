import pathlib as P,struct,hashlib,random,re
lab=P.Path.home()/'Ghost_Micro_Lab'
roots=[lab/f'EN_R1/results/s{s}-{typ}-l0-all/state-100000.bin' for typ in ('native','locked') for s in (0,1)]
N=100;S=9900;D=800;C=600;Q=4096
sizes={'FIRE':N,'W':S,'E':S,'ROUTE':S,'TRACE':N,'H':D,'FIELD':C,'REC':N,'PLASTIC':N,'IX':S,'OFF':D+1,'BASE':20,'DECAY':20,'STRESS':Q,'OUT_DRIVE':D,'OUT_H':D,'OUT_PHI':D,'OUT_W':S,'OUT_E':S,'OUT_FIELD':C,'OUT_STRESS':Q}
o={};pos=0
for k,n in sizes.items():o[k]=pos;pos+=n
with open('src/layout.h','w') as f:
 for k,v in o.items():print('#define',k,v,file=f)
 for k,v in [('WORDS',pos),('N',N),('S',S),('D',D),('C',C),('Q',Q),('ITEMS',max(D,S,C,Q))]:print('#define',k,v,file=f)
def bits(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def u32(b,i):return struct.unpack_from('<I',b,i)[0]
csrc=(P.Path('../p1d/src/optimized.c')).read_text()
def constants(name):
 expr=re.search(r'\b'+name+r'\[BN_C\]\s*=\s*\{([^}]+)\}',csrc).group(1).split(',')
 return [bits(float.fromhex(x.strip().rstrip('f')) if '0x' in x else float(x.strip().rstrip('f'))) for x in expr]
base=constants('bn_baseline');decay=constants('decay_factor')
assert len(base)==len(decay)==20
with open('fixtures/SOURCE.sha256','w') as manifest:
 for rid,path in enumerate(roots):
  b=path.read_bytes();assert b[:8]==b'R15CKPT\x04' and [u32(b,i) for i in [24,28,32,36]]==[4,N,99,30]
  print(hashlib.sha256(b).hexdigest(),str(path),sep='  ',file=manifest)
  v=[0]*pos;celloff=57
  for i in range(N):
   a=celloff+i*320;v[o['FIRE']+i]=b[a+246];v[o['TRACE']+i]=u32(b,a+247);v[o['PLASTIC']+i]=u32(b,a+251);v[o['REC']+i]=u32(b,a+80+5*8)
   for k in range(8):v[o['H']+i*8+k]=u32(b,a+24+k*4)
  synoff=celloff+N*320; inc=[[]for _ in range(D)]
  for p in range(S):
   a=synoff+p*14;w,e,t,br,inh=struct.unpack_from('<IIIBB',b,a);assert t!=p//99 and t<N and br<8 and inh<2
   v[o['W']+p]=w;v[o['E']+p]=e;v[o['ROUTE']+p]=t|(br<<17)|(inh<<20);inc[t*8+br].append(p)
  k=0
  for j,ix in enumerate(inc):
   v[o['OFF']+j]=k
   for p in ix:v[o['IX']+k]=p;k+=1
  v[o['OFF']+D]=k;assert k==S
  regoff=synoff+S*14
  for r in range(30):
   for j in range(20):v[o['FIELD']+r*20+j]=u32(b,regoff+r*324+4+j*16)
  v[o['BASE']:o['BASE']+20]=base;v[o['DECAY']:o['DECAY']+20]=decay
  rnd=random.Random(74101+rid)
  stress=[0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,0x00800000,0x80800000]+[bits(rnd.uniform(-12,12)) for _ in range(Q-8)]
  v[o['STRESS']:o['STRESS']+Q]=stress
  P.Path(f'fixtures/r{rid}.bin').write_bytes(struct.pack('<'+'I'*len(v),*v))
  print(rid,path.name,sum(v[o['FIRE']:o['FIRE']+N]),len(v)*4)
