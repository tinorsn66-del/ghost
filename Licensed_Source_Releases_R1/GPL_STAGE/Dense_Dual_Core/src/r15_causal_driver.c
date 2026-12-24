// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "r3_metrics.h"
#define _POSIX_C_SOURCE 200809L
/* R15 checkpoint laboratory. Legacy course routines included unchanged;
   the renamed legacy main remains an independent reference entry point. */
#define credit_scale_step r15_dispatch_step
#define main r14_legacy_main
#include "course.c"
#undef main
#undef credit_scale_step
#include "r15_intervention.h"
R15Mask r15_mask={0};
extern void credit_scale_step(SNet*,const float (*)[BN_D]);
extern void causal_scale_step(SNet*,const float (*)[BN_D]);
extern void en_scale_step(SNet*,const float (*)[BN_D]);
extern int en_dispatch;
extern void p1_storage_step(SNet*,const float(*)[BN_D]);
extern void p1_commit(int);
void r15_dispatch_step(SNet*s,const float a[][BN_D]){if(r15_mask.kind)causal_scale_step(s,a);else if(en_dispatch)p1_storage_step(s,a);else credit_scale_step(s,a);}
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/stat.h>
#include <inttypes.h>
enum { R15_READY=0,R15_DECIDE=1,R15_FEEDBACK=2,R15_DONE=3 };
enum { LIMIT=1024*1024, CK_VERSION=4 };
typedef struct {
    SNet net;
    Task task; World world; Trace trace; Score score; Decision decision;
    uint32_t seed,arm,cycle,index,train,phase,part,window;
    uint64_t previous,start_digest,start_tick;
    int event,pulse,contact,outcome;
    float gain,scenery[36],noise[4];
    uint32_t intervention_kind,intervention_id;
    uint64_t intervention_until;
} R15;
typedef struct { unsigned char *p; size_t len,cap,at; int reading,ok; } Buf;
static void lane(Buf *b,uint64_t *v,unsigned n) {
    if(!b->ok)return;
    if(b->reading){if(n>b->len-b->at){b->ok=0;return;}*v=0;for(unsigned i=0;i<n;i++)*v|=(uint64_t)b->p[b->at++]<<(8*i);}
    else {if(n>b->cap-b->len){b->ok=0;return;}for(unsigned i=0;i<n;i++)b->p[b->len++]=(unsigned char)(*v>>(8*i));}
}
static void u32(Buf*b,uint32_t*v){uint64_t x=*v;lane(b,&x,4);if(b->reading)*v=(uint32_t)x;}
static void u64(Buf*b,uint64_t*v){lane(b,v,8);}
static void i32(Buf*b,int*v){uint32_t x;memcpy(&x,v,4);u32(b,&x);if(b->reading)memcpy(v,&x,4);}
static void f32(Buf*b,float*v){uint32_t x;memcpy(&x,v,4);u32(b,&x);if(b->reading)memcpy(v,&x,4);}
static void f64(Buf*b,double*v){uint64_t x;memcpy(&x,v,8);u64(b,&x);if(b->reading)memcpy(v,&x,8);}
static void u8(Buf*b,uint8_t*v){uint64_t x=*v;lane(b,&x,1);if(b->reading)*v=(uint8_t)x;}
static void u16(Buf*b,uint16_t*v){uint64_t x=*v;lane(b,&x,2);if(b->reading)*v=(uint16_t)x;}
#define U(x) u32(b,&(x))
#define I(x) i32(b,&(x))
#define F32(x) f32(b,&(x))
#define F64(x) f64(b,&(x))
#define U64(x) u64(b,&(x))
#define U8(x) u8(b,&(x))
#define U16(x) u16(b,&(x))
static void codec(Buf*b,R15*r){
  SNet*s=&r->net;
  uint32_t version=CK_VERSION,n=s->n,fan=s->fanout,regions=s->r,mode=BN_MODE,packed=s->packed;
  U(version);U(n);U(fan);U(regions);U(mode);U(packed);
  if((version!=CK_VERSION&&version!=1&&version!=2)||n!=N||fan!=F||regions!=N*3/10||mode!=1||packed!=0){b->ok=0;return;}
  if(b->reading&&!s->cell&&!scale_alloc(s,n,fan,0)){b->ok=0;return;}
  U64(s->tick);U8(s->learning);
  for(unsigned i=0;i<n;i++){BNCell*c=&s->cell[i];F32(c->v);F32(c->threshold);F32(c->recovery);F32(c->rate);F32(c->adaptation);F32(c->last_current);
    for(unsigned k=0;k<BN_D;k++)F32(c->dendrite[k]);
    for(unsigned k=0;k<BN_G;k++)F32(c->gate[k]);
    for(unsigned k=0;k<BN_C;k++){F32(c->receptor[k]);F32(c->reserve[k]);}U(c->transmitters);U16(c->refractory);U8(c->fired);
    F32(s->pretrace[i]);F32(s->plastic[i]);U8(s->prev[i]);
    for(unsigned k=0;k<BN_D;k++){F32(s->drive[i][k]);F32(s->input[i][k]);}
  }
  for(size_t p=0;p<(size_t)n*fan;p++){SSynapse*a=&s->syn[p];F32(a->weight);F32(a->eligibility);U(a->target);U8(a->branch);U8(a->inhibitory);}
  for(unsigned j=0;j<regions;j++){U(s->mask[j]);for(unsigned k=0;k<BN_C;k++){F32(s->field[j][k]);F32(s->delta[j][k]);F32(s->base[j][k]);F32(s->release[j][k]);}}
  Task*t=&r->task;I(t->kind);I(t->shape);for(int i=0;i<3;i++)I(t->hole[i]);I(t->x);I(t->p);I(t->y);I(t->vx);I(t->vy);I(t->tol);I(t->step);I(t->goal);I(t->limit);U(t->noise);
  World*w=&r->world;I(w->x);I(w->p);I(w->y);I(w->vx);I(w->vy);I(w->hits);I(w->finished);I(w->contact);
  Trace*q=&r->trace;for(unsigned i=0;i<N;i++)U(q->unique[i]);U(q->ticks);U(q->spikes);U(q->peak);
  for(unsigned k=0;k<BN_C;k++){F64(q->before[k]);F64(q->min[k]);F64(q->max[k]);}
  Score*z=&r->score;U(z->n);U(z->success);U(z->stop);U(z->timeout);U(z->failed);U(z->attempts);U(z->waits);U(z->windows);U(z->hits);U(z->wrong);F64(z->active);F64(z->ticks);F64(z->spikes);
  I(r->decision.action);for(int i=0;i<4;i++)U(r->decision.count[i]);
  U(r->seed);U(r->arm);U(r->cycle);U(r->index);U(r->train);U(r->phase);U(r->part);U(r->window);
  U64(r->previous);U64(r->start_digest);U64(r->start_tick);
  I(r->event);I(r->pulse);I(r->contact);I(r->outcome);F32(r->gain);
  for(int i=0;i<36;i++)F32(r->scenery[i]);
  for(int i=0;i<4;i++)F32(r->noise[i]);
  U(r->intervention_kind);U(r->intervention_id);if(version==4){U64(r->intervention_until);}
  else{uint32_t old_until=(uint32_t)r->intervention_until;U(old_until);if(b->reading)r->intervention_until=old_until;}
  if(version>=2){
    U8(s->facil_mode); F32(s->facil_decay);F32(s->facil_gain);
    F32(s->facil_increment);F32(s->facil_tonic);
    for(unsigned i=0;i<n;i++)F32(s->facil_ca[i]);
  }
}
static uint64_t digest(const void*data,size_t len){const unsigned char*p=data;uint64_t h=UINT64_C(14695981039346656037);for(size_t i=0;i<len;i++){h^=p[i];h*=UINT64_C(1099511628211);}return h;}

