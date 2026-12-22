"""Experimental L1 quiet-state learning, no external model or tool authority.

Two separate objectives: (1) prequential next-state prediction, with a persistence
baseline; (2) a supervised readout of *observed* quiet GPU patterns associated
with independently checked, user-reported semantic frames. Neither is evidence
of consciousness, an independent thought, or a new real-world observation.
The original GPU and School05 weights are never modified here.
"""
import hashlib
import json
import math
import time
import uuid
from collections import Counter
from functools import lru_cache
from semantic_transport import GROUPS, vector

MIN_QUIET = 40                 # Measurement separation, not a limit on thinking.
AUTONOMOUS_QUIET = 200         # Exclude immediate pulse-response measurements.
MIN_TRAIN = 3
MIN_TEST = 3
MIN_COS = .90
MIN_MARGIN = .10
STABLE = 3


def dump(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(',', ':'))


def quiet_readout(snapshot, now=None):
    from ghost_live import validate_snapshot
    validate_snapshot(snapshot)
    q = snapshot.get('free_state')
    if not isinstance(q, dict) or set(q) != {'stimulus_seq', 'quiet_cycles', 'groups'}:
        raise ValueError('missing quiet GPU readout')
    if snapshot['ack'] != 0 or 'semantic_readout' in snapshot:
        raise ValueError('stimulated sample cannot be a quiet-state sample')
    if type(q['stimulus_seq']) is not int or not 0 <= q['stimulus_seq'] < 2**64:
        raise ValueError('quiet readout sequence')
    if type(q['quiet_cycles']) is not int or not MIN_QUIET <= q['quiet_cycles'] <= snapshot['cycle']:
        raise ValueError('quiet readout interval')
    vals = q['groups']
    if not isinstance(vals, list) or len(vals) != GROUPS or any(type(x) not in (int, float) or not math.isfinite(x) or not -1.000001 <= x <= 1.000001 for x in vals):
        raise ValueError('quiet readout neuron group shape/value')
    stamp = snapshot.get('wall_time')
    if type(stamp) not in (int, float) or not math.isfinite(stamp) or not 0 <= (time.time() if now is None else now) - stamp <= 15:
        raise ValueError('stale quiet readout')
    return q


def normalized(values):
    norm = math.sqrt(sum(x*x for x in values))
    return [x/norm for x in values] if norm > 1e-12 else None


def context_norm(text):
    return ' '.join(text.casefold().split()).rstrip('?.!')


@lru_cache(maxsize=1)
def context_index():
    # The existing language model supports exactly these reported observation
    # contexts. Group by meaning, not spelling, punctuation or language.
    from school5 import COLORS, OBJECTS, LOC, CTX
    out={}
    for c,co in enumerate(COLORS):
        for o,ob in enumerate(OBJECTS):
            for x,loc in enumerate(LOC):
                for lang in range(2):
                    out[context_norm(CTX[0][lang].format(co=co[lang],ob=ob[lang],loc=loc[lang]))]=((c,o,x),lang)
    return out


def required_examples(key, validation=False):
    # Full color+object labels have just four distinct locations in School05.
    # 2+2 is the strictest disjoint-context split possible for that label.
    return 2 if key[0]==0 else (MIN_TEST if validation else MIN_TRAIN)


