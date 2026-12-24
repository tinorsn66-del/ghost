#define _POSIX_C_SOURCE 200809L
#include "r15_causal_driver.c"
#include "en_model.h"
#include <time.h>
#include <sys/resource.h>
#define C(x) do{if(!(x)){fprintf(stderr,"FAIL %d %s\n",__LINE__,#x);exit(1);}}while(0)
float r3_alpha=.035f,r3_decay=.985f,r3_load=1;R3Meter*r3_meter=NULL;
extern void enpack_scale_step(SNet*,const float(*)[BN_D]);
extern void en11_scale_step(SNet*,const float(*)[BN_D]);
extern void ensoa21_scale_step(SNet*,const float(*)[BN_D]);
extern void ensoarow_scale_step(SNet*,const float(*)[BN_D]);
static unsigned mode,rootid,learnmode,taskid;static FILE*acts;
static unsigned action_count[5];static int last[5][64];
void p1_commit(int a){C(mode<5&&action_count[mode]<64);last[mode][action_count[mode]]=a;if(acts)fprintf(acts,"%u,%u,%u,%u,%u,%d\n",rootid,learnmode,taskid,mode,action_count[mode],a);action_count[mode]++;}
void p1_storage_step(SNet*s,const float a[][BN_D]){
 if(s->packed==4)ensoarow_scale_step(s,a);else if(s->packed==3)ensoa21_scale_step(s,a);else if(s->packed==2)en11_scale_step(s,a);else if(s->packed==1)enpack_scale_step(s,a);else en_scale_step(s,a);
}
static void clone(R15*d,R15*s){Buf b={0};C(encode(s,&b));b.reading=1;b.at=0;codec(&b,d);C(b.ok&&b.at==b.len&&equal15(d,s));free(b.p);}
static void convert(SNet*s,unsigned layout){
 C(!s->packed&&layout>=1&&layout<=4);
 if(layout>=3){C(soa_convert(s,layout));return;}
 if(layout==1){s->psyn=calloc(N*F,sizeof *s->psyn);C(s->psyn);}
 else{s->p11=calloc(N*F,sizeof *s->p11);C(s->p11);}
 for(unsigned k=0;k<N*F;k++){SSynapse*a=&s->syn[k];PSynapse p={a->weight,a->eligibility,route_make(a->target,a->branch,a->inhibitory)};
  if(layout==1)s->psyn[k]=p;else C(p11_write(&s->p11[k],&p));}
 free(s->syn);s->syn=NULL;s->packed=layout;C(scale_valid(s));
}
static R15 aswide(R15*r){R15 q=*r;if(q.net.packed){q.net.syn=calloc(N*F,sizeof *q.net.syn);C(q.net.syn);for(unsigned p=0;p<N*F;p++)q.net.syn[p]=scale_synapse(&r->net,p);q.net.packed=0;q.net.psyn=NULL;q.net.p11=NULL;q.net.sw=q.net.se=NULL;q.net.sr=NULL;q.net.srow=NULL;q.net.route_bytes=0;}return q;}
static void dropview(R15*r,R15*q){if(r->net.packed)free(q->net.syn);}
static void scratch(SNet*a,SNet*b){
 C(!memcmp(a->drive,b->drive,N*sizeof *a->drive)&&!memcmp(a->input,b->input,N*sizeof *a->input)&&!memcmp(a->plastic,b->plastic,N*sizeof *a->plastic)&&!memcmp(a->prev,b->prev,N)&&!memcmp(a->delta,b->delta,30*sizeof *a->delta)&&!memcmp(a->base,b->base,30*sizeof *a->base)&&!memcmp(a->release,b->release,30*sizeof *a->release)&&!memcmp(a->mask,b->mask,30*sizeof *a->mask));
}
static void exact(R15*a,R15*b,ENState*x,ENState*y){C(scale_equal(&a->net,&b->net));scratch(&a->net,&b->net);C(!memcmp(x,y,sizeof *x));R15 q=aswide(b);C(equal15(a,&q));dropview(b,&q);}
static void loaden(ENState*e,const char*path){FILE*f=fopen(path,"rb");uint64_t h;C(f&&fread(&h,8,1,f)==1&&fread(e,sizeof *e,1,f)==1&&fgetc(f)==EOF&&fclose(f)==0);C(h==digest(e,sizeof *e)&&e->magic==0x454e5231&&e->mask==EN_ALL);}
static void paths(char *bin,char*en,const char*stem){snprintf(bin,256,"%s.bin",stem);snprintf(en,256,"%s.en",stem);}
static void source(R15*r,ENState*e,unsigned root){char stem[128],bin[256],en[256];snprintf(stem,sizeof stem,"inputs/%s-s%u",root<2?"native":"locked",root%2);paths(bin,en,stem);C(load15(r,bin));loaden(e,en);}
static size_t payload(SNet*s){return s->packed>=3?soa_payload(s):N*F*scale_synapse_bytes(s);}
static void segments(SNet*s,void*ptr[4],size_t sz[4],unsigned *n){
 *n=1;if(s->packed<3){ptr[0]=s->packed==2?(void*)s->p11:(void*)s->psyn;sz[0]=payload(s);return;}
 ptr[0]=s->sw;ptr[1]=s->se;ptr[2]=s->sr;ptr[3]=s->srow;sz[0]=sz[1]=N*F*4;sz[2]=s->route_bytes;sz[3]=N*sizeof(SoARow);*n=s->packed==4?4:3;
}
static void physical(SNet*s,const char*stem,int reading){
 char p[256];snprintf(p,sizeof p,"%s.slots",stem);FILE*f=fopen(p,reading?"rb":"wb");C(f);
 void*ptr[4];size_t sz[4];unsigned n;segments(s,ptr,sz,&n);
 for(unsigned k=0;k<n;k++){
  if(reading){uint64_t expected=digest(ptr[k],sz[k]);memset(ptr[k],0,sz[k]);C(fread(ptr[k],1,sz[k],f)==sz[k]&&digest(ptr[k],sz[k])==expected);}
  else C(fwrite(ptr[k],1,sz[k],f)==sz[k]);
 }
 if(reading)C(fgetc(f)==EOF&&scale_valid(s));C(fclose(f)==0);
}
static void savecheck(R15*r,ENState*e,const char*stem){
 char bin[256],en[256];R15 v=aswide(r),x={0};paths(bin,en,stem);
 C(save15(&v,bin)&&load15(&x,bin)&&equal15(&v,&x));dropview(r,&v);
 FILE*f=fopen(en,"wb");uint64_t h=digest(e,sizeof *e);C(f&&fwrite(&h,8,1,f)==1&&fwrite(e,sizeof *e,1,f)==1&&fclose(f)==0);ENState y;loaden(&y,en);C(!memcmp(e,&y,sizeof y));
 if(r->net.packed){convert(&x.net,r->net.packed);physical(&r->net,stem,0);physical(&x.net,stem,1);}
 R15 a=aswide(r);exact(&a,&x,e,&y);dropview(r,&a);scale_free(&x.net);
}
static void restore(R15*r,ENState*e,const char*stem,unsigned layout){char bin[256],en[256];paths(bin,en,stem);C(load15(r,bin));loaden(e,en);if(layout){convert(&r->net,layout);physical(&r->net,stem,1);}}
static unsigned spikes(R15*r){unsigned n=0;for(unsigned i=0;i<N;i++)n+=r->net.cell[i].fired;return n;}
static unsigned long long ns(void){struct timespec t;C(clock_gettime(CLOCK_MONOTONIC,&t)==0);return (unsigned long long)t.tv_sec*1000000000+t.tv_nsec;}
static void step(R15*r,ENState*e){en_state=e;p1_storage_step(&r->net,NULL);}
static void parity(R15 r[5],ENState e[5]){for(unsigned j=1;j<5;j++)exact(&r[0],&r[j],&e[0],&e[j]);}
static void init5(R15 r[5],ENState e[5],unsigned root,unsigned learn){source(&r[0],&e[0],root);for(unsigned i=1;i<5;i++){clone(&r[i],&r[0]);e[i]=e[0];convert(&r[i].net,i);}for(unsigned i=0;i<5;i++)r[i].net.learning=learn;parity(r,e);}
static void codec_unit(void){
 /* data-only codec fixtures; no tick/learning/new topology experiment. */
 for(unsigned layout=3;layout<=4;layout++){
  SNet s={0};C(scale_alloc(&s,100,9,0));scale_reset(&s,0);
  uint32_t bits[]={0,0x80000000u,1,0x80000001u};
  for(unsigned q=0;q<9;q++){SSynapse*a=&s.syn[q];a->inhibitory=q&1;uint32_t wb=bits[q&3];wb=(wb&0x7fffffffu)|((uint32_t)a->inhibitory<<31);memcpy(&a->weight,&wb,4);memcpy(&a->eligibility,&bits[q&3],4);}
  C(scale_valid(&s));SSynapse saved[900];memcpy(saved,s.syn,sizeof saved);C(soa_convert(&s,layout));
  for(unsigned p=0;p<900;p++){SSynapse a=scale_synapse(&s,p);C(!memcmp(&a.weight,&saved[p].weight,4)&&!memcmp(&a.eligibility,&saved[p].eligibility,4)&&a.target==saved[p].target&&a.branch==saved[p].branch&&a.inhibitory==saved[p].inhibitory);}
  if(layout==4){C(s.srow[0].flag==2&&s.srow[1].flag<=1);s.srow[0].reserved[0]=1;C(!scale_valid(&s));s.srow[0].reserved[0]=0;}
  s.sr[s.route_bytes-1]=1;C(!scale_valid(&s));s.sr[s.route_bytes-1]=0;C(scale_valid(&s));scale_free(&s);
 }
 puts("CODEC_FIXTURE_PASS mixed/uniform EI, target gaps, signedzero/subnormal bits, padding/reserved reject");
}
int main(void){
 unsigned fp=bn_fp_enter();en_dispatch=1;en_events=NULL;codec_unit();acts=fopen("logs/actions.csv","w");FILE*f=fopen("logs/parity.csv","w"),*perf=fopen("logs/perf.csv","w");C(acts&&f&&perf);
 fprintf(acts,"root,learning,task,layout,action_index,action\n");fprintf(f,"root,learning,task,ticks,spikes,last256,success,stop,outcome,actions,parity\n");fprintf(perf,"root,learning,repeat,order,layout,ticks,wall_ns,ns_tick,spikes,slot_lane_bytes,slot_payload_B,route_B,row_meta_B\n");
 for(rootid=0;rootid<4;rootid++)for(learnmode=0;learnmode<2;learnmode++){
  R15 r[5]={{0}};ENState e[5];init5(r,e,rootid,learnmode);uint64_t sp=0,late=0;
  for(unsigned k=0;k<512;k++){for(mode=0;mode<5;mode++)step(&r[mode],&e[mode]);parity(r,e);sp+=spikes(&r[0]);if(k>=256)late+=spikes(&r[0]);}
  fprintf(f,"%u,%u,-1,512,%lu,%lu,0,0,0,0,1\n",rootid,learnmode,sp,late);fflush(f);
  for(mode=0;mode<5;mode++){r[mode].seed=590701+709*(rootid%2);r[mode].arm=learnmode?FULL:LOCKED;r[mode].previous=phys_digest(&r[mode].net);}
  for(taskid=0;taskid<8;taskid++){
   unsigned ix=(unsigned[]){0,1,6,7,8,9,11,12}[taskid];memset(action_count,0,sizeof action_count);
   for(mode=0;mode<5;mode++)begin_task(&r[mode],0,ix);
   while(r[0].phase!=R15_DONE){for(mode=0;mode<5;mode++){C(r[mode].phase!=R15_DONE);en_state=&e[mode];tick15(&r[mode]);}parity(r,e);for(unsigned j=1;j<5;j++)C(action_count[0]==action_count[j]&&!memcmp(last[0],last[j],action_count[0]*sizeof(int)));}
   for(unsigned j=1;j<5;j++)C(r[j].phase==R15_DONE);
   fprintf(f,"%u,%u,%u,%u,%u,0,%u,%u,%d,%u,1\n",rootid,learnmode,taskid,r[0].trace.ticks,r[0].trace.spikes,r[0].score.success,r[0].score.stop,r[0].outcome,action_count[0]);
   fflush(f);fflush(acts);
  }
  char stem[5][128];R15 x[5]={{0}};ENState y[5];
  for(mode=0;mode<5;mode++){snprintf(stem[mode],sizeof stem[mode],"logs/r%u-l%u-layout%u",rootid,learnmode,mode);savecheck(&r[mode],&e[mode],stem[mode]);restore(&x[mode],&y[mode],stem[mode],mode);R15 v=aswide(&r[mode]);exact(&v,&x[mode],&e[mode],&y[mode]);dropview(&r[mode],&v);}
  for(unsigned k=0;k<64;k++){for(mode=0;mode<5;mode++){step(&r[mode],&e[mode]);step(&x[mode],&y[mode]);R15 v=aswide(&r[mode]);exact(&v,&x[mode],&e[mode],&y[mode]);dropview(&r[mode],&v);}parity(r,e);}
  for(mode=0;mode<5;mode++){scale_free(&r[mode].net);scale_free(&x[mode].net);}
  printf("PARITY_AND_RESTORE_PASS root=%u learning=%u neutral_last256=%lu\n",rootid,learnmode,late);fflush(stdout);
  for(unsigned rep=0;rep<3;rep++){
   R15 t[5]={{0}};ENState te[5];init5(t,te,rootid,learnmode);
   for(unsigned order=0;order<5;order++){
    mode=(order+rep)%5;en_state=&te[mode];unsigned long long a=ns();for(unsigned k=0;k<512;k++)p1_storage_step(&t[mode].net,NULL);unsigned long long dt=ns()-a;
    fprintf(perf,"%u,%u,%u,%u,%u,512,%llu,%.6f,%u,%zu,%zu,%zu,%zu\n",rootid,learnmode,rep,order,mode,dt,dt/512.0,spikes(&t[mode]),scale_synapse_bytes(&t[mode].net),payload(&t[mode].net),t[mode].net.route_bytes,t[mode].net.packed==4?N*sizeof(SoARow):0);
   }parity(t,te);for(mode=0;mode<5;mode++)scale_free(&t[mode].net);
  }fflush(perf);
 }
 fclose(acts);fclose(f);fclose(perf);struct rusage u;C(getrusage(RUSAGE_SELF,&u)==0);printf("P1D_COMPLETE maxrss_kib=%ld\n",u.ru_maxrss);bn_fp_leave(fp);return 0;
}
