"""L1's experimental evidence-based communication policy. No timers or language-model authority."""
import hashlib,json

def decide_event(core,event_id,floor):
    row=core.db.execute('SELECT topic,payload FROM l2_bus WHERE id=?',(event_id,)).fetchone()
    if not row or row[0]!='cognition':return None
    p=json.loads(row[1]); action=p.get('action'); evidence=p.get('evidence',[])
    if not isinstance(evidence,list) or not evidence or not all(type(i) is int for i in evidence):return None
    # No announcements from replay of old memories, model replies or every sensory sample.
    observations=[]
    for eid in evidence:
        r=core.db.execute('SELECT kind,source,payload FROM l2_experience WHERE id=?',(eid,)).fetchone()
        if r and r[0]=='observation' and r[1].startswith('user.') and eid>floor:
            observations.append(eid)
    if not observations:return None
    if action=='derive' and p.get('status')=='deduced_under_is_a_rule' and core.valid_path(p):
        path=p.get('path',[])
        if len(path)<3:return None
        content={'kind':'knowledge','claims':[],'deductions':[[path[0],'is_a',path[-1]]],'evidence':evidence}
    elif action=='form_question' and p.get('status')=='open' and isinstance(p.get('question'),str):
        content={'kind':'research_question','question':p['question'],'subject':p.get('source'),'target':p.get('target'),'evidence':evidence}
    else:return None
    # Semantic deduplication persists across restart; not a delay or rate limit.
    key=hashlib.sha256(json.dumps({k:v for k,v in content.items() if k!='evidence'},sort_keys=True,ensure_ascii=True).encode()).hexdigest()
    with core.db:
        core.db.execute('CREATE TABLE IF NOT EXISTS l1_communication_v5 (key TEXT PRIMARY KEY,event_id INTEGER,decision TEXT)')
        if not core.db.execute('INSERT OR IGNORE INTO l1_communication_v5 VALUES(?,?,?)',(key,event_id,json.dumps(content,ensure_ascii=True))).rowcount:return None
    return {**content,'act':'communicate','trigger_event':event_id,'decision_key':key}
