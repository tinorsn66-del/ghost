"""Production-only experiment: freeze understanding, retain previous weights."""
import argparse,json,random,time,resource
from pathlib import Path
import torch
from semantic import Semantic,Mega,ids,score,fit,curriculum

def main():
    p=argparse.ArgumentParser();p.add_argument('--resume',type=Path,required=True);p.add_argument('--bank',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--threads',type=int,default=4);p.add_argument('--epochs',type=int,default=5);p.add_argument('--batch',type=int,default=4);a=p.parse_args();torch.set_num_threads(a.threads);torch.manual_seed(42);rng=random.Random(42)
    meta=torch.load(a.resume,map_location='cpu',weights_only=True);assert meta['format']==4
    m=Semantic(Mega(meta['width'],meta['layers']));m.load_state_dict(meta['weights']);del meta
    train,held,new,legacy=curriculum();lp={(d['color'],d['object']) for d,s in legacy};held=[(d,s) for d,s in held if (d['color'],d['object']) not in lp];blocked={(d['color'],d['object']) for d,s in held}
    pool={tuple(ids(d)):(d,s) for d,s in train+new if (d['color'],d['object']) not in blocked};bank={}
    for d,s in legacy:
        pool[tuple(ids(d))]=(d,s)
    for d,s in json.loads(a.bank.read_text()):
        k=tuple(ids(d))
        if k not in pool or pool[k][1]!=s:raise ValueError(f"Invalid replay item: {d!r}")
        bank[k]=(d,s)
    assert bank
    a.out.mkdir(parents=True,exist_ok=False)
    frozen=[m.input_embedding,m.base.encoder,m.heads]
    for mod in frozen:mod.requires_grad_(False)
    import hashlib
    def digest():
        h=hashlib.sha256()
        for mod in frozen:
            for v in mod.state_dict().values():h.update(v.detach().numpy().tobytes())
        return h.hexdigest()
    initial=digest();opt=torch.optim.AdamW([p for p in m.parameters() if p.requires_grad],lr=.0003,foreach=False)
    def log(**r):
        r['rss_peak_mib']=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1);line=json.dumps(r);print(line,flush=True)
        with (a.out/'progress.jsonl').open('a') as f:f.write(line+'\n')
    def evaluate(epoch):log(stage='evaluation',epoch=epoch,held=score(m,held,a.batch),legacy=score(m,legacy,a.batch),bank=score(m,list(bank.values()),a.batch),understanding_unchanged=digest()==initial)
    evaluate(0)
    for e in range(1,a.epochs+1):
        if (Path.home()/'.config/ghost-ai/STOP').exists():raise RuntimeError('external STOP')
        t=time.monotonic();loss=fit(m,opt,list(bank.values()),a.batch,'production',rng);assert digest()==initial
        log(stage='epoch',epoch=e,production_loss=loss,seconds=time.monotonic()-t);evaluate(e)
        with (a.out/f'epoch_{e:03}.pt').open('xb') as f:torch.save(dict(format=4,width=m.base.width,layers=m.base.layers,weights=m.state_dict(),epoch=e),f)
    print('RESULT: production-only offline; no publication or L1 writes',flush=True)
if __name__=='__main__':main()
