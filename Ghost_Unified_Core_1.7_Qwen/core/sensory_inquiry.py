"""L1: persistent evidence-bound research of arbitrary structured relations and perception estimates.
Questions are deduplicated by relevant evidence, not by elapsed time. Model estimates never become facts.
"""
import json,re
from collections import defaultdict, Counter
from plastic_network import digest

class SensoryInquiry:
    def __init__(self,core):
        self.core=core; self.db=core.db; self.last=None;self.pending=[]
        self.db.executescript('''CREATE TABLE IF NOT EXISTS rc8_research(key TEXT PRIMARY KEY, family TEXT NOT NULL, question TEXT NOT NULL, result TEXT NOT NULL, question_eid INTEGER NOT NULL, result_eid INTEGER);
        CREATE TABLE IF NOT EXISTS rc8_research_latest(subject_key TEXT PRIMARY KEY,shape TEXT NOT NULL,n INTEGER NOT NULL,last_eid INTEGER NOT NULL);''')
    def queue(self,family,identity,evidence,result):
        # A question is keyed by subject and evidence window. Repeated idle calls produce no duplicate.
        key=digest([family,identity,evidence]);subject_key=digest([family,identity])
        # Revisit a topic on a new pattern or a substantial addition of evidence, not on every identical frame.
        shape=digest([[(x['from'],x['to']) for x in result.get('transitions',[])],sorted((x['category'],x['label']) for x in result.get('labels',[])),sorted((x['vision_category'],x['vision'],x['sound']) for x in result.get('associations',[])),result.get('status')]);n=len(evidence);last=max(evidence,default=0)
        old=self.db.execute('SELECT shape,n,last_eid FROM rc8_research_latest WHERE subject_key=?',(subject_key,)).fetchone()
        if old and old[0]==shape and n<2*old[1] and last-old[2]<max(32,old[1]*4):return
        if not self.db.execute('SELECT 1 FROM rc8_research WHERE key=?',(key,)).fetchone():
            self.pending.append((key,family,{'family':family,'question_key':key,'evidence':evidence,**result},subject_key,shape,n,last))
    def refresh(self,cursor):
        self.pending=[]
        rows=self.db.execute("SELECT c.eid,c.s,c.r,c.o,e.stamp FROM rc3_claim c JOIN l2_experience e ON e.id=c.eid WHERE c.eid<=? AND c.r NOT IN ('is_a','not_is_a') ORDER BY c.eid DESC LIMIT 4096",(cursor,)).fetchall()
        groups=defaultdict(list)
        for eid,s,r,o,stamp in reversed(rows):
            if self.core.supported(eid):groups[(s,r)].append((eid,o,stamp))
        for (s,r),items in sorted(groups.items()):
            items=items[-256:]
            if len(items)<3:continue
            counts=Counter((a[1],b[1]) for a,b in zip(items,items[1:])); totals=Counter(a[1] for a in items[:-1])
            # Prequential top-1 score: predict each next event only from prior transitions.
            history=defaultdict(Counter);marginal=Counter();hits=baseline_hits=trials=0
            for a,b in zip(items,items[1:]):
                if history[a[1]] and marginal:
                    predicted=min(history[a[1]],key=lambda k:(-history[a[1]][k],k));baseline=min(marginal,key=lambda k:(-marginal[k],k));hits+=int(predicted==b[1]);baseline_hits+=int(baseline==b[1]);trials+=1
                history[a[1]][b[1]]+=1;marginal[b[1]]+=1
            self.queue('transitions',[s,r],[x[0] for x in items],{'subject':s,'relation':r,'question':'Miten havaittu ominaisuus muuttuu saman kohteen seuraavassa havainnossa?','transitions':[{'from':a,'to':b,'count':n,'fraction':n/totals[a]} for (a,b),n in sorted(counts.items())], 'prequential':{'trials':trials,'correct':hits,'baseline_correct':baseline_hits},'scope':'observed event transitions in recent recorded evidence; change-only stream is not a continuous sample or causality','status':'evaluated_on_recorded_evidence'})
        # Explicit supporting and contradicting relationships, not arbitrary assumed causation.
        conflict=defaultdict(list)
        for eid,s,r,o,stamp in reversed(rows):
            base=r.removeprefix('not_');conflict[(s,base,o)].append((eid,r.startswith('not_')))
        for (s,r,o),entries in sorted(conflict.items()):
            pos=[e for e,negative in entries if not negative];neg=[e for e,negative in entries if negative]
            if pos and neg:self.queue('conflict',[s,r,o],sorted(pos+neg),{'subject':s,'relation':r,'object':o,'question':'Mikä näyttö tukee väitettä ja mikä on sen kanssa ristiriidassa?','support':pos,'contradiction':neg,'scope':'explicit conflicting observations; not a resolution or verified fact','status':'conflicting_evidence'})
        estimates=[]
        for eid,raw in reversed(self.db.execute("SELECT id,payload FROM l2_experience WHERE source='L4.mobile.semantic_estimate' AND id<=? ORDER BY id DESC LIMIT 256",(cursor,)).fetchall()):
            p=json.loads(raw);estimates.append((eid,p))
        channels=defaultdict(list)
        for eid,p in estimates:channels[(p['stream'],p['modality'])].append((eid,p))
        for (stream,kind),items in sorted(channels.items()):
            if len(items)<2:continue
            labels=Counter((x['category'],x['label']) for _,p in items for x in p['labels']);
            for _,p in items:
                if kind=='audio':labels.update(('speech_term',word) for word in set(re.findall(r'[^\W_]+',p.get('transcript','').casefold())) if len(word)>2)
            repeated=[{'category':c,'label':v,'count':n} for (c,v),n in labels.most_common(24)]
            self.queue('semantic_repeat',[stream,kind],[e for e,p in items],{'modality':kind,'question':'Mitä tulkitsimen ehdottamia käsitteitä toistuu havaintoaineistossa?','labels':repeated,'samples':len(items),'scope':'repetition of unverified model outputs, not object identity or confirmed recognition','status':'model_output_consistency'})
        for stream in sorted({s for s,k in channels}):
            images=channels.get((stream,'image'),[]);sounds=channels.get((stream,'audio'),[]);pairs=[];counts=Counter()
            for ie,i in images:
                for ae,a in sounds:
                    # Same device session, actual capture interval overlap, never shared adjectives.
                    if a['start_ms']<=i['captured_ms']<=a['captured_ms']:
                        pairs.append((ie,ae))
                        for il in i['labels']:
                            for al in a['labels']:
                                if il['category'] in ('object','scene','action') and al['category']=='sound':counts[(il['category'],il['label'],al['label'])]+=1
            if pairs:
                self.queue('multisensory',stream,sorted({e for pair in pairs for e in pair}),{'question':'Mitkä näkö- ja äänitulkinnat esiintyivät samanaikaisissa tallennusjaksoissa?','pairs':[list(x) for x in pairs],'associations':[{'vision_category':c,'vision':v,'sound':a,'count':n} for (c,v,a),n in counts.most_common(24)],'scope':'overlap of capture intervals in same device session; estimates only, not causality or proof of common source','status':'temporal_model_output_association'})
    def step(self):
        cursor=self.core.get('cursor',0)
        with self.db:
            # A persistent question is finished first, including across restart.
            row=self.db.execute('SELECT key,family,result,question_eid FROM rc8_research WHERE result_eid IS NULL ORDER BY question_eid LIMIT 1').fetchone()
            if row:
                key,family,raw,qe=row;p=json.loads(raw);p['parent_experience']=qe
                eid=self.core.record('reflection',p,'L1.internal.sensory_inquiry',0.,qe)
                self.db.execute('UPDATE rc8_research SET result_eid=? WHERE key=?',(eid,key));self.core.finish({'action':'evaluate_research','experience':eid,**p,'features':[1,3,4,7,11]});return True
            # Only refresh when new external claims/estimates were ingested, not reflections.
            signature=(self.db.execute('SELECT coalesce(max(eid),0) FROM rc3_claim WHERE eid<=?',(cursor,)).fetchone()[0],self.db.execute("SELECT coalesce(max(id),0) FROM l2_experience WHERE source='L4.mobile.semantic_estimate' AND id<=?",(cursor,)).fetchone()[0])
            if signature!=self.last:self.refresh(cursor);self.last=signature
            while self.pending:
                key,family,p,subject_key,shape,n,last=self.pending.pop(0)
                if self.db.execute('SELECT 1 FROM rc8_research WHERE key=?',(key,)).fetchone():continue
                question={k:p[k] for k in ('family','question_key','question','evidence','scope')};question['status']='open'
                qe=self.core.record('reflection',question,'L1.internal.research_question',0.)
                self.db.execute('INSERT INTO rc8_research VALUES(?,?,?,?,?,NULL)',(key,family,json.dumps(question),json.dumps(p),qe));self.db.execute('INSERT OR REPLACE INTO rc8_research_latest VALUES(?,?,?,?)',(subject_key,shape,n,last));self.core.finish({'action':'form_research_question','experience':qe,**question,'features':[1,5,7]});return True
        return False
    def metrics(self):
        row=self.db.execute('SELECT result FROM rc8_research WHERE result_eid IS NOT NULL ORDER BY result_eid DESC LIMIT 1').fetchone()
        return {'answered':self.db.execute('SELECT count(*) FROM rc8_research WHERE result_eid IS NOT NULL').fetchone()[0],'open':self.db.execute('SELECT count(*) FROM rc8_research WHERE result_eid IS NULL').fetchone()[0],'families':dict(self.db.execute('SELECT family,count(*) FROM rc8_research WHERE result_eid IS NOT NULL GROUP BY family')),'last_result':json.loads(row[0]) if row else None}
