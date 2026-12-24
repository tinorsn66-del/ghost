from pathlib import Path
import re
s=Path('src/optimized.c').read_text()
i=s.index('static float mod_plastic');b=s.index('{',i);d=1;j=b+1
while d:d+=(s[j]=='{')-(s[j]=='}');j+=1
src=s[i:j];Path('src/original_mod_plastic.txt').write_text(src)
m=re.sub(r'#ifdef BN_MASK\n.*?#else\n(.*?)#endif',r'\1',src,flags=re.S).replace('static ','').replace('const ','').replace('BNCell *c','BNCell c').replace('uint32_t','uint').replace('c->','c.')
m=re.sub(r'if\(mask&\(1u<<(\d+)\)\)',r'if((mask&(1u<<\1))!=0u)',m)
prefix=Path('src/glsl_common.inc').read_text().replace('#include "release_layout.h"','#include "plastic_layout.h"')
prep='''
void main(){uint i=gl_GlobalInvocationID.x;if(i>=100u)return;uint r=i*3u/10u;bool invalid=false;
 uint pre=B(PREV+i);if(pre>1u||B(LEARNING)>1u)invalid=true;
 float trace=.90f*F(TRACE+i)+(pre!=0u?.1f:0.f),plastic=F(PLASTIC+i);
 BNCell c=loadcell(POSTCELL+i*L);float delta[20];for(uint k=0;k<20u;k++)delta[k]=F(DELTA+r*20u+k);
 if(B(LEARNING)!=0u)plastic=mod_plastic(c,delta,B(MASK+r));
 if(!finitef(trace)||!finitef(plastic))invalid=true;
 B(OUT_PREV+i)=pre;B(OUT_TRACE+i)=U(trace);B(OUT_PLASTIC+i)=U(plastic);B(OUT_PREP_INVALID+i)=invalid?1u:0u;
}
'''
learn='''
void main(){uint source=gl_GlobalInvocationID.x;if(source>=100u)return;bool invalid=B(OUT_PREP_INVALID+source)!=0u;
 bool pre=B(OUT_PREV+source)!=0u;float trace=F(OUT_TRACE+source);
 for(uint p=source*99u;p<(source+1u)*99u;p++){
  uint route=B(ROUTE+p),target=route&131071u,inh=(route>>20)&1u;float w=F(W+p),e=F(E+p);
  if(target>=100u||target==source||route>>21!=0u){invalid=true;continue;}
  if(B(LEARNING)!=0u){
   BNCell c=loadcell(POSTCELL+target*L);bool post=c.fired!=0u;
   e=clip(.985f*e+(post?.15f*trace:0.f)-(pre&&!post?.012f:0.f),-1.f,1.f);
   float da=F(DELTA+(target*3u/10u)*20u+5u);
   float gate=da>.045f?da-.045f:da<-.045f?da+.045f:0.f;
   float gain=c.receptor[5]*(1.f+.25f*F(OUT_PLASTIC+target));
   float dw=.035f*gate*gain*e;w=clip(w+dw,inh!=0u?-3.f:0.f,inh!=0u?0.f:3.f);
  }
  if(!finitef(w)||!finitef(e)||w<(inh!=0u?-3.f:0.f)||w>(inh!=0u?0.f:3.f)||e< -1.f||e>1.f)invalid=true;
  B(OUT_W+p)=U(w);B(OUT_E+p)=U(e);
 }
 B(OUT_LEARN_INVALID+source)=invalid?1u:0u;
}
'''
Path('src/prep.comp').write_text(prefix+m+'\n'+prep)
Path('src/learn.comp').write_text(prefix+learn)
