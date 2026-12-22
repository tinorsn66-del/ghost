#!/usr/bin/env python3
"""Run the original Mobile-O image demos with a local checkpoint."""
import argparse, json, os, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("task",choices=["understand","generate","edit"])
    p.add_argument("prompt")
    p.add_argument("--image",type=Path)
    p.add_argument("--model",type=Path,default=ROOT/"checkpoints/final_merged_model_23620")
    p.add_argument("--offline",action="store_true")
    a=p.parse_args()
    up=ROOT/"upstream/Mobile-O"
    filename={"understand":"infer_image_understanding.py","generate":"infer_image_generation.py","edit":"infer_image_editing.py"}[a.task]
    if not (up/filename).is_file() or not (a.model/"config.json").is_file(): p.error("Get official source and model first.")
    if a.task!="generate" and (not a.image or not a.image.is_file()): p.error("--image required")
    # Official scripts hardcode cuda; ROCm exposes cuda in PyTorch only if compatible.
    import torch
    if not torch.cuda.is_available(): raise SystemExit("Upstream scripts require a CUDA-compatible torch device. R2 does not patch drivers.")
    run=ROOT/"results"/f"mobileo_{a.task}_{time.time_ns()}";run.mkdir(parents=True)
    env=os.environ.copy()
    if a.offline: env.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1")
    cmd=[sys.executable,str(up/filename),"--model_path",str(a.model.resolve()),"--prompt",a.prompt]
    if a.task!="generate":cmd += ["--image_path",str(a.image.resolve())]
    start=time.monotonic()
    with (run/"console.txt").open("w") as log:
        proc=subprocess.Popen(cmd,cwd=run,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors="replace")
        for line in proc.stdout: print(line,end="",flush=True);log.write(line)
        rc=proc.wait()
    images=[str(f.relative_to(run)) for f in run.rglob("*.png")]
    result={"task":a.task,"exit_code":rc,"seconds":time.monotonic()-start,"images":images,"checkpoint":str(a.model.resolve())}
    (run/"run.json").write_text(json.dumps(result,indent=2))
    print(run)
    if a.task!="understand" and not images and rc==0: raise SystemExit("No output image found")
    raise SystemExit(rc)
if __name__=="__main__":main()
