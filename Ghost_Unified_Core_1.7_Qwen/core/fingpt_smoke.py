#!/usr/bin/env python3
"""Real KoboldCpp check using the exact new adapter; no Ghost DB or GPU writes."""
import argparse,json,time
from l1_semantic import LocalSemantic
from ghost_recovery import check_stop

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=5001);a=parser.parse_args()
    model=LocalSemantic(a.port);check_stop();print('MODEL:',model.models(),flush=True)
    cases=[('fi','Hei!',[],[]),('fi','Minkä värinen esine oli?', [{'id':1,'kind':'observation','source':'user.test','text':'Esine oli sininen.'}],[]),('fi','En tunne tätä esinettä. Mitä voisit kysyä minulta?',[],[]),('en','What color was the object?', [{'id':1,'kind':'observation','source':'user.test','text':'The object was blue.'}],[]),('fi','Mitä juuri kerroin sinulle?',[],[{'role':'user','content':'Minulla on punainen polkupyörä.'},{'role':'assistant','content':'Selvä.'}])]
    for i,(lang,text,records,history) in enumerate(cases,1):
        check_stop();start=time.monotonic()
        reply=model.generate({'mode':'user','text':text,'context':{'language':lang,'records':records,'history':history}})
        print(json.dumps({'test':i,'input':text,'reply':reply,'seconds':round(time.monotonic()-start,3)},ensure_ascii=False),flush=True)
    print('Transport completed. Review meaning manually; no automatic semantic PASS.',flush=True)
if __name__=='__main__':main()