#define REPAIR_R41
/* Serialization-boundary semantic checks; no changes to neural dynamics. */
static int bounded_double15(double v,double lo,double hi){return isfinite(v)&&v>=lo&&v<=hi;}
static int valid_control15(uint32_t kind,uint32_t id){
  switch(kind){
    case R15_NONE: case R15_SHAM: return id==0;
    case R15_N1: case R15_N2: case R15_N3: case R15_INCOMING: case R15_OUTGOING: return id<N;
    case R15_S1: case R15_S2: return id<N*F;
#ifdef REPAIR_R41
    case R4_BLOCK_ALL: return id==0;
#endif
    default:return 0;
  }
}
static int set_intervention15(R15*r,uint32_t kind,uint32_t id,uint64_t duration){
  if(!valid_control15(kind,id)||duration>UINT64_MAX-r->net.tick)return 0;
  r->intervention_kind=kind;r->intervention_id=id;r->intervention_until=r->net.tick+duration;return 1;
}
static R15Mask active_intervention15(const R15*r){
  return (r->intervention_kind&&r->net.tick<r->intervention_until)?(R15Mask){r->intervention_kind,r->intervention_id}:(R15Mask){0,0};
}
static int semantics15(const R15*r){
  const SNet*s=&r->net;const Task*t=&r->task;const World*w=&r->world;
  /* World coordinates live on the 0..64 rail; failed bounce can finish
     below zero (<= one native velocity step). Conservative signed velocity
     bounds protect arithmetic without imposing tighter task policy. */
  if(t->x<0||t->x>64||t->p<0||t->p>64||t->y<0||t->y>64||
     t->vx< -64||t->vx>64||t->vy< -64||t->vy>64||
     t->step<0||t->step>64||t->tol<0||t->tol>64||t->goal<0||t->goal>36||
     w->x<0||w->x>64||w->p<0||w->p>64||w->y< -64||w->y>64||
     w->vx< -64||w->vx>64||w->vy< -64||w->vy>64||
     w->hits<0||w->hits>36||w->finished<0||w->finished>1||w->contact< -1||w->contact>1||
     r->contact< -1||r->contact>1||r->outcome<0||r->outcome>4||
     !bounded_double15(r->gain,0,1)||!valid_control15(r->intervention_kind,r->intervention_id))return 0;
  /* All task/scratch floats are serialized. Scratch is overwritten by the
     next native tick but still must be representable and semantically valid. */
  for(unsigned i=0;i<36;i++)if(!bounded_double15(r->scenery[i],0,4.1))return 0;
  for(unsigned i=0;i<4;i++)if(!bounded_double15(r->noise[i],0,.851)||r->decision.count[i]>10u*WINDOW)return 0;
  if((!is_block(t->kind)&&t->step==0)||(!is_block(t->kind)&&!is_balance(t->kind)&&t->goal==0)||
     r->start_tick>s->tick||r->score.n>1||r->score.success>1||r->score.stop>1||r->score.timeout>1||r->score.failed>1||
     r->score.attempts>36||r->score.waits>36||r->score.windows>36||r->score.hits>36||r->score.wrong>36||
     r->trace.peak>N||r->trace.ticks>36u*(WINDOW+OUTCOME)||
     r->trace.spikes>(uint64_t)r->trace.ticks*N||
     !bounded_double15(r->score.active,0,N)||
     !bounded_double15(r->score.ticks,0,36u*(WINDOW+OUTCOME))||
     !bounded_double15(r->score.spikes,0,(double)N*36u*(WINDOW+OUTCOME)))return 0;
  for(unsigned k=0;k<BN_C;k++)if(!bounded_double15(r->trace.before[k],0,1)||
      !bounded_double15(r->trace.min[k],0,1)||!bounded_double15(r->trace.max[k],0,1)||
      r->trace.min[k]>r->trace.max[k])return 0;
  for(unsigned i=0;i<s->n;i++){
    if(r->trace.unique[i]>1||s->prev[i]>1||!isfinite(s->plastic[i])||
       (s->cell[i].transmitters&~((UINT32_C(1)<<BN_C)-1u)))return 0;
    for(unsigned k=0;k<BN_D;k++)if(!isfinite(s->drive[i][k])||!isfinite(s->input[i][k]))return 0;
  }
  for(unsigned j=0;j<s->r;j++){
    if(s->mask[j]&~((UINT32_C(1)<<BN_C)-1u))return 0;
    for(unsigned k=0;k<BN_C;k++)if(!isfinite(s->delta[j][k])||!isfinite(s->base[j][k])||
       !isfinite(s->release[j][k]))return 0;
  }
  return 1;
}
static int valid15(const R15*r){
  return r->net.cell&&r->net.n==N&&r->net.fanout==F&&r->net.r==30&&r->net.learning<=1&&
    r->phase<=R15_DONE&&r->arm<ARMS&&r->index<COURSE&&r->cycle<3&&r->train<=1&&
    r->task.kind>=0&&r->task.kind<KINDS&&r->task.shape>=0&&r->task.shape<4&&
    r->task.hole[0]>=0&&r->task.hole[0]<4&&r->task.hole[1]>=0&&r->task.hole[1]<4&&r->task.hole[2]>=0&&r->task.hole[2]<4&&
    r->task.limit>0&&r->task.limit<=36&&r->part<=WINDOW&&r->window<=(unsigned)r->task.limit&&
    r->decision.action>=WAIT&&r->decision.action<=STOP&&r->event>=-1&&r->event<=1&&r->pulse>=-1&&r->pulse<=1&&
    (r->phase!=R15_FEEDBACK||r->part<OUTCOME)&&(r->phase!=R15_DECIDE||r->part<WINDOW)&&scale_valid(&r->net)&&semantics15(r);
}
static int encode(R15*r,Buf*b){
    b->p=malloc(LIMIT);b->cap=LIMIT;b->ok=b->p!=NULL;b->len=b->at=0;b->reading=0;if(!b->ok)return 0;codec(b,r);return b->ok;
}
static void le64(unsigned char out[8],uint64_t x){for(int i=0;i<8;i++)out[i]=(unsigned char)(x>>(8*i));}
static uint64_t from64(const unsigned char in[8]){uint64_t x=0;for(int i=0;i<8;i++)x|=(uint64_t)in[i]<<(8*i);return x;}
static int save15(R15*r,const char*path){
    Buf b={0};if(!valid15(r)||!encode(r,&b)){free(b.p);return 0;}
    char temp[4096];int k=snprintf(temp,sizeof temp,"%s.tmp.XXXXXX",path);
    if(k<0||(size_t)k>=sizeof temp){free(b.p);return 0;}
    int fd=mkstemp(temp);if(fd<0){free(b.p);return 0;}
    FILE*f=fdopen(fd,"wb");if(!f){close(fd);unlink(temp);free(b.p);return 0;}
    unsigned char hdr[24]={'R','1','5','C','K','P','T',4};le64(hdr+8,b.len);le64(hdr+16,digest(b.p,b.len));
    int ok=fwrite(hdr,1,24,f)==24&&fwrite(b.p,1,b.len,f)==b.len&&fflush(f)==0&&fsync(fd)==0;
    if(fclose(f)!=0)ok=0;
    /* Publish without overwriting an existing checkpoint. */
    if(ok&&link(temp,path)!=0)ok=0;
    unlink(temp);free(b.p);return ok;
}
static int load15(R15*dst,const char*path){
    FILE*f=fopen(path,"rb");if(!f)return 0;unsigned char hdr[24];
    if(fread(hdr,1,24,f)!=24||(memcmp(hdr,"R15CKPT",7)||(hdr[7]!=1&&hdr[7]!=2&&hdr[7]!=4))){fclose(f);return 0;}
    uint64_t len=from64(hdr+8);if(len>LIMIT||len<24){fclose(f);return 0;}
    unsigned char*p=malloc((size_t)len);if(!p){fclose(f);return 0;}
    int ok=fread(p,1,(size_t)len,f)==len&&fgetc(f)==EOF&&!ferror(f);
    fclose(f);if(!ok||digest(p,(size_t)len)!=from64(hdr+16)){free(p);return 0;}
    if(len<4||p[0]!=hdr[7]||p[1]||p[2]||p[3]){free(p);return 0;}
    R15 tmp={0};Buf b={p,(size_t)len,(size_t)len,0,1,1};codec(&b,&tmp);free(p);
    if(!b.ok||b.at!=len||!valid15(&tmp)){scale_free(&tmp.net);return 0;}
    scale_free(&dst->net);*dst=tmp;return 1;
}
static int equal15(R15*a,R15*c){
    Buf x={0},y={0};int ok=encode(a,&x)&&encode(c,&y)&&x.len==y.len&&!memcmp(x.p,y.p,x.len);
    free(x.p);free(y.p);return ok;
}
static void begin_window(R15*r){
    RNG gen={mix(r->task.noise,0x3300123u+r->window*0x987u)};
    sense(r->task,&r->world,r->scenery);
    for(unsigned i=0;i<36;i++)r->scenery[i]*=.96f+.08f*unit(&gen);
    for(unsigned i=0;i<4;i++)r->noise[i]=.85f*unit(&gen);
    r->decision=(Decision){WAIT,{0,0,0,0}};r->phase=R15_DECIDE;r->part=0;
}
static void begin_task(R15*r,unsigned cycle,unsigned i){
    r->cycle=cycle;r->index=i;r->train=cycle<2;r->net.learning=(uint8_t)(r->train&&r->arm!=LOCKED);
    r->task=make_task(r->seed,cycle,i);r->world=world(r->task);trace_init(&r->trace,&r->net);r->score=(Score){0};r->score.n=1;
    r->start_digest=phys_digest(&r->net);r->start_tick=r->net.tick;
    if((i||cycle)&&r->start_digest!=r->previous)fail("R15 task discontinuity");
    r->window=0;r->event=r->pulse=r->contact=r->outcome=0;r->gain=r->arm==MILD?.5f:1.0f;
    begin_window(r);
}
static void finish_task(R15*r,int result){
    r->outcome=result;r->score.success=result==1;r->score.stop=result==2;r->score.failed=result==3;r->score.timeout=result==4;
    r->score.hits=(unsigned)r->world.hits;r->score.ticks=r->trace.ticks;r->score.spikes=r->trace.spikes;
    for(unsigned i=0;i<N;i++)r->score.active+=r->trace.unique[i];
    valid(&r->net);r->previous=phys_digest(&r->net);r->phase=R15_DONE;r->part=0;
}
static void after_action(R15*r){
    if(r->decision.action==STOP){finish_task(r,2);return;}
    if(r->event>0){finish_task(r,1);return;}
    if(r->world.finished){finish_task(r,3);return;}
    if(r->window>=(unsigned)r->task.limit){finish_task(r,4);return;}
    begin_window(r);
}
static void tick15_impl(R15*r){
    SNet*s=&r->net;
    if(r->phase==R15_DECIDE){
        memset(s->input,0,N*sizeof *s->input);
        for(unsigned i=0;i<36;i++){s->input[i][0]=r->scenery[i];s->input[i][1]=r->scenery[i];}
        unsigned context=is_block(r->task.kind)?36:is_balance(r->task.kind)?37:38;
        s->input[context][0]=3.0f;s->input[context][1]=3.0f;
        for(unsigned a=0;a<4;a++)for(unsigned k=0;k<10;k++){unsigned i=60+a*10+k;s->input[i][2]=.35f+r->noise[a];s->input[i][3]=.35f+r->noise[a];}
        if(r3_load!=1.0f)for(unsigned j=0;j<N;j++)for(unsigned k=0;k<BN_D;k++)s->input[j][k]*=r3_load;
        track_step(s,&r->trace,s->input);
        if(r->part>=4)for(unsigned a=0;a<4;a++)for(unsigned k=0;k<10;k++)r->decision.count[a]+=s->cell[60+10*a+k].fired;
        if(++r->part<WINDOW)return;
        unsigned top=0,second=0;int winner=WAIT;
        for(int a=0;a<4;a++){if(r->decision.count[a]>top){second=top;top=r->decision.count[a];winner=a;}else if(r->decision.count[a]>second)second=r->decision.count[a];}
        if(top>=2&&top>second)r->decision.action=winner;
        int a=r->decision.action;p1_commit(a);r->event=advance(r->task,&r->world,a);r->contact=r->world.contact;r->score.windows++;r->window++;
        if(a==WAIT)r->score.waits++;else if(a!=STOP)r->score.attempts++;
        if(r->event<0)r->score.wrong++;
        r->pulse=r->train&&r->arm!=NEUTRAL?r->event:0;
        if(a==STOP){finish_task(r,2);return;}
        if(r->event||r->contact){r->phase=R15_FEEDBACK;r->part=0;return;}
        after_action(r);
    }else if(r->phase==R15_FEEDBACK){
        memset(s->input,0,N*sizeof *s->input);
        if(r->contact&&r->part<6){s->input[39][0]=3.1f;s->input[39][1]=3.1f;}
        if(r->pulse)for(unsigned j=0;j<s->r;j++){
            if(r->pulse>0){s->field[j][DA]=fminf(1.0f,s->field[j][DA]+.30f*r->gain/OUTCOME);s->field[j][END]=fminf(1.0f,s->field[j][END]+.10f*r->gain/OUTCOME);}
            else if(r->part<8)s->field[j][DA]=fmaxf(0.0f,s->field[j][DA]-.18f/8.0f);
            else{s->field[j][OXT]=fminf(1.0f,s->field[j][OXT]+.14f/8.0f);s->field[j][NE]=fminf(1.0f,s->field[j][NE]+.08f/8.0f);}
        }
        track_step(s,&r->trace,s->input);if(++r->part==OUTCOME)after_action(r);
    }else fail("tick outside task");
}
static void tick15(R15*r){
  R15Mask old=r15_mask;
  r15_mask=active_intervention15(r);
  tick15_impl(r);r15_mask=old;
}
static int score_equal(const Score*a,const Score*b){
    return a->n==b->n&&a->success==b->success&&a->stop==b->stop&&a->timeout==b->timeout&&a->failed==b->failed&&a->attempts==b->attempts&&a->waits==b->waits&&a->windows==b->windows&&a->hits==b->hits&&a->wrong==b->wrong&&a->active==b->active&&a->ticks==b->ticks&&a->spikes==b->spikes;
}
static int roundtrip(R15*r,const char*dir,unsigned id){
    char path[4096];if(snprintf(path,sizeof path,"%s/ckpt_%05u.bin",dir,id)>=(int)sizeof path)return 0;
    R15 other={0};int ok=save15(r,path)&&load15(&other,path)&&equal15(r,&other);
    if(ok){/* Verify subsequent step without changing the continuous primary state. */
        R15 next={0};ok=load15(&next,path);
        if(ok){if(other.phase!=R15_DONE){tick15(&other);tick15(&next);}ok=equal15(&other,&next);}
        scale_free(&next.net);
    }
    scale_free(&other.net);
    return ok;
}
static void tests(const char*dir){
    if(sizeof(int)!=4||sizeof(unsigned)!=4||sizeof(float)!=4||sizeof(double)!=8)fail("unsupported ABI");
    if(mkdir(dir,0700)!=0)fail("new unique run directory required");
    tasks_log=open_csv(dir,"reference_tasks.csv","seed,arm,cycle,index,kind,train,shape,hole0,hole1,hole2,initial_x,initial_p,initial_y,initial_vx,initial_vy,tolerance,step,goal,outcome,success,stop,failed,timeout,attempts,waits,windows,hits,active,ticks,spikes,peak,start_tick,end_tick,start_digest,end_digest\n");
    windows_log=open_csv(dir,"reference_windows.csv","seed,arm,cycle,index,kind,window,action,x_before,p_before,y_before,vx_before,vy_before,x_after,p_after,y_after,hits,event,contact,finished,chemical,spikes0,spikes1,spikes2,spikes_stop\n");
    chem_log=open_csv(dir,"reference_chemistry.csv","seed,arm,cycle,index,kind,channel,start_mean,end_mean,min_mean,max_mean\n");
    FILE*out=open_csv(dir,"r15_parity.csv","arm,cycle,index,kind,ticks,legacy_digest,r15_digest,outcome,pass\n");
    unsigned checks=0,tasks=0,feedback_checks=0,decision_checks=0,done_checks=0;
    for(unsigned arm=0;arm<ARMS;arm++){
      R15 r={0};SNet baseline={0};alloc(&r.net);alloc(&baseline);r.seed=17001;r.arm=arm;init(&r.net,r.seed);init(&baseline,r.seed);uint64_t old=0;
      for(unsigned cycle=0;cycle<3;cycle++){
        baseline.learning=(uint8_t)(cycle<2&&arm!=LOCKED);
        for(unsigned i=0;i<COURSE;i++){
          begin_task(&r,cycle,i);unsigned didD=0,didF=0;
          while(r.phase!=R15_DONE){
            /* The restored branch actually replaces the R15 test copy. */
            if((r.phase==R15_DECIDE&&(r.part==0||r.part==17)&&didD<2)||(r.phase==R15_FEEDBACK&&(r.part==0||r.part==8)&&didF<2)){
              char path[4096];snprintf(path,sizeof path,"%s/ckpt_%05u.bin",dir,checks);
              if(!roundtrip(&r,dir,checks)||!load15(&r,path))fail("checkpoint/restore mismatch");
              checks++;if(r.phase==R15_DECIDE){didD++;decision_checks++;}else{didF++;feedback_checks++;}
            }
            tick15(&r);
          }
          if(!roundtrip(&r,dir,checks++))fail("task boundary checkpoint");
          done_checks++;
          Score a=task_run(&baseline,r.task,r.seed,arm,cycle,i,cycle<2,&old);
          int ok=score_equal(&a,&r.score)&&scale_equal(&baseline,&r.net)&&phys_digest(&baseline)==r.previous;
          fprintf(out,"%u,%u,%u,%s,%llu,%016llx,%016llx,%d,%d\n",arm,cycle,i,types[r.task.kind],(unsigned long long)r.net.tick,(unsigned long long)phys_digest(&baseline),(unsigned long long)r.previous,r.outcome,ok);fflush(out);
          if(!ok)fail("legacy parity mismatch");
          tasks++;
        }
      }
      scale_free(&r.net);scale_free(&baseline);
    }
    fclose(out);fclose(tasks_log);fclose(windows_log);fclose(chem_log);
    /* corrupt, truncate and version-mismatch cases using own test copies only */
    char original[4096],bad[4096];snprintf(original,sizeof original,"%s/ckpt_00000.bin",dir);snprintf(bad,sizeof bad,"%s/corrupt.bin",dir);
    FILE*f=fopen(original,"rb");if(!f)fail("load test source");unsigned char *p=malloc(LIMIT);size_t n=fread(p,1,LIMIT,f);fclose(f);
    R15 tmp={0};if(!load15(&tmp,original))fail("validation source");Buf before={0},after={0};encode(&tmp,&before);
    for(int kind=0;kind<3;kind++){
      snprintf(bad,sizeof bad,"%s/invalid_%d.bin",dir,kind);f=fopen(bad,"wb");if(!f)fail("bad checkpoint creation");
      if(kind==0){p[40]^=1;fwrite(p,1,n,f);p[40]^=1;}
      else if(kind==1){fwrite(p,1,n-1,f);}
      else{unsigned char prev=p[7];p[7]=99;fwrite(p,1,n,f);p[7]=prev;}
      fclose(f);
      if(load15(&tmp,bad))fail("invalid checkpoint accepted");
      if(!encode(&tmp,&after)||before.len!=after.len||memcmp(before.p,after.p,before.len))fail("failed restore mutated state");
      free(after.p);after=(Buf){0};
    }
    free(p);free(before.p);scale_free(&tmp.net);
    printf("R15 P1 PASS tasks=%u checkpoints=%u decision=%u feedback=%u boundary=%u corruptions=3; legacy identical, no task reset\n",tasks,checks,decision_checks,feedback_checks,done_checks);
}
int r15_p1_main(int argc,char**argv){
    if(argc!=2){fprintf(stderr,"usage: r15_checkpoint NEW_LOG_DIR\n");return 2;}
    unsigned old=bn_fp_enter();tests(argv[1]);bn_fp_leave(old);return 0;
}

