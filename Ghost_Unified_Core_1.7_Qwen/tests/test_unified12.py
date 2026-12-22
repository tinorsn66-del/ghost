import sys,tempfile,sqlite3,time,json,unittest,urllib.request,urllib.error,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'core'),str(ROOT/'school05'),str(ROOT)]
from red_runtime import Runtime
from ghost_live import CHANNELS,identity
from live_chat import LiveChat
from mobile_gateway import Gateway
from backup_v12 import backup
from unified_dialogue import practice
from adapter05 import SchoolCortex
from school5 import Dialogue,Mega
import torch

def snapshot(group,cycle,ack):
 return dict(cycle=cycle,ack=ack,group=group,active=1,saturated=0,activity=.1,input_activity=.1,other_activity=.1,chemistry={k:.1 for k in CHANNELS},wall_time=time.time())

def turn(r,text,wrong=False):
 prep=r.call('live_prepare',text,'user.live.text');eid=prep['experience'];d=r.call('unified_decide',eid,{'status':'unavailable'});p=d['packet'];g=p.get('group',prep['group']);a,b=snapshot(g,1,0),snapshot(g,9,1);mid=r.call('live_measure',eid,a,b)
 if p['kind']=='neural_report':
  from test_semantic140 import FakeWorker
  from semantic_transport import send,clean_snapshot
  b,a,receipts=send(FakeWorker(),p['concepts']);mid=r.call('live_measure',eid,clean_snapshot(b),clean_snapshot(a))
  return r.call('unified_commit',eid,mid,'WRONG' if wrong else p['expected'],p['concepts'],receipts)
 return r.call('unified_commit',eid,mid,d['reply'])

class Tests(unittest.TestCase):
 def test_l1_memory_identity_and_history(self):
  with tempfile.TemporaryDirectory() as d:
   db=Path(d)/'state.db'
   with Runtime(db) as r:
    uid=r.call('identity_profile')['uuid'];r.call('text_language','fi')
    turn(r,'Nimeni on Ray.');self.assertIn('Ray',turn(r,'Mikä nimeni on?')['reply']);self.assertIn('Ghost',turn(r,'Kuka olet?')['reply'])
    self.assertIsNone(r.call('identity_profile')['chosen_name'])
    turn(r,'Kissa on eläin.');self.assertIn('Kissa on eläin',turn(r,'Muistatko kissa?')['reply'])
    turn(r,'Havainto: punainen pallo, pöydällä.');self.assertTrue(turn(r,'Minkä värinen se on?')['neural_accepted']);self.assertFalse(turn(r,'Missä se sijaitsee?',wrong=True)['neural_accepted'])
    self.assertIn('Tuoretta kamerakuvaa',turn(r,'Mitä näet?')['reply'])
    p=r.call('unified_practice_decide','Harjoitus: Havainto: sininen auto, laatikossa. | Mikä tuo on?');self.assertIsNotNone(p)
    before=snapshot(p['group'],1,0);after=snapshot(p['group'],9,1)
    self.assertFalse(r.call('unified_practice_assess',before,after,p['concepts'],'wrong')['accepted'])
    self.assertIsNone(r.call('unified_practice_decide','Harjoitus: Havainto: sininen auto, laatikossa. | Oletko varma?'))
    history=r.call('unified_history');self.assertTrue(any(x['text'].startswith('[Kielialue]') for x in history));self.assertFalse(any('Harjoitus:' in x['text'] for x in history))
   with Runtime(db) as r:
    self.assertEqual(uid,r.call('identity_profile')['uuid']);self.assertEqual(history,r.call('unified_history'));self.assertTrue(turn(r,'Mikä tuo on?')['neural_accepted'])
 def test_gateway_shared_queue_auth_stop(self):
  with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'db') as r:
   chat=LiveChat();stop=[False];token='a'*32;g=Gateway(r,token,0,chat=chat,telemetry=lambda:snapshot(0,1,0),stop_check=lambda:stop[0]);url=f'http://127.0.0.1:{g.server.server_port}'
   def req(path,data=None,key=token):
    q=urllib.request.Request(url+path,None if data is None else json.dumps(data).encode(),{'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    try:
     with urllib.request.urlopen(q,timeout=5) as f:return f.status,json.load(f)
    except urllib.error.HTTPError as e:return e.code,json.load(e)
   try:
    self.assertEqual(req('/health',key='wrong')[0],401);self.assertEqual(req('/health')[0],200)
    self.assertEqual(req('/chat',{'text':'Kuka olet?'})[0],202);line=chat.incoming.get_nowait();chat.publish('user',line);chat.publish('assistant',turn(r,line)['reply']);self.assertEqual(len(req('/chat')[1]['messages']),2)
    self.assertEqual(req('/observe',{'kind':'vision','light':.8})[0],200);self.assertEqual(req('/telemetry')[1]['network']['cycle'],1)
    stop[0]=True;self.assertEqual(req('/chat',{'text':'hei'})[0],503)
   finally:g.close()
 def test_model_load_and_candidate(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'model.pt';torch.set_num_threads(2);m=Dialogue(Mega(24,2));torch.save(dict(format=7,width=24,layers=2,weights=m.state_dict(),epoch=20),p);h=hashlib.sha256(p.read_bytes()).digest();c=SchoolCortex(p,2)
   q=practice('Harjoitus: Havainto: punainen pallo, pöydällä. | Mitä näet?');v,s=c.candidate(q);self.assertEqual(len(v),5);self.assertEqual(h,hashlib.sha256(p.read_bytes()).digest());self.assertEqual(c.epoch,20)
 def test_backup(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);run=root/'run';run.mkdir();db=run/'ghost_test.db'
   with Runtime(db) as r:uid=r.call('identity_profile')['uuid']
   for name in ('manifest.json','gpu.ckpt','gpu.ckpt.previous'):(run/name).write_bytes(name.encode())
   lang=root/'latest.pt';lang.write_bytes(b'fake');dest=root/'backup';backup(run,dest,uid,lang);self.assertEqual(identity(dest/'ghost_test.db'),uid);self.assertEqual((dest/'gpu.ckpt').read_bytes(),(run/'gpu.ckpt').read_bytes());backup(run,dest,uid,lang)
if __name__=='__main__':unittest.main(verbosity=2)
