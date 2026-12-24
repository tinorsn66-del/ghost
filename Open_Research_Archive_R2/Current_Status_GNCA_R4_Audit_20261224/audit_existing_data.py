"""Read-only local data audit; no neural engine execution."""
from pathlib import Path
import csv,collections,json,hashlib,io,statistics
P=Path.home()/"Ghost_Micro_Lab";O=Path(__file__).parent.resolve()
assert O.parent==P and O.name=="Current_Status_GNCA_R4_Audit_20261224"
seen={}
def read(path):
 p=(P/path if isinstance(path,str) else path).resolve();p.relative_to(P)
 b=p.read_bytes();h=hashlib.sha256(b).hexdigest();k=str(p.relative_to(P))
 assert k not in seen or seen[k]==h,k
 seen[k]=h;return b
def rows(p):return list(csv.DictReader(io.StringIO(read(p).decode())))
def J(p):return json.loads(read(p))
def text(p):return read(p).decode(errors="replace")
def one(glob):
 a=sorted(P.glob(glob));assert len(a)==1,(glob,a);return a[0]
R4="GNCA_R4_Biological_Mechanisms";A="GNCA_R4_1a_Causal_Dynamics_and_Saturation";AU="Full_Neural_Source_Code_Audit_R1";D={}
reports=[f"{R4}/GNCA_R4_TULOSRAPORTTI_2026-12-23.md",f"{A}/GNCA_R4_1a_TULOSRAPORTTI_2026-12-23.md",f"{AU}/Micro_Ghost_Full_Neural_Source_Code_Audit_R1_2026-12-23.md"]+[f"Neural_Repair_R{i}/Neural_Repair_R{i}_TULOSRAPORTTI_2026-12-23.md" for i in range(1,7)]+[f"{i}/{i}_TULOSRAPORTTI_2026-12-23.md" for i in ("NCIS_R1","EN_R1","NCIS_R2","NPM_R1","NSL_R1","NST_R1","NSR_R1","NSA_R1","NCA_R1","NSB_R1")]+["NSP_NSI_R1/NSP_NSI_R1_TULOSRAPORTTI_2026-12-24.md"]
for p in reports:text(p)
manifest_status={}
for project,manifest,report in [(R4,"r4-final.sha256",reports[0]),(A,"r4_1a-final.sha256",reports[1]),("Neural_Repair_R6","r6-files.sha256",reports[8])]:
 lines=text(f"{project}/manifests/{manifest}").splitlines();basename=Path(report).name
 m=[line.split(maxsplit=1)[0] for line in lines if line.endswith("/"+basename)]
 assert m==[seen[report]],report
 manifest_status[report]="matches archived manifest"
D["report_manifest_comparison"]=manifest_status
num=rows(f"{R4}/R4_0/numerics/summary.csv");pairs=collections.defaultdict(dict)
for r in num:pairs[r["batch"],r["case"]][int(r["precision"])]=r
total=0; raw_mismatch=0; periods=[]
for (batch,case),p in pairs.items():
 a=rows(f"{R4}/R4_0/numerics/logs/{batch}/{case}_32/ticks.csv")
 b=rows(f"{R4}/R4_0/numerics/logs/{batch}/{case}_64/ticks.csv")
 assert len(a)==len(b)==int(p[32]["ticks"])
 total+=len(a);raw_mismatch+=sum((x["step"],x["lo"],x["hi"])!=(y["step"],y["lo"],y["hi"]) for x,y in zip(a,b))
 periods.append([case,int(p[32]["ticks"]),int(p[32]["period"]),int(p[64]["period"]),float(p[32]["end_delta"]),float(p[64]["end_delta"])])
assert total==184096 and raw_mismatch==0
D["R4_0"]={"raw_mask_pairs":total,"mismatches":raw_mismatch,"paired_cases":len(pairs),"period_and_END_delta":periods}
run=one(f"{R4}/R4_1/tasks/logs/course-*");case_results={};nrows=0
for m in range(4):
 for l in range(2):
  k=f"{m}-{l}";ev=[];changes=[]
  for s in range(6):
   rr=rows(run/f"m{m}-l{l}-s{s}/tasks.csv")
   assert len(rr)==72 and {x["locked"] for x in rr}=={str(l)} and {x["mode"] for x in rr}=={str(m)}
   change=sum(float(x["weight_l1"]) for x in rr if x["cycle"] in ("0","1"));assert (change==0)==bool(l)
   changes.append(change);nrows+=len(rr);ev += [x for x in rr if x["cycle"]=="2"]
  solv=[x for x in ev if x["kind"]!="impossible_block"];im=[x for x in ev if x["kind"]=="impossible_block"]
  assert len(solv)==132 and len(im)==12
  case_results[k]={"solvable_success":sum(int(x["success"]) for x in solv),"solvable":len(solv),"impossible_STOP":sum(int(x["stop"]) for x in im),"impossible":len(im),"WAIT":sum(int(x["waits"]) for x in ev),"timeouts":sum(int(x["outcome"])==4 for x in ev),"spikes_per_tick":sum(int(x["spikes"]) for x in ev)/sum(int(x["ticks"]) for x in ev),"training_weight_change":changes}
