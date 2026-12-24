// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "peptides.h"
#include <math.h>
#include <string.h>
const unsigned en_peptide_channels[EN_PEPTIDE_N]={7,9,10,11,13,14,18};
#define BIT(k) (UINT32_C(1)<<(k))
static float unit(float x){return !isfinite(x)||x<=0?0:x>=1?1:x;}
static float ramp(float x,float low,float span){return unit((x-low)/span);}
static uint32_t peptide_phenotype(unsigned id,uint32_t native){
    /* Synthetic deterministic cell-lineage proxy: retain any explicit peptide
       expression; GLU/GABA are compatible fast-transmitter partners. */
    const uint32_t peptides=BIT(7)|BIT(9)|BIT(10)|BIT(11)|BIT(13)|BIT(14)|BIT(18);
    uint32_t p=native&peptides;
    if(native&BIT(0)){
        switch(id%10u){
        case 0:p|=BIT(13);break; /* glutamatergic + substance P */
        case 1:p|=BIT(10);break; /* glutamatergic + oxytocin */
        case 3:p|=BIT(11);break; /* glutamatergic + vasopressin */
        case 5:p|=BIT(18)|BIT(14);break; /* orexin/dynorphin co-expression */
        case 9:p|=BIT(7);break; /* glutamatergic + beta-endorphin proxy */
        default:{static const uint32_t group[]={BIT(7),BIT(10),BIT(11),BIT(13),BIT(18)|BIT(14)};
                 p|=group[(id/10u+id%10u)%5u];break;}
        }
    }
    if(native&BIT(1))p|=(id%10u==2u||(id%2u==0u&&id%10u!=6u))?BIT(9):BIT(14);
    return p;
}
void en_peptide_init(ENPeptide*s,unsigned id,uint32_t native_mask){
    memset(s,0,sizeof *s);s->phenotype=peptide_phenotype(id,native_mask);
    for(unsigned i=0;i<EN_PEPTIDE_N;i++)if(s->phenotype&BIT(en_peptide_channels[i]))s->reserve[i]=1;
}
void en_peptide_tick(ENPeptide*s,unsigned id,uint32_t native_mask,int fired,
                     float rate,float ca,float dend,float adaptation,
                     const float conc[20],float requested[20]){
    (void)id;(void)native_mask; /* fixed phenotype registered at initialization */
    const float r=unit(rate),c=unit(ca),d=unit(dend/18.f),a=unit(adaptation/8.f),sp=fired?1.f:0.f;
    s->fast_activity=unit(s->fast_activity+.15f*(sp-s->fast_activity));
    s->slow_activity=unit(s->slow_activity+.015f*(sp-s->slow_activity));
    s->slow_calcium=unit(s->slow_calcium+.04f*(c-s->slow_calcium));
    s->dendritic_prime=unit(s->dendritic_prime+.01f*(c*d-s->dendritic_prime));
    const float gca=ramp(c,.015f,.12f);
    const float f=s->fast_activity,slow=s->slow_activity,sc=s->slow_calcium,prime=s->dendritic_prime;
    /* Distinct experimental gates. Constants are dimensionless model choices,
       not measured concentration, membrane voltage, time or dose. */
    float gate[EN_PEPTIDE_N];
    gate[0]=gca*ramp(slow+.25f*sc,.025f,.20f)*(.5f+.5f*a);
    gate[1]=gca*ramp(f,.07f,.30f)*(1.f-.35f*a);
    gate[2]=gca*ramp(prime,.005f,.10f)*(.5f+.5f*d);
    gate[3]=gca*ramp(slow+r,.04f,.28f)*(1.f-.75f*unit(conc[EN_PEPTIDE_AVP]));
    gate[4]=gca*ramp(d,.10f,.70f); 
    gate[5]=gca*ramp(f,.18f,.35f)*ramp(slow+r,.06f,.30f);
    gate[6]=gca*ramp(slow,.03f,.20f)*(.3f+.7f*d)*(1.f-.5f*a);
    static const float refill[EN_PEPTIDE_N]={.00045f,.00065f,.00030f,.00025f,.00055f,.00035f,.00040f};
    static const float maxreq[EN_PEPTIDE_N]={.012f,.018f,.010f,.009f,.020f,.008f,.013f};
    for(unsigned i=0;i<EN_PEPTIDE_N;i++){
        unsigned k=en_peptide_channels[i];s->production[i]=0;s->pending[i]=0;requested[k]=0;
        if(!(s->phenotype&BIT(k)))continue;
        float old=unit(s->reserve[i]),fill=refill[i]*(1.f-old)*(.5f+.5f*sc);
        s->reserve[i]=unit(old+fill);s->production[i]=s->reserve[i]-old;
        if(fired){float amount=s->reserve[i]*maxreq[i]*unit(gate[i]);
            s->pending[i]=fminf(s->reserve[i],amount);requested[k]=s->pending[i];
        }
    }
}
void en_peptide_commit(ENPeptide*s,const float accepted[20]){
    for(unsigned i=0;i<EN_PEPTIDE_N;i++){
        unsigned k=en_peptide_channels[i];float got=accepted[k];
        if(!(s->phenotype&BIT(k))||!isfinite(got)||got<0)got=0;
        got=fminf(got,fminf(s->pending[i],s->reserve[i]));
        s->reserve[i]-=got;s->pending[i]=0;
    }
}
