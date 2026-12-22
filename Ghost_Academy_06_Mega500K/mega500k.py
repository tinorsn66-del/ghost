"""Streaming corpus inventory; never accesses live identity or memory."""
import argparse, sqlite3, re, unicodedata, json, hashlib
from pathlib import Path
WORD=re.compile(r'[^\W\d_]+(?:-[^\W\d_]+)*',re.UNICODE)
def norm(s): return unicodedata.normalize('NFC',' '.join(s.split()))
def split(s): return 'test' if int.from_bytes(hashlib.sha256(s.encode()).digest()[:4],'big')%100==0 else 'train'
def build(a):
 if a.out.exists(): raise FileExistsError(a.out)
 a.out.parent.mkdir(parents=True,exist_ok=True)
 db=sqlite3.connect(a.out);db.executescript('CREATE TABLE rows(lang TEXT,kind TEXT,text TEXT,split TEXT,UNIQUE(lang,kind,text)); CREATE TABLE words(lang TEXT,word TEXT,PRIMARY KEY(lang,word)); CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT);')
 def add(path,lang,kind,kotus=False):
  from academy06 import guard
  for i,line in enumerate(path.open(encoding='utf-8-sig')):
   if i%1000==0: guard()
   if kotus:
    fields=line.rstrip('\r\n').split('\t');s=norm(fields[0]);
    if len(fields)<2: raise ValueError('Kotus TSV expected')
    if s.lower() in ('hakusana','sana') or '100' in fields[-1].split(', '):continue
   else:s=norm(line)
   if not 2<=len(s.encode())<=240:continue
   if kind=='word' and not WORD.fullmatch(s):continue
   if kind=='word':s=s.lower()
   part=split(s);db.execute('INSERT OR IGNORE INTO rows VALUES(?,?,?,?)',(lang,kind,s,part))
   if part=='train':db.executemany('INSERT OR IGNORE INTO words VALUES(?,?)',((lang,w.lower()) for w in WORD.findall(s)))
   if i%10000==0:db.commit()
  db.commit()
 if a.kotus:add(a.kotus,'fi','word',True)
 for lang in ('fi','en'):
  for p in getattr(a,lang+'_words'):add(p,lang,'word')
  for p in getattr(a,lang+'_text'):add(p,lang,'sentence')
  for p in getattr(a,lang+'_dialogue'):add(p,lang,'dialogue')
 db.execute("INSERT INTO meta VALUES('complete','1')");db.commit();report(db,a.goal);db.close()
def report(db,goal):
 counts=dict(db.execute('SELECT lang,count(*) FROM words GROUP BY lang')); rows=[dict(lang=l,kind=k,split=s,n=n) for l,k,s,n in db.execute('SELECT lang,kind,split,count(*) FROM rows GROUP BY lang,kind,split')];r=dict(train_surface_forms=counts,rows=rows,finnish_goal=goal,goal_met=counts.get('fi',0)>=goal,meaning_verified=False,publication=False);print(json.dumps(r,ensure_ascii=False,indent=2));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--kotus',type=Path);p.add_argument('--goal',type=int,default=500000)
 for l in ('fi','en'):
  for k in ('words','text','dialogue'):p.add_argument('--'+l+'-'+k,type=Path,nargs='*',default=[])
 a=p.parse_args();build(a)
