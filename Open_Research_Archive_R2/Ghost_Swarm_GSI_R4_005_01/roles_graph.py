"""Additive local four-role and traceability prototype; no transport."""
import json,collections,hashlib
from epistemic import Memory,STOP,canon,ident,need,text

ROLES=("falsifier","proposer","reproducer","archiver")
CAP=8
DDL="""
CREATE TABLE IF NOT EXISTS role_sessions(
 id TEXT PRIMARY KEY, participants TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS role_rounds(
 session TEXT NOT NULL REFERENCES role_sessions(id),
 number INTEGER NOT NULL CHECK(number BETWEEN 1 AND 8),
 assignment TEXT NOT NULL,
 archive_snapshot TEXT NOT NULL,
 PRIMARY KEY(session,number));
CREATE TABLE IF NOT EXISTS role_turns(
 session TEXT NOT NULL, number INTEGER NOT NULL,
 actor TEXT NOT NULL REFERENCES agents(id), role TEXT NOT NULL,
 outcome TEXT NOT NULL CHECK(outcome IN ('submitted','abstain')),
 claim TEXT REFERENCES claims(id), evidence TEXT REFERENCES sources(id),
 note TEXT NOT NULL, PRIMARY KEY(session,number,role),
 UNIQUE(session,number,actor),
 FOREIGN KEY(session,number) REFERENCES role_rounds(session,number));
"""
def assignment(agents,n):
    need(type(agents) in (tuple,list) and 4<=len(agents)<=CAP and len(set(agents))==len(agents),"4 to 8 distinct agents")
    for a in agents:ident(a)
    need(type(n) is int and 1<=n<=CAP,"round cap")
    a=sorted(agents)
    return {role:a[(n-1+i)%len(a)] for i,role in enumerate(ROLES)}
def sha(v):return hashlib.sha256(canon(v).encode()).hexdigest()
def graph(c):
    """Graph contains only current local database; raw payloads are not embedded."""
    nodes=[]; edges=[]
    def node(k,i,attrs):
        nodes.append({"id":k+":"+str(i),"kind":k}|attrs)
    def edge(k,a,b,attrs=None):
        edges.append({"relation":k,"from":a,"to":b}|(attrs or {}))
    for r in c.execute("SELECT id,family,world FROM agents ORDER BY id"):
        node("agent",r[0],{"family":r[1],"world":r[2]})
    for r in c.execute("SELECT id,author,world,origin,created,kind,parent,root,digest FROM sources ORDER BY id"):
        node("source",r[0],{"world":r[2],"origin":r[3],"created":r[4],"source_kind":r[5],"root":r[7],"sha256":r[8]})
        edge("authored","agent:"+r[1],"source:"+r[0])
        if r[6] is not None:edge("derives_from","source:"+r[0],"source:"+r[6])
    for r in c.execute("SELECT c.id,c.world,c.author,c.source,c.statement,e.layer FROM claims c JOIN layered_memory e ON c.id=e.id AND e.layer<>'raw_observation' ORDER BY c.id"):
        node("claim",r[0],{"world":r[1],"statement":r[4],"layer":r[5]})
        edge("authored","agent:"+r[2],"claim:"+r[0])
        edge("proposal_source","claim:"+r[0],"source:"+r[3])
    for cid,dependency in c.execute("SELECT claim,depends_on FROM links ORDER BY claim,depends_on"):
        edge("depends_on","claim:"+cid,"claim:"+dependency)
    for cid,reviewer,evidence,verdict,reason in c.execute("SELECT claim,reviewer,evidence,verdict,reason FROM reviews ORDER BY claim,reviewer"):
        rid=cid+":"+reviewer
        node("review",rid,{"verdict":verdict,"reason":reason})
        edge("authored","agent:"+reviewer,"review:"+rid)
        edge("review_of","review:"+rid,"claim:"+cid)
        edge("uses_evidence","review:"+rid,"source:"+evidence)
    for s,reason in c.execute("SELECT source,reason FROM invalidations ORDER BY source"):
        node("invalidation",s,{"reason":reason});edge("invalidates","invalidation:"+s,"source:"+s)
    for seq,cid,layer,reason in c.execute("SELECT seq,claim,layer,reason FROM layer_events ORDER BY seq"):
        node("layer_event",seq,{"layer":layer,"reason":reason});edge("status_event","layer_event:"+str(seq),"claim:"+cid)
    ids=[n["id"] for n in nodes]; idset=set(ids)
    need(len(ids)==len(idset),"graph identifier collision")
    need(all(e["from"] in idset and e["to"] in idset for e in edges),"dangling graph edge")
    return {"schema":1,"nodes":nodes,"edges":edges,"STOP":STOP}
