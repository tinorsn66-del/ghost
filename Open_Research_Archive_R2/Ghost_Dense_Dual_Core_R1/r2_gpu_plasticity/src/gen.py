import struct,pathlib as P,re,hashlib,math
N=100;S=9900;L=63
sizes={'LEARNING':1,'PREV':N,'TRACE':N,'PLASTIC':N,'POSTCELL':N*L,'DELTA':600,'MASK':30,'W':S,'E':S,'ROUTE':S,'OUT_PREV':N,'OUT_TRACE':N,'OUT_PLASTIC':N,'OUT_PREP_INVALID':N,'OUT_W':S,'OUT_E':S,'OUT_LEARN_INVALID':N}
o={};pos=0
for k,n in sizes.items():o[k]=pos;pos+=n
with open('src/plastic_layout.h','w')as f:
 for k,v in o.items():print('#define',k,v,file=f)
 for k,v in [('WORDS',pos),('N',N),('L',L),('S',S),('ITEMS',N)]:print('#define',k,v,file=f)
rel=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('../r2_gpu_release_ledger/src/release_layout.h').read_text()))
lab=P.Path.home()/'Ghost_Micro_Lab'
roots=[lab/f'EN_R1/results/s{s}-{typ}-l0-all/state-100000.bin'for typ in ('native','locked')for s in(0,1)]+[P.Path(f'../p1d/logs/r{r}-l1-layout0.bin').resolve()for r in range(4)]
u32=lambda b,i:struct.unpack_from('<I',b,i)[0]
f32=lambda u:struct.unpack('<f',struct.pack('<I',u))[0]
with open('fixtures/SOURCE.sha256','w')as mf:
 for r,root in enumerate(roots):
  b=root.read_bytes();assert b[:8]==b'R15CKPT\x04'
  a=P.Path(f'../r2_gpu_release_ledger/fixtures/r{r}-en-cpu.bin').resolve();z=P.Path(f'../r2_gpu_release_ledger/fixtures/r{r}-en-vk.bin').resolve();assert a.read_bytes()==z.read_bytes()
  q=struct.unpack('<'+'I'*rel['WORDS'],a.read_bytes())
  for p in (root,a,z):print(hashlib.sha256(p.read_bytes()).hexdigest(),str(p),sep='  ',file=mf)
  v=[0]*pos
  for i in range(N):
   off=57+i*320;v[o['PREV']+i]=b[off+246];v[o['TRACE']+i]=u32(b,off+247);v[o['PLASTIC']+i]=u32(b,off+251)
  for dst,src,n in [('POSTCELL','EN_CELL',N*L),('DELTA','DELTA',600),('MASK','MASK',30)]:v[o[dst]:o[dst]+n]=q[rel[src]:rel[src]+n]
  for i in range(N):
   assert all(math.isfinite(f32(x)) for x in v[o['POSTCELL']+i*L:o['POSTCELL']+i*L+60])
  off=57+N*320
  for p in range(S):
   w,e,t,br,inh=struct.unpack_from('<IIIBB',b,off+14*p)
   assert math.isfinite(f32(w)) and math.isfinite(f32(e))and t<N and br<8 and inh<2
   v[o['W']+p]=w;v[o['E']+p]=e;v[o['ROUTE']+p]=t|(br<<17)|(inh<<20)
  for learn in (0,1):
   v[0]=learn;P.Path(f'fixtures/r{r}-l{learn}-input.bin').write_bytes(struct.pack('<'+'I'*pos,*v))
