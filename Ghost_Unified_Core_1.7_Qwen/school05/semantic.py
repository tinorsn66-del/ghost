"""Offline experiment: separate neural understanding and production, shared semantic IDs."""
import argparse, json, random, resource, time, copy
from pathlib import Path
import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence, pack_padded_sequence
from mega import Mega, PAD, BOS, EOS, N, target_bytes
from academy import COLORS, OBJECTS, curriculum
C=[x[0] for x in COLORS]; O=[x[0] for x in OBJECTS]; L=['fi','en']

def ids(d):
    if d.get('kind')!='describe': raise ValueError('unsupported semantic kind')
    return [C.index(d['color']),O.index(d['object']),L.index(d.get('lang','fi'))]

def packet(v):
    return dict(kind='describe',color=C[v[0]],object=O[v[1]],lang=L[v[2]])

def batches(items,n):
    for i in range(0,len(items),n): yield items[i:i+n]

class Semantic(nn.Module):
    def __init__(self,base):
        super().__init__();self.base=base; w=base.width;self.input_embedding=copy.deepcopy(base.embedding)
        self.heads=nn.ModuleList(nn.Linear(w,n) for n in (10,10,2))
        self.concepts=nn.ModuleList(nn.Embedding(n,w*base.layers) for n in (10,10,2))
        for e in self.concepts:nn.init.normal_(e.weight,std=.05)
    def understand(self,seq):
        seq=[torch.tensor([N+1]+target_bytes(s)) for s in seq]
        x=pad_sequence(seq,batch_first=True,padding_value=PAD)
        packed=pack_padded_sequence(self.input_embedding(x),[len(s) for s in seq],batch_first=True,enforce_sorted=False)
        _,h=self.base.encoder(packed)
        return [head(h[-1]) for head in self.heads]
    def state(self,v):
        h=sum(e(v[:,i]) for i,e in enumerate(self.concepts))
        return h.reshape(len(v),self.base.layers,self.base.width).transpose(0,1).contiguous()
    def speak(self,v,y):
        return self.base.output(self.base.decoder(self.base.embedding(y),self.state(v))[0])
    @torch.inference_mode()
    def predict(self,items):
        self.eval();v=torch.tensor([ids(d) for d,s in items]);h=self.state(v);tok=torch.full((len(items),1),BOS);out=[[] for _ in items];done=[False]*len(items);bad=[False]*len(items)
        for _ in range(48):
            x,h=self.base.decoder(self.base.embedding(tok),h);tok=self.base.output(x).argmax(-1)
            for i,t in enumerate(tok[:,0].tolist()):
                if done[i]:continue
                if t==EOS:done[i]=True
                elif t>=256:bad[i]=True;done[i]=True
                else:out[i].append(t)
            if all(done):break
        text=[]
        for i,b in enumerate(out):
            try:text.append(bytes(b).decode() if done[i] and not bad[i] else None)
            except UnicodeError:text.append(None)
        pred=torch.stack([x.argmax(1) for x in self.understand([s for d,s in items])],1)
        return text,pred

def score(m,items,batch):
    r=dict(n=len(items),production=0,interpretation=0,both=0,color=0,object=0,language=0)
    for b in batches(items,batch):
        t,p=m.predict(b);v=torch.tensor([ids(d) for d,s in b]);match=p.eq(v);a=torch.tensor([x==s for x,(d,s) in zip(t,b)]);z=match.all(1)
        for k,n in [('production',a.sum()),('interpretation',z.sum()),('both',(a&z).sum()),('color',match[:,0].sum()),('object',match[:,1].sum()),('language',match[:,2].sum())]:r[k]+=int(n)
    return r

def fit(m,opt,items,batch,mode,rng):
    m.train();data=list(items);rng.shuffle(data);total=0
    for b in batches(data,batch):
        v=torch.tensor([ids(d) for d,s in b]);opt.zero_grad(set_to_none=True)
        if mode=='understanding':loss=sum(nn.functional.cross_entropy(h,v[:,i]) for i,h in enumerate(m.understand([s for d,s in b])))/3
        else:
            y=[torch.tensor(target_bytes(s)) for d,s in b];target=pad_sequence(y,batch_first=True,padding_value=PAD);inp=pad_sequence([torch.cat([torch.tensor([BOS]),z[:-1]]) for z in y],batch_first=True,padding_value=PAD)
            loss=nn.functional.cross_entropy(m.speak(v,inp).flatten(0,1),target.flatten(),ignore_index=PAD)
        if not torch.isfinite(loss):raise RuntimeError('nonfinite loss')
        loss.backward();nn.utils.clip_grad_norm_([p for g in opt.param_groups for p in g['params']],1.,error_if_nonfinite=True);opt.step();total+=float(loss.detach())*len(b)
    return total/len(data)

