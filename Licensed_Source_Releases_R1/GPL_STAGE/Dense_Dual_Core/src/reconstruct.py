# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Ray Mikael Puolakanaho
import re,struct,pathlib as P,sys
o=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('src/unified_layout.h').read_text()))
def fnv(b):
 h=14695981039346656037
 for x in b:h=((h^x)*1099511628211)&((1<<64)-1)
 return h
def rec(name,root,enpath):
 inp=P.Path(f'fixtures/{name}.bin').read_bytes();out=P.Path(f'outputs/{name}-gpu.buf').read_bytes()
 ini=struct.unpack('<'+'I'*o['WORDS'],inp);v=struct.unpack('<'+'I'*o['WORDS'],out)
 b=bytearray(P.Path(root).read_bytes());e=P.Path(enpath).read_bytes();b[56]=ini[o['LEARNING']]
 if ini[o['STOP_FLAG']]:
  assert inp==out
 else:
  assert v[o['TICK_INVALID']]==0 and v[o['EN_INVALID']]==0 and not any(v[o['OUT_INVALID']:o['OUT_INVALID']+100]) and not any(v[o['NATIVE_INVALID']:o['NATIVE_INVALID']+30]) and not any(v[o['OUT_PREP_INVALID']:o['OUT_PREP_INVALID']+100]) and not any(v[o['OUT_LEARN_INVALID']:o['OUT_LEARN_INVALID']+100])
  # Immutable original lanes and explicit old input untouched.
  assert v[:o['OUT_TICK']]==ini[:o['OUT_TICK']] and v[o['INPUT']:o['INPUT']+800]==ini[o['INPUT']:o['INPUT']+800] and v[o['ROUTE']:o['ROUTE']+9900]==ini[o['ROUTE']:o['ROUTE']+9900]
  assert v[o['EN_IN']:o['EN_IN']+18354]==ini[o['EN_IN']:o['EN_IN']+18354]
  struct.pack_into('<II',b,48,*v[o['OUT_TICK']:o['OUT_TICK']+2])
  for i in range(100):
   a=57+i*320;p=o['EN_CELL']+i*63
   struct.pack_into('<60I',b,a,*v[p:p+60]);struct.pack_into('<IHB',b,a+240,*v[p+60:p+63])
   struct.pack_into('<IIB',b,a+247,v[o['OUT_TRACE']+i],v[o['OUT_PLASTIC']+i],v[o['OUT_PREV']+i])
   for k in range(8):struct.pack_into('<II',b,a+256+8*k,v[o['DRIVE']+i*8+k],v[o['INPUT']+i*8+k])
  off=57+100*320
  for p in range(9900):
   route=v[o['ROUTE']+p];struct.pack_into('<IIIBB',b,off+14*p,v[o['OUT_W']+p],v[o['OUT_E']+p],route&131071,(route>>17)&7,(route>>20)&1)
  off+=9900*14
  for r in range(30):
   a=off+324*r;struct.pack_into('<I',b,a,v[o['OUT_MASK']+r])
   for k in range(20):
    j=r*20+k;struct.pack_into('<4I',b,a+4+16*k,v[o['EN_FINAL_FIELD']+j],v[o['OUT_DELTA']+j],v[o['OUT_BASE']+j],v[o['EN_RELEASE']+j])
  payload=struct.pack('<18354I',*v[o['EN_FINAL']:o['EN_FINAL']+18354]);e=struct.pack('<Q',fnv(payload))+payload
 struct.pack_into('<Q',b,16,fnv(b[24:]))
 P.Path(f'outputs/{name}-gpu.bin').write_bytes(b);P.Path(f'outputs/{name}-gpu.en').write_bytes(e)
 cpu=P.Path(f'outputs/{name}-cpu.bin').read_bytes();ce=P.Path(f'outputs/{name}-cpu.en').read_bytes()
 if b!=cpu or e!=ce:
  print('MISMATCH',name,'bin',sum(x!=y for x,y in zip(b,cpu)),'en',sum(x!=y for x,y in zip(e,ce)));raise SystemExit(4)
 print('FULL_BYTE_EXACT',name,'v4',len(b),'EN',len(e),'full_FNV',f'{fnv(b[24:]):016x}')
if __name__=='__main__':rec(*sys.argv[1:])
