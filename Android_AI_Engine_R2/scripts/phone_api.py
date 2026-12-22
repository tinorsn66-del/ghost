#!/usr/bin/env python3
"""Call the official MNN Chat API via a temporary USB-only ADB forward.
No model download, no automatic device changes, no fake output."""
import argparse, contextlib, json, os, subprocess, time, urllib.error, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def adb(*args):
    return subprocess.check_output(["adb",*args],text=True).strip()
@contextlib.contextmanager
def forward(port):
    adb("get-state")
    host_port=adb("forward","tcp:0",f"tcp:{port}")
    if not host_port.isdigit(): raise RuntimeError("ADB did not return a local port")
    try: yield f"http://127.0.0.1:{host_port}"
    finally: subprocess.run(["adb","forward","--remove",f"tcp:{host_port}"],check=False)
def request(base,path,token,body=None,timeout=180):
    data=None if body is None else json.dumps(body).encode()
    req=urllib.request.Request(base+path,data=data,headers={"Content-Type":"application/json","Authorization":"Bearer "+token})
    # Disable system HTTP proxies for local requests.
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req,timeout=timeout) as response:
        return json.load(response)
def complete(base,token,model,prompt,timeout=180):
    body={"model":model,"messages":[{"role":"user","content":prompt}],"stream":False,"max_tokens":96}
    start=time.monotonic()
    r=request(base,"/v1/chat/completions",token,body,timeout)
    if r.get("error"): raise RuntimeError(str(r["error"]))
    msg=r["choices"][0]["message"]["content"]
    if not isinstance(msg,str) or not msg.strip(): raise RuntimeError("Empty or unsupported completion")
    return {"requested_model":model,"reported_model":r.get("model"),"seconds":round(time.monotonic()-start,3),"text":msg,"usage":r.get("usage")}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--port",type=int,default=8080)
    p.add_argument("--model",help="Exact installed API model ID (no default)")
    p.add_argument("--prompt",default="Selitä yhdellä lauseella, miksi taivas näyttää siniseltä.")
    p.add_argument("--list",action="store_true")
    p.add_argument("--timeout",type=int,default=180)
    a=p.parse_args()
    if not 1<=a.port<=65535 or a.timeout<=0: p.error("invalid port or timeout")
    if not a.list and not a.model: p.error("Specify --list or --model")
    token=os.environ.get("MNN_API_TOKEN","")
    if not token: p.error("Set MNN_API_TOKEN to the token displayed in MNN Chat.")
    try:
        with forward(a.port) as base:
            if a.list: results=request(base,"/v1/models",token,timeout=a.timeout)
            else: results=complete(base,token,a.model,a.prompt,a.timeout)
    except (OSError,ValueError,KeyError,RuntimeError,subprocess.CalledProcessError) as e:
        raise SystemExit(f"API failure: {e}. Check API mode, model ID and token.")
    print(json.dumps(results,ensure_ascii=False,indent=2))
    if not a.list:
        (ROOT/"results").mkdir(exist_ok=True)
        path=ROOT/"results"/f"api_{time.time_ns()}.json"
        path.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
        print("Saved",path)
if __name__=="__main__": main()
