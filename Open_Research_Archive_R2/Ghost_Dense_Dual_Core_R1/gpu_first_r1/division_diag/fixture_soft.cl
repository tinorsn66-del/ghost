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
#define FROM(u) as_float(u)
/* Integer restoring division for finite binary32 operands under CPU FTZ/DAZ.
   mantissa normalized A/B in [1,2), remainder <B, 2*remainder <2^25,
   hence 32-bit exact; 23 quotient fraction digits plus remainder for RNE.
   e=-127 requires rounding on the subnormal grid then FTZ unless reaches min normal.
   NaN/Inf input fallback unverified; no such operands in finite diagnostic. */
uint softdivbits(uint ua,uint ub){
 uint sa=(ua^ub)&0x80000000u;
 uint ea=(ua>>23)&255u,eb=(ub>>23)&255u;
 if(ea==255u||eb==255u)return U(FROM(ua)/FROM(ub));
 if(eb==0u){if(ea==0u)return 0xffc00000u;return sa|0x7f800000u;}
 if(ea==0u)return sa;
 uint a=(ua&0x7fffffu)|0x800000u,b=(ub&0x7fffffu)|0x800000u;
 int ex=(int)ea-(int)eb;
 if(a<b){a<<=1;ex--;}
 if(ex>127)return sa|0x7f800000u;
 if(ex<-127)return sa;
 int n=ex==-127?22:23;
 uint q=1u,rem=a-b;
 for(int k=0;k<n;k++){rem<<=1;q<<=1;if(rem>=b){rem-=b;q|=1u;}}
 uint twice=rem<<1;
 if(twice>b||(twice==b&&(q&1u)!=0u))q++;
 if(ex==-127)return sa|(q==0x800000u?0x00800000u:0u);
 if(q==0x1000000u){q>>=1;ex++;if(ex>127)return sa|0x7f800000u;}
 return sa|((uint)(ex+127)<<23)|(q&0x7fffffu);
}
float softdivide(float a,float b){return FROM(softdivbits(U(a),U(b)));}
/* One work item per branch, slot, field location or diagnostic value. */
float clipx(float x,float lo,float hi){return x<lo?lo:x>hi?hi:x;}
__kernel void fixture(__global uint* b){uint id=get_global_id(0);
 if(id<D){
  PRECISE float acc=0.0f;
  for(uint j=B(OFF+id);j<B(OFF+id+1);j++){
   uint p=B(IX+j); if(B(FIRE+p/99u)!=0u)acc+=F(W+p);
  }
  PRECISE float h=clipx(.70f*F(H+id)+acc,-12.f,12.f);
  PRECISE float phi=h==0.f?h:softdivide(h,1.f+.12f*ABS(h));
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
  PRECISE float y=x==0.f?x:softdivide(x,1.f+.12f*ABS(x));
  B(OUT_STRESS+id)=U(y);
 }
}
