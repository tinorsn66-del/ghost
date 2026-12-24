#!/usr/bin/env python3
"""Verify and extract the published research copies to an EMPTY destination.
No network, no modification of existing source data; never executes archive code."""
import argparse,pathlib,csv,hashlib,zipfile,os,shutil
ap=argparse.ArgumentParser();ap.add_argument('destination',type=pathlib.Path);a=ap.parse_args()
root=pathlib.Path(__file__).resolve().parent
dst=a.destination.resolve()
if dst.exists() and any(dst.iterdir()):raise SystemExit('destination must be empty')
dst.mkdir(parents=True,exist_ok=True)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def safe(rel):
 p=pathlib.PurePosixPath(rel)
 if p.is_absolute() or '..' in p.parts or '\\' in rel or not rel:raise ValueError('unsafe path')
 return p
with (root/'BUNDLE_INDEX.csv').open()as f:
 for x in csv.DictReader(f):
  p=root/safe(x['artifact']);assert p.stat().st_size==int(x['artifact_bytes']) and digest(p)==x['sha256'],p
  if p.suffix=='.zip':
   with zipfile.ZipFile(p)as z:
    assert z.testzip() is None
    for m in z.infolist():
     if m.is_dir():continue
     q=dst/safe(m.filename);q.parent.mkdir(parents=True,exist_ok=True)
     with q.open('xb')as o,z.open(m)as i:shutil.copyfileobj(i,o)
with (root/'PARTS_INDEX.csv').open()as f:
 rows=list(csv.DictReader(f))
from collections import defaultdict
groups=defaultdict(list)
for x in rows:groups[x['scope'],x['path']].append(x)
for (scope,path),v in groups.items():
 q=dst/safe(scope+'/'+path);q.parent.mkdir(parents=True,exist_ok=True)
 with q.open('xb')as w:
  for x in sorted(v,key=lambda a:int(a['part'])):
   p=root/safe(x['part_path']);assert digest(p)==x['part_sha256']
   with p.open('rb')as f:shutil.copyfileobj(f,w)
 assert q.stat().st_size==int(v[0]['source_bytes']) and digest(q)==v[0]['source_sha256'],q
n=0
with (root/'PUBLISHED_CONTENTS.csv').open()as f:
 for x in csv.DictReader(f):
  p=dst/safe(x['scope']+'/'+x['path']);assert p.stat().st_size==int(x['bytes']) and digest(p)==x['sha256'],p;n+=1
print('VERIFIED AND EXTRACTED',n,'reviewed files')
