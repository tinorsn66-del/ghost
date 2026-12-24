// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "endocrine.h"
#include <math.h>
#include <string.h>
static float pos(float v){return isfinite(v)&&v>0?v:0;}
static float unit(float v){return fminf(1,pos(v));}
static float filt(float old,float x,float alpha){return unit(old+alpha*(x-old));}
static const unsigned ch[3]={EN_PRL,EN_CORT,EN_MEL};
void en_endocrine_init(ENEndocrine *s){
    memset(s,0,sizeof *s);
    /* PRL stored product; steroid/indoleamine stored precursor only. */
    s->reserve[0]=.25f; s->precursor[0]=.75f;
    s->precursor[1]=s->precursor[2]=1.f;
}
void en_endocrine_tick(ENEndocrine *s,float a,float d,float sensory,const float c[20],float requested[20]){
    a=unit(a); d=unit(d); sensory=unit(sensory);
    s->phase += 1.f/4096.f;
    if(s->phase>=1.f)s->phase-=1.f;
    s->demand_fast=filt(s->demand_fast,d,1.f/32.f);
    s->demand_slow=filt(s->demand_slow,s->demand_fast,1.f/128.f);
    s->ambient_activity=filt(s->ambient_activity,sensory,1.f/32.f);
    s->recent_activity=filt(s->recent_activity,a,1.f/512.f);
    // DA inhibits secretion, not a goal value or a reward injection.
    s->prl_drive=filt(s->prl_drive,a,1.f/32.f); // filtered activity, inhibition below
    float prl=s->prl_drive/(1.f+4.f*pos(c[5]));
    // HPA proxy: demand integrator drives product synthesis; delayed feedback suppresses it.
    s->cort_feedback=filt(s->cort_feedback,unit(c[EN_CORT]/3.f),1.f/64.f);
    s->cort_drive=filt(s->cort_drive,s->demand_slow/(1.f+8.f*s->cort_feedback),1.f/64.f);
    // Phase is a model clock, not a calibrated circadian pacemaker. Quiet alone cannot release MEL.
    float night=fmaxf(0.f,1.f-4.f*fabsf(s->phase-.75f));
    float quiet=(1.f-s->ambient_activity)*(1.f-a);
    s->mel_drive=filt(s->mel_drive,night*quiet*s->recent_activity,1.f/64.f);
    float rate[3]={.004f*prl,.008f*s->cort_drive,.006f*s->mel_drive};
    for(unsigned i=0;i<3;i++){
        // Precursor and product share unit-capacity resource; external metabolism replenishes slowly.
        float room=fmaxf(0.f,1.f-s->precursor[i]-s->reserve[i]);
        float refill=fminf(room,room/4096.f);
        float p0=s->precursor[i]; s->precursor[i]+=refill;
        s->last_replenishment[i]=s->precursor[i]-p0;
        // PRL slowly refills a vesicular product pool. CORT/MEL synthesize only under stimulus.
        // No sustained steroid/melatonin product store: cap synthesis to unmet per-tick demand.
        float synth=i==0?fminf(.0005f,fmaxf(0.f,.25f-s->reserve[i])):fmaxf(0.f,rate[i]-s->reserve[i]);
        synth=fminf(synth,s->precursor[i]);
        float before=s->precursor[i]; s->precursor[i]-=synth;
        s->last_production[i]=before-s->precursor[i];
        s->reserve[i]+=s->last_production[i];
        s->pending[i]=fminf(unit(rate[i]),s->reserve[i]);
        requested[ch[i]]=s->pending[i];
    }
}
bool en_endocrine_commit(ENEndocrine *s,const float actual[20]){
    for(unsigned i=0;i<3;i++) if(!isfinite(actual[ch[i]])||actual[ch[i]]<0||actual[ch[i]]>s->pending[i]||actual[ch[i]]>s->reserve[i])return false;
    for(unsigned i=0;i<3;i++){s->reserve[i]-=actual[ch[i]];s->pending[i]=0;}
    return true;
}
