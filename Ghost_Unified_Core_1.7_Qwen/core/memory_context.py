"""Read-only evidence retrieval. Associations are cues, never facts or instructions."""
import re

def lexical_overlap(query, text):
    # Lightweight Finnish inflection tolerance, not a morphological analyzer.
    candidates=set(re.findall(r'[^\W_]{3,}',text.casefold()))
    return sum(any(t==c or min(len(t),len(c))>=5 and (t.startswith(c) or c.startswith(t) or t[:4]==c[:4]) for c in candidates) for t in query)

def retrieve(db,terms,memories,before=None):
    # Query the learned evidence links, not arbitrary generated biography.
    associations=[]; ids=set()
    for term in sorted(terms)[:12]:
        rows=db.execute('SELECT l.dst,l.weight,e.eid FROM rc4_link l JOIN rc4_evidence e ON e.src=l.src AND e.dst=l.dst WHERE l.src=?'+(' AND e.eid<?' if before is not None else '')+' ORDER BY l.weight DESC,e.eid DESC LIMIT 8',('term:'+term,before) if before is not None else ('term:'+term,)).fetchall()
        for dst,weight,eid in rows:
            if eid not in ids:associations.append({'cue':term,'associated':dst,'evidence':eid});ids.add(eid)
    def score(x):
        return 3*lexical_overlap(terms,x['text'])+int(x['id'] in ids)
    ranked=sorted(memories,key=score,reverse=True)
    selected=[x for x in ranked if score(x)>0][:16]
    return selected,associations[:6]
