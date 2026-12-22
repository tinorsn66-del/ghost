"""RC6: evidence-driven internal memory replay with signed recurrent dynamics.
Internal activation is not an observation. No generated hypothesis trains the network.
All writes belong to the L1 owner transaction. SQLite is the shared L2 store.
"""
import hashlib, json, math
from collections import defaultdict, deque

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def sigmoid(x):
    return 1/(1+math.exp(-max(-40,min(40,x))))

class PlasticNetwork:
    BASELINE = .10
    ACTIVE_EPS = .02  # telemetry threshold, not a cognitive gate
    def __init__(self,db):
        self.db=db
        db.executescript('''
        CREATE TABLE IF NOT EXISTS rc4_unit(name TEXT PRIMARY KEY,activation REAL NOT NULL DEFAULT 0,seen INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS rc4_link(src TEXT,dst TEXT,weight REAL NOT NULL,n INTEGER NOT NULL,PRIMARY KEY(src,dst));
        CREATE TABLE IF NOT EXISTS rc4_evidence(src TEXT,dst TEXT,eid INTEGER,PRIMARY KEY(src,dst,eid));
        CREATE INDEX IF NOT EXISTS rc4_evidence_src ON rc4_evidence(src,dst);
        CREATE TABLE IF NOT EXISTS rc4_input(eid INTEGER PRIMARY KEY,features TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS rc4_head(src TEXT,dst TEXT,weight REAL NOT NULL,n INTEGER NOT NULL,PRIMARY KEY(src,dst));
        CREATE TABLE IF NOT EXISTS rc4_samples(eid INTEGER PRIMARY KEY,previous TEXT,actual TEXT,loss REAL,baseline REAL,context TEXT);
        CREATE TABLE IF NOT EXISTS rc4_model(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS rc4_hypothesis(key TEXT PRIMARY KEY,payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS rc4_probe(name TEXT PRIMARY KEY,epoch INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS rc5_recall(name TEXT PRIMARY KEY,visits INTEGER NOT NULL,epoch INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS rc5_regulation(name TEXT PRIMARY KEY,fatigue REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS rc5_inhibition(src TEXT,dst TEXT,weight REAL NOT NULL,PRIMARY KEY(src,dst));
        ''')
        if not self.get('rc6_baseline_initialized',False):
            with db:
                old=self.get('baseline',0.) if self.get('rc5_baseline_initialized',False) else 0.
                # Recenter the dynamic state, retaining deviations and learned connections.
                db.execute('UPDATE rc4_unit SET activation=max(-1.,min(1.,activation-?+?))',(old,self.BASELINE))
                self.set('baseline',self.BASELINE)
                self.set('rc5_baseline_initialized',True)
                self.set('rc6_baseline_initialized',True)
                self.set('replay_steps',0)
                self.set('last_replay',None)
    def get(self,key,default):
        row=self.db.execute('SELECT value FROM rc4_model WHERE key=?',(key,)).fetchone()
        return json.loads(row[0]) if row else default
    def set(self,key,val):
        self.db.execute('INSERT INTO rc4_model VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',(key,json.dumps(val,allow_nan=False)))
    def neuron(self,n):
        self.db.execute('INSERT OR IGNORE INTO rc4_unit(name,activation) VALUES(?,?)',(n,self.get('baseline',self.BASELINE)))
    def _active(self):
        return dict(self.db.execute('SELECT name,activation FROM rc4_unit WHERE activation!=0'))
    def inhibit(self,a,b):
        """Explicit antagonism between observed opposing relation features, not facts."""
        if a==b:return
        if not all(self.db.execute('SELECT 1 FROM rc4_unit WHERE name=?',(n,)).fetchone() for n in (a,b)):return
        self.db.executemany('INSERT OR IGNORE INTO rc5_inhibition VALUES(?,?,-0.5)',[(a,b),(b,a)])
    def _advance(self,drive=None,valid_evidence=None):
        """Centered dynamics: baseline is a fixed point, not a clamp or an event.
        Local fatigue reduces excessive persistent departures from baseline.
        Signed links act on departures, not on tonic activity itself.
        """
        drive=drive or {}; base=self.get('baseline',self.BASELINE)
        prev=dict(self.db.execute('SELECT name,activation FROM rc4_unit'))
        fatigue=dict(self.db.execute('SELECT name,fatigue FROM rc5_regulation'))
        incoming={}; norm={}
        links=list(self.db.execute('SELECT src,dst,weight FROM rc4_link'))
        if valid_evidence is not None:
            supported={(a,b) for a,b,e in self.db.execute('SELECT src,dst,eid FROM rc4_evidence') if valid_evidence(e)}
            links=[(a,b,w) for a,b,w in links if (a,b) in supported]
        links.extend(self.db.execute('SELECT src,dst,weight FROM rc5_inhibition'))
        for src,dst,w in links:
            incoming[dst]=incoming.get(dst,0.)+w*(prev.get(src,base)-base)
            norm[dst]=norm.get(dst,0.)+abs(w)
        nxt={}; reg=[]
        for n,old in prev.items():
            deviation=old-base
            f=.95*fatigue.get(n,0.)+.05*abs(deviation)
            gain=1/(1+f)
            x=gain*(.35*deviation+.60*incoming.get(n,0.)/max(1.,norm.get(n,0.)))+.85*drive.get(n,0.)
            # Smooth asymmetric range [-1,1] centered exactly at base.
            v=base+((1-base) if x>=0 else (1+base))*math.tanh(x)
            nxt[n]=v;reg.append((n,f))
        self.db.executemany('UPDATE rc4_unit SET activation=? WHERE name=?',[(v,n) for n,v in nxt.items()])
        self.db.executemany('INSERT OR REPLACE INTO rc5_regulation VALUES(?,?)',reg)
        delta=max((abs(v-prev[n]) for n,v in nxt.items()),default=0.)
        self.set('activation_delta',delta)
        self.set('recurrent_steps',self.get('recurrent_steps',0)+1)
        return nxt,delta
    def encode(self,eid,features,edges=None,origin=None):
        features=sorted(set(features));
        if not features or self.db.execute('SELECT 1 FROM rc4_input WHERE eid=?',(eid,)).fetchone():return False
        self.db.execute('INSERT INTO rc4_input VALUES(?,?)',(eid,json.dumps({'features':features,'edges':edges,'origin':origin})))
        for n in features:
            self.neuron(n);self.db.execute('UPDATE rc4_unit SET seen=seen+1 WHERE name=?',(n,))
        # Evidence-backed reciprocal Hebbian connections, bounded and saturating.
        pairs={(a,b) for a in features for b in features if a!=b} if edges is None else {(x,y) for a,b in edges for x,y in ((a,b),(b,a)) if x!=y and x in features and y in features}
        for a,b in sorted(pairs):
            self.db.execute('INSERT INTO rc4_evidence VALUES(?,?,?)',(a,b,eid))
            self.db.execute('INSERT INTO rc4_link VALUES(?,?,0.5,1) ON CONFLICT(src,dst) DO UPDATE SET weight=weight+(1-weight)/(n+2),n=n+1',(a,b))
        self.set('epoch',self.get('epoch',0)+1)
        self._advance(dict.fromkeys(features,1.))
        return True
    def predict(self,context,output):
        z=0.
        for src,v in context.items():
            row=self.db.execute('SELECT weight FROM rc4_head WHERE src=? AND dst=?',(src,output)).fetchone()
            if row:z+=v*row[0]
        return sigmoid(z)
    def train(self,eid,label,features=None,edges=None,origin=None):
        if self.db.execute('SELECT 1 FROM rc4_samples WHERE eid=?',(eid,)).fetchone():return None
        previous=self.get('previous',None); earlier=self.get('earlier',None)
        context={'bias':1.}
        if previous is not None:context['out:'+previous]=1.
        if self.get('order',1)==2 and earlier is not None and previous is not None:context['pair:'+digest([earlier,previous])]=1.
        # Previous recurrent context is predictive input; no current target leakage.
        base=self.get('baseline',self.BASELINE)
        context.update({'act:'+k:v-base for k,v in self._active().items() if abs(v-base)>.01})
        labels={r[0] for r in self.db.execute('SELECT DISTINCT actual FROM rc4_samples')};labels.add(label)
        losses=[];actual_probability=None
        for l in sorted(labels):
            dst='out:'+l;p=self.predict(context,dst);target=float(l==label)
            if target:actual_probability=p
            losses.append((target-p)**2)
            for src,x in context.items():
                w,n=self.db.execute('SELECT weight,n FROM rc4_head WHERE src=? AND dst=?',(src,dst)).fetchone() or (0.,0)
                self.db.execute('INSERT OR REPLACE INTO rc4_head VALUES(?,?,?,?)',(src,dst,w+x*(target-p)/math.sqrt(n+1),n+1))
        loss=sum(losses)/len(losses)
        self.db.execute('INSERT INTO rc4_samples VALUES(?,?,?,?,?,?)',(eid,previous,label,loss,.25,json.dumps(context)))
        self.encode(eid,features or ['class:'+label],edges,origin)
        self.set('earlier',previous);self.set('previous',label)
        return {'loss':loss,'baseline':.25,'probability':actual_probability,'previous':previous,'actual':label,'outputs':len(labels)}
    def activate_order(self,order):
        if order not in (1,2):raise ValueError('unsupported predictor order')
        self.set('order',order)
    def reflect(self,valid_evidence=None):
        """Fair recall and evidence-path exploration; maintenance is not a thought.
        No permanent cue exclusion, and no fabricated event to maintain activity.
        """
        epoch=self.get('epoch',0);base=self.get('baseline',self.BASELINE)
        # Retrieve actual observed associations, never generated hypotheses.
        eligible=lambda n:n.startswith(('concept:','file:','capability:','term:'))
        generic={'concept:source_structure','concept:text_input','concept:text_analysis'}
        graph=defaultdict(dict); origins={}; validity={}
        def valid(e):
            if e not in validity:validity[e]=valid_evidence is None or valid_evidence(e)
            return validity[e]
        for a,b,w,e,raw in self.db.execute('''SELECT l.src,l.dst,l.weight,v.eid,i.features FROM rc4_link l JOIN rc4_evidence v ON l.src=v.src AND l.dst=v.dst JOIN rc4_input i ON v.eid=i.eid'''):
            if not eligible(a) or not eligible(b) or not valid(e):continue
            origins[e]=json.loads(raw).get('origin')
            if b not in graph[a]:graph[a][b]=[w,[]]
            graph[a][b][1].append(e)
        # Fair competition over backed cues, with an activation/fatigue tie-break.
        candidates=[(n,v,seen,visits,prior,fatigue) for n,v,seen,visits,prior,fatigue in self.db.execute("""SELECT u.name,u.activation,u.seen,coalesce(p.visits,0),coalesce(p.epoch,-1),coalesce(r.fatigue,0.) FROM rc4_unit u LEFT JOIN rc5_recall p ON p.name=u.name LEFT JOIN rc5_regulation r ON r.name=u.name""") if n in graph and graph[n]]
        if not candidates:
            self._advance(valid_evidence=valid)
            self.set('last_replay',None)
            return None
        cue,_,_,visits,prior_epoch,_=min(candidates,key=lambda x:(x[4]>=epoch,x[3],-(abs(x[1]-base)/(1+x[5])),x[0]))
        fresh=prior_epoch<epoch
        self.db.execute('INSERT INTO rc5_recall VALUES(?,1,?) ON CONFLICT(name) DO UPDATE SET visits=visits+1,epoch=excluded.epoch',(cue,epoch))
        # Endogenous pattern completion: a retrieved cue reactivates its observed
        # neighborhood. Strength depends on evidence weights and adaptation.
        # This is memory maintenance, NOT a new observation or thought.
        neighbors_backed=graph[cue]
        support=sum(w for w,_ in neighbors_backed.values())
        strength=support/max(1.,len(neighbors_backed))
        fatigue=dict(self.db.execute('SELECT name,fatigue FROM rc5_regulation'))
        drive={cue:strength/(1+fatigue.get(cue,0.))}
        for n,(w,_) in neighbors_backed.items():
            drive[n]=.35*w/max(1.,support)/(1+fatigue.get(n,0.))
        state,_=self._advance(drive,valid_evidence=valid)
        self.set('replay_steps',self.get('replay_steps',0)+1)
        self.set('last_replay',{'cue':cue,'evidence':sorted({e for _,es in neighbors_backed.values() for e in es}),'drive':drive})
        def neighbors(n):
            return sorted(graph[n],key=lambda x:(-abs(state.get(x,base)-base)*graph[n][x][0],x))
        # All original two-hop alternatives plus one shortest path per more distant
        # endpoint. This avoids exponential enumeration of cyclic graph walks.
        paths=[]; direct=set(graph[cue]);seen={cue}|direct
        q=deque([([cue,n]) for n in neighbors(cue) if n not in generic])
        for mid in neighbors(cue):
            if mid in generic:continue
            for end in neighbors(mid):
                if end!=cue and end not in direct:paths.append([cue,mid,end])
        while q:
            path=q.popleft();last=path[-1]
            for end in neighbors(last):
                if end in seen:continue
                seen.add(end); nxt=path+[end]
                if len(nxt)>3:paths.append(nxt)
                if end not in generic:q.append(nxt)
        results=[]
        for path in paths:
            # Canonical direction; each hop has actual provenance. At least two
            # observations are required; repeated static reports alone do not count.
            if path[0]>path[-1]:path=path[::-1]
            key=digest(path)
            existing=self.db.execute('SELECT payload FROM rc4_hypothesis WHERE key=?',(key,)).fetchone()
            if existing and json.loads(existing[0]).get('status')!='withdrawn':continue
            if any(b not in graph[a] for a,b in zip(path,path[1:])):continue
            choices=[graph[a][b][1] for a,b in zip(path,path[1:])]
            evidence=[min(x) for x in choices]
            # Find a pair on distinct hops that is independently useful.
            pair=next(((i,j,a,b) for i in range(len(choices)) for j in range(i+1,len(choices)) for a in choices[i] for b in choices[j] if a!=b and not (origins[a]==origins[b] and origins[a] in ('L1.internal.self_inspection','L1.runtime'))),None)
            if pair is None:continue
            i,j,a,b=pair;evidence[i]=a;evidence[j]=b
            payload={'path':path,'evidence':evidence,'activation':state.get(path[-1],base),'status':'untested_association','scope':'evidence-backed recurrent recall hypothesis, not a fact'}
            if existing:payload['reconsidered']=True
            self.db.execute('INSERT OR REPLACE INTO rc4_hypothesis VALUES(?,?)',(key,json.dumps(payload)))
            results.append(payload)
        # Novel hypotheses may reinforce their retrieved cue momentarily;
        # replay alone is not a new cognition event or a training sample.
        if results:self._advance({cue:1.},valid_evidence=valid)
        return {'cue':cue,'hypotheses':results,'fresh':fresh} if fresh or results else None
    def review_hypotheses(self,valid_evidence):
        """Revoke active hypotheses with unsupported premises, without deleting history."""
        revised=[]
        for key,raw in self.db.execute('SELECT key,payload FROM rc4_hypothesis').fetchall():
            h=json.loads(raw)
            if h.get('status')=='withdrawn':continue
            invalid=[e for e in h['evidence'] if not valid_evidence(e)]
            if not invalid:continue
            h.update(status='withdrawn',invalid_evidence=invalid)
            self.db.execute('UPDATE rc4_hypothesis SET payload=? WHERE key=?',(json.dumps(h),key))
            revised.append(dict(h,key=key))
        return revised
    def metrics(self):
        n,loss=self.db.execute('SELECT count(*),avg(loss) FROM rc4_samples').fetchone()
        base=self.get('baseline',self.BASELINE); values=[v for (v,) in self.db.execute('SELECT activation FROM rc4_unit')]
        return {'neurons':len(values),'synapses':self.db.execute('SELECT count(*) FROM rc4_link').fetchone()[0], 'samples':n,'mean_brier':loss,'order':self.get('order',1),'recurrent_steps':self.get('recurrent_steps',0),'activation_delta':self.get('activation_delta',0.),'active_units':sum(abs(v-base)>self.ACTIVE_EPS for v in values),'baseline':base,'mean_activation':sum(values)/len(values) if values else None,'baseline_units':sum(abs(v-base)<=self.ACTIVE_EPS for v in values),'recall_visits':self.db.execute('SELECT coalesce(sum(visits),0) FROM rc5_recall').fetchone()[0],'inhibitory_links':self.db.execute('SELECT count(*) FROM rc5_inhibition').fetchone()[0],'hypotheses':sum(json.loads(raw).get('status')!='withdrawn' for (raw,) in self.db.execute('SELECT payload FROM rc4_hypothesis')), 'withdrawn_hypotheses':sum(json.loads(raw).get('status')=='withdrawn' for (raw,) in self.db.execute('SELECT payload FROM rc4_hypothesis')), 'prediction_weights':self.db.execute('SELECT count(*) FROM rc4_head').fetchone()[0], 'replay_steps':self.get('replay_steps',0),'last_replay':self.get('last_replay',None)}
