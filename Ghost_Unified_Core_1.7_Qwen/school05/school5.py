"""Offline dialogue training, format 7. Synthetic context is not autobiographical memory."""
import argparse, itertools, json, os, random, resource, time
from pathlib import Path
import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence, pack_padded_sequence
from school4 import Grammar, Mega, grammar_sets, gscore, train as old_train, data_sets, sscore, sid, score, ids, batches, target_bytes, PAD,BOS,EOS,N,GEN,PART,C,O,L,COLORS,OBJECTS,curriculum
from school3 import LOC
# kind, color, object, location, language; inactive slots fixed to zero.
# Context supplied externally; no personal history or identity labels.
Q=[
 [('Mitä näet?','What do you see?'),('Mikä näkyy?','What is visible?'),('Kerro havainnosta.','Describe the observation.'),('Mitä havaitsit?','What did you observe?')],
 [('Missä esine on?','Where is the object?'),('Missä se sijaitsee?','Where is it located?'),('Kerro sen sijainti.','Tell me its location.'),('Missä se näkyy?','Where is it visible?')],
 [('Minkä värinen se on?','What color is it?'),('Mikä on sen väri?','What is its color?'),('Kerro väri.','Tell me the color.'),('Mitä väriä havaitsit?','What color did you observe?')],
 [('Mikä esine se on?','What object is it?'),('Mikä tuo on?','What is that?'),('Nimeä esine.','Name the object.'),('Kerro mikä esine näkyy.','Tell me which object is visible.')],
 [('Oletko varma?','Are you sure?'),('Tunnistitko sen varmasti?','Did you identify it with certainty?'),('Onko havainto varma?','Is the observation certain?'),('Tarvitaanko tarkennusta?','Is clarification needed?')],
 [('Mitä haluaisit tietää?','What would you like to know?'),('Mitä kysyisit?','What would you ask?'),('Pyydä tarkennusta.','Ask for clarification.'),('Kysy havaintoon liittyvä kysymys.','Ask a question about the observation.')],
]
# Four alternate contexts; each expresses the same externally supplied observation.
CTX=[('Havainto: {co} {ob}, {loc}.','Observation: {co} {ob}, {loc}.'),('Näkyvissä: {co} {ob}. Sijainti: {loc}.','Visible: {co} {ob}. Location: {loc}.'),('Kohde: {co} {ob}. Paikka: {loc}.','Object: {co} {ob}. Place: {loc}.'),('Kuvassa on {co} {ob} {loc}.','The image shows a {co} {ob} {loc}.')]
# certainty flag is evidence, not an emotion or invented experience.
def make(g,k,l,q,variant):
 c,o,x=g;co=COLORS[c][l];ob=OBJECTS[o][l];loc=LOC[x][l]; uncertain=k in (4,5)
 context=CTX[variant][l].format(co=co,ob=ob,loc=loc)
 if uncertain:context+=(' Tunnistus epävarma.',' Identification uncertain.')[l]
 text=context+'\n'+Q[k][q][l]
 if k==0: v=[k,c,o,0,l]; s=f'Näen {GEN[c]} {PART[o]}.' if l==0 else f'I see {"an" if co[0] in "aeiou" else "a"} {co} {ob}.'
 elif k==1:v=[k,0,o,x,l];s=f'{ob.capitalize()} on {loc}.' if l==0 else f'The {ob} is {loc}.'
 elif k==2:v=[k,c,0,0,l];s=f'Se on {co}.' if l==0 else f'It is {co}.'
 elif k==3:v=[k,0,o,0,l];s=f'Se on {ob}.' if l==0 else f'It is {"an" if ob[0] in "aeiou" else "a"} {ob}.'
 elif k==4:v=[k,0,0,0,l];s=('En ole varma tunnistuksesta.','I am not sure about the identification.')[l]
 else:v=[k,0,0,0,l];s=('Voisitko kertoa, mikä tämä on?','Could you tell me what this is?')[l]
 return [v,text,s]
def dialogue_sets():
 groups=list(itertools.product(range(10),range(10),range(4)));rng=random.Random(505);rng.shuffle(groups);va=groups[:20];te=groups[20:40];tr=groups[40:]
 # Split context groups before sampling; both languages always stay in same split.
 def pool(gs,l):return [make(g,k,l,q,z) for g in gs for k in range(6) for q in range(4) for z in range(4)]
 train=rng.sample(pool(tr,0),14000)+rng.sample(pool(tr,1),6000)
 def exam(gs):return [make(g,k,l,q,z) for g in gs for l in range(2) for k,q,z in [(0,0,0),(1,1,1),(2,2,2),(3,3,3),(4,0,1),(5,1,2)]]
 val,test=exam(va),exam(te); assert len({x[1] for x in train+val+test})==len(train+val+test)
 return train,val,test