expected={"0-0":25,"0-1":46,"1-0":14,"1-1":52,"2-0":9,"2-1":52,"3-0":25,"3-1":46}
assert nrows==3456 and {k:v["solvable_success"] for k,v in case_results.items()}==expected
D["R4_1"]={"raw_task_rows":nrows,"arms":case_results,"P4_pass":False}
sat={}
for m in range(3):
 full=collections.Counter();neu=collections.Counter();sat_end=[0,0]
 for s in range(6):
  for stage,path in [("full",f"{A}/branches/saturation_mechanism/logs/on1-{m}-0-{s}"),("neutral",f"{A}/branches/saturation_mechanism/neutral/on1-{m}-{s}")]:
   u=rows(path+"/updates.csv");q=full if stage=="full" else neu
   q["slot_tick"]+=sum(int(x["n"]) for x in u);q["clipmax"]+=sum(int(x["clipmax"]) for x in u)
   q["clipmax_positive_gate"]+=sum(int(x["clipmax"]) for x in u if int(x["gate_sign"])>0)
   q["clipmax_decision"]+=sum(int(x["clipmax"]) for x in u if x["stage"]=="0")
   q["attempt"]+=sum(float(x["attempt"]) for x in u);q["applied"]+=sum(float(x["applied"]) for x in u)
   b=[x for x in rows(path+"/saturation.csv") if x["cycle"]=="1" and x["index"]=="23"];assert len(b)==1
   sat_end[stage=="neutral"]+=int(b[0]["max_e"])+int(b[0]["max_i"])
 sat[str(m)]={"full":dict(full),"neutral":dict(neu),"end_sat_full_neutral":sat_end}
assert [sat[str(i)]["full"]["clipmax"] for i in range(3)]==[48957683,93915472,69437403]
assert [sat[str(i)]["neutral"]["clipmax"] for i in range(3)]==[0,0,2960613]
assert [sat[str(i)]["end_sat_full_neutral"] for i in range(3)]==[[12774,0],[13122,0],[11703,2256]]
D["R4_1a_saturation"]=sat
hold=one(f"{A}/branches/saturation_causal/holdout/logs/run-*");res={};edit_rows=0
for m in range(3):
 for l in range(2):
  a=[]
  for arm in [0,1,3]:
   n=0
   for s in range(6):
    p=hold/f"m{m}-s{s}-l{l}-a{arm}";rr=rows(p/"tasks.csv")
    assert len(rr)==24 and {x["locked"] for x in rr}=={str(l)}
    n+=sum(int(x["success"]) for x in rr if x["kind"]!="impossible_block")
    if arm==1:
     for x in rows(p/"edits.csv"):
      edit_rows+=1
      assert x["saturated_donor"]=="1" and float(x["before"])==float(x["initial"] if l else x["learned"]) and float(x["after"])==float(x["learned"] if l else x["initial"])
   a.append(n)
  res[f"{m}-{l}"]=a
assert res["1-0"]==[17,74,17] and res["1-1"]==[72,19,66]
D["R4_1a_heldout"]={"arms_sham_sat_dose":res,"raw_task_rows":108*24,"verified_edit_rows":edit_rows}
ev=one(f"{A}/branches/dominance/evoked/logs/*/rank_summary.csv");rank=rows(ev);sel=rows(ev.parent/"results/selection.csv");scores=rows(ev.parent/"results/scores.csv");dom={}
for l in range(2):
 label="LOCKED" if l else "FULL";dom[label]={}
 for m in range(3):
  r=[x for x in rank if x["learned"]==str(l) and x["mode"]==str(m)]
  z=[x for x in scores if x["learned"]==str(l) and x["mode"]==str(m) and x["arm"]=="0"]
  neg=[x for x in scores if x["learned"]==str(l) and x["mode"]==str(m) and x["arm"]=="7"]
  assert len(r)==6 and len(z)==len(neg)==42
  dom[label][str(m)]={"top5_median":statistics.median(float(x["top5_traffic_share"]) for x in r),"sham_success":sum(int(x["success"]) for x in z),"negative_arm_success":sum(int(x["success"]) for x in neg)}
 dom[label]["neuron31_top5"]=sum(x["id"]=="31" and x["learned"]==str(l) and x["arm"]=="4" for x in sel)
