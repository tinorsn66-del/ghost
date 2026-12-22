"""Large vocabulary and sentence practice: offline candidate copied from day 05 decoder.
Never writes the source checkpoint or live memory. This is a byte language-model
exercise, not evidence of understanding or a deployable identity interface.
"""
import argparse, csv, hashlib, json, random, re, os
from pathlib import Path
import torch
from torch import nn
from school5 import Dialogue,Mega,BOS,EOS,PAD,target_bytes
from academy06 import guard,save

def load_lines(files,kotus):
    seen=set()
    for p in files:
        with p.open(encoding='utf-8-sig') as f:
            for line in f:
                s=' '.join(line.split())
                if 2<=len(s.encode())<=240 and s not in seen:seen.add(s);yield s
    if kotus:
        with kotus.open(encoding='utf-8-sig') as f:
            for line in f:
                fields=line.rstrip('\r\n').split('\t')
                if len(fields)<2:raise ValueError('Kotus: expected tab-separated data; inspect source format')
                w=fields[0].strip()
                if w.lower() in ('hakusana','sana') or not w or '100' in fields[-1].split(', '):continue
                if 2<=len(w.encode())<=240 and w not in seen:seen.add(w);yield w

def main():
    p=argparse.ArgumentParser();p.add_argument('--resume',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--text',type=Path,nargs='*',default=[]);p.add_argument('--kotus',type=Path);p.add_argument('--epochs',type=int,default=5);p.add_argument('--examples',type=int,default=10000);p.add_argument('--batch',type=int,default=4);p.add_argument('--threads',type=int,default=4);a=p.parse_args();assert 1<=a.threads<=12 and 1<=a.batch<=8 and a.epochs>0 and a.examples>0;guard();torch.set_num_threads(a.threads);torch.manual_seed(606)
    rows=list(load_lines(a.text,a.kotus));assert len(rows)>=100,'need at least 100 distinct lines';random.Random(606).shuffle(rows);n=min(1000,max(10,len(rows)//20));test=rows[:n];train=rows[n:];assert train
    meta=torch.load(a.resume,map_location='cpu',weights_only=True);assert meta['format']==7;m=Dialogue(Mega(meta['width'],meta['layers']));m.load_state_dict(meta['weights'],strict=True);width,layers=meta['width'],meta['layers'];del meta
    # Decoder copy only; all original weights remain in day05 on disk.
    dec=m.base.decoder;emb=m.base.embedding;out=m.base.output;del m
    opt=torch.optim.AdamW([*dec.parameters(),*emb.parameters(),*out.parameters()],lr=0.00005,foreach=False);a.out.mkdir(parents=True,exist_ok=False)
    def loss_fn(lines):
        y=[torch.tensor(target_bytes(s)) for s in lines];target=nn.utils.rnn.pad_sequence(y,batch_first=True,padding_value=PAD);x=nn.utils.rnn.pad_sequence([torch.cat([torch.tensor([BOS]),z[:-1]]) for z in y],batch_first=True,padding_value=PAD);z=out(dec(emb(x))[0]);loss=nn.functional.cross_entropy(z.flatten(0,1),target.flatten(),ignore_index=PAD,reduction='sum');return loss,int(target.ne(PAD).sum())
    def exam():
        total=count=0
        with torch.no_grad():
            for k in range(0,len(test),a.batch):l,n=loss_fn(test[k:k+a.batch]);total+=float(l);count+=n
        return total/count
    def log(**r):
        print(json.dumps(r),flush=True)
        with (a.out/'progress.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
    log(stage='start',train_lines=len(train),test_lines=len(test),distinct_surface_words=len(set(re.findall(r'[^\W\d_]+',' '.join(rows).lower()))),heldout_byte_loss=exam(),publication=False)
    for e in range(a.epochs):
        lesson=[train[(e*a.examples+j)%len(train)] for j in range(min(a.examples,len(train)))];total=count=0
        for k in range(0,len(lesson),a.batch):
            guard();opt.zero_grad(set_to_none=True);l,n=loss_fn(lesson[k:k+a.batch]);(l/n).backward();nn.utils.clip_grad_norm_([p for g in opt.param_groups for p in g['params']],1.,error_if_nonfinite=True);opt.step();total+=float(l.detach());count+=n
        save(a.out/'corpus_decoder.pt',dict(width=width,layers=layers,decoder=dec.state_dict(),embedding=emb.state_dict(),output=out.state_dict(),epoch=e+1,source_format=7));log(stage='epoch',epoch=e+1,byte_loss=total/count,publication=False)
    log(stage='final',heldout_byte_loss=exam(),publication=False,live_integration=False)
if __name__=='__main__':main()
