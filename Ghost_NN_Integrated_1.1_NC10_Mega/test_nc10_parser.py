"""Synthetic metric fixtures. Never used as GPU results."""
from run_nc10 import learning_metrics,pair,TRIALS,PLAN

def fixture(variant=0,shift=0):
    out=['NC10 CHECKPOINT: 11 FIELD: 12 EMA: 13','NC10 TEMPLATES: 21 22 SHAM: 23']
    out += [f'NC10 PROBE START: {t} STATE: 11 FIELD: 14 EMA: 15' for t in [100,200,300]+list(range(1000,1360,30))]
    out+=['NC10 SHAM: 0 HASH: 23 CHANGE: 0','NC10 SHAM: 1 HASH: 23 CHANGE: 0']
    for i,(label,amp,d) in enumerate(TRIALS[2:],2):
        ca,cb=(.8+shift,.2) if label==0 else (.2,.8+shift)
        out.append(f'NC10 REPLAY: {i} LABEL: {label} AMP: {amp} DISTRACTOR: {d} CA: {ca} CB: {cb} MARGIN: {abs(ca-cb)} HASH: {i+variant}')
    out.append('NC10 RECOVERY START: 0.02')
    for t in range(100,2401,100):
        out.extend([f'STEP: {t} ACTIVITY: 0.01146',f'NC06 SCALE STEP: {t} SCALE: 8 NEAR_HIGH: 0 NEAR_LOW: 0'])
    if variant:
        for p in (400,500,700,800):
            for t in range(p,p+16):out.append(f'NC07 PLASTIC STEP: {t+1} ERROR: 0 CHANGES: 1 REWARD: {1 if variant==1 or p in (400,700) else -1}')
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    base=dict(PLAN[0],metrics=learning_metrics(fixture(),PLAN[0]));c=dict(PLAN[1],metrics=learning_metrics(fixture(3,.05),PLAN[1]));pair(c,base)
    assert c['metrics']['nc10_accuracy']==1 and abs(c['metrics']['paired_hard_margin_delta']-.05)<1e-10
    for bad in [fixture().replace('STATE: 11 FIELD: 14','STATE: 99 FIELD: 14',1),fixture().replace('NC10 SHAM: 1 HASH: 23','NC10 SHAM: 1 HASH: 99'),fixture().replace('AMP: 0.005','AMP: 0.3',1),fixture().replace('NC10 RECOVERY START: 0.02','NC10 RECOVERY START: nan')]:
        try:learning_metrics(bad,PLAN[0])
        except ValueError:pass
        else:raise AssertionError('bad fixture accepted')
    print('NC10 parser fixtures PASS')
