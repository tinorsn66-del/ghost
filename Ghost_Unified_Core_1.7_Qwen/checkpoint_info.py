#!/usr/bin/env python3
"""Read weight/link SHA-256 fingerprints of a checkpoint without writing to it.
The worker independently verifies its FNV checksum before restoration.
"""
import argparse,hashlib,json
from pathlib import Path

def inspect(path):
    with path.open('rb') as f:
        raw=f.readline(8192)
        if not raw.endswith(b'\n'):raise ValueError('invalid header')
        tag=raw.decode('ascii').strip().split(':')
        if len(tag)<31 or tag[0]!='GHOST11-v1':raise ValueError('unknown checkpoint')
        # tag: version, binding, N, E, seed, mode, strength, then part sizes
        sizes=list(map(int,tag[7:]));n=int(tag[2]);e=int(tag[3]);m=n//8*e
        if n!=2000000 or e!=200 or len(sizes)!=29 or sizes[0]!=n*4:raise ValueError('unexpected layout')
        for k in range(8):
            if sizes[1+2*k:3+2*k]!=[m*4,m*2]:raise ValueError('unexpected graph layout')
        if path.stat().st_size!=len(raw)+sum(sizes)+8:raise ValueError('file length mismatch')
        weights=hashlib.sha256();links=hashlib.sha256()
        for i,size in enumerate(sizes):
            if not 1<=i<=16:f.seek(size,1);continue
            h=links if i%2==1 else weights
            remaining=size
            while remaining:
                b=f.read(min(4*1024*1024,remaining))
                if not b:raise ValueError('truncated file')
                h.update(b);remaining-=len(b)
        return {'path':str(path),'mode':tag[5],'link_sha256':links.hexdigest(),'weight_sha256':weights.hexdigest(),'binding':tag[1],'bytes':path.stat().st_size,'integrity_verified':False}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('paths',nargs='+',type=Path);a=p.parse_args();rows=[inspect(x) for x in a.paths];print(json.dumps(rows,indent=2));
    if len(rows)==2:print(json.dumps({'same_links':rows[0]['link_sha256']==rows[1]['link_sha256'],'same_weights':rows[0]['weight_sha256']==rows[1]['weight_sha256']}))
