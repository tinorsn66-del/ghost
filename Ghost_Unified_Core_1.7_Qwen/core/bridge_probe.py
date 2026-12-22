#!/usr/bin/env python3
"""Real-model diagnostic without GPU, existing Ghost DB or memory changes."""
import argparse,time
from pathlib import Path
from ghost_recovery import check_stop
from l1_semantic import LocalSemantic

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=5001);a=p.parse_args()
    check_stop();model=LocalSemantic(a.port,trace=Path('bridge_probe.jsonl'))
    print('MODEL:',model.models(),flush=True)
    cases=[('moi',{'kind':'greeting'}),('Minkä värinen esine oli?',{'kind':'recall','items':['Esine oli sininen.']}),('Minkä värinen esine oli?',{'kind':'recall','items':['Esine oli punainen.']}),('Minkä värinen esine oli?',{'kind':'no_memory'}),('1-2=',{'kind':'stored_only'}),('Kuka olet?',{'kind':'identity','name':'Ghost'})]
    for i,(text,decision) in enumerate(cases,1):
        check_stop();start=time.monotonic()
        print(f'\nTEST {i}: {text} | L1 test packet: {decision}',flush=True)
        try:print('Candidate:',model.generate({'id':i,'mode':'user','text':text,'decision':decision,'context':{'language':'fi','records':[]}}),flush=True)
        except Exception as e:print('REJECTED:',repr(e),flush=True)
        print(f'Seconds: {time.monotonic()-start:.3f}',flush=True)
    print('Inspect meaning manually; synthetic decisions are not neural readouts.',flush=True)
if __name__=='__main__':main()
