#!/usr/bin/env python3
"""Experimental real-weight ONNX export from Mobile-O's official iOS inference class.
One component per process to limit memory. No individual prompt encoder substitution.
"""
import argparse, json, os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("component",choices=["connector","dit","vae","vision"])
    p.add_argument("--model",type=Path,default=ROOT/"checkpoints/final_merged_model_23620")
    p.add_argument("--seq",type=int,default=77)
    a=p.parse_args()
    if not 77<=a.seq<=512: p.error("seq must be 77..512")
    if not (a.model/"config.json").is_file(): p.error("Local checkpoint missing")
    app=ROOT/"upstream/Mobile-O/Mobile-O-App"
    if not (app/"mobileo").is_dir(): p.error("Official export source missing")
    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1")
    sys.path.insert(0,str(app))
    import torch, numpy as np, onnx, onnxruntime as ort
    from mobileo.model import MobileOForInferenceLM
    torch.manual_seed(42)
    model=MobileOForInferenceLM.from_pretrained(str(a.model.resolve()),dtype=torch.float16,local_files_only=True).eval()
    class Connector(torch.nn.Module):
        def __init__(self,m):
            super().__init__();self.m=m
        def forward(self,x):
            return self.m(list(torch.unbind(x,dim=1)))
    class Dit(torch.nn.Module):
        def __init__(self,m):
            super().__init__();self.m=m
        def forward(self,z,t,h,mask):
            return self.m(hidden_states=z,timestep=t.float(),encoder_hidden_states=h,encoder_attention_mask=mask).sample
    class Vae(torch.nn.Module):
        def __init__(self,m):
            super().__init__();self.m=m
        def forward(self,z):
            return self.m.decode(z,return_dict=False)[0]
    if a.component=="connector":
        c=model.model.diffusion_connector
        block=Connector(c)
        inputs=(torch.randn(1,c.num_layers,a.seq,c.input_dim),)
        names=["hidden"]
    elif a.component=="dit":
        block=Dit(model.model.dit)
        inputs=(torch.randn(1,32,16,16),torch.tensor([500.]),torch.randn(1,a.seq,2304),torch.ones(1,a.seq))
        names=["latent","timestep","conditioning","mask"]
    elif a.component=="vae":
        v=model.model.vae
        block=Vae(v)
        inputs=(torch.randn(1,v.config.latent_channels,16,16),)
        names=["latent"]
    else:
        block=model.get_model().get_vision_tower()
        if not block.is_loaded: block.load_model()
        inputs=(torch.rand(1,3,1024,1024),)
        names=["image"]
    block=block.float().cpu().eval()
    del model
    out=ROOT/"build"/f"{a.component}_{a.seq}";out.mkdir(parents=True,exist_ok=True)
    path=out/"graph.onnx"
    with torch.inference_mode():
        expected=block(*inputs)
        if not torch.is_tensor(expected): raise RuntimeError("Unexpected upstream output type")
        expected=expected.detach().cpu().numpy()
        torch.onnx.export(block,inputs,str(path),input_names=names,output_names=["out"],opset_version=17,dynamo=False)
    onnx.checker.check_model(str(path))
    data={name:x.numpy() for name,x in zip(names,inputs)}
    session=ort.InferenceSession(str(path),providers=["CPUExecutionProvider"])
    input_names=[x.name for x in session.get_inputs()]
    data={k:v for k,v in data.items() if k in input_names}
    actual=session.run(["out"],data)[0]
    np.testing.assert_allclose(actual,expected,rtol=2e-3,atol=2e-3)
    np.savez(out/"fixture.npz",**data,out=expected)
    metrics={"component":a.component,"max_abs_error":float(np.max(np.abs(actual-expected))),"inputs":{k:list(v.shape) for k,v in data.items()},"out_shape":list(expected.shape)}
    (out/"parity.json").write_text(json.dumps(metrics,indent=2))
    print(json.dumps(metrics,indent=2))
if __name__=="__main__":main()
