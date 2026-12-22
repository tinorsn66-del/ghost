import sys,unittest,tempfile,io,time,base64,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'core'),str(ROOT/'school05'),str(ROOT)]
import torch
from academy06_adapter import Academy06
from PIL import Image,ImageDraw
from red_runtime import Runtime
from mobile_gateway import Gateway
from test_unified12 import snapshot
class Integration(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    torch.set_num_threads(2);cls.a=Academy06(os.environ['GHOST_ACADEMY_06'])
 def test_actual_lexical(self):
    self.assertEqual(self.a.lexical('omena')['translation'],'apple');self.assertEqual(self.a.lexical('apple')['translation'],'omena');self.assertIsNone(self.a.lexical('zzzzunknown'))
 def test_corpus(self):
    self.assertIsInstance(self.a.complete('Suomi'),str)
 def test_camera_and_l1(self):
    with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'state.db') as r:
      g=Gateway(r,'a'*32,0,output=Path(d),interpreter=self.a.interpret)
      try:
        im=Image.new('RGB',(64,64),(150,150,150));ImageDraw.Draw(im).ellipse((12,12,43,43),fill=(220,35,35));b=io.BytesIO();im.save(b,format='JPEG');g.accept(dict(kind='image',media=base64.b64encode(b.getvalue()).decode(),captured_ms=int(time.time()*1000),stream='test'))
        for _ in range(100):
          v=g.vision_snapshot()
          if v['status']=='estimate':break
          time.sleep(.05)
        self.assertEqual(v['status'],'estimate');self.assertIn('academy06',v['perception']['model']);self.assertIn('arvio',v['perception']['description'])
        uid=r.call('identity_profile')['uuid'];prep=r.call('live_prepare','käännä: omena','user.live.text');eid=prep['experience'];dec=r.call('unified_decide',eid,v,self.a.lexical('omena'));grp=prep['group'];mid=r.call('live_measure',eid,snapshot(grp,1,0),snapshot(grp,9,1));res=r.call('unified_commit',eid,mid,dec['reply']);self.assertIn('apple',res['reply']);self.assertEqual(uid,r.call('identity_profile')['uuid'])
        g.accept(dict(kind='media_stop',stream='test'));self.assertEqual(g.vision_snapshot()['status'],'stopped')
      finally:g.close()
 def test_blank(self):
    b=io.BytesIO();Image.new('RGB',(64,64),(150,150,150)).save(b,format='JPEG');self.assertIn('muotoa ei arvioida',self.a.interpret('image',b.getvalue())['description'])
if __name__=='__main__':unittest.main(verbosity=2)
