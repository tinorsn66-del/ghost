"""Candidate-only targeted understanding replay. Does not train the production path."""
import argparse,json,random
from pathlib import Path
import torch
from school5 import Dialogue,Mega,train,dscore,score,sscore,gscore,curriculum,data_sets
from academy06 import guard,save

def main():
 p=argparse.ArgumentParser();p.add_argument('--resume',type=Path,required=True);p.add_argument('--banks',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--epochs',type=int,default=3);p.add_argument('--threads',type=int,default=4);p.add_argument('--batch',type=int,default=4);a=p.parse_args();assert 1<=a.threads<=12 and 1<=a.batch<=8 and a.epochs>0;guard();torch.set_num_threads(a.threads);torch.manual_seed(606);rng=random.Random(606)
 meta=torch.load(a.resume,map_location='cpu',weights_only=True);assert meta['format']==7;m=Dialogue(Mega(meta['width'],meta['layers']));m.load_state_dict(meta['weights'],strict=True);width,layers=meta['width'],meta['layers'];del meta
 load=lambda n:json.loads((a.banks/(n+'.json')).read_text());old,sent,grammar,gv,dialogue,dv=map(load,['old_bank','sentence_bank','grammar_pool','grammar_validation','dialogue_pool','dialogue_validation']);_,ov,_,leg=curriculum();blocked={(d['color'],d['object']) for d,s in ov}-{(d['color'],d['object']) for d,s in leg};ov=[(d,s) for d,s in ov if (d['color'],d['object']) in blocked];_,sv,_=data_sets();a.out.mkdir(parents=True,exist_ok=False)
 ip=list(m.input_embedding.parameters())+list(m.base.encoder.parameters())+list(m.heads.parameters())+list(m.sheads.parameters())+list(m.gheads.parameters())+list(m.dheads.parameters());ids={id(p) for p in ip}
 for p in m.parameters():p.requires_grad_(id(p) in ids)
 opt=torch.optim.AdamW(ip,lr=.000015,foreach=False)
 def evaluate(e):
  r=dict(old=score(m,old,a.batch),old_validation=score(m,ov,a.batch),sentences=sscore(m,sent,a.batch),sentence_validation=sscore(m,sv,a.batch),grammar_validation=gscore(m,gv,a.batch),dialogue_validation=dscore(m,dv,a.batch));s=json.dumps(dict(epoch=e,**r,publication=False));print(s,flush=True)
  with (a.out/'progress.jsonl').open('a') as f:f.write(s+'\n')
  return r
 baseline=evaluate(0);best=-1
 for e in range(1,a.epochs+1):
  guard();train(m,opt,[old,sent*4,rng.sample(grammar,min(500,len(grammar)))],rng.sample(dialogue,min(1000,len(dialogue))),a.batch,rng,'understanding');r=evaluate(e);obj=dict(format=7,width=width,layers=layers,weights=m.state_dict(),epoch=e);save(a.out/'latest.pt',obj)
  eligible=r['sentence_validation']['interpretation']>=29 and all(r[k]['interpretation']>=baseline[k]['interpretation'] for k in ('old','old_validation','sentences','grammar_validation','dialogue_validation')) and all(r[k]['production']==baseline[k]['production'] for k in baseline)
  if eligible and r['sentence_validation']['interpretation']>best:best=r['sentence_validation']['interpretation'];save(a.out/'candidate.pt',obj)
 print(json.dumps(dict(stage='candidate' if best>=0 else 'no_eligible_checkpoint',publication=False,independent_final_test_required=True)))
if __name__=='__main__':main()
