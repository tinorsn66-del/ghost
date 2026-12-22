import base64, json, sqlite3, tempfile, time, unittest, threading, urllib.request, urllib.error
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
from red_runtime import Runtime
from media_processing import Media
from mobile_gateway import Gateway
from preview_store import read_state,preview_path
from brain_monitor import snapshot
from perception_schema import validate_perception

# Explicit synthetic fixtures: no claim that a real visual model recognized these inputs.
# Small valid JPEG (1x1) is embedded only in tests.
JPEG=base64.b64decode('/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAX/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIQAxAAAAF//8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABBQJ//8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAgBAwEBPwF//8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAgBAgEBPwF//8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQAGPwJ//8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPyF//9oADAMBAAIAAwAAABD/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oACAEDAQE/EB//xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oACAECAQE/EB//xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAE/EB//2Q==')
PCM=b'\x00\x00'*48000

def wait_for(fn,seconds=8):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        value=fn()
        if value:return value
        time.sleep(.025)
    raise AssertionError('condition not reached')

def sample(kind,stamp,stream='phone-test'):
    return {'kind':kind,'captured_ms':stamp,'stream':stream,'media':base64.b64encode(JPEG if kind=='image' else PCM).decode()}

def perception(kind,stamp,stream='phone-test'):
    return {'modality':kind,'stream':stream,'start_ms':stamp if kind=='image' else stamp-3000,'captured_ms':stamp,'description':'fixture interpretation','model':'synthetic fixture','labels':[{'category':'object' if kind=='image' else 'sound','label':'test object' if kind=='image' else 'test sound','score':None if kind=='image' else .7}],'transcript':'test words' if kind=='audio' else ''}

class ResearchTests(unittest.TestCase):
    def test_arbitrary_relation_graph(self):
        with tempfile.TemporaryDirectory() as d:
            with Runtime(Path(d)/'db') as r:
                r.call('observe','a','part_of','b','fixture');r.call('observe','b','part_of','c','fixture')
                def found():return next((x for x in r.call('poll',0,1000) if x['payload'].get('action')=='evaluate_alternatives' and x['payload'].get('graph_kind')=='observed:part_of'),None)
                result=wait_for(found);self.assertEqual(result['payload']['path'],['a','b','c']);self.assertIn('graph reachability only',result['payload']['scope'])
    def test_transition_research_without_new_input(self):
        with tempfile.TemporaryDirectory() as d:
            with Runtime(Path(d)/'db') as r:
                for val in ('low','high','low','high','low','high'):r.call('observe','mobile.vision','frame_change',val,'L4.mobile.measured_features')
                q=wait_for(lambda:next((e['payload'] for e in r.call('poll',0,1000) if e['payload'].get('action')=='evaluate_research' and e['payload'].get('family')=='transitions' and len(e['payload']['evidence'])>=6),None))
                self.assertEqual(sum(x['count'] for x in q['transitions']),5);self.assertEqual(q['prequential']['correct'],q['prequential']['trials']);self.assertGreater(q['prequential']['trials'],0)
                time.sleep(.7);a=r.call('status');time.sleep(.7);b=r.call('status');self.assertEqual(a['sensory_inquiry']['answered'],b['sensory_inquiry']['answered']);self.assertGreater(b['network']['replay_steps'],a['network']['replay_steps'])
    def test_perception_temporal_pair_and_no_training(self):
        with tempfile.TemporaryDirectory() as d:
            dbpath=Path(d)/'db'
            with Runtime(dbpath) as r:
                now=int(time.time()*1000);i=r.call('observe_perception',perception('image',now));a=r.call('observe_perception',perception('audio',now+1000));other=r.call('observe_perception',perception('audio',now+1000,'other-phone'))
                def found():return next((e['payload'] for e in r.call('poll',0,1000) if e['payload'].get('action')=='evaluate_research' and e['payload'].get('family')=='multisensory'),None)
                q=wait_for(found);self.assertEqual(q['pairs'],[[i,a]]);self.assertNotIn(other,q['evidence']);self.assertEqual(q['associations'][0]['vision'],'test object');identity=r.call('status')['identity']
            with closing(sqlite3.connect(dbpath)) as db:
                self.assertEqual(db.execute('SELECT confidence FROM l2_experience WHERE id=?',(i,)).fetchone()[0],0)
                self.assertEqual(db.execute('SELECT count(*) FROM rc3_claim WHERE eid IN (?,?,?)',(i,a,other)).fetchone()[0],0)
                self.assertEqual(db.execute('SELECT count(*) FROM rc4_samples WHERE eid IN (?,?,?)',(i,a,other)).fetchone()[0],0)
            with Runtime(dbpath) as r:self.assertEqual(r.call('status')['identity'],identity)
    def test_conflict_research(self):
        with tempfile.TemporaryDirectory() as d:
            with Runtime(Path(d)/'db') as r:
                a=r.call('observe','a','related','b','fixture');b=r.call('observe','a','not_related','b','fixture')
                q=wait_for(lambda:next((e['payload'] for e in r.call('poll',0,1000) if e['payload'].get('action')=='evaluate_research' and e['payload'].get('family')=='conflict'),None));self.assertEqual(q['support'],[a]);self.assertEqual(q['contradiction'],[b])
    def test_schema_refuses_invalid_score(self):
        p=perception('image',100000);p['labels'][0]['score']=float('nan')
        with self.assertRaises(ValueError):validate_perception(p)