def main():
    p=argparse.ArgumentParser();p.add_argument('--resume',type=Path);p.add_argument('--bank',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--small',action='store_true');p.add_argument('--epochs',type=int,default=5);p.add_argument('--threads',type=int,default=4);p.add_argument('--batch',type=int,default=4);p.add_argument('--examples',type=int,default=40);p.add_argument('--lr',type=float,default=.0003);a=p.parse_args()
    if not (1<=a.threads<=12 and 1<=a.batch<=16 and 1<=a.epochs<=1000 and 10<=a.examples<=154 and 0<a.lr<=.01):p.error('invalid settings')
    if a.small==bool(a.resume):p.error('choose --small or --resume')
    torch.set_num_threads(a.threads);torch.manual_seed(42);rng=random.Random(42)
    if a.small:
        m=Semantic(Mega(64))
    else:
        meta=torch.load(a.resume,map_location='cpu',weights_only=True)
        if meta['width']!=1440 or meta['layers']!=2:raise ValueError('full-size checkpoint required')
        m=Semantic(Mega(meta['width'],meta['layers']))
        if meta['format']==4:m.load_state_dict(meta['weights'])
        elif meta['format']==2:m.base.load_state_dict(meta['weights']);m.input_embedding.load_state_dict(m.base.embedding.state_dict())
        else:raise ValueError('unsupported checkpoint')
        del meta
    a.out.mkdir(parents=True,exist_ok=False)
    train,held,new,legacy=curriculum();legacy_pairs={(d['color'],d['object']) for d,s in legacy};held=[(d,s) for d,s in held if (d['color'],d['object']) not in legacy_pairs];blocked={(d['color'],d['object']) for d,s in held}; pool={tuple(ids(d)):(d,s) for d,s in train+new if (d['color'],d['object']) not in blocked}
    bank={}
    if a.bank:
        raw=json.loads(a.bank.read_text())
        for d,s in raw:
            k=tuple(ids(d));item=pool.get(k)
            if item and item[1]==s:bank[k]=item
    legacy=[(packet(ids(d)),s) for d,s in legacy if (d['color'],d['object']) not in blocked]
    for d,s in legacy:bank[tuple(ids(d))]=(d,s)
    def log(**r):
        r['rss_peak_mib']=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1);line=json.dumps(r,ensure_ascii=False);print(line,flush=True)
        with (a.out/'progress.jsonl').open('a') as f:f.write(line+'\n')
    fixed_replay=list(bank.values())[:20]
    def evaluate(stage):log(stage=stage,held=score(m,held,a.batch),legacy=score(m,legacy,a.batch),replay=score(m,fixed_replay,a.batch))
    log(stage='start',parameters=sum(p.numel() for p in m.parameters()),source=str(a.resume),held=len(held),bank=len(bank),shadow_only=True)
    evaluate('baseline')
    ip=list(m.input_embedding.parameters())+list(m.base.encoder.parameters())+list(m.heads.parameters());pp=list(m.base.embedding.parameters())+list(m.base.decoder.parameters())+list(m.base.output.parameters())+list(m.concepts.parameters());assert not set(map(id,ip))&set(map(id,pp))
    oi=torch.optim.AdamW(ip,lr=a.lr,foreach=False);op=torch.optim.AdamW(pp,lr=a.lr,foreach=False)
    for epoch in range(1,a.epochs+1):
        selected=[]
        for lang,n in [(0,round(a.examples*.7)),(1,a.examples-round(a.examples*.7))]:
            avail=[item for k,item in pool.items() if k[2]==lang];selected+=rng.sample(avail,min(n,len(avail)))
        for d,s in selected:bank[tuple(ids(d))]=(d,s)
        # Every previously admitted example is rehearsed; held pairs never enter training.
        data=list(bank.values());t=time.monotonic();u=fit(m,oi,data,a.batch,'understanding',rng);v=fit(m,op,data,a.batch,'production',rng)
        log(stage='epoch',epoch=epoch,understanding_loss=u,production_loss=v,bank=len(bank),fi=sum(d['lang']=='fi' for d,s in data),en=sum(d['lang']=='en' for d,s in data),seconds=round(time.monotonic()-t,2));evaluate('evaluation')
        with (a.out/f'epoch_{epoch:03d}.pt').open('xb') as f:torch.save(dict(format=4,width=m.base.width,layers=m.base.layers,weights=m.state_dict(),epoch=epoch),f)
        (a.out/f'bank_{epoch:03d}.json').write_text(json.dumps(data,ensure_ascii=False))
    log(stage='result',publication=False,live_integration=False)
if __name__=='__main__':main()
