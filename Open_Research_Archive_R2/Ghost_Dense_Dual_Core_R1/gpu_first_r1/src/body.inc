/* One work item per branch, slot, field location or diagnostic value. */
float clipx(float x,float lo,float hi){return x<lo?lo:x>hi?hi:x;}
void run(uint id){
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
