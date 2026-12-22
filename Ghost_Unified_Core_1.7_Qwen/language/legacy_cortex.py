"""Experimental CPU language extension; never publishes or commits text."""
import json
import threading
from pathlib import Path
import torch
from torch import nn

PAD, BOS, EOS = 256, 257, 258
N = 259
MAX_IN, MAX_OUT = 4096, 256

def packet_bytes(decision):
    if not isinstance(decision, dict) or not isinstance(decision.get('kind'), str):
        raise ValueError('L1 decision required')
    if decision['kind'] == 'stored_only':
        raise ValueError('L1 has no semantic decision')
    if len(decision) > 40:
        raise ValueError('too many fields')
    # Event identifiers are transport metadata, not semantic content.
    content = {k:v for k,v in decision.items() if k not in ('trigger_event','decision_key','evidence')}
    raw = json.dumps(content, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')
    if len(raw) > MAX_IN:
        raise ValueError('decision too large')
    return list(raw) + [EOS]

def target_bytes(text):
    if not isinstance(text,str) or not text.strip(): raise ValueError('empty teaching text')
    data = list(text.encode('utf-8'))
    if len(data) > MAX_OUT: raise ValueError('teaching text too long')
    return data + [EOS]

class LanguageCortex(nn.Module):
    def __init__(self, width=96):
        super().__init__()
        self.width = width
        self.embedding = nn.Embedding(N, width, padding_idx=PAD)
        self.encoder = nn.GRU(width, width, batch_first=True)
        self.decoder = nn.GRU(width, width, batch_first=True)
        self.output = nn.Linear(width, N)
        self.examples_seen = 0

    def encode(self, values):
        x = torch.tensor([values], dtype=torch.long)
        return self.encoder(self.embedding(x))[1]

    def fit_pairs(self, pairs, epochs=100, lr=0.008):
        if not pairs or len(pairs)>256 or not 1<=epochs<=1000: raise ValueError('bounded training batch required')
        data = [(packet_bytes(p),target_bytes(t)) for p,t in pairs]
        optimizer = torch.optim.Adam(self.parameters(),lr=lr)
        self.train()
        for _ in range(epochs):
            for x,y in data:
                optimizer.zero_grad(set_to_none=True)
                decoder_in = torch.tensor([[BOS]+y[:-1]],dtype=torch.long)
                logits = self.output(self.decoder(self.embedding(decoder_in),self.encode(x))[0])
                loss = nn.functional.cross_entropy(logits[0],torch.tensor(y))
                if not torch.isfinite(loss): raise RuntimeError('nonfinite loss')
                loss.backward(); nn.utils.clip_grad_norm_(self.parameters(),1.0); optimizer.step()
        self.examples_seen += len(data)
        self.eval()
        return float(loss.detach())

    @torch.inference_mode()
    def candidate(self, decision):
        x = packet_bytes(decision)
        if not self.examples_seen: return None
        self.eval(); state = self.encode(x); token = BOS; result = []
        for _ in range(MAX_OUT+1):
            out,state = self.decoder(self.embedding(torch.tensor([[token]])),state)
            token = int(self.output(out)[0,0].argmax())
            if token == EOS:
                try: return bytes(result).decode('utf-8') or None
                except UnicodeDecodeError: return None
            if not 0<=token<256: return None
            result.append(token)
        return None

    def save_new(self, path):
        path = Path(path)
        with path.open('xb') as f:
            torch.save({'format':1,'width':self.width,'examples_seen':self.examples_seen,'weights':self.state_dict()},f)

    @classmethod
    def load(cls, path):
        d = torch.load(path,map_location='cpu',weights_only=True)
        if d['format']!=1 or d['width']!=96 or type(d['examples_seen']) is not int or d['examples_seen']<0: raise ValueError('invalid checkpoint')
        model=cls(d['width']); model.load_state_dict(d['weights']); model.examples_seen=d['examples_seen']; model.eval(); return model

class ShadowCortex:
    """Implements Recovery 5.1 Dialogue's model protocol; never returns a reply."""
    def __init__(self, network):
        self.network=network; self.last=None; self.lock=threading.Lock()
    def generate(self, job):
        decision=job.get('decision')
        if not isinstance(decision,dict): return None
        # Events need a communication act already authorised by L1.
        if job.get('mode') not in ('user','event'): return None
        if job['mode']=='event' and decision.get('act')!='communicate': return None
        try:
            packet_bytes(decision)
        except (ValueError,TypeError): return None
        with self.lock:
            candidate=self.network.candidate(decision)
            self.last={'trigger_id':job.get('id'),'candidate':candidate,'status':'shadow_only_unverified'}
        # Dialogue.tick commits and emits only non-None returns. No feedback into L1.
        return None
