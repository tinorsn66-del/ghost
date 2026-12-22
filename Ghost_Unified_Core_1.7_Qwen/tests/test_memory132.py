import sys,sqlite3,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
from live_chat import LiveChat
from l1_dialogue import decide
from language_route import inspect_input
class Core:
 def __init__(self):
  self.db=sqlite3.connect(':memory:');self.state={'live_text_language':'fi'}
  self.db.execute('CREATE TABLE l2_experience(id INTEGER PRIMARY KEY,kind TEXT,source TEXT,payload TEXT)')
 def get(self,k,d=None):return self.state.get(k,d)
 def set(self,k,v):self.state[k]=v
class Tests(unittest.TestCase):
 def test_old_memory(self):
  c=Core();c.db.executemany('INSERT INTO l2_experience VALUES(?,?,?,?)',[(i,'observation','user.live.text',json.dumps({'text':('harvinainen muisto '+str(i)) if i<=4 else 'muu teksti'})) for i in range(1,2201)])
  p=decide(c,'Muistatko harvinainen?',2201);self.assertEqual(p['evidence'],[4,3,2,1]);c.db.close()
 def test_chat_more_than_80(self):
  c=LiveChat()
  for i in range(500):c.publish('user',str(i))
  self.assertEqual(len(c.snapshot()['messages']),500)
 def test_resource_budget(self):
  c=LiveChat();c.byte_budget=1024
  for i in range(50):c.publish('user','x'*100)
  self.assertLessEqual(c.bytes_used,1024);self.assertEqual(c.snapshot()['messages'][-1]['id'],50)
 def test_all_tokens(self):
  _,route=inspect_input(' '.join('sana'+str(i) for i in range(100)),None);self.assertEqual(route['tokens'],100)
if __name__=='__main__':unittest.main(verbosity=2)
