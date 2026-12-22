#!/usr/bin/env python3
"""One L1, measured GPU semantic transport and existing local CPU language cortex."""
import argparse,fcntl,hashlib,json,os,queue,shutil,signal,sys,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'core'),str(ROOT/'school05'),str(ROOT/'language')]
from ghost_live import NeuralWorker,identity,prepare_memory
from red_runtime import Runtime
from semantic_transport import clean_snapshot, validate_readout, send as send_semantics, verify as verify_semantics, selftest as bridge_selftest, write_report
STOP=Path.home()/'.config/ghost-ai/STOP'

def stop_check():
    if STOP.exists():raise KeyboardInterrupt('external STOP active')

class Worker(NeuralWorker):
    def __init__(self,*args):
        self.saving=False;self.save_count=0;self.last_saved_at=0;super().__init__(*args)
    def _wait(self,fn,timeout):
        until=time.monotonic()+(max(timeout,240) if self.latest is None else timeout)
        with self.cv:
            while True:
                stop_check()
                if self.error:raise RuntimeError('GPU worker unavailable') from self.error
                v=fn()
                if v:return v
                if time.monotonic()>=until:raise TimeoutError('GPU response timeout')
                self.cv.wait(.25)
    def snapshot(self):
        # Checkpoint transfers may temporarily suspend reports; never pass stale data.
        until=time.monotonic()+120
        while True:
            stop_check()
            try:return super().snapshot()
            except RuntimeError as e:
                if str(e)!='stale GPU measurement' or time.monotonic()>=until:raise
                if not self.saving and time.monotonic()-self.last_saved_at>5:raise
                time.sleep(.25)
    def _read(self):
        # Reuse original validator and atomic telemetry writer with checkpoint markers.
        from ghost_live import validate_snapshot
        try:
            for line in self.p.stdout:
                if not line.startswith('LIVE '):
                    if line.startswith('CHECKPOINT_BEGIN'):self.saving=True
                    if line.startswith('CHECKPOINT_SAVED'):self.saving=False;self.save_count+=1;self.last_saved_at=time.monotonic()
                    with self.state_path.with_name('gpu_diagnostics.log').open('a') as f:f.write(line)
                    if line.startswith('CHECKPOINT_'):print(line.strip(),flush=True)
                    continue
                snap=validate_snapshot(json.loads(line[5:]));snap['wall_time']=time.time()
                if snap['ack']:validate_readout(snap)
                if 'free_state' in snap:
                    from neural_learning16 import quiet_readout
                    quiet_readout(snap)
                with self.cv:
                    if self.latest and snap['cycle']<self.latest['cycle']:raise ValueError('cycle regression')
                    self.latest=snap
                    if snap['ack']:self.ack=snap
                    self.cv.notify_all()
                tmp=self.state_path.with_suffix('.tmp');tmp.write_text(json.dumps(clean_snapshot(snap)));tmp.replace(self.state_path)
        except Exception as e:
            with self.cv:self.error=e;self.cv.notify_all()
        finally:
            with self.cv:
                if self.error is None:self.error=RuntimeError('GPU worker ended')
                self.cv.notify_all()
    def pulse(self,group,reward=None,amplitude=.025):
        if type(group) is not int or not 0<=group<2000000//8192:raise ValueError('invalid group')
        until=time.monotonic()+120
        while self.saving:
            stop_check()
            if self.error:raise RuntimeError('GPU worker unavailable') from self.error
            if time.monotonic()>=until:raise TimeoutError('checkpoint save taking too long')
            time.sleep(.25)
        stop_check()
        if amplitude not in (0.,.025):raise ValueError('unsupported pulse amplitude')
        before=self.snapshot();self.seq+=1
        command=f'P {self.seq} {group} {amplitude} 8' if reward is None else f'R {self.seq} {group} {amplitude} 8 {reward}'
        self.p.stdin.write(command+'\n');self.p.stdin.flush()
        after=self._wait(lambda:self.ack if self.ack and self.ack['ack']==self.seq else None,120)
        return before,after
    def close(self):
        if self.p.poll() is None:
            if STOP.exists():self.p.terminate()
            else:
                try:self.p.stdin.write('STOP\n');self.p.stdin.flush();self.p.stdin.close()
                except (OSError,ValueError):pass
            try:self.p.wait(timeout=120 if not STOP.exists() else 5)
            except __import__('subprocess').TimeoutExpired:
                self.p.terminate()
                try:self.p.wait(timeout=5)
                except __import__('subprocess').TimeoutExpired:self.p.kill();self.p.wait(timeout=5)
        self.thread.join(timeout=3)
        if not self.p.stdin.closed:self.p.stdin.close()
        if not self.thread.is_alive():self.p.stdout.close()
        if self.p.returncode!=0 and not STOP.exists():raise RuntimeError(f'GPU stopped with code {self.p.returncode}; inspect diagnostics')

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--language',type=Path);p.add_argument('--initialize-gpu',action='store_true');p.add_argument('--gpu-only',action='store_true');p.add_argument('--plastic-test',action='store_true');p.add_argument('--seconds',type=int,default=0);p.add_argument('--threads',type=int,default=4);p.add_argument('--recover-previous',action='store_true');p.add_argument('--backup-dir',type=Path);p.add_argument('--mobile',action='store_true');p.add_argument('--mobile-port',type=int,default=8788);p.add_argument('--media',action='store_true');p.add_argument('--academy06',type=Path);p.add_argument('--qwen-port',type=int);a=p.parse_args()
    if a.seconds<0 or not 1<=a.threads<=12:p.error('invalid test duration or threads')
    if a.mobile and a.gpu_only:p.error('mobile needs L1')
    if a.media and not a.mobile:p.error('media needs mobile')
    if not a.gpu_only and not a.language:p.error('existing language checkpoint required')
    if a.plastic_test and not a.gpu_only:p.error('plasticity is a separate GPU-only experiment')
    if a.recover_previous and a.initialize_gpu:p.error('incompatible options')
    os.umask(0o077);stop_check();run=a.run.resolve();source=a.source.resolve();uid=identity(source)
    if source.is_relative_to(run) and source!=run/'ghost_test.db':p.error('invalid source inside run directory')
    run.mkdir(parents=True,exist_ok=True)
    with (run/'session.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        manifest=run/'manifest.json';checkpoint=run/'gpu.ckpt';mode='plastic' if a.plastic_test else 'base'
        h=hashlib.sha256()
        for x in sorted((ROOT/'core/neural').glob('*')):
            if x.suffix in ('.hpp','.cpp'):h.update(x.name.encode());h.update(x.read_bytes())
        config=dict(identity=uid,mode=mode,source_code=h.hexdigest(),neurons=2000000,synapses=400000000)
        if manifest.exists():
            if json.loads(manifest.read_text())!=config:raise ValueError('run identity or configuration mismatch')
        else:
            if not a.initialize_gpu:raise ValueError('new GPU state requires explicit --initialize-gpu')
            if checkpoint.exists():raise ValueError('checkpoint without manifest')
            with manifest.open('x') as f:json.dump(config,f)
        if shutil.disk_usage(run).free<8*1024**3:raise OSError('at least 8 GiB free required for checkpoint rotation')
        if a.recover_previous:
            previous=run/'gpu.ckpt.previous'
            if not previous.is_file():raise FileNotFoundError(previous)
            tmp=run/f'recovery-{time.time_ns()}.tmp';shutil.copyfile(previous,tmp)
            if checkpoint.exists():checkpoint.rename(run/f'gpu.ckpt.quarantine-{time.time_ns()}')
            tmp.rename(checkpoint)
            print('Previous checkpoint copied; C++ will verify it before restoring.',flush=True)
        if a.initialize_gpu==checkpoint.exists():raise ValueError('initialize only when checkpoint is absent; otherwise resume without flag')
        if (run/'gpu.ckpt.tmp').exists() or (run/'gpu.ckpt.previous.tmp').exists():raise RuntimeError('interrupted temporary file; inspect and rename it before retry, never delete current checkpoint')
        if a.backup_dir:
            if a.gpu_only or a.initialize_gpu or a.recover_previous:raise ValueError('backup only for existing unified state')
            from backup_v12 import backup
            backup(run,a.backup_dir,uid,a.language)
        os.environ['GHOST_CHECKPOINT']=str(checkpoint);os.environ['GHOST_INITIALIZE']='1' if a.initialize_gpu else '0'
        os.environ['GHOST_BINDING']=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()
        command=[str(ROOT/'bridge/build/ghost_nn_observed'),'soft','2.45','6000','free','chem8',mode,'0','0.0001' if a.plastic_test else '0','250']
        from contextlib import ExitStack
        with ExitStack() as stack:
            r=None;c=None;academy=None
            if a.gpu_only:
                locks=Path.home()/'.cache/ghost-native/locks';locks.mkdir(parents=True,exist_ok=True)
                il=stack.enter_context((locks/(hashlib.sha256(uid.encode()).hexdigest()+'.lock')).open('a'))
                fcntl.flock(il,fcntl.LOCK_EX|fcntl.LOCK_NB)
            else:
                db=run/'ghost_test.db';prepare_memory(source,db)
                if identity(db)!=uid:raise ValueError('copied identity mismatch')
                r=stack.enter_context(Runtime(db))
                from adapter05 import SchoolCortex
                c=SchoolCortex(a.language,a.threads)
                if c.parameters!=51255740 or c.epoch!=20:raise ValueError('expected complete school 05 checkpoint')
                if a.academy06:
                    from academy06_adapter import Academy06
                    academy=Academy06(a.academy06)
                    print('ACADEMY06 READY: lexical, corpus experiment, synthetic vision',flush=True)
            qwen=None
            if a.qwen_port is not None and r:
                from qwen_language17 import QwenLanguage,LanguageError
                qwen=QwenLanguage(a.qwen_port,stop_check=stop_check)
                try:print('QWEN LANGUAGE READY '+qwen.connect(),flush=True)
                except LanguageError as e:print('QWEN NOT READY; native path retained: '+str(e),flush=True)
            nn=stack.enter_context(Worker(command,run/'live_state.json'))
            print(json.dumps({'stage':'ready','identity':uid,'gpu':clean_snapshot(nn.snapshot()),'language':bool(c),'publication':False}),flush=True)
            from expandable_bridge import Bridge
            wide_bridge=Bridge()
            bridge_report=None
            def run_bridge_test():
                print('SEMANTIC BRIDGE: testing 32 symbols, 8 zero-dose controls and 4 complete language frames on this GPU.',flush=True)
                report=bridge_selftest(nn,c,stop_check,lambda stage,i,n:print(f'SEMANTIC BRIDGE {stage}: {i}/{n}',flush=True))
                report['identity']=uid;report['measurement_backend']='actual BC-250 worker';report['scope']='stimulus transport only, not independent thought'
                write_report(run/'semantic_bridge_report.json',report)
                print('SEMANTIC BRIDGE '+('READY' if report['ready'] else 'NOT READY')+' '+json.dumps({k:report[k] for k in ('symbol_correct','symbol_total','sham_correct','sham_total','frame_correct','frame_total')}),flush=True)
                return report
            if c is not None:
                # Never reuse a previous boot's pass. New hardware session, new proof.
                bridge_report=run_bridge_test()
            def measured_expression(packet):
                stop_check();encoded=c.encode(packet['text']);receipts=[];candidate=None
                if bridge_report and bridge_report['ready'] and encoded==packet['concepts']:
                    before,after,receipts=send_semantics(nn,encoded,stop_check)
                    transport=verify_semantics(receipts,packet['concepts'],before,after)
                    if transport['verified']:candidate=c.express(transport['decoded'])
                else:
                    before,after=nn.pulse(packet['group'])
                    transport=verify_semantics([],packet['concepts'],before,after)
                stop_check()
                return clean_snapshot(before),clean_snapshot(after),encoded,candidate,receipts,transport
            from live_chat import LiveChat
            from mobile_gateway import Gateway
            chat=LiveChat();gateway=None
            if r:
                for item in r.call('unified_history'):chat.publish(item['role'],item['text'],item['stamp'])
            if a.mobile:
                import secrets
                token_path=Path.home()/'.ghost_mobile_token'
                if token_path.exists():token=token_path.read_text().strip()
                else:
                    token=secrets.token_urlsafe(48)
                    with token_path.open('x') as f:f.write(token+'\n')
                if len(token)<32:raise ValueError('invalid mobile token')
                gateway=Gateway(r,token,a.mobile_port,output=run if a.media else None,chat=chat,telemetry=lambda:clean_snapshot(nn.snapshot()),stop_check=STOP.exists,interpreter=academy.interpret if academy else None)
                stack.callback(gateway.close)
                print(f'MOBILE READY 127.0.0.1:{a.mobile_port}; media={a.media}',flush=True)
            lines=queue.Queue(64)
            def read():
                for line in sys.stdin:lines.put(line.strip())
                if not a.seconds:lines.put('/exit')
            threading.Thread(target=read,daemon=True).start();start=time.monotonic();last=0
            pending_learning=None; last_learning_cycle=-1
            if c is not None:
                print('NEURAL LEARNING READY '+json.dumps(r.call('learning_status'),ensure_ascii=False),flush=True)
            def submit(line):
                nonlocal pending_learning
                pending_learning=None
                stop_check()
                from unicode_text import safe_text
                line=safe_text(line).strip()
                if not 1<=len(line)<=2000 or line.startswith('/'):
                    chat.publish('assistant','Viestin muoto ei ole sallittu.');return
                chat.publish('user',line)
                if academy and line.casefold().startswith('tekstikoe:'):
                    prefix=line.split(':',1)[1].strip()
                    if not 1<=len(prefix.encode())<=120:raise ValueError('prefix length')
                    reply='[Tekstikoe / ei muistiväite] '+prefix+academy.complete(prefix)
                elif line.casefold().startswith('harjoitus:'):
                    p=r.call('unified_practice_decide',line)
                    if p is None:reply='[Harjoitus] En tunnista harjoituksen rakennetta.'
                    else:
                        before,after,encoded,candidate,receipts,transport=measured_expression(p)
                        stop_check()
                        verdict=r.call('unified_practice_assess',before,after,encoded,candidate,receipts)
                        reply='[Harjoitus / GPU-varmennettu] '+candidate if verdict['accepted'] else '[Harjoitus] Merkitysväylä tai kielitarkistus ei läpäissyt koetta.'
                        print(json.dumps({'stage':'practice','accepted':verdict['accepted'],'concepts':encoded,'transport':verdict['transport'],'memory_write':False},ensure_ascii=False),flush=True)
                else:
                    prep=r.call('live_prepare',line,'user.live.text');eid=prep['experience']
                    from language_route import inspect_input
                    lexical,route=inspect_input(line,academy)
                    decision=r.call('unified_decide',eid,gateway.vision_snapshot() if gateway else {'status':'unavailable'},lexical)
                    if qwen and decision['packet']['kind'] in ('stored_only','no_memory','no_knowledge','no_self_report'):
                        try:decision=r.call('qwen_reinterpret',eid,qwen.interpret(line))
                        except LanguageError as e:print('QWEN INTERPRET FAILED: '+str(e),flush=True)
                    p=decision['packet'];neural=p['kind']=='neural_report'
                    draft=None
                    if qwen and not neural:
                        try:draft=qwen.express(r.call('qwen_context',eid))
                        except LanguageError as e:print('QWEN EXPRESSION FAILED: '+str(e),flush=True)
                    print(json.dumps({'stage':'language_route','experience':eid,'route':p['kind'],**route},ensure_ascii=False),flush=True)
                    if neural:
                        before,after,encoded,candidate,receipts,transport=measured_expression(p)
                        measurement=r.call('live_measure',eid,before,after)
                        stop_check();result=r.call('unified_commit',eid,measurement,candidate,encoded,receipts)
                        # Complete evidence for this limited route; the L1 database keeps the summary.
                        with (run/'semantic_bridge_live.jsonl').open('a',encoding='utf-8') as f:
                            f.write(json.dumps({'experience':eid,'transport':result['transport'],'accepted':result['neural_accepted'],'receipts':receipts},allow_nan=False)+'\n')
                        print(json.dumps({'stage':'semantic_delivery','experience':eid,'accepted':result['neural_accepted'],'transport':result['transport']},ensure_ascii=False),flush=True)
                        if result['neural_accepted']:pending_learning=(result['delivery'],nn.seq)
                    else:
                        before,after=nn.pulse(prep['group'])
                        measurement=r.call('live_measure',eid,clean_snapshot(before),clean_snapshot(after))
                        stop_check();result=r.call('unified_commit',eid,measurement,decision['reply'])
                    reply=('[Kielialue] [GPU-varmennettu] ' if result['neural_accepted'] else '[L1] ')+result['reply']
                    if draft is not None:
                        stop_check();reply=r.call('qwen_delivery',eid,result['delivery'],draft)
                        print(json.dumps({'stage':'qwen_expression','experience':eid,'scope':'unverified language draft','l1_decision':p['kind'],'evidence':draft['evidence']},ensure_ascii=False),flush=True)
                stop_check();chat.publish('assistant',reply);print('Ghost: '+reply,flush=True)
            def safe_submit(line):
                try:submit(line)
                except (ValueError,UnicodeError) as e:
                    print('Input rejected:',str(e),flush=True)
                    chat.publish('assistant','Vastausta ei voitu varmentaa.')
            print('Commands: /qwen-status /status /bridge-test /bridge-status /wide-calibrate /wide-test ADDRESS /wide-expand N /learning-status /learning-mode auto|train|validate /learning-feedback ID correct|wrong /identity /lang fi|en|auto /exit. Harjoitus: Havainto: punainen pallo, pöydällä. | Mitä näet?',flush=True)
            while not a.seconds or time.monotonic()-start<a.seconds:
                stop_check();snap=nn.snapshot()
                if time.monotonic()-last>=15:
                    print(json.dumps({'stage':'live','cycle':snap['cycle'],'activity':snap['activity'],'active':snap['active']}),flush=True);last=time.monotonic()
                try:line=lines.get(timeout=.15)
                except queue.Empty:line=None
                if line=='/exit':break
                if line=='/status':print(json.dumps({'gpu':clean_snapshot(snap),'core':r.call('status') if r else None,'semantic_bridge_ready':bool(bridge_report and bridge_report['ready'])},ensure_ascii=False),flush=True)
                elif line=='/qwen-status':print(json.dumps({'enabled':qwen is not None,'model':qwen.model if qwen else None,'calls':qwen.calls if qwen else 0,'scope':'unverified language drafts; L1 retains authority'}),flush=True)
                elif line=='/bridge-status' and c:print(json.dumps({k:bridge_report[k] for k in ('ready','symbol_correct','symbol_total','sham_correct','sham_total','frame_correct','frame_total')},ensure_ascii=False),flush=True)
                elif line=='/bridge-test' and c:bridge_report=run_bridge_test()
                elif line=='/wide-calibrate' and c:
                    print(json.dumps(wide_bridge.calibrate(nn,stop_check)),flush=True)
                elif line and line.startswith('/wide-expand ') and c:
                    try:
                        wide_bridge.expand(int(line.split()[1]));print('WIDE ADDRESS SPACE',wide_bridge.active,flush=True)
                    except (ValueError,IndexError) as e:print('WIDE:',e,flush=True)
                elif line and line.startswith('/wide-test ') and c:
                    try:print(json.dumps(wide_bridge.transfer(nn,int(line.split()[1]),stop_check)),flush=True)
                    except (ValueError,RuntimeError,IndexError) as e:print('WIDE:',e,flush=True)

                elif line=='/learning-status' and c:
                    print(json.dumps(r.call('learning_status'),ensure_ascii=False),flush=True)
                elif line and line.startswith('/learning-mode ') and c:
                    try:print(json.dumps(r.call('learning_mode',line.split()[1]),ensure_ascii=False),flush=True)
                    except (ValueError,IndexError) as e:print('LEARNING:',e,flush=True)
                elif line and line.startswith('/learning-feedback ') and c:
                    try:
                        _,eid,verdict=line.split();print(json.dumps(r.call('learning_feedback',int(eid),verdict)),flush=True)
                    except (ValueError,IndexError) as e:print('LEARNING:',e,flush=True)
                elif line=='/identity' and r:print(json.dumps(r.call('identity_profile'),ensure_ascii=False),flush=True)
                elif line and line.startswith('/lang ') and r:r.call('text_language',line[6:])
                elif line and line.startswith('/reward ') and a.plastic_test:
                    _,g,reward=line.split();g=int(g);reward=float(reward)
                    if not 0<=g<2000000//8192 or reward not in (-1.,1.):raise ValueError('invalid reward test')
                    before,after=nn.pulse(g,reward);print(json.dumps({'stage':'reward_test','before':before,'after':after,'weight_change_verified':False}),flush=True)
                elif line and not line.startswith('/') and r:safe_submit(line)
                if gateway:
                    try:mobile_text=chat.incoming.get_nowait()
                    except queue.Empty:mobile_text=None
                    if mobile_text:
                        if mobile_text.startswith('/'):chat.publish('assistant','Etäkomennot eivät ole käytössä.')
                        else:safe_submit(mobile_text)
                # Process actual quiet GPU samples even when no user is speaking.
                # A subsequent pulse invalidates the association with an older delivery.
                if c is not None:
                    stop_check()
                    current=nn.snapshot();q=current.get('free_state')
                    if pending_learning and pending_learning[1]!=nn.seq:pending_learning=None
                    if q and q['stimulus_seq']==nn.seq and current['cycle']>last_learning_cycle:
                        last_learning_cycle=current['cycle']
                        delivery=pending_learning[0] if pending_learning else None
                        outcome=r.call('learning_sample',current,delivery)
                        if delivery is not None:pending_learning=None
                        if outcome['pair'] is not None:
                            print(json.dumps({'stage':'quiet_learning_pair',**outcome['pair']},ensure_ascii=False),flush=True)
                        candidate=outcome['candidate']
                        if candidate is not None:
                            stop_check()
                            # Only the readout's independently predicted vector goes to the decoder.
                            text=c.express(candidate['concepts'])
                            stop_check();expression=r.call('learning_commit',candidate,text)
                            if expression['accepted']:
                                chat.publish('assistant',expression['text']);print('Ghost: '+expression['text'],flush=True)
                                print(json.dumps({'stage':'experimental_expression','eid':expression['eid'],'cycle':candidate['cycle'],'revision':candidate['revision'],'scope':'association, not thought proof'}),flush=True)
        if not STOP.exists() and not checkpoint.exists():raise RuntimeError('no checkpoint produced')
        print('STOPPED; original source and language checkpoint untouched.',flush=True)
if __name__=='__main__':
    signal.signal(signal.SIGTERM,lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    try:main()
    except KeyboardInterrupt:print('STOP requested; previous valid checkpoint retained if available.',flush=True)
