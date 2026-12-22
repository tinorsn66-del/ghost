"""Virtual body input. No programmed emotional or physical reaction."""
import math
REGIONS={'head','neck','shoulders','chest','abdomen','pelvis','left_arm','right_arm','left_hand','right_hand','left_thigh','right_thigh','left_shin','right_shin','left_foot','right_foot','back'}
def validate_touch(p):
    if not isinstance(p,dict) or set(p)!={'region','intensity','duration_ms','gesture'}:raise ValueError('touch fields')
    if not isinstance(p['region'],str) or p['region'] not in REGIONS:raise ValueError('region')
    if not isinstance(p['gesture'],str) or p['gesture'] not in ('press','stroke','tap','release'):raise ValueError('gesture')
    v=p['intensity'];d=p['duration_ms']
    if type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1:raise ValueError('intensity')
    if type(d) is not int or not 0<=d<=60000:raise ValueError('duration')
    return dict(p)
