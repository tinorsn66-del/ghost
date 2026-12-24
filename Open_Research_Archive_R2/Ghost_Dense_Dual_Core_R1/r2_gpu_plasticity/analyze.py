import re,struct,pathlib as P,csv,json,math
o=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('src/plastic_layout.h').read_text()))
load=lambda p:struct.unpack('<'+'I'*o['WORDS'],P.Path(p).read_bytes())
f=lambda u:struct.unpack('<f',struct.pack('<I',u))[0]
rows=[]
for r in range(8):
 for l in (0,1):
  n=f'r{r}-l{l}';a=load(f'fixtures/{n}-input.bin');b=load(f'fixtures/{n}-cpu.bin');g=load(f'fixtures/{n}-vk.bin');assert b==g
  assert load(f'fixtures/{n}-prep-cpu.bin')==load(f'fixtures/{n}-prep-vk.bin')
  assert all(x==0 for x in b[o['OUT_PREP_INVALID']:o['OUT_PREP_INVALID']+100]+b[o['OUT_LEARN_INVALID']:o['OUT_LEARN_INVALID']+100])
  wb=we=eb=ee=sg=0;mass=[0.,0.];strength=[[0.,0.],[0.,0.]];recruit=0
  for p in range(9900):
   x=a[o['W']+p];y=b[o['OUT_W']+p];u0=a[o['E']+p];v=b[o['OUT_E']+p];fx,fy,fu,fv=map(f,(x,y,u0,v));inh=(a[o['ROUTE']+p]>>20)&1
   assert math.isfinite(fy)and math.isfinite(fv)
   wb+=x!=y;we+=fx!=fy;eb+=u0!=v;ee+=fu!=fv;sg+=fx==fy==0 and x!=y
   delta=abs(fy)-abs(fx);mass[inh]+=abs(fy-fx);strength[inh][0]+=max(delta,0);strength[inh][1]+=max(-delta,0);recruit+=fx==0 and fy!=0
  if not l:assert wb==eb==0
  rows.append(dict(root=r,learning=l,weight_bit_diff=wb,weight_numeric_diff=we,elig_bit_diff=eb,elig_numeric_diff=ee,signed_zero_w=sg,E_L1=mass[0],I_L1=mass[1],E_strengthen=strength[0][0],E_weaken=strength[0][1],I_strengthen=strength[1][0],I_weaken=strength[1][1],recruited=recruit))
with open('learning_mass.csv','w',newline='')as f0:
 w=csv.DictWriter(f0,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
out={'cases':len(rows),'full_buffers_exact':32,'weights_exact':len(rows)*9900,'eligibilities_exact':len(rows)*9900,'nonzero_mass_learning_roots':sum(r['learning'] and r['E_L1']+r['I_L1']>0 for r in rows),'E_L1_learning':sum(r['E_L1']for r in rows),'I_L1_learning':sum(r['I_L1']for r in rows),'signed_zero_w':sum(r['signed_zero_w']for r in rows)}
print(json.dumps(out,indent=2));P.Path('summary.json').write_text(json.dumps(out,indent=2)+'\n')