class Dialogue(Grammar):
 def __init__(self,base):
  super().__init__(base);w=base.width;self.dheads=nn.ModuleList(nn.Linear(w,n) for n in (6,10,10,4,2));self.dkind=nn.Embedding(6,w*base.layers);self.dloc=nn.Embedding(4,w*base.layers)
  for e in (self.dkind,self.dloc):nn.init.normal_(e.weight,std=.05)
 def dread(self,texts):
  seq=[torch.tensor([N+1]+target_bytes(s)) for s in texts];x=pad_sequence(seq,batch_first=True,padding_value=PAD);p=pack_padded_sequence(self.input_embedding(x),[len(s) for s in seq],batch_first=True,enforce_sorted=False);_,h=self.base.encoder(p);return [head(h[-1]) for head in self.dheads]
 def dstate(self,v):
  h=(self.dkind(v[:,0])+self.dloc(v[:,3])).reshape(len(v),self.base.layers,self.base.width).transpose(0,1);return (self.state(v[:,[1,2,4]])+h).contiguous()
 @torch.inference_mode()
 def dgenerate(self,v):
  h=self.dstate(v);tok=torch.full((len(v),1),BOS);out=[[] for _ in v];done=[False]*len(v);bad=[False]*len(v)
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
def dscore(m,items,batch):
 m.eval();r=dict(n=len(items),production=0,interpretation=0,both=0,end_to_end=0)
 for b in batches(items,batch):
  v=torch.tensor([d for d,_,_ in b]);p=torch.stack([h.argmax(1) for h in m.dread([x for _,x,_ in b])],1);z=p.eq(v).all(1);a=torch.tensor([x==s for x,(_,_,s) in zip(m.dgenerate(v),b)]);end=torch.tensor([x==s for x,(_,_,s) in zip(m.dgenerate(p),b)]);r['production']+=int(a.sum());r['interpretation']+=int(z.sum());r['both']+=int((a&z).sum());r['end_to_end']+=int(end.sum())
 return r
def train(m,opt,sets,dialogue,batch,rng,mode):
 jobs=[]
 for route,items in enumerate([*sets,dialogue]):
  items=list(items);rng.shuffle(items);jobs.extend((route,b) for b in batches(items,batch))
 rng.shuffle(jobs);total=0;count=0;m.train()
 for route,b in jobs:
  if (Path.home()/'.config/ghost-ai/STOP').exists():raise RuntimeError('external STOP')
  opt.zero_grad(set_to_none=True);v=torch.tensor([ids(row[0]) if route==0 else sid(row[0]) if route==1 else row[0] for row in b]);texts=[row[1] for row in b]
  if mode=='understanding':
   heads=(m.understand,m.read,m.gread,m.dread)[route](texts);loss=sum(nn.functional.cross_entropy(h,v[:,i]) for i,h in enumerate(heads))/len(heads)
   if route==0:loss+=nn.functional.cross_entropy(m.read(texts)[0],torch.full((len(b),),7))
  else:
   y=[torch.tensor(target_bytes(row[-1])) for row in b];target=pad_sequence(y,batch_first=True,padding_value=PAD);inp=pad_sequence([torch.cat([torch.tensor([BOS]),z[:-1]]) for z in y],batch_first=True,padding_value=PAD);h=(m.state,m.sstate,m.gstate,m.dstate)[route](v);logits=m.base.output(m.base.decoder(m.base.embedding(inp),h)[0]);loss=nn.functional.cross_entropy(logits.flatten(0,1),target.flatten(),ignore_index=PAD)
  if not torch.isfinite(loss):raise RuntimeError('nonfinite loss')
  loss.backward();nn.utils.clip_grad_norm_([p for g in opt.param_groups for p in g['params']],1.,error_if_nonfinite=True);opt.step();total+=float(loss.detach())*len(b);count+=len(b)
 return total/count

