#!/usr/bin/env python3
"""One L1 runtime, one memory, continuous GPU, nonblocking text UI."""
import argparse,json,os,queue,signal,socket,subprocess,sys,threading,time
from pathlib import Path
from contextlib import contextmanager, ExitStack
from mobile_gateway import Gateway
from live_chat import LiveChat
from ghost_live import NeuralWorker,prepare_memory,ROOT,DB
from red_runtime import Runtime
from l1_semantic import LocalSemantic, MODEL_STEM, CONTEXT_SIZE
from unicode_text import safe_text

DEFAULT_SOURCE=ROOT.parent/'Ghost_Recovery5_Evidence_Bridge/runs/live/ghost_test.db'
STOP_FILE=Path.home()/'.config/ghost-ai/STOP'

def check_stop():
    if STOP_FILE.exists():raise KeyboardInterrupt('External STOP active')
# L1 decides explicit communication from new evidence, not from arbitrary event types.

@contextmanager
def model_service(model,port,external=False):
    process=None; log=None
    try:
        try:model.models(); ready=True
        except Exception:ready=False
        if not ready:
            if external:raise RuntimeError('FinGPT Large server not available or wrong model; check /api/v1/model')
            # Never start on a port already occupied by another service.
            with socket.socket() as sock:
                sock.bind(('127.0.0.1',port))
            binary=Path.home()/'GhostAI/runtime/koboldcpp/koboldcpp'
            weights=Path.home()/'GhostAI/models'/f'{MODEL_STEM}.gguf'
            if not binary.is_file() or not weights.is_file():raise FileNotFoundError(f'KoboldCpp or model missing: {binary}, {weights}')
            DB.parent.mkdir(parents=True,exist_ok=True)
            log=(DB.parent/'l1_model.log').open('a',encoding='utf-8')
            process=subprocess.Popen([str(binary),'--model',str(weights),'--host','127.0.0.1','--port',str(port),'--contextsize',str(CONTEXT_SIZE),'--gpulayers','0','--threads','4'],stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            print('L1: paikallinen FinGPT Large käynnistyy CPU:lla. Loki: '+str(DB.parent/'l1_model.log'),flush=True)
            deadline=time.monotonic()+180
            while True:
                check_stop()
                if process.poll() is not None:raise RuntimeError('KoboldCpp stopped; see l1_model.log')
                try:model.models();break
                except Exception:
                    if time.monotonic()>deadline:raise RuntimeError('KoboldCpp startup failed; see l1_model.log')
                    time.sleep(.5)
        yield model
    finally:
        if process:
            # Only the session created by this invocation, including forked children.
            try:os.killpg(process.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            try:process.wait(timeout=5)
            except subprocess.TimeoutExpired:pass
            try:os.killpg(process.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            process.wait(timeout=5)
        if log:log.close()

class Dialogue:
    def __init__(self,r,nn,model,emit,report,cursor=None,vision=None):
        self.r=r;self.nn=nn;self.model=model;self.emit=emit;self.report=report;self.vision=vision or (lambda: {'status':'unavailable'})
        self.floor=r.call('dialogue_floor');self.cursor=r.call('dialogue_cursor') if cursor is None else cursor;self.pending=queue.Queue();self.results=queue.Queue();self.inflight=None;self.user_revision=0
    def submit(self,line):
        # Persist the input on reception, even if a model request is already in flight.
        line=safe_text(line)
        if not line.strip():return
        p=self.r.call('live_prepare',line,'user.live.text');self.user_revision+=1;self.pending.put((line,p))
    def user_job(self,entry):
        line,p=entry;eid=p['experience'];before,after=self.nn.pulse(p['group'])
        mid=self.r.call('live_measure',eid,before,after)
        from sensory_dialogue import visual_query
        vision=self.vision() if visual_query(line) else None
        decision=self.r.call('dialogue_decide',eid,vision) if vision is not None else self.r.call('dialogue_decide',eid)
        return {'mode':'user','id':eid,'text':line,'measurement':mid,'context':self.r.call('dialogue_context','user',line,eid,self.floor),'decision':decision,'snapshot':after}
    def next_event(self):
        # Triggered by actual new symbolic L1 events, never by a speech timer.
        for event in self.r.call('poll',self.cursor,100):
            self.cursor=event['id']
            if event['topic']!='cognition':continue
            decision=self.r.call('communication_decide',event['id'],self.floor)
            if decision is None:continue
            raw=json.dumps(decision,ensure_ascii=False)
            return {'mode':'event','id':event['id'],'text':raw,'measurement':None,'context':self.r.call('dialogue_context','event',raw,event['id'],self.floor),'decision':decision,'snapshot':self.nn.snapshot()}
        return None
    def _generate(self,job):
        try:self.results.put((job,self.model.generate(job),None))
        except Exception as e:self.results.put((job,None,e))
    def tick(self):
        # Only the main session commits and displays completed outputs.
        if self.inflight is not None:
            try:job,reply,error=self.results.get_nowait()
            except queue.Empty:return
            self.inflight=None
            if job['mode']=='event' and job['user_revision']!=self.user_revision:
                # A later user message supersedes this unsolicited candidate; never requeue it.
                if hasattr(self.model,'log'):self.model.log({'phase':'event_superseded','trigger_id':job['id']})
                return
            if error:self.report('L1 language backend: '+repr(error));return
            if reply is not None:
                if not isinstance(reply,str) or not reply.strip():
                    self.report('L1 returned invalid text');return
                text=reply
                self.r.call('dialogue_commit',job['mode'],job['id'],job['measurement'],text,job.get('decision'))
                self.emit(text)
            return
        try:line=self.pending.get_nowait()
        except queue.Empty:job=self.next_event()
        else:job=self.user_job(line)
        if job is not None:
            job['user_revision']=self.user_revision
            self.inflight=job
            threading.Thread(target=self._generate,args=(job,),daemon=True,name='L1-semantic').start()

def symbolic_command(runtime,nn,line):
    if not line.startswith(('/observe ','/infer ','/recall ')):
        raise ValueError('explicit symbolic command required')
    prepared=runtime.call('live_prepare',line,'user.live.text')
    eid=prepared['experience'];before,after=nn.pulse(prepared['group'])
    mid=runtime.call('live_measure',eid,before,after)
    packet=runtime.call('text_decide',eid)
    reply=json.dumps(packet,ensure_ascii=False,sort_keys=True)
    nn.snapshot()
    runtime.call('text_commit',eid,mid,reply)
    return reply


def main():
    os.umask(0o077)
    check_stop()
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path);parser.add_argument('--lang',choices=['auto','fi','en']);parser.add_argument('--llm-port',type=int,default=5001);parser.add_argument('--external-model',action='store_true');parser.add_argument('--trace-language',action='store_true');parser.add_argument('--mobile',action=argparse.BooleanOptionalAction,default=True);parser.add_argument('--mobile-port',type=int,default=8788);args=parser.parse_args()
    token=None
    if args.mobile:
        import secrets
        token_path=Path.home()/'.ghost_mobile_token'
        if token_path.exists():token=token_path.read_text().strip()
        else:
            token=secrets.token_urlsafe(48)
            with token_path.open('x') as f:f.write(token+'\n')
        if len(token)<32:parser.error('Invalid ~/.ghost_mobile_token')
    source=args.source if args.source is not None else (DEFAULT_SOURCE if not DB.exists() else None)
    uid=prepare_memory(source);print('Ghost Recovery 5.1 Sensory Bridge | Identity:',uid,flush=True)
    signal.signal(signal.SIGTERM,lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    command=[str(ROOT/'neural/ghost_nn_live'),'soft','2.45','6000','free','chem8','base','0','0','250']
    with Runtime(DB) as r:
        if r.call('status')['identity']!=uid:raise RuntimeError('identity mismatch')
        if args.lang:r.call('text_language',args.lang)
        cursor=r.call('dialogue_cursor')
        with NeuralWorker(command,DB.parent/'live_state.json') as nn,model_service(LocalSemantic(args.llm_port,trace=DB.parent/'language_trace.jsonl' if args.trace_language else None),args.llm_port,args.external_model) as model, ExitStack() as stack:
            cap=model.context_limit()
            print(f'FinGPT context: {cap} / target {CONTEXT_SIZE} tokens',flush=True)
            chat=LiveChat()
            if args.mobile:
                gateway=Gateway(r,token,args.mobile_port,output=DB.parent,chat=chat,telemetry=nn.snapshot,stop_check=STOP_FILE.exists)
                stack.callback(gateway.close)
                print(f'Mobile gateway: 127.0.0.1:{args.mobile_port} | sama L1 ja muisti',flush=True)
            lines=queue.Queue()
            def reader():
                for line in sys.stdin:lines.put(safe_text(line).strip())
                lines.put('/exit')
            threading.Thread(target=reader,daemon=True,name='terminal-input').start()
            def emit(text):
                chat.publish('assistant',text)
                print('\nGhost: '+text+'\nRay: ',end='',flush=True)
            def report(text):print('\n[Technical] '+text,file=sys.stderr,flush=True)
            session=Dialogue(r,nn,model,emit,report,cursor=cursor,vision=gateway.vision_snapshot if args.mobile else None)
            print('Teksti / text: /lang fi|en|auto, /status, /identity, /exit. L1 decision + FinGPT candidate text.\nRay: ',end='',flush=True)
            while True:
                check_stop()
                try:line=lines.get(timeout=.05)
                except queue.Empty:line=None
                if line=='/exit':break
                try:mobile_text=chat.incoming.get_nowait()
                except queue.Empty:mobile_text=None
                if mobile_text is not None:
                    try:
                        session.submit(mobile_text);chat.publish('user',mobile_text)
                        print('\nRay [mobile]: '+mobile_text,flush=True)
                    except (ValueError,UnicodeError) as e:report(repr(e))
                if line=='/status':print(json.dumps({'gpu':nn.snapshot(),'core':r.call('status')},ensure_ascii=False,indent=2),flush=True)
                elif line=='/identity':print(json.dumps(r.call('identity_profile'),ensure_ascii=False,indent=2),flush=True)
                elif line and line.startswith('/identity-confirm '):
                    try:
                        eid,name=line[len('/identity-confirm '):].split(' ',1)
                        print(json.dumps(r.call('identity_confirm',int(eid),name.strip()),ensure_ascii=False),flush=True)
                    except Exception as e:report(repr(e))
                elif line and line.startswith('/lang '):
                    mode=line[6:].strip()
                    if mode in ('fi','en','auto'):r.call('text_language',mode);print('Language / kieli:',mode,flush=True)
                    else:report('Use /lang fi|en|auto')
                elif line:
                    if line.startswith(('/observe ','/infer ','/recall ')):
                        # Explicit technical commands: structured L1 data, not a conversational reply.
                        try:print(symbolic_command(r,nn,line),flush=True)
                        except Exception as e:report(repr(e))
                    elif line.startswith('/'):report('Unknown command')
                    elif len(line)>2000:report('Input exceeds existing 2000-character interface limit')
                    else:
                        try:session.submit(line);chat.publish('user',line)
                        except (ValueError,UnicodeError) as e:report(repr(e))
                if lines.empty():session.tick()
                nn.snapshot() # Fail closed on a dead/stale numerical worker.
if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:print('\nGhost stopped / pysäytetty.')
    except Exception as e:print('Ghost stopped:',repr(e),file=sys.stderr);sys.exit(1)
