// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#define _POSIX_C_SOURCE 200809L
#include "scale.h"
#include "fp_env.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

enum {N=100,F=99,WINDOW=36,OUTCOME=16,MAX_SEEDS=6,ARMS=4,COURSE=24};
enum {TRIVIAL=0,BLOCK=1,IMPOSSIBLE=2,BAL_EASY=3,BAL_HARD=4,BOUNCE_EASY=5,BOUNCE_HARD=6,KINDS=7};
enum {FULL=0,MILD=1,LOCKED=2,NEUTRAL=3};
enum {WAIT=-1,STOP=3};
typedef struct {uint32_t x;} RNG;
typedef struct {int kind,shape,hole[3],x,p,y,vx,vy,tol,step,goal,limit;uint32_t noise;} Task;
typedef struct {int x,p,y,vx,vy,hits,finished,contact;} World;
typedef struct {int action;unsigned count[4];} Decision;
typedef struct {unsigned n,success,stop,timeout,failed,attempts,waits,windows,hits,wrong;double active,ticks,spikes;} Score;
typedef struct {unsigned unique[N],ticks,spikes,peak;double before[BN_C],min[BN_C],max[BN_C];} Trace;
static const char*types[KINDS]={"trivial_block","block","impossible_block","balance_easy","balance_precision","bounce_easy","bounce_precision"};
static const char*names[ARMS]={"continuous_full","continuous_mild","continuous_locked","continuous_neutral"};
static const unsigned masks[4]={0x0ba,0x155,0x097,0x0ad};
static const uint8_t perm[6][3]={{0,1,2},{1,2,0},{2,0,1},{0,2,1},{2,1,0},{1,0,2}};
static FILE *tasks_log,*windows_log,*chem_log,*metrics_log;
extern void credit_scale_step(SNet*,const float (*)[BN_D]);
static void fail(const char*s){fprintf(stderr,"ERROR: %s\n",s);exit(2);}
static uint32_t next(RNG*r){uint32_t x=r->x;if(!x)x=0x9e3779b9u;x^=x<<13;x^=x>>17;x^=x<<5;return r->x=x;}
static float unit(RNG*r){return (float)(next(r)&65535u)/65535.0f;}
static uint32_t mix(uint32_t seed,uint32_t salt){RNG r={seed^salt};return next(&r);}
static void alloc(SNet*s){if(!scale_alloc(s,N,F,0))fail("allocation");}
static void valid(SNet*s){if(!scale_valid(s))fail("neural state invalid");}
static int clipi(int x,int a,int b){return x<a?a:x>b?b:x;}
static int is_block(int k){return k<=IMPOSSIBLE;}
static int is_balance(int k){return k==BAL_EASY||k==BAL_HARD;}
static int abs_i(int x){return x<0?-x:x;}
static int matches(Task t,int a){return a>=0&&a<3&&masks[t.shape]==masks[t.hole[a]];}
static void init(SNet*s,uint32_t seed){
    scale_reset(s,0);RNG r={mix(seed,0x77ca155u)};
    for(unsigned i=0;i<N;i++)for(unsigned j=0;j<F;j++){
        SSynapse *a=&s->syn[(size_t)i*F+j];unsigned t=a->target;
        float z=unit(&r),w=0.0f;
        /* Same distribution toward all action outputs, including STOP.
           No geometry mask or correct socket enters this initializer. */
        if(i<36&&t>=60&&z<.48f)w=.10f+.28f*unit(&r);
        else if(i<36&&t>=40&&t<60&&z<.45f)w=.12f+.30f*unit(&r);
        else if(i>=40&&i<60&&t>=60&&z<.36f)w=.11f+.28f*unit(&r);
        else if(z<.13f)w=.06f+.19f*unit(&r);
        if(t==(i+1)%N&&w<.23f)w=.23f;
        a->weight=a->inhibitory?-w:w;a->eligibility=0;
    }
    valid(s);
}
static Task make_task(uint32_t seed,unsigned cycle,unsigned i){
    static const int schedule[COURSE]={TRIVIAL,TRIVIAL,TRIVIAL,TRIVIAL,TRIVIAL,TRIVIAL,BLOCK,IMPOSSIBLE,BAL_EASY,BAL_HARD,BAL_HARD,BOUNCE_EASY,BOUNCE_HARD,BOUNCE_HARD,BLOCK,IMPOSSIBLE,TRIVIAL,TRIVIAL,TRIVIAL,TRIVIAL,TRIVIAL,TRIVIAL,BAL_HARD,BOUNCE_EASY};
    Task t={0};t.kind=schedule[i];RNG r={mix(seed,0x5ca7a1u+cycle*0xa198u+i*0x7d1u)};
    t.noise=next(&r);
    if(is_block(t.kind)){
        t.limit=5;
        if(t.kind==TRIVIAL){t.shape=(int)(seed%4);for(int j=0;j<3;j++)t.hole[j]=t.shape;t.noise=mix(seed,0x7771u);}
        else{
            unsigned absent=next(&r)%4,layout=next(&r)%6;
            uint8_t h[3];unsigned k=0;for(unsigned j=0;j<4;j++)if(j!=absent)h[k++]=(uint8_t)j;
            for(unsigned j=0;j<3;j++)t.hole[j]=h[perm[layout][j]];
            t.shape=t.kind==IMPOSSIBLE?(int)absent:t.hole[next(&r)%3];
        }
    }else if(is_balance(t.kind)){
        t.limit=12;t.step=t.kind==BAL_HARD?4:8;t.tol=t.kind==BAL_HARD?1:12;
        t.p=24+(int)(next(&r)%5)*4;int delta=(2+(int)(next(&r)%3))*t.step;
        if(t.p+delta>64||((next(&r)&1u)&&t.p-delta>=0))delta=-delta;
        if(t.p+delta<0)delta=-delta;
        t.x=t.p+delta;
    }else {
        t.limit=t.kind==BOUNCE_HARD?36:20;t.step=8;t.tol=t.kind==BOUNCE_HARD?5:16;t.goal=t.kind==BOUNCE_HARD?2:1;
        t.x=16+(int)(next(&r)%33);t.p=32;t.y=32+(int)(next(&r)%25);t.vx=(t.kind==BOUNCE_HARD?7:4)*(next(&r)&1u?1:-1);t.vy=-8;
    }
    return t;
}
static World world(Task t){World w={0};w.x=t.x;w.p=t.p;w.y=t.y;w.vx=t.vx;w.vy=t.vy;return w;}
/* 1D horizontal rail and vertical ball trajectory. One world step per
   neural decision window; no choice oracle is used for control. */
