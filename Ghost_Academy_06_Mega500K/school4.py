"""Offline grammar curriculum. No runtime, identity or experience database access."""
import argparse, itertools, json, os, random, resource, time
from pathlib import Path
import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence,pack_padded_sequence
from school3 import Expanded, Mega, data_sets, sscore, sid, score, ids, batches, target_bytes, PAD,BOS,EOS,N,GEN,PART,PARTITIVE,C,O,L,COLORS,OBJECTS,curriculum
CP=['punaista','sinistä','vihreää','keltaista','valkoista','mustaa','oranssia','harmaata','ruskeaa','violettia']
# person, tense, negation, verb, color, object, language
V=[('näen','näet','näkee','näin','näit','näki','näe','nähnyt','see','sees','saw'),('tutkin','tutkit','tutkii','tutkin','tutkit','tutki','tutki','tutkinut','examine','examines','examined'),('etsin','etsit','etsii','etsin','etsit','etsi','etsi','etsinyt','look for','looks for','looked for'),('katson','katsot','katsoo','katsoin','katsoit','katsoi','katso','katsonut','look at','looks at','looked at')]
# Present/past forms of tutkia and etsiä are identical in 1st/2nd person.
# Exclude those ambiguous positive examples rather than assign contradictory labels.
def phrase(g,l):
 p,t,n,v,c,o=g; w=V[v]; co=COLORS[c][l]; ob=OBJECTS[o][l]
 if l==0:
  subject=['Minä','Sinä','Hän'][p]; verb=(['en','et','ei'][p]+' '+w[6+t]) if n else w[t*3+p]
  adj,obj=(GEN[c],PART[o]) if v==0 and not n else (CP[c],PARTITIVE[o]); return f'{subject} {verb} {adj} {obj}.'
 subject=['I','You','She'][p]; verb=(('did not' if t else ('does not' if p==2 else 'do not'))+' '+w[8]) if n else w[10 if t else 9 if p==2 else 8]
 article='an' if co[0] in 'aeiou' else 'a'; return f'{subject} {verb} {article} {co} {ob}.'
def grammar_sets(old):
 blocked={s for _,s in old}; groups=[]
 for g in itertools.product(range(3),range(2),range(2),range(4),range(10),range(10)):
  p,t,n,v,c,o=g
  if p<2 and not n and v in (1,2):continue
  if any(phrase(g,l) in blocked for l in range(2)):continue
  groups.append(g)
 rng=random.Random(404);rng.shuffle(groups); va=groups[:40];te=groups[40:80];pool=groups[80:]; assert len(pool)>=3500
 train=[(list(g)+[0],phrase(g,0)) for g in pool[:3500]]+[(list(g)+[1],phrase(g,1)) for g in rng.sample(pool,1500)]
 def both(gs):return [(list(g)+[l],phrase(g,l)) for g in gs for l in range(2)]
 val,test=both(va),both(te); assert len({s for _,s in train+val+test})==len(train+val+test);return train,val,test
class Grammar(Expanded):
 def __init__(self,base):
  super().__init__(base);w=base.width;self.gheads=nn.ModuleList(nn.Linear(w,n) for n in (3,2,2,4,10,10,2));self.gemb=nn.ModuleList(nn.Embedding(n,w*base.layers) for n in (3,2,2,4));
  for e in self.gemb:nn.init.normal_(e.weight,std=.05)
 def gstate(self,v):
  h=sum(e(v[:,i]) for i,e in enumerate(self.gemb)).reshape(len(v),self.base.layers,self.base.width).transpose(0,1);return (self.state(v[:,[4,5,6]])+h).contiguous()
 def gread(self,texts):
  seq=[torch.tensor([N+1]+target_bytes(s)) for s in texts];x=pad_sequence(seq,batch_first=True,padding_value=PAD);p=pack_padded_sequence(self.input_embedding(x),[len(s) for s in seq],batch_first=True,enforce_sorted=False);_,h=self.base.encoder(p);return [head(h[-1]) for head in self.gheads]
 @torch.inference_mode()
 def ggenerate(self,v):
  h=self.gstate(v);tok=torch.full((len(v),1),BOS);out=[[] for _ in v];done=[False]*len(v);bad=[False]*len(v)
  for _ in range(100):
   x,h=self.base.decoder(self.base.embedding(tok),h);tok=self.base.output(x).argmax(-1)
   for i,t in enumerate(tok[:,0].tolist()):
    if done[i]:continue
    if t==EOS:done[i]=True
    elif t>=256:bad[i]=True;done[i]=True
    else:out[i].append(t)
   if all(done):break
  result=[]
  for i,b in enumerate(out):
   try:result.append(bytes(b).decode() if done[i] and not bad[i] else None)
   except UnicodeError:result.append(None)
  return result
