import re,struct,pathlib as P,hashlib,math
N=100;L=63;D=800;C=600
sizes={'CELL':N*L,'DRIVE':D,'FIELD':C,'OUT_CELL':N*L,'OUT_DELTA':C,'OUT_BASE':C,'OUT_MASK':30,'OUT_PLASTIC':N,'OUT_INVALID':N}
o={};pos=0
for k,n in sizes.items():o[k]=pos;pos+=n
with open('src/cell_layout.h','w') as f:
 for k,v in o.items():print('#define',k,v,file=f)
 for k,v in [('WORDS',pos),('N',N),('L',L),('D',D),('C',C),('ITEMS',N)]:print('#define',k,v,file=f)
lab=P.Path.home()/'Ghost_Micro_Lab'
roots=[lab/f'EN_R1/results/s{s}-{typ}-l0-all/state-100000.bin' for typ in ('native','locked') for s in (0,1)]+[P.Path(f'../p1d/logs/r{r}-l1-layout0.bin').resolve() for r in range(4)]
u32=lambda b,i:struct.unpack_from('<I',b,i)[0]
f32=lambda u:struct.unpack('<f',struct.pack('<I',u))[0]
# CPU fixture generator does not calculate drive in Python: save synaptic lanes separately
# and native C reference gathers exactly using FTZ/DAZ.
with open('fixtures/SOURCE.sha256','w')as mf:
 for rid,path in enumerate(roots):
  b=path.read_bytes();assert b[:8]==b'R15CKPT\x04' and [u32(b,i) for i in [24,28,32,36]]==[4,N,99,30]
  print(hashlib.sha256(b).hexdigest(),str(path),sep='  ',file=mf)
  v=[0]*pos
  for i in range(N):
   a=57+i*320;prefix=[u32(b,a+4*j) for j in range(60)]
   assert all(math.isfinite(f32(x)) for x in prefix)
   tx,ref,fire=struct.unpack_from('<IHB',b,a+240);assert tx<1<<20 and fire<2
   v[o['CELL']+i*L:o['CELL']+(i+1)*L]=prefix+[tx,ref,fire]
  synoff=57+N*320;raw=b[synoff:synoff+9900*14];P.Path(f'fixtures/r{rid}.syn').write_bytes(raw)
  for p in range(9900):
   w,e,t,br,inh=struct.unpack_from('<ffIBB',raw,p*14);assert math.isfinite(w)and math.isfinite(e) and t<N and br<8 and inh<2
  regoff=synoff+9900*14
  for r in range(30):
   for j in range(20):
    val=u32(b,regoff+r*324+4+j*16);assert math.isfinite(f32(val));v[o['FIELD']+r*20+j]=val
  P.Path(f'fixtures/r{rid}-input.bin').write_bytes(struct.pack('<'+'I'*pos,*v));print(rid,path.name,len(v)*4,sum(v[o['CELL']+i*L+62] for i in range(N)))
