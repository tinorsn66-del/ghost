from pathlib import Path
import re
s=Path('src/optimized.c').read_text()
def extract(name):
 start=s.index(name);b=s.index('{',start);d=1;j=b+1
 while d:
  d+=(s[j]=='{')-(s[j]=='}');j+=1
 return s[start:j]
mc=extract('static BNMod mod_cell')
mp=extract('static float mod_plastic')
cell=extract('static void cell_step_delta')
def mode(x):
 return re.sub(r'#ifdef BN_MASK\n.*?#else\n(.*?)#endif',r'\1',x,flags=re.S)
def common(x):
 x=x.replace('static ','').replace('const ','').replace('BNCell *c','BNCell c').replace('uint32_t','uint').replace('unsigned ','uint ').replace('c->','c.')
 x=x.replace('BNMod m={{0}};','BNMod m;for(uint j=0u;j<6u;j++)m.effect[j]=0.f;')
 x=re.sub(r'if\(mask&\(1u<<(\d+)\)\)',r'if((mask&(1u<<\1))!=0u)',x)
 return x
mc=common(mode(mc));mp=common(mode(mp));cell=common(cell)
cell=cell.replace('void cell_step_delta(BNCell c','void cell_step_delta(inout BNCell c')
cell=cell.replace('if(c.refractory){','if(c.refractory!=0u){').replace('while(expressed){','while(expressed!=0u){')
cell=cell.replace('(uint16_t)clip(3+2*m.effect[RECOVERY],1,5)','uint(clip(3+2*m.effect[RECOVERY],1,5))')
cell=cell.replace('(unsigned)__builtin_ctz(expressed)','uint(findLSB(expressed))').replace('(float)c.gate[3]','c.gate[3]').replace('(float)c.rate','c.rate').replace('(float)c.recovery','c.recovery').replace('(float)c.fired','float(c.fired)')
cell=cell.replace('((UINT32_C(1)<<BN_C)-1)','((1u<<BN_C)-1u)').replace('c.transmitters & ((1u','c.transmitters & ((1u')
cell=cell.replace('c.dendrite[k]/(1+.12f*fabsf(c.dendrite[k]))','softdivide(c.dendrite[k],1+.12f*abs(c.dendrite[k]))')
for expr,num,den in [('(v+65)/30','v+65','30.f'),('(-v-38)/35','-v-38','35.f'),('(v+70)/45','v+70','45.f'),('(v+55)/40','v+55','40.f'),('(-v-55)/35','-v-55','35.f')]:
 assert cell.count(expr)==1;cell=cell.replace(expr,f'softdivide({num},{den})')
