"""Single owner, compatible L2 database, external STOP. No automatic network access."""
import fcntl, hashlib, json, queue, shutil, sqlite3, threading, time
from concurrent.futures import Future
from pathlib import Path
from L2_cognitive.memory import Memory
from L2_cognitive.async_brainstem import AsyncBrainstem
from L3_self_evolution.structural import inspect
from L3_self_evolution.model_lab import evaluate
from red_core import RedCore
from passive_processing import analyze_text
from unicode_text import safe_text

class InstanceBusy(RuntimeError): pass

class Runtime:
    def __init__(self,path,root=None,**kwargs):
        if kwargs.get('network'): raise ValueError('External network tools are not enabled in this core')
        self.path=Path(path).resolve(); self.path.parent.mkdir(parents=True,exist_ok=True)
        # Only the distributed source tree, never arbitrary user paths.
        self.root=Path(__file__).resolve().parent
        self.q=queue.Queue(); self.ready=Future(); self.stop=threading.Event(); self.error=None
        self.thread=threading.Thread(target=self.run,name='Ghost-L1'); self.thread.start()
        self.ready.result()
    def run(self):
        db=bus=lock=identity_lock=None
        try:
            lock=open(str(self.path)+'.lock','a')
            try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError as exc: raise InstanceBusy('Database in use') from exc
            db=sqlite3.connect(self.path); db.execute('PRAGMA journal_mode=WAL'); db.execute('PRAGMA foreign_keys=ON')
            mem=Memory(db)
            folder=Path.home()/'.cache/ghost-native/locks'; folder.mkdir(parents=True,exist_ok=True)
            identity_lock=open(folder/(hashlib.sha256(mem.identity.encode()).hexdigest()+'.lock'),'a')
            try: fcntl.flock(identity_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError as exc: raise InstanceBusy('Identity in use') from exc
            bus=AsyncBrainstem(mem)
            # Never revive an unknown legacy tool request under new policy.
            with db:
                db.execute("UPDATE gnb_jobs SET state='interrupted' WHERE state='queued' AND port NOT IN ('L3.rc3.structure','L3.rc3.model_lab','L4.rc3.text')")
            bus.register('L3.rc3.structure',lambda _: inspect(self.root)); bus.register('L3.rc3.model_lab',evaluate); bus.register('L4.rc3.text',analyze_text)
            core=RedCore(mem,bus); cycles=0
            from l1_identity import restore_interlocutor
            restore_interlocutor(core)
            self.ready.set_result(True)
            last_resource_check=0.
            cortex_pending=None; unified_pending=None; practice_pending=None; learning=None; qwen_pending=None
            while not self.stop.is_set():
                try:
                    op,args,f=self.q.get_nowait()
                except queue.Empty: op=None
                if op:
                    try:
                        if op=='status':
                            from l1_identity import profile
                            v={**core.status(),'cognitive_cycles':cycles,'identity_profile':profile(core)}
                        elif op in ('learning_status','learning_mode','learning_sample','learning_commit','learning_feedback'):
                            from neural_learning16 import Learning
                            if learning is None:learning=Learning(core)
                            method={'learning_status':learning.status,'learning_mode':learning.set_mode,'learning_sample':learning.sample,'learning_commit':learning.commit,'learning_feedback':learning.feedback}[op]
                            v=method(*args)
                        elif op=='cortex_authorize':
                            from cortex_gate import authorize
                            import copy
                            cortex_pending=authorize(args[0]);v=copy.deepcopy(cortex_pending)
                        elif op=='cortex_input':
                            from cortex_gate import authorize_input
                            import copy
                            cortex_pending=authorize_input(*args);v=copy.deepcopy(cortex_pending)
                        elif op=='cortex_assess':
                            from cortex_gate import assess
                            if cortex_pending is None:raise ValueError('no L1 authorization')
                            decision=cortex_pending;cortex_pending=None
                            v=assess(decision,*args)
                        elif op=='unified_practice_decide':
                            from unified_dialogue import practice
                            import copy
                            practice_pending=practice(args[0]);v=copy.deepcopy(practice_pending)
                        elif op=='unified_practice_assess':
                            from ghost_live import validate_snapshot
                            before,after,concepts,candidate,*traces=args
                            if practice_pending is None:raise ValueError('no L1 exercise decision')
                            p=practice_pending;practice_pending=None
                            validate_snapshot(before);validate_snapshot(after)
                            if after['cycle']<=before['cycle'] or not after['ack'] or not 0<=time.time()-after['wall_time']<=15:raise ValueError('invalid GPU measurement')
                            from semantic_transport import verify
                            if len(traces)>1:raise ValueError('unexpected transport arguments')
                            transport=verify(traces[0] if traces else [],p['concepts'],before,after)
                            v={'accepted':transport['verified'] and concepts==p['concepts'] and candidate==p['expected'],'transport':transport,'memory_write':False,'publication':False}
                        elif op=='unified_decide':
                            qwen_pending=None
                            from l1_dialogue import decide
                            from sensory_dialogue import visual_query
                            from unified_dialogue import native,reported_context,reported_answer
                            from language_route import translation_word
                            import copy
                            eid,vision,*extension=args
                            row=db.execute('SELECT payload,source FROM l2_experience WHERE id=?',(eid,)).fetchone()
                            if not row or row[1]!='user.live.text':raise ValueError('invalid L1 dialogue input')
                            text=json.loads(row[0])['text'];packet=decide(core,text,eid)
                            context=reported_context(text)
                            if extension and extension[0] is not None and translation_word(text) is not None:
                                packet={'kind':'lexical06','lang':packet['lang'],'lexical':extension[0]};reply=native(packet)
                            elif context:
                                with db:core.set('unified_user_observation_v12',eid)
                                packet={'kind':'reported_context','lang':'fi' if text.casefold().startswith('havainto:') else 'en','evidence':[eid]}
                                reply='Tallensin käyttäjän ilmoittaman havainnon. Voit kysyä sen väriä, esinettä tai sijaintia.' if packet['lang']=='fi' else 'Recorded your reported observation. You can ask about its color, object or location.'
                            elif visual_query(text):
                                packet={'kind':'visual_observation','lang':packet['lang'],'vision':vision};reply=native(packet)
                            else:
                                ref=core.get('unified_user_observation_v12'); prior=db.execute('SELECT payload,source FROM l2_experience WHERE id=?',(ref,)).fetchone() if type(ref) is int and ref<eid else None
                                report=reported_answer(json.loads(prior[0])['text'],text) if prior and prior[1]=='user.live.text' else None
                                if report:
                                    packet={**report,'kind':'neural_report','evidence':[ref]};reply=None
                                else:reply=native(packet)
                            unified_pending=(eid,packet,reply)
                            v=copy.deepcopy({'packet':packet,'reply':reply})
                        elif op=='qwen_reinterpret':
                            # Only the L1 owner may select a canonical read-only decision.
                            import copy
                            from qwen_language17 import canonical_intent,FALLBACK
                            from l1_dialogue import decide
                            from unified_dialogue import native
                            eid,proposal=args
                            if unified_pending is None or unified_pending[0]!=eid:raise ValueError('no pending L1 decision')
                            _,packet,reply=unified_pending
                            text=json.loads(db.execute('SELECT payload FROM l2_experience WHERE id=?',(eid,)).fetchone()[0])['text']
                            if packet['kind'] in FALLBACK:
                                query=canonical_intent(proposal,text,packet.get('lang','fi'))
                                if query:
                                    alternative=decide(core,query,eid)
                                    if alternative['kind'] not in FALLBACK:
                                        alternative['lang']=packet['lang'];packet=alternative;reply=native(packet)
                                        unified_pending=(eid,packet,reply)
                            v=copy.deepcopy({'packet':packet,'reply':reply})
                        elif op=='qwen_context':
                            from qwen_language17 import build_context
                            import copy
                            eid,=args
                            if unified_pending is None or unified_pending[0]!=eid:raise ValueError('no pending L1 decision')
                            _,packet,reply=unified_pending
                            if packet['kind']=='neural_report':raise ValueError('GPU verified language route remains native')
                            text=json.loads(db.execute('SELECT payload FROM l2_experience WHERE id=?',(eid,)).fetchone()[0])['text']
                            qwen_pending=(eid,build_context(db,eid,packet,reply,text))
                            v=copy.deepcopy(qwen_pending[1])
                        elif op=='qwen_delivery':
                            from qwen_language17 import validate_draft,display
                            eid,delivery,draft=args
                            if qwen_pending is None or qwen_pending[0]!=eid:raise ValueError('no authorized language context')
                            _,ctx=qwen_pending;qwen_pending=None
                            row=db.execute("SELECT payload FROM l2_experience WHERE id=? AND source='L1.internal.live_reply'",(delivery,)).fetchone()
                            if not row:raise ValueError('missing L1 delivery')
                            original=json.loads(row[0])
                            if original.get('trigger_id')!=eid or original.get('neural_accepted'):raise ValueError('invalid draft delivery')
                            draft=validate_draft(draft,ctx)
                            rendered=display(original['text'],ctx['decision_kind'],draft)
                            with db:
                                if db.execute('SELECT 1 FROM live_dialogue_delivery WHERE mode=? AND trigger=?',('qwen_draft',eid)).fetchone():raise ValueError('duplicate Qwen draft')
                                # Separate source: never treated as identity, observation or verified thought.
                                did=core.record('reflection',{'trigger_id':eid,'l1_delivery':delivery,'text':rendered,'draft':draft,'scope':'unverified language experiment; not factual evidence'},'L1.internal.qwen_draft',0.)
                                db.execute('INSERT INTO live_dialogue_delivery VALUES(?,?,?)',('qwen_draft',eid,did))
                            v=rendered
                        elif op=='unified_commit':
                            eid,measurement,candidate,*concepts=args
                            if unified_pending is None or unified_pending[0]!=eid:raise ValueError('unapproved L1 delivery')
                            _,packet,reply=unified_pending;unified_pending=None
                            row=db.execute("SELECT payload,source FROM l2_experience WHERE id=?",(measurement,)).fetchone()
                            if not row or row[1]!='L1.internal.live_measure':raise ValueError('missing GPU measurement record')
                            measured=json.loads(row[0]);before=measured['before'];after=measured['after']
                            from ghost_live import validate_snapshot
                            validate_snapshot(before);validate_snapshot(after)
                            if measured['input_experience']!=eid or after['cycle']<=before['cycle'] or not after['ack']:raise ValueError('mismatched GPU measurement')
                            neural=packet['kind']=='neural_report';accepted=False;transport=None
                            if neural:
                                from semantic_transport import verify
                                if len(concepts)>2:raise ValueError('unexpected transport arguments')
                                transport=verify(concepts[1] if len(concepts)==2 else [],packet['concepts'],before,after)
                                accepted=bool(transport['verified'] and concepts[0]==packet['concepts'] and candidate==packet['expected'])
                                fi=packet['lang']=='fi'
                                if accepted:reply=('Käyttäjän ilmoittamasta havainnosta: «' if fi else 'From your reported observation: «')+candidate+'»'
                                else:reply='Merkitysväylän tai kielialueen vastausta ei voitu varmentaa.' if fi else 'The semantic transport or language output could not be verified.'
                            elif reply!=candidate:raise ValueError('native text changed')
                            saved={k:x for k,x in packet.items() if k not in ('expected','text')}
                            if transport is not None:saved['semantic_transport']=transport
                            origin='L1_unified_neural_v14' if accepted else 'L1_unified_native_v12'
                            with db:
                                db.execute('CREATE TABLE IF NOT EXISTS live_dialogue_delivery(mode TEXT, trigger INTEGER, eid INTEGER, PRIMARY KEY(mode,trigger))')
                                if db.execute('SELECT 1 FROM live_dialogue_delivery WHERE mode=? AND trigger=?',('user',eid)).fetchone():raise ValueError('duplicate L1 delivery')
                                delivery=core.record('reflection',{'trigger_type':'user','trigger_id':eid,'measurement':measurement,'text':reply,'origin':origin,'decision':saved,'scope':'communication record, not independent factual evidence','neural_accepted':accepted},'L1.internal.live_reply',0.)
                                db.execute('INSERT INTO live_dialogue_delivery VALUES(?,?,?)',('user',eid,delivery))
                            v={'reply':reply,'neural_accepted':accepted,'delivery':delivery,'transport':transport}
                        elif op=='unified_history':
                            v=[]
                            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='live_dialogue_delivery'").fetchone():
                                rows=db.execute("SELECT u.payload,u.stamp,a.payload,a.stamp FROM live_dialogue_delivery d JOIN l2_experience u ON u.id=d.trigger JOIN l2_experience a ON a.id=d.eid WHERE d.mode='user' AND a.source='L1.internal.live_reply' ORDER BY a.id DESC")
                                budget=2*1024*1024
                                for raw,stamp,answer,astamp in rows:
                                    a=json.loads(answer);u=json.loads(raw)
                                    if a.get('origin') not in ('L1_unified_neural_v12','L1_unified_native_v12','L1_unified_neural_v14'):continue
                                    pair=[{'role':'user','text':u['text'],'stamp':stamp},{'role':'assistant','text':(('[Kielialue] [GPU-varmennettu] ' if a.get('origin')=='L1_unified_neural_v14' else '[Kielialue] ') if a.get('neural_accepted') else '[L1] ')+a['text'],'stamp':astamp}]
                                    draft_row=db.execute("SELECT x.payload FROM live_dialogue_delivery d JOIN l2_experience x ON x.id=d.eid WHERE d.mode='qwen_draft' AND d.trigger=? AND x.source='L1.internal.qwen_draft'",(a['trigger_id'],)).fetchone()
                                    if draft_row:pair[1]['text']=json.loads(draft_row[0])['text']
                                    cost=sum(len(x['text'].encode('utf-8'))+128 for x in pair)
                                    if cost>budget and v:break
                                    budget-=cost;v.extend(reversed(pair))
                                v.reverse()
                        elif op=='identity_profile':
                            from l1_identity import profile,candidates
                            v={**profile(core),'historical_candidates':candidates(core)}
                        elif op=='identity_confirm':
                            from l1_identity import confirm
                            v=confirm(core,*args)
                        elif op=='live_prepare':
                            line,source=args
                            if not isinstance(line,str) or not 1<=len(line)<=2000 or source not in ('user.live.text','user.live.transcript'):raise ValueError('invalid live input')
                            line=safe_text(line)
                            eid=core.observe_text(line,source)
                            from l1_identity import observe_user
                            observe_user(core,line,eid)
                            group=int.from_bytes(hashlib.sha256(line.casefold().encode()).digest()[:4],'little')%(2000000//8192)
                            v={'experience':eid,'group':group}
                        elif op=='text_language':
                            mode,=args
                            if mode not in ('fi','en','auto'):raise ValueError('invalid language')
                            with db:core.set('live_text_language',mode)
                            v=mode
                        elif op in ('text_decide','dialogue_decide'):
                            from l1_dialogue import decide
                            eid,*vision=args
                            row=db.execute("SELECT payload,source FROM l2_experience WHERE id=?",(eid,)).fetchone()
                            if not row or row[1]!='user.live.text':raise ValueError('invalid dialogue input')
                            v=decide(core,json.loads(row[0])['text'],eid)
                            if op=='dialogue_decide' and vision:
                                v={'kind':'visual_observation','lang':v['lang'],'vision':vision[0]}
                            # Only the L1 owner creates and stores the semantic decision.
                            if op=='text_decide':
                                with db:core.set('live_text_pending',{'eid':eid,'packet':v})
                        elif op=='text_commit':
                            eid,measurement,reply=args
                            pending=core.get('live_text_pending',{})
                            if pending.get('eid')!=eid:raise ValueError('no matching L1 decision')
                            packet=pending['packet']
                            if reply!=json.dumps(packet,ensure_ascii=False,sort_keys=True):raise ValueError('structured output changed L1 content')
                            v=mem.record('reflection',{'input_experience':eid,'measurement':measurement,'text':reply,'origin':'L1_native_dialogue','act':packet},'L1.internal.live_reply',0.)
                            with db:core.set('live_text_pending',{})
                        elif op=='communication_decide':
                            from communication import decide_event
                            v=decide_event(core,*args)
                        elif op=='virtual_touch':
                            from virtual_touch import validate_touch
                            p=validate_touch(args[0])
                            with db:
                                v=core.record('observation',p,'L4.mobile.virtual_touch',1.)
                                core.finish({'action':'perception_received','experience':v,'modality':'virtual_touch','description':p,'scope':'virtual input only, no inferred emotion','features':[3,11]})
                        elif op=='dialogue_context':
                            # Read-only context for L1's local semantic inference component.
                            import re
                            from l1_dialogue import language
                            mode,text,trigger,*extra=args
                            floor=extra[0] if extra else 0
                            if mode not in ('user','event') or not isinstance(text,str):raise ValueError('invalid trigger')
                            if mode=='user':
                                row=db.execute("SELECT payload,source FROM l2_experience WHERE id=?",(trigger,)).fetchone()
                                if not row or row[1]!='user.live.text' or json.loads(row[0]).get('text')!=text:raise ValueError('input mismatch')
                                lang=language(core,text)
                            else:
                                lang=core.get('live_text_language','auto')
                                if lang=='auto':lang=core.get('live_text_last_language','en')
                            terms=set(re.findall(r'[^\W_]{3,}',text.casefold()))
                            rows=db.execute("SELECT id,kind,payload,source FROM l2_experience WHERE source LIKE 'user.%' OR source='L1.internal.live_reply' OR kind='inference' ORDER BY id DESC LIMIT 1000").fetchall()
                            history=[]; memories=[]; budget=48000
                            for i,k,raw,src in rows:
                                p=json.loads(raw)
                                if not isinstance(p,dict):continue
                                if p.get('origin') in ('L1_native_dialogue','native_measurement'):continue
                                value=p.get('text')
                                role=None
                                if src in ('user.live.text','user.live.transcript'):
                                    if mode=='user' and i>=trigger:continue
                                    if i>floor and isinstance(value,str) and not value.startswith('/'):role='user'
                                elif src=='L1.internal.live_reply':
                                    # Legacy generated turns remain archived, not replayed.
                                    if i<=floor or p.get('origin')!='L1_native_identity':continue
                                    # Generated text, never an independent factual memory.
                                    if p.get('trigger_type')=='user' and mode=='user' and p.get('trigger_id',0)>=trigger:continue
                                    if p.get('trigger_type')=='user' and isinstance(value,str):role='assistant'
                                if role:
                                    if budget>0 and value.strip():
                                        piece=value[:min(2000,budget)]
                                        history.append({'role':role,'content':piece});budget-=len(piece)
                                    continue
                                if src=='L1.internal.live_reply':continue
                                if mode=='user' and i>=trigger:continue
                                if isinstance(value,str) and value.startswith('/'):continue
                                if not isinstance(value,str):value=json.dumps(p,ensure_ascii=False)
                                memories.append({'id':i,'kind':k,'source':src,'text':value[:1500]})
                            from memory_context import retrieve
                            selected,associations=retrieve(db,terms,memories,trigger if mode=='user' else None)
                            memory_count=db.execute("SELECT count(*) FROM l2_experience WHERE kind='observation' AND source LIKE 'user.%'"+(" AND id<?" if mode=='user' else ''),(trigger,) if mode=='user' else ()).fetchone()[0]
                            from l1_identity import profile
                            v={'identity':mem.identity,'identity_profile':profile(core),'language':lang,'records':sorted(selected,key=lambda x:x['id']),'history':list(reversed(history)),'memory_count':memory_count,'associations':associations,'last_action':core.get('last_action')}
                        elif op=='dialogue_commit':
                            mode,trigger,measurement,reply,*extra=args
                            decision=extra[0] if extra else None
                            if mode not in ('user','event') or not isinstance(reply,str) or not reply.strip():raise ValueError('invalid L1 text')
                            if mode=='user':
                                if isinstance(decision,dict) and decision.get('kind') in ('identity','interlocutor_identity'):
                                    from l1_identity import render
                                    if reply!=render(decision):raise ValueError('identity text differs from L1 registry')
                                if isinstance(decision,dict) and decision.get('kind')=='visual_observation':
                                    from sensory_dialogue import render
                                    if reply!=render(decision):raise ValueError('visual report differs from evidence')
                                row=db.execute("SELECT source FROM l2_experience WHERE id=?",(trigger,)).fetchone()
                                if not row or row[0]!='user.live.text':raise ValueError('invalid input reference')
                            else:
                                row=db.execute("SELECT topic FROM l2_bus WHERE id=?",(trigger,)).fetchone()
                                if not row or row[0]!='cognition':raise ValueError('invalid event reference')
                                if not isinstance(decision,dict) or decision.get('act')!='communicate':raise ValueError('missing L1 communication decision')
                                registered=db.execute('SELECT event_id FROM l1_communication_v5 WHERE key=?',(decision.get('decision_key'),)).fetchone()
                                if not registered or registered[0]!=trigger:raise ValueError('unregistered L1 communication decision')
                            with db:
                                db.execute('CREATE TABLE IF NOT EXISTS live_dialogue_delivery(mode TEXT, trigger INTEGER, eid INTEGER, PRIMARY KEY(mode,trigger))')
                                if db.execute('SELECT 1 FROM live_dialogue_delivery WHERE mode=? AND trigger=?',(mode,trigger)).fetchone():raise ValueError('duplicate L1 delivery')
                                v=core.record('reflection',{'trigger_type':mode,'trigger_id':trigger,'measurement':measurement,'text':reply,'origin':'L1_native_identity' if isinstance(decision,dict) and decision.get('kind') in ('identity','interlocutor_identity') else 'L1_native_visual_report' if isinstance(decision,dict) and decision.get('kind')=='visual_observation' else 'L1_local_semantic_model','bridge_version':5.1,'decision':decision,'scope':'generated text; not verified facts or subjective experience'},'L1.internal.live_reply',0.)
                                db.execute('INSERT INTO live_dialogue_delivery VALUES(?,?,?)',(mode,trigger,v))
                        elif op=='dialogue_floor':
                            v=db.execute('SELECT coalesce(max(id),0) FROM l2_experience').fetchone()[0]
                        elif op=='dialogue_cursor':
                            v=db.execute('SELECT coalesce(max(id),0) FROM l2_bus').fetchone()[0]
                        elif op=='live_context':
                            # Bounded existing L2 records, with provenance; no model gets SQL access.
                            import re
                            terms=set(re.findall(r'[^\W_]{3,}',args[0].casefold()))
                            rows=db.execute("SELECT id,kind,payload,source FROM l2_experience WHERE source LIKE 'user.%' OR source='L1.internal.live_reply' OR kind='inference' ORDER BY id DESC LIMIT 1000").fetchall()
                            recent=rows[:4]; used={r[0] for r in recent}
                            ranked=sorted(rows[4:],key=lambda r:-len(terms & set(re.findall(r'[^\W_]{3,}',r[2].casefold()))))
                            selected=recent+[r for r in ranked if r[0] not in used and terms & set(re.findall(r'[^\W_]{3,}',r[2].casefold()))][:4]
                            v={'identity':mem.identity,'recent':[{'id':i,'kind':k,'payload':raw[:400],'source':src} for i,k,raw,src in sorted(selected)],'self_model':str(core.get('self_model',{}))[:500]}
                        elif op=='live_measure':
                            eid,before,after=args
                            v=mem.record('reflection',{'input_experience':eid,'before':before,'after':after,'scope':'measured simulated network state; not a feeling report'},'L1.internal.live_measure',1.)
                        elif op=='live_reply':
                            eid,measurement,reply,origin=args
                            if origin not in ('native_measurement','local_language_model') or not isinstance(reply,str) or not 1<=len(reply)<=4000:raise ValueError('invalid reply')
                            v=mem.record('reflection',{'input_experience':eid,'measurement':measurement,'text':reply,'origin':origin},'L1.internal.live_reply',0.)
                        elif op=='poll': v=mem.poll(*args)
                        elif op in ('observe','observe_text','observe_perception','feedback'): v=getattr(core,op)(*args)
                        elif op=='infer':
                            v=[json.loads(raw) for (raw,) in db.execute('SELECT payload FROM rc3_thought WHERE valid=1') if json.loads(raw)['path'][0]==args[0]]
                        elif op=='visual_observe':
                            path,observation,source,confidence=args
                            if not isinstance(observation,str) or not observation.strip(): raise ValueError('observation required')
                            # Read a caller-supplied image only; no vision model is installed.
                            with Path(path).open('rb') as image: digest=hashlib.file_digest(image,'sha256').hexdigest()
                            v=mem.record('observation',{'digest':digest,'description':observation,'scope':'supplied description; not independently interpreted'},source,confidence)
                        else: raise ValueError('unsupported operation')
                        f.set_result(v)
                    except Exception as exc: f.set_exception(exc)
                if time.monotonic()-last_resource_check>2:
                    last_resource_check=time.monotonic()
                    if shutil.disk_usage(self.path.parent).free<64*1024*1024:raise OSError("External storage safety guard: under 64 MiB free")
                bus.pump()
                changed=core.step(); cycles+=int(changed)
                # Technical scheduler yield only, not a cognitive action or time limit.
                if not changed and not op:self.stop.wait(.025)
            bus.close(); bus=None
            while core.responses(): pass
        except BaseException as exc:
            self.error=exc
            if not self.ready.done(): self.ready.set_exception(exc)
        finally:
            if bus:
                try:bus.close()
                except Exception:pass
            if db:db.close()
            if identity_lock:identity_lock.close()
            if lock:lock.close()
            while True:
                try:_,_,f=self.q.get_nowait(); f.set_exception(RuntimeError('Runtime stopped'))
                except queue.Empty:break
    def call(self,op,*args):
        if self.stop.is_set() or not self.thread.is_alive():raise RuntimeError('Runtime stopped') from self.error
        f=Future(); self.q.put((op,args,f)); return f.result(timeout=30)
    def close(self):
        self.stop.set(); self.thread.join()
        if self.error:raise RuntimeError('Runtime failed') from self.error
    def __enter__(self):return self
    def __exit__(self,*args):self.close()
