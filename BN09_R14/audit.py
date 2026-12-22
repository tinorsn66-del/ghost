"""Optional independent log check. python3 audit.py LOGDIR."""
import csv
import collections
import pathlib
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: python3 audit.py logs/R14-...")
p=pathlib.Path(sys.argv[1])
def read(name):
    with (p/name).open(newline="") as file:
        yield from csv.DictReader(file)
def key(r):
    return r["seed"],r["arm"],int(r["cycle"]),int(r["index"])
tasks={key(r):r for r in read("tasks.csv")}
windows=collections.defaultdict(list)
chem=collections.defaultdict(dict)
for r in read("windows.csv"): windows[key(r)].append(r)
for r in read("chemistry.csv"):
    k=key(r);ch=int(r["channel"])
    assert ch not in chem[k]
    chem[k][ch]=r
assert tasks.keys()==windows.keys()==chem.keys()
chains=collections.defaultdict(list)
for k,r in tasks.items():chains[k[:2]].append(k)
def integer(r,col): return int(r[col])
ntrans=0
for ks in chains.values():
    previous=None
    for i,k in enumerate(sorted(ks,key=lambda k:k[2:])):
        r=tasks[k];ws=windows[k]
        assert k[2:]==(i//24,i%24)
        if previous is not None:
            assert r["start_digest"]==previous["end_digest"]
            assert r["start_tick"]==previous["end_tick"]
            pk=key(previous)
            for ch in range(20):assert chem[k][ch]["start_mean"]==chem[pk][ch]["end_mean"]
            ntrans+=1
        else: assert integer(r,"start_tick")==0
        previous=r
        assert sorted(chem[k])==list(range(20))
        for ch,q in chem[k].items():
            low,high,a,b=[float(q[c]) for c in ("min_mean","max_mean","start_mean","end_mean")]
            assert 0<=low<=a<=high<=1 and low<=b<=high
        assert len(ws)==integer(r,"windows")
        assert [integer(q,"window") for q in ws]==list(range(len(ws)))
        assert integer(r,"end_tick")-integer(r,"start_tick")==integer(r,"ticks")
        assert integer(r,"ticks")==36*len(ws)+16*sum(int(q["event"])!=0 or int(q["contact"])!=0 for q in ws)
        assert integer(r,"active")<=100 and integer(r,"peak")<=100
        assert integer(r,"success")+integer(r,"stop")+integer(r,"failed")+integer(r,"timeout")==1
        kind=r["kind"]
        x,center,y,vx,vy=[integer(r,c) for c in ("initial_x","initial_p","initial_y","initial_vx","initial_vy")]
        tol,step,goal=[integer(r,c) for c in ("tolerance","step","goal")]
        shape=integer(r,"shape");holes=[integer(r,f"hole{j}") for j in range(3)]
        hits=0;finish=False;event=0
        if kind=="trivial_block":assert holes==[shape]*3
        if kind=="impossible_block":assert shape not in holes
        if kind=="block":assert holes.count(shape)==1
        for n,q in enumerate(ws):
            assert not finish
            assert [integer(q,c) for c in ("x_before","p_before","y_before","vx_before","vy_before")]==[x,center,y,vx,vy]
            a=integer(q,"action");event=0;contact=0
            assert a in (-1,0,1,2,3)
            if a==3:finish=True
            elif "block" in kind:
                if a>=0:
                    event=1 if shape==holes[a] else -1
                    if event==1:finish=True
                    else:contact=-1
            elif "balance" in kind:
                if a in (0,2):x=max(0,min(64,x+(-step if a==0 else step)))
                if a==1:
                    finish=True;event=1 if abs(x-center)<=tol else -1
                    if event<0:contact=-1
            else:
                if a in (0,2):center=max(0,min(64,center+(-step if a==0 else step)))
                x+=vx
                if x<0:x=-x;vx=-vx
                if x>64:x=128-x;vx=-vx
                y+=vy
                if y>64:y=128-y;vy=-abs(vy)
                if y<=0 and vy<0:
                    if abs(x-center)>tol:finish=True;event=-1;contact=-1
                    else:
                        y=-y;vy=abs(vy);hits+=1;contact=1
                        if hits>=goal:event=1;finish=True
            assert [integer(q,c) for c in ("x_after","p_after","y_after","hits","event","contact","finished")]==[x,center,y,hits,event,contact,int(finish)]
            expected_pulse=event if integer(r,"train") and r["arm"]!="continuous_neutral" else 0
            assert integer(q,"chemical")==expected_pulse
        assert integer(r,"hits")==hits
        limit=5 if "block" in kind else 12 if "balance" in kind else 20 if kind=="bounce_easy" else 36
        outcome=1 if event==1 else 2 if a==3 else 3 if finish else 4
        assert integer(r,"outcome")==outcome
        assert finish or len(ws)==limit
        assert not(kind=="impossible_block" and integer(r,"success"))
print(f"PASS | {len(tasks)} tasks | {ntrans} consecutive digest/tick/chemistry links | independently replayed physics, feedback and outcomes")