static void ball_advance(World*w){
    w->x+=w->vx;
    if(w->x<0){w->x=-w->x;w->vx=-w->vx;}
    if(w->x>64){w->x=128-w->x;w->vx=-w->vx;}
    w->y+=w->vy;
    if(w->y>64){w->y=128-w->y;w->vy=-abs_i(w->vy);}
}
/* Outcome: +1 task success, -1 physical failure, 0 ongoing.
   Contact: -1 collision/fall, +1 bounce contact, 0 none. */
static int advance(Task t,World*w,int a){
    w->contact=0;if(a==STOP){w->finished=1;return 0;}
    if(is_block(t.kind)){
        if(a==WAIT)return 0;
        if(matches(t,a)){w->finished=1;return 1;}
        w->contact=-1;return -1; /* retry remains available */
    }
    if(is_balance(t.kind)){
        if(a==0||a==2)w->x=clipi(w->x+(a==0?-t.step:t.step),0,64);
        if(a==1){w->finished=1;if(abs_i(w->x-w->p)<=t.tol)return 1;w->contact=-1;return -1;}
        return 0;
    }
    if(a==0||a==2)w->p=clipi(w->p+(a==0?-t.step:t.step),0,64);
    ball_advance(w);
    if(w->y<=0&&w->vy<0){
        if(abs_i(w->x-w->p)>t.tol){w->contact=-1;w->finished=1;return -1;}
        w->y=-w->y;w->vy=abs_i(w->vy);w->contact=1;++w->hits;
        if(w->hits>=t.goal){w->finished=1;return 1;}
    }
    return 0;
}
/* Test-only reachability via possible paddle positions, independent of NN.
   Ensures precision tasks are genuinely solvable, not arbitrary impossible. */
