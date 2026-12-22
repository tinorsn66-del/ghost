#!/usr/bin/env python3
"""Human-reviewed quality gate. Never treats a successful API response as full-model validation."""
import argparse,json
from pathlib import Path
TASKS=("text_fi","text_en","understanding","image_generation")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("file",type=Path)
    a=p.parse_args()
    data=json.loads(a.file.read_text())
    for name,results in data.items():
        print(name)
        missing=[]
        for task in TASKS:
            x=results.get(task,{})
            if x.get("review")!="pass" or not x.get("evidence"):
                missing.append(task)
        if missing: print("NOT ACCEPTED; incomplete review:",", ".join(missing))
        else: print("Quality checks passed (human review); Android memory and timing still required.")
if __name__=="__main__":main()
