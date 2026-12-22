"""Read-only prequential evaluation of actual candidate neural predictors.
Training state lives in separate in-memory databases, not Ghost's live memory.
"""
import sqlite3
from plastic_network import PlasticNetwork

def evaluate(payload):
    labels=payload['labels']
    if not isinstance(labels,list) or not all(isinstance(s,str) for s in labels):raise ValueError('labels')
    samples=payload.get('samples')
    if samples is not None and (len(samples)!=len(labels) or any(s.get('label')!=l for s,l in zip(samples,labels))):raise ValueError('sample mismatch')
    scores={}
    for order in (1,2):
        db=sqlite3.connect(':memory:')
        try:
            net=PlasticNetwork(db);net.activate_order(order);loss=[]
            for i,label in enumerate(labels):
                sample=samples[i] if samples is not None else {}
                r=net.train(i+1,label,sample.get('features'),sample.get('edges'),sample.get('origin'))
                if i>=2:loss.append(r['loss'])
            if loss:scores[str(order)]=sum(loss)/len(loss)
        finally:db.close()
    return {'samples':len(labels),'evaluated':max(0,len(labels)-2),'losses':scores,'scope':'prequential Brier scores for independent sigmoid event predictors, same chronological samples'}