class MediaTests(unittest.TestCase):
    def test_authenticated_parallel_media_to_l1(self):
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/'run';dbpath=output/'db'
            def fake(_self,kind,raw):
                self.assertEqual(raw,JPEG if kind=='image' else PCM)
                return perception(kind,100000)
            with patch.object(Media,'interpret',fake),Runtime(dbpath) as r:
                g=Gateway(r,'t'*32,0,output=output)
                def send(p,token='t'*32):
                    req=urllib.request.Request('http://127.0.0.1:'+str(g.server.server_port)+'/observe',json.dumps(p).encode(),{'Authorization':'Bearer '+token,'Content-Type':'application/json'})
                    try:
                        with urllib.request.urlopen(req,timeout=10) as response:return response.status
                    except urllib.error.HTTPError as e:return e.code
                try:
                    now=int(time.time()*1000);self.assertEqual(send(sample('image',now),'wrong'),401)
                    bad=sample('audio',now);bad['media']='bad';self.assertEqual(send(bad),400)
                    results=[];threads=[threading.Thread(target=lambda p=p:results.append(send(p))) for p in (sample('image',now),sample('audio',now+1000))]
                    for t in threads:t.start()
                    for t in threads:t.join()
                    self.assertEqual(sorted(results),[200,200])
                    state=wait_for(lambda:(lambda x:x if all(x.get(k,{}).get('experience') for k in ('image','audio')) else None)(read_state(output)))
                    self.assertEqual(state['image']['perception']['captured_ms'],now);self.assertEqual(len(state['audio']['wave']),120);self.assertTrue(state['image']['preview']);self.assertEqual(preview_path(output).stat().st_mode&0o777,0o600);self.assertFalse((output/'senses.json').exists())
                    self.assertEqual(send({'kind':'media_stop','stream':'phone-test'}),200)
                    state=read_state(output);self.assertNotIn('preview',state['image']);self.assertNotIn('wave',state['audio']);self.assertEqual(state['image']['status'],'stopped')
                    self.assertEqual(send(sample('image',now+2000)),200);self.assertNotIn('preview',read_state(output)['image'])
                finally:g.close()
                self.assertFalse(preview_path(output).exists())
            with closing(sqlite3.connect(dbpath)) as db:
                rows=db.execute("SELECT payload FROM l2_experience WHERE source='L4.mobile.semantic_estimate'").fetchall();self.assertEqual(len(rows),2);self.assertTrue(all('media' not in json.loads(p) for (p,) in rows))
    def test_missing_models_no_fake_perception(self):
        class R:
            def call(self,*args):raise AssertionError('No model output must not become perception')
        with tempfile.TemporaryDirectory() as d,patch.dict('os.environ',{'GHOST_VISION_MODEL':'','GHOST_AUDIO_BACKEND':'','GHOST_WHISPER_CLI':'','GHOST_WHISPER_MODEL':''}):
            m=Media(R(),Path(d))
            try:
                m.accept(sample('image',int(time.time()*1000)));state=wait_for(lambda:(lambda x:x if x.get('image',{}).get('status')=='no_model_or_no_result' else None)(read_state(d)));self.assertNotIn('experience',state['image'])
            finally:m.close()
    def test_monitor_prefers_report_session(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d);good=out/'sessions'/'100';failed=out/'sessions'/'999';good.mkdir(parents=True);failed.mkdir();(good/'events.jsonl').write_text(json.dumps({'id':1,'topic':'cognition','stamp':time.time(),'payload':{'action':'test'}})+'\n');(failed/'report.json').write_text('{"status":"failed"}');(out/'report.json').write_text('{"status":"running","session":"100"}')
            s=snapshot(out);self.assertEqual(s['session'],'100');self.assertEqual(s['events'][0]['id'],1);self.assertIsNone(s['log_error'])
if __name__=='__main__':unittest.main()
