from pathlib import Path
import torch
from school5 import Dialogue,Mega
class SchoolCortex:
    def __init__(self,path,threads=4):
        torch.set_num_threads(threads)
        meta=torch.load(Path(path),map_location='cpu',weights_only=True)
        if meta['format']!=7:raise ValueError('School 05 format 7 required')
        self.model=Dialogue(Mega(meta['width'],meta['layers']))
        self.model.load_state_dict(meta['weights'],strict=True)
        self.epoch=meta['epoch'];self.model.eval();self.model.requires_grad_(False)
        self.parameters=sum(p.numel() for p in self.model.parameters())
    @torch.inference_mode()
    def encode(self,text):
        if not isinstance(text,str) or not text.strip():raise ValueError('empty semantic input')
        return torch.stack([h.argmax(1) for h in self.model.dread([text])],1)[0].tolist()
    @torch.inference_mode()
    def express(self,concepts):
        # The trained decoder gets decoded semantic fields, NOT the original input.
        from semantic_transport import vector
        v=torch.tensor([vector(concepts)],dtype=torch.long)
        return self.model.dgenerate(v)[0]
    @torch.inference_mode()
    def candidate(self,packet):
        concepts=self.encode(packet['text'])
        return concepts,self.express(concepts)
