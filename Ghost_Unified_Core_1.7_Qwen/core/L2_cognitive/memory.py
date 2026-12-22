"""Shared storage and deterministic association infrastructure; no model calls."""
import json, math, time, uuid

class Memory:
    def __init__(self, db):
        self.db=db
        db.executescript('''CREATE TABLE IF NOT EXISTS l2_meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS l2_experience(id INTEGER PRIMARY KEY,stamp REAL,kind TEXT,payload TEXT,source TEXT,confidence REAL,revision_of INTEGER REFERENCES l2_experience(id));
        CREATE TABLE IF NOT EXISTS l2_edges(a TEXT,b TEXT,weight REAL,stamp REAL,PRIMARY KEY(a,b));
        CREATE TABLE IF NOT EXISTS l2_edge_evidence(a TEXT,b TEXT,experience INTEGER,delta REAL,PRIMARY KEY(a,b,experience));
        CREATE TABLE IF NOT EXISTS l2_bus(id INTEGER PRIMARY KEY,topic TEXT,payload TEXT,stamp REAL);
        CREATE TABLE IF NOT EXISTS l2_summary(id INTEGER PRIMARY KEY,stamp REAL,payload TEXT);''')
        with db: db.execute('INSERT OR IGNORE INTO l2_meta VALUES(?,?)',('identity',str(uuid.uuid4())))
    @property
    def identity(self): return self.db.execute("SELECT value FROM l2_meta WHERE key='identity'").fetchone()[0]
    def publish(self,topic,payload):
        if not isinstance(topic,str) or not topic.strip(): raise ValueError('topic required')
        with self.db:
            return self.db.execute('INSERT INTO l2_bus(topic,payload,stamp) VALUES(?,?,?)',(topic,json.dumps(payload,allow_nan=False),time.time())).lastrowid
    def poll(self,after=0,limit=100):
        if not 1<=limit<=1000: raise ValueError('limit')
        return [{'id':i,'topic':t,'payload':json.loads(p),'stamp':s} for i,t,p,s in self.db.execute('SELECT id,topic,payload,stamp FROM l2_bus WHERE id>? ORDER BY id LIMIT ?',(after,limit))]
    def record(self,kind,payload,source,confidence,revision_of=None):
        if kind not in ('observation','inference','feedback','reflection'): raise ValueError('kind')
        if not isinstance(source,str) or not source.strip(): raise ValueError('source')
        if type(confidence) not in (int,float) or not math.isfinite(confidence) or not 0<=confidence<=1: raise ValueError('confidence')
        if revision_of is not None and not self.db.execute('SELECT 1 FROM l2_experience WHERE id=?',(revision_of,)).fetchone(): raise ValueError('unknown revision')
        with self.db:
            i=self.db.execute('INSERT INTO l2_experience(stamp,kind,payload,source,confidence,revision_of) VALUES(?,?,?,?,?,?)',(time.time(),kind,json.dumps(payload,allow_nan=False),source,confidence,revision_of)).lastrowid
            self.db.execute('INSERT INTO l2_bus(topic,payload,stamp) VALUES(?,?,?)',('experience',json.dumps({'id':i}),time.time()))
        return i
    def associate(self,a,b,delta,experience):
        if not all(isinstance(x,str) and x.strip() for x in (a,b)) or a==b: raise ValueError('concepts')
        if type(delta) not in (int,float) or not math.isfinite(delta) or not -1<=delta<=1: raise ValueError('delta')
        if not self.db.execute('SELECT 1 FROM l2_experience WHERE id=?',(experience,)).fetchone(): raise ValueError('evidence')
        a,b=sorted((a,b)); now=time.time()
        with self.db:
            cur=self.db.execute('INSERT OR IGNORE INTO l2_edge_evidence VALUES(?,?,?,?)',(a,b,experience,delta))
            if cur.rowcount:
                old=self.db.execute('SELECT weight,stamp FROM l2_edges WHERE a=? AND b=?',(a,b)).fetchone()
                weight=0 if old is None else old[0]*.5**(max(0,now-old[1])/86400)
                self.db.execute('INSERT OR REPLACE INTO l2_edges VALUES(?,?,?,?)',(a,b,max(-1,min(1,weight+delta)),now))
    def recall(self,concept,now=None):
        now=time.time() if now is None else now
        result=[]
        for a,b,w,s in self.db.execute('SELECT * FROM l2_edges WHERE a=? OR b=?',(concept,concept)):
            result.append({'concept':b if a==concept else a,'weight':w*.5**(max(0,now-s)/86400),'evidence':[r[0] for r in self.db.execute('SELECT experience FROM l2_edge_evidence WHERE a=? AND b=? ORDER BY experience',(a,b))]})
        return sorted(result,key=lambda r:-abs(r['weight']))
    def consolidate(self):
        # Non-destructive index snapshot, not semantic summarization.
        data=dict(self.db.execute('SELECT kind,count(*) FROM l2_experience GROUP BY kind'))
        with self.db: self.db.execute('INSERT INTO l2_summary(stamp,payload) VALUES(?,?)',(time.time(),json.dumps(data)))
        return data
