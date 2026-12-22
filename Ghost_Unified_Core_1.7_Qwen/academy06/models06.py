"""Offline experimental lexical and sensory school. No live DB or checkpoint writes."""
import argparse,csv,json,random,math,wave,subprocess,tempfile,hashlib,os
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F
ROOT=Path(__file__).resolve().parent
STOP=Path.home()/'.config/ghost-ai/STOP'
def guard():
    if STOP.exists(): raise SystemExit('STOP: training stopped')
def save(p,obj):
    t=p.with_suffix('.tmp');torch.save(obj,t);os.replace(t,p)
def readlex(p):
    with open(p,encoding='utf-8') as f: rows=list(csv.DictReader(f,delimiter='\t'))
    seen=set();out=[]
    for r in rows:
        a,b,c=(r[k].strip().lower() for k in ('fi','en','category'))
        if not a or not b or not c or len(a.encode())>64 or len(b.encode())>64:raise ValueError(r)
        if a in seen:raise ValueError('duplicate Finnish word: '+a)
        seen.add(a);out.append((a,b,c))
    if len(out)<10:raise ValueError('too few entries')
    return out
# Byte spelling encoder + learned concept/category heads + byte decoder, independent extension.
def tokens(s): return [v+3 for v in s.encode('utf-8')]
def pad(ss):return nn.utils.rnn.pad_sequence([torch.tensor([1]+tokens(s)+[2]) for s in ss],batch_first=True)
class Lex(nn.Module):
    def __init__(self,n,c):
        super().__init__();self.emb=nn.Embedding(259,64,padding_idx=0);self.enc=nn.GRU(64,128,batch_first=True);self.concept=nn.Linear(128,n);self.cat=nn.Linear(128,c);self.sem=nn.Embedding(n,128);self.lang=nn.Embedding(2,128);self.dec=nn.GRU(64,128,batch_first=True);self.out=nn.Linear(128,259)
    def read(self,x):
        y,_=self.enc(self.emb(x));h=y[torch.arange(len(x)),x.ne(0).sum(1)-1];return self.concept(h),self.cat(h)
    def write(self,i,l,x):return self.out(self.dec(self.emb(x),(self.sem(i)+self.lang(l))[None])[0])
    @torch.no_grad()
    def generate(self,i,l):
        h=(self.sem(i)+self.lang(l))[None];x=torch.ones((len(i),1),dtype=torch.long);out=[[] for _ in i];done=[False]*len(i)
        for _ in range(66):
            y,h=self.dec(self.emb(x),h);x=self.out(y).argmax(-1)
            for k,t in enumerate(x[:,0].tolist()):
                if done[k]:continue
                if t<3:done[k]=True
                else:out[k].append(t-3)
            if all(done):break
        return [bytes(z).decode('utf-8',errors='replace') for z in out]
