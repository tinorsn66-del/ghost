import csv,struct,pathlib as P,math,re
o=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('src/cell_layout.h').read_text()))
rows=list(csv.DictReader(open('fixtures/SELECTION.csv')))
u32=lambda b,i:struct.unpack_from('<I',b,i)[0]
f32=lambda u:struct.unpack('<f',struct.pack('<I',u))[0]
for row in rows:
 rid=int(row['id']);b=P.Path(row['pre_bin']).read_bytes()
 assert b[:8]==b'R15CKPT\x04' and [u32(b,i)for i in[24,28,32,36]]==[4,100,99,30] and struct.unpack_from('<Q',b,48)[0]==int(row['tick']) and b[56]==int(row['learning'])
 v=[0]*o['WORDS']
 for i in range(100):
  a=57+i*320;prefix=[u32(b,a+4*j)for j in range(60)]
  assert all(math.isfinite(f32(x))for x in prefix);tx,ref,fire=struct.unpack_from('<IHB',b,a+240)
  v[o['CELL']+i*63:o['CELL']+(i+1)*63]=prefix+[tx,ref,fire]
 off=57+100*320;raw=b[off:off+9900*14];P.Path(f'cell/r{rid}.syn').write_bytes(raw)
 for p in range(9900):
  w,e,t,br,inh=struct.unpack_from('<ffIBB',raw,p*14);assert math.isfinite(w)and math.isfinite(e)and t<100 and br<8 and inh<2
 regoff=off+9900*14
 for r in range(30):
  for j in range(20):
   val=u32(b,regoff+r*324+4+j*16);assert math.isfinite(f32(val));v[o['FIELD']+r*20+j]=val
 P.Path(f'cell/r{rid}-input.bin').write_bytes(struct.pack('<'+'I'*len(v),*v))
