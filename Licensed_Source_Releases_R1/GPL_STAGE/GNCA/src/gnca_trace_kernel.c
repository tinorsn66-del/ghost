// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include <stdlib.h>
/* Each variant is a separately compiled translation unit and owns its state. */
#define CAT2(a,b) a##b
#define CAT(a,b) CAT2(a,b)
#define bn_names CAT(PREFIX,bn_names)
#define bn_baseline CAT(PREFIX,bn_baseline)
#define bn_half_life CAT(PREFIX,bn_half_life)
#define bn_region CAT(PREFIX,bn_region)
#define bn_cell_init CAT(PREFIX,bn_cell_init)
#define bn_field_init CAT(PREFIX,bn_field_init)
#define bn_network_init CAT(PREFIX,bn_network_init)
#define bn_modulation CAT(PREFIX,bn_modulation)
#define bn_cell_step CAT(PREFIX,bn_cell_step)
#define bn_release CAT(PREFIX,bn_release)
#define bn_field_diffuse CAT(PREFIX,bn_field_diffuse)
#define bn_field_decay CAT(PREFIX,bn_field_decay)
#define bn_plasticity CAT(PREFIX,bn_plasticity)
#define bn_step CAT(PREFIX,bn_step)
#define bn_cell_valid CAT(PREFIX,bn_cell_valid)
#define bn_network_valid CAT(PREFIX,bn_network_valid)
#include "bn09.h"
#include "scale.h"
#ifdef BN_OPT
#include "gnca_optimized.c"
#else
#include "bn09.c"
#endif
/* Identical arithmetic, compile-time layout selection. */
#ifdef BN_PACKED
typedef PSynapse KernelSynapse;
#define ROW(s) ((s)->psyn)
#define TARGET(a) route_target((a)->route)
#define BRANCH(a) route_branch((a)->route)
#define INHIB(a) route_inhibitory((a)->route)
#else
typedef SSynapse KernelSynapse;
#define ROW(s) ((s)->syn)
#define TARGET(a) ((a)->target)
#define BRANCH(a) ((a)->branch)
#define INHIB(a) ((a)->inhibitory)
#endif
/* Variable-size synchronous driver. R04 and R06 cell kernels above
   retain the same FP32/FTZ equations and numerical evaluation order. */
