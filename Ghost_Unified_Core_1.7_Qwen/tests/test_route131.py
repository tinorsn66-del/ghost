import sys,unittest,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'core'),str(ROOT/'school05'),str(ROOT)]
from language_route import inspect_input,translation_word
from red_runtime import Runtime
from test_unified12 import snapshot
class FakeAcademy:
    lookup={'omena':[(0,0)],'apple':[(0,1)]}
    def lexical(self,w):return {'word':w,'translation':{'omena':'apple','apple':'omena'}[w],'category':'food'} if w in self.lookup else None
class Tests(unittest.TestCase):
    def test_routes(self):
        a=FakeAcademy()
        for q in ['Käännä: omena','Mikä on omena englanniksi?','Miten omena sanotaan englanniksi?','What is apple in Finnish?']:
            self.assertTrue(inspect_input(q,a)[0])
        self.assertEqual(inspect_input('Mikä on omena suomeksi?',a)[0],{})
        self.assertEqual(inspect_input('Käännä: xyz',a)[0],{})
        self.assertIsNone(inspect_input('Pidän omenasta',a)[0])
        self.assertFalse(inspect_input('omena',a)[1]['meaning_verified'])
    def test_runtime(self):
        with tempfile.TemporaryDirectory() as d,Runtime(Path(d)/'state.db') as r:
            uid=r.call('identity_profile')['uuid']
            for q,kind in [('Mikä on omena englanniksi?','lexical06'),('Kerro minulle tarina avaruudesta','stored_only')]:
                prep=r.call('live_prepare',q,'user.live.text');eid=prep['experience'];lex,_=inspect_input(q,FakeAcademy());dec=r.call('unified_decide',eid,{'status':'unavailable'},lex);self.assertEqual(dec['packet']['kind'],kind)
                g=prep['group'];mid=r.call('live_measure',eid,snapshot(g,1,0),snapshot(g,9,1));res=r.call('unified_commit',eid,mid,dec['reply']);self.assertFalse(res['neural_accepted'])
            self.assertEqual(uid,r.call('identity_profile')['uuid'])
if __name__=='__main__':unittest.main(verbosity=2)
