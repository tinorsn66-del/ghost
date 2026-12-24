#define _POSIX_C_SOURCE 200809L
#include "r15_causal_driver.c"
#include "en_model.h"
#include "pack8.h"
#define C(x) do{if(!(x)){fprintf(stderr,"FAIL %d %s\n",__LINE__,#x);exit(1);}}while(0)
float r3_alpha=.035f,r3_decay=.985f,r3_load=1;R3Meter*r3_meter=NULL;
extern void enpack_scale_step(SNet*,const float(*)[BN_D]);
enum {P1_WIDE,P1_PACK12,P1_PACK8};
typedef struct {uint64_t changed[2],zeroed[2],signflip[2],signedzero[2],stagnant[2],satflip;double maxabs[2];} Quant;
static Quant quant;
static Pack8 lanes[N*F];static int mode;static FILE*actions;static int taskid,runseed,learnmode;
static unsigned action_count[3];
void p1_commit(int a){C(mode>=0&&mode<3);fprintf(actions,"%d,%d,%d,%d,%u,%d\n",runseed,learnmode,taskid,mode,action_count[mode]++,a);}
static void q8(SNet*s){
 C(!s->packed&&s->n==N&&s->fanout==F);
 for(unsigned p=0;p<N*F;p++){
  SSynapse *a=&s->syn[p];float w,e;uint32_t t;unsigned b,h;Pack8 old=lanes[p];
  C(pack8(a->weight,a->eligibility,a->target,a->branch,a->inhibitory,&lanes[p]));
  C(unpack8(lanes[p],&w,&e,&t,&b,&h)&&t==a->target&&b==a->branch&&h==a->inhibitory);
  float oldv[2]={a->weight,a->eligibility},newv[2]={w,e};
  for(unsigned k=0;k<2;k++){
   float prev=unhalf((old>>(16*k))&65535);
   double err=fabs((double)oldv[k]-newv[k]);if(err>quant.maxabs[k])quant.maxabs[k]=err;
   quant.changed[k]+=memcmp(&oldv[k],&newv[k],4)!=0;
   quant.zeroed[k]+=oldv[k]!=0&&newv[k]==0;quant.signflip[k]+=oldv[k]!=0&&newv[k]!=0&&!!signbit(oldv[k])!=!!signbit(newv[k]);
   quant.signedzero[k]+=oldv[k]==0&&newv[k]==0&&!!signbit(oldv[k])!=!!signbit(newv[k]);
   quant.stagnant[k]+=oldv[k]!=prev&&newv[k]==prev;
  }
  quant.satflip+=(fabsf(a->weight)>=2.999f)!=(fabsf(w)>=2.999f);a->weight=w;a->eligibility=e;
 }
}
void p1_storage_step(SNet*s,const float a[][BN_D]){
 if(mode==P1_PACK12){C(s->packed);enpack_scale_step(s,a);}
 else {C(!s->packed);en_scale_step(s,a);if(mode==P1_PACK8)q8(s);}
}
static void clone(R15*d,R15*s){Buf b={0};C(encode(s,&b));b.reading=1;b.at=0;codec(&b,d);C(b.ok&&b.at==b.len&&equal15(d,s));free(b.p);}
static void make12(SNet*s){
 C(!s->packed);PSynapse*p=calloc(N*F,sizeof *p);C(p);
 for(unsigned k=0;k<N*F;k++){SSynapse*a=&s->syn[k];p[k].weight=a->weight;p[k].eligibility=a->eligibility;p[k].route=route_make(a->target,a->branch,a->inhibitory);}
 free(s->syn);s->syn=NULL;s->psyn=p;s->packed=1;C(scale_valid(s));
}
static R15 aswide(R15*r){R15 q=*r;if(q.net.packed){q.net.syn=calloc(N*F,sizeof *q.net.syn);C(q.net.syn);for(unsigned p=0;p<N*F;p++)q.net.syn[p]=scale_synapse(&r->net,p);q.net.packed=0;q.net.psyn=NULL;}return q;}
static void dropview(R15*r,R15*q){if(r->net.packed)free(q->net.syn);}
static void scratch(SNet*a,SNet*b){
 C(!memcmp(a->drive,b->drive,N*sizeof *a->drive)&&!memcmp(a->input,b->input,N*sizeof *a->input)&&!memcmp(a->plastic,b->plastic,N*sizeof *a->plastic)&&!memcmp(a->prev,b->prev,N)&&!memcmp(a->delta,b->delta,30*sizeof *a->delta)&&!memcmp(a->base,b->base,30*sizeof *a->base)&&!memcmp(a->release,b->release,30*sizeof *a->release)&&!memcmp(a->mask,b->mask,30*sizeof *a->mask));
}
static void exact(R15*a,R15*b,ENState*x,ENState*y){C(scale_equal(&a->net,&b->net));scratch(&a->net,&b->net);C(!memcmp(x,y,sizeof *x));R15 q=aswide(b);C(equal15(a,&q));dropview(b,&q);}
static void loaden(ENState*e,const char*path){FILE*f=fopen(path,"rb");uint64_t h;C(f&&fread(&h,8,1,f)==1&&fread(e,sizeof *e,1,f)==1&&fgetc(f)==EOF&&fclose(f)==0);C(h==digest(e,sizeof *e)&&e->magic==0x454e5231&&e->mask==EN_ALL);}
static void savecheck(R15*r,ENState*e,const char*stem){char p[256];R15 v=aswide(r),x={0};snprintf(p,sizeof p,"logs/%s.bin",stem);C(save15(&v,p)&&load15(&x,p)&&equal15(&v,&x));dropview(r,&v);scale_free(&x.net);
 snprintf(p,sizeof p,"logs/%s.en",stem);FILE*f=fopen(p,"wb");uint64_t h=digest(e,sizeof *e);C(f&&fwrite(&h,8,1,f)==1&&fwrite(e,sizeof *e,1,f)==1&&fclose(f)==0);ENState y;loaden(&y,p);C(!memcmp(e,&y,sizeof y));
}
static unsigned spikes(R15*r){unsigned n=0;for(unsigned i=0;i<N;i++)n+=r->net.cell[i].fired;return n;}
typedef struct {double absw,abse,relw,rele,chem;uint64_t zeroW,zeroE,signW,signE,sat,compare_ticks,spike_diff;} Diff;
static void compare(R15*a,R15*b,Diff*d){
 d->compare_ticks++;d->spike_diff+=spikes(a)!=spikes(b);
 for(unsigned p=0;p<N*F;p++){
 SSynapse x=a->net.syn[p],y=b->net.syn[p];
 C(x.target==y.target&&x.branch==y.branch&&x.inhibitory==y.inhibitory);
 double w=fabs((double)x.weight-y.weight),e=fabs((double)x.eligibility-y.eligibility);
 if(w>d->absw)d->absw=w;if(e>d->abse)d->abse=e;
 if(fabsf(x.weight)>=.01f&&w/fabsf(x.weight)>d->relw)d->relw=w/fabsf(x.weight);
 if(fabsf(x.eligibility)>=.01f&&e/fabsf(x.eligibility)>d->rele)d->rele=e/fabsf(x.eligibility);
 d->zeroW+=x.weight!=0&&y.weight==0;d->zeroE+=x.eligibility!=0&&y.eligibility==0;
 d->signW+=x.weight!=0&&y.weight!=0&&!!signbit(x.weight)!=!!signbit(y.weight);
 d->signE+=x.eligibility!=0&&y.eligibility!=0&&!!signbit(x.eligibility)!=!!signbit(y.eligibility);
 d->sat+=(fabsf(x.weight)>=2.999f)!=(fabsf(y.weight)>=2.999f);
 }
 for(unsigned i=0;i<30;i++)for(unsigned k=0;k<20;k++){double z=fabs((double)a->net.field[i][k]-b->net.field[i][k]);if(z>d->chem)d->chem=z;}
}
static float p1clip(float x,float lo,float hi){return x<lo?lo:x>hi?hi:x;}
static void pack_unit(void){
 unsigned finite=0,ties=0;
 for(unsigned h=0;h<65536;h++){float x=unhalf(h);if(isfinite(x)){C(half(x)==h);finite++;}}
 for(unsigned h=0;h<0x7bff;h++){float a=unhalf(h),b=unhalf(h+1);float mid=(a+b)*.5f;C(half(mid)==(h&1?h+1:h));C(half(-mid)==((h&1?h+1:h)|0x8000));ties+=2;}
 for(unsigned t=0;t<100000;t++)for(unsigned br=0;br<8;br++)for(unsigned inh=0;inh<2;inh++){
  Pack8 p;float w,e;uint32_t id;unsigned b,i;C(pack8(inh?-3.f:3.f,-1.f,t,br,inh,&p)&&unpack8(p,&w,&e,&id,&b,&i));C(id==t&&b==br&&i==inh&&w==(inh?-3.f:3.f)&&e==-1.f);
 }
 Pack8 p=0;C(!pack8(NAN,0,0,0,0,&p)&&!pack8(0,INFINITY,0,0,0,&p)&&!pack8(0,0,100000,0,0,&p)&&!pack8(-1,0,0,0,0,&p)&&!pack8(0,2,0,0,0,&p));
 float w,e;uint32_t t;unsigned b,i;C(!unpack8(UINT64_C(1)<<53,&w,&e,&t,&b,&i));
 FILE*f=fopen("logs/half_units.csv","w");C(f);fprintf(f,"input,encoded_hex,decoded,abs_error,nonzero_to_zero,negative_sign\n");
 for(int exp=-32;exp<=1;exp++)for(int s=-1;s<=1;s+=2){float x=ldexpf((float)s,exp);uint16_t h=half(x);float q=unhalf(h);fprintf(f,"%.9g,%04x,%.9g,%.9g,%d,%d\n",x,h,q,fabsf(x-q),x!=0&&q==0,!!signbit(q));}fclose(f);
 printf("UNIT_PASS finite=%u midpoint_ties=%u route_cases=1600000 invalid_reject=6\n",finite,ties);
 /* Straight recurrence under native .035/.985, no artificial task answer. */
 f=fopen("logs/repeated_rule.csv","w");C(f);fprintf(f,"case,tick,ref_w,half_w,ref_e,half_e,ref_dw,half_dw\n");
 for(unsigned c=0;c<8;c++){float w=c&1?-1.f:1.f,hw=w,e=c&2?1e-5f:.2f,he=unhalf(half(e));float g=c&4?.1f:.01f;
  for(unsigned k=1;k<=1024;k++){float old=w,hold=hw;e=.985f*e;float hen=.985f*he;w=p1clip(w+.035f*g*e,c&1?-3:0,c&1?0:3);hw=unhalf(half(p1clip(hw+.035f*g*hen,c&1?-3:0,c&1?0:3)));he=unhalf(half(hen));fprintf(f,"%u,%u,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g\n",c,k,w,hw,e,he,w-old,hw-hold);}
 }fclose(f);
}
int p1_main(void){
 unsigned fp=bn_fp_enter();pack_unit();actions=fopen("logs/actions.csv","w");FILE*f=fopen("logs/summary.csv","w");C(actions&&f);
 fprintf(actions,"seed,learning,task,layout,action_index,action\n");
 fprintf(f,"seed,learning,task,wide_ticks,half_ticks,wide_success,half_success,wide_stop,half_stop,wide_outcome,half_outcome,wide_spikes,half_spikes,wide_last_action,half_last_action,compare_points,max_abs_w,max_abs_e,max_rel_w,max_rel_e,max_chem,ref_nonzero_half_zero_w,ref_nonzero_half_zero_e,sign_diff_w,sign_diff_e,sat_diff,spike_count_diff_ticks,round_w,round_e,underflow_w,underflow_e,stagnation_w,stagnation_e,sat_round,signedzero_w,signedzero_e,roundsign_w,roundsign_e\n");
 for(runseed=0;runseed<2;runseed++)for(learnmode=0;learnmode<2;learnmode++){
  R15 r[3]={{0}};ENState e[3];char path[256],stem[120];snprintf(path,sizeof path,"inputs/s%d.bin",runseed);C(load15(&r[0],path));snprintf(path,sizeof path,"inputs/s%d.en",runseed);loaden(&e[0],path);
  clone(&r[1],&r[0]);clone(&r[2],&r[0]);e[1]=e[0];e[2]=e[0];make12(&r[1].net);
  exact(&r[0],&r[1],&e[0],&e[1]);memset(&quant,0,sizeof quant);memset(lanes,0,sizeof lanes);q8(&r[2].net);
  en_dispatch=1;en_events=NULL;uint64_t sp[3]={0};Diff d={0};compare(&r[0],&r[2],&d);
  for(unsigned k=0;k<256;k++){
   for(mode=0;mode<3;mode++){r[mode].net.learning=learnmode;en_state=&e[mode];p1_storage_step(&r[mode].net,NULL);sp[mode]+=spikes(&r[mode]);}
   exact(&r[0],&r[1],&e[0],&e[1]);compare(&r[0],&r[2],&d);
  }
  fprintf(f,"%d,%d,-1,256,256,0,0,0,0,0,0,%lu,%lu,-1,-1,%lu,%.17g,%.17g,%.17g,%.17g,%.17g,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu\n",runseed,learnmode,sp[0],sp[2],d.compare_ticks,d.absw,d.abse,d.relw,d.rele,d.chem,d.zeroW,d.zeroE,d.signW,d.signE,d.sat,d.spike_diff,quant.changed[0],quant.changed[1],quant.zeroed[0],quant.zeroed[1],quant.stagnant[0],quant.stagnant[1],quant.satflip,quant.signedzero[0],quant.signedzero[1],quant.signflip[0],quant.signflip[1]);
  for(mode=0;mode<3;mode++){r[mode].seed=490701+709*runseed;r[mode].arm=learnmode?FULL:LOCKED;r[mode].previous=phys_digest(&r[mode].net);}
  for(taskid=0;taskid<8;taskid++){
   unsigned ix=(unsigned[]){0,1,6,7,8,9,11,12}[taskid];
   memset(action_count,0,sizeof action_count);memset(&quant,0,sizeof quant);memset(&d,0,sizeof d);
   for(mode=0;mode<3;mode++)begin_task(&r[mode],0,ix);
   while(r[0].phase!=R15_DONE||r[2].phase!=R15_DONE){
    C((r[0].phase==R15_DONE)==(r[1].phase==R15_DONE));
    int aligned=r[0].phase!=R15_DONE&&r[2].phase!=R15_DONE;
    for(mode=0;mode<3;mode++)if(r[mode].phase!=R15_DONE){en_state=&e[mode];tick15(&r[mode]);}
    exact(&r[0],&r[1],&e[0],&e[1]);if(aligned)compare(&r[0],&r[2],&d);
   }
   compare(&r[0],&r[2],&d);
   fprintf(f,"%d,%d,%d,%u,%u,%u,%u,%u,%u,%d,%d,%u,%u,%d,%d,%lu,%.17g,%.17g,%.17g,%.17g,%.17g,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%lu\n",runseed,learnmode,taskid,r[0].trace.ticks,r[2].trace.ticks,r[0].score.success,r[2].score.success,r[0].score.stop,r[2].score.stop,r[0].outcome,r[2].outcome,r[0].trace.spikes,r[2].trace.spikes,r[0].decision.action,r[2].decision.action,d.compare_ticks,d.absw,d.abse,d.relw,d.rele,d.chem,d.zeroW,d.zeroE,d.signW,d.signE,d.sat,d.spike_diff,quant.changed[0],quant.changed[1],quant.zeroed[0],quant.zeroed[1],quant.stagnant[0],quant.stagnant[1],quant.satflip,quant.signedzero[0],quant.signedzero[1],quant.signflip[0],quant.signflip[1]);
   fflush(f);fflush(actions);
  }
  for(mode=0;mode<3;mode++){snprintf(stem,sizeof stem,"s%d-l%d-layout%d-end",runseed,learnmode,mode);savecheck(&r[mode],&e[mode],stem);scale_free(&r[mode].net);}
  printf("COURSE_DONE seed=%d learning=%d\n",runseed,learnmode);fflush(stdout);
 }
 fclose(f);fclose(actions);bn_fp_leave(fp);puts("P1_EXECUTION_COMPLETE");return 0;
}
int main(void){
 unsigned fp=bn_fp_enter();en_dispatch=1;en_events=NULL;
 for(unsigned si=0;si<2;si++)for(unsigned li=0;li<2;li++){
  R15 a={0},b={0},c={0},d={0};ENState ea,eb,ec,ed;char path[256];
  snprintf(path,sizeof path,"logs/s%u-l%u-layout0-end.bin",si,li);C(load15(&a,path));
  snprintf(path,sizeof path,"logs/s%u-l%u-layout1-end.bin",si,li);C(load15(&b,path));
  snprintf(path,sizeof path,"logs/s%u-l%u-layout2-end.bin",si,li);C(load15(&c,path)&&load15(&d,path));
  snprintf(path,sizeof path,"logs/s%u-l%u-layout0-end.en",si,li);loaden(&ea,path);
  snprintf(path,sizeof path,"logs/s%u-l%u-layout1-end.en",si,li);loaden(&eb,path);
  snprintf(path,sizeof path,"logs/s%u-l%u-layout2-end.en",si,li);loaden(&ec,path);ed=ec;
  make12(&b.net);exact(&a,&b,&ea,&eb);memset(lanes,0,sizeof lanes);q8(&c.net);C(equal15(&c,&d));
  for(unsigned k=0;k<64;k++){
    mode=P1_WIDE;en_state=&ea;p1_storage_step(&a.net,NULL);
    mode=P1_PACK12;en_state=&eb;p1_storage_step(&b.net,NULL);
    exact(&a,&b,&ea,&eb);
    mode=P1_PACK8;en_state=&ec;p1_storage_step(&c.net,NULL);
    mode=P1_PACK8;en_state=&ed;p1_storage_step(&d.net,NULL);
    C(equal15(&c,&d)&&!memcmp(&ec,&ed,sizeof ec));scratch(&c.net,&d.net);
  }
  printf("RESTORE_CONTINUATION_PASS s%u learning%u ticks64 each, packed12 logical and scratch exact, packed8 deterministic own-state\n",si,li);
  scale_free(&a.net);scale_free(&b.net);scale_free(&c.net);scale_free(&d.net);
 }
 bn_fp_leave(fp);return 0;
}