@torch.inference_mode()
def gscore(m,items,batch):
 m.eval();r=dict(n=len(items),production=0,interpretation=0,both=0,fields=[0]*7)
 for b in batches(items,batch):
  v=torch.tensor([d for d,s in b]);match=torch.stack([h.argmax(1) for h in m.gread([s for d,s in b])],1).eq(v);z=match.all(1);a=torch.tensor([x==s for x,(_,s) in zip(m.ggenerate(v),b)]);r['production']+=int(a.sum());r['interpretation']+=int(z.sum());r['both']+=int((a&z).sum());r['fields']=[x+y for x,y in zip(r['fields'],match.sum(0).tolist())]
 return r
def train(m,opt,sets,batch,rng,mode):
 jobs=[]
 for route,items in enumerate(sets):
  items=list(items);rng.shuffle(items);jobs.extend((route,b) for b in batches(items,batch))
 rng.shuffle(jobs);total=0;count=0;m.train()
 for route,b in jobs:
  if (Path.home()/'.config/ghost-ai/STOP').exists():raise RuntimeError('external STOP')
  opt.zero_grad(set_to_none=True);v=torch.tensor([(ids(d) if route==0 else sid(d) if route==1 else d) for d,s in b]);texts=[s for d,s in b]
  if mode=='understanding':
   heads=(m.understand,m.read,m.gread)[route](texts);loss=sum(nn.functional.cross_entropy(h,v[:,i]) for i,h in enumerate(heads))/len(heads)
   if route==0:loss+=nn.functional.cross_entropy(m.read(texts)[0],torch.full((len(b),),7))
  else:
   y=[torch.tensor(target_bytes(s)) for s in texts];target=pad_sequence(y,batch_first=True,padding_value=PAD);inp=pad_sequence([torch.cat([torch.tensor([BOS]),z[:-1]]) for z in y],batch_first=True,padding_value=PAD);h=(m.state,m.sstate,m.gstate)[route](v);logits=m.base.output(m.base.decoder(m.base.embedding(inp),h)[0]);loss=nn.functional.cross_entropy(logits.flatten(0,1),target.flatten(),ignore_index=PAD)
  if not torch.isfinite(loss):raise RuntimeError('nonfinite loss')
  loss.backward();nn.utils.clip_grad_norm_([p for g in opt.param_groups for p in g['params']],1.,error_if_nonfinite=True);opt.step();total+=float(loss.detach())*len(b);count+=len(b)
 return total/count

