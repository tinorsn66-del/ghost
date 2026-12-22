"""CPU-only local extensions. No identity, no autonomous publishing, no training."""
from pathlib import Path
import sys,io,threading,math
import torch
from torch import nn
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'academy06'))
from models06 import Lex,Vision,pad,COLORS,SHAPES
from legacy_cortex import BOS,EOS
class Academy06:
    def __init__(self,root):
        root=Path(root);self.lock=threading.RLock()
        def load(p):return torch.load(root/p,map_location='cpu',weights_only=True)
        x=load('sanasto/lexical.pt');self.rows=x['rows'];self.categories=x['categories'];self.lex=Lex(len(self.rows),len(self.categories));self.lex.load_state_dict(x['weights'],strict=True);self.lex.eval().requires_grad_(False)
        x=load('nako/vision.pt');assert x['colors']==COLORS and x['shapes']==SHAPES;self.vision=Vision();self.vision.load_state_dict(x['weights'],strict=True);self.vision.eval().requires_grad_(False)
        x=load('korpus/corpus_decoder.pt');assert x['source_format']==7 and x['epoch']==12
        self.emb=nn.Embedding(261,x['width'],padding_idx=256);self.dec=nn.GRU(x['width'],x['width'],x['layers'],batch_first=True);self.out=nn.Linear(x['width'],259)
        for model,key in ((self.emb,'embedding'),(self.dec,'decoder'),(self.out,'output')):model.load_state_dict(x[key],strict=True);model.eval().requires_grad_(False)
        self.lookup={}
        for i,row in enumerate(self.rows):
            for lang,w in enumerate(row[:2]):self.lookup.setdefault(w.casefold(),[]).append((i,lang))
    @torch.inference_mode()
    def lexical(self,word):
        word=word.strip().casefold();matches=self.lookup.get(word,[])
        if len(matches)!=1:return None
        i,l=matches[0];j=1-l
        with self.lock:
            p,q=self.lex.read(pad([word]));generated=self.lex.generate(torch.tensor([i]),torch.tensor([j]))[0]
        if p.argmax(1).item()!=i or q.argmax(1).item()!=self.categories.index(self.rows[i][2]) or generated!=self.rows[i][j]:return None
        return {'word':word,'translation':generated,'category':self.rows[i][2],'source':'academy06 known lexicon; verified against training vocabulary'}
    @torch.inference_mode()
    def complete(self,prefix):
        raw=prefix.encode('utf-8');assert 1<=len(raw)<=120
        with self.lock:
            y,h=self.dec(self.emb(torch.tensor([[BOS,*raw]])));result=[]
            for _ in range(64):
                t=int(self.out(y[:,-1]).argmax(-1).item())
                if t==EOS or t>=256:break
                result.append(t);y,h=self.dec(self.emb(torch.tensor([[t]])),h)
        return bytes(result).decode('utf-8',errors='replace')
    @torch.inference_mode()
    def interpret(self,kind,raw):
        if kind!='image':return None
        from PIL import Image
        import numpy as np
        with Image.open(io.BytesIO(raw)) as im:
            if im.width*im.height>4000000:raise ValueError('image dimensions')
            x=torch.from_numpy(np.array(im.convert('RGB').resize((64,64))).copy()).permute(2,0,1).float()[None]/255
        if float(x.std(dim=(2,3)).max())<.025:
            return {'description':'Kokeellinen näköalue: kuva on lähes tasavärinen; muotoa ei arvioida.','labels':[],'model':'academy06-vision-synthetic-v1'}
        with self.lock:p,q=self.vision(x);p=p.softmax(1)[0];q=q.softmax(1)[0]
        c,s=int(p.argmax()),int(q.argmax());colors=['punainen','sininen','vihreä','keltainen','valkoinen','musta'];shapes=['ympyrä','neliö','kolmio','suorakulmio']
        # Closed-set synthetic classifier, cannot establish real objects or calibrated confidence.
        description='Kokeellinen, synteettisillä kuvilla opetettu värin ja muodon arvio: '
        description+=(f'{colors[c]} / {shapes[s]}' if min(float(p[c]),float(q[s]))>=.8 else 'ei riittävän vahvaa luokkaehdotusta')
        description+='; oikean kamerakuvan tunnistusta ei ole varmennettu.'
        return {'description':description,'labels':[],'model':'academy06-vision-synthetic-v1'}
