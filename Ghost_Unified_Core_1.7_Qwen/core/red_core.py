"""One L1 state owner: persistent agenda, shared predictive plasticity and evidence.
Computational states and hypotheses are not subjective feelings or verified truths.
"""
import json, time
from plastic_network import PlasticNetwork, digest
from inquiry import Inquiry

FEATURES=('Ajattelu','Oppiminen','Muisti','Päättely','Mielikuvitus','Olotilat','Uteliaisuus','Motivaatio','Päätökset','Persoonallisuus','Itsearviointi','Mukautuminen')

def dump(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,allow_nan=False)

class RedCore:
    def __init__(self, memory, bus):
        self.memory=memory; self.db=memory.db; self.bus=bus
        self.net=PlasticNetwork(self.db); self.alternate=False; self.network_turn=True
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS rc3_state(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS rc3_agenda(id INTEGER PRIMARY KEY,key TEXT UNIQUE,kind TEXT,payload TEXT,state TEXT DEFAULT 'open',error TEXT);
        CREATE TABLE IF NOT EXISTS rc3_claim(eid INTEGER PRIMARY KEY,s TEXT,r TEXT,o TEXT,source TEXT);
        CREATE INDEX IF NOT EXISTS rc3_claim_s ON rc3_claim(s,r);
        CREATE INDEX IF NOT EXISTS rc3_claim_o ON rc3_claim(o,r);
        CREATE TABLE IF NOT EXISTS rc3_thought(key TEXT PRIMARY KEY,eid INTEGER,payload TEXT,valid INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS rc3_profile(name TEXT PRIMARY KEY,n INTEGER,mean REAL);
        CREATE TABLE IF NOT EXISTS rc3_activity(feature TEXT PRIMARY KEY,count INTEGER,last REAL);
        CREATE TABLE IF NOT EXISTS rc3_commands(id TEXT PRIMARY KEY,port TEXT,context TEXT,processed INTEGER DEFAULT 0);
        CREATE INDEX IF NOT EXISTS rc3_agenda_open ON rc3_agenda(state,id);
        CREATE TABLE IF NOT EXISTS rc3_action_value(action TEXT PRIMARY KEY,success INTEGER NOT NULL,failure INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS rc3_failures(id INTEGER PRIMARY KEY,stamp REAL,operation TEXT,error TEXT);
        ''')
        with self.db:
            for name in FEATURES: self.db.execute('INSERT OR IGNORE INTO rc3_activity VALUES(?,0,0)',(name,))
            self.set('identity',memory.identity)
        # Legacy facts are migrated only if not already represented by L2 experiences.
        self._legacy_facts()
        if not self.get('rc8_boot_recorded',False):
            with self.db:
                self.record('observation',{'identity':memory.identity,'runtime':'Alpha17 Red Core RC8 Perception','capabilities':['local symbolic inference','evidence-driven recurrent memory replay','read-only GNB development lab','counterfactual graph inquiry','arbitrary relation research','temporal multisensory interpretation research']},'L1.runtime',1.)
                self.set('boot_recorded',True)
                self.set('rc6_boot_recorded',True)
                self.set('rc7_boot_recorded',True)
                self.set('rc8_boot_recorded',True)
                self.set('inspection_requested',False)
        # Rebuild the neural state from existing evidence on an RC3 database.
        # Do not replay old symbolic actions, feedback counters or commands.
        with self.db:
            if not self.net.get('migration_complete',False):
                for eid,kind,raw,src in self.db.execute('SELECT id,kind,payload,source FROM l2_experience WHERE id<=? ORDER BY id',(self.get('cursor',0),)).fetchall():
                    data=json.loads(raw)
                    if self.trainable(kind,src):self.net.train(eid,self.label(kind,src,data),self.encode_features(data,src),self.evidence_edges(data,src),src)
                self.net.set('migration_complete',True)
        self.inquiry=Inquiry(self)
        self._next_replay=0.0;self._turn=0
        from sensory_inquiry import SensoryInquiry
        self.sensory_inquiry=SensoryInquiry(self)
    @staticmethod
    def trainable(kind,src):
        return src!='L4.mobile.semantic_estimate' and kind in ('observation','feedback') and (not src.startswith('L1.internal') or src in ('L1.internal.self_inspection','L1.internal.text_analysis'))
    @staticmethod
    def label(kind,src,p):
        return p['relation'] if isinstance(p,dict) and isinstance(p.get('relation'),str) else kind+':'+src
    @staticmethod
    def encode_features(p,src):
        # Explicit semantic features; not a natural-language understanding model.
        if not isinstance(p,dict):return ['source:'+src]
        if all(isinstance(p.get(k),str) for k in ('subject','relation','object')):
            return ['concept:'+p['subject'],'concept:'+p['object'],'relation:'+p['relation']]
        if src=='L1.runtime':return ['concept:self','concept:runtime']+['capability:'+x for x in p.get('capabilities',[]) if isinstance(x,str)]
        if src=='L1.internal.self_inspection':return ['concept:self','concept:source_structure']+['file:'+f['file'] for f in p.get('report',{}).get('files',[]) if isinstance(f,dict) and isinstance(f.get('file'),str)]
        if src=='L1.internal.text_analysis':return ['concept:text_analysis']+['term:'+k for k in sorted(p.get('measurements',{}).get('terms',{}))]
        if isinstance(p.get('text'),str):
            import re
            return ['concept:text_input']+['term:'+x for x in sorted(set(re.findall(r'[^\W_]+',p['text'].casefold())))]
        return ['source:'+src]
    @staticmethod
    def evidence_edges(p,src):
        if not isinstance(p,dict):return None
        if src=='L1.runtime':return [('concept:self',n) for n in RedCore.encode_features(p,src) if n!='concept:self']
        if src=='L1.internal.self_inspection':
            # Report membership is not a dependency between all listed files.
            files=p.get('report',{}).get('files',[])
            modules={f['file'].removesuffix('.py').replace('/','.'):f['file'] for f in files if isinstance(f,dict) and isinstance(f.get('file'),str)}
            edges=[('concept:self','concept:source_structure')]
            for f in files:
                if not isinstance(f,dict) or not isinstance(f.get('file'),str):continue
                name=f['file'];edges.append(('concept:source_structure','file:'+name))
                for i in f.get('imports',[]):
                    module=i.get('module','')
                    if module.startswith('.'):
                        level=len(module)-len(module.lstrip('.'));parts=name.split('/')[:-1]
                        module='.'.join(parts[:len(parts)-level+1]+[module.lstrip('.')]).strip('.')
                    target=modules.get(module) or modules.get(module+'.__init__')
                    if target and target!=name:edges.append(('file:'+name,'file:'+target))
            return edges
        if isinstance(p.get('text'),str) or src=='L1.internal.text_analysis':
            features=RedCore.encode_features(p,src);hub=next((x for x in features if x.startswith('concept:')),None)
            return [(hub,x) for x in features if x!=hub] if hub else []
        return None
    def get(self,key,default=None):
        row=self.db.execute('SELECT value FROM rc3_state WHERE key=?',(key,)).fetchone()
        return json.loads(row[0]) if row else default
    def set(self,k,v):
        self.db.execute('INSERT INTO rc3_state VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',(k,dump(v)))
    def _legacy_facts(self):
        if self.get('legacy_imported',False): return
        if self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='facts'").fetchone():
            existing=set()
            for raw,src in self.db.execute("SELECT payload,source FROM l2_experience WHERE kind='observation'"):
                p=json.loads(raw)
                if isinstance(p,dict) and all(isinstance(p.get(k),str) for k in ('subject','relation','object')): existing.add((p['subject'],p['relation'],p['object'],src))
            for s,r,o,src in self.db.execute('SELECT s,r,o,source FROM facts').fetchall():
                if (s,r,o,src) not in existing: self.memory.record('observation',dict(subject=s,relation=r,object=o),src,1.)
        with self.db: self.set('legacy_imported',True)
    def emit(self,topic,p):
        self.db.execute('INSERT INTO l2_bus(topic,payload,stamp) VALUES(?,?,?)',(topic,dump(p),time.time()))
    def record(self,kind,p,source,confidence,revision=None):
        eid=self.db.execute('INSERT INTO l2_experience(stamp,kind,payload,source,confidence,revision_of) VALUES(?,?,?,?,?,?)',(time.time(),kind,dump(p),source,confidence,revision)).lastrowid
        self.emit('experience',{'id':eid}); return eid
    def activity(self,*ids):
        for i in set(ids): self.db.execute('UPDATE rc3_activity SET count=count+1,last=? WHERE feature=?',(time.time(),FEATURES[i-1]))
    def enqueue(self,kind,p):
        self.db.execute('INSERT OR IGNORE INTO rc3_agenda(key,kind,payload) VALUES(?,?,?)',(digest([kind,p]),kind,dump(p)))
    def observe(self,s,r,o,source):
        if not all(isinstance(x,str) and x.strip() for x in (s,r,o,source)): raise ValueError('nonempty strings required')
        with self.db:
            self.emit('gnb.observation',{'from':'L5.user_input','to':'L1','payload':dict(subject=s,relation=r,object=o,source=source)})
            return self.record('observation',dict(subject=s,relation=r,object=o),source,1.)
    def observe_perception(self,p):
        # L4's interpretation is an observed model output, not established world knowledge.
        from perception_schema import validate_perception
        p=validate_perception(p)
        with self.db:
            self.emit('gnb.observation',{'from':'L4.mobile.semantic_estimate','to':'L1','payload':p})
            eid=self.record('observation',p,'L4.mobile.semantic_estimate',0.)
            self.activity(3,11)
            self.finish({'action':'perception_received','experience':eid,'modality':p['modality'],'labels':p['labels'],'description':p['description'],'scope':p['scope'],'features':[1,3,7,11]})
            return eid
    def observe_text(self,text,source):
        if not isinstance(text,str) or not text.strip() or not isinstance(source,str) or not source.strip():raise ValueError('text and source required')
        with self.db:
            self.emit('gnb.observation',{'from':'L5.user_input','to':'L1','payload':{'type':'text','source':source}})
            return self.record('observation',{'text':text},source,1.)
    def feedback(self,action,success):
        if type(success) is not bool: raise ValueError('boolean feedback required')
        return self.memory.record('feedback',{'action':str(action),'success':success},'user.feedback',1.)
    def opposition(self,r): return r[4:] if r.startswith('not_') else 'not_'+r
    def supported(self,eid):
        row=self.db.execute('SELECT s,r,o FROM rc3_claim WHERE eid=?',(eid,)).fetchone()
        if not row:return False
        s,r,o=row
        return not self.db.execute('SELECT 1 FROM rc3_claim WHERE s=? AND r=? AND o=?',(s,self.opposition(r),o)).fetchone()
    def valid_path(self,p):
        if not all(self.supported(e) for e in p['evidence']):return False
        if all(r=='is_a' for r in p['relations']):
            return not self.db.execute("SELECT 1 FROM rc3_claim WHERE s=? AND r='not_is_a' AND o=?",(p['path'][0],p['path'][-1])).fetchone()
        return True
    def ingest(self):
        row=self.db.execute('SELECT id,kind,payload,source,confidence FROM l2_experience WHERE id>? ORDER BY id LIMIT 1',(self.get('cursor',0),)).fetchone()
        if not row:return False
        eid,kind,raw,src,conf=row; p=json.loads(raw)
        with self.db:
            self.set('cursor',eid)
            # Do not train on own hypotheses or self-generated log feedback.
            if not self.trainable(kind,src): return True
            if kind=='feedback' and isinstance(p,dict) and isinstance(p.get('action'),str) and type(p.get('success')) is bool:
                self.db.execute('INSERT INTO rc3_action_value VALUES(?,?,?) ON CONFLICT(action) DO UPDATE SET success=success+excluded.success,failure=failure+excluded.failure',(p['action'],int(p['success']),int(not p['success'])))
                self.activity(9,10,12)
            label=self.label(kind,src,p)
            self._next_replay=0.0
            result=self.net.train(eid,label,self.encode_features(p,src),self.evidence_edges(p,src),src)
            if result:
                n=self.net.metrics()['samples']; loss=result['loss']
                old=self.get('appraisal',{'mean_loss':loss,'surprise':0.,'uncertainty':0.})
                mean=old['mean_loss']+(loss-old['mean_loss'])/n
                state={'mean_loss':mean,'surprise':max(0.,loss-old['mean_loss']),'uncertainty':loss,'competence':1-mean}
                self.set('appraisal',state)
                self.activity(2,3,6,11,12)
                self.emit('affect',{'values':state,'scope':'prediction diagnostics, not emotion claims'})
                # Data-derived stable tendencies, not assigned personality traits.
                self.db.execute('INSERT INTO rc3_profile VALUES(?,1,?) ON CONFLICT(name) DO UPDATE SET mean=(mean*n+excluded.mean)/(n+1),n=n+1',(label,loss))
                self.activity(10)
                # Compare models only when evidence has grown geometrically. Not a time trigger.
                if n>=8 and n>=2*self.get('last_lab_n',0) and not self.db.execute("SELECT 1 FROM rc3_agenda WHERE kind='evaluate_model' AND state='open'").fetchone() and not self.db.execute("SELECT 1 FROM rc3_commands WHERE port='L3.rc3.model_lab' AND processed=0").fetchone(): self.enqueue('evaluate_model',{'n':n})
                self.enqueue('simulate',{'sample':eid})
            if kind=='observation' and isinstance(p,dict) and all(isinstance(p.get(k),str) and p[k] for k in ('subject','relation','object')):
                s,r,o=(p[k] for k in ('subject','relation','object'))
                self.db.execute('INSERT OR IGNORE INTO rc3_claim VALUES(?,?,?,?,?)',(eid,s,r,o,src))
                self.inquiry.dirty=True
                if self.db.execute('SELECT 1 FROM rc3_claim WHERE s=? AND r=? AND o=?',(s,self.opposition(r),o)).fetchone():
                    self.net.inhibit('relation:'+r,'relation:'+self.opposition(r))
                    self.review_neural()
                self.enqueue('expand',{'path':[s,o],'evidence':[eid],'relations':[r]})
                # New edges re-open the relevant existing paths, not the whole agenda.
                for key,te,raw in self.db.execute('SELECT key,eid,payload FROM rc3_thought WHERE valid=1').fetchall():
                    t=json.loads(raw)
                    if not self.valid_path(t):
                        self.db.execute('UPDATE rc3_thought SET valid=0 WHERE key=?',(key,))
                        self.record('reflection',{'withdrawn':key,'reason':'contradictory observation','new_evidence':eid},'L1.internal.revision',1.,te)
                        self.emit('cognition',{'action':'revise','evidence':eid,'withdrawn':key,'features':[4,11,12]}); self.activity(4,11,12)
                    elif t['path'][-1]==s and o not in t['path']:
                        self.enqueue('expand',{'path':t['path']+[o],'evidence':t['evidence']+[eid],'relations':t['relations']+[r]})
                # A single-edge path can have completed before this new edge arrived.
                for pe,ps,pr in self.db.execute('SELECT eid,s,r FROM rc3_claim WHERE o=? AND eid!=?',(s,eid)):
                    if o!=ps:self.enqueue('expand',{'path':[ps,s,o],'evidence':[pe,eid],'relations':[pr,r]})
            if kind=='observation' and isinstance(p,dict) and isinstance(p.get('text'),str):self.enqueue('analyze_text',{'experience':eid})
            if src=='L1.runtime' and not self.get('inspection_requested',False): self.enqueue('inspect_self',{'identity':self.memory.identity,'version':'RC8'})
        return True
    def command(self,port,payload,context,aid,action,features,update):
        def accepted(rid):
            self.db.execute('INSERT INTO rc3_commands VALUES(?,?,?,0)',(rid,port,dump(context)))
            self.db.execute("UPDATE rc3_agenda SET state='done' WHERE id=?",(aid,))
            for k,v in update.items(): self.set(k,v)
            self.finish({'action':action,'request':rid,'features':features})
        return self.bus.submit(port,payload,on_submit=accepted)
    def responses(self):
        row=self.db.execute('SELECT c.id,c.port,c.context,j.result FROM rc3_commands c JOIN gnb_jobs j ON c.id=j.id WHERE c.processed=0 AND j.result IS NOT NULL ORDER BY j.stamp LIMIT 1').fetchone()
        if not row:return False
        rid,port,raw,result=row; p=json.loads(result); context=json.loads(raw)
        with self.db:
            self.db.execute('UPDATE rc3_commands SET processed=1 WHERE id=?',(rid,))
            event={'action':'tool_result','port':port,'ok':p['ok'],'request':rid,'features':[3,11]}
            if p['ok']:
                data=p['payload']
                if port=='L3.rc3.structure':
                    report=data['architecture']; self.set('self_model',{'identity':self.memory.identity,'files':len(report['files']),'issues':report['issues'],'hashes':{f['file']:f['sha256'] for f in report['files']}})
                    self.record('observation',{'request':rid,'report':report},'L1.internal.self_inspection',1.)
                    self.inquiry.dirty=True
                elif port=='L4.rc3.text':
                    self.record('observation',{'request':rid,'source_experience':context['experience'],'measurements':data},'L1.internal.text_analysis',1.)
                elif port=='L3.rc3.model_lab':
                    losses=data['losses']; order=self.net.get('order',1)
                    winner=min(losses,key=lambda k:losses[k]) if losses else str(order)
                    if data['evaluated'] and losses.get(winner,1)<losses.get(str(order),1):
                        self.net.activate_order(int(winner)); event['experimental_order']=int(winner); self.activity(12)
                    self.set('last_lab',data); self.record('reflection',data,'L1.internal.model_evaluation',1.)
            else: self.db.execute('INSERT INTO rc3_failures(stamp,operation,error) VALUES(?,?,?)',(time.time(),port,p.get('error','unknown')))
            self.activity(3,11); self.emit('cognition',event)
        return True
    def evidence_valid(self,e):
        return not self.db.execute('SELECT 1 FROM rc3_claim WHERE eid=?',(e,)).fetchone() or self.supported(e)
    def review_neural(self):
        for h in self.net.review_hypotheses(self.evidence_valid):
            eid=self.record('reflection',h,'L1.internal.neural_revision',0.)
            self.finish({'action':'revise_association','experience':eid,**h,'features':[4,11,12]})
    def neural_step(self):
        now=time.monotonic()
        if now<self._next_replay:return False
        with self.db:
            if not self.get('rc6_hypotheses_reviewed',False):
                self.review_neural();self.set('rc6_hypotheses_reviewed',True)
            result=self.net.reflect(self.evidence_valid)
            if not result:
                self._next_replay=now+0.25
                return False
            for h in result['hypotheses']:
                if any(self.db.execute('SELECT 1 FROM rc3_claim WHERE eid=?',(e,)).fetchone() and not self.supported(e) for e in h['evidence']):continue
                eid=self.record('reflection',h,'L1.internal.recurrent_hypothesis',0.)
                self.finish({'action':'recurrent_association','experience':eid,**h,'features':[1,3,5,7]})
            return True
    def step(self):
        # One L1 owner, fair turns for maintenance, symbolic work and both research methods.
        jobs=(self.neural_step,self.symbolic_step,self.inquiry.step,self.sensory_inquiry.step)
        for offset in range(len(jobs)):
            index=(self._turn+offset)%len(jobs)
            if jobs[index]():
                self._turn=(index+1)%len(jobs)
                return True
        self._turn=(self._turn+1)%len(jobs)
        return False
    def symbolic_step(self):
        # Fair alternation between evidence ingestion and independent reasoning.
        if self.responses():return True
        if not self.alternate:
            self.alternate=True
            if self.ingest(): return True
        self.alternate=False
        rows=self.db.execute("SELECT id,kind,payload FROM rc3_agenda WHERE state='open' ORDER BY id LIMIT 32").fetchall()
        row=rows[0] if rows else None
        # Learned prediction uncertainty can prioritize an alternative without losing others.
        # FIFO on alternating selections prevents starvation. The batch is a read optimization.
        if len(rows)>1 and self.get('prefer_uncertainty',False):
            def uncertainty(candidate):
                p=json.loads(candidate[2]); rels=p.get('relations',[])
                action=('derive' if rels and all(r=='is_a' for r in rels) else 'imagine_association') if candidate[1]=='expand' else candidate[1]
                successes,failures=self.db.execute('SELECT success,failure FROM rc3_action_value WHERE action=?',(action,)).fetchone() or (0,0)
                utility=(successes+1)/(successes+failures+2)
                if not rels:return utility
                prev=self.net.get('previous',None);ctx={'bias':1.}
                if prev is not None:ctx['out:'+prev]=1.
                v=self.net.predict(ctx,'out:'+rels[-1]);return utility+4*v*(1-v)
            row=max(rows,key=uncertainty)
        if row:
            with self.db:self.set('prefer_uncertainty',not self.get('prefer_uncertainty',False))
        if not row:return self.ingest()
        aid,kind,raw=row; p=json.loads(raw)
        try:
            if kind=='inspect_self':
                self.command('L3.rc3.structure',{},p,aid,'inspect_self',[7,8,9,11],{'inspection_requested':True})
                return True
            if kind=='analyze_text':
                raw=self.db.execute('SELECT payload FROM l2_experience WHERE id=?',(p['experience'],)).fetchone()[0]
                self.command('L4.rc3.text',{'text':json.loads(raw)['text']},p,aid,'analyze_text',[3,7,9],{})
                return True
            if kind=='evaluate_model':
                samples=[{'label':label,**json.loads(raw)} for label,raw in self.db.execute('SELECT s.actual,i.features FROM rc4_samples s JOIN rc4_input i ON s.eid=i.eid ORDER BY s.eid')]
                labels=[s['label'] for s in samples]
                self.command('L3.rc3.model_lab',{'labels':labels,'samples':samples},p,aid,'evaluate_model',[7,8,9,11,12],{'last_lab_n':len(labels)})
                return True
            with self.db:
                if kind=='expand':result=self.expand(p)
                elif kind=='simulate':result=self.simulate(p)
                else:raise ValueError('unknown agenda kind')
                self.db.execute("UPDATE rc3_agenda SET state='done' WHERE id=?",(aid,))
                if result:self.finish(result)
            return True
        except (ValueError,TypeError,KeyError,RuntimeError,OSError) as exc:
            with self.db:
                self.db.execute("UPDATE rc3_agenda SET state='failed',error=? WHERE id=?",(str(exc),aid))
                self.db.execute('INSERT INTO rc3_failures(stamp,operation,error) VALUES(?,?,?)',(time.time(),kind,str(exc)))
                self.emit('cognition.error',{'kind':kind,'error':str(exc),'agenda':aid})
        return True
    def finish(self,result):
        self.activity(*result['features']); self.emit('cognition',result)
        self.set('last_action',result['action'])
    def expand(self,p):
        path,ev,rels=p['path'],p['evidence'],p['relations']
        if not self.valid_path(p):return None
        key=digest(p)
        for eid,o,r in self.db.execute('SELECT eid,o,r FROM rc3_claim WHERE s=? ORDER BY eid',(path[-1],)):
            if o not in path and self.supported(eid):self.enqueue('expand',{'path':path+[o],'evidence':ev+[eid],'relations':rels+[r]})
        if len(ev)<2:return None
        if self.db.execute('SELECT 1 FROM rc3_thought WHERE key=?',(key,)).fetchone():return None
        transitive=all(r=='is_a' for r in rels)
        if transitive and self.db.execute('SELECT 1 FROM rc3_claim WHERE s=? AND r=? AND o=?',(path[0],'not_is_a',path[-1])).fetchone(): return None
        thought={**p,'status':'deduced_under_is_a_rule' if transitive else 'untested_association','scope':'symbolic chain, not verified world knowledge'}
        confidence=min(self.db.execute('SELECT confidence FROM l2_experience WHERE id=?',(e,)).fetchone()[0] for e in ev) if transitive else 0.
        eid=self.record('inference' if transitive else 'reflection',thought,'L1.internal.reasoning',confidence)
        self.db.execute('INSERT INTO rc3_thought VALUES(?,?,?,1)',(key,eid,dump(thought)))
        return {'action':'derive' if transitive else 'imagine_association','experience':eid,**thought,'features':[1,3,4 if transitive else 5,7,9]}
    def simulate(self,p):
        # Predictions are internal possibilities, not external facts or experiences.
        sample=self.db.execute('SELECT context,actual FROM rc4_samples WHERE eid=?',(p['sample'],)).fetchone()
        if not sample:return None
        previous=self.net.get('previous',None)
        earlier=self.net.get('earlier',None)
        if previous is None:return None
        context={'bias':1.,'out:'+previous:1.}
        if earlier is not None and self.net.get('order',1)==2:context['pair:'+digest([earlier,previous])]=1.
        predictions={name:self.net.predict(context,"out:"+name) for (name,) in self.db.execute("SELECT DISTINCT actual FROM rc4_samples ORDER BY actual")}
        signature=digest([context,predictions])
        if signature==self.get('last_simulation'):return None
        self.set('last_simulation',signature)
        payload={'context':context,'predictions':predictions,'trigger_sample':p['sample'],'model_trained_through':self.db.execute('SELECT max(eid) FROM rc4_samples').fetchone()[0],'scope':'internal forecast of observed event classes, independent sigmoid scores'}
        eid=self.record('reflection',payload,'L1.internal.simulation',1.)
        return {'action':'simulate','experience':eid,**payload,'features':[1,4,5,7,8,11]}
    def status(self):
        return {'sensory_inquiry':self.sensory_inquiry.metrics(),'inquiry':self.inquiry.metrics(),'identity':self.memory.identity,'agenda':dict(self.db.execute('SELECT state,count(*) FROM rc3_agenda GROUP BY state')),'network':self.net.metrics(),'appraisal':self.get('appraisal',{}),'self_model':self.get('self_model',{}),'last_action':self.get('last_action'),'activity':{n:{'count':c,'last':t} for n,c,t in self.db.execute('SELECT * FROM rc3_activity')},'thoughts':self.db.execute('SELECT count(*) FROM rc3_thought WHERE valid=1').fetchone()[0],'failures':self.db.execute('SELECT count(*) FROM rc3_failures').fetchone()[0],'pending_gnb':self.db.execute('SELECT count(*) FROM rc3_commands WHERE processed=0').fetchone()[0], 'action_feedback':{a:{'success':s,'failure':f} for a,s,f in self.db.execute('SELECT * FROM rc3_action_value')}, 'last_model_evaluation':self.get('last_lab',{})}
