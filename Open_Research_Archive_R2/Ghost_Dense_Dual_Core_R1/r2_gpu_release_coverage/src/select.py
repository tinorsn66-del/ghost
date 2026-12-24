import csv,pathlib as P,hashlib
a=P.Path.home()/'Ghost_Micro_Lab/EN_R1/causal_network'
rows=list(csv.DictReader(open(a/'registry.csv')));sel=[]
for c in [7,8,9,10,11,13,14,18]:
 for l in [0,1]:
  avail=sorted((r for r in rows if int(r['channel'])==c and int(r['learning'])==l and r['found']=='1' and float(r['accepted'])>0 and (a/'logs'/r['case']/'pre.bin').is_file() and (a/'logs'/r['case']/'pre.en').is_file()),key=lambda r:(int(r['seedidx']),r['start_state'],r['case']))
  if not avail:print('MISSING',c,l);continue
  r=avail[0];root=a/'logs'/r['case']
  sham=next(q for q in csv.DictReader(open(root/'causal.csv'))if q['mode']=='0')
  assert int(sham['channel'])==c and int(sham['source'])==int(r['source']) and int(sham['tick'])==int(r['tick'])
  sel.append({'id':len(sel),**{k:r[k]for k in ('case','seedidx','start_state','learning','channel','tick','source','requested','accepted')},'sham_accepted':sham['accepted'],'sham_accepted_all_sources':sham['extra_accepted_all_sources'],'pre_bin':str(root/'pre.bin'),'pre_en':str(root/'pre.en'),'causal_csv':str(root/'causal.csv')})
with open('fixtures/SELECTION.csv','w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=sel[0].keys());w.writeheader();w.writerows(sel)
with open('fixtures/SOURCE.sha256','w')as f:
 ps={a/'registry.csv',a/'PROTOCOL.md'}|{P.Path(r[k])for r in sel for k in ('pre_bin','pre_en','causal_csv')}
 for p in sorted(ps):print(hashlib.sha256(p.read_bytes()).hexdigest(),str(p),sep='  ',file=f)
for r in sel:print(r['id'],r['channel'],r['learning'],r['case'],r['accepted'])
