"""Offline shadow-only curriculum; checkpoint-compatible with Mega 0.2."""
import argparse, json, random, time, resource, hashlib, os
from pathlib import Path
import torch
from torch import nn
from mega import Mega, packet_bytes, target_bytes, ShadowCortex
COLORS=[('punainen','red'),('sininen','blue'),('vihreä','green'),('keltainen','yellow'),('valkoinen','white'),('musta','black'),('oranssi','orange'),('harmaa','gray'),('ruskea','brown'),('violetti','purple')]
OBJECTS=[('pallo','ball'),('auto','car'),('kirja','book'),('kuppi','cup'),('tuoli','chair'),('pöytä','table'),('ovi','door'),('omena','apple'),('kivi','stone'),('laatikko','box')]
def curriculum():
    train,held,new=[],[],[]
    for i,c in enumerate(COLORS):
        for j,o in enumerate(OBJECTS):
            for k,lang in enumerate(('fi','en')):
                d=dict(kind='describe',lang=lang,color=c[0],object=o[0]); s=f'{c[k]} {o[k]}'
                dest=new if i==9 else held if (i+j)%7==3 else train
                dest.append((d,s))
    legacy=[(dict(kind='describe',color=c,object=o),f'{c} {o}') for c,o in [('punainen','pallo'),('punainen','auto'),('sininen','pallo'),('sininen','auto'),('vihreä','pallo'),('keltainen','pallo')]]
    return train,held,new,legacy

def score(net,items):
    a=b=both=0
    for d,s in items:
        x=net.candidate(d)==s; y=net.interpret(s)==d
        a+=x;b+=y;both+=x and y
    return dict(n=len(items),production=a,interpretation=b,both=both)

def train_epoch(net, opt, items, rng):
    net.train(); total=0.; count=0
    data=list(items);rng.shuffle(data)
    for p,s in data:
        x,y=packet_bytes(p),target_bytes(s)
        for a,b,d in [(x,y,0),(y,x,1)]:
            opt.zero_grad(set_to_none=True)
            loss=nn.functional.cross_entropy(net(a,b,d),torch.tensor(b))
            if not torch.isfinite(loss):raise RuntimeError('nonfinite loss')
            loss.backward();nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True);opt.step()
            total+=float(loss.detach());count+=1
    net.examples_seen+=len(data);net.eval();return total/count

def sample(items,n,rng):
    fi=[p for p in items if p[0].get('lang')=='fi']; en=[p for p in items if p[0].get('lang')=='en']; nf=round(n*.7);ne=n-nf
    return rng.sample(fi,min(nf,len(fi)))+rng.sample(en,min(ne,len(en)))

def main():
    p=argparse.ArgumentParser();p.add_argument('--resume',type=Path);p.add_argument('--small',action='store_true');p.add_argument('--threads',type=int,default=4);p.add_argument('--epochs',type=int,default=3);p.add_argument('--examples',type=int,default=20);p.add_argument('--replay-epochs',type=int,default=2);p.add_argument('--lr',type=float,default=.0001);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if not (1<=a.threads<=12 and 1<=a.epochs<=1000 and 4<=a.examples<=100 and 0<=a.replay_epochs<=100 and 0<a.lr<=.01):p.error('invalid settings')
    if a.small and a.resume:p.error('small and resume mutually exclusive')
    if not a.small and not a.resume:p.error('full run requires existing checkpoint; no accidental reset')
    a.out.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(a.threads);torch.manual_seed(42);rng=random.Random(42)
    net=Mega.load(a.resume) if a.resume else Mega(64)
    if not a.small and net.width!=1440:raise ValueError('full checkpoint required')
    train,held,new,legacy=curriculum()
    assert not {s for _,s in train}&{s for _,s in held+new}
    # Fixed evaluation: same samples before and after each stage. Legacy uses original schema.
    eval_train=sample(train,12,random.Random(11));eval_held=sample(held,10,random.Random(12));eval_new=sample(new,6,random.Random(13))
    def log(**row):
        row['rss_peak_mib']=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1)
        line=json.dumps(row,ensure_ascii=False);print(line,flush=True)
        with (a.out/'progress.jsonl').open('a') as f:f.write(line+'\n')
    def evaluate(stage):
        results={k:score(net,v) for k,v in [('train_pool_sample',eval_train),('held_out',eval_held),('new_color',eval_new),('legacy',legacy)]};log(stage=stage,**results);return results
    log(stage='start',parameters=sum(x.numel() for x in net.parameters()),source=str(a.resume),train_pool=len(train),held_out=len(held),new_pool=len(new),lr=a.lr)
    if not net.examples_seen:assert net.candidate(train[0][0]) is None
    baseline=evaluate('baseline');opt=torch.optim.AdamW(net.parameters(),lr=a.lr,foreach=False)
    bank={}
    for epoch in range(1,a.epochs+1):
        selected=sample(train,a.examples,rng)
        for d,s in selected:bank[s]=(d,s)
        # Legacy examples have distinct schema and are explicitly rehearsed.
        t=time.monotonic();loss=train_epoch(net,opt,selected+legacy,rng);log(stage='academy',epoch=epoch,mean_loss=loss,seconds=round(time.monotonic()-t,2),bank=len(bank),fi=sum(d['lang']=='fi' for d,s in selected),en=sum(d['lang']=='en' for d,s in selected))
    before=evaluate('before_replay');net.save_new(a.out/'academy.pt')
    for epoch in range(1,a.replay_epochs+1):
        selected=sample(list(bank.values()),a.examples,rng)+eval_new+legacy
        t=time.monotonic();loss=train_epoch(net,opt,selected,rng);log(stage='replay',epoch=epoch,mean_loss=loss,seconds=round(time.monotonic()-t,2))
    after=evaluate('after_replay')
    shadow=ShadowCortex(net);assert shadow.generate({'mode':'user','decision':train[0][0]}) is None
    net.save_new(a.out/'final.pt')
    (a.out/'replay_bank.json').write_text(json.dumps(list(bank.values())+legacy+eval_new,ensure_ascii=False,indent=2))
    log(stage='result',old_both_before=before['train_pool_sample']['both'],old_both_after=after['train_pool_sample']['both'],held_both=after['held_out']['both'],new_both=after['new_color']['both'],shadow_only=True,publication=False)
if __name__=='__main__':main()
