#!/usr/bin/env python3
"""Run a converted real Mobile-O component in MNN against saved PyTorch tensors."""
import argparse,json
from pathlib import Path
def main():
    p=argparse.ArgumentParser()
    p.add_argument("graph",type=Path,help="Converted .mnn model")
    p.add_argument("fixture",type=Path,help="fixture.npz from export_mobileo.py")
    a=p.parse_args()
    import MNN,numpy as np
    interp=MNN.Interpreter(str(a.graph))
    session=interp.createSession({"backend":"CPU","numThread":4})
    fixture=np.load(a.fixture,allow_pickle=False)
    inputs={k:fixture[k].astype(np.float32) for k in fixture.files if k!="out"}
    tensors={}
    for name,value in inputs.items():
        t=interp.getSessionInput(session,name)
        if t is None: raise RuntimeError(f"Missing input {name}")
        interp.resizeTensor(t,tuple(value.shape));tensors[name]=t
    interp.resizeSession(session)
    for name,value in inputs.items():
        t=interp.getSessionInput(session,name)
        host=MNN.Tensor(tuple(value.shape),MNN.Halide_Type_Float,value,MNN.Tensor_DimensionType_Caffe)
        t.copyFrom(host)
    interp.runSession(session)
    out=interp.getSessionOutput(session,"out")
    host=MNN.Tensor(out.getShape(),MNN.Halide_Type_Float,MNN.Tensor_DimensionType_Caffe)
    out.copyToHostTensor(host)
    actual=np.array(host.getData(),dtype=np.float32).reshape(out.getShape())
    expected=fixture["out"]
    if actual.shape!=expected.shape: raise RuntimeError(f"Shape mismatch {actual.shape} != {expected.shape}")
    np.testing.assert_allclose(actual,expected,rtol=2e-3,atol=2e-3)
    print(json.dumps({"pass":True,"max_abs_error":float(np.max(np.abs(actual-expected))),"shape":list(actual.shape)}))
if __name__=="__main__":main()
