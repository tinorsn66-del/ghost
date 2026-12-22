"""Experimental append-only evidence ledger. No source reliability is learned here.
Confidence is a model estimate, not a guarantee or a neural activation.
"""
import json, math, os
from pathlib import Path

class Ledger:
    def __init__(self,path):
        self.path=Path(path); self.events={}; self.claims={}; self.evidence={}; self.access={}
        if self.path.exists():
            with self.path.open(encoding='utf-8') as f:
                for line in f: self._apply(json.loads(line))
    def _apply(self,e):
        eid=e['id']; typ=e['type']; c=e['claim']
        if eid in self.events:
            if self.events[eid]!=e: raise ValueError('event ID collision')
            return False
        if typ=='claim':
            if c in self.claims: raise ValueError('claim already exists')
            if not isinstance(e['text'],str) or not e['text']: raise ValueError('claim text')
            self.claims[c]=e; self.evidence[c]=[]; self.access[c]='unknown'
        elif typ=='evidence':
            if c not in self.claims: raise ValueError('unknown claim')
            if e['direction'] not in (-1,1) or not .5<=e['reliability']<1 or not e['group']: raise ValueError('evidence fields')
            self.evidence[c].append(e)
        elif typ=='access':
            if c not in self.claims or e['availability'] not in ('unknown','available','unavailable'): raise ValueError('availability')
            self.access[c]=e['availability']
        elif typ=='recall':
            if c not in self.claims: raise ValueError('unknown claim')
        else: raise ValueError('event type')
        self.events[eid]=e; return True
    def add(self,e):
        # Single-writer diagnostic; events are validated then appended and flushed.
        e=json.loads(json.dumps(e,allow_nan=False))
        if not self._apply(e): return False
        with self.path.open('a',encoding='utf-8') as f:
            f.write(json.dumps(e,ensure_ascii=False,allow_nan=False)+'\n');f.flush();os.fsync(f.fileno())
        return True
    def claim(self,c,text,origin='hypothesis',metadata=None):
        self.add(dict(id='claim:'+c,type='claim',claim=c,text=text,origin=origin,metadata=metadata or {}))
    def observe(self,c,eid,group,direction,reliability,source):
        self.add(dict(id=eid,type='evidence',claim=c,group=group,direction=direction,reliability=reliability,source=source))
    def availability(self,c,eid,value):
        self.add(dict(id=eid,type='access',claim=c,availability=value))
    def recall(self,c,eid):
        self.add(dict(id=eid,type='recall',claim=c))
    def state(self,c):
        groups={}
        for e in self.evidence[c]: groups.setdefault(e['group'],[]).append(e)
        plus=[];minus=[]; conflicts=[]
        for g,ev in groups.items():
            dirs={x['direction'] for x in ev}
            if len(dirs)>1: conflicts.append(g);continue
            # Repeated claims from same provenance cannot add independent evidence.
            # Conservative: weakest reliability in a provenance group.
            r=min(x['reliability'] for x in ev)
            if r>.5: (plus if 1 in dirs else minus).append(r)
        logodds=sum(math.log(r/(1-r)) for r in plus)-sum(math.log(r/(1-r)) for r in minus)
        p=1/(1+math.exp(-max(-60,min(60,logodds))))
        if conflicts or (plus and minus): status='contradictory'
        elif p>=.97 and sum(r>=.9 for r in plus)>=2: status='supported_high'
        elif p<=.03 and sum(r>=.9 for r in minus)>=2: status='refuted_high'
        elif p>=.8: status='probable'
        elif p<=.2: status='unlikely'
        else: status='uncertain'
        return dict(claim=c,confidence=p,status=status,verifiability=self.access[c],origin=self.claims[c]['origin'],positive_groups=len(plus),negative_groups=len(minus),conflicting_groups=conflicts,events=len(self.evidence[c]))
