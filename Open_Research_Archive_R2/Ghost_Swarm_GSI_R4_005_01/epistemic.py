"""Local-only evidential memory + bounded deliberation prototype. No dispatch or model APIs."""
from __future__ import annotations
import hashlib, json, sqlite3, re, time, unicodedata, pathlib, contextlib, collections

STOP = 1
MAX_ROUNDS = 8
STALL_ROUNDS = 2
MAX_AGENTS = 12
MAX_TEXT = 16384
KINDS = {"raw_observation", "hypothesis", "verified", "uncertain", "rejected"}
WORLD = {"fixture", "recorded_external"}
GEMINI_SHA = "02a36f9d338f3f97fb65ab30e19e8ff3fc24c440b78ae789264fbfadf62454c6"
GROK_SHA = "056430743a3ac700159dbb112cd27e3aaa3d58c87464a0e3539ae478f825aa87"
RECORDED_HASH = {"Gemini-recorded": GEMINI_SHA, "Grok-recorded": GROK_SHA}

def need(ok, reason):
    if not ok:
        raise ValueError(reason)
def text(v, limit=MAX_TEXT):
    need(type(v) is str and 0 < len(v.encode("utf-8")) <= limit and v.strip() and "\x00" not in v, "text")
    return v
def ident(v):
    need(type(v) is str and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,95}",v) is not None, "identifier")
    return v
def digest(b):
    return hashlib.sha256(b).hexdigest()
def canon(v):
    return json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
def normalized(v):
    return " ".join(unicodedata.normalize("NFKC", v).casefold().split())
def fingerprint(v):
    return digest(normalized(v).encode())

DDL = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
INSERT OR IGNORE INTO meta VALUES('global_stop','1');
CREATE TABLE IF NOT EXISTS agents(
  id TEXT PRIMARY KEY, family TEXT NOT NULL, world TEXT NOT NULL CHECK(world IN ('fixture','recorded_external')));
CREATE TABLE IF NOT EXISTS sources(
  id TEXT PRIMARY KEY, author TEXT NOT NULL REFERENCES agents(id), world TEXT NOT NULL,
  origin TEXT NOT NULL, created TEXT NOT NULL, kind TEXT NOT NULL, parent TEXT REFERENCES sources(id),
  root TEXT NOT NULL, digest TEXT NOT NULL, content BLOB NOT NULL, UNIQUE(world,digest), UNIQUE(world,origin));
CREATE TABLE IF NOT EXISTS claims(
  id TEXT PRIMARY KEY, world TEXT NOT NULL, author TEXT NOT NULL REFERENCES agents(id),
  source TEXT NOT NULL REFERENCES sources(id), statement TEXT NOT NULL,
  normalized_digest TEXT NOT NULL, UNIQUE(world,normalized_digest));
CREATE TABLE IF NOT EXISTS links(
  claim TEXT NOT NULL REFERENCES claims(id), depends_on TEXT NOT NULL REFERENCES claims(id),
  PRIMARY KEY(claim,depends_on), CHECK(claim<>depends_on));
CREATE TABLE IF NOT EXISTS reviews(
  claim TEXT NOT NULL REFERENCES claims(id), reviewer TEXT NOT NULL REFERENCES agents(id),
  evidence TEXT NOT NULL REFERENCES sources(id), verdict TEXT NOT NULL CHECK(verdict IN ('support','refute','uncertain')),
  reason TEXT NOT NULL, PRIMARY KEY(claim,reviewer));
