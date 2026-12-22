import os,time,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from media_processing import Media
from mobile_gateway import Gateway
from sensory_dialogue import visual_query,render
from l1_semantic import LocalSemantic,clean_candidate,ROLE_STOPS
from ghost_recovery import Dialogue
from red_runtime import Runtime
from test_recovery import GPU,wait

class SensoryTests(unittest.TestCase):
    def test_role_boundary(self):
        for role in ('Tekoälyn vastaus','Tekoäly vastasi','Tekoäly vastaa','Tekoälyjen vastaukset'):
            self.assertEqual(clean_candidate('moi\n'+role+': moi\nromaani'),'moi')
            self.assertIn('\n'+role+':',ROLE_STOPS)
        self.assertEqual(clean_candidate('Ensimmäinen rivi.\nToinen rivi.'),'Ensimmäinen rivi.\nToinen rivi.')
    def test_snapshot_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            class R:pass
            m=Media(R(),d)
            try:
                self.assertEqual(m.vision_snapshot()['status'],'unavailable')
                now=time.time()
                with m.lock:m.state['image']={'received':now,'stream':'a'}
                with patch.dict(os.environ,{'GHOST_VISION_MODEL':''}):self.assertEqual(m.vision_snapshot()['status'],'no_model')
                with patch.dict(os.environ,{'GHOST_VISION_MODEL':'local-test'}):
                    self.assertEqual(m.vision_snapshot()['status'],'pending')
                    with m.lock:m.state['image'].update(perception={'description':'testihiiri','labels':[]},experience=42,interpretation_received=now)
                    self.assertEqual(m.vision_snapshot()['status'],'estimate')
                    with m.lock:m.state['image']['interpretation_received']=now-20
                    self.assertEqual(m.vision_snapshot()['status'],'pending')
                    with m.lock:m.state['image']['received']=now-20
                    self.assertEqual(m.vision_snapshot()['status'],'stale')
                    m.revoke('a');self.assertEqual(m.vision_snapshot()['status'],'stopped')
            finally:m.close()
    def test_actual_l1_path(self):
        with tempfile.TemporaryDirectory() as d, Runtime(Path(d)/'db') as r:
            calls=[];out=[];errors=[]
            v={'status':'estimate','perception':{'description':'Pöydällä hiiri','labels':[]},'age_seconds':1.2,'experience':1}
            s=Dialogue(r,GPU(),LocalSemantic(transport=lambda _:calls.append(1) or 'Moi'),out.append,errors.append,vision=lambda:v)
            r.call('text_language','fi');s.submit('mitä näet?');wait(s,lambda:len(out)==1)
            self.assertIn('Pöydällä hiiri',out[0]);self.assertIn('arvio',out[0]);self.assertFalse(calls);self.assertFalse(errors)
            v={'status':'no_model'};s.submit('Mitä näet kamerassa?');wait(s,lambda:len(out)==2)
            self.assertIn('ei ole asetettu',out[1]);self.assertNotIn('hiiri',out[1]);self.assertFalse(calls);self.assertFalse(errors)
    def test_media_ingress_to_dialogue(self):
        import base64
        with tempfile.TemporaryDirectory() as d, Runtime(Path(d)/'db') as r:
            g=Gateway(r,'x'*48,0,output=Path(d)/'run')
            try:
                g.media.interpreter=lambda kind,raw:{'description':'Testikuvassa hiiri','labels':[{'category':'object','label':'hiiri','score':None}],'model':'simulated'}
                g.accept({'kind':'image','media':base64.b64encode(b'\xff\xd8fake\xff\xd9').decode(),'captured_ms':int(time.time()*1000),'stream':'camera'})
                deadline=time.monotonic()+5
                while g.vision_snapshot()['status']!='estimate' and time.monotonic()<deadline:time.sleep(.02)
                self.assertEqual(g.vision_snapshot()['status'],'estimate')
                out=[];errors=[];s=Dialogue(r,GPU(),LocalSemantic(transport=lambda _: '[SILENCE]'),out.append,errors.append,vision=g.vision_snapshot)
                r.call('text_language','fi');s.submit('mitä näet?');wait(s,lambda:len(out)==1)
                self.assertIn('Testikuvassa hiiri',out[0]);self.assertFalse(errors)
                g.accept({'kind':'media_stop','stream':'camera'});self.assertEqual(g.vision_snapshot()['status'],'stopped')
            finally:g.close()
    def test_features_only(self):
        class R:
            def call(self,*args):pass
        g=Gateway(R(),'x'*48,0)
        try:
            g.accept({'kind':'vision','light':.9,'motion':.1})
            p=g.vision_snapshot();self.assertEqual(p['status'],'unavailable');self.assertEqual(p['features']['brightness'],'bright')
            self.assertIn('kirkas',render({'vision':p,'lang':'fi'}))
        finally:g.close()
if __name__=='__main__':unittest.main()