def lexical(a,out):
    rows=readlex(a.lexicon);cats=sorted({x[2] for x in rows});m=Lex(len(rows),len(cats));opt=torch.optim.AdamW(m.parameters(),lr=.002);rng=random.Random(606)
    # All concepts must be seen to learn their spelling; held-out presentation variants only.
    data=[(i,l,s,cats.index(c)) for i,(fi,en,c) in enumerate(rows) for l,w in enumerate((fi,en)) for s in (w,w.capitalize(),('Sana: ' if l==0 else 'Word: ')+w)]
    test=[(i,l,('Tämä sana: ' if l==0 else 'This word: ')+w,cats.index(c)) for i,(fi,en,c) in enumerate(rows) for l,w in enumerate((fi,en))]
    for e in range(a.epochs):
        rng.shuffle(data);m.train()
        for start in range(0,len(data),a.batch):
            guard();b=data[start:start+a.batch];i,l,s,c=zip(*b);i,l,c=map(torch.tensor,(i,l,c));x=pad(s);y=pad([rows[j][k] for j,k in zip(i.tolist(),l.tolist())]);p,q=m.read(x);z=m.write(i,l,y[:,:-1]);loss=F.cross_entropy(p,i)+F.cross_entropy(q,c)+F.cross_entropy(z.flatten(0,1),y[:,1:].flatten(),ignore_index=0);opt.zero_grad();loss.backward();opt.step()
        save(out/'lexical.pt',dict(weights=m.state_dict(),rows=rows,categories=cats,epoch=e+1));print(json.dumps(dict(stage='lexical',epoch=e+1,loss=float(loss.detach()))),flush=True)
    m.eval();acc=cat=spell=0
    with torch.no_grad():
        for start in range(0,len(test),a.batch):
            b=test[start:start+a.batch];i,l,s,c=zip(*b);p,q=m.read(pad(s));acc+=int((p.argmax(1)==torch.tensor(i)).sum());cat+=int((q.argmax(1)==torch.tensor(c)).sum());spell+=sum(x==rows[j][k] for x,j,k in zip(m.generate(torch.tensor(i),torch.tensor(l)),i,l))
    return dict(concepts=len(rows),categories=len(cats),test=len(test),held_prompt_recognition=acc,held_prompt_category=cat,known_word_spelling=spell,unseen_word_meaning_test=False)
COLORS=[(220,35,35),(35,90,220),(35,175,65),(225,210,35),(230,230,230),(35,35,35)]
SHAPES=['circle','square','triangle','rectangle']
class Vision(nn.Module):
    def __init__(self):super().__init__();self.net=nn.Sequential(nn.Conv2d(3,16,5,2,2),nn.ReLU(),nn.Conv2d(16,32,3,2,1),nn.ReLU(),nn.Conv2d(32,48,3,2,1),nn.ReLU(),nn.Flatten(),nn.Linear(48*8*8,96),nn.ReLU());self.color=nn.Linear(96,6);self.shape=nn.Linear(96,4)
    def forward(self,x):h=self.net(x);return self.color(h),self.shape(h)
