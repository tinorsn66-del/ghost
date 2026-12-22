"""RC7 persistent evidence-grounded questions and counterfactual graph tests.
Results describe a finite observed graph, not unrestricted causal reasoning.
No external actions, no conjecture used as training evidence.
"""
import json
from collections import defaultdict, deque
from plastic_network import digest


def routes(graph, start, excluded=None):
    found = {start: [start]}
    q = deque([start])
    while q:
        a = q.popleft()
        for b in sorted(graph.get(a, {})):
            if (a, b) == excluded or b in found:
                continue
            found[b] = found[a] + [b]
            q.append(b)
    return found


class Inquiry:
    def __init__(self, core):
        self.core, self.db = core, core.db
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS rc7_inquiry(
            key TEXT PRIMARY KEY, graph_kind TEXT NOT NULL, source TEXT NOT NULL,
            target TEXT NOT NULL, snapshot TEXT NOT NULL, question TEXT NOT NULL,
            state TEXT NOT NULL, question_eid INTEGER, result_eid INTEGER, result TEXT);
        CREATE INDEX IF NOT EXISTS rc7_inquiry_open ON rc7_inquiry(state,graph_kind,source,target);
        ''')
        self.dirty = True
        self.graphs = {}

    def collect(self):
        graphs = {'is_a': defaultdict(dict), 'imports': defaultdict(dict)}
        # Arbitrary observed relations get separate graphs. No cross-relation transitivity is assumed.
        for e,a,r,b in self.db.execute("SELECT eid,s,r,o FROM rc3_claim WHERE r!='is_a' AND substr(r,1,4)!='not_' ORDER BY eid"):
            if a!=b and self.core.supported(e):graphs.setdefault('observed:'+r,defaultdict(dict))[a].setdefault(b,[]).append(e)
        for e,a,b in self.db.execute("SELECT eid,s,o FROM rc3_claim WHERE r='is_a' ORDER BY eid"):
            if a != b and self.core.supported(e):
                graphs['is_a'][a].setdefault(b, []).append(e)
        row = self.db.execute("SELECT id,payload FROM l2_experience WHERE source='L1.internal.self_inspection' AND kind='observation' ORDER BY id DESC LIMIT 1").fetchone()
        if row:
            e, raw = row
            files = [f for f in json.loads(raw).get('report', {}).get('files', []) if not f['file'].split('/')[-1].startswith('test_')]
            modules = {f['file'].removesuffix('.py').replace('/','.'): f['file'] for f in files}
            for f in files:
                a = f['file']
                for imp in f.get('imports', []):
                    module = imp.get('module', '')
                    if module.startswith('.'):
                        level = len(module)-len(module.lstrip('.'))
                        parts = a.split('/')[:-1]
                        if level > len(parts)+1: continue
                        module = '.'.join(parts[:len(parts)-level+1]+[module.lstrip('.')]).strip('.')
                    b = modules.get(module) or modules.get(module+'.__init__')
                    if b and a != b: graphs['imports'][a][b] = [e]
        return graphs

    def refresh(self):
        self.graphs = self.collect()
        for (old_kind,) in self.db.execute("SELECT DISTINCT graph_kind FROM rc7_inquiry WHERE state IN ('open','answered')").fetchall():self.graphs.setdefault(old_kind,defaultdict(dict))
        for kind,graph in self.graphs.items():
            neg_relation='not_is_a' if kind=='is_a' else 'not_'+kind.removeprefix('observed:') if kind.startswith('observed:') else None
            negative=set(self.db.execute('SELECT s,o FROM rc3_claim WHERE r=?',(neg_relation,))) if neg_relation else set()
            desired=set()
            for a in sorted(graph):
                reachable=routes(graph,a)
                # Hash only the reachable graph of this source. Unrelated observations
                # do not invalidate its questions. IDs are provenance, not novelty.
                edges=[(x,y) for x in sorted(reachable) for y in sorted(graph.get(x,{}))]
                for b,path in reachable.items():
                    if len(path)<3:continue
                    snapshot=digest([edges,(a,b) in negative])
                    key=digest([kind,a,b,snapshot]); desired.add(key)
                    question={'graph_kind':kind,'source':a,'target':b,'path':path,
                              'question':'Which links on this indirect route are necessary for reachability in the observed graph?',
                              'alternatives':['route remains after link removal','no route remains in observed graph'],
                              'scope':'counterfactual graph test, not a real-world intervention'}
                    self.db.execute("INSERT OR IGNORE INTO rc7_inquiry VALUES(?,?,?,?,?,?,'open',NULL,NULL,NULL)",(key,kind,a,b,snapshot,json.dumps(question,sort_keys=True)))
                    self.db.execute("UPDATE rc7_inquiry SET state='open',question_eid=NULL,result_eid=NULL,result=NULL WHERE key=? AND state='superseded'",(key,))
            for key,qe,re in self.db.execute("SELECT key,question_eid,result_eid FROM rc7_inquiry WHERE graph_kind=? AND state IN ('open','answered')",(kind,)).fetchall():
                if key in desired:continue
                self.db.execute("UPDATE rc7_inquiry SET state='superseded' WHERE key=?",(key,))
                if qe:
                    p={'question_key':key,'status':'superseded','reason':'observed relevant graph changed'}
                    eid=self.core.record('reflection',p,'L1.internal.inquiry_revision',0.,re or qe)
                    self.core.finish({'action':'inquiry_revision','experience':eid,**p,'features':[4,11,12]})
        self.dirty=False

    def step(self):
        with self.db:
            if self.dirty:self.refresh()
            # Finish an existing question first. Otherwise let neural activation
            # prioritize a new question, without using activation as proof.
            rows=self.db.execute("SELECT key,graph_kind,source,target,question,question_eid FROM rc7_inquiry WHERE state='open' ORDER BY question_eid IS NULL, rowid").fetchall()
            if not rows:return False
            active=self.core.net._active(); base=self.core.net.get('baseline',.10)
            def priority(row):
                _,kind,a,b,_,qe=row
                prefix='file:' if kind=='imports' else 'concept:'
                return (qe is not None, abs(active.get(prefix+a,base)-base)+abs(active.get(prefix+b,base)-base))
            row=max(rows,key=priority)
            key,kind,a,b,raw,qe=row; q=json.loads(raw); graph=self.graphs[kind]
            path=q['path']; edges=list(zip(path,path[1:]))
            evidence=sorted({e for x,y in edges for e in graph[x][y]})
            if qe is None:
                prior=None
                if kind=='is_a':
                    for te,raw in self.db.execute('SELECT eid,payload FROM rc3_thought WHERE valid=1 ORDER BY eid'):
                        old=json.loads(raw)
                        if old.get('path')==path and old.get('status')=='deduced_under_is_a_rule':prior=te;break
                p={**q,'question_key':key,'evidence':evidence,'status':'open','parent_thought':prior}
                eid=self.core.record('reflection',p,'L1.internal.inquiry_question',0.)
                self.db.execute('UPDATE rc7_inquiry SET question_eid=? WHERE key=?',(eid,key))
                self.core.finish({'action':'form_question','experience':eid,**p,'features':[1,5,7]})
            else:
                checks=[]
                for x,y in edges:
                    alt=routes(graph,a,(x,y)).get(b)
                    if alt:evidence.extend(e for u,v in zip(alt,alt[1:]) for e in graph[u][v])
                    checks.append({'removed_edge':[x,y],'alternative_path':alt,'reachable':alt is not None})
                neg_relation='not_is_a' if kind=='is_a' else 'not_'+kind.removeprefix('observed:') if kind.startswith('observed:') else None
                conflict=bool(neg_relation and self.db.execute('SELECT 1 FROM rc3_claim WHERE s=? AND r=? AND o=?',(a,neg_relation,b)).fetchone())
                if conflict:evidence.extend(e for (e,) in self.db.execute('SELECT eid FROM rc3_claim WHERE s=? AND r=? AND o=?',(a,neg_relation,b)))
                p={**q,'question_key':key,'parent_experience':qe,'evidence':sorted(set(evidence)),
                   'checks':checks,'endpoint_conflict':conflict,'status':'conflicted' if conflict else 'evaluated_in_graph',
                   'scope':'graph reachability only; missing route is not proof of real-world necessity'}
                eid=self.core.record('reflection',p,'L1.internal.inquiry_evaluation',0.,qe)
                self.db.execute("UPDATE rc7_inquiry SET state='answered',result_eid=?,result=? WHERE key=?",(eid,json.dumps(p),key))
                self.core.finish({'action':'evaluate_alternatives','experience':eid,**p,'features':[1,4,5,11]})
            return True

    def metrics(self):
        states=dict(self.db.execute('SELECT state,count(*) FROM rc7_inquiry GROUP BY state'))
        last=self.db.execute("SELECT result FROM rc7_inquiry WHERE state='answered' ORDER BY result_eid DESC LIMIT 1").fetchone()
        return {'open':states.get('open',0),'answered':states.get('answered',0),'superseded':states.get('superseded',0),'last_result':json.loads(last[0]) if last else None}
