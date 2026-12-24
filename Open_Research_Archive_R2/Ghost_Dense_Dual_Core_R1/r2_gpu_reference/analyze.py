import re,struct,pathlib,json,csv
o=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',pathlib.Path('src/cell_layout.h').read_text()))
load=lambda p:struct.unpack('<'+'I'*o['WORDS'],pathlib.Path(p).read_bytes())
ranges=[('cell',6300,'OUT_CELL'),('region_delta',600,'OUT_DELTA'),('region_base',600,'OUT_BASE'),('region_mask',30,'OUT_MASK'),('plastic_mod',100,'OUT_PLASTIC'),('invalid',100,'OUT_INVALID')]
out={}
with open('lane_comparison.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow(['root','lane_group','lanes','mismatches'])
 for r in range(8):
  a=load(f'fixtures/r{r}-cpu.bin');b=load(f'fixtures/r{r}-vk.bin');before=load(f'fixtures/r{r}-drive.bin');assert a[:o['OUT_CELL']]==b[:o['OUT_CELL']]==before[:o['OUT_CELL']]
  for name,n,k in ranges:
   mism=sum(a[o[k]+i]!=b[o[k]+i] for i in range(n));assert mism==0;w.writerow([r,name,n,mism])
  assert all(x==0 for x in b[o['OUT_INVALID']:o['OUT_INVALID']+100])
  out[str(r)]={'input_fires':sum(before[o['CELL']+i*63+62] for i in range(100)),'output_fires':sum(a[o['OUT_CELL']+i*63+62] for i in range(100)),'modified_cell_lanes':sum(before[o['CELL']+i]!=a[o['OUT_CELL']+i] for i in range(6300))}
print(json.dumps(out,indent=2));pathlib.Path('summary.json').write_text(json.dumps(out,indent=2)+'\n')
