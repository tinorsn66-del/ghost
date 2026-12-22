import argparse,json,random,time,resource,os
from pathlib import Path
import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence,pack_padded_sequence
from semantic import Semantic,Mega,ids,batches,score,fit,C,O,L,PAD,BOS,EOS,N,target_bytes,curriculum
from academy import COLORS,OBJECTS
K=['observe','property','location','action','question','uncertain','learn']
# Finnish grammatical forms are teaching targets, never autobiographical records.
PART=['pallon','auton','kirjan','kupin','tuolin','pöydän','oven','omenan','kiven','laatikon']
GEN=['punaisen','sinisen','vihreän','keltaisen','valkoisen','mustan','oranssin','harmaan','ruskean','violetin']
LOC=[('pöydällä','on the table'),('laatikossa','in the box'),('oven vieressä','next to the door'),('tuolin alla','under the chair')]
PROP=[('suuri','big'),('pieni','small'),('kylmä','cold'),('kuuma','hot')]
ACT=[('Näen','I see'),('Tutkin','I examine'),('Etsin','I look for'),('Katson','I look at')]
# Partitive forms for verbs other than nähdä.
PARTITIVE=['palloa','autoa','kirjaa','kuppia','tuolia','pöytää','ovea','omenaa','kiveä','laatikkoa']
def sample(k,c,o,x,l):
 d=dict(kind=K[k],color=C[c],object=O[o],extra=x,lang=L[l]); co=COLORS[c][l]; ob=OBJECTS[o][l]
 if k==0:s=f'Näen {GEN[c]} {PART[o]}.' if l==0 else f'I see a {co} {ob}.'
 elif k==1:s=f'{ob.capitalize()} on {PROP[x][l]}.' if l==0 else f'The {ob} is {PROP[x][l]}.'
 elif k==2:s=f'{ob.capitalize()} on {LOC[x][l]}.' if l==0 else f'The {ob} is {LOC[x][l]}.'
 elif k==3:s=f'{ACT[x][l]} {PART[o] if x==0 else PARTITIVE[o]}.' if l==0 else f'{ACT[x][l]} the {ob}.'
 elif k==4:s=('Mikä tämä on?','What is this?')[l]
 elif k==5:s=('En tiedä, mikä tämä on.','I do not know what this is.')[l]
 else:s=('Haluan oppia lisää.','I want to learn more.')[l]
 return d,s
# Inactive fields fixed at zero so text has a unique target.
def data_sets():
 groups=[]
 for k in range(7):
  combos=[(c,o,0) for c in range(10) for o in range(10)] if k==0 else [(0,o,x) for o in range(10) for x in range(4)] if k<4 else [(0,0,0)]
  random.Random(300+k).shuffle(combos)
  if k<4:
   # retain a bounded curriculum, with bilingual groups never split across train/test
   n=30 if k==0 else 20; tr=combos[:n]; va=combos[n:n+4]; te=combos[n+4:n+8]
  else:tr=combos;va=[];te=[]
  groups.append([[sample(k,c,o,x,l) for c,o,x in split for l in range(2)] for split in (tr,va,te)])
 sets=[sum((g[i] for g in groups),[]) for i in range(3)]
 assert not ({s for _,s in sets[0]} & {s for _,s in sets[2]})
 return sets

def sid(d):return [K.index(d['kind']),C.index(d['color']),O.index(d['object']),d['extra'],L.index(d['lang'])]
class Expanded(Semantic):
 def __init__(self,base):
  super().__init__(base);w=base.width;self.sheads=nn.ModuleList(nn.Linear(w,n) for n in (8,10,10,4,2));self.kind=nn.Embedding(7,w*base.layers);self.extra=nn.Embedding(4,w*base.layers);nn.init.normal_(self.kind.weight,std=.05);nn.init.normal_(self.extra.weight,std=.05)
 def sstate(self,v):
  h=self.state(v[:,[1,2,4]])+(self.kind(v[:,0])+self.extra(v[:,3])).reshape(len(v),self.base.layers,self.base.width).transpose(0,1);return h.contiguous()
 def read(self,seq):
  seq=[torch.tensor([N+1]+target_bytes(s)) for s in seq];x=pad_sequence(seq,batch_first=True,padding_value=PAD);p=pack_padded_sequence(self.input_embedding(x),[len(s) for s in seq],batch_first=True,enforce_sorted=False);_,h=self.base.encoder(p);return [head(h[-1]) for head in self.sheads]
 @torch.inference_mode()
 def generate(self,v):
  h=self.sstate(v);tok=torch.full((len(v),1),BOS);out=[[] for _ in v];done=[False]*len(v);bad=[False]*len(v)
  for _ in range(80):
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

def sscore(m,items,batch):
 m.eval();r=dict(n=len(items),production=0,interpretation=0,both=0)
 with torch.inference_mode():
  for b in batches(items,batch):
   v=torch.tensor([sid(d) for d,s in b]);p=torch.stack([h.argmax(1) for h in m.read([s for d,s in b])],1);z=p.eq(v).all(1);a=torch.tensor([x==s for x,(_,s) in zip(m.generate(v),b)]);r['production']+=int(a.sum());r['interpretation']+=int(z.sum());r['both']+=int((a&z).sum())
 return r

