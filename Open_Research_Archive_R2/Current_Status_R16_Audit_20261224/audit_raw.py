"""Read-only aggregation from historical logged CSVs; no kernel execution or source writes."""
from pathlib import Path
import csv, json, hashlib, collections, statistics
LAB=Path.home()/"Ghost_Micro_Lab"
BASE=LAB/"BioNeuron"
R16=BASE/"BN09_R16_Causal_Synaptic_Learning"
R15=BASE/"BN09_R15_Adaptive_Cell"
R6=LAB/"Neural_Repair_R6"
sources=set()
def rd(p):
    p=Path(p);sources.add(p)
    with p.open(newline="") as f:return list(csv.DictReader(f))
def read(p):
    p=Path(p);sources.add(p);return p.read_text()
def j(p):return json.loads(read(p))
def glob(root,pat):return sorted(root.glob(pat))
def rows(root,pat):return [r for p in glob(root,pat) for r in rd(p)]
def agg(a):
    s=[x for x in a if x["kind"]!="impossible_block"];im=[x for x in a if x["kind"]=="impossible_block"];n=[x for x in s if x["kind"]!="trivial_block"]
    fams={k:[sum(int(x["success"])for x in s if x["kind"]==k),sum(x["kind"]==k for x in s)] for k in sorted({x["kind"] for x in s})}
    return {"success":sum(int(x["success"])for x in s),"solvable":len(s),"nontrivial":sum(int(x["success"])for x in n),"nontrivial_n":len(n),"impossible_stop":sum(int(x["stop"])for x in im),"impossible_n":len(im),"solvable_stop":sum(int(x["stop"])for x in s),"families":fams}
locked=[r for r in rd(BASE/"BN09_R14/reference_results/tasks.csv") if r["arm"]=="continuous_locked" and r["cycle"]=="2"]
seeds=sorted({x["seed"]for x in locked})
base=agg(locked)
old_per_seed={s:agg([x for x in locked if x["seed"]==s])["success"] for s in seeds}
assert base["success"]==46 and base["solvable"]==132
def gate(a):
    r=agg([x for x in a if x["cycle"]=="2"])
    assert r["solvable"]==132 and r["impossible_n"]==12 and r["nontrivial_n"]==60
    assert len(a)==432
    diffs=[100*(agg([x for x in a if x["cycle"]=="2" and x["seed"]==s])["success"]-old_per_seed[s])/22 for s in seeds]
    r["seed_delta_pp"]=diffs;r["delta_pp"]=100*(r["success"]-base["success"])/132
    r["gates"]={"overall":r["delta_pp"]>=15,"families":all(2*v[0]>=v[1] for v in r["families"].values()),"impossible_stop":100*r["impossible_stop"]/12>=60,
    "stop_gap":100*r["impossible_stop"]/12-100*r["solvable_stop"]/132>=15,"seed_robustness":sum(x>=10 for x in diffs)>=4}
    r["P4_pass"]=all(r["gates"].values());return r
core=rows(R16,"logs/core-*/c0-*/tasks.csv"); assert len(core)==2592
live=rows(R16,"branches/live_budget/logs/live-*/r*-s*/tasks.csv");assert len(live)==1728
t=rows(R16,"branches/timing/logs/timing-20261222-230919-931016/mode-*-seed-*/tasks.csv");assert len(t)==1296
i=rows(R16,"branches/inhibition/logs/inh-20261222-230912-930807/rule-*-seed-*/tasks.csv");assert len(i)==1296
r16={}
for tag,m,f in (("C1","1","1"),("C1R","2","1"),("C-Z","3","1"),("C1-no-feedback","1","0"),("C-Z-no-feedback","3","0"),("C0","4","1")):
    r16[tag]=gate([x for x in core if x["rule"]==m and x["feedback"]==f])
r16["C1R-S"]=gate([x for x in live if x["rule"]=="5"])
for tag,m in (("C-Time","1"),("C-TimeCtrl","2")):r16[tag]=gate([x for x in t if x["mode"]==m])
for tag,m in (("C-I","7"),("C-I-P","8")):r16[tag]=gate([x for x in i if x["rule"]==m])
report=j(R16/"logs/evaluation-R16.json")
for tag,key in (("C1","core/1/1"),("C1R","core/2/1"),("C-Z","core/3/1"),("C1-no-feedback","core/1/0"),("C-Z-no-feedback","core/3/0"),("C0","core/4/1"),("C1R-S","C1R-strata")):
    assert r16[tag]["success"]==report[key]["success"] and r16[tag]["nontrivial"]==report[key]["nontrivial"] and r16[tag]["gates"]==report[key]["P4_gates"]
