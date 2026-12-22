"""CPU-only experimental bidirectional language area; no live writes or publishing."""
import json, os, random
from pathlib import Path
import torch
from torch import nn
from legacy_cortex import packet_bytes, target_bytes, PAD, BOS, EOS, N, ShadowCortex

class Mega(nn.Module):
    def __init__(self,width=1440,layers=2):
        super().__init__(); self.width=width; self.layers=layers; self.examples_seen=0
        self.embedding=nn.Embedding(N+2,width,padding_idx=PAD)
        self.encoder=nn.GRU(width,width,layers,batch_first=True)
        self.decoder=nn.GRU(width,width,layers,batch_first=True)
        self.output=nn.Linear(width,N)
    def encode(self,x,direction):
        return self.encoder(self.embedding(torch.tensor([[N+direction]+x],dtype=torch.long)))[1]
    def forward(self,x,y,direction):
        state=self.encode(x,direction)
        return self.output(self.decoder(self.embedding(torch.tensor([[BOS]+y[:-1]],dtype=torch.long)),state)[0])[0]
    def fit_pairs(self,pairs,epochs=1,lr=0.001,replay=(),seed=42):
        if not 1<=epochs<=1000 or not pairs or len(pairs)+len(replay)>512: raise ValueError('bounded training required')
        data=[(packet_bytes(p),target_bytes(t)) for p,t in [*pairs,*replay]]
        opt=torch.optim.AdamW(self.parameters(),lr=lr,foreach=False)
        rng=random.Random(seed); self.train()
        for _ in range(epochs):
            rng.shuffle(data)
            for x,y in data:
                for a,b,d in [(x,y,0),(y,x,1)]:
                    opt.zero_grad(set_to_none=True)
                    loss=nn.functional.cross_entropy(self(a,b,d),torch.tensor(b))
                    if not torch.isfinite(loss): raise RuntimeError('nonfinite loss')
                    loss.backward(); nn.utils.clip_grad_norm_(self.parameters(),1.,error_if_nonfinite=True); opt.step()
        self.examples_seen+=len(pairs); self.eval(); return float(loss.detach())
    @torch.inference_mode()
    def decode(self,x,direction,limit):
        if not self.examples_seen:return None
        self.eval(); state=self.encode(x,direction); token=BOS; result=[]
        for _ in range(limit+1):
            out,state=self.decoder(self.embedding(torch.tensor([[token]])),state)
            token=int(self.output(out)[0,0].argmax())
            if token==EOS:
                try:return bytes(result).decode('utf-8') or None
                except UnicodeDecodeError:return None
            if not 0<=token<256:return None
            result.append(token)
        return None
    def candidate(self,decision):return self.decode(packet_bytes(decision),0,256)
    def interpret(self,text):
        raw=self.decode(target_bytes(text),1,512)
        if raw is None:return None
        try:
            value=json.loads(raw); packet_bytes(value); return value
        except (ValueError,TypeError):return None
    def save_new(self,path):
        with Path(path).open('xb') as f:torch.save(dict(format=2,width=self.width,layers=self.layers,examples_seen=self.examples_seen,weights=self.state_dict()),f)
    @classmethod
    def load(cls,path):
        d=torch.load(path,map_location='cpu',weights_only=True)
        if d['format']!=2 or d['width'] not in (64,1440) or d['layers']!=2 or type(d['examples_seen']) is not int or d['examples_seen']<0:raise ValueError('invalid checkpoint')
        m=cls(d['width'],d['layers']);m.load_state_dict(d['weights']);m.examples_seen=d['examples_seen'];m.eval();return m