class Learning:
    def __init__(self, core, session=None):
        self.core = core
        self.db = core.db
        self.session = session or uuid.uuid4().hex
        self.mode = 'auto'
        self.prev = None
        self.last = None
        self.streak = None
        self.streak_count = 0
        self.emitted = None
        self.pending = None
        self.pending_readout = None
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS l1_neural_learning_v16(key TEXT PRIMARY KEY, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS l1_neural_pair_v16(
            context_key TEXT PRIMARY KEY, delivery INTEGER UNIQUE NOT NULL REFERENCES l2_experience(id),
            evidence INTEGER NOT NULL REFERENCES l2_experience(id), session TEXT NOT NULL,
            cycle INTEGER NOT NULL, stimulus_seq INTEGER NOT NULL,
            partition TEXT NOT NULL CHECK(partition IN ('train','validation')),
            revision INTEGER NOT NULL, concepts TEXT NOT NULL, features TEXT NOT NULL,
            expected TEXT NOT NULL, result TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS l1_neural_pair_v16_partition ON l1_neural_pair_v16(partition,revision);
        CREATE TABLE IF NOT EXISTS l1_neural_feedback_v16(
            eid INTEGER PRIMARY KEY REFERENCES l2_experience(id),
            concepts TEXT NOT NULL, revision INTEGER NOT NULL, feedback TEXT NOT NULL);
        ''')
        row = self.db.execute("SELECT payload FROM l1_neural_learning_v16 WHERE key='forecast'").fetchone()
        self.forecast = json.loads(row[0]) if row else {'samples':0,'pairs':0,'prediction_sse':0.,'baseline_sse':0.,'velocity':[0.]*GROUPS}
        if len(self.forecast['velocity']) != GROUPS or any(not math.isfinite(v) for v in self.forecast['velocity']):
            raise ValueError('invalid persisted neural forecast')
        self.revision = 0
        self.centroids = {}
        self.counts = Counter()
        self.expected = {}
        self.evidence = {}
        self.train_sessions = set()
        for concepts, features, expected, eid, session, revision in self.db.execute("SELECT concepts,features,expected,evidence,session,revision FROM l1_neural_pair_v16 WHERE partition='train' ORDER BY revision"):
            self._add(tuple(vector(json.loads(concepts))), json.loads(features), expected, eid, session)
            self.revision = max(self.revision,revision)
        self._refresh_validation()

    def _add(self, key, values, expected, eid, session):
        if len(values) != GROUPS or any(not math.isfinite(x) for x in values):
            raise ValueError('invalid learning features')
        if key in self.expected and self.expected[key] != expected:
            raise ValueError('conflicting supervised language label')
        self.counts[key] += 1
        self.centroids[key] = [a+b for a,b in zip(self.centroids.get(key,[0.]*GROUPS),values)]
        self.expected[key] = expected
        self.evidence.setdefault(key,[]).append(eid)
        self.train_sessions.add(session)

    def _refresh_validation(self):
        self.validation = Counter()
        self.correct = Counter()
        self.blocked = set()
        for concepts, raw in self.db.execute("SELECT concepts,result FROM l1_neural_pair_v16 WHERE partition='validation' AND revision=?",(self.revision,)):
            key=tuple(json.loads(concepts)); self.validation[key]+=1
            self.correct[key]+=int(json.loads(raw).get('correct') is True)
        for concepts, in self.db.execute("SELECT concepts FROM l1_neural_feedback_v16 WHERE revision=? AND feedback='wrong'",(self.revision,)):
            self.blocked.add(tuple(json.loads(concepts)))

    def eligible(self):
        return {k for k,n in self.counts.items() if n>=required_examples(k)}

    def trained(self):
        return len(self.eligible())>=2

    def ready(self):
        return (self.trained() and all(self.validation[k]>=required_examples(k,validation=True) and self.correct[k]==self.validation[k] for k in self.eligible())
                and sum(self.correct.values())==sum(self.validation.values()))

    def status(self):
        p=self.forecast
        return {'scope':'experimental quiet-state prediction and supervised association, not verified thought',
                'mode':self.mode,'session':self.session,'groups':GROUPS,'forecast_samples':p['samples'],
                'forecast_pairs':p['pairs'],'prediction_mse':p['prediction_sse']/(p['pairs']*GROUPS) if p['pairs'] else None,
                'persistence_mse':p['baseline_sse']/(p['pairs']*GROUPS) if p['pairs'] else None,
                'semantic_revision':self.revision,'training_classes':len(self.counts),'training_pairs':sum(self.counts.values()),
                'validation_pairs':sum(self.validation.values()),'validation_correct':sum(self.correct.values()),
                'validation_independent_boot_required':True,'association_ready':self.ready(),
                'classes':[{'concepts':list(k),'train':n,'train_required':required_examples(k),'validation_required':required_examples(k,validation=True),'validation':self.validation[k],'correct':self.correct[k], 'blocked':k in self.blocked} for k,n in sorted(self.counts.items())],
                'original_weights_changed':False}

    def set_mode(self, mode):
        if mode not in ('auto','train','validate'):raise ValueError('mode must be auto, train or validate')
        if mode=='validate' and self.session in self.train_sessions:raise ValueError('validation needs a new boot without semantic training')
        self.mode=mode
        return self.status()

    def predict(self, features):
        # No expected label, stimulus group, input text, sequence or user history used.
        if features is None or len(self.centroids)<2:return None
        ranking=[]
        for key, sums in self.centroids.items():
            norm=normalized(sums)
            if norm is not None:ranking.append((sum(x*y for x,y in zip(features,norm)),key))
        if len(ranking)<2:return None
        ranking.sort(reverse=True)
        best,key=ranking[0]; margin=best-ranking[1][0]
        if best<MIN_COS or margin<MIN_MARGIN:return None
        return {'concepts':list(key),'score':best,'margin':margin}

    def _supervised_label(self, delivery, snapshot, q):
        # The target must be an actual committed and independently checked report
        # from a previous USER observation, not a synthetic exercise or our output.
        row=self.db.execute("SELECT payload FROM l2_experience WHERE id=? AND source='L1.internal.live_reply'",(delivery,)).fetchone()
        if not row:return None
        p=json.loads(row[0]); d=p.get('decision',{}); t=d.get('semantic_transport',{})
        if p.get('origin')!='L1_unified_neural_v14' or p.get('neural_accepted') is not True or d.get('kind')!='neural_report' or t.get('verified') is not True:return None
        concepts=vector(d.get('concepts'))
        if t.get('decoded')!=concepts or t.get('expected')!=concepts or concepts[0] not in (0,1,2,3):return None
        evid=d.get('evidence',[])
        if len(evid)!=1 or type(evid[0]) is not int:return None
        obs=self.db.execute("SELECT payload FROM l2_experience WHERE id=? AND source='user.live.text' AND kind='observation'",(evid[0],)).fetchone()
        measure=self.db.execute("SELECT payload FROM l2_experience WHERE id=? AND source='L1.internal.live_measure'",(p.get('measurement'),)).fetchone()
        if not obs or not measure:return None
        raw=json.loads(obs[0]).get('text'); after=json.loads(measure[0]).get('after',{})
        if not isinstance(raw,str) or not raw.strip():return None
        if after.get('ack')!=q['stimulus_seq'] or type(after.get('cycle')) is not int or after['cycle']+q['quiet_cycles']!=snapshot['cycle']:
            return None
        prefix='Käyttäjän ilmoittamasta havainnosta: «' if concepts[-1]==0 else 'From your reported observation: «'
        reply=p.get('text','')
        if not reply.startswith(prefix) or not reply.endswith('»'):return None
        expected=reply[len(prefix):-1]
        if not expected:return None
        # Independently check the canonical semantic context and target. The
        # same color/object/location may never enter both splits, even translated.
        from school5 import make
        context=context_index().get(context_norm(raw))
        if context is None:return None
        triple,lang=context
        actual,_,target=make(triple,concepts[0],lang,0,0)
        if actual!=concepts or target!=expected:return None
        context_key=hashlib.sha256(dump(list(triple)).encode()).hexdigest()
        return context_key,evid[0],tuple(concepts),expected

    def _pair(self, delivery, snapshot, q, features):
        if features is None:return {'accepted':False,'reason':'zero quiet feature vector'}
        label=self._supervised_label(delivery,snapshot,q)
        if label is None:return {'accepted':False,'reason':'no matching committed evidence'}
        ctx,eid,key,expected=label
        if self.db.execute('SELECT 1 FROM l1_neural_pair_v16 WHERE context_key=? OR delivery=?',(ctx,delivery)).fetchone():
            return {'accepted':False,'reason':'observation already used; no train/test leakage'}
        if key in self.expected and self.expected[key]!=expected:return {'accepted':False,'reason':'conflicting target'}
        mode=self.mode
        if mode=='auto':mode='validate' if self.trained() and self.session not in self.train_sessions and key in self.eligible() else 'train'
        if mode=='validate':
            if self.session in self.train_sessions or not self.trained() or key not in self.eligible():
                return {'accepted':False,'reason':'validation requires trained classes and independent boot'}
            pred=self.predict(features)
            result={'correct':bool(pred and tuple(pred['concepts'])==key),'prediction':pred,'prospective':True}
            rev=self.revision;part='validation'
        else:
            rev=self.revision+1;part='train';result={'trained':True}
        with self.db:
            self.db.execute('INSERT INTO l1_neural_pair_v16 VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                 (ctx,delivery,eid,self.session,snapshot['cycle'],q['stimulus_seq'],part,rev,dump(list(key)),dump(features),expected,dump(result)))
        if part=='train':
            self._add(key,features,expected,eid,self.session);self.revision=rev
            self.streak=None;self.streak_count=0;self.pending=None
        self._refresh_validation()
        return {'accepted':True,'partition':part,'concepts':list(key),'evidence':eid,'revision':rev,**result,'association_ready':self.ready()}

    def sample(self,snapshot,delivery=None):
        q=quiet_readout(snapshot);cycle=snapshot['cycle'];seq=q['stimulus_seq'];x=q['groups']
        consecutive=self.last is not None and cycle-self.last[0]==20 and seq==self.last[1]
        if self.last is not None:
            old_cycle,old_seq,old_quiet=self.last
            if cycle<=old_cycle or seq<old_seq or (seq==old_seq and q['quiet_cycles']!=old_quiet+cycle-old_cycle):
                raise ValueError('duplicate, replayed or inconsistent quiet sample')
        self.pending=None;self.pending_readout=None
        self.last=(cycle,seq,q['quiet_cycles'])
        # Predict BEFORE updating. Compare to simply repeating the previous sample.
        f=self.forecast;f['samples']+=1
        if self.prev is not None:
            old,old_cycle,old_seq=self.prev
            # Only equal-horizon, uninterrupted quiet transitions; no cross-boot labels.
            if seq==old_seq and cycle-old_cycle==20:
                delta=[b-a for a,b in zip(old,x)]
                f['prediction_sse']+=sum((d-w)**2 for d,w in zip(delta,f['velocity']))
                f['baseline_sse']+=sum(d*d for d in delta)
                f['pairs']+=1
                f['velocity']=[.98*w+.02*d for w,d in zip(f['velocity'],delta)]
        self.prev=(list(x),cycle,seq)
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO l1_neural_learning_v16 VALUES('forecast',?)",(dump(f),))
        features=normalized(x)
        if delivery is not None:
            self.streak=None;self.streak_count=0
            return {'pair':self._pair(delivery,snapshot,q,features),'candidate':None}
        if not self.ready() or q['quiet_cycles']<AUTONOMOUS_QUIET:
            self.streak=None;self.streak_count=0
            return {'pair':None,'candidate':None}
        pred=self.predict(features)
        key=tuple(pred['concepts']) if pred else None
        if key is None or key not in self.eligible() or key in self.blocked:
            self.streak=None;self.streak_count=0
            return {'pair':None,'candidate':None}
        if consecutive and self.streak==(seq,key):self.streak_count+=1
        else:self.streak=(seq,key);self.streak_count=1
        if self.streak_count<STABLE or self.emitted==key:return {'pair':None,'candidate':None}
        # An independently measured pattern suggests a learned association. Not
        # necessarily an internally originated thought. Do not invent a meaning.
        readout={'cycle':cycle,'session':self.session,'stimulus_seq':seq,'quiet_cycles':q['quiet_cycles'],'groups':list(x)}
        candidate={**pred,'cycle':cycle,'stimulus_seq':seq,'revision':self.revision,
                   'evidence':list(self.evidence[key]),'session':self.session,
                   'readout_sha256':hashlib.sha256(dump(readout).encode()).hexdigest()}
        self.pending=candidate;self.pending_readout=readout
        return {'pair':None,'candidate':dict(candidate)}

    def commit(self, candidate, text):
        p=self.pending;readout=self.pending_readout;self.pending=None;self.pending_readout=None
        if not p or readout is None or candidate!=p or not self.ready() or p['revision']!=self.revision:
            raise ValueError('missing or stale autonomous expression candidate')
        key=tuple(p['concepts'])
        if key in self.blocked or text!=self.expected[key] or not isinstance(text,str):return {'accepted':False}
        # Never a new fact or a user event. Not used for training or factual recall.
        with self.db:
            eid=self.core.record('reflection',{'text':text,'source':'learned_quiet_gpu_association',
                'scope':'experimental association; not verified thought or observation',
                'cycle':p['cycle'],'concepts':p['concepts'],'score':p['score'],'margin':p['margin'],
                'revision':p['revision'],'session':p['session'],'evidence':p['evidence'],
                'readout_sha256':p['readout_sha256'],'free_readout':readout},'L1.experimental.state_association',0.)
        self.emitted=key
        return {'accepted':True,'eid':eid,'text':'[Kokeellinen neuraalinen assosiaatio, ei varmennettu ajatus tai havainto] «'+text+'»'}

    def feedback(self, eid, verdict):
        if type(eid) is not int or verdict not in ('correct','wrong'):raise ValueError('feedback requires expression ID and correct/wrong')
        row=self.db.execute("SELECT payload FROM l2_experience WHERE id=? AND source='L1.experimental.state_association'",(eid,)).fetchone()
        if not row:raise ValueError('unknown experimental expression')
        p=json.loads(row[0]);concepts=vector(p['concepts'])
        if self.db.execute('SELECT 1 FROM l1_neural_feedback_v16 WHERE eid=?',(eid,)).fetchone():raise ValueError('feedback already recorded')
        with self.db:
            self.db.execute('INSERT INTO l1_neural_feedback_v16 VALUES(?,?,?,?)',(eid,dump(concepts),p['revision'],verdict))
            fid=self.core.record('feedback',{'target':eid,'verdict':verdict,'scope':'user assessment of experimental association, not training label'},'user.experimental.state_feedback',1.)
        self._refresh_validation()
        return {'recorded':fid,'blocked_current_revision':tuple(concepts) in self.blocked}
