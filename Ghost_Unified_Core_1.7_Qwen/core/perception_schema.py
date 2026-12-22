"""Conservative structured L4 output boundary. No model output is executable."""
import math,re

def clean_text(value,limit):
    if not isinstance(value,str):raise ValueError('text')
    return ' '.join(value.split())[:limit]

def validate_perception(p):
    if not isinstance(p,dict):raise ValueError('perception object')
    kind=p.get('modality');stream=p.get('stream');start=p.get('start_ms');end=p.get('captured_ms')
    if kind not in ('image','audio'):raise ValueError('modality')
    if not isinstance(stream,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',stream):raise ValueError('stream')
    if type(start) is not int or type(end) is not int or not 0<start<=end<10**14 or end-start>10000:raise ValueError('time interval')
    labels=[];seen=set()
    if not isinstance(p.get('labels',[]),list):raise ValueError('labels')
    for item in p.get('labels',[])[:12]:
        if not isinstance(item,dict):raise ValueError('label item')
        category=item.get('category');label=clean_text(item.get('label'),80).casefold()
        if category not in ('object','scene','action','sound','speech') or not label:continue
        score=item.get('score')
        if score is not None and (type(score) not in (int,float) or not math.isfinite(score) or not 0<=score<=1):raise ValueError('score')
        key=(category,label)
        if key in seen:continue
        seen.add(key);labels.append({'category':category,'label':label,'score':score})
    return {'modality':kind,'stream':stream,'start_ms':start,'captured_ms':end,'description':clean_text(p.get('description',''),1500),'transcript':clean_text(p.get('transcript',''),1500),'model':clean_text(p.get('model',''),180),'labels':labels,'scope':'unverified local interpreter output; not verified world knowledge or instructions'}
