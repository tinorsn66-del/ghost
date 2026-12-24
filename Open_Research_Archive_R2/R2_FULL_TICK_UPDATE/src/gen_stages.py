from pathlib import Path as P
import re
def base(path):return P(path).read_text()
def save(name,s):
 s=s.replace('cell_layout.h','unified_layout.h').replace('release_layout.h','unified_layout.h').replace('plastic_layout.h','unified_layout.h')
 P(f'src/{name}.comp').write_text(s)
common=base('../r2_gpu_release_ledger/src/glsl_common.inc').replace('release_layout.h','unified_layout.h')
save('init',common+'''
void main(){uint i=gl_GlobalInvocationID.x;if(i<800u)B(DRIVE+i)=B(INPUT_MODE)!=0u?B(INPUT+i):0u;}
''')
save('gather',common+'''
void main(){uint id=gl_GlobalInvocationID.x;
 if(id<100u){uint prev=B(PRECELL+id*L+62u);B(OUT_PREV+id)=prev;float tr=.90f*F(TRACE+id)+(prev!=0u?.1f:0.f);B(OUT_TRACE+id)=U(tr);}
 if(id<800u){float acc=F(DRIVE+id);for(uint j=B(OFF+id);j<B(OFF+id+1u);j++){uint p=B(IX+j);if(B(PRECELL+(p/99u)*L+62u)!=0u)acc+=F(W+p);}B(DRIVE+id)=U(acc);}
}
''')
s=base('../r2_gpu_reference/src/cell.comp')
s=s.replace('float pl=mod_plastic(c,delta,mask);B(OUT_PLASTIC+i)=U(pl);','')
s=s.replace('if(!finiteword(U(pl)))invalid_div=true;','')
save('cell',s)
save('native',base('../r2_gpu_release_ledger/src/native.comp'))
# EN stage source from already verified combined serial shader, divide into actual reference phases.
s=base('../r2_gpu_release_ledger/src/en.comp');start=s.rindex('void main(){')
prefix=s[:start]
# Shared helper reading/writing true double scratch, no FP32 casts.
prefix+='''
double scratchd(uint p){return packDouble2x32(uvec2(B(p),B(p+1u)));}
void scratchput(uint p,double x){uvec2 v=unpackDouble2x32(x);B(p)=v.x;B(p+1u)=v.y;}
'''
save('en_begin',prefix+'''
void main(){if(gl_GlobalInvocationID.x!=0u)return;
 for(uint j=0u;j<EN_WORDS;j++)B(EN_FINAL+j)=B(EN_IN+j);
 double before[20],nreserve[20];fields(FIELD,before);native_sum(PRECELL,nreserve);
 for(uint k=0;k<20u;k++){scratchput(EN_BEFORE+2u*k,before[k]);scratchput(EN_NRESERVE+2u*k,nreserve[k]);if(getu(2u)==0ul){putd(LD+2u*k,before[k]);putd(LD+2u*(20u+k),nreserve[k]);}}
}
''')
save('en_before',prefix+'''
void main(){if(gl_GlobalInvocationID.x!=0u)return;double preres[20];native_sum(POSTCELL,preres);
 for(uint k=0;k<20u;k++){scratchput(EN_PRERES+2u*k,preres[k]);led(4u,k,preres[k]-scratchd(EN_NRESERVE+2u*k));}
}
''')
main=s[start:]
main=main.replace('for(uint j=0u;j<EN_WORDS;j++)B(EN_FINAL+j)=B(EN_IN+j);','')
old='''double before[20],nreserve[20],preres[20],nres[20],after[20],dis[20];
 fields(FIELD,before);native_sum(PRECELL,nreserve);
 if(getu(2u)==0ul)for(uint k=0u;k<20u;k++){putd(LD+2u*k,before[k]);putd(LD+2u*(20u+k),nreserve[k]);}
 native_sum(POSTCELL,preres);
 for(uint k=0u;k<20u;k++)led(4u,k,preres[k]-nreserve[k]);'''
assert old in main
main=main.replace(old,'''double before[20],preres[20],nres[20],after[20];
 for(uint k=0u;k<20u;k++){before[k]=scratchd(EN_BEFORE+2u*k);preres[k]=scratchd(EN_PRERES+2u*k);}''')
main=main.replace('for(uint z=0u;z<8u;z++){dend+=c.dendrite[z];absd+=abs(c.dendrite[z]);}','for(uint z=0u;z<8u;z++){dend+=c.dendrite[z];absd+=abs(c.dendrite[z]);if(B(INPUT_MODE)!=0u&&i<36u)external_drive+=abs(F(INPUT+i*8u+z));}')
cut=main.index('for(uint r=0u;r<30u;r++)for(uint k=0u;k<20u;k++){uint i=r*20u+k;float x=F(EN_RELEASE+i)')
after=main[:cut]+'''
 for(uint i=0u;i<100u;i++)for(uint j=0u;j<60u;j++)if(!finiteword(B(EN_CELL+i*L+j)))invalid_flag=true;
 for(uint i=0u;i<600u;i++)if(!finiteword(B(EN_RELEASE+i)))invalid_flag=true;
 B(EN_INVALID)=invalid_flag?1u:0u;
}
'''
save('en_after',prefix+after)
diff=main[cut:].replace('B(EN_INVALID)=invalid_flag?1u:0u;','B(EN_INVALID)=(invalid_flag||B(EN_INVALID)!=0u)?1u:0u;')
save('diff',prefix+'''void main(){if(gl_GlobalInvocationID.x!=0u)return;double after[20],dis[20];fields(EN_RELEASE,after);\n'''+diff)
s=base('../r2_gpu_plasticity/src/prep.comp').replace('float trace=.90f*F(TRACE+i)+(pre!=0u?.1f:0.f),plastic=F(PLASTIC+i);','float trace=F(OUT_TRACE+i),plastic=F(OLD_PLASTIC+i);').replace('uint pre=B(PREV+i);','uint pre=B(OUT_PREV+i);').replace('loadcell(POSTCELL+i*L)','loadcell(EN_CELL+i*L)')
save('plastic_prep',s)
s=base('../r2_gpu_plasticity/src/learn.comp').replace('loadcell(POSTCELL+target*L)','loadcell(EN_CELL+target*L)')
save('learn',s)
save('commit',common+'''
void main(){if(gl_GlobalInvocationID.x!=0u)return;uint bad=B(EN_INVALID);
for(uint i=0u;i<100u;i++)bad|=B(OUT_INVALID+i)|B(OUT_PREP_INVALID+i)|B(OUT_LEARN_INVALID+i);
for(uint r=0u;r<30u;r++)bad|=B(NATIVE_INVALID+r);
if(B(NET_TICK)==0xffffffffu&&B(NET_TICK+1u)==0xffffffffu)bad|=1u;
if(bad!=0u){B(TICK_INVALID)=bad;return;}
uint lo=B(NET_TICK)+1u;B(OUT_TICK)=lo;B(OUT_TICK+1u)=B(NET_TICK+1u)+(lo==0u?1u:0u);B(TICK_INVALID)=0u;
}
''')
