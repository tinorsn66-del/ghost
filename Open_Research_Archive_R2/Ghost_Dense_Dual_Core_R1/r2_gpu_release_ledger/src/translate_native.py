from pathlib import Path
import re
s=Path('src/optimized.c').read_text()
def extract(name):
 start=s.index(name);b=s.index('{',start);d=1;j=b+1
 while d:d+=(s[j]=='{')-(s[j]=='}');j+=1
 return s[start:j]
def common(x):
 x=re.sub(r'#ifdef BN_MASK\n.*?#else\n(.*?)#endif',r'\1',x,flags=re.S)
 x=x.replace('static ','').replace('const ','').replace('BNCell *c','BNCell c').replace('uint32_t','uint').replace('unsigned ','uint ').replace('c->','c.')
 x=re.sub(r'if\(mask&\(1u<<(\d+)\)\)',r'if((mask&(1u<<\1))!=0u)',x)
 return x
m=common(extract('static float mod_release'))
r=common(extract('static void release_delta')).replace('void release_delta(BNCell c,float chemistry','void release_delta(inout BNCell c,inout float chemistry').replace('if(!c.fired)','if(c.fired==0u)').replace('if(!(c.transmitters&(UINT32_C(1)<<k)))','if((c.transmitters&(1u<<k))==0u)').replace('fminf','min').replace('fmaxf','max')
prefix='''#version 450
#extension GL_GOOGLE_include_directive : require
#include "release_layout.h"
layout(local_size_x=64) in;
layout(set=0,binding=0,std430) buffer Data{uint b[];}data;
#define B(i) data.b[i]
#define F(i) uintBitsToFloat(B(i))
#define U(f) floatBitsToUint(f)
#define FROM(u) uintBitsToFloat(u)
#define BN_C 20
#define BN_D 8
#define bn_read_receptor(c,k) c.receptor[k]
#define bn_read_reserve(c,k) c.reserve[k]
#define bn_write_reserve(c,k,v) c.reserve[k]=(v)
struct BNCell{float v;float threshold;float recovery;float rate;float adaptation;float last_current;float dendrite[8];float gate[6];float receptor[20];float reserve[20];uint transmitters;uint refractory;uint fired;};
float clip(float x,float lo,float hi){return x<lo?lo:x>hi?hi:x;}
bool finiteword(uint x){return ((x>>23)&255u)!=255u;}
bool finitef(float x){return finiteword(U(x));}
BNCell loadcell(uint a){BNCell c;c.v=F(a);c.threshold=F(a+1);c.recovery=F(a+2);c.rate=F(a+3);c.adaptation=F(a+4);c.last_current=F(a+5);
 for(uint k=0;k<8u;k++)c.dendrite[k]=F(a+6u+k);for(uint k=0;k<6u;k++)c.gate[k]=F(a+14u+k);
 for(uint k=0;k<20u;k++){c.receptor[k]=F(a+20u+2u*k);c.reserve[k]=F(a+21u+2u*k);}
 c.transmitters=B(a+60);c.refractory=B(a+61);c.fired=B(a+62);return c;}
void storecell(uint a,BNCell c){B(a)=U(c.v);B(a+1)=U(c.threshold);B(a+2)=U(c.recovery);B(a+3)=U(c.rate);B(a+4)=U(c.adaptation);B(a+5)=U(c.last_current);
 for(uint k=0;k<8u;k++)B(a+6u+k)=U(c.dendrite[k]);for(uint k=0;k<6u;k++)B(a+14u+k)=U(c.gate[k]);
 for(uint k=0;k<20u;k++){B(a+20u+2u*k)=U(c.receptor[k]);B(a+21u+2u*k)=U(c.reserve[k]);}
 B(a+60)=c.transmitters;B(a+61)=c.refractory;B(a+62)=c.fired;}
'''
main='''
void main(){uint r=gl_GlobalInvocationID.x;if(r>=30u)return;bool bad=false;float field[20],release[20],delta[20];uint mask=B(MASK+r);
 for(uint k=0;k<20u;k++){field[k]=F(FIELD+r*20u+k);release[k]=field[k];delta[k]=F(DELTA+r*20u+k);if(!finitef(field[k])||!finitef(delta[k]))bad=true;}
 for(uint i=0u;i<100u;i++){if(i*3u/10u!=r)continue;uint a=POSTCELL+i*L;BNCell c=loadcell(a);
  for(uint j=0u;j<60u;j++)if(!finiteword(B(a+j)))bad=true;
  if(c.fired!=0u&&!bad){float local[20];for(uint k=0u;k<20u;k++)local[k]=field[k];release_delta(c,local,delta,mask);for(uint k=0u;k<20u;k++)release[k]+=local[k]-field[k];}
  uint z=NATIVE_CELL+i*L;storecell(z,c);for(uint j=0u;j<60u;j++)if(!finiteword(B(z+j)))bad=true;
 }
 for(uint k=0;k<20u;k++){B(NATIVE_RELEASE+r*20u+k)=U(clip(release[k],0,1));if(!finitef(release[k]))bad=true;}
 B(NATIVE_INVALID+r)=bad?1u:0u;
}
'''
Path('src/glsl_common.inc').write_text(prefix)
Path('src/native.comp').write_text(prefix+m+'\n'+r+'\n'+main)
Path('src/original_native_extracted.txt').write_text(extract('static float mod_release')+'\n'+extract('static void release_delta'))
