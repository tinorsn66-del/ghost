#pragma OPENCL FP_CONTRACT OFF
#define FIRE 0
#define W 100
#define E 10000
#define ROUTE 19900
#define TRACE 29800
#define H 29900
#define FIELD 30700
#define REC 31300
#define PLASTIC 31400
#define IX 31500
#define OFF 41400
#define BASE 42201
#define DECAY 42221
#define STRESS 42241
#define OUT_DRIVE 46337
#define OUT_H 47137
#define OUT_PHI 47937
#define OUT_W 48737
#define OUT_E 58637
#define OUT_FIELD 68537
#define OUT_STRESS 69137
#define WORDS 73233
#define N 100
#define S 9900
#define D 800
#define C 600
#define Q 4096
#define ITEMS 9900

#define B(i) b[i]
#define F(i) as_float(B(i))
#define U(f) as_uint(f)
#define ABS(f) fabs(f)
#define PRECISE
/* One work item per branch, slot, field location or diagnostic value. */
float clipx(float x,float lo,float hi){return x<lo?lo:x>hi?hi:x;}
__kernel void fixture(__global uint* b){uint id=get_global_id(0);
 if(id<D){
  PRECISE float acc=0.0f;
  for(uint j=B(OFF+id);j<B(OFF+id+1);j++){
   uint p=B(IX+j); if(B(FIRE+p/99u)!=0u)acc+=F(W+p);
  }
  PRECISE float h=clipx(.70f*F(H+id)+acc,-12.f,12.f);
  PRECISE float phi=h==0.f?h:h/(1.f+.12f*ABS(h));
  B(OUT_DRIVE+id)=U(acc);B(OUT_H+id)=U(h);B(OUT_PHI+id)=U(phi);
 }
 if(id<S){
  uint src=id/99u, route=B(ROUTE+id),t=route&131071u,inh=(route>>20)&1u;
  bool pre=B(FIRE+src)!=0u,post=B(FIRE+t)!=0u;
  PRECISE float trace=.90f*F(TRACE+src)+(pre?.1f:0.f);
  PRECISE float e=clipx(.985f*F(E+id)+(post?.15f*trace:0.f)-(pre&&!post?.012f:0.f),-1.f,1.f);
  PRECISE float da=F(FIELD+(t*3u/10u)*20u+5u)-.25f;
  PRECISE float g=da>.045f?da-.045f:da<-.045f?da+.045f:0.f;
  PRECISE float gain=F(REC+t)*(1.f+.25f*F(PLASTIC+t));
  PRECISE float delta=.035f*g*gain*e;
  PRECISE float w=clipx(F(W+id)+delta,inh!=0u?-3.f:0.f,inh!=0u?0.f:3.f);
  B(OUT_W+id)=U(w);B(OUT_E+id)=U(e);
 }
 if(id<C){
  uint r=id/20u,k=id%20u;
  PRECISE float x=F(FIELD+id),delta=0.f;
  if(r>0u)delta+=.025f*(F(FIELD+id-20u)-x);
  if(r+1u<30u)delta+=.025f*(F(FIELD+id+20u)-x);
  PRECISE float v=x+delta;
  PRECISE float dec=F(BASE+k)+(v-F(BASE+k))*F(DECAY+k);
  B(OUT_FIELD+id)=U(dec);
 }
 if(id<Q){
  PRECISE float x=F(STRESS+id);
  PRECISE float y=x==0.f?x:x/(1.f+.12f*ABS(x));
  B(OUT_STRESS+id)=U(y);
 }
}
