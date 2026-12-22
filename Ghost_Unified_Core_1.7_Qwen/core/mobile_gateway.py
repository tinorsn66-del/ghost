"""Authenticated loopback sensor ingress. Media is opt-in; no remote control."""
import hmac,json,math,threading,time,queue
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer

class BoundedHTTPServer(ThreadingHTTPServer):
    daemon_threads=True
    request_queue_size=8
    def __init__(self,*args):
        self.slots=threading.BoundedSemaphore(6);super().__init__(*args)
    def process_request(self,request,address):
        if not self.slots.acquire(False):self.shutdown_request(request);return
        try:super().process_request(request,address)
        except BaseException:self.slots.release();raise
    def process_request_thread(self,request,address):
        try:super().process_request_thread(request,address)
        finally:self.slots.release()

class Gateway:
    def __init__(self,runtime,token,port=8788,output=None,chat=None,telemetry=None,stop_check=None,interpreter=None):
        if len(token)<32: raise ValueError('Token must have at least 32 characters')
        self.runtime=runtime; self.token=token; self.locks={k:threading.Lock() for k in ('vision','hearing')}; self.last={}; self.last_time={}; self.count=0; self.feature_seen=0.; self.vision_features={}
        self.media=None; self.chat=chat; self.telemetry=telemetry; self.stop_check=stop_check or (lambda:False)
        gateway=self
        class Handler(BaseHTTPRequestHandler):
            def setup(self):
                super().setup();self.connection.settimeout(4)
            def authenticated(self):
                return hmac.compare_digest(self.headers.get('Authorization','').encode(),('Bearer '+gateway.token).encode())
            def do_GET(self):
                if not self.authenticated():return self.reply(401)
                if gateway.stop_check():return self.reply(503)
                if self.path=='/telemetry' and gateway.telemetry is not None:
                    try:return self.reply(200,{'scope':'measured simulated network state','network':gateway.telemetry()})
                    except Exception:return self.reply(503)
                if self.path=='/chat' and gateway.chat is not None:return self.reply(200,gateway.chat.snapshot())
                if self.path=='/vision-status':return self.reply(200,gateway.vision_snapshot())
                if self.path=='/health':return self.reply(200,{'ok':True,'chat':gateway.chat is not None,'media':gateway.media is not None})
                return self.reply(404)
            def do_POST(self):
                try:
                    if not self.authenticated():return self.reply(401)
                    if gateway.stop_check():return self.reply(503)
                    if self.path not in ('/observe','/chat','/touch'):return self.reply(404)
                    if self.path=='/chat' and gateway.chat is None:return self.reply(404)
                    if self.headers.get('Transfer-Encoding'):return self.reply(400)
                    size=int(self.headers.get('Content-Length','0'))
                    if not 0<size<=(16000 if self.path in ('/chat','/touch') else 700000):return self.reply(400)
                    data=json.loads(self.rfile.read(size))
                    if self.path=='/chat':
                        if not isinstance(data,dict) or set(data)!={'text'}:raise ValueError('chat fields')
                        gateway.chat.enqueue(data['text']);return self.reply(202,{'ok':True,'queued':True})
                    if self.path=='/touch':
                        from virtual_touch import validate_touch
                        gateway.runtime.call('virtual_touch',validate_touch(data));return self.reply(200)
                    gateway.accept(data);self.reply(200)
                except queue.Full:self.reply(503)
                except (ValueError,TypeError,KeyError,OverflowError):self.reply(400)
                except Exception:self.reply(503)
            def reply(self,code,value=None):
                body=json.dumps(value if value is not None else {'ok':code==200},ensure_ascii=False).encode('utf-8')
                self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(body)
            def log_message(self,*args):pass
        self.server=BoundedHTTPServer(('127.0.0.1',port),Handler)
        try:
            if output is not None:
                from media_processing import Media
                self.media=Media(runtime,output,interpreter=interpreter)
        except BaseException:
            self.server.server_close();raise
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
    def accept(self,data):
        if not isinstance(data,dict):raise ValueError('object expected')
        kind=data['kind']
        if kind in ('image','audio'):
            if not self.media or set(data)!={'kind','media','captured_ms','stream'}:raise ValueError('media disabled or invalid fields')
            self.media.accept(data);return
        if kind=='media_stop':
            if not self.media or set(data)!={'kind','stream'}:raise ValueError('invalid stop')
            self.media.revoke(data['stream']);return
        specs={'ping':set(),'vision':{'light','motion'},'hearing':{'rms','crossings'}}
        if kind not in specs or set(data)-{'kind'}-specs[kind]:raise ValueError('unknown field')
        if kind=='ping':return
        required={'light'} if kind=='vision' else {'rms','crossings'}
        if not required<=data.keys():raise ValueError('missing field')
        for k,v in data.items():
            if k!='kind' and (type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1):raise ValueError('invalid feature')
        with self.locks[kind]:self.features(kind,data)
    def features(self,kind,data):
        now=time.monotonic()
        if now-self.last_time.get(kind,-100)<.45:return
        self.last_time[kind]=now
        if kind=='vision':
            facts={'brightness': 'dark' if data['light']<.18 else 'bright' if data['light']>.65 else 'medium'}
            if 'motion' in data:facts['frame_change']='high' if data['motion']>.12 else 'low' if data['motion']>.025 else 'minimal'
            self.feature_seen=now; self.vision_features=dict(facts)
        else:
            facts={'sound_level':'quiet' if data['rms']<.01 else 'loud' if data['rms']>.15 else 'moderate','zero_crossing_rate':'high' if data['crossings']>.25 else 'low' if data['crossings']<.05 else 'medium'}
        for k,v in facts.items():
            key=(kind,k)
            if self.last.get(key)==v:continue
            self.runtime.call('observe','mobile.'+kind,k,v,'L4.mobile.measured_features')
            self.last[key]=v;self.count+=1
    def vision_snapshot(self):
        v=self.media.vision_snapshot() if self.media else {'status':'unavailable'}
        with self.locks['vision']:
            if v['status']!='stopped' and time.monotonic()-self.feature_seen<=3 and self.vision_features:
                v['features']=dict(self.vision_features)
        return v
    def close(self):
        self.server.shutdown();self.thread.join();self.server.server_close()
        if self.media:self.media.close()