for tag,key,m in (("C-Time","timing","1"),("C-TimeCtrl","timing","2"),("C-I","inhibition","7"),("C-I-P","inhibition","8")):
    assert r16[tag]["success"]==report[key][m]["success"]
assert not any(x["P4_pass"] for x in r16.values())
# Series continuity by original identifiers (cycle, task, starting/ending digest and tick).
parity={}
for tag,rs in (("core",core),("live",live),("timing",t),("inhibition_successful_run",i)):
    group=collections.defaultdict(list)
    for x in rs:group[(x["seed"],x.get("rule",x.get("mode")),x.get("feedback"))].append(x)
    checks=0;bad=0
    for g in group.values():
        u=sorted(g,key=lambda x:(int(x["cycle"]),int(x["index"])))
        assert len(u)==72
        for a,b in zip(u,u[1:]):
            checks+=1;bad+=(a["end_digest"]!=b["start_digest"] or a["end_tick"]!=b["start_tick"])
    parity[tag]={"groups":len(group),"boundary_pairs":checks,"mismatch":bad}
# Actual movement—not end-point distance.
bud={}
for m in ("1","2","3","5"):
    bud[m]={k:sum(float(x[k])for x in live if x["rule"]==m)for k in ("exc_plus","exc_minus","inh_plus","inh_minus")}
    bud[m]["total"]=sum(bud[m].values())
    bud[m]["rel_to_C1"]=(bud[m]["total"]/bud["1"]["total"]-1)
