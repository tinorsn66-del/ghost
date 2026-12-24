# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Ray Mikael Puolakanaho
import re,sys,pathlib as P
name=sys.argv[1];s=P.Path(f'build/{name}_base.spvasm').read_text()
s=s.replace('OpCapability Shader','OpCapability Shader\n               OpCapability DenormFlushToZero\n               OpCapability RoundingModeRTE\n               OpCapability SignedZeroInfNanPreserve',1)
p='OpExecutionMode %main LocalSize 64 1 1'
q=p+'\n               OpExecutionMode %main DenormFlushToZero 32\n               OpExecutionMode %main RoundingModeRTE 32\n               OpExecutionMode %main SignedZeroInfNanPreserve 32'
if name in ('en_begin','en_before','en_after','diff'):q+='\n               OpExecutionMode %main DenormFlushToZero 64\n               OpExecutionMode %main RoundingModeRTE 64\n               OpExecutionMode %main SignedZeroInfNanPreserve 64'
assert p in s;s=s.replace(p,q,1)
ids=re.findall(r'^\s*(%\w+) = OpF(?:Add|Sub|Mul|Div) ',s,re.M);old=set(re.findall(r'OpDecorate (%\w+) NoContraction',s));decor=''.join('               OpDecorate '+q+' NoContraction\n'for q in ids if q not in old)
m=re.search(r'^\s*%\w+ = OpType',s,re.M);assert m;s=s[:m.start()]+'\n'+decor+s[m.start():]
P.Path(f'build/{name}_precise.spvasm').write_text(s);print(name,'float ops',len(ids),'decorated',len(ids)-len(old),'OpFDiv',s.count('OpFDiv'))
