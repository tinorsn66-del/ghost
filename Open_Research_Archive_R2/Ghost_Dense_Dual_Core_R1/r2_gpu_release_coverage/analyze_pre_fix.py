import re,struct,csv,pathlib as P,hashlib,collections,math,json,shutil
o=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('src/release_layout.h').read_text()))
rows=list(csv.DictReader(open('fixtures/SELECTION.csv')))
channel_names='GLU GABA ACH GLY ADO DA HT5 END AEA ENK OXT AVP PRL SP DYN NE EPI CORT ORX MEL'.split()
cols=['id','channel','name','learning','case','source','region','accepted_source','archived_accepted','accepted_bits_equal','accepted_all_sources','archived_all_sources_equal','en_hash','archived_en_hash_equal','field_before','field_after_native','field_after_EN','field_after_diffusion','field_after_decay','archived_field_after_bits_equal','target_receptor_before','target_receptor_after_cell','target_receptor_delta','extra_request_all','extra_accepted_all','request_minus_accepted','region_fields_at_cap_after_EN','max_channel_field_after_EN','native_cap_loss_delta']
results=[]
for x in rows:
 rid=int(x['id']);c=int(x['channel']);src=int(x['source']);assert src<100
 for phase in ('cell','native','en'):
  assert P.Path(f'{phase}/r{rid}-cpu.bin').read_bytes()==P.Path(f'{phase}/r{rid}-vk.bin').read_bytes()
 b=P.Path(f'en/r{rid}-cpu.bin').read_bytes();a=o['EN_IN']*4;z=o['EN_FINAL']*4;reg=src*3//10
 f=lambda pos:struct.unpack_from('<f',b,pos*4)[0]
 d=lambda base,arr,k:struct.unpack_from('<d',b,base+26496+(arr*20+k)*8)[0]
 sm=26496+2720+20800+8*(src*20+c);v=struct.unpack_from('<d',b,z+sm)[0]-struct.unpack_from('<d',b,a+sm)[0]
 sham=next(y for y in csv.DictReader(open(x['causal_csv']))if y['mode']=='0')
 assert int(sham['source'])==src and int(sham['channel'])==c
 def bits(x):return struct.pack('<f',float(x))
 eq=bits(v)==bits(sham['accepted']);assert eq and v>0
 allmass=d(z,8,c)-d(a,8,c);alleq=allmass==float(sham['extra_accepted_all_sources']);assert alleq
 h=14695981039346656037
 for q in b[z:z+73416]:h=((h^q)*1099511628211)&((1<<64)-1)
 h=f'{h:016x}';heq=h==sham['en_hash'];assert heq
 fi=lambda block:f(o[block]+reg*20+c)
 final=fi('EN_FINAL_FIELD');feq=bits(final)==bits(sham['field_after']);assert feq
 rb=f(o['PRECELL']+src*63+20+2*c);ra=f(o['POSTCELL']+src*63+20+2*c)
 req=d(z,7,c)-d(a,7,c);cap=sum(f(o['EN_RELEASE']+r*20+c)==1.f for r in range(30));mx=max(f(o['EN_RELEASE']+r*20+c)for r in range(30))
 caploss=d(z,15,c)-d(a,15,c)
 assert struct.unpack_from('<I',b,o['EN_INVALID']*4)[0]==0
 vals=[rid,c,channel_names[c],x['learning'],x['case'],src,reg,v,sham['accepted'],eq,allmass,alleq,h,heq,fi('FIELD'),fi('NATIVE_RELEASE'),fi('EN_RELEASE'),fi('EN_DIFF'),final,feq,rb,ra,ra-rb,req,allmass,req-allmass,cap,mx,caploss]
 results.append(dict(zip(cols,vals)))
 shutil.copyfile(x['causal_csv'],f'fixtures/original_causal/r{rid}-causal.csv')
with open('coverage_results.csv','w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(results)
out={'roots':len(results),'all_stage_buffers_exact':len(results)*3,'accepted_bits_exact':sum(r['accepted_bits_equal'] for r in results),'archived_EN_hash_exact':sum(r['archived_en_hash_equal'] for r in results),'archived_final_field_exact':sum(r['archived_field_after_bits_equal'] for r in results),'channels_positive':sorted({r['name']for r in results}),'region_fields_at_cap_counts':sum(r['region_fields_at_cap_after_EN']for r in results),'max_field':max(r['max_channel_field_after_EN']for r in results),'receptor_changed_roots':sum(r['target_receptor_delta']!=0 for r in results),'max_request_minus_accepted':max(r['request_minus_accepted']for r in results)}
P.Path('summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
