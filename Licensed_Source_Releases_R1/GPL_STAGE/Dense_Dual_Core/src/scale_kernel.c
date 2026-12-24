// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "r3_metrics.h"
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
#ifdef BN_EN
#include "en_hook.h"
#endif
#ifdef BN_OPT
#include "optimized.c"
#else
#include "bn09.c"
#endif
/* Identical arithmetic, compile-time layout selection. */
#if defined(BN_SOA21)||defined(BN_SOAROW)
#define TARGET(a) route_target((a)->route)
#define BRANCH(a) route_branch((a)->route)
#define INHIB(a) route_inhibitory((a)->route)
#elif defined(BN_PACK11)
typedef P11Synapse KernelSynapse;
#define ROW(s) ((s)->p11)
#define TARGET(a) route_target((a)->route)
#define BRANCH(a) route_branch((a)->route)
#define INHIB(a) route_inhibitory((a)->route)
#elif defined(BN_PACKED)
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
#if !defined(BN_SOA21)&&!defined(BN_SOAROW)
    KernelSynapse *const rows=ROW(s);
#endif
    if(input)memcpy(s->drive,input,n*sizeof *s->drive);
    else memset(s->drive,0,n*sizeof *s->drive);
    #ifdef BN_EN
    en_begin(s);
    #endif
    unsigned active=0;
    for(uint32_t i=0;i<n;i++){
        s->prev[i]=s->cell[i].fired;
        s->pretrace[i]=.90f*s->pretrace[i]+(s->prev[i]?.1f:0);
        active|=s->prev[i];
        if(s->facil_mode!=FACIL_OFF)s->facil_ca[i]*=s->facil_decay;
    }
    if(active){
        for(uint32_t i=0;i<n;i++)if(s->prev[i]){
            size_t begin=(size_t)i*fanout;
            for(size_t p=begin;p<begin+fanout;p++){
                #if defined(BN_SOA21)
                const PSynapse local=soa_read21(s,p);const PSynapse*a=&local;
#elif defined(BN_SOAROW)
                const PSynapse local=soa_readrow(s,p,i);const PSynapse*a=&local;
#elif defined(BN_PACK11)
                const PSynapse local=p11_read(&rows[p]);const PSynapse*a=&local;
#else
                const KernelSynapse *a=&rows[p];
#endif
                if(s->facil_mode==FACIL_DYNAMIC)s->drive[TARGET(a)][BRANCH(a)]+=a->weight*(1.f+s->facil_gain*s->facil_ca[i]);
                else if(s->facil_mode==FACIL_TONIC)s->drive[TARGET(a)][BRANCH(a)]+=a->weight*s->facil_tonic;
                else s->drive[TARGET(a)][BRANCH(a)]+=a->weight;
            }
        }
    }
    if(s->facil_mode!=FACIL_OFF)for(uint32_t i=0;i<n;i++)if(s->prev[i])
        s->facil_ca[i]+=s->facil_increment*(1.f-s->facil_ca[i]);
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
        cell_step_delta(&s->cell[i],s->drive[i],s->delta[r],s->base[r],s->mask[r]);
#else
        cell_step_delta(&s->cell[i],s->drive[i],s->delta[r],s->base[r]);
#endif
    }
    #ifdef BN_EN
    en_before_native_release(s);
    #endif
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
    #ifdef BN_EN
    en_after_native_release(s,input);
    #endif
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
                #if defined(BN_SOA21)
                PSynapse local=soa_read21(s,p);PSynapse*a=&local;
#elif defined(BN_SOAROW)
                PSynapse local=soa_readrow(s,p,source);PSynapse*a=&local;
#elif defined(BN_PACK11)
                PSynapse local=p11_read(&rows[p]);PSynapse*a=&local;
#else
                KernelSynapse *a=&rows[p];
#endif
                uint32_t target=TARGET(a);
                const int post=s->cell[target].fired;
#ifdef BN_CREDIT
                /* Experimental R12: local pre/post eligibility outlives the
                   decision window. A DA deviation gates consolidation; other
                   chemistry still modulates the neuron and plasticity gain.
                   No correct-action ID or target label reaches this kernel. */
                float e=clip(r3_decay*a->eligibility+(post?.15f*trace:0)-(pre&&!post?.012f:0),-1,1);
                a->eligibility=e;
                const float da=s->delta[region_of(target)][DA];
                const float gate=da>.045f?da-.045f:da<-.045f?da+.045f:0.0f;
                const float gain=bn_read_receptor(&s->cell[target],DA)*(1.0f+.25f*s->plastic[target]);
                float oldw=a->weight, delta=r3_alpha*gate*gain*e; a->weight=clip(oldw+delta,INHIB(a)?-3:0,INHIB(a)?0:3); if(r3_meter){r3_meter->actual+=fabs((double)a->weight-oldw);r3_meter->attempted+=fabs((double)delta);if(INHIB(a))r3_meter->inh+=fabs((double)a->weight-oldw);else r3_meter->exc+=fabs((double)a->weight-oldw);}
#else
                float e=clip(.94f*a->eligibility+(post?trace:0)-(pre&&!post?.08f:0),-1,1);
                a->eligibility=e;
                a->weight=clip(a->weight+.012f*s->plastic[target]*e,INHIB(a)?-3:0,INHIB(a)?0:3);
#endif
#if defined(BN_SOA21)||defined(BN_SOAROW)
                s->sw[p]=a->weight;s->se[p]=a->eligibility;
#elif defined(BN_PACK11)
                p11_write_lanes(&rows[p],a);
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
    #ifdef BN_EN
    en_after_diffusion(s);
    #endif
    for(uint32_t r=0;r<rn;r++)for(unsigned k=0;k<BN_C;k++)
        s->field[r][k]=bn_baseline[k]+(s->field[r][k]-bn_baseline[k])*decay_factor[k];
    #ifdef BN_EN
    en_after_decay(s);
    #endif
    s->tick++;
}
