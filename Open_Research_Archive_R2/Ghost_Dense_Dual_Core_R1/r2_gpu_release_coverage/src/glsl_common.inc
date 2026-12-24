#version 450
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