def train(m,opt,old,new,batch,rng,mode):
 # Shuffle batches from old/new domains, retaining every item each epoch.
 old=list(old);new=list(new);rng.shuffle(old);rng.shuffle(new);jobs=[(False,b) for b in batches(old,batch)]+[(True,b) for b in batches(new,batch)];rng.shuffle(jobs);total=0;m.train()
 for sentence,b in jobs:
  if (Path.home()/'.config/ghost-ai/STOP').exists():raise RuntimeError('external STOP')
  opt.zero_grad(set_to_none=True);v=torch.tensor([(sid if sentence else ids)(d) for d,s in b]);texts=[s for d,s in b]
  if mode=='understanding':
   if sentence:loss=sum(nn.functional.cross_entropy(h,v[:,i]) for i,h in enumerate(m.read(texts)))/5
   else:
    loss=sum(nn.functional.cross_entropy(h,v[:,i]) for i,h in enumerate(m.understand(texts)))/3
    loss=loss+nn.functional.cross_entropy(m.read(texts)[0],torch.full((len(b),),7))
  else:
   y=[torch.tensor(target_bytes(s)) for s in texts];target=pad_sequence(y,batch_first=True,padding_value=PAD);inp=pad_sequence([torch.cat([torch.tensor([BOS]),z[:-1]]) for z in y],batch_first=True,padding_value=PAD)
   logits=m.base.output(m.base.decoder(m.base.embedding(inp),m.sstate(v))[0]) if sentence else m.speak(v,inp)
   loss=nn.functional.cross_entropy(logits.flatten(0,1),target.flatten(),ignore_index=PAD)
  if not torch.isfinite(loss):raise RuntimeError('nonfinite loss')
  loss.backward();nn.utils.clip_grad_norm_([p for g in opt.param_groups for p in g['params']],1.,error_if_nonfinite=True);opt.step();total+=float(loss.detach())*len(b)
 return total/(len(old)+len(new))

def main():
 p=argparse.ArgumentParser();p.add_argument('--resume',type=Path,required=True);p.add_argument('--bank',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--epochs',type=int,default=20);p.add_argument('--threads',type=int,default=4);p.add_argument('--batch',type=int,default=4);a=p.parse_args();assert 1<=a.epochs<=100 and 1<=a.threads<=12 and 1<=a.batch<=8
 torch.set_num_threads(a.threads);torch.manual_seed(42);rng=random.Random(42);meta=torch.load(a.resume,map_location='cpu',weights_only=True);assert meta['format']==4
 m=Expanded(Mega(meta['width'],meta['layers']));missing,unexpected=m.load_state_dict(meta['weights'],strict=False);assert not unexpected and all(k.startswith(('sheads.','kind.','extra.')) for k in missing);del meta
 old=json.loads(a.bank.read_text());tr,held,new,legacy=curriculum();blocked={(d['color'],d['object']) for d,s in held}-{(d['color'],d['object']) for d,s in legacy};held=[(d,s) for d,s in held if (d['color'],d['object']) in blocked];pool={tuple(ids(d)):s for d,s in tr+new+legacy if (d['color'],d['object']) not in blocked};assert len(old)==175 and all(pool.get(tuple(ids(d)))==s for d,s in old)
 fresh,val,test=data_sets();a.out.mkdir(parents=True,exist_ok=False)
 def log(**r):
  r['rss_peak_mib']=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1);s=json.dumps(r,ensure_ascii=False);print(s,flush=True)
  with (a.out/'progress.jsonl').open('a') as f:f.write(s+'\n')
 def save(name,e):
  tmp=a.out/'temp.pt';torch.save(dict(format=5,width=m.base.width,layers=m.base.layers,weights=m.state_dict(),epoch=e),tmp);os.replace(tmp,a.out/name)
 def eval(e):
  r=dict(old=score(m,old,a.batch),old_validation=score(m,held,a.batch),sentences=sscore(m,fresh,a.batch),validation=sscore(m,val,a.batch));log(stage='evaluation',epoch=e,**r);return r
 log(stage='start',parameters=sum(p.numel() for p in m.parameters()),old=len(old),sentences=len(fresh),validation=len(val),final_test=len(test),publication=False)
 (a.out/'sentence_bank.json').write_text(json.dumps(fresh,ensure_ascii=False));(a.out/'old_bank.json').write_text(json.dumps(old,ensure_ascii=False));baseline=eval(0)
 ip=list(m.input_embedding.parameters())+list(m.base.encoder.parameters())+list(m.heads.parameters())+list(m.sheads.parameters());pp=list(m.base.embedding.parameters())+list(m.base.decoder.parameters())+list(m.base.output.parameters())+list(m.concepts.parameters())+list(m.kind.parameters())+list(m.extra.parameters());assert not set(map(id,ip))&set(map(id,pp))
 oi=torch.optim.AdamW(ip,lr=.0001,foreach=False);op=torch.optim.AdamW(pp,lr=.00015,foreach=False);best=(-1,-1);chosen=0
 for e in range(1,a.epochs+1):
  t=time.monotonic();u=train(m,oi,old,fresh,a.batch,rng,'understanding');v=train(m,op,old,fresh,a.batch,rng,'production');log(stage='epoch',epoch=e,understanding_loss=u,production_loss=v,seconds=round(time.monotonic()-t,2));r=eval(e);save('latest.pt',e)
  key=(r['validation']['both'],r['old']['both']);eligible=r['old']['production']>=baseline['old']['production']-5 and r['old']['interpretation']>=baseline['old']['interpretation']-3
  if eligible and key>best:best=key;chosen=e;save('best.pt',e)
 if chosen:
  meta=torch.load(a.out/'best.pt',map_location='cpu',weights_only=True);m.load_state_dict(meta['weights']);del meta
 else:log(stage='no_eligible_checkpoint',publication=False);return
 log(stage='final_test',epoch=chosen,**sscore(m,test,a.batch));log(stage='result',publication=False,live_integration=False,best_epoch=chosen)
if __name__=='__main__':main()