def main():
 p=argparse.ArgumentParser();p.add_argument('--resume',type=Path,required=True);p.add_argument('--old-bank',type=Path,required=True);p.add_argument('--sentence-bank',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--epochs',type=int,default=10);p.add_argument('--examples',type=int,default=500);p.add_argument('--threads',type=int,default=4);p.add_argument('--batch',type=int,default=4);a=p.parse_args();assert 1<=a.epochs<=100 and 1<=a.threads<=12 and 1<=a.batch<=8 and 10<=a.examples<=5000
 torch.set_num_threads(a.threads);torch.manual_seed(42);rng=random.Random(42);meta=torch.load(a.resume,map_location='cpu',weights_only=True);assert meta['format']==5
 m=Grammar(Mega(meta['width'],meta['layers']));missing,unexpected=m.load_state_dict(meta['weights'],strict=False);assert not unexpected and set(missing)=={k for k in m.state_dict() if k.startswith(('gheads.','gemb.'))};del meta
 old=json.loads(a.old_bank.read_text());sent=json.loads(a.sentence_bank.read_text());tr,ov,ne,leg=curriculum();blocked={(d['color'],d['object']) for d,s in ov}-{(d['color'],d['object']) for d,s in leg};ov=[(d,s) for d,s in ov if (d['color'],d['object']) in blocked];pool={tuple(ids(d)):s for d,s in tr+ne+leg if (d['color'],d['object']) not in blocked};assert len(old)==175 and all(pool.get(tuple(ids(d)))==s for d,s in old);st,sv,ste=data_sets();assert len(sent)==186 and { (tuple(sid(d)),s) for d,s in sent}=={(tuple(sid(d)),s) for d,s in st}
 fresh,val,test=grammar_sets(old+sent+ov+sv+ste);a.out.mkdir(parents=True,exist_ok=False)
 def log(**r):
  r['rss_peak_mib']=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1);s=json.dumps(r,ensure_ascii=False);print(s,flush=True)
  with (a.out/'progress.jsonl').open('a') as f:f.write(s+'\n')
 def save(name,e):
  tmp=a.out/'temp.pt';torch.save(dict(format=6,width=m.base.width,layers=m.base.layers,weights=m.state_dict(),epoch=e),tmp);os.replace(tmp,a.out/name)
 def evaluate(e):
  r=dict(old=score(m,old,a.batch),old_validation=score(m,ov,a.batch),sentences=sscore(m,sent,a.batch),sentence_validation=sscore(m,sv,a.batch),grammar_validation=gscore(m,val,a.batch));log(stage='evaluation',epoch=e,**r);return r
 for name,data in [('old_bank',old),('sentence_bank',sent),('grammar_pool',fresh),('grammar_validation',val),('grammar_final_test',test)]: (a.out/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False))
 log(stage='start',parameters=sum(p.numel() for p in m.parameters()),old=len(old),sentences=len(sent),grammar_pool=len(fresh),validation=len(val),final_test=len(test),publication=False);baseline=evaluate(0)
 ip=list(m.input_embedding.parameters())+list(m.base.encoder.parameters())+list(m.heads.parameters())+list(m.sheads.parameters())+list(m.gheads.parameters());pp=list(m.base.embedding.parameters())+list(m.base.decoder.parameters())+list(m.base.output.parameters())+list(m.concepts.parameters())+list(m.kind.parameters())+list(m.extra.parameters())+list(m.gemb.parameters());assert not set(map(id,ip))&set(map(id,pp));oi=torch.optim.AdamW(ip,lr=.00008,foreach=False);op=torch.optim.AdamW(pp,lr=.00012,foreach=False);best=(-1,-1);chosen=0
 # Language-stratified cyclic coverage of the full pool, with all old examples every epoch.
 fi=[x for x in fresh if x[0][-1]==0];en=[x for x in fresh if x[0][-1]==1];rng.shuffle(fi);rng.shuffle(en);nf=round(a.examples*.7);ne=a.examples-nf
 def cycle(xs,n,e):return [xs[(e*n+i)%len(xs)] for i in range(n)]
 seen=set()
 for e in range(1,a.epochs+1):
  lesson=cycle(fi,nf,e-1)+cycle(en,ne,e-1);seen.update(tuple(d) for d,s in lesson);t=time.monotonic();u=train(m,oi,[old,sent,lesson],a.batch,rng,'understanding');v=train(m,op,[old,sent,lesson],a.batch,rng,'production');log(stage='epoch',epoch=e,understanding_loss=u,production_loss=v,grammar_examples=len(lesson),unique_seen=len(seen),seconds=round(time.monotonic()-t,2));r=evaluate(e);save('latest.pt',e)
  eligible=all(r[k][metric]>=baseline[k][metric]-max(2,round(baseline[k]['n']*.05)) for k in ('old','old_validation','sentences','sentence_validation') for metric in ('production','interpretation'))
  key=(r['grammar_validation']['both'],r['grammar_validation']['production']+r['grammar_validation']['interpretation']);
  if eligible and key>best:best=key;chosen=e;save('best.pt',e)
 if not chosen:log(stage='no_eligible_checkpoint',publication=False);return
 meta=torch.load(a.out/'best.pt',map_location='cpu',weights_only=True);m.load_state_dict(meta['weights']);del meta
 log(stage='final_test',epoch=chosen,**gscore(m,test,a.batch));log(stage='result',publication=False,live_integration=False,best_epoch=chosen,unique_seen=len(seen))
if __name__=='__main__':main()
