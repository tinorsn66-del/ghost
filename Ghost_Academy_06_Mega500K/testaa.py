import tempfile,wave,math,struct,subprocess,sys,json
from pathlib import Path
import torch
from school5 import Dialogue,Mega
from academy06 import Lex,Vision,Audio,readlex,audiofeat
import corpus06
r=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
 p=Path(td);torch.manual_seed(1);m=Dialogue(Mega(16,2));torch.save(dict(format=7,width=16,layers=2,weights=m.state_dict(),epoch=20),p/'mock.pt')
 def run(file,*args):subprocess.run([sys.executable,str(r/file),*map(str,args)],check=True)
 run('tee_oppiaineisto.py','--out',p/'text.txt','--examples',120)
 run('corpus06.py','--resume',p/'mock.pt','--text',p/'text.txt','--out',p/'corpus','--epochs',1,'--examples',8,'--threads',2)
 run('academy06.py','lexical','--out',p/'lex','--epochs',1,'--threads',2,'--batch',32)
 run('academy06.py','vision','--out',p/'vision','--epochs',1,'--examples',16,'--test',8,'--threads',2)
 # Synthetic tones only check WAV plumbing, never speech quality.
 lines=['path\tword\tspeaker\tsplit']
 for i in range(4):
  q=p/f'{i}.wav';freq=300+(i%2)*200+i*3
  with wave.open(str(q),'wb') as f:f.setparams((1,2,16000,0,'NONE','not compressed'));f.writeframes(b''.join(struct.pack('<h',int(8000*math.sin(2*math.pi*freq*j/16000))) for j in range(3200)))
  lines.append(f'{q.name}\tword{i%2}\tspeaker{i//2}\t'+('train' if i<2 else 'test'))
 (p/'audio.tsv').write_text('\n'.join(lines)+'\n');run('academy06.py','audio','--recordings',p/'audio.tsv','--out',p/'audio','--epochs',1,'--threads',2)
 print('SMOKE PASS: corpus, lexical, synthetic vision, WAV pipeline; no real checkpoint or live device tested')