fixed=rows(R16,"branches/budget/logs/replay-*/seed-*/summary.csv")
assert len(fixed)==24
fixed_summary={"ticks":sum(int(x["ticks"])for x in fixed)//4,"slot_ticks":sum(int(x["exact_slots"])for x in fixed)//4,"max_relative_budget_error":max(float(x["relative_error"])for x in fixed)}
assert fixed_summary["ticks"]==24444
# C-Z recruitment and ablation from actual files (not inferred from weight counts)
routes={}
for fb in (0,1):
    r=rows(R16,f"branches/new_routes/logs/probe-*/f{fb}-s*/route_counts.csv");p=rows(R16,f"branches/new_routes/logs/probe-*/f{fb}-s*/task_probe.csv")
    assert len(r)==6 and len(p)==576
    routes[str(fb)]={k:sum(int(x[k])for x in r)for k in ("initial_zero","new_nonzero","abs_ge_001","abs_ge_01")}
    routes[str(fb)]["total_abs"]=sum(float(x["total_abs"])for x in r)
    routes[str(fb)]["sham_transmitted_new"]=sum(int(x["transmitted_new"])for x in p if x["mask"]=="0")
    routes[str(fb)]["probe_rows"]=len(p)
    routes[str(fb)]["nonsham_outcome_changes"]=sum(x["mask"]!="0" and x["control_outcome"]!=x["outcome"] for x in p)
    routes[str(fb)]["nonsham_success_changes"]=sum(x["mask"]!="0" and ((x["control_outcome"]=="1")!=(x["outcome"]=="1")) for x in p)
# Count C1 zero-origin recruitment at end of training, same course, no new model.
zero_train={}
for m,fb in (("1","1"),("2","1"),("3","1"),("1","0"),("3","0")):
    ss=[x for x in core if x["rule"]==m and x["feedback"]==fb and x["cycle"]=="1" and x["index"]=="23"]
    zero_train[m+"/"+fb]=sum(int(x["initial_zero_now_nonzero"])for x in ss)
# Memory 10k summaries from recorded states. stage naming actual.
memory=rows(R16,"branches/memory/logs/memory-*/results/retention.csv")
post=rows(R16,"branches/memory/logs/postprime-*/results/retention.csv")
def mem(x):
    out={}
    for arm in sorted({r["arm"]for r in x}):
        rr=[r for r in x if r["arm"]==arm and r["stage"]=="delay10000"]
        if not rr:continue
        out[arm]={"n":len(rr),"stage_spikes":sum(int(r["stage_spikes"])for r in rr),"mean_weight_l1":statistics.mean(float(r["weight_L1_start"])for r in rr),"mean_zero_recruits":statistics.mean(int(r["zero_recruits"])for r in rr)}
    return out
# group raw, one confirmed seed-0 + five confirmed seeds; ignore incomplete alternative run
g=rows(R16,"branches/group/logs/Group-20261222-230833-929403/seed-0/closed.csv")+rows(R16,"branches/group/logs/Group-20261222-230933-931422/seed-*/closed.csv")
assert len(g)==1386,len(g)
group={"closed_rows":len(g),"sham_success":sum(int(x["success"])for x in g if x["label"]=="sham"),"sham_n":sum(x["label"]=="sham" for x in g),"success_changes":sum(((x["control_outcome"]=="1")!=(x["outcome"]=="1"))for x in g)}
# R6 historic autonomous paired comparison, 100k actual update/release and task success.
r6a={}
for b in (0,1):
    tasks=[];dyn={}
    for typ in ("frozen","learned"):
        d=[r for r in rows(R6,f"branches/autonomous/logs/historical-b{b}-s*/{typ}-dynamics.csv") if r["tick"]=="100000"]
        assert len(d)==6
        dyn[typ]={k:sum(float(x[k])for x in d)for k in ("actual_l1","release_accepted","sustained","saturated")}
    tasks=rows(R6,f"branches/autonomous/logs/historical-b{b}-s*/tasks.csv")
    a={typ+"_"+co:agg([r for r in tasks if r["cohort"]==typ+"_"+co and r["delay"]=="100000"])for typ in ("frozen","learned")for co in ("original","novel")}
    r6a[str(b)]={"dynamics":dyn,"assess":a}
# R6 exact equal elapsed time: independently aggregate per-seed budget and assessment CSV.
r6b={}
for load in ("1","1.25"):
    scores=collections.defaultdict(list);err=[];mass=[[0.0]*4 for _ in range(3)];dyn=[]
    for seed in range(6):
        d=R6/"branches/exact_budget/logs"/("smoke" if load=="1" and seed==0 else f"l{load}-s{seed}")
        b=rd(d/"budget.csv");assert len(b)==12
        vals=[[float(b[m*4+c]["total"])for c in range(4)]for m in range(3)]
        for m in range(3):
            for c in range(4):mass[m][c]+=vals[m][c]
        err.extend((max(v)-min(v))/max(v) if max(v)>0 else 0 for v in zip(*vals))
        for r in rd(d/"tasks.csv"):scores[r["mode"]+"-"+r["delay"]+"-"+r["cohort"]].append(r)
        dyn.extend(rd(d/"dynamics.csv"))
    r6b[load]={"max_relative_class_error":max(err),"actual":mass,"scores":{k:agg(v)for k,v in scores.items()},
    "100k_sustained":[sum(int(x["sustained"])for x in dyn if x["mode"]==str(m) and x["delay"]=="100000")for m in range(3)],
    "100k_saturated":[sum(int(x["saturated"])for x in dyn if x["mode"]==str(m) and x["delay"]=="100000")for m in range(3)]}
# Source reports, protocols, selected code and prior manifests; compare targeted R16 files to original manifest.
for p in (R16/"R16_TULOSRAPORTTI_2026-12-22.md",R16/"experiments/PROTOCOL.md",R16/"tests/evaluate_r16.py",
          R16/"src/r16_kernel.c",R16/"src/r16_extra.h",R16/"manifests/r16-final-manifest.sha256",
          R16/"logs/originals-final-verification.txt",R16/"logs/r15-final-verification.txt",
          R16/"branches/group/RESULTS.md",R16/"branches/memory/RESULT.md",R16/"branches/feedback/REPORT.md",
          R16/"branches/feedback/summary.json",R16/"branches/inhibition/logs/inh-20261222-230912-930807/zero_origins_summary.json",
          R15/"R15_TULOSRAPORTTI_2026-12-22.md",
          R6/"branches/autonomous/summary.json",R6/"branches/exact_budget/summary.json"):
    read(p)
for n in range(1,7):read(LAB/f"Neural_Repair_R{n}"/f"Neural_Repair_R{n}_TULOSRAPORTTI_2026-12-23.md")
m=read(R16/"manifests/r16-final.sha256")
manifest={name.removeprefix("./"):h for h,name in (r.split("  ",1)for r in m.splitlines())}
source_results=[]
for p in sorted(sources):
    h=hashlib.sha256(p.read_bytes()).hexdigest();expected=None
    if p.is_relative_to(R16):expected=manifest.get(str(p.relative_to(R16)))
    source_results.append({"path":str(p.relative_to(LAB)),"sha256":h,"historical_R16_manifest":expected,"match":None if expected is None else h==expected})
bad=[x for x in source_results if x["match"] is False]
out={"scope":"historical CSV aggregation only, no simulation or edits","locked":base,"R16_assessment":r16,"continuity":parity,"live_budget":bud,"fixed_replay":fixed_summary,"C_Z_routes":routes,"zero_train":zero_train,"memory_10k":mem(memory),"postprime_10k":mem(post),"group":group,"R6_autonomous":r6a,"R6_exact_budget":r6b,
     "source_count":len(source_results),"R16_manifest_checked":sum(x["match"] is not None for x in source_results),"R16_manifest_mismatch":bad}
print(json.dumps(out,indent=2,ensure_ascii=False))
with open("SOURCE_HASHES.json","x")as f:json.dump(source_results,f,indent=2,ensure_ascii=False)
