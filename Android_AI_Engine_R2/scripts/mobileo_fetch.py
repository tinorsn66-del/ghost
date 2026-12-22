#!/usr/bin/env python3
"""Inspect or download official Mobile-O research checkpoint."""
import argparse, json, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO="Amshaker/Mobile-O-0.5B"
PATTERN="final_merged_model_23620/*"
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--download",action="store_true")
    a=p.parse_args()
    from huggingface_hub import HfApi,snapshot_download
    info=HfApi().model_info(REPO,files_metadata=True)
    files=[f for f in info.siblings if f.rfilename.startswith(PATTERN[:-1])]
    if not files: raise SystemExit("Expected checkpoint directory not found.")
    total=sum(f.size or 0 for f in files)
    data={"repo":REPO,"revision":info.sha,"bytes":total,"license_metadata":getattr(info.card_data,"license",None),"files":[{"name":f.rfilename,"bytes":f.size} for f in files]}
    (ROOT/"results").mkdir(exist_ok=True)
    (ROOT/"results"/"mobileo_manifest.json").write_text(json.dumps(data,indent=2))
    print(f"{REPO}: {total/1e9:.2f} GB, revision {info.sha}")
    if a.download:
        out=ROOT/"checkpoints";out.mkdir(exist_ok=True)
        if shutil.disk_usage(out).free<total:raise SystemExit("Not enough disk space.")
        snapshot_download(REPO,revision=info.sha,local_dir=out,allow_patterns=[PATTERN,"README.md","LICENSE*"])
        print(out/"final_merged_model_23620")
if __name__=="__main__":main()