assert dom["FULL"]["neuron31_top5"]==4 and dom["LOCKED"]["neuron31_top5"]==18
D["corrected_dominance_raw"]=dom
g=rows(one(f"{A}/branches/gain_match/logs/gain-*/replay.csv"));gcount=collections.defaultdict(collections.Counter)
for x in g:
 c=gcount[x["mode"]];c["ticks"]+=1
 c["mask_difference"]+=(x["lo"],x["hi"])!=(x["ref_lo"],x["ref_hi"]);c["cell_difference"]+=x["cell_same"]=="0"
assert gcount["0"]["ticks"]==12288 and gcount["0"]["mask_difference"]==0 and all(gcount[str(i)]["mask_difference"]==1028 for i in [1,2,3])
D["R4_1a_gain_replay"]={k:dict(v) for k,v in gcount.items()}
m=rows("EN_R1/causal_network/source_map_all20.csv");channels=sorted({int(x["channel"]) for x in m if int(x["events"])>0 and float(x["mass"])>0})
assert channels==list(range(20))
v=J("EN_R1/validation/validation.json");assert v["complete_pass"]==768 and v["fail_count"]==0
ac={x["name"]:int(x["cases_with_accepted"]) for x in rows("EN_R1/validation/activation-summary.csv") if x["arm"]=="all"}
failure=text("EN_R1/validation/native_concentration/failure.txt");assert "FAILED" in failure and "7.6%" in failure
D["EN_R1"]={"channels_with_actual_source_events":channels,"source_map_rows":len(m),"validation_summary_pass":v["complete_pass"],"all_extra_activation_cases":ac,"native_concentration_failure":failure}
out={}
for b in range(2):
 q=collections.Counter()
 for s in range(6):
  p=f"Neural_Repair_R6/branches/autonomous/logs/historical-b{b}-s{s}"
  for x in rows(p+"/tasks.csv"):
   if x["delay"]=="100000" and x["kind"]!="impossible_block":q[x["cohort"]+"_success"]+=int(x["success"])
  for kind in ["learned","frozen"]:
   d=[x for x in rows(p+f"/{kind}-dynamics.csv") if x["tick"]=="100000"];assert len(d)==1
   for field in ("actual_l1","release_accepted","sustained","saturated"):q[kind+"_"+field]+=float(d[0][field])
 out[str(b)]=dict(q)
assert out["0"]["frozen_novel_success"]==69 and out["0"]["learned_novel_success"]==56 and out["1"]["frozen_novel_success"]==69 and out["1"]["learned_novel_success"]==69
assert all(out[str(b)][k]==3 for b in range(2) for k in ("learned_sustained","frozen_sustained"))
D["R6_historical_autonomy_100k"]=out
diffs=[]
for p in sorted(P.glob("NCIS_R2/branches/da_trace/logs/*/selected-causal-secondary.csv")):
 k={(x["arm"],x["horizon"],x["channel"]):float(x["extra_accepted"]) for x in rows(p)};key=("sham","1000","12")
 if key in k and ("DA_field_omit","1000","12") in k:diffs.append(k["DA_field_omit","1000","12"]-k[key])
assert len(diffs)==18 and all(x>0 for x in diffs),(len(diffs),diffs)
D["NCIS_R2_DA_PRL"]={"anchors":len(diffs),"positive":sum(x>0 for x in diffs),"delta_sum":sum(diffs)}
D["NPM_threshold_summary"]=rows("NPM_R1/independent/threshold-summary.csv")
p8=rows("NSP_NSI_R1/independent/p8_gate_oracle.csv");gate=rows("NSP_NSI_R1/branches/nsl_conditional/P10_GATE_DECISION.csv");primary={f"native-s{i}" for i in range(6)};res={}
for cond in ["cand_PRIMARY_P6_AllABC","cand_SECONDARY_P2_M1_S3_D0_G4","cand_SECONDARY_P5_OrderD","cand_SECONDARY_P3_A_2_S3"]:
 for l in range(2):
  r=[x for x in p8 if x["condition"]==cond and x["learning"]==str(l) and x["seed"] in primary];assert len(r)==6
  passed=sum(int(x["passed"]) for x in r);g=[x for x in gate if x["candidate"]==cond and x["learning"]==str(l)]
  assert len(g)==1 and int(g[0]["passes"])==passed and g[0]["decision"]=="FAIL" and g[0]["required"]=="4"
  res[cond+"-"+str(l)]=passed
