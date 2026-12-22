"""Experimental addressed transport; no claim of independent semantic thought.
Physical groups remain unchanged. Logical addresses use five base-16 symbols.
Calibration is ephemeral, and never modifies the original GPU or language weights.
"""
import math, random, time
from semantic_transport import validate_readout, SYMBOL_GROUPS, MIN_DELTA, MIN_MARGIN

CAPACITY=1<<20
INITIAL=4096
ALPHABET=SYMBOL_GROUPS[:16]

def encode_address(address):
    if type(address) is not int or not 0<=address<CAPACITY: raise ValueError('address out of range')
    return [(address>>shift)&15 for shift in (16,12,8,4,0)]

def decode_address(digits):
    if len(digits)!=5 or any(type(d) is not int or not 0<=d<16 for d in digits): raise ValueError('invalid address')
    out=0
    for d in digits: out=(out<<4)|d
    return out

def delta(s):
    r=validate_readout(s)
    return [b-a for a,b in zip(r['pre'],r['post'])]

class Bridge:
    def __init__(self):
        self.prototypes={}; self.ready=False; self.active=INITIAL
    def read(self,s):
        x=delta(s); ranking=sorted(range(len(x)),key=x.__getitem__,reverse=True)
        g,h=ranking[:2]
        if g not in ALPHABET or x[g]<MIN_DELTA or x[g]-x[h]<MIN_MARGIN: return None
        if len(self.prototypes)!=16: return None
        norm=math.sqrt(sum(v*v for v in x))
        if not norm:return None
        scores=sorted(((sum(a*b for a,b in zip(x,p))/norm,i) for i,p in self.prototypes.items()),reverse=True)
        if scores[0][1]!=ALPHABET.index(g) or scores[0][0]<.60 or scores[0][0]-scores[1][0]<.10:return None
        return scores[0][1]
    def calibrate(self,worker,stop=lambda:None):
        self.ready=False;self.prototypes={};acc={i:[] for i in range(16)}
        order=list(range(16))*2;random.Random(151).shuffle(order)
        for i in order:
            stop();_,s=worker.pulse(ALPHABET[i]);x=delta(s);acc[i].append(x)
        for i,rows in acc.items():
            v=[sum(col)/len(rows) for col in zip(*rows)];n=math.sqrt(sum(a*a for a in v))
            if not n:return {'ready':False,'reason':'zero calibration response'}
            self.prototypes[i]=[a/n for a in v]
        trials=[(i,False) for i in range(16)]+[(i,True) for i in range(0,16,2)]
        random.Random(152).shuffle(trials);correct=0
        for i,sham in trials:
            stop();_,s=worker.pulse(ALPHABET[i],amplitude=0. if sham else .025)
            result=self.read(s);correct+=int(result==(None if sham else i))
        self.ready=correct==len(trials)
        return {'ready':self.ready,'correct':correct,'total':len(trials),'physical_symbols':16,'active_address_space':self.active,'maximum_address_space':CAPACITY,'scope':'calibrated stimulus transport only'}
    def expand(self,n):
        if type(n) is not int or not INITIAL<=n<=CAPACITY:raise ValueError('invalid address space')
        self.active=n
    def transfer(self,worker,address,stop=lambda:None):
        if not self.ready:raise RuntimeError('calibration required')
        if type(address) is not int or not 0<=address<self.active:raise ValueError('inactive address')
        received=[];last_ack=-1;last_cycle=-1
        for digit in encode_address(address):
            stop();before,s=worker.pulse(ALPHABET[digit]);r=validate_readout(s)
            if r['start']<max(last_cycle,before['cycle']) or s['ack']<=max(last_ack,before['ack']) or not 0<=time.time()-s['wall_time']<=120:raise ValueError('stale receipt')
            last_ack=s['ack'];last_cycle=s['cycle'];v=self.read(s)
            if v is None or s['group']!=ALPHABET[v]:return {'verified':False,'decoded':None}
            received.append(v)
        got=decode_address(received)
        return {'verified':got==address,'decoded':got,'requested':address,'pulses':5,'scope':'logical address, not thought'}
