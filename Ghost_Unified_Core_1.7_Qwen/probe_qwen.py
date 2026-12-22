#!/usr/bin/env python3
"""Synthetic local Qwen integration probe; does not open Ghost's DB."""
import os,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'core'))
from qwen_language17 import QwenLanguage,LanguageError

def stop():
    if (Path.home()/'.config/ghost-ai/STOP').exists():raise KeyboardInterrupt('external STOP active')
q=QwenLanguage(int(os.environ.get('GHOST_QWEN_PORT','5002')),stop_check=stop)
try:
    print('MODEL',q.connect(),flush=True)
    results=[]
    for question,expected in [('Kertoisitko, kuka oikein olet?', 'identity'),('Palauttaisitko mieleesi asian kissasta?', 'recall_topic'),('Mihin asioihin sinä pystyt?', 'capabilities')]:
        try:
            actual=q.interpret(question);ok=actual['intent']==expected
            results.append(ok);print(json.dumps({'question':question,'expected':expected,'actual':actual,'pass':ok},ensure_ascii=False),flush=True)
        except LanguageError as exc:
            results.append(False);print('PARSER FAILED',exc,flush=True)
    context={'language':'fi','decision_kind':'recall','l1_text':'Käyttäjä kertoi kissan nimeksi Misu.','question':'Mikä oli kissan nimi?','evidence':[{'id':7,'source':'synthetic_test','text':'Kissani nimi on Misu.'}]}
    draft=q.express(context)
    print('DRAFT (human semantic review required)',json.dumps(draft,ensure_ascii=False),flush=True)
    print(f'PARSER {sum(results)}/{len(results)}; schema accepted; no real memory or GPU tested',flush=True)
    sys.exit(0 if all(results) else 1)
except LanguageError as exc:print('QWEN PROBE FAILED:',exc,file=sys.stderr);sys.exit(1)