D["NSP_P8_P10"]={"primary_pass_counts":res,"required":4,"P10":"not authorized, failed gate"}
for p in [f"{R4}/PROTOCOL.md",f"{A}/PROTOCOL.md",f"{R4}/R4_1/tasks/task_course.c",f"{AU}/branches/crosscheck/REPORT.md",f"{AU}/branches/crosscheck/corrected_results.json","Neural_Repair_R6/branches/autonomous/PROTOCOL.md","EN_R1/audit/RAPORTTI_FI.md","NPM_R1/independent/RAPORTTI_FI.md","NSP_NSI_R1/branches/nsl_conditional/STATUS.md"]:text(p)
# Additional small archived numeric checks (no simulation).
gstage=one(f"{A}/branches/gain_match/logs/stage-*/tasks.csv")
tasks=rows(gstage);tcount=collections.Counter()
for x in tasks:tcount[x["mode"]]+=int(x["success"])
assert dict(tcount)=={"0":28,"1":26,"2":26,"3":26} and len(tasks)==576
traffic=rows(gstage.parent/"traffic.csv");mass=collections.Counter()
for x in traffic:
 if x["group"]=="0" and x["stage"].startswith("alternate_"):mass[(x["stage"],x["mode"])]+=float(x["abs_weighted"])
D["R4_1a_closed_gain"]={"success_counts":dict(tcount),"mass":{"-".join(k):v for k,v in mass.items()}}
tc=f"{A}/branches/terminal_calcium";bench=[]
for s in range(6):
 b=rows(f"{tc}/logs/bench-{s}.csv");n=statistics.median(float(x["ns_per_tick"]) for x in b if x["mode"]=="0");t=statistics.median(float(x["ns_per_tick"]) for x in b if x["mode"]=="1")
 bench.append({"seed":b[0]["seed"],"source_us":n/1000,"terminal_us":t/1000,"overhead_pct":100*(t/n-1)})
D["R4_1a_terminal_bench"]=bench
text(f"{tc}/RESULT.md");text(f"{tc}/logs/original-comparison.PASS")
f=rows(f"{A}/branches/refractory/summary.csv");rr=collections.Counter()
for x in f:
 if x["case"].startswith("m"):rr[(x["case"][1],x["policy"])]+=int(x["success"])
assert [rr[(str(m),"0")] for m in range(3)]==[25,14,9]
assert [rr[(str(m),"1")] for m in range(3)]==[25,14,9]
assert [rr[(str(m),"2")] for m in range(3)]==[19,7,6]
refgroups={x["case"]+"-"+x["policy"]:int(x["period"]) for x in f if x["case"].startswith("group")}
D["R4_1a_refractory"]={"success_counts":{"-".join(k):v for k,v in rr.items()},"group_periods":refgroups}
D["NPM_state_map_summary"]=J("NPM_R1/branches/state_map/summary.json")
text("EN_R1/validation/native_concentration/results.txt");text("NCIS_R2/branches/da_trace/RAPORTTI_FI.md")

for name,h in sorted(seen.items()):assert hashlib.sha256((P/name).read_bytes()).hexdigest()==h,name
D["source_count"]=len(seen);D["source_bytes"]=sum((P/name).stat().st_size for name in seen);D["originals_selected_recheck"]="all matched";D["new_model_calls"]=0;D["neural_engine_runs"]=0
(O/"SOURCE_SHA256SUMS").write_text("".join(f"{h}  {name}\n" for name,h in sorted(seen.items())))
(O/"AUDIT_CHECKS.json").write_text(json.dumps(D,ensure_ascii=False,indent=2)+"\n")
print(json.dumps({k:v for k,v in D.items() if k not in ("R4_0","R4_1","R4_1a_saturation","EN_R1","NPM_threshold_summary")},ensure_ascii=False,indent=2))

