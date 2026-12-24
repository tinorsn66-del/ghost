"""Run the frozen contract against trusted baseline and explicit single-rule mutations; offline."""
import json,shutil,pathlib,subprocess,sys,os,time,hashlib
ROOT=pathlib.Path(__file__).parent.resolve()
baseline=(ROOT/"epistemic.py").read_text()
contract=ROOT/"regression_contract.py"
spec=json.loads((ROOT/"REGRESSION_BASELINE.json").read_text())
need=lambda condition,msg: None if condition else (_ for _ in ()).throw(RuntimeError(msg))
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
need(sha(ROOT/"epistemic.py")==spec["trusted_baseline_source_sha256"],"baseline source changed")
need(sha(contract)==spec["contract_sha256"],"contract changed")
# Deliberate mutations on trusted local copies only. Never accept arbitrary model text/code.
MUTATIONS={
 "one_support_enough":("elif ps>=2:", "elif ps>=1:"),
 "one_refutation_enough":("elif ns>=2:", "elif ns>=1:"),
 "count_reviews_ignore_lineage":("return sum(add(f,set()) for f in sorted(edges))","return len(reviews)"),
 "ignore_contrary_evidence":("if ps and ns:","if False:"),
 "ignore_invalidations":("return not rows","return True"),
 "stop_unlocked":("STOP = 1","STOP = 0"),
 "stall_threshold_changed":("STALL_ROUNDS = 2","STALL_ROUNDS = 1"),
 "round_limit_changed":("MAX_ROUNDS = 8","MAX_ROUNDS = 9"),
}
root=ROOT/"regression_trials";root.mkdir(exist_ok=False)
rows=[]
for name,mutation in [("baseline",None),*MUTATIONS.items()]:
    d=root/name;d.mkdir()
    content=baseline
    if mutation:
        old,new=mutation;need(content.count(old)==1,"mutation not uniquely anchored")
        content=content.replace(old,new,1)
    (d/"epistemic.py").write_text(content)
    shutil.copyfile(contract,d/"regression_contract.py")
    t=time.monotonic()
    p=subprocess.run([sys.executable,"-B","regression_contract.py"],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                     env={"PATH":"/usr/bin:/bin","LANG":"C.UTF-8","PYTHONHASHSEED":"0"},timeout=120)
    out=p.stdout.decode("utf-8","replace");(d/"TEST_RESULTS.txt").write_text(out)
    expected=0 if name=="baseline" else 1
    # Distinguish an intended failed invariant from crash/error.
    passed=(p.returncode==expected and "Ran 13 tests" in out and
            ("OK" in out if expected==0 else "FAILED (failures=" in out or "FAILED (errors=" in out))
    need(passed,f"regression trial invalid {name}; see log")
    # At least one actual assertion failure (not syntax/import error).
    # Stopping too early can additionally cause a ValueError; dedicated tests assert constants.
    if mutation:need("FAIL:" in out,f"no assertion detected {name}")
    rows.append({"name":name,"mutation":mutation,"returncode":p.returncode,"detected":passed,
                 "assertion_failures":out.count("\nFAIL:"),"errors":out.count("\nERROR:"),
                 "wall_s":time.monotonic()-t,"source_sha256":sha(d/"epistemic.py")})
(ROOT/"REGRESSION_RESULTS.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
print("baseline passes; detected all explicit rule mutations",sum(r["detected"] for r in rows[1:]),"/",len(rows)-1)

