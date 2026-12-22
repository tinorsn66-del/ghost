#!/usr/bin/env python3
"""Create a new memory from a historical prefix; never modify the original database."""
import argparse,fcntl,hashlib,json,os,sqlite3
from pathlib import Path
from contextlib import closing
from L2_cognitive.memory import Memory
from l1_identity import PROPOSAL

def restore(source,destination,cutoff,name):
    source=Path(source).resolve();destination=Path(destination).resolve()
    if not source.is_file():raise FileNotFoundError(source)
    if source==destination or destination.exists():raise FileExistsError(destination)
    if cutoff<1:raise ValueError('invalid cutoff')
    with open(str(source)+'.lock','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        with closing(sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)) as src:
            if src.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise ValueError('source corrupt')
            uid=src.execute("SELECT value FROM l2_meta WHERE key='identity'").fetchone()[0]
            row=src.execute('SELECT source,payload FROM l2_experience WHERE id=?',(cutoff,)).fetchone()
            if not row or row[0]!='L1.internal.live_reply':raise ValueError('cutoff is not a historical Ghost reply')
            text=json.loads(row[1]).get('text','')
            if not any(next(x for x in m.groups() if x is not None)==name for m in PROPOSAL.finditer(text.strip(' "'))):raise ValueError('name does not match historical proposal')
            lockdir=Path.home()/'.cache/ghost-native/locks';lockdir.mkdir(parents=True,exist_ok=True)
            with open(lockdir/(hashlib.sha256(uid.encode()).hexdigest()+'.lock'),'a') as identity_lock:
                fcntl.flock(identity_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                rows=src.execute('SELECT id,stamp,kind,payload,source,confidence,revision_of FROM l2_experience WHERE id<=? ORDER BY id',(cutoff,)).fetchall()
                ids={r[0] for r in rows}
                if any(r[-1] is not None and r[-1] not in ids for r in rows):raise ValueError('prefix contains unresolved revision reference')
                total=src.execute('SELECT count(*) FROM l2_experience').fetchone()[0]
                destination.parent.mkdir(parents=True,exist_ok=True)
                fd=os.open(destination,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
                try:
                    with closing(sqlite3.connect(destination)) as dst:
                        Memory(dst)
                        dst.execute('PRAGMA foreign_keys=ON')
                        with dst:
                            dst.execute("UPDATE l2_meta SET value=? WHERE key='identity'",(uid,))
                            dst.execute("INSERT INTO l2_meta VALUES('restored_name_proposal',?)",(json.dumps({'name':name,'evidence':cutoff,'source':'historical_generated_text_unverified'}),))
                            dst.executemany('INSERT INTO l2_experience VALUES(?,?,?,?,?,?,?)',rows)
                            dst.executemany('INSERT INTO l2_bus(topic,payload,stamp) VALUES(?,?,?)',[('experience',json.dumps({'id':r[0]}),r[1]) for r in rows])
                            # Keep no derived weights, pending tasks, identity registry or post-cutoff summaries.
                            # RedCore ingests retained experience records anew on startup.
                        if dst.execute('PRAGMA quick_check').fetchone()[0]!='ok' or dst.execute('PRAGMA foreign_key_check').fetchone():raise ValueError('restored database invalid')
                except BaseException:
                    destination.unlink(missing_ok=True);raise
                return {'identity':uid,'cutoff':cutoff,'historical_name':name,'retained':len(rows),'excluded':total-len(rows),'original':str(source),'restored':str(destination),'derived_state':'rebuilt by L1 on startup; not a historical snapshot'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('destination');p.add_argument('--cutoff',type=int,required=True);p.add_argument('--name',required=True);a=p.parse_args();print(json.dumps(restore(a.source,a.destination,a.cutoff,a.name),ensure_ascii=False,indent=2))
