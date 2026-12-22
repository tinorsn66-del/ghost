"""Measured semantic-symbol transport, not a model of autonomous thought.

Each supported L1 semantic field is represented by a separate GPU input group.
The receiver infers the group from signed neuron-state changes, NOT from the
command, reported group number, expected word, or answer template. A complete
frame is accepted only when all five decoded fields match the L1 authorization.
The language decoder receives the decoded vector; raw prompts are not reused.
"""
import hashlib,json,math,random,time
from pathlib import Path

GROUPS=2_000_000//8192
FIELD_NAMES=('intent','color','object','location','language')
FIELD_SIZES=(6,10,10,4,2)
# 32 disjoint symbols spread across the full network. Stable protocol version.
SYMBOL_GROUPS=tuple(4+7*i for i in range(sum(FIELD_SIZES)))
CODEBOOK={}
reverse={}
_n=0
for field,size in enumerate(FIELD_SIZES):
    for value in range(size):
        g=SYMBOL_GROUPS[_n];_n+=1
        CODEBOOK[field,value]=g;reverse[g]=(field,value)
assert len(reverse)==32 and max(reverse)<GROUPS
PROTOCOL='gpu-signed-group-delta-v1'
MIN_DELTA=.020
MIN_MARGIN=.010

def vector(values):
    if not isinstance(values,(list,tuple)) or len(values)!=len(FIELD_SIZES):
        raise ValueError('unsupported semantic vector shape')
    if any(type(x) is not int or not 0<=x<n for x,n in zip(values,FIELD_SIZES)):
        raise ValueError('unsupported semantic symbol')
    return list(values)

def validate_readout(snapshot):
    from ghost_live import validate_snapshot
    validate_snapshot(snapshot)
    if type(snapshot['ack']) is not int or snapshot['ack']<=0:raise ValueError('missing stimulus acknowledgement')
    r=snapshot.get('semantic_readout')
    if not isinstance(r,dict) or set(r)!={'start','steps','pre','post'}:raise ValueError('missing actual neuron readout')
    if type(r['start']) is not int or r['start']<0 or type(r['steps']) is not int or r['steps']!=8 or r['start']+r['steps']!=snapshot['cycle']:
        raise ValueError('readout does not cover exactly eight measured steps')
    for name in ('pre','post'):
        seq=r[name]
        if not isinstance(seq,list) or len(seq)!=GROUPS or any(type(x) not in (int,float) or not math.isfinite(x) or not -1.000001<=x<=1.000001 for x in seq):
            raise ValueError('invalid signed group activity')
    return r

def decode_snapshot(snapshot):
    """Blind readout: the reported command group is not used to select a winner."""
    r=validate_readout(snapshot)
    delta=[b-a for a,b in zip(r['pre'],r['post'])]
    ranked=sorted(range(GROUPS),key=delta.__getitem__,reverse=True)
    g,runner=ranked[:2];peak=delta[g];margin=peak-delta[runner]
    result=reverse.get(g) if peak>=MIN_DELTA and margin>=MIN_MARGIN else None
    # A strong unallocated winner is an error, not a legal semantic symbol.
    return {'group':g if result is not None else None,
            'field':result[0] if result is not None else None,
            'value':result[1] if result is not None else None,
            'peak_delta':round(peak,9),'margin':round(margin,9),
            'cycle':snapshot['cycle'],'start':r['start'],'ack':snapshot['ack'],
            'readout_sha256':hashlib.sha256(json.dumps(r,separators=(',',':'),allow_nan=False).encode()).hexdigest()}

def clean_snapshot(s):
    # The complete pre/post trace is independently validated, but not copied into
    # every experience record or mobile telemetry payload.
    return {k:v for k,v in s.items() if k not in ('semantic_readout','free_state')}

def receive(receipts):
    """Return independently decoded vector and audit; no expected vector input."""
    if not isinstance(receipts,list) or len(receipts)>5:raise ValueError('invalid semantic receipt count')
    decoded=[];audit=[];last_cycle=-1;last_ack=-1;valid=True
    for i,snap in enumerate(receipts):
        item=decode_snapshot(snap);audit.append(item)
        if item['start']<last_cycle or item['ack']<=last_ack:
            raise ValueError('replayed or out-of-order semantic receipt')
        last_cycle=item['cycle'];last_ack=item['ack']
        if item['field']!=i or item['group']!=snap['group']:
            valid=False
        decoded.append(item['value'])
    return (vector(decoded) if valid and len(decoded)==5 else None),audit

