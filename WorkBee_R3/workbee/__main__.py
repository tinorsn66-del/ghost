import argparse
import contextlib
import fcntl
import json
import os
import shutil
import signal
import sys
import uuid
from pathlib import Path
from .storage import Project, atomic_json, load, identifier, check_tree, safe, put, MAX_FILE
from .engine import Engine, validate_config
from .providers import PROVIDERS
from .runner import PodmanRunner

DEFAULT_CONFIG = Path(__file__).resolve().parents[1]/"config.example.json"


def init(base):
    os.umask(0o077)
    base.mkdir(parents=True,exist_ok=True,mode=0o700)
    (base/"jobs").mkdir(exist_ok=True)
    config=base/"config.json"
    if not config.exists():
        atomic_json(config,load(DEFAULT_CONFIG))
    return config


@contextlib.contextmanager
def locked(base):
    with (base/"workbee.lock").open("a") as f:
        try:
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("WorkBee on jo käynnissä; käytä status tai stop") from None
        yield


def live_check(cfg):
    for name,p in cfg["providers"].items():
        if p["enabled"] and (not p["model"] or not os.environ.get(PROVIDERS[name][1])):
            raise ValueError(f"{name}: aseta mallinimi config.jsonissa ja {PROVIDERS[name][1]} ympäristöön")


def show(value):
    print(json.dumps(value,ensure_ascii=True,indent=2))


def start(base,cfg,project,goal,live,confirm,rounds=None,max_calls=None):
    if live and not confirm:
        raise ValueError("Tarvitaan --confirm-share: projektikonteksti, ehdotukset ja tulokset lähetetään valituille palveluille")
    if len(goal)>12000 or not goal.strip():
        raise ValueError("Tavoitteen pituus 1–12000 merkkiä")
    cfg = dict(cfg)
    if rounds is not None:
        cfg["rounds"]=rounds
    if max_calls is not None:
        cfg["max_calls"]=max_calls
    validate_config(cfg)
    if live:
        live_check(cfg)
    if (base/"STOP").exists():
        raise RuntimeError("STOP aktiivinen; käytä clear-stop")
    p=Project(base,project)
    job=base/"jobs"/(uuid.uuid4().hex+".json")
    atomic_json(job,{"id":job.stem,"project":project,"goal":goal,"live":live,
                     "round":0,"rounds":cfg["rounds"],"calls":0,"max_calls":cfg["max_calls"],
                     "config":cfg,"status":"new","messages":[],"history":[]})
    print("Työ:",job.stem,flush=True)
    state=Engine(base,p,cfg,job,live).run()
    show({k:state.get(k) for k in ("id","status","round","rounds","calls","max_calls","error","feedback")})
    return 0 if state["status"]=="done" else 2


