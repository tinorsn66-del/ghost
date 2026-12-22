"""Owner-thread durable routing; workers execute read-only registered handlers only."""
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
import json, time

class AsyncBrainstem:
    def __init__(self, memory, workers=2):
        self.db=memory.db; self.ports={}; self.running={}; self.workers=workers
        self.pool=ThreadPoolExecutor(max_workers=workers)
        self.db.execute('CREATE TABLE IF NOT EXISTS gnb_jobs(id TEXT PRIMARY KEY, port TEXT, payload TEXT, priority INTEGER, state TEXT, stamp REAL, result TEXT)')
        with self.db:
            self.db.execute("UPDATE gnb_jobs SET state='queued' WHERE state='running'")
    def register(self, port, handler):
        if not port or port in self.ports or not callable(handler): raise ValueError('port')
        self.ports[port]=handler
    def emit(self, topic, payload):
        self.db.execute('INSERT INTO l2_bus(topic,payload,stamp) VALUES(?,?,?)',(topic,json.dumps(payload,allow_nan=False),time.time()))
    def submit(self, port, payload, priority=0, on_submit=None):
        if port not in self.ports or type(priority) is not int: raise ValueError('request')
        rid=uuid4().hex; data=json.dumps(payload,allow_nan=False)
        with self.db:
            self.db.execute('INSERT INTO gnb_jobs VALUES(?,?,?,?,?,?,NULL)',(rid,port,data,priority,'queued',time.time()))
            self.emit('gnb.request',{'id':rid,'from':'L1','to':port,'payload':payload})
            if on_submit is not None: on_submit(rid)
        return rid
    def prioritize(self, rid, priority):
        if type(priority) is not int: raise ValueError('priority')
        with self.db: return bool(self.db.execute("UPDATE gnb_jobs SET priority=? WHERE id=? AND state='queued'",(priority,rid)).rowcount)
    def pump(self):
        for rid,(port,future) in list(self.running.items()):
            if not future.done(): continue
            response={'id':rid,'from':port,'to':'L1'}
            try: response.update(ok=True,payload=json.loads(json.dumps(future.result(),allow_nan=False)))
            except Exception as exc: response.update(ok=False,error=type(exc).__name__)
            with self.db:
                self.db.execute('UPDATE gnb_jobs SET state=?,result=? WHERE id=?',('done' if response['ok'] else 'failed',json.dumps(response),rid))
                self.emit('gnb.response',response)
            del self.running[rid]
        for rid,port,payload in self.db.execute("SELECT id,port,payload FROM gnb_jobs WHERE state='queued' ORDER BY priority DESC,stamp,id").fetchall():
            if len(self.running)>=self.workers: break
            if port not in self.ports: continue
            with self.db: self.db.execute("UPDATE gnb_jobs SET state='running' WHERE id=?",(rid,))
            self.running[rid]=(port,self.pool.submit(self.ports[port],json.loads(payload)))
    def result(self,rid):
        row=self.db.execute('SELECT result FROM gnb_jobs WHERE id=?',(rid,)).fetchone()
        return json.loads(row[0]) if row and row[0] else None
    def signal(self,port,payload):
        if port not in self.ports: raise ValueError('port')
        with self.db: self.emit('gnb.observation',{'from':port,'to':'L1','payload':payload})
    def close(self):
        self.pool.shutdown(wait=True)
        # Collect completed work without dispatching queued jobs.
        self.workers=0; self.pump()