static inline uint32_t region_of(uint32_t i){return (i*3u)/10u;}
void CAT(PREFIX,scale_step)(SNet *s,const float input[][BN_D]){
    uint32_t n=s->n,rn=s->r;
    const uint32_t fanout=s->fanout;
    KernelSynapse *const rows=ROW(s);
    if(input)memcpy(s->drive,input,n*sizeof *s->drive);
    else memset(s->drive,0,n*sizeof *s->drive);
    BNCell before[100]; float before_field[30][BN_C]; if(gnca_enabled){if(n!=100||fanout!=99||rn!=30) abort();memcpy(before,s->cell,n*sizeof *before);memcpy(before_field,s->field,rn*sizeof *s->field);gnca_tick=s->tick;}
    unsigned active=0;
    for(uint32_t i=0;i<n;i++){
        s->prev[i]=s->cell[i].fired;
        s->pretrace[i]=.90f*s->pretrace[i]+(s->prev[i]?.1f:0);
        active|=s->prev[i];
    }
    if(active){
        for(uint32_t i=0;i<n;i++)if(s->prev[i]){
            size_t begin=(size_t)i*fanout;
            for(size_t p=begin;p<begin+fanout;p++){
                const KernelSynapse *a=&rows[p];
                s->drive[TARGET(a)][BRANCH(a)]+=a->weight;
            }
        }
    }
    memcpy(s->release,s->field,rn*sizeof *s->field);
    for(uint32_t r=0;r<rn;r++){
        make_delta(s->delta[r],s->field[r]);
#ifdef BN_OPT
        s->mask[r]=active_delta(s->delta[r]);
#endif
        for(unsigned k=0;k<BN_C;k++)s->base[r][k]=1.0f-.6f*s->delta[r][k];
    }
    for(uint32_t i=0;i<n;i++){
        uint32_t r=region_of(i);
#ifdef BN_OPT
        if(gnca_enabled){gnca_id=i;gnca_external=input?input[i]:NULL;}
        cell_step_delta(&s->cell[i],s->drive[i],s->delta[r],s->base[r],s->mask[r]);
#else
        cell_step_delta(&s->cell[i],s->drive[i],s->delta[r],s->base[r]);
#endif
    }
    if(gnca_enabled){
        for(unsigned source=0;source<n;source++)if(s->prev[source])for(unsigned p=source*fanout;p<(source+1)*fanout;p++){
            const KernelSynapse *edge=&rows[p];unsigned target=TARGET(edge),branch=BRANCH(edge),r=region_of(target);
            float drive[BN_D];memcpy(drive,s->drive[target],sizeof drive);
            float sum=input?input[target][branch]:0.f;
            // Exactly source-major, same FP32 additions, no subtraction approximation.
            for(unsigned k=0;k<n;k++)if(k!=target&&s->prev[k]){
                unsigned q=k*fanout+target-(target>k);const KernelSynapse *a=&rows[q];
                if(TARGET(a)!=target)abort();
                if(q!=p&&BRANCH(a)==branch)sum+=a->weight;
            }
            drive[branch]=sum;BNCell cf=before[target];
            gnca_enabled=0;cell_step_delta(&cf,drive,s->delta[r],s->base[r],s->mask[r]);gnca_enabled=1;
            float actual=s->cell[target].dendrite[branch],without=cf.dendrite[branch];
            float contribution=actual/(1+.12f*fabsf(actual))-without/(1+.12f*fabsf(without));
            fprintf(gnca_edges,"%s,%llu,%u,%u,%u,%u,%.9g,%u,%.9g,%.9g,%.9g,%.9g,%.9g,%u,%u,%.9g,%.9g,%.9g\n",gnca_phase,(unsigned long long)gnca_tick,p,source,target,branch,edge->weight,INHIB(edge),s->drive[target][branch],sum,actual,without,contribution,s->cell[target].fired,cf.fired,s->cell[target].last_current,cf.last_current,edge->eligibility);
        }
    }
    for(uint32_t i=0;i<n;i++){
        if(!s->cell[i].fired)continue;
        uint32_t r=region_of(i);
        float local[BN_C];
        memcpy(local,s->field[r],sizeof local);
#ifdef BN_OPT
        release_delta(&s->cell[i],local,s->delta[r],s->mask[r]);
#else
        release_delta(&s->cell[i],local,s->delta[r]);
#endif
        for(unsigned k=0;k<BN_C;k++)s->release[r][k]+=local[k]-s->field[r][k];
    }
    for(uint32_t r=0;r<rn;r++)for(unsigned k=0;k<BN_C;k++)
        s->release[r][k]=clip(s->release[r][k],0,1);
    if(s->learning){
        for(uint32_t i=0;i<n;i++){
            uint32_t r=region_of(i);
#ifdef BN_OPT
            s->plastic[i]=mod_plastic(&s->cell[i],s->delta[r],s->mask[r]);
#else
            s->plastic[i]=mod_plastic(&s->cell[i],s->delta[r]);
#endif
        }
        /* Source-major traversal removes runtime per-edge division.
           All slots still learn; arithmetic and ordering unchanged. */
        for(uint32_t source=0;source<n;source++){
            const int pre=s->prev[source];const float trace=s->pretrace[source];
            size_t begin=(size_t)source*fanout;
            for(size_t p=begin;p<begin+fanout;p++){
                KernelSynapse *a=&rows[p];uint32_t target=TARGET(a);
                const int post=s->cell[target].fired;
#ifdef BN_CREDIT
                /* Experimental R12: local pre/post eligibility outlives the
                   decision window. A DA deviation gates consolidation; other
                   chemistry still modulates the neuron and plasticity gain.
                   No correct-action ID or target label reaches this kernel. */
                float gnca_w0=a->weight,gnca_e0=a->eligibility;
                float e=clip(.985f*a->eligibility+(post?.15f*trace:0)-(pre&&!post?.012f:0),-1,1);
                a->eligibility=e;
                const float da=s->delta[region_of(target)][DA];
                const float gate=da>.045f?da-.045f:da<-.045f?da+.045f:0.0f;
                const float gain=bn_read_receptor(&s->cell[target],DA)*(1.0f+.25f*s->plastic[target]);
                a->weight=clip(a->weight+.035f*gate*gain*e,INHIB(a)?-3:0,INHIB(a)?0:3);
                if(gnca_enabled&&(a->weight!=gnca_w0||a->eligibility!=gnca_e0))fprintf(gnca_weights,"%s,%llu,%zu,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%u,%u\n",gnca_phase,(unsigned long long)gnca_tick,p,gnca_w0,a->weight,gnca_e0,a->eligibility,gate,gain,pre,post);
#else
                float e=clip(.94f*a->eligibility+(post?trace:0)-(pre&&!post?.08f:0),-1,1);
                a->eligibility=e;
                a->weight=clip(a->weight+.012f*s->plastic[target]*e,INHIB(a)?-3:0,INHIB(a)?0:3);
#endif
            }
        }
    }
    /* Exact original two-pass order: diffusion from snapshot, then decay. */
    for(uint32_t r=0;r<rn;r++)for(unsigned k=0;k<BN_C;k++){
        float x=s->release[r][k],d=0;
        if(r)d+=.025f*(s->release[r-1][k]-x);
        if(r+1<rn)d+=.025f*(s->release[r+1][k]-x);
        s->field[r][k]=x+d;
    }
    for(uint32_t r=0;r<rn;r++)for(unsigned k=0;k<BN_C;k++)
        s->field[r][k]=bn_baseline[k]+(s->field[r][k]-bn_baseline[k])*decay_factor[k];
    if(gnca_enabled)for(unsigned r=0;r<rn;r++)for(unsigned ch=0;ch<BN_C;ch++)fprintf(gnca_regions,"%s,%llu,%u,%u,%.9g,%.9g,%.9g\n",gnca_phase,(unsigned long long)gnca_tick,r,ch,before_field[r][ch],s->release[r][ch],s->field[r][ch]);
    s->tick++;
}