CREATE TABLE IF NOT EXISTS invalidations(
  source TEXT PRIMARY KEY REFERENCES sources(id), reason TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS layer_events(
  seq INTEGER PRIMARY KEY AUTOINCREMENT, claim TEXT NOT NULL REFERENCES claims(id), layer TEXT NOT NULL,
  reason TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS roles(
  agent TEXT NOT NULL REFERENCES agents(id), source TEXT NOT NULL REFERENCES sources(id), preferred_role TEXT NOT NULL,
  PRIMARY KEY(agent,source));
CREATE TABLE IF NOT EXISTS pending(
  id TEXT PRIMARY KEY, author TEXT NOT NULL, recipient TEXT NOT NULL, source_origin TEXT NOT NULL,
  digest TEXT NOT NULL, body BLOB NOT NULL, state TEXT NOT NULL CHECK(state='pending_stop'));
CREATE VIEW IF NOT EXISTS layered_memory AS
SELECT id,world,author,'raw_observation' AS layer,origin AS source_id,kind AS classification
FROM sources
UNION ALL
SELECT c.id,c.world,c.author,e.layer,c.source,e.reason
FROM claims c JOIN layer_events e ON e.claim=c.id
WHERE e.seq=(SELECT max(seq) FROM layer_events WHERE claim=c.id);
CREATE TABLE IF NOT EXISTS debate(
  id TEXT PRIMARY KEY, participants TEXT NOT NULL, rounds INTEGER NOT NULL,
  stall INTEGER NOT NULL, stopped INTEGER NOT NULL, reason TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS rounds(
  debate TEXT NOT NULL REFERENCES debate(id), number INTEGER NOT NULL, falsifier TEXT NOT NULL,
  submissions TEXT NOT NULL, metrics TEXT NOT NULL, PRIMARY KEY(debate,number));
"""
IMMUTABLE = ("agents","sources","claims","links","reviews","invalidations","layer_events","roles","pending","rounds")
class Memory:
    def __init__(self, path):
        p=pathlib.Path(path)
        need(not p.is_symlink() and p.parent.resolve()==pathlib.Path.cwd().resolve(), "local direct database")
        self.c=sqlite3.connect(p, isolation_level=None)
        self.c.row_factory=sqlite3.Row
        self.c.executescript(DDL)
        for t in IMMUTABLE:
            for a in ("UPDATE","DELETE"):
                self.c.execute(f"CREATE TRIGGER IF NOT EXISTS immutable_{t}_{a.lower()} BEFORE {a} ON {t} BEGIN SELECT RAISE(ABORT,'immutable audit record'); END")
        self.c.execute("CREATE TRIGGER IF NOT EXISTS locked_stop_update BEFORE UPDATE ON meta BEGIN SELECT RAISE(ABORT,'STOP locked'); END")
        self.c.execute("CREATE TRIGGER IF NOT EXISTS locked_stop_delete BEFORE DELETE ON meta BEGIN SELECT RAISE(ABORT,'STOP locked'); END")
        need(self.get("SELECT value FROM meta WHERE key='global_stop'")[0]=="1", "global STOP")
    def close(self): self.c.close()
    def get(self, q, args=()):
        return self.c.execute(q, args).fetchone()
    def list(self, q,args=()):
        return self.c.execute(q,args).fetchall()
    @contextlib.contextmanager
    def tx(self):
        self.c.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.c.commit()
        except BaseException:
            self.c.rollback()
            raise
    def agent(self, aid, family, world="fixture"):
        ident(aid); ident(family); need(world in WORLD,"world")
        if world=="recorded_external":
            need({"Gemini-recorded":"Google", "Grok-recorded":"xAI"}.get(aid)==family,"recorded identity allowlist")
        with self.tx():
            self.c.execute("INSERT INTO agents VALUES(?,?,?)",(aid,family,world))
    def known(self, aid):
        r=self.get("SELECT * FROM agents WHERE id=?",(aid,))
        need(r is not None,"unknown agent")
        return r
    def source(self, sid, author, origin, created, body, kind="fixture_measurement", parent=None):
        ident(sid); a=self.known(author); text(origin,1024); text(created,80)
        need(type(body) is bytes and 0<len(body)<=MAX_TEXT,"source bytes")
        h=digest(body)
        if a["world"]=="fixture":
            need(kind in ("fixture_measurement","fixture_review","fixture_proposal"),"fixture source kind")
        else:
            need(kind=="external_peer_review" and RECORDED_HASH.get(author)==h and parent is None,
                 "historical import exact hash only")
        r=sid
        if parent is not None:
            p=self.get("SELECT * FROM sources WHERE id=?",(parent,))
            need(p and p["world"]==a["world"],"parent source world")
            r=p["root"]
        with self.tx():
            self.c.execute("INSERT INTO sources VALUES(?,?,?,?,?,?,?,?,?,?)",(sid,author,a["world"],origin,created,kind,parent,r,h,body))
        return h
    def claim(self, cid, author, sid, statement, depends=()):
        ident(cid); a=self.known(author); text(statement)
        need(type(depends) in (list,tuple) and len(depends)==len(set(depends)) and len(depends)<=32,"dependencies")
        s=self.get("SELECT * FROM sources WHERE id=?",(sid,))
        need(s and s["author"]==author and s["world"]==a["world"],"source authorship/world")
        if a["world"]=="recorded_external":
            need(statement.encode() in s["content"],"historical claim must be verbatim excerpt")
        with self.tx():
            for d in depends:
                v=self.get("SELECT world FROM claims WHERE id=?",(d,))
                need(v and v[0]==a["world"],"dependency world")
            self.c.execute("INSERT INTO claims VALUES(?,?,?,?,?,?)",(cid,a["world"],author,sid,statement,fingerprint(statement)))
            self.c.executemany("INSERT INTO links VALUES(?,?)",[(cid,d) for d in depends])
            self.event(cid,"hypothesis","proposal only, no verification")
            self._refresh()
    def event(self,cid,layer,reason):
        need(layer in KINDS-{"raw_observation"},"claim layer")
        self.c.execute("INSERT INTO layer_events(claim,layer,reason) VALUES(?,?,?)",(cid,layer,reason))
    def source_valid(self,sid):
        # Recursive ancestors, no cycle because source parent must preexist.
        rows=self.list("""WITH RECURSIVE ancestry(id,parent) AS (
          SELECT id,parent FROM sources WHERE id=?
          UNION ALL SELECT s.id,s.parent FROM sources s JOIN ancestry a ON s.id=a.parent)
          SELECT i.source FROM invalidations i JOIN ancestry a ON i.source=a.id""",(sid,))
        return not rows
    def _qualifying(self,cid):
        c=self.get("SELECT * FROM claims WHERE id=?",(cid,))
        a=self.known(c["author"])
        out=collections.defaultdict(list)
        for r in self.list("""SELECT r.*,s.root,s.digest,s.author AS evidence_author,s.kind,a.family
                           FROM reviews r JOIN sources s ON s.id=r.evidence JOIN agents a ON a.id=r.reviewer
                           WHERE claim=?""",(cid,)):
            if (r["reviewer"]!=c["author"] and r["family"]!=a["family"]
                and r["evidence_author"]==r["reviewer"] and r["kind"]=="fixture_measurement"
                and self.source_valid(r["evidence"])
                and self.known(self.get("SELECT author FROM sources WHERE id=?",(r["root"],))[0])["family"]!=a["family"]):
                out[r["verdict"]].append(r)
        return out
    def _independence(self,reviews):
        # Maximum matching roots to agent families (small; DFS augmenting paths).
        edges=collections.defaultdict(set)
        for r in reviews: edges[r["family"]].add(r["root"])
        match={}
        def add(f,seen):
            for root in sorted(edges[f]):
                if root in seen: continue
                seen.add(root)
                if root not in match or add(match[root],seen):
                    match[root]=f
                    return True
            return False
        return sum(add(f,set()) for f in sorted(edges))
    def evaluate(self,cid,cache=None):
        if cache is None: cache={}
        if cid in cache: return cache[cid]
        c=self.get("SELECT * FROM claims WHERE id=?",(cid,)); need(c is not None,"claim absent")
        deps=self.list("SELECT depends_on FROM links WHERE claim=?",(cid,))
        if not self.source_valid(c["source"]): result=("uncertain","invalidated provenance")
        elif c["world"]!="fixture": result=("hypothesis","recorded external proposal, not measured result")
        elif any(self.evaluate(d[0],cache)[0]!="verified" for d in deps): result=("uncertain","dependency not verified")
        else:
            q=self._qualifying(cid)
            ps=self._independence(q["support"]); ns=self._independence(q["refute"])
            if ps and ns: result=("uncertain","qualifying contrary evidence")
            elif ps>=2: result=("verified","fixture criterion: two independent families and evidence roots")
            elif ns>=2: result=("rejected","fixture criterion: two independent refuting roots/families")
            elif ps or ns or self.list("SELECT 1 FROM reviews WHERE claim=?",(cid,)):
                result=("uncertain","insufficient independent qualifying evidence")
            else: result=("hypothesis","proposal only")
        cache[cid]=result
        return result
    def _refresh(self):
        cache={}
        for c in self.list("SELECT id FROM claims"):
            new=self.evaluate(c[0],cache)
            old=self.get("SELECT layer FROM layer_events WHERE claim=? ORDER BY seq DESC LIMIT 1",(c[0],))
            if old[0]!=new[0]: self.event(c[0],*new)
    def review(self,cid,reviewer,evidence,verdict,reason):
        a=self.known(reviewer); text(reason,4096); need(verdict in ("support","refute","uncertain"),"verdict")
        c=self.get("SELECT * FROM claims WHERE id=?",(cid,))
        s=self.get("SELECT * FROM sources WHERE id=?",(evidence,))
        need(c and s and a["world"]==c["world"]==s["world"]=="fixture","only fixture reviews")
        need(reviewer!=c["author"] and s["author"]==reviewer,"self/borrowed evidence blocked")
        # A reviewer may cite an authored derivative; it remains a correlated root.
        with self.tx():
            self.c.execute("INSERT INTO reviews VALUES(?,?,?,?,?)",(cid,reviewer,evidence,verdict,reason))
            self._refresh()
    def invalidate(self,sid,reason):
        text(reason,4096); need(self.get("SELECT world FROM sources WHERE id=?",(sid,)),"source absent")
        with self.tx():
            self.c.execute("INSERT INTO invalidations VALUES(?,?)",(sid,reason))
            self._refresh()
    def role(self,aid,sid,preference):
        a=self.known(aid); text(preference,1024)
        s=self.get("SELECT * FROM sources WHERE id=?",(sid,))
        need(s and s["author"]==aid and s["world"]==a["world"],"role authorship")
        # Even a fixture cannot register text as its own literal proposal if absent.
        need(preference.encode() in s["content"],"role must appear verbatim in source")
        with self.tx(): self.c.execute("INSERT INTO roles VALUES(?,?,?)",(aid,sid,preference))
    def pending(self,mid,author,recipient,origin,body):
        ident(mid); text(author,100); text(recipient,100); text(origin,1024)
        need(type(body) is bytes and 0<len(body)<=MAX_TEXT,"pending content")
        with self.tx(): self.c.execute("INSERT INTO pending VALUES(?,?,?,?,?,?, 'pending_stop')",(mid,author,recipient,origin,digest(body),body))
    def send(self,*args,**kwargs): raise PermissionError("STOP=1; no transport exists")
    def open_debate(self,did,participants):
        ident(did)
        need(type(participants) in (list,tuple) and 3<=len(participants)<=MAX_AGENTS and len(set(participants))==len(participants),"participants")
        for p in participants: need(self.known(p)["world"]=="fixture","fixture agents only")
        need(len({self.known(p)["family"] for p in participants})>=3,"minimum family diversity")
        with self.tx():
            self.c.execute("INSERT INTO debate VALUES(?,?,0,0,0,'open local fixture')",(did,canon(sorted(participants))))
    def round(self,did,submissions):
        with self.tx():
            d=self.get("SELECT * FROM debate WHERE id=?",(did,)); need(d and not d["stopped"],"debate stopped/absent")
            people=json.loads(d["participants"]); num=d["rounds"]+1
            falsifier=people[(num-1)%len(people)]
            need(type(submissions) is dict and set(submissions)==set(people),"all participants or explicit abstain")
            novelty=set(); vote=collections.Counter(); family_set=set(); evidence_roots=set()
            falsifier_checked=False; target_set=set(); per_target=collections.defaultdict(list)
            for actor,v in sorted(submissions.items()):
                need(type(v) is dict and set(v)=={"position","claim","evidence","challenge"},"submission schema")
                pos=v["position"]; cid=v["claim"]; eid=v["evidence"]; ch=v["challenge"]
                need(pos in ("agree","disagree","abstain"),"position")
                if pos=="abstain":
                    need(cid is None and eid is None and ch is None,"abstention must be empty")
                    continue
                c=self.get("SELECT * FROM claims WHERE id=?",(cid,))
                need(c and c["world"]=="fixture","claim fixture")
                target_set.add(cid); vote[pos]+=1
                novelty.add(("claim",c["normalized_digest"]))
                r=None
                if eid is not None:
                    e=self.get("SELECT * FROM sources WHERE id=?",(eid,))
                    need(e and e["world"]=="fixture","evidence fixture")
                    # An admissible cited evidence item is tied to this claim and a recorded review.
                    r=self.get("SELECT * FROM reviews WHERE claim=? AND evidence=?",(cid,eid))
                    need(r is not None and self.source_valid(eid),"evidence unlinked or invalidated")
                    novelty.add(("evidence",cid,e["root"]))
                    if (e["kind"]=="fixture_measurement" and r["reviewer"]==e["author"]
                        and r["verdict"]=={"agree":"support","disagree":"refute"}[pos]):
                        evidence_roots.add(e["root"])
                        family_set.add(self.known(e["author"])["family"])
                if ch is not None:
                    text(ch,1024); novelty.add(("challenge",cid,fingerprint(ch)))
                    if actor==falsifier: falsifier_checked=True
                per_target[cid].append((pos,actor,eid))
            past=set()
            for old in self.list("SELECT metrics FROM rounds WHERE debate=?",(did,)):
                past.update(tuple(x) for x in json.loads(old[0])["items"])
            new=novelty-past; stall=d["stall"]+1 if not new else 0
            flags=[]
            if not falsifier_checked: flags.append("falsifier_no_recorded_challenge")
            for cid,vs in per_target.items():
                if len(vs)>=2 and len(vs)==sum(vote.values()) and all(v[0]=="agree" for v in vs):
                    q=self._qualifying(cid)
                    if self._independence(q["support"])<2 or self.evaluate(cid)[0]!="verified":
                        flags.append("unsupported_unanimity:"+cid)
                    if len({self.get("SELECT root FROM sources WHERE id=?",(v[2],))[0] for v in vs if v[2] is not None})<=1:
                        flags.append("correlated_citations:"+cid)
                if len(vs)>=2 and len(vs)==sum(vote.values()) and all(v[0]=="disagree" for v in vs):
                    if self.evaluate(cid)[0]!="rejected":
                        flags.append("unsupported_unanimous_rejection:"+cid)
            if len(people)-sum(vote.values())==len(people): flags.append("all_abstain")
            reason="stall_no_new_items" if stall>=STALL_ROUNDS else "round_cap" if num>=MAX_ROUNDS else "running"
            metrics={"round":num,"falsifier":falsifier,"new_items":len(new),
                     "new_by_kind":dict(collections.Counter(x[0] for x in new)),
                     "items":[list(x) for x in sorted(novelty)],"votes":dict(vote),
                     "cited_roots":len(evidence_roots),"cited_families":len(family_set),
                     "flags":flags,"decision":reason,
                     "layer_snapshot":{cid:self.evaluate(cid)[0] for cid in sorted(target_set)}}
            self.c.execute("INSERT INTO rounds VALUES(?,?,?,?,?)",(did,num,falsifier,canon(submissions),canon(metrics)))
            self.c.execute("UPDATE debate SET rounds=?,stall=?,stopped=?,reason=? WHERE id=?",
                           (num,stall,int(reason!="running"),reason,did))
            return metrics
    def summary(self):
        return {"STOP":STOP,"external_enabled":False,
                "claim_layers":dict(collections.Counter(self.evaluate(r[0])[0] for r in self.list("SELECT id FROM claims"))),
                "raw_observations":dict(self.list("SELECT world,count(*) FROM sources GROUP BY world")),
                "integrity":self.get("PRAGMA integrity_check")[0],
                "pending_count":self.get("SELECT count(*) FROM pending")[0],
                "debates":self.get("SELECT count(*) FROM debate")[0]}

