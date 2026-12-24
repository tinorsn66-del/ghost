import re,struct,pathlib as P,hashlib,math,csv
o=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('src/release_layout.h').read_text()))
old=dict((k,int(v))for k,v in re.findall(r'#define (\w+) (\d+)',P.Path('src/cell_layout.h').read_text()))
def fnv(b):
 h=14695981039346656037
 for x in b:h=((h^x)*1099511628211)&((1<<64)-1)
 return h
for row in csv.DictReader(open('fixtures/SELECTION.csv')):
 rid=int(row['id']);p=P.Path(row['pre_en']);en=p.read_bytes()
 assert len(en)==73424 and struct.unpack_from('<Q',en)[0]==fnv(en[8:]);en=struct.unpack('<'+'I'*o['EN_WORDS'],en[8:]);assert en[0]==0x454e5231 and en[1]==1<<int(row['channel'])
 a=P.Path(f'cell/r{rid}-cpu.bin').read_bytes();assert a==P.Path(f'cell/r{rid}-vk.bin').read_bytes();a=struct.unpack('<'+'I'*old['WORDS'],a)
 v=[0]*o['WORDS']
 for dst,src,n in [('PRECELL','CELL',6300),('POSTCELL','OUT_CELL',6300),('FIELD','FIELD',600),('DELTA','OUT_DELTA',600),('MASK','OUT_MASK',30)]:v[o[dst]:o[dst]+n]=a[old[src]:old[src]+n]
 v[o['EN_IN']:o['EN_IN']+o['EN_WORDS']]=en
 raw=struct.pack('<'+'I'*o['EN_WORDS'],*en)
 for off in range(16,16+13200,132):assert all(math.isfinite(x)for x in struct.unpack_from('<32f',raw,off))
 for off in range(13216,23616,104):assert all(math.isfinite(x)for x in struct.unpack_from('<25f',raw,off+4))
 for off in range(23616,26496,96):assert all(math.isfinite(x)for x in struct.unpack_from('<24f',raw,off))
 assert all(math.isfinite(x)for x in struct.unpack_from('<320d',raw,26496))
 assert all(math.isfinite(x)for x in struct.unpack_from('<2600d',raw,26496+2720+20800))
 P.Path(f'native/r{rid}-input.bin').write_bytes(struct.pack('<'+'I'*len(v),*v))
