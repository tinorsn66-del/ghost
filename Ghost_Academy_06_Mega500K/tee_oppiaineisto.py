"""Generate synthetic arithmetic examples as teaching text, not memories."""
from pathlib import Path
import random,argparse
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--examples',type=int,default=10000);a=p.parse_args();r=random.Random(606);seen=set()
with a.out.open('x',encoding='utf-8') as f:
 while len(seen)<a.examples:
  x,y=r.randint(0,999),r.randint(1,999);op=r.choice(['+','-','*']);z={'+':x+y,'-':x-y,'*':x*y}[op];s=(f'Laske {x} {op} {y}. Tulos on {z}.' if r.random()<.7 else f'Calculate {x} {op} {y}. The result is {z}.')
  if s not in seen:seen.add(s);f.write(s+'\n')