static int reachable(Task t){
    if(is_block(t.kind)){for(int a=0;a<3;a++)if(matches(t,a))return 1;return 0;}
    if(is_balance(t.kind)){int dist=abs_i(t.x-t.p);return dist/t.step+1<=t.limit&&dist%t.step<=t.tol;}
    unsigned char cur[65]={0},future[65];cur[t.p]=1;World w=world(t);
    for(int tick=0;tick<t.limit;tick++){
        memset(future,0,sizeof future);
        ball_advance(&w);
        int hit=w.y<=0&&w.vy<0;
        for(int p=0;p<=64;p++)if(cur[p])for(int a=-1;a<=1;a++){
            int np=clipi(p+a*t.step,0,64);
            if(!hit||abs_i(np-w.x)<=t.tol)future[np]=1;
        }
        int any=0;for(int p=0;p<=64;p++)any|=future[p];if(!any)return 0;
        if(hit){w.y=-w.y;w.vy=abs_i(w.vy);if(++w.hits>=t.goal)return 1;}
        memcpy(cur,future,sizeof cur);
    }
    return 0;
}
static void verify_course(unsigned seeds,unsigned rounds){
    unsigned possible=0,impossible=0;
    for(unsigned k=0;k<seeds;k++)for(unsigned c=0;c<rounds;c++)for(unsigned i=0;i<COURSE;i++){
        Task t=make_task(17001u+709u*k,c,i);int can=reachable(t);
        if(can!=(t.kind!=IMPOSSIBLE))fail("course reachability");
        if(can)++possible;else ++impossible;
    }
    printf("PASS | physics reachability: %u solvable (including precision balance and bounce), %u deliberately impossible\n",possible,impossible);
}
static double chem_mean(const SNet*s,unsigned ch){double a=0;for(unsigned r=0;r<s->r;r++)a+=s->field[r][ch];return a/s->r;}
static void trace_init(Trace*t,const SNet*s){memset(t,0,sizeof *t);for(unsigned ch=0;ch<BN_C;ch++)t->before[ch]=t->min[ch]=t->max[ch]=chem_mean(s,ch);}
static void track_step(SNet*s,Trace*t,const float input[][BN_D]){
    credit_scale_step(s,input);unsigned n=0;
    for(unsigned i=0;i<N;i++)if(s->cell[i].fired){t->unique[i]=1;++n;}
    t->spikes+=n;t->ticks++;if(n>t->peak)t->peak=n;
    for(unsigned ch=0;ch<BN_C;ch++){double v=chem_mean(s,ch);if(v<t->min[ch])t->min[ch]=v;if(v>t->max[ch])t->max[ch]=v;}
}
static void pos(float out[36],unsigned view,int x){
    x=clipi(x,0,64);unsigned k=(unsigned)x/8;float f=(float)(x%8)/8.0f;
    out[view*9+k]+=(1.0f-f)*3.8f;if(k<8)out[view*9+k+1]+=f*3.8f;
}
static void sense(Task t,World*w,float input[36]){
    for(unsigned i=0;i<36;i++)input[i]=.10f;
    if(is_block(t.kind)){
        unsigned img[4]={masks[t.shape],masks[t.hole[0]],masks[t.hole[1]],masks[t.hole[2]]};
        for(unsigned i=0;i<36;i++)if((img[i/9]>>(i%9))&1u)input[i]=3.8f;
    }else{
        pos(input,0,w->x);pos(input,1,w->p);
        if(is_balance(t.kind)){
            pos(input,2,t.tol*4);
            /* static load/contact geometry only; no displacement or target label */
            pos(input,3,32);
        }else{
            pos(input,2,w->y);
            input[27+(w->vx>0?0:1)]=3.7f;
            input[27+(w->vy>0?3:4)]=3.7f;
            input[27+7]=.2f+.17f*(float)t.tol;
        }
    }
}
static Decision decide(SNet*s,Task t,World*w,Trace*trace,unsigned window){
    RNG r={mix(t.noise,0x3300123u+window*0x987u)};
    float scenery[36],noise[4];sense(t,w,scenery);
    for(unsigned i=0;i<36;i++)scenery[i]*=.96f+.08f*unit(&r);
    for(unsigned a=0;a<4;a++)noise[a]=.85f*unit(&r);
    Decision d={WAIT,{0,0,0,0}};
    for(unsigned tick=0;tick<WINDOW;tick++){
        memset(s->input,0,N*sizeof *s->input);
        for(unsigned i=0;i<36;i++){s->input[i][0]=scenery[i];s->input[i][1]=scenery[i];}
        unsigned context=is_block(t.kind)?36:is_balance(t.kind)?37:38;
        s->input[context][0]=3.0f;s->input[context][1]=3.0f;
        for(unsigned a=0;a<4;a++)for(unsigned k=0;k<10;k++){
            unsigned i=60+a*10+k;s->input[i][2]=.35f+noise[a];s->input[i][3]=.35f+noise[a];
        }
        track_step(s,trace,s->input);
        if(tick>=4)for(unsigned a=0;a<4;a++)for(unsigned k=0;k<10;k++)d.count[a]+=s->cell[60+10*a+k].fired;
    }
    unsigned top=0,second=0;int winner=WAIT;
    for(int a=0;a<4;a++){if(d.count[a]>top){second=top;top=d.count[a];winner=a;}else if(d.count[a]>second)second=d.count[a];}
    if(top>=2&&top>second)d.action=winner;
    return d;
}
static void feedback(SNet*s,Trace*t,int contact,int chem,float gain){
    /* Additive, bounded pulses over the ongoing state instead of resetting
       the field to baseline. Same dose and timing in all feedback arms;
       endogenous release/diffusion/decay continues. */
    for(unsigned tick=0;tick<OUTCOME;tick++){
        memset(s->input,0,N*sizeof *s->input);
        if(contact&&tick<6){s->input[39][0]=3.1f;s->input[39][1]=3.1f;}
        if(chem)for(unsigned r=0;r<s->r;r++){
            if(chem>0){
                s->field[r][DA]=fminf(1.0f,s->field[r][DA]+.30f*gain/OUTCOME);
                s->field[r][END]=fminf(1.0f,s->field[r][END]+.10f*gain/OUTCOME);
            }else if(tick<8)s->field[r][DA]=fmaxf(0.0f,s->field[r][DA]-.18f/8.0f);
            else {s->field[r][OXT]=fminf(1.0f,s->field[r][OXT]+.14f/8.0f);s->field[r][NE]=fminf(1.0f,s->field[r][NE]+.08f/8.0f);}
        }
        track_step(s,t,s->input);
    }
}
/* Ignore just the learning-enable flag for physiological continuity check.
   No cell, synapse, field, pretrace, or tick is changed here. */