def verify(receipts,expected,measurement_before,measurement_after):
    """Called independently by L1; never accepts a copied expected answer."""
    expected=vector(expected);got,audit=receive(receipts)
    if receipts:
        if clean_snapshot(receipts[-1])!=clean_snapshot(measurement_after):
            raise ValueError('semantic receipt not linked to the L1 GPU measurement')
        if receipts[0]['semantic_readout']['start']<measurement_before['cycle'] or receipts[0]['ack']<=measurement_before['ack']:
            raise ValueError('semantic receipt predates the L1 input measurement')
        times=[s.get('wall_time') for s in receipts]
        if any(type(t) not in (int,float) or not math.isfinite(t) for t in times):
            raise ValueError('invalid receipt timestamps')
        if times!=sorted(times) or not 0<=time.time()-times[-1]<=120:
            raise ValueError('stale or out-of-order semantic measurement')
    return {'protocol':PROTOCOL,'expected':expected,'decoded':got,'verified':got==expected,'symbols':audit,
            'source':'measured GPU stimulus response; not independently formed thought'}

def send(worker,values,stop_check=lambda:None):
    """Send symbols, collect actual samples. Return partial receipts on ambiguity."""
    values=vector(values);receipts=[];first=None;last=None
    for field,v in enumerate(values):
        stop_check();g=CODEBOOK[field,v];before,after=worker.pulse(g)
        if first is None:first=before
        last=after;receipts.append(after)
        item=decode_snapshot(after)
        if (item['field'],item['value'],item['group'])!=(field,v,g):break
    return first,last,receipts

def selftest(worker,cortex,stop_check=lambda:None,progress=lambda *_:None):
    """Per-start hardware verification, no training or autobiographical memory writes.
    Every symbol is tested once in a shuffled sequence with interleaved zero-dose
    controls; complete frames then test actual input encoder and output decoder.
    Thresholds are fixed in advance, not fitted to the test observations.
    """
    from school5 import make
    trials=[(g,False) for g in SYMBOL_GROUPS]+[(g,True) for g in SYMBOL_GROUPS[::4]]
    random.Random(1406).shuffle(trials)
    report={'protocol':PROTOCOL,'symbol_correct':0,'symbol_total':32,'sham_correct':0,'sham_total':8,
            'frame_correct':0,'frame_total':4,'thresholds':{'delta':MIN_DELTA,'margin':MIN_MARGIN},
            'trials':[],'frames':[],'ready':False,'publication':False}
    for i,(g,sham) in enumerate(trials):
        stop_check();_,after=worker.pulse(g,amplitude=0. if sham else .025)
        item=decode_snapshot(after);ok=item['group'] is None if sham else item['group']==g
        # A sham must not have a large unallocated peak either.
        if sham:ok=ok and item['peak_delta']<MIN_DELTA
        if after['group']!=g:ok=False
        report['sham_correct' if sham else 'symbol_correct']+=int(ok)
        report['trials'].append({'stimulus_group':g,'sham':sham,'passed':ok,**item,'receipt':after})
        if (i+1)%8==0:progress('symbols',i+1,len(trials))
    # Different complete fields, both languages, including clarification.
    for i,(g,k,l,q,z) in enumerate([((2,7,3),0,0,2,1),((8,4,1),1,1,1,3),((5,1,2),2,0,1,2),((3,8,0),5,1,2,0)]):
        expected,text,answer=make(g,k,l,q,z)
        stop_check();encoded=cortex.encode(text);receipts=[]
        if encoded==expected:
            before,after,receipts=send(worker,encoded,stop_check)
            result=verify(receipts,expected,before,after)
            candidate=cortex.express(result['decoded']) if result['verified'] else None
            passed=result['verified'] and candidate==answer
        else:
            result={'protocol':PROTOCOL,'expected':expected,'decoded':None,'verified':False,'symbols':[]};candidate=None;passed=False
        report['frame_correct']+=int(passed)
        report['frames'].append({'input_encoded':encoded,'target':expected,'candidate':candidate,'expected_text':answer,'passed':passed,'transport':result,'receipts':receipts})
        progress('frames',i+1,4)
    report['ready']=(report['symbol_correct']==32 and report['sham_correct']==8 and report['frame_correct']==4)
    report['finished_at']=time.time()
    return report

def write_report(path,report):
    path=Path(path);tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False));tmp.replace(path)
