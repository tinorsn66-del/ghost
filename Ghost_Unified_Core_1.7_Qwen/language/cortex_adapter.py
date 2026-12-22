from pathlib import Path
import torch
from semantic import Semantic,Mega,ids,packet
from mega import BOS,EOS
class Cortex:
    def __init__(self,path,threads=4):
        torch.set_num_threads(threads)
        meta=torch.load(Path(path),map_location='cpu',weights_only=True)
        if (meta['format'],meta['width'],meta['layers'])!=(4,1440,2):raise ValueError('existing full-size format 4 checkpoint required')
        self.model=Semantic(Mega(meta['width'],meta['layers']));self.model.load_state_dict(meta['weights'],strict=True);self.model.eval()
    @torch.inference_mode()
    def interpret(self,text):
        if not isinstance(text,str) or not 1<=len(text.encode())<=128:return None
        return packet([int(x.argmax(1)[0]) for x in self.model.understand([text])])
    @torch.inference_mode()
    def produce(self,decision,snapshot):
        # The measured state is supplied to the bridge, not falsely interpreted as a thought.
        if not snapshot or snapshot['saturated']:raise ValueError('invalid GPU context')
        h=self.model.state(torch.tensor([ids(decision)]));tok=torch.tensor([[BOS]]);out=[]
        for _ in range(48):
            x,h=self.model.base.decoder(self.model.base.embedding(tok),h);tok=self.model.base.output(x).argmax(-1);t=int(tok[0,0])
            if t==EOS:
                try:return bytes(out).decode('utf8') or None
                except UnicodeError:return None
            if not 0<=t<256:return None
            out.append(t)
        return None
