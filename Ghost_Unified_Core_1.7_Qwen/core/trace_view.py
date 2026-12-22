#!/usr/bin/env python3
"""Read private local diagnostics without changing memory."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('file',nargs='?',default='runs/live/language_trace.jsonl');p.add_argument('--last',type=int,default=12);a=p.parse_args()
from collections import deque
with Path(a.file).open(encoding='utf-8') as f:
    for line in deque(f,maxlen=max(1,a.last)):
        d=json.loads(line);print('\n===',d.get('phase'),d.get('mode'),d.get('trigger_id'),'===')
        if d.get('phase')=='request':
            print('INPUT:',d.get('input'));print('L1 DECISION:',json.dumps(d.get('l1_decision'),ensure_ascii=False));print('GPU:',d.get('gpu_snapshot'));print('PLANNED PROMPT:\n'+d.get('prompt',''))
        elif d.get('phase')=='wire':print('ACTUAL WIRE PROMPT:\n'+d.get('prompt',''));print('CONTEXT:',d.get('max_context_length'))
        else:print('STATUS:',d.get('status'));print('RAW:',repr(d.get('raw')));print('CANDIDATE:',d.get('candidate'));print('ERROR:',d.get('error'))