def main():
    parser=argparse.ArgumentParser(description="WorkBee R3 — paikallinen tutkimusteknikko")
    parser.add_argument("--home",type=Path,default=Path.home()/".local/share/workbee-r2")
    sub=parser.add_subparsers(dest="cmd",required=True)
    sub.add_parser("init")
    sub.add_parser("doctor")
    p=sub.add_parser("acceptance");p.add_argument("--container",action="store_true")
    sub.add_parser("demo")
    sub.add_parser("status")
    sub.add_parser("stop")
    sub.add_parser("clear-stop")
    sub.add_parser("menu")
    p=sub.add_parser("browser");p.add_argument("--port",type=int,default=8765);p.add_argument("--demo",action="store_true");p.add_argument("--no-open",action="store_true")
    p=sub.add_parser("import");p.add_argument("project");p.add_argument("source",type=Path)
    p=sub.add_parser("versions");p.add_argument("project")
    p=sub.add_parser("restore");p.add_argument("project");p.add_argument("revision")
    p=sub.add_parser("export");p.add_argument("project");p.add_argument("destination",type=Path)
    p=sub.add_parser("run");p.add_argument("project");p.add_argument("goal");p.add_argument("--live",action="store_true",required=True);p.add_argument("--confirm-share",action="store_true");p.add_argument("--rounds",type=int);p.add_argument("--max-calls",type=int)
    p=sub.add_parser("resume");p.add_argument("job");p.add_argument("--confirm-share",action="store_true");p.add_argument("--max-calls",type=int)
    p=sub.add_parser("report");p.add_argument("job")
    a=parser.parse_args()
    base=a.home.expanduser().resolve()
    config=init(base)
    if a.cmd=="stop":
        (base/"STOP").touch()
        print("STOP asetettu. Aktiivinen testi keskeytetään; API-kutsu voi päättyä vasta aikakatkaisuun.")
        return 0
    if a.cmd=="status":
        show({"home":str(base),"stop":(base/"STOP").exists(),"jobs":[{k:s.get(k) for k in ("id","project","status","round","rounds","calls","max_calls","error")} for f in sorted((base/"jobs").glob("*.json")) for s in [load(f)]]})
        return 0
    if a.cmd=="report":
        show(load(base/"jobs"/(identifier(a.job)+".json")));return 0
    if a.cmd=="menu":
        while True:
            print("\nWorkBee R3 | 1 Demo | 2 Tila | 3 Oikea työ | 4 STOP | 5 Poistu")
            choice=input("> ").strip()
            if choice=="5":return 0
            args=[sys.executable,"-m","workbee","--home",str(base)]
            import subprocess
            if choice in ("1","2","4"):
                subprocess.run(args+[{"1":"demo","2":"status","4":"stop"}[choice]])
            elif choice=="3":
                project=input("Projektin nimi: ");goal=input("Tehtävä: ")
                if input("Salli projektiaineiston lähetys API-palveluihin ja mahdollinen laskutus (KYLLÄ): ")=="KYLLÄ":
                    subprocess.run(args+["run",project,goal,"--live","--confirm-share"])
        return 0
    with locked(base):
        if a.cmd=="init":
            print(config);return 0
        if a.cmd=="clear-stop":
            (base/"STOP").unlink(missing_ok=True);return 0
        cfg=validate_config(load(config))
        if a.cmd=="browser":
            from .browser import serve
            serve(base,cfg,a.port,a.demo,not a.no_open);return 0
        if a.cmd=="acceptance":
            import subprocess
            package=Path(__file__).resolve().parents[1]
            test=subprocess.run([sys.executable,"-m","unittest","discover","-s",str(package/"tests"),"-v"],cwd=package)
            if test.returncode:return test.returncode
            result=start(base,load(DEFAULT_CONFIG),"demo-"+uuid.uuid4().hex[:8],"Varmista 2+3=5 ja tiedostotoiminnot",False,False,1,5)
            if result:return result
            if a.container:
                p=Project(base,"sandbox-check-"+uuid.uuid4().hex[:8])
                stage=p.stage()
                try:
                    put(stage,"smoke.py",b"from pathlib import Path\nassert not Path('/work/host-secret').exists()\ntry:\n Path('/work/should-not-write').write_text('x')\nexcept OSError:\n pass\nelse:\n raise AssertionError('workspace writable')\nprint('PODMAN_OK')\n")
                    result=PodmanRunner(cfg,lambda:(base/"STOP").exists()).run(stage,["python3","smoke.py"])
                    show(result)
                    if result["exit_code"] or result["reason"] or "PODMAN_OK" not in result["output"]:return 2
                finally:shutil.rmtree(stage)
            print("Hyväksyntätesti valmis. API-kutsuja 0.")
            return 0
        if a.cmd=="doctor":
            show({"python":sys.version.split()[0],"podman":shutil.which("podman"),
                  "keys_present":{n:bool(os.environ.get(e)) for n,(_,e,_) in PROVIDERS.items()},
                  "models":{n:p["model"] for n,p in cfg["providers"].items()},
                  "config":str(config)})
            try:
                PodmanRunner(cfg,lambda:False)
                print("Rootless Podman ja konttikuva löytyvät.")
            except Exception as e:
                print("Oikean testiajon esitarkastus: "+str(e))
            return 0
        if a.cmd=="import":
            p=Project(base,a.project)
            src=a.source.expanduser().absolute()
            if src.is_symlink() or not src.exists():
                raise ValueError("Lähde puuttuu tai on linkki")
            if src.resolve().is_relative_to(base) or base.is_relative_to(src.resolve()):
                raise ValueError("Älä tuo WorkBeen datahakemistoa")
            stage=p.stage(empty=True)
            try:
                if src.is_dir():
                    check_tree(src)
                    shutil.copytree(src,stage,dirs_exist_ok=True)
                elif src.is_file():
                    with src.open("rb") as f:put(stage,src.name,f.read(MAX_FILE+1))
                else: raise ValueError("Lähde ei ole tavallinen tiedosto tai kansio")
                print("Tuotu kopio, versio:",p.commit(stage,"Import"))
            finally:
                if stage.exists():shutil.rmtree(stage)
            return 0
        if a.cmd=="versions":
            p=Project(base,a.project);show({"current":p.current().name,"versions":sorted(f.name for f in p.revisions.iterdir())});return 0
        if a.cmd=="restore":
            Project(base,a.project).restore(a.revision);print("Palautettu");return 0
        if a.cmd=="export":
            p=Project(base,a.project);dst=a.destination.expanduser().resolve()
            if dst.exists() or dst.is_relative_to(base):
                raise ValueError("Vie uuteen, WorkBeen ulkopuoliseen kansioon")
            check_tree(p.current());shutil.copytree(p.current(),dst);print(dst);return 0
        if a.cmd=="demo":
            # Never touch a user project; fresh unique demo.
            demo_cfg=load(DEFAULT_CONFIG)
            return start(base,demo_cfg,"demo-"+uuid.uuid4().hex[:8],"Varmista 2+3=5 ja tiedostotoiminnot",False,False,1,5)
        if a.cmd=="run":
            return start(base,cfg,a.project,a.goal,True,a.confirm_share,a.rounds,a.max_calls)
        if a.cmd=="resume":
            job=base/"jobs"/(identifier(a.job)+".json");s=load(job)
            if s["status"]=="done":raise ValueError("Työ on valmis")
            if s["live"] and not a.confirm_share:raise ValueError("Tarvitaan --confirm-share")
            cfg=s["config"]
            if a.max_calls is not None:
                if not s["calls"]<=a.max_calls<=100:raise ValueError("Virheellinen uusi budjetti")
                s["max_calls"]=a.max_calls;cfg["max_calls"]=a.max_calls
                atomic_json(job,s)
            if s["live"]:live_check(cfg)
            if (base/"STOP").exists():raise RuntimeError("STOP aktiivinen")
            state=Engine(base,Project(base,s["project"]),cfg,job,s["live"]).run()
            show({k:state.get(k) for k in ("id","status","round","calls","error","feedback")})
            return 0 if state["status"]=="done" else 2

if __name__=="__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("Keskeytetty. Tarkista työtila ennen jatkamista.",file=sys.stderr);sys.exit(130)
    except Exception as e:
        print("WorkBee:",str(e)[:1000],file=sys.stderr);sys.exit(2)