def dot(g):
    esc=lambda v:json.dumps(v,ensure_ascii=False)
    lines=["digraph causal_research {","rankdir=LR;"]
    colors={"agent":"lightblue","source":"lightgray","claim":"gold","review":"palegreen","invalidation":"salmon","layer_event":"white"}
    for n in g["nodes"]:
        label=n["id"]+("\\n"+n["layer"] if "layer" in n else "")
        lines.append(f'{esc(n["id"])} [label={esc(label)},style=filled,fillcolor={esc(colors[n["kind"]])}];')
    for e in g["edges"]:
        lines.append(f'{esc(e["from"])} -> {esc(e["to"])} [label={esc(e["relation"])}];')
    return "\n".join(lines+["}"])+"\n"

class FourRoleCoordinator:
    def __init__(self,m:Memory):
        self.m=m
        self.m.c.executescript(DDL)
        for t in ("role_sessions","role_rounds","role_turns"):
            for action in ("UPDATE","DELETE"):
                self.m.c.execute(f"CREATE TRIGGER IF NOT EXISTS immutable_{t}_{action.lower()} BEFORE {action} ON {t} BEGIN SELECT RAISE(ABORT,'immutable role record'); END")
    def start(self,sid,agents):
        ident(sid); assignment(agents,1)
        rows=[self.m.known(a) for a in agents]
        need(all(r["world"]=="fixture" for r in rows),"fixture agents only")
        need(len({r["family"] for r in rows})==len(rows),"role fixture participants require distinct families")
        with self.m.tx():self.m.c.execute("INSERT INTO role_sessions VALUES(?,?)",(sid,canon(sorted(agents))))
    def next_assignment(self,sid):
        r=self.m.get("SELECT participants FROM role_sessions WHERE id=?",(sid,));need(r,"session absent")
        n=self.m.get("SELECT COALESCE(max(number),0)+1 FROM role_rounds WHERE session=?",(sid,))[0]
        return n,assignment(json.loads(r[0]),n)
    def record(self,sid,number,turns):
        with self.m.tx():
            n,mapping=self.next_assignment(sid); need(type(number) is int and number==n,"round number replay/out of order")
            need(type(turns) is dict and set(turns)==set(ROLES),"one turn per role, including abstentions")
            claims=set(); records=[]
            for role in ROLES:
                v=turns[role]
                need(type(v) is dict and set(v)=={"actor","outcome","claim","evidence","note"},"turn schema")
                actor=v["actor"]; outcome=v["outcome"]; cid=v["claim"]; eid=v["evidence"]; note=v["note"]
                need(actor==mapping[role],"wrong assigned actor")
                need(outcome in ("submitted","abstain"),"outcome");text(note,1024)
                if outcome=="abstain":
                    need(cid is None and eid is None,"abstention has no claims or evidence")
                else:
                    c=self.m.get("SELECT * FROM claims WHERE id=?",(cid,))
                    need(c and c["world"]=="fixture","fixture claim required");claims.add(cid)
                    if role=="proposer":need(c["author"]==actor and eid is None,"proposed claim attribution")
                    elif role=="falsifier":need(eid is None,"challenge text is not a measurement")
                    elif role=="reproducer":
                        e=self.m.get("SELECT * FROM sources WHERE id=?",(eid,))
                        review=self.m.get("SELECT * FROM reviews WHERE claim=? AND reviewer=? AND evidence=?",(cid,actor,eid))
                        need(e and review and e["kind"]=="fixture_measurement" and e["author"]==actor and self.m.source_valid(eid),"recorded own reproduction review")
                        orig=self.m.get("SELECT family FROM agents WHERE id=?",(c["author"],))[0]
                        root_author=self.m.get("SELECT author FROM sources WHERE id=?",(e["root"],))[0]
                        root_family=self.m.known(root_author)["family"]
                        need(orig!=self.m.known(actor)["family"] and orig!=root_family,"reproduction cannot derive from proposer family")
                    elif role=="archiver":need(eid is None,"archiver does not assert standalone evidence")
                records.append((sid,n,actor,role,outcome,cid,eid,note))
            snapshot={cid:{"layer":self.m.evaluate(cid)[0],"reason":self.m.evaluate(cid)[1]} for cid in sorted(claims)}
            archived={"claims":snapshot,"graph_digest":sha(graph(self.m.c)),"STOP":STOP}
            self.m.c.execute("INSERT INTO role_rounds VALUES(?,?,?,?)",(sid,n,canon(mapping),canon(archived)))
            self.m.c.executemany("INSERT INTO role_turns VALUES(?,?,?,?,?,?,?,?)",records)
        return {"number":n,"assignment":mapping,"archive":archived}