assert '/(' not in cell and not re.search(r'/\d',cell),cell
soft=Path('src/softdiv.inc').read_text()
soft=soft.replace('if(ea==255u||eb==255u)return U(FROM(ua)/FROM(ub));','if(ea==255u||eb==255u){invalid_div=true;return 0u;}').replace('if(eb==0u){if(ea==0u)return 0xffc00000u;return sa|0x7f800000u;}','if(eb==0u){invalid_div=true;return 0u;}')
prefix='''#version 450
#extension GL_GOOGLE_include_directive : require
#include "cell_layout.h"
layout(local_size_x=64) in;
layout(set=0,binding=0,std430) buffer Data {uint b[];} data;
#define B(i) data.b[i]
#define F(i) uintBitsToFloat(B(i))
#define U(f) floatBitsToUint(f)
#define FROM(u) uintBitsToFloat(u)
#define BN_D 8
#define BN_C 20
#define BN_EFFECTS 6
#define EXC 0
#define INH 1
#define PLASTIC 2
#define THRESH 3
#define RECOVERY 4
#define RELEASE 5
struct BNCell{float v;float threshold;float recovery;float rate;float adaptation;float last_current;float dendrite[8];float gate[6];float receptor[20];float reserve[20];uint transmitters;uint refractory;uint fired;};
struct BNMod {float effect[6];};
float clip(float x,float lo,float hi){return x<lo?lo:x>hi?hi:x;}
float relax(float x,float target,float alpha){return x+alpha*(target-x);}
#define bn_read_receptor(c,k) c.receptor[k]
#define bn_read_reserve(c,k) c.reserve[k]
#define bn_write_receptor(c,k,v) c.receptor[k]=(v)
#define bn_write_reserve(c,k,v) c.reserve[k]=(v)
bool invalid_div=false;
const float baseline[20]=float[20](.35,.40,.20,.30,.15,.25,.50,.15,.15,.15,.20,.15,.10,.10,.10,.25,.10,.10,.20,.10);
'''
main='''
bool finiteword(uint x){return ((x>>23)&255u)!=255u;}
void main(){
 uint i=gl_GlobalInvocationID.x;if(i>=100u)return;uint a=CELL+i*L,r=i*3u/10u;
 BNCell c;c.v=F(a);c.threshold=F(a+1);c.recovery=F(a+2);c.rate=F(a+3);c.adaptation=F(a+4);c.last_current=F(a+5);
 for(uint k=0;k<8u;k++)c.dendrite[k]=F(a+6u+k);
 for(uint k=0;k<6u;k++)c.gate[k]=F(a+14u+k);
 for(uint k=0;k<20u;k++){c.receptor[k]=F(a+20u+2u*k);c.reserve[k]=F(a+21u+2u*k);}
 c.transmitters=B(a+60);c.refractory=B(a+61);c.fired=B(a+62);
 for(uint k=0;k<60u;k++)if(!finiteword(B(a+k)))invalid_div=true;
 float drive[8],delta[20],base[20];uint mask=0u;
 for(uint k=0;k<8u;k++){drive[k]=F(DRIVE+i*8u+k);if(!finiteword(U(drive[k])))invalid_div=true;}
 for(uint k=0;k<20u;k++){float field=F(FIELD+r*20u+k);if(!finiteword(U(field)))invalid_div=true;delta[k]=field-baseline[k];if(delta[k]!=0.f)mask|=1u<<k;base[k]=1.f-.6f*delta[k];}
 if(i==0u||((i-1u)*3u/10u)!=r){for(uint k=0;k<20u;k++){B(OUT_DELTA+r*20u+k)=U(delta[k]);B(OUT_BASE+r*20u+k)=U(base[k]);}B(OUT_MASK+r)=mask;}
 if(!invalid_div)cell_step_delta(c,drive,delta,base,mask);
 if(invalid_div){B(OUT_INVALID+i)=1u;return;}
 a=OUT_CELL+i*L;
 B(a)=U(c.v);B(a+1)=U(c.threshold);B(a+2)=U(c.recovery);B(a+3)=U(c.rate);B(a+4)=U(c.adaptation);B(a+5)=U(c.last_current);
 for(uint k=0;k<8u;k++)B(a+6u+k)=U(c.dendrite[k]);
 for(uint k=0;k<6u;k++)B(a+14u+k)=U(c.gate[k]);
 for(uint k=0;k<20u;k++){B(a+20u+2u*k)=U(c.receptor[k]);B(a+21u+2u*k)=U(c.reserve[k]);}
 B(a+60)=c.transmitters;B(a+61)=c.refractory;B(a+62)=c.fired;
 float pl=mod_plastic(c,delta,mask);B(OUT_PLASTIC+i)=U(pl);
 for(uint k=0;k<60u;k++)if(!finiteword(B(a+k)))invalid_div=true;
 if(!finiteword(U(pl)))invalid_div=true;
 B(OUT_INVALID+i)=invalid_div?1u:0u;
}
'''
Path('src/cell.comp').write_text(prefix+soft+'\n'+mc+'\n'+mp+'\n'+cell+'\n'+main)
Path('src/original_extracted.c.txt').write_text(extract('static BNMod mod_cell')+'\n'+extract('static float mod_plastic')+'\n'+extract('static void cell_step_delta')+'\n')
