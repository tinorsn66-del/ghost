#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <xmmintrin.h>
#include "layout.h"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"FAIL %d %s\n",__LINE__,#c);return 1;}}while(0)
static float f(uint32_t x){float y;memcpy(&y,&x,4);return y;}
static uint32_t u(float x){uint32_t y;memcpy(&y,&x,4);return y;}
static float clipx(float x,float lo,float hi){return x<lo?lo:x>hi?hi:x;}
int main(int argc,char**argv){
 CHECK(argc==3);uint32_t*b=calloc(WORDS,4);CHECK(b);FILE*in=fopen(argv[1],"rb");CHECK(in&&fread(b,4,WORDS,in)==WORDS&&fgetc(in)==EOF&&fclose(in)==0);
 unsigned old=_mm_getcsr();_mm_setcsr(old&~0x8040u);
 float drive[D]={0};
 for(unsigned source=0;source<N;source++)if(b[FIRE+source])for(unsigned p=source*99;p<(source+1)*99;p++){
  uint32_t route=b[ROUTE+p];unsigned t=route&131071u,br=(route>>17)&7u;CHECK(t<N);drive[t*8+br]+=f(b[W+p]);
 }
 for(unsigned i=0;i<D;i++){float h=clipx(.70f*f(b[H+i])+drive[i],-12,12);float phi=h==0?h:h/(1+.12f*fabsf(h));b[OUT_DRIVE+i]=u(drive[i]);b[OUT_H+i]=u(h);b[OUT_PHI+i]=u(phi);}
 for(unsigned source=0;source<N;source++){int pre=b[FIRE+source];float trace=.90f*f(b[TRACE+source])+(pre?.1f:0);
  for(unsigned p=source*99;p<(source+1)*99;p++){uint32_t route=b[ROUTE+p];unsigned t=route&131071u,inh=(route>>20)&1u;int post=b[FIRE+t];
   float e=clipx(.985f*f(b[E+p])+(post?.15f*trace:0)-(pre&&!post?.012f:0),-1,1);
   const float da=f(b[FIELD+(t*3u/10u)*20u+5u])-.25f;
   const float g=da>.045f?da-.045f:da<-.045f?da+.045f:0.0f;
   const float gain=f(b[REC+t])*(1.f+.25f*f(b[PLASTIC+t]));
   float delta=.035f*g*gain*e;float w=clipx(f(b[W+p])+delta,inh?-3:0,inh?0:3);
   b[OUT_W+p]=u(w);b[OUT_E+p]=u(e);
  }
 }
 for(unsigned r=0;r<30;r++)for(unsigned k=0;k<20;k++){unsigned i=r*20+k;float x=f(b[FIELD+i]),d=0;if(r)d+=.025f*(f(b[FIELD+i-20])-x);if(r+1<30)d+=.025f*(f(b[FIELD+i+20])-x);float v=x+d;b[OUT_FIELD+i]=u(f(b[BASE+k])+(v-f(b[BASE+k]))*f(b[DECAY+k]));}
 for(unsigned i=0;i<Q;i++){float x=f(b[STRESS+i]);b[OUT_STRESS+i]=u(x==0?x:x/(1+.12f*fabsf(x)));}
 _mm_setcsr(old);FILE*out=fopen(argv[2],"wb");CHECK(out&&fwrite(b,4,WORDS,out)==WORDS&&fclose(out)==0);free(b);return 0;
}
