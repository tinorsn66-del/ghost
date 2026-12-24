import re,struct,pathlib as P,hashlib,math
o=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('src/unified_layout.h').read_text()))
N=100;S=9900
lab=P.Path.home()/'Ghost_Micro_Lab'
roots=[lab/f'EN_R1/results/s{s}-{typ}-l0-all/state-100000.bin'for typ in('native','locked')for s in(0,1)]+[P.Path(f'../p1d/logs/r{r}-l1-layout0.bin').resolve()for r in range(4)]
u32=lambda b,i:struct.unpack_from('<I',b,i)[0]
f32=lambda u:struct.unpack('<f',struct.pack('<I',u))[0]
def fnv(b):
 h=14695981039346656037
 for x in b:h=((h^x)*1099511628211)&((1<<64)-1)
 return h
with open('fixtures/SOURCE.sha256','w')as mf,open('fixtures/roots.tsv','w')as rr:
 for r,root in enumerate(roots):
  enpath=root.with_suffix('.en');b=root.read_bytes();en=enpath.read_bytes()
  print(r,root,enpath,sep='\t',file=rr)
  for p in(root,enpath):print(hashlib.sha256(p.read_bytes()).hexdigest(),str(p),sep='  ',file=mf)
  assert b[:8]==b'R15CKPT\x04' and [u32(b,i)for i in[24,28,32,36]]==[4,N,99,30] and len(en)==73424 and struct.unpack_from('<Q',en)[0]==fnv(en[8:])
  # FACIL_OFF and all Ca zero in v4 tail (mode byte then four floats and 100 float lanes).
  assert b[-417]==0 and b[-400:]==bytes(400)
  v=[0]*o['WORDS'];v[o['NET_TICK']:o['NET_TICK']+2]=struct.unpack_from('<II',b,48)
  for i in range(N):
   a=57+i*320;prefix=[u32(b,a+4*j)for j in range(60)]
   assert all(math.isfinite(f32(x)) for x in prefix);tx,ref,fire=struct.unpack_from('<IHB',b,a+240)
   v[o['PRECELL']+i*63:o['PRECELL']+(i+1)*63]=prefix+[tx,ref,fire]
   v[o['TRACE']+i]=u32(b,a+247);v[o['OLD_PLASTIC']+i]=u32(b,a+251);v[o['PREV']+i]=b[a+255]
   for k in range(8):v[o['OLD_DRIVE']+i*8+k]=u32(b,a+256+8*k);v[o['INPUT']+i*8+k]=u32(b,a+260+8*k)
  off=57+N*320;inc=[[]for _ in range(800)]
  for p in range(S):
   w,e,t,br,inh=struct.unpack_from('<IIIBB',b,off+14*p)
   assert math.isfinite(f32(w))and math.isfinite(f32(e))and t<N and br<8 and inh<2
   v[o['W']+p]=w;v[o['E']+p]=e;v[o['ROUTE']+p]=t|(br<<17)|(inh<<20);inc[t*8+br].append(p)
  n=0
  for i,arr in enumerate(inc):
   v[o['OFF']+i]=n
   for p in arr:v[o['IX']+n]=p;n+=1
  v[o['OFF']+800]=n;assert n==9900
  off+=S*14
  for g in range(30):
   a=off+g*324;v[o['OLD_MASK']+g]=u32(b,a)
   for k in range(20):
    for dst,j in [('FIELD',0),('OLD_DELTA',1),('OLD_BASE',2),('OLD_RELEASE',3)]:v[o[dst]+g*20+k]=u32(b,a+4+16*k+j*4)
  v[o['EN_IN']:o['EN_IN']+18354]=struct.unpack('<'+'I'*18354,en[8:])
  for l in(0,1):
   for io in(0,1):
    v[o['LEARNING']]=l;v[o['INPUT_MODE']]=io;v[o['STOP_FLAG']]=0
    P.Path(f'fixtures/r{r}-l{l}-i{io}.bin').write_bytes(struct.pack('<'+'I'*len(v),*v))
  if r==0:
   v[o['STOP_FLAG']]=1;P.Path('fixtures/stop.bin').write_bytes(struct.pack('<'+'I'*len(v),*v))
print('buffer_bytes',4*o['WORDS'])
