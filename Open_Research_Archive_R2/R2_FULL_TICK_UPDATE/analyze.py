import pathlib as P,struct,csv,re,hashlib,json
o=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('src/unified_layout.h').read_text()))
rows=[]
for r in range(8):
 for l in(0,1):
  for io in(0,1):
   n=f'r{r}-l{l}-i{io}';p=P.Path('outputs')
   a=(p/f'{n}-cpu.bin').read_bytes();b=(p/f'{n}-gpu.bin').read_bytes();c=(p/f'{n}-restore.bin').read_bytes();assert a==b==c
   e=(p/f'{n}-cpu.en').read_bytes();assert e==(p/f'{n}-gpu.en').read_bytes()==(p/f'{n}-restore.en').read_bytes()
   x=struct.unpack('<'+'I'*o['WORDS'],P.Path(f'fixtures/{n}.bin').read_bytes());y=struct.unpack('<'+'I'*o['WORDS'],(p/f'{n}-gpu.buf').read_bytes())
   before=x[o['NET_TICK']]|x[o['NET_TICK']+1]<<32;after=y[o['OUT_TICK']]|y[o['OUT_TICK']+1]<<32;assert after==before+1
   assert y[o['TICK_INVALID']]==0
   rows.append([n,before,after,hashlib.sha256(a).hexdigest(),hashlib.sha256(e).hexdigest(),sum((v&0x7fffffff)!=0 for v in x[o['INPUT']:o['INPUT']+800]),sum(y[o['EN_CELL']+i*63+62]for i in range(100))])
assert P.Path('fixtures/stop.bin').read_bytes()==P.Path('outputs/stop-gpu.buf').read_bytes()
for suffix in ('bin','en'):assert P.Path(f'outputs/stop-cpu.{suffix}').read_bytes()==P.Path(f'outputs/stop-gpu.{suffix}').read_bytes()==P.Path(f'outputs/stop-restore.{suffix}').read_bytes()
with open('full_parity.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow(['case','tick_before','tick_after','canonical_v4_sha256','EN_sha256','stored_input_nonzero','end_fires']);w.writerows(rows)
print('32 full ticks + STOP, all byte exact and restored; actual stored nonzero roots',[(r,rows[4*r][5])for r in range(8)])
