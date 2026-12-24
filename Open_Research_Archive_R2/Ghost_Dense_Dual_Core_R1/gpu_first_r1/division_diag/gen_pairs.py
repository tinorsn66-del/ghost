import random,struct
from pathlib import Path
Q=32768;r=random.Random(920041)
edge=[0,0x80000000,1,0x80000001,0x7fffff,0x807fffff,0x800000,0x80800000,0x800001,0x3f7fffff,0x3f800000,0x3f800001,0x40000000,0xbf800000,0x7f7fffff,0xff7fffff]
a=[];b=[]
for x in edge:
 for y in edge:
  if ((x>>23)&255)==0 and ((y>>23)&255)==0:continue # 0/0 excluded
  a.append(x);b.append(y)
while len(a)<Q:
 def bits():return (r.randrange(2)<<31)|(r.randrange(1,255)<<23)|r.randrange(1<<23)
 a.append(bits());b.append(bits())
Path('division_diag/pairs.bin').write_bytes(struct.pack('<'+'I'*(Q*3),*(a+b+[0]*Q)))
print(Q,'pairs, finite inputs, excluded 0/0, random signs/exponents and edge grid')