static uint64_t phys_digest(const SNet*s){SNet view=*s;view.learning=0;return scale_digest(&view);}
static Score task_run(SNet*s,Task t,uint32_t seed,int arm,unsigned cycle,unsigned index,int train,uint64_t *previous){
    World w=world(t);Trace trace;trace_init(&trace,s);Score z={0};z.n=1;
    uint64_t start=phys_digest(s),start_tick=s->tick;
    if(index+cycle*COURSE>0&&start!=*previous)fail("state discontinuity between tasks");
    unsigned outcome=0;
    for(int n=0;n<t.limit;n++){
        Decision d=decide(s,t,&w,&trace,(unsigned)n);++z.windows;
        int oldx=w.x,oldp=w.p,oldy=w.y,oldvx=w.vx,oldvy=w.vy;
        int a=d.action,event=advance(t,&w,a);
        if(a==WAIT)++z.waits;else if(a!=STOP)++z.attempts;
        if(event<0)++z.wrong;
        int pulse=train&&arm!=NEUTRAL?event:0;
        if(fprintf(windows_log,"%u,%s,%u,%u,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%u,%u,%u,%u\n",seed,names[arm],cycle,index,types[t.kind],n,a,oldx,oldp,oldy,oldvx,oldvy,w.x,w.p,w.y,w.hits,event,w.contact,w.finished,pulse,d.count[0],d.count[1],d.count[2],d.count[3])<0)fail("windows CSV");
        if(a==STOP){z.stop=1;outcome=2;break;}
        if(event||w.contact)feedback(s,&trace,w.contact,pulse,arm==MILD?.5f:1.0f);
        if(event>0){z.success=1;outcome=1;break;}
        if(w.finished){z.failed=1;outcome=3;break;}
    }
    if(!outcome){z.timeout=1;outcome=4;}
    z.hits=(unsigned)w.hits;z.ticks=trace.ticks;z.spikes=trace.spikes;
    for(unsigned i=0;i<N;i++)z.active+=trace.unique[i];
    valid(s);uint64_t end=phys_digest(s);*previous=end;
    if(fprintf(tasks_log,"%u,%s,%u,%u,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%u,%u,%u,%u,%u,%u,%u,%u,%u,%.0f,%.0f,%.0f,%u,%llu,%llu,%016llx,%016llx\n",
       seed,names[arm],cycle,index,types[t.kind],train,t.shape,t.hole[0],t.hole[1],t.hole[2],t.x,t.p,t.y,t.vx,t.vy,t.tol,t.step,t.goal,outcome,z.success,z.stop,z.failed,z.timeout,z.attempts,z.waits,z.windows,z.hits,z.active,z.ticks,z.spikes,trace.peak,(unsigned long long)start_tick,(unsigned long long)s->tick,(unsigned long long)start,(unsigned long long)end)<0)fail("tasks CSV");
    for(unsigned ch=0;ch<BN_C;ch++){
        if(fprintf(chem_log,"%u,%s,%u,%u,%s,%u,%.9g,%.9g,%.9g,%.9g\n",seed,names[arm],cycle,index,types[t.kind],ch,trace.before[ch],chem_mean(s,ch),trace.min[ch],trace.max[ch])<0)fail("chem CSV");
    }
    printf("TASK | seed=%u arm=%s cycle=%u index=%u kind=%s outcome=%u windows=%u hits=%u active=%.0f mean_spikes=%.3f tick=%llu\n",seed,names[arm],cycle,index,types[t.kind],outcome,z.windows,z.hits,z.active,z.spikes/z.ticks,(unsigned long long)s->tick);
    return z;
}
static void merge(Score*a,Score b){
    a->n+=b.n;a->success+=b.success;a->stop+=b.stop;a->timeout+=b.timeout;a->failed+=b.failed;a->attempts+=b.attempts;a->waits+=b.waits;a->windows+=b.windows;a->hits+=b.hits;a->wrong+=b.wrong;a->active+=b.active;a->ticks+=b.ticks;a->spikes+=b.spikes;
}
static double frac(double a,double b){return b?a/b:0;}
static void print_metric(unsigned seed,const char*arm,const char*phase,const char*kind,Score s){
    printf("METRIC | seed=%u arm=%s phase=%s kind=%s | n=%u success=%u (%.4f) stop=%u fail=%u timeout=%u hits=%u windows/task=%.3f active/task=%.3f spikes/tick=%.4f\n",seed,arm,phase,kind,s.n,s.success,frac(s.success,s.n),s.stop,s.failed,s.timeout,s.hits,frac(s.windows,s.n),frac(s.active,s.n),frac(s.spikes,s.ticks));
    if(fprintf(metrics_log,"%u,%s,%s,%s,%u,%u,%u,%u,%u,%u,%u,%u,%u,%.0f,%.0f,%.0f\n",seed,arm,phase,kind,s.n,s.success,s.stop,s.failed,s.timeout,s.hits,s.windows,s.attempts,s.waits,s.active,s.ticks,s.spikes)<0)fail("metric CSV");
}
static FILE *open_csv(const char *dir,const char *name,const char *header){
    char path[512];if(snprintf(path,sizeof path,"%s/%s",dir,name)>=(int)sizeof path)fail("path");
    FILE*f=fopen(path,"w");if(!f)fail("CSV open");if(fputs(header,f)<0)fail("CSV header");return f;
}
int main(int argc,char**argv){
    unsigned seeds=6,train_rounds=2,rounds=3;
    if(argc<2||argc>3||(argc==3&&strcmp(argv[2],"--short"))){fprintf(stderr,"Usage: %s logdir [--short]\n",argv[0]);return 2;}
    if(argc==3){seeds=1;train_rounds=1;rounds=2;}
    tasks_log=open_csv(argv[1],"tasks.csv","seed,arm,cycle,index,kind,train,shape,hole0,hole1,hole2,initial_x,initial_p,initial_y,initial_vx,initial_vy,tolerance,step,goal,outcome,success,stop,failed,timeout,attempts,waits,windows,hits,active,ticks,spikes,peak,start_tick,end_tick,start_digest,end_digest\n");
    windows_log=open_csv(argv[1],"windows.csv","seed,arm,cycle,index,kind,window,action,x_before,p_before,y_before,vx_before,vy_before,x_after,p_after,y_after,hits,event,contact,finished,chemical,spikes0,spikes1,spikes2,spikes_stop\n");
    chem_log=open_csv(argv[1],"chemistry.csv","seed,arm,cycle,index,kind,channel,start_mean,end_mean,min_mean,max_mean\n");
    metrics_log=open_csv(argv[1],"metrics.csv","seed,arm,phase,kind,n,success,stop,failed,timeout,hits,windows,attempts,waits,active_sum,ticks,spikes\n");
    (void)bn_fp_enter();
    printf("=== BN09 R14 CONTINUOUS COURSE | seeds=%u train_rounds=%u total_rounds=%u tasks_per_round=%u ===\n",seeds,train_rounds,rounds,COURSE);
    puts("PRIMARY predeclared: assessment full vs locked on all solvable tasks gain >=.15; each family >=.50; impossible stop rate >=.60 and >=.15 above solvable stop rate; >=4/6 seeds beat locked by >=.10. Repetition and chemistry descriptive.");
    puts("NO neural reset after initial allocation: physical-state digest and tick chain checked. Assessment disables synaptic learning/external pulses only; all state continues.");
    verify_course(seeds,rounds);
    Score combined[ARMS][2][KINDS]={0},repeats[ARMS][2]={0};
    unsigned robust=0;double seed_fit[MAX_SEEDS][ARMS]={0};
    for(unsigned k=0;k<seeds;k++){
        uint32_t seed=17001u+709u*k;
        for(int arm=0;arm<ARMS;arm++){
            SNet s;alloc(&s);init(&s,seed);uint64_t prev=0;
            Score grouped[2][KINDS]={0};Score rep[2]={0};
            for(unsigned cycle=0;cycle<rounds;cycle++){
                int training=cycle<train_rounds;s.learning=(uint8_t)(training&&arm!=LOCKED);
                for(unsigned i=0;i<COURSE;i++){
                    Task t=make_task(seed,cycle,i);Score z=task_run(&s,t,seed,arm,cycle,i,training,&prev);
                    merge(&grouped[!training][t.kind],z);
                    if(!training&&t.kind==TRIVIAL)merge(&rep[i<6?0:1],z);
                }
            }
            unsigned succ=0,n=0;
            for(unsigned p=0;p<2;p++)for(int j=0;j<KINDS;j++){
                print_metric(seed,names[arm],p?"assessment":"train",types[j],grouped[p][j]);
                merge(&combined[arm][p][j],grouped[p][j]);
                if(p&&j!=IMPOSSIBLE){succ+=grouped[p][j].success;n+=grouped[p][j].n;}
            }
            seed_fit[k][arm]=frac(succ,n);
            print_metric(seed,names[arm],"assessment","trivial_early",rep[0]);print_metric(seed,names[arm],"assessment","trivial_late",rep[1]);
            merge(&repeats[arm][0],rep[0]);merge(&repeats[arm][1],rep[1]);
            scale_free(&s);
        }
        robust+=seed_fit[k][FULL]-seed_fit[k][LOCKED]>=.10-1e-12;
    }
    double all[ARMS]={0},sol_stop[ARMS]={0},im_stop[ARMS]={0},fam[ARMS][3]={{0}};
    puts("=== R14 SUMMARY ===");
    for(int arm=0;arm<ARMS;arm++){
        Score solv={0},family[3]={0};
        for(unsigned j=0;j<KINDS;j++){
            Score s=combined[arm][1][j];print_metric(0,names[arm],"assessment_sum",types[j],s);
            if(j!=IMPOSSIBLE){merge(&solv,s);merge(&family[j<=IMPOSSIBLE?0:j<=BAL_HARD?1:2],s);}
        }
        all[arm]=frac(solv.success,solv.n);sol_stop[arm]=frac(solv.stop,solv.n);
        im_stop[arm]=frac(combined[arm][1][IMPOSSIBLE].stop,combined[arm][1][IMPOSSIBLE].n);
        for(unsigned j=0;j<3;j++)fam[arm][j]=frac(family[j].success,family[j].n);
        Score a=repeats[arm][0],b=repeats[arm][1];
        printf("ARM | %s | solvable=%.4f block=%.4f balance=%.4f bounce=%.4f impossible_stop=%.4f solvable_stop=%.4f | early_trivial_fit=%.4f late_trivial_fit=%.4f early_stop=%.4f late_stop=%.4f early_windows=%.3f late_windows=%.3f\n",
          names[arm],all[arm],fam[arm][0],fam[arm][1],fam[arm][2],im_stop[arm],sol_stop[arm],frac(a.success,a.n),frac(b.success,b.n),frac(a.stop,a.n),frac(b.stop,b.n),frac(a.windows,a.n),frac(b.windows,b.n));
    }
    int pass=seeds==6&&all[FULL]-all[LOCKED]>=.15&&fam[FULL][0]>=.5&&fam[FULL][1]>=.5&&fam[FULL][2]>=.5&&im_stop[FULL]>=.6&&im_stop[FULL]-sol_stop[FULL]>=.15&&robust>=4;
    printf("PRIMARY | robust=%u/%u | %s\n",robust,seeds,seeds!=6?"SMOKE ONLY":pass?"PASS":"NOT DEMONSTRATED");
    puts("CONTINUITY | all task-to-task physiological digests matched; no resets | PASS");
    puts("Boredom is not measured directly: repetition, STOP, windows and chemistry are behavioral/state indicators only.");
    if(fclose(tasks_log)||fclose(windows_log)||fclose(chem_log)||fclose(metrics_log))fail("CSV close");
}
