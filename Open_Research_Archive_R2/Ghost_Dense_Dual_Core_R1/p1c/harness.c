#define _POSIX_C_SOURCE 200809L
#include "r15_causal_driver.c"
#include "en_model.h"
#include <time.h>
#include <sys/resource.h>
#define C(x) do{if(!(x)){fprintf(stderr,"FAIL %d %s\n",__LINE__,#x);exit(1);}}while(0)
float r3_alpha=.035f,r3_decay=.985f,r3_load=1;R3Meter*r3_meter=NULL;
extern void enpack_scale_step(SNet*,const float(*)[BN_D]);
extern void en11_scale_step(SNet*,const float(*)[BN_D]);
static unsigned mode,rootid,learnmode,taskid;static FILE*acts;
static unsigned action_count[3];static int last[3][64];
void p1_commit(int a){C(mode<3&&action_count[mode]<64);last[mode][action_count[mode]]=a;if(acts)fprintf(acts,"%u,%u,%u,%u,%u,%d\n",rootid,learnmode,taskid,mode,action_count[mode],a);action_count[mode]++;}
void p1_storage_step(SNet*s,const float a[][BN_D]){
 if(s->packed==2)en11_scale_step(s,a);else if(s->packed==1)enpack_scale_step(s,a);else en_scale_step(s,a);
}
static void clone(R15*d,R15*s){Buf b={0};C(encode(s,&b));b.reading=1;b.at=0;codec(&b,d);C(b.ok&&b.at==b.len&&equal15(d,s));free(b.p);}
static void convert(SNet*s,unsigned layout){
 C(!s->packed&&layout>=1&&layout<=2);
 if(layout==1){s->psyn=calloc(N*F,sizeof *s->psyn);C(s->psyn);}
 else{s->p11=calloc(N*F,sizeof *s->p11);C(s->p11);}
 for(unsigned k=0;k<N*F;k++){SSynapse*a=&s->syn[k];PSynapse p={a->weight,a->eligibility,route_make(a->target,a->branch,a->inhibitory)};
  if(layout==1)s->psyn[k]=p;else C(p11_write(&s->p11[k],&p));}
 free(s->syn);s->syn=NULL;s->packed=layout;C(scale_valid(s));
}
static R15 aswide(R15*r){R15 q=*r;if(q.net.packed){q.net.syn=calloc(N*F,sizeof *q.net.syn);C(q.net.syn);for(unsigned p=0;p<N*F;p++)q.net.syn[p]=scale_synapse(&r->net,p);q.net.packed=0;q.net.psyn=NULL;q.net.p11=NULL;}return q;}
static void dropview(R15*r,R15*q){if(r->net.packed)free(q->net.syn);}
static void scratch(SNet*a,SNet*b){
 C(!memcmp(a->drive,b->drive,N*sizeof *a->drive)&&!memcmp(a->input,b->input,N*sizeof *a->input)&&!memcmp(a->plastic,b->plastic,N*sizeof *a->plastic)&&!memcmp(a->prev,b->prev,N)&&!memcmp(a->delta,b->delta,30*sizeof *a->delta)&&!memcmp(a->base,b->base,30*sizeof *a->base)&&!memcmp(a->release,b->release,30*sizeof *a->release)&&!memcmp(a->mask,b->mask,30*sizeof *a->mask));
}
static void exact(R15*a,R15*b,ENState*x,ENState*y){C(scale_equal(&a->net,&b->net));scratch(&a->net,&b->net);C(!memcmp(x,y,sizeof *x));R15 q=aswide(b);C(equal15(a,&q));dropview(b,&q);}
static void loaden(ENState*e,const char*path){FILE*f=fopen(path,"rb");uint64_t h;C(f&&fread(&h,8,1,f)==1&&fread(e,sizeof *e,1,f)==1&&fgetc(f)==EOF&&fclose(f)==0);C(h==digest(e,sizeof *e)&&e->magic==0x454e5231&&e->mask==EN_ALL);}
static void paths(char *bin,char*en,const char*stem){snprintf(bin,256,"%s.bin",stem);snprintf(en,256,"%s.en",stem);}
static void source(R15*r,ENState*e,unsigned root){char stem[128],bin[256],en[256];snprintf(stem,sizeof stem,"inputs/%s-s%u",root<2?"native":"locked",root%2);paths(bin,en,stem);C(load15(r,bin));loaden(e,en);}
static void savecheck(R15*r,ENState*e,const char*stem){
 char p[256],bin[256],en[256];R15 v=aswide(r),x={0};paths(bin,en,stem);
 C(save15(&v,bin)&&load15(&x,bin)&&equal15(&v,&x));dropview(r,&v);
 FILE*f=fopen(en,"wb");uint64_t h=digest(e,sizeof *e);C(f&&fwrite(&h,8,1,f)==1&&fwrite(e,sizeof *e,1,f)==1&&fclose(f)==0);ENState y;loaden(&y,en);C(!memcmp(e,&y,sizeof y));
 if(r->net.packed)convert(&x.net,r->net.packed);
 /* independently persist physical storage bytes and restore into a fresh matching array;
    full logical state stored above; hash-check this sidecar before copying */
 if(r->net.packed){
    size_t sz=N*F*scale_synapse_bytes(&r->net);void*ptr=r->net.packed==2?(void*)r->net.p11:(void*)r->net.psyn;void*dst=x.net.packed==2?(void*)x.net.p11:(void*)x.net.psyn;
    snprintf(p,sizeof p,"%s.slots",stem);f=fopen(p,"wb");C(f&&fwrite(ptr,1,sz,f)==sz&&fclose(f)==0);
    uint64_t expected=digest(ptr,sz);memset(dst,0,sz);f=fopen(p,"rb");C(f&&fread(dst,1,sz,f)==sz&&fgetc(f)==EOF&&fclose(f)==0&&digest(dst,sz)==expected&&scale_valid(&x.net));
 }
 R15 a=aswide(r);exact(&a,&x,e,&y);dropview(r,&a);scale_free(&x.net);
}
static void restore(R15*r,ENState*e,const char*stem,unsigned layout){char bin[256],en[256],p[256];paths(bin,en,stem);C(load15(r,bin));loaden(e,en);if(layout){convert(&r->net,layout);size_t sz=N*F*scale_synapse_bytes(&r->net);void*ptr=layout==2?(void*)r->net.p11:(void*)r->net.psyn;uint64_t expected=digest(ptr,sz);snprintf(p,sizeof p,"%s.slots",stem);FILE*f=fopen(p,"rb");C(f&&fread(ptr,1,sz,f)==sz&&fgetc(f)==EOF&&fclose(f)==0&&digest(ptr,sz)==expected&&scale_valid(&r->net));}}
static unsigned spikes(R15*r){unsigned n=0;for(unsigned i=0;i<N;i++)n+=r->net.cell[i].fired;return n;}
static unsigned long long ns(void){struct timespec t;C(clock_gettime(CLOCK_MONOTONIC,&t)==0);return (unsigned long long)t.tv_sec*1000000000+t.tv_nsec;}
static void step(R15*r,ENState*e){en_state=e;p1_storage_step(&r->net,NULL);}
static void parity(R15 r[3],ENState e[3]){exact(&r[0],&r[1],&e[0],&e[1]);exact(&r[0],&r[2],&e[0],&e[2]);}
static void init3(R15 r[3],ENState e[3],unsigned root,unsigned learn){source(&r[0],&e[0],root);clone(&r[1],&r[0]);clone(&r[2],&r[0]);e[1]=e[0];e[2]=e[0];convert(&r[1].net,1);convert(&r[2].net,2);for(unsigned i=0;i<3;i++)r[i].net.learning=learn;parity(r,e);}
int main(void){
 unsigned fp=bn_fp_enter();en_dispatch=1;en_events=NULL;acts=fopen("logs/actions.csv","w");FILE*f=fopen("logs/parity.csv","w"),*perf=fopen("logs/perf.csv","w");C(acts&&f&&perf);
 fprintf(acts,"root,learning,task,layout,action_index,action\n");fprintf(f,"root,learning,task,ticks,spikes,last256,success,stop,outcome,actions,parity\n");fprintf(perf,"root,learning,repeat,order,layout,ticks,wall_ns,ns_tick,spikes,slot_bytes,slot_payload_B\n");
 for(rootid=0;rootid<4;rootid++)for(learnmode=0;learnmode<2;learnmode++){
  R15 r[3]={{0}};ENState e[3];init3(r,e,rootid,learnmode);uint64_t sp=0,late=0;
  for(unsigned k=0;k<512;k++){for(mode=0;mode<3;mode++)step(&r[mode],&e[mode]);parity(r,e);sp+=spikes(&r[0]);if(k>=256)late+=spikes(&r[0]);}
  fprintf(f,"%u,%u,-1,512,%lu,%lu,0,0,0,0,1\n",rootid,learnmode,sp,late);fflush(f);
  for(mode=0;mode<3;mode++){r[mode].seed=590701+709*(rootid%2);r[mode].arm=learnmode?FULL:LOCKED;r[mode].previous=phys_digest(&r[mode].net);}
  for(taskid=0;taskid<8;taskid++){
   unsigned ix=(unsigned[]){0,1,6,7,8,9,11,12}[taskid];memset(action_count,0,sizeof action_count);
   for(mode=0;mode<3;mode++)begin_task(&r[mode],0,ix);
   while(r[0].phase!=R15_DONE){for(mode=0;mode<3;mode++){C(r[mode].phase!=R15_DONE);en_state=&e[mode];tick15(&r[mode]);}parity(r,e);C(action_count[0]==action_count[1]&&action_count[0]==action_count[2]&&!memcmp(last[0],last[1],action_count[0]*sizeof(int))&&!memcmp(last[0],last[2],action_count[0]*sizeof(int)));}
   C(r[1].phase==R15_DONE&&r[2].phase==R15_DONE);
   fprintf(f,"%u,%u,%u,%u,%u,0,%u,%u,%d,%u,1\n",rootid,learnmode,taskid,r[0].trace.ticks,r[0].trace.spikes,r[0].score.success,r[0].score.stop,r[0].outcome,action_count[0]);
   fflush(f);fflush(acts);
  }
  char stem[3][128];R15 x[3]={{0}};ENState y[3];
  for(mode=0;mode<3;mode++){snprintf(stem[mode],sizeof stem[mode],"logs/r%u-l%u-layout%u",rootid,learnmode,mode);savecheck(&r[mode],&e[mode],stem[mode]);restore(&x[mode],&y[mode],stem[mode],mode);R15 v=aswide(&r[mode]);exact(&v,&x[mode],&e[mode],&y[mode]);dropview(&r[mode],&v);}
  for(unsigned k=0;k<64;k++){for(mode=0;mode<3;mode++){step(&r[mode],&e[mode]);step(&x[mode],&y[mode]);R15 v=aswide(&r[mode]);exact(&v,&x[mode],&e[mode],&y[mode]);dropview(&r[mode],&v);}parity(r,e);}
  for(mode=0;mode<3;mode++){scale_free(&r[mode].net);scale_free(&x[mode].net);}
  printf("PARITY_AND_RESTORE_PASS root=%u learning=%u neutral_last256=%lu\n",rootid,learnmode,late);fflush(stdout);
  for(unsigned rep=0;rep<3;rep++){
   R15 t[3]={{0}};ENState te[3];init3(t,te,rootid,learnmode);
   for(unsigned order=0;order<3;order++){
    mode=(order+rep)%3;en_state=&te[mode];unsigned long long a=ns();for(unsigned k=0;k<512;k++)p1_storage_step(&t[mode].net,NULL);unsigned long long dt=ns()-a;
    fprintf(perf,"%u,%u,%u,%u,%u,512,%llu,%.6f,%u,%zu,%zu\n",rootid,learnmode,rep,order,mode,dt,dt/512.0,spikes(&t[mode]),scale_synapse_bytes(&t[mode].net),N*F*scale_synapse_bytes(&t[mode].net));
   }parity(t,te);for(mode=0;mode<3;mode++)scale_free(&t[mode].net);
  }fflush(perf);
 }
 fclose(acts);fclose(f);fclose(perf);struct rusage u;C(getrusage(RUSAGE_SELF,&u)==0);printf("P1C_COMPLETE maxrss_kib=%ld\n",u.ru_maxrss);bn_fp_leave(fp);return 0;
}