def main():
 p=argparse.ArgumentParser();p.add_argument('--resume',type=Path,required=True);p.add_argument('--banks',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--epochs',type=int,default=20);p.add_argument('--examples',type=int,default=1000);p.add_argument('--grammar-review',type=int,default=500);p.add_argument('--threads',type=int,default=4);p.add_argument('--batch',type=int,default=4);a=p.parse_args();assert 1<=a.epochs<=100 and 1<=a.threads<=12 and 1<=a.batch<=8 and 10<=a.examples<=20000 and 10<=a.grammar_review<=5000
 torch.set_num_threads(a.threads);torch.manual_seed(42);rng=random.Random(42);meta=torch.load(a.resume,map_location='cpu',weights_only=True);assert meta['format']==6
 m=Dialogue(Mega(meta['width'],meta['layers']));missing,unexpected=m.load_state_dict(meta['weights'],strict=False);assert not unexpected and set(missing)=={k for k in m.state_dict() if k.startswith(('dheads.','dkind.','dloc.'))};del meta
 old,sent,grammar,gv,gt=[json.loads((a.banks/(name+'.json')).read_text()) for name in ('old_bank','sentence_bank','grammar_pool','grammar_validation','grammar_final_test')];tr,ov,ne,leg=curriculum();blocked={(d['color'],d['object']) for d,s in ov}-{(d['color'],d['object']) for d,s in leg};ov=[(d,s) for d,s in ov if (d['color'],d['object']) in blocked];pool={tuple(ids(d)):s for d,s in tr+ne+leg if (d['color'],d['object']) not in blocked};assert len(old)==175 and all(pool.get(tuple(ids(d)))==s for d,s in old);st,sv,ste=data_sets();assert len(sent)==186 and { (tuple(sid(d)),s) for d,s in sent}=={(tuple(sid(d)),s) for d,s in st};expected=grammar_sets(old+sent+ov+sv+ste);assert all({(tuple(d),s) for d,s in x}=={(tuple(d),s) for d,s in y} for x,y in zip((grammar,gv,gt),expected))
 fresh,val,test=dialogue_sets();a.out.mkdir(parents=True,exist_ok=False)
 def log(**r):
  r['rss_peak_mib']=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1);s=json.dumps(r,ensure_ascii=False);print(s,flush=True)
  with (a.out/'progress.jsonl').open('a') as f:f.write(s+'\n')
 def save(name,e):
  tmp=a.out/'temp.pt';torch.save(dict(format=7,width=m.base.width,layers=m.base.layers,weights=m.state_dict(),epoch=e),tmp);os.replace(tmp,a.out/name)
 def evaluate(e):
  r=dict(old=score(m,old,a.batch),old_validation=score(m,ov,a.batch),sentences=sscore(m,sent,a.batch),sentence_validation=sscore(m,sv,a.batch),grammar_validation=gscore(m,gv,a.batch),dialogue_validation=dscore(m,val,a.batch));log(stage='evaluation',epoch=e,**r);return r
 for name,data in [('old_bank',old),('sentence_bank',sent),('grammar_pool',grammar),('grammar_validation',gv),('grammar_final_test',gt),('dialogue_pool',fresh),('dialogue_validation',val),('dialogue_final_test',test)]: (a.out/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False))
 log(stage='start',parameters=sum(p.numel() for p in m.parameters()),old=len(old),sentences=len(sent),grammar_pool=len(grammar),dialogue_pool=len(fresh),validation=len(val),final_test=len(test),publication=False);baseline=evaluate(0)
 ip=list(m.input_embedding.parameters())+list(m.base.encoder.parameters())+list(m.heads.parameters())+list(m.sheads.parameters())+list(m.gheads.parameters())+list(m.dheads.parameters());pp=list(m.base.embedding.parameters())+list(m.base.decoder.parameters())+list(m.base.output.parameters())+list(m.concepts.parameters())+list(m.kind.parameters())+list(m.extra.parameters())+list(m.gemb.parameters())+list(m.dkind.parameters())+list(m.dloc.parameters());assert not set(map(id,ip))&set(map(id,pp));oi=torch.optim.AdamW(ip,lr=.00006,foreach=False);op=torch.optim.AdamW(pp,lr=.0001,foreach=False);best=(-1,-1);chosen=0
 fi=[x for x in fresh if x[0][-1]==0];en=[x for x in fresh if x[0][-1]==1];rng.shuffle(fi);rng.shuffle(en);rng.shuffle(grammar);nf=round(a.examples*.7);ne=a.examples-nf
 def cycle(xs,n,e):return [xs[(e*n+i)%len(xs)] for i in range(n)]
 seen=set();gseen=set()
 for e in range(1,a.epochs+1):
  lesson=cycle(fi,nf,e-1)+cycle(en,ne,e-1);review=cycle(grammar,a.grammar_review,e-1);seen.update(x[1] for x in lesson);gseen.update(tuple(d) for d,s in review);t=time.monotonic();u=train(m,oi,[old,sent,review],lesson,a.batch,rng,'understanding');v=train(m,op,[old,sent,review],lesson,a.batch,rng,'production');log(stage='epoch',epoch=e,understanding_loss=u,production_loss=v,unique_seen=len(seen),grammar_seen=len(gseen),seconds=round(time.monotonic()-t,2));r=evaluate(e);save('latest.pt',e)
  eligible=all(r[k][metric]>=baseline[k][metric]-max(2,round(baseline[k]['n']*.05)) for k in ('old','old_validation','sentences','sentence_validation','grammar_validation') for metric in ('production','interpretation'))
  key=(r['dialogue_validation']['end_to_end'],r['dialogue_validation']['both']);
  if eligible and key>best:best=key;chosen=e;save('best.pt',e)
 if not chosen:log(stage='no_eligible_checkpoint',publication=False);return
 meta=torch.load(a.out/'best.pt',map_location='cpu',weights_only=True);m.load_state_dict(meta['weights']);del meta
 log(stage='final_test',epoch=chosen,**dscore(m,test,a.batch));log(stage='result',publication=False,live_integration=False,best_epoch=chosen,unique_seen=len(seen),grammar_seen=len(gseen))
if __name__=='__main__':main()