def picture(r):
    from PIL import Image,ImageDraw
    import numpy as np
    c=r.randrange(6);s=r.randrange(4);bg=r.randint(100,160);im=Image.new('RGB',(64,64),(bg,)*3);d=ImageDraw.Draw(im);x,y=r.randint(3,22),r.randint(3,22);w=r.randint(19,38);h=w if s!=3 else max(10,w//2);rgb=tuple(max(0,min(255,v+r.randint(-18,18))) for v in COLORS[c]);box=(x,y,x+w,y+h)
    if s==0:d.ellipse(box,fill=rgb)
    elif s==2:d.polygon([(x+w//2,y),(x,y+h),(x+w,y+h)],fill=rgb)
    else:d.rectangle(box,fill=rgb)
    return torch.from_numpy(np.array(im).copy()).permute(2,0,1).float()/255,c,s
def vision(a,out):
    m=Vision();opt=torch.optim.AdamW(m.parameters(),lr=.002);r=random.Random(610)
    for e in range(a.epochs):
        for start in range(0,a.examples,a.batch):
            guard();b=[picture(r) for _ in range(min(a.batch,a.examples-start))];x,c,s=zip(*b);p,q=m(torch.stack(x));loss=F.cross_entropy(p,torch.tensor(c))+F.cross_entropy(q,torch.tensor(s));opt.zero_grad();loss.backward();opt.step()
        save(out/'vision.pt',dict(weights=m.state_dict(),colors=COLORS,shapes=SHAPES,epoch=e+1));print('vision epoch',e+1,float(loss.detach()),flush=True)
    r=random.Random(999610);b=[picture(r) for _ in range(a.test)];x,c,s=zip(*b);m.eval()
    with torch.no_grad():p,q=m(torch.stack(x));cc=p.argmax(1)==torch.tensor(c);ss=q.argmax(1)==torch.tensor(s)
    return dict(n=a.test,color=int(cc.sum()),shape=int(ss.sum()),both=int((cc&ss).sum()),synthetic_only=True)
# Isolated-word classifier. Real mono 16 kHz PCM WAV required; split by speaker.
class Audio(nn.Module):
    def __init__(self,n):super().__init__();self.net=nn.Sequential(nn.Conv2d(1,16,5,2,2),nn.ReLU(),nn.Conv2d(16,32,3,2,1),nn.ReLU(),nn.AdaptiveAvgPool2d((8,8)),nn.Flatten(),nn.Linear(2048,128),nn.ReLU(),nn.Linear(128,n))
    def forward(self,x):return self.net(x)
def audiofeat(p):
    import numpy as np
    with wave.open(str(p),'rb') as f:
        if (f.getnchannels(),f.getsampwidth(),f.getframerate())!=(1,2,16000):raise ValueError('need mono PCM16 16000Hz: '+str(p))
        if not 1600<=f.getnframes()<=32000:raise ValueError('need 0.1–2 seconds: '+str(p))
        y=torch.from_numpy(np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').copy()).float()/32768
    y=F.pad(y,(0,32000-len(y)));z=torch.stft(y,400,hop_length=160,window=torch.hann_window(400),return_complex=True).abs().log1p();return z[None]
def audio(a,out):
    if not a.recordings:raise ValueError('--recordings TSV required: path,word,speaker,split')
    with a.recordings.open(encoding='utf-8') as f:rows=list(csv.DictReader(f,delimiter='\t'))
    train=[x for x in rows if x['split']=='train'];test=[x for x in rows if x['split']=='test'];words=sorted({x['word'] for x in train});assert train and test and len(words)>1 and not ({x['speaker'] for x in train}&{x['speaker'] for x in test});assert {x['word'] for x in test}<=set(words)
    paths=[(a.recordings.parent/x['path']).resolve() for x in train+test];assert len(set(paths))==len(paths);hashes=[hashlib.sha256(p.read_bytes()).digest() for p in paths];assert not set(hashes[:len(train)])&set(hashes[len(train):]);m=Audio(len(words));opt=torch.optim.AdamW(m.parameters(),lr=.001);rng=random.Random(611)
    def batch(rows):return torch.stack([audiofeat(a.recordings.parent/x['path']) for x in rows]),torch.tensor([words.index(x['word']) for x in rows])
    for e in range(a.epochs):
        rng.shuffle(train)
        for k in range(0,len(train),a.batch):
            guard();x,y=batch(train[k:k+a.batch]);loss=F.cross_entropy(m(x),y);opt.zero_grad();loss.backward();opt.step()
        save(out/'audio.pt',dict(weights=m.state_dict(),words=words,epoch=e+1));print('audio epoch',e+1,float(loss.detach()),flush=True)
    m.eval();correct=0
    with torch.no_grad():
        for k in range(0,len(test),a.batch):x,y=batch(test[k:k+a.batch]);correct+=int((m(x).argmax(1)==y).sum())
    return dict(n=len(test),correct=correct,words=len(words),speaker_disjoint=True,continuous_speech=False)
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['lexical','vision','audio']);p.add_argument('--out',type=Path,required=True);p.add_argument('--lexicon',type=Path,default=ROOT/'lexicon.tsv');p.add_argument('--recordings',type=Path);p.add_argument('--epochs',type=int,default=20);p.add_argument('--batch',type=int,default=16);p.add_argument('--threads',type=int,default=4);p.add_argument('--examples',type=int,default=2000);p.add_argument('--test',type=int,default=240);a=p.parse_args();assert 1<=a.threads<=12 and 1<=a.batch<=64 and 1<=a.epochs<=200 and a.examples>0 and 1<=a.test<=2000;guard();torch.set_num_threads(a.threads);torch.manual_seed(606);a.out.mkdir(parents=True,exist_ok=False);r=globals()[a.stage](a,a.out);r.update(stage=a.stage,publication=False,live_integration=False);(a.out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False))
if __name__=='__main__':main()
