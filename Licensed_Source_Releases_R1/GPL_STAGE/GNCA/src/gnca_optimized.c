// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "gnca_trace.h"
#include "bn09.h"
#include <math.h>
#include <string.h>

/* R06: exact sparse chemical modulation; only baseline-equal channels skipped.
 * R04: native FP32 equations and R02 ordering; configurable cold storage.
 * R02: FP64 exact-work reduction. Same model as R01; FP contraction disabled.
 * R01: FP64 deterministic, fixed-step (1 ms). Phenomenological conductance
 * model, not Hodgkin-Huxley kinetics or measured human neurochemistry.
 * All parameters below are hypotheses to be calibrated. */
const char *const bn_names[BN_C]={"GLU","GABA","ACh","GLY","ADO","DA","5HT","END","AEA","ENK","OXT","AVP","PRL","SP","DYN","NE","EPI","CORT","ORX","MEL"};
const float bn_baseline[BN_C]={.35f,.40f,.20f,.30f,.15f,.25f,.50f,.15f,.15f,.15f,.20f,.15f,.10f,.10f,.10f,.25f,.10f,.10f,.20f,.10f};
/* Model half-lives (ticks), NOT biological measurements. */
const float bn_half_life[BN_C]={20,45,80,40,120,180,240,300,100,200,600,600,500,180,200,160,160,1000,250,800};
/* FP32-rounded one-tick decay factors, exp2(-1/half_life); computed once
 * when designing the fixed-step R01, not 60 times every tick. */
static const float decay_factor[BN_C]={0x1.ee8f34dd8042fp-1f,0x1.f82c88377bf4dp-1f,0x1.fb9540d992c7ep-1f,0x1.f73442f12c8b1p-1f,0x1.fd0d14b150a9cp-1f,0x1.fe083c779d5bfp-1f,0x1.fe85fecec6fd7p-1f,0x1.fed1824b51373p-1f,0x1.fc769e9b9c35ep-1f,0x1.fe3a867bfc623p-1f,0x1.ff68aac83f92dp-1f,0x1.ff68aac83f92dp-1f,0x1.ff4a6be86b754p-1f,0x1.fe083c779d5bfp-1f,0x1.fe3a867bfc623p-1f,0x1.fdc966ea77b39p-1f,0x1.fdc966ea77b39p-1f,0x1.ffa52de61c11fp-1f,0x1.fe951836366c3p-1f,0x1.ff8e7be427b11p-1f};
/* 6 distinct functional routes: excitation, inhibition, plasticity,
 * threshold offset, recovery, and release. Signed entries are hypotheses. */

static float clip(float x,float lo,float hi){return x<lo?lo:x>hi?hi:x;}
static float relax(float x,float target,float alpha){return x+alpha*(target-x);}
unsigned bn_region(unsigned i){return i*BN_R/BN_N;}

void bn_cell_init(BNCell *c,uint32_t transmitters,unsigned id){
    unsigned k;
    memset(c,0,sizeof *c);
    c->v=-65; c->threshold=-50;
    c->gate[0]=.08f; c->gate[1]=.8f; c->gate[2]=.12f;
    c->gate[3]=.04f; c->gate[4]=.03f; c->gate[5]=.3f;
    c->transmitters=transmitters & ((UINT32_C(1)<<BN_C)-1);
    /* Independent deterministic initial values, subsequently adaptive. */
    for(k=0;k<BN_C;k++){
        uint32_t h=(uint32_t)(id+1)*UINT32_C(2654435761) ^ (uint32_t)(k+7)*UINT32_C(2246822519);
        h^=h>>16;
        bn_write_receptor(c,k,.8f+.4f*(float)(h&65535u)/65535.0f);
        bn_write_reserve(c,k,(c->transmitters & (UINT32_C(1)<<k))?1:0);
    }
}
/* The sparse routes preserve each accumulator's original channel order.
 * All zero coefficients are omitted, not approximated. */

static void make_delta(float delta[BN_C],const float chemistry[BN_C]){
    unsigned k;for(k=0;k<BN_C;k++)delta[k]=chemistry[k]-bn_baseline[k];
}

/* Exact equality, not a threshold: every nonzero deviation participates. */
static uint32_t active_delta(const float delta[BN_C]){
    uint32_t mask=0;
    for(unsigned k=0;k<BN_C;k++)if(delta[k]!=0.0f)mask|=UINT32_C(1)<<k;
    return mask;
}
static BNMod mod_all(const BNCell *c,const float delta[BN_C]){
    BNMod m={{0}};
    {
        const float x=delta[0]*bn_read_receptor(c,0);
        m.effect[EXC]+=x*(.8f);
        m.effect[PLASTIC]+=x*(.1f);
        m.effect[RELEASE]+=x*(.1f);
    }
    {
        const float x=delta[1]*bn_read_receptor(c,1);
        m.effect[INH]+=x*(.9f);
        m.effect[RECOVERY]+=x*(.2f);
    }
    {
        const float x=delta[2]*bn_read_receptor(c,2);
        m.effect[EXC]+=x*(.3f);
        m.effect[PLASTIC]+=x*(.6f);
        m.effect[THRESH]+=x*(-.35f);
        m.effect[RELEASE]+=x*(.2f);
    }
    {
        const float x=delta[3]*bn_read_receptor(c,3);
        m.effect[INH]+=x*(.65f);
        m.effect[RECOVERY]+=x*(.15f);
    }
    {
        const float x=delta[4]*bn_read_receptor(c,4);
        m.effect[INH]+=x*(.25f);
        m.effect[PLASTIC]+=x*(-.2f);
        m.effect[THRESH]+=x*(.25f);
        m.effect[RECOVERY]+=x*(.5f);
        m.effect[RELEASE]+=x*(-.35f);
    }
    {
        const float x=delta[5]*bn_read_receptor(c,5);
        m.effect[EXC]+=x*(.1f);
        m.effect[PLASTIC]+=x*(1);
        m.effect[THRESH]+=x*(-.12f);
        m.effect[RELEASE]+=x*(.25f);
    }
    {
        const float x=delta[6]*bn_read_receptor(c,6);
        m.effect[EXC]+=x*(.05f);
        m.effect[INH]+=x*(.15f);
        m.effect[PLASTIC]+=x*(.15f);
        m.effect[THRESH]+=x*(.1f);
        m.effect[RECOVERY]+=x*(.2f);
    }
    {
        const float x=delta[7]*bn_read_receptor(c,7);
        m.effect[INH]+=x*(.12f);
        m.effect[PLASTIC]+=x*(.1f);
        m.effect[THRESH]+=x*(.15f);
        m.effect[RECOVERY]+=x*(-.25f);
    }
    {
        const float x=delta[8]*bn_read_receptor(c,8);
        m.effect[INH]+=x*(.10f);
        m.effect[PLASTIC]+=x*(.3f);
        m.effect[RELEASE]+=x*(-.55f);
    }
    {
        const float x=delta[9]*bn_read_receptor(c,9);
        m.effect[INH]+=x*(.15f);
        m.effect[PLASTIC]+=x*(.12f);
        m.effect[RECOVERY]+=x*(-.15f);
        m.effect[RELEASE]+=x*(-.1f);
    }
    {
        const float x=delta[10]*bn_read_receptor(c,10);
        m.effect[EXC]+=x*(.05f);
        m.effect[PLASTIC]+=x*(.35f);
        m.effect[THRESH]+=x*(-.1f);
        m.effect[RELEASE]+=x*(.1f);
    }
    {
        const float x=delta[11]*bn_read_receptor(c,11);
        m.effect[EXC]+=x*(.08f);
        m.effect[PLASTIC]+=x*(.1f);
        m.effect[THRESH]+=x*(.15f);
        m.effect[RELEASE]+=x*(.1f);
    }
    {
        const float x=delta[12]*bn_read_receptor(c,12);
        m.effect[PLASTIC]+=x*(-.2f);
        m.effect[THRESH]+=x*(.1f);
        m.effect[RECOVERY]+=x*(.2f);
    }
    {
        const float x=delta[13]*bn_read_receptor(c,13);
        m.effect[EXC]+=x*(.2f);
        m.effect[PLASTIC]+=x*(.15f);
        m.effect[THRESH]+=x*(-.2f);
        m.effect[RELEASE]+=x*(.1f);
    }
    {
        const float x=delta[14]*bn_read_receptor(c,14);
        m.effect[INH]+=x*(.15f);
        m.effect[PLASTIC]+=x*(-.3f);
        m.effect[THRESH]+=x*(.15f);
        m.effect[RELEASE]+=x*(-.2f);
    }
    {
        const float x=delta[15]*bn_read_receptor(c,15);
        m.effect[EXC]+=x*(.3f);
        m.effect[PLASTIC]+=x*(.4f);
        m.effect[THRESH]+=x*(-.6f);
        m.effect[RELEASE]+=x*(.15f);
    }
    {
        const float x=delta[16]*bn_read_receptor(c,16);
        m.effect[EXC]+=x*(.15f);
        m.effect[PLASTIC]+=x*(.15f);
        m.effect[THRESH]+=x*(-.2f);
        m.effect[RELEASE]+=x*(.12f);
    }
    {
        const float x=delta[17]*bn_read_receptor(c,17);
        m.effect[INH]+=x*(.1f);
        m.effect[PLASTIC]+=x*(-.45f);
        m.effect[THRESH]+=x*(.15f);
        m.effect[RECOVERY]+=x*(.45f);
        m.effect[RELEASE]+=x*(-.1f);
    }
    {
        const float x=delta[18]*bn_read_receptor(c,18);
        m.effect[EXC]+=x*(.3f);
        m.effect[PLASTIC]+=x*(.1f);
        m.effect[THRESH]+=x*(-.4f);
        m.effect[RECOVERY]+=x*(-.15f);
        m.effect[RELEASE]+=x*(.1f);
    }
    {
        const float x=delta[19]*bn_read_receptor(c,19);
        m.effect[INH]+=x*(.2f);
        m.effect[PLASTIC]+=x*(-.25f);
        m.effect[THRESH]+=x*(.25f);
        m.effect[RECOVERY]+=x*(.4f);
        m.effect[RELEASE]+=x*(-.15f);
    }
    m.effect[EXC]=clip(m.effect[EXC],-1,1);
    m.effect[INH]=clip(m.effect[INH],-1,1);
    m.effect[PLASTIC]=clip(m.effect[PLASTIC],-1,1);
    m.effect[THRESH]=clip(m.effect[THRESH],-1,1);
    m.effect[RECOVERY]=clip(m.effect[RECOVERY],-1,1);
    m.effect[RELEASE]=clip(m.effect[RELEASE],-1,1);
    return m;
}

static BNMod mod_cell(const BNCell *c,const float delta[BN_C],uint32_t mask){
    BNMod m={{0}};
#ifdef BN_MASK
    mask &= (1u<<0)|(1u<<1)|(1u<<2)|(1u<<3)|(1u<<4)|(1u<<5)|(1u<<6)|(1u<<7)|(1u<<8)|(1u<<9)|(1u<<10)|(1u<<11)|(1u<<12)|(1u<<13)|(1u<<14)|(1u<<15)|(1u<<16)|(1u<<17)|(1u<<18)|(1u<<19);
    while(mask){
        unsigned k=(unsigned)__builtin_ctz(mask);
        mask&=mask-1;
        switch(k){
        case 0: {
            const float x=delta[0]*bn_read_receptor(c,0);
            m.effect[EXC]+=x*(.8f);
            break;
        }
        case 1: {
            const float x=delta[1]*bn_read_receptor(c,1);
            m.effect[INH]+=x*(.9f);
            m.effect[RECOVERY]+=x*(.2f);
            break;
        }
        case 2: {
            const float x=delta[2]*bn_read_receptor(c,2);
            m.effect[EXC]+=x*(.3f);
            m.effect[THRESH]+=x*(-.35f);
            break;
        }
        case 3: {
            const float x=delta[3]*bn_read_receptor(c,3);
            m.effect[INH]+=x*(.65f);
            m.effect[RECOVERY]+=x*(.15f);
            break;
        }
        case 4: {
            const float x=delta[4]*bn_read_receptor(c,4);
            m.effect[INH]+=x*(.25f);
            m.effect[THRESH]+=x*(.25f);
            m.effect[RECOVERY]+=x*(.5f);
            break;
        }
        case 5: {
            const float x=delta[5]*bn_read_receptor(c,5);
            m.effect[EXC]+=x*(.1f);
            m.effect[THRESH]+=x*(-.12f);
            break;
        }
        case 6: {
            const float x=delta[6]*bn_read_receptor(c,6);
            m.effect[EXC]+=x*(.05f);
            m.effect[INH]+=x*(.15f);
            m.effect[THRESH]+=x*(.1f);
            m.effect[RECOVERY]+=x*(.2f);
            break;
        }
        case 7: {
            const float x=delta[7]*bn_read_receptor(c,7);
            m.effect[INH]+=x*(.12f);
            m.effect[THRESH]+=x*(.15f);
            m.effect[RECOVERY]+=x*(-.25f);
            break;
        }
        case 8: {
            const float x=delta[8]*bn_read_receptor(c,8);
            m.effect[INH]+=x*(.10f);
            break;
        }
        case 9: {
            const float x=delta[9]*bn_read_receptor(c,9);
            m.effect[INH]+=x*(.15f);
            m.effect[RECOVERY]+=x*(-.15f);
            break;
        }
        case 10: {
            const float x=delta[10]*bn_read_receptor(c,10);
            m.effect[EXC]+=x*(.05f);
            m.effect[THRESH]+=x*(-.1f);
            break;
        }
        case 11: {
            const float x=delta[11]*bn_read_receptor(c,11);
            m.effect[EXC]+=x*(.08f);
            m.effect[THRESH]+=x*(.15f);
            break;
        }
        case 12: {
            const float x=delta[12]*bn_read_receptor(c,12);
            m.effect[THRESH]+=x*(.1f);
            m.effect[RECOVERY]+=x*(.2f);
            break;
        }
        case 13: {
            const float x=delta[13]*bn_read_receptor(c,13);
            m.effect[EXC]+=x*(.2f);
            m.effect[THRESH]+=x*(-.2f);
            break;
        }
        case 14: {
            const float x=delta[14]*bn_read_receptor(c,14);
            m.effect[INH]+=x*(.15f);
            m.effect[THRESH]+=x*(.15f);
            break;
        }
        case 15: {
            const float x=delta[15]*bn_read_receptor(c,15);
            m.effect[EXC]+=x*(.3f);
            m.effect[THRESH]+=x*(-.6f);
            break;
        }
        case 16: {
            const float x=delta[16]*bn_read_receptor(c,16);
            m.effect[EXC]+=x*(.15f);
            m.effect[THRESH]+=x*(-.2f);
            break;
        }
        case 17: {
            const float x=delta[17]*bn_read_receptor(c,17);
            m.effect[INH]+=x*(.1f);
            m.effect[THRESH]+=x*(.15f);
            m.effect[RECOVERY]+=x*(.45f);
            break;
        }
        case 18: {
            const float x=delta[18]*bn_read_receptor(c,18);
            m.effect[EXC]+=x*(.3f);
            m.effect[THRESH]+=x*(-.4f);
            m.effect[RECOVERY]+=x*(-.15f);
            break;
        }
        case 19: {
            const float x=delta[19]*bn_read_receptor(c,19);
            m.effect[INH]+=x*(.2f);
            m.effect[THRESH]+=x*(.25f);
            m.effect[RECOVERY]+=x*(.4f);
            break;
        }
        default: break;
        }
    }
#else
    if(mask&(1u<<0)){
        const float x=delta[0]*bn_read_receptor(c,0);
        m.effect[EXC]+=x*(.8f);
    }
    if(mask&(1u<<1)){
        const float x=delta[1]*bn_read_receptor(c,1);
        m.effect[INH]+=x*(.9f);
        m.effect[RECOVERY]+=x*(.2f);
    }
    if(mask&(1u<<2)){
        const float x=delta[2]*bn_read_receptor(c,2);
        m.effect[EXC]+=x*(.3f);
        m.effect[THRESH]+=x*(-.35f);
    }
    if(mask&(1u<<3)){
        const float x=delta[3]*bn_read_receptor(c,3);
        m.effect[INH]+=x*(.65f);
        m.effect[RECOVERY]+=x*(.15f);
    }
    if(mask&(1u<<4)){
        const float x=delta[4]*bn_read_receptor(c,4);
        m.effect[INH]+=x*(.25f);
        m.effect[THRESH]+=x*(.25f);
        m.effect[RECOVERY]+=x*(.5f);
    }
    if(mask&(1u<<5)){
        const float x=delta[5]*bn_read_receptor(c,5);
        m.effect[EXC]+=x*(.1f);
        m.effect[THRESH]+=x*(-.12f);
    }
    if(mask&(1u<<6)){
        const float x=delta[6]*bn_read_receptor(c,6);
        m.effect[EXC]+=x*(.05f);
        m.effect[INH]+=x*(.15f);
        m.effect[THRESH]+=x*(.1f);
        m.effect[RECOVERY]+=x*(.2f);
    }
    if(mask&(1u<<7)){
        const float x=delta[7]*bn_read_receptor(c,7);
        m.effect[INH]+=x*(.12f);
        m.effect[THRESH]+=x*(.15f);
        m.effect[RECOVERY]+=x*(-.25f);
    }
    if(mask&(1u<<8)){
        const float x=delta[8]*bn_read_receptor(c,8);
        m.effect[INH]+=x*(.10f);
    }
    if(mask&(1u<<9)){
        const float x=delta[9]*bn_read_receptor(c,9);
        m.effect[INH]+=x*(.15f);
        m.effect[RECOVERY]+=x*(-.15f);
    }
    if(mask&(1u<<10)){
        const float x=delta[10]*bn_read_receptor(c,10);
        m.effect[EXC]+=x*(.05f);
        m.effect[THRESH]+=x*(-.1f);
    }
    if(mask&(1u<<11)){
        const float x=delta[11]*bn_read_receptor(c,11);
        m.effect[EXC]+=x*(.08f);
        m.effect[THRESH]+=x*(.15f);
    }
    if(mask&(1u<<12)){
        const float x=delta[12]*bn_read_receptor(c,12);
        m.effect[THRESH]+=x*(.1f);
        m.effect[RECOVERY]+=x*(.2f);
    }
    if(mask&(1u<<13)){
        const float x=delta[13]*bn_read_receptor(c,13);
        m.effect[EXC]+=x*(.2f);
        m.effect[THRESH]+=x*(-.2f);
    }
    if(mask&(1u<<14)){
        const float x=delta[14]*bn_read_receptor(c,14);
        m.effect[INH]+=x*(.15f);
        m.effect[THRESH]+=x*(.15f);
    }
    if(mask&(1u<<15)){
        const float x=delta[15]*bn_read_receptor(c,15);
        m.effect[EXC]+=x*(.3f);
        m.effect[THRESH]+=x*(-.6f);
    }
    if(mask&(1u<<16)){
        const float x=delta[16]*bn_read_receptor(c,16);
        m.effect[EXC]+=x*(.15f);
        m.effect[THRESH]+=x*(-.2f);
    }
    if(mask&(1u<<17)){
        const float x=delta[17]*bn_read_receptor(c,17);
        m.effect[INH]+=x*(.1f);
        m.effect[THRESH]+=x*(.15f);
        m.effect[RECOVERY]+=x*(.45f);
    }
    if(mask&(1u<<18)){
        const float x=delta[18]*bn_read_receptor(c,18);
        m.effect[EXC]+=x*(.3f);
        m.effect[THRESH]+=x*(-.4f);
        m.effect[RECOVERY]+=x*(-.15f);
    }
    if(mask&(1u<<19)){
        const float x=delta[19]*bn_read_receptor(c,19);
        m.effect[INH]+=x*(.2f);
        m.effect[THRESH]+=x*(.25f);
        m.effect[RECOVERY]+=x*(.4f);
    }
#endif
    m.effect[EXC]=clip(m.effect[EXC],-1,1);
    m.effect[INH]=clip(m.effect[INH],-1,1);
    m.effect[THRESH]=clip(m.effect[THRESH],-1,1);
    m.effect[RECOVERY]=clip(m.effect[RECOVERY],-1,1);
    return m;
}

static float mod_plastic(const BNCell *c,const float delta[BN_C],uint32_t mask){
    float m=0;
#ifdef BN_MASK
    mask &= (1u<<0)|(1u<<2)|(1u<<4)|(1u<<5)|(1u<<6)|(1u<<7)|(1u<<8)|(1u<<9)|(1u<<10)|(1u<<11)|(1u<<12)|(1u<<13)|(1u<<14)|(1u<<15)|(1u<<16)|(1u<<17)|(1u<<18)|(1u<<19);
    while(mask){
        unsigned k=(unsigned)__builtin_ctz(mask);
        mask&=mask-1;
        switch(k){
        case 0: {
            const float x=delta[0]*bn_read_receptor(c,0);
            m+=x*(.1f);
            break;
        }
        case 2: {
            const float x=delta[2]*bn_read_receptor(c,2);
            m+=x*(.6f);
            break;
        }
        case 4: {
            const float x=delta[4]*bn_read_receptor(c,4);
            m+=x*(-.2f);
            break;
        }
        case 5: {
            const float x=delta[5]*bn_read_receptor(c,5);
            m+=x*(1);
            break;
        }
        case 6: {
            const float x=delta[6]*bn_read_receptor(c,6);
            m+=x*(.15f);
            break;
        }
        case 7: {
            const float x=delta[7]*bn_read_receptor(c,7);
            m+=x*(.1f);
            break;
        }
        case 8: {
            const float x=delta[8]*bn_read_receptor(c,8);
            m+=x*(.3f);
            break;
        }
        case 9: {
            const float x=delta[9]*bn_read_receptor(c,9);
            m+=x*(.12f);
            break;
        }
        case 10: {
            const float x=delta[10]*bn_read_receptor(c,10);
            m+=x*(.35f);
            break;
        }
        case 11: {
            const float x=delta[11]*bn_read_receptor(c,11);
            m+=x*(.1f);
            break;
        }
        case 12: {
            const float x=delta[12]*bn_read_receptor(c,12);
            m+=x*(-.2f);
            break;
        }
        case 13: {
            const float x=delta[13]*bn_read_receptor(c,13);
            m+=x*(.15f);
            break;
        }
        case 14: {
            const float x=delta[14]*bn_read_receptor(c,14);
            m+=x*(-.3f);
            break;
        }
        case 15: {
            const float x=delta[15]*bn_read_receptor(c,15);
            m+=x*(.4f);
            break;
        }
        case 16: {
            const float x=delta[16]*bn_read_receptor(c,16);
            m+=x*(.15f);
            break;
        }
        case 17: {
            const float x=delta[17]*bn_read_receptor(c,17);
            m+=x*(-.45f);
            break;
        }
        case 18: {
            const float x=delta[18]*bn_read_receptor(c,18);
            m+=x*(.1f);
            break;
        }
        case 19: {
            const float x=delta[19]*bn_read_receptor(c,19);
            m+=x*(-.25f);
            break;
        }
        default: break;
        }
    }
#else
    if(mask&(1u<<0)){
        const float x=delta[0]*bn_read_receptor(c,0);
        m+=x*(.1f);
    }
    if(mask&(1u<<2)){
        const float x=delta[2]*bn_read_receptor(c,2);
        m+=x*(.6f);
    }
    if(mask&(1u<<4)){
        const float x=delta[4]*bn_read_receptor(c,4);
        m+=x*(-.2f);
    }
    if(mask&(1u<<5)){
        const float x=delta[5]*bn_read_receptor(c,5);
        m+=x*(1);
    }
    if(mask&(1u<<6)){
        const float x=delta[6]*bn_read_receptor(c,6);
        m+=x*(.15f);
    }
    if(mask&(1u<<7)){
        const float x=delta[7]*bn_read_receptor(c,7);
        m+=x*(.1f);
    }
    if(mask&(1u<<8)){
        const float x=delta[8]*bn_read_receptor(c,8);
        m+=x*(.3f);
    }
    if(mask&(1u<<9)){
        const float x=delta[9]*bn_read_receptor(c,9);
        m+=x*(.12f);
    }
    if(mask&(1u<<10)){
        const float x=delta[10]*bn_read_receptor(c,10);
        m+=x*(.35f);
    }
    if(mask&(1u<<11)){
        const float x=delta[11]*bn_read_receptor(c,11);
        m+=x*(.1f);
    }
    if(mask&(1u<<12)){
        const float x=delta[12]*bn_read_receptor(c,12);
        m+=x*(-.2f);
    }
    if(mask&(1u<<13)){
        const float x=delta[13]*bn_read_receptor(c,13);
        m+=x*(.15f);
    }
    if(mask&(1u<<14)){
        const float x=delta[14]*bn_read_receptor(c,14);
        m+=x*(-.3f);
    }
    if(mask&(1u<<15)){
        const float x=delta[15]*bn_read_receptor(c,15);
        m+=x*(.4f);
    }
    if(mask&(1u<<16)){
        const float x=delta[16]*bn_read_receptor(c,16);
        m+=x*(.15f);
    }
    if(mask&(1u<<17)){
        const float x=delta[17]*bn_read_receptor(c,17);
        m+=x*(-.45f);
    }
    if(mask&(1u<<18)){
        const float x=delta[18]*bn_read_receptor(c,18);
        m+=x*(.1f);
    }
    if(mask&(1u<<19)){
        const float x=delta[19]*bn_read_receptor(c,19);
        m+=x*(-.25f);
    }
#endif
    return clip(m,-1,1);
}

static float mod_release(const BNCell *c,const float delta[BN_C],uint32_t mask){
    float m=0;
#ifdef BN_MASK
    mask &= (1u<<0)|(1u<<2)|(1u<<4)|(1u<<5)|(1u<<8)|(1u<<9)|(1u<<10)|(1u<<11)|(1u<<13)|(1u<<14)|(1u<<15)|(1u<<16)|(1u<<17)|(1u<<18)|(1u<<19);
    while(mask){
        unsigned k=(unsigned)__builtin_ctz(mask);
        mask&=mask-1;
        switch(k){
        case 0: {
            const float x=delta[0]*bn_read_receptor(c,0);
            m+=x*(.1f);
            break;
        }
        case 2: {
            const float x=delta[2]*bn_read_receptor(c,2);
            m+=x*(.2f);
            break;
        }
        case 4: {
            const float x=delta[4]*bn_read_receptor(c,4);
            m+=x*(-.35f);
            break;
        }
        case 5: {
            const float x=delta[5]*bn_read_receptor(c,5);
            m+=x*(.25f);
            break;
        }
        case 8: {
            const float x=delta[8]*bn_read_receptor(c,8);
            m+=x*(-.55f);
            break;
        }
        case 9: {
            const float x=delta[9]*bn_read_receptor(c,9);
            m+=x*(-.1f);
            break;
        }
        case 10: {
            const float x=delta[10]*bn_read_receptor(c,10);
            m+=x*(.1f);
            break;
        }
        case 11: {
            const float x=delta[11]*bn_read_receptor(c,11);
            m+=x*(.1f);
            break;
        }
        case 13: {
            const float x=delta[13]*bn_read_receptor(c,13);
            m+=x*(.1f);
            break;
        }
        case 14: {
            const float x=delta[14]*bn_read_receptor(c,14);
            m+=x*(-.2f);
            break;
        }
        case 15: {
            const float x=delta[15]*bn_read_receptor(c,15);
            m+=x*(.15f);
            break;
        }
        case 16: {
            const float x=delta[16]*bn_read_receptor(c,16);
            m+=x*(.12f);
            break;
        }
        case 17: {
            const float x=delta[17]*bn_read_receptor(c,17);
            m+=x*(-.1f);
            break;
        }
        case 18: {
            const float x=delta[18]*bn_read_receptor(c,18);
            m+=x*(.1f);
            break;
        }
        case 19: {
            const float x=delta[19]*bn_read_receptor(c,19);
            m+=x*(-.15f);
            break;
        }
        default: break;
        }
    }
#else
    if(mask&(1u<<0)){
        const float x=delta[0]*bn_read_receptor(c,0);
        m+=x*(.1f);
    }
    if(mask&(1u<<2)){
        const float x=delta[2]*bn_read_receptor(c,2);
        m+=x*(.2f);
    }
    if(mask&(1u<<4)){
        const float x=delta[4]*bn_read_receptor(c,4);
        m+=x*(-.35f);
    }
    if(mask&(1u<<5)){
        const float x=delta[5]*bn_read_receptor(c,5);
        m+=x*(.25f);
    }
    if(mask&(1u<<8)){
        const float x=delta[8]*bn_read_receptor(c,8);
        m+=x*(-.55f);
    }
    if(mask&(1u<<9)){
        const float x=delta[9]*bn_read_receptor(c,9);
        m+=x*(-.1f);
    }
    if(mask&(1u<<10)){
        const float x=delta[10]*bn_read_receptor(c,10);
        m+=x*(.1f);
    }
    if(mask&(1u<<11)){
        const float x=delta[11]*bn_read_receptor(c,11);
        m+=x*(.1f);
    }
    if(mask&(1u<<13)){
        const float x=delta[13]*bn_read_receptor(c,13);
        m+=x*(.1f);
    }
    if(mask&(1u<<14)){
        const float x=delta[14]*bn_read_receptor(c,14);
        m+=x*(-.2f);
    }
    if(mask&(1u<<15)){
        const float x=delta[15]*bn_read_receptor(c,15);
        m+=x*(.15f);
    }
    if(mask&(1u<<16)){
        const float x=delta[16]*bn_read_receptor(c,16);
        m+=x*(.12f);
    }
    if(mask&(1u<<17)){
        const float x=delta[17]*bn_read_receptor(c,17);
        m+=x*(-.1f);
    }
    if(mask&(1u<<18)){
        const float x=delta[18]*bn_read_receptor(c,18);
        m+=x*(.1f);
    }
    if(mask&(1u<<19)){
        const float x=delta[19]*bn_read_receptor(c,19);
        m+=x*(-.15f);
    }
#endif
    return clip(m,-1,1);
}

BNMod bn_modulation(const BNCell *c,const float chemistry[BN_C]){
    float delta[BN_C];make_delta(delta,chemistry);return mod_all(c,delta);
}
static void cell_step_delta(BNCell *c,const float drive[BN_D],const float delta[BN_C],const float receptor_base[BN_C],uint32_t mask){
    unsigned k;
    const BNMod m=mod_cell(c,delta,mask);
    float v=c->v, dend=0, gna,gk,gca,gslow,gh,intrinsic, threshold;
    BNCell gnca_old; if(gnca_enabled) gnca_old=*c;
    c->fired=0;
    for(k=0;k<BN_D;k++){
        /* Branch-local leak and saturation, before somatic integration. */
        c->dendrite[k]=clip(.70f*c->dendrite[k]+drive[k],-12,12);
        dend+=c->dendrite[k]==0?c->dendrite[k]:c->dendrite[k]/(1+.12f*fabsf(c->dendrite[k]));
    }
    /* Six distinct bounded gate states with different kinetics. */
    c->gate[0]=relax(c->gate[0],clip((v+65)/30,0,1),.45f); /* Na activation */
    c->gate[1]=relax(c->gate[1],clip((-v-38)/35,0,1),.12f); /* Na inactivation */
    c->gate[2]=relax(c->gate[2],clip((v+70)/45,0,1),.10f); /* K activation */
    c->gate[3]=relax(c->gate[3],clip((v+55)/40,0,1),.07f); /* Ca activation */
    c->gate[4]=relax(c->gate[4],clip((float)c->gate[3]*.85f+(float)c->rate*2,0,1),.025f); /* slow K */
    c->gate[5]=relax(c->gate[5],clip((-v-55)/35,0,1),.045f); /* HCN-like */
    gna=.11f*c->gate[0]*c->gate[0]*c->gate[0]*c->gate[1];
    gk=.22f*c->gate[2]*c->gate[2]*c->gate[2]*c->gate[2];
    gca=.025f*c->gate[3]*c->gate[3];
    gslow=.07f*c->gate[4];
    gh=.018f*c->gate[5];
    intrinsic=.09f*(-66-v)+gna*(50-v)+gk*(-90-v)+gca*(120-v)+gslow*(-90-v)+gh*(-30-v);
    c->last_current=dend+intrinsic+3*m.effect[EXC]-3*m.effect[INH]-c->adaptation;
    c->adaptation=clip(c->adaptation*(.975f-.01f*m.effect[RECOVERY]),0,8);
    c->recovery=clip(c->recovery*.91f,0,1);
    threshold=c->threshold+6*m.effect[THRESH]+4*(float)c->recovery;
    if(c->refractory){--c->refractory;c->v=-67;}
    else{
        c->v=clip(v+c->last_current,-90,40);
        if(c->v>=threshold){
            c->fired=1;c->v=-67;
            c->refractory=(uint16_t)clip(3+2*m.effect[RECOVERY],1,5);
            c->adaptation=clip(c->adaptation+.7f,0,8);
            c->recovery=1;
        }
    }
    if(gnca_enabled){
        float preclip=v+c->last_current, integrated=clip(preclip,-90,40);
        fprintf(gnca_cells,"%s,%llu,%u,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%u,%u,%.9g,%.9g\n",gnca_phase,(unsigned long long)gnca_tick,gnca_id,v,c->v,preclip,integrated,threshold,gnca_old.threshold,6*m.effect[THRESH],4*clip(gnca_old.recovery*.91f,0,1),dend,intrinsic,.09f*(-66-v),gna*(50-v),gk*(-90-v),gca*(120-v),gslow*(-90-v),gh*(-30-v),c->last_current,gnca_old.refractory,c->fired,3*m.effect[EXC]-3*m.effect[INH],-gnca_old.adaptation);
        for(unsigned b=0;b<BN_D;b++)fprintf(gnca_dend,"%s,%llu,%u,%u,%.9g,%.9g,%.9g,%.9g,%.9g\n",gnca_phase,(unsigned long long)gnca_tick,gnca_id,b,gnca_old.dendrite[b],gnca_external?gnca_external[b]:0.f,drive[b],c->dendrite[b],c->dendrite[b]/(1+.12f*fabsf(c->dendrite[b])));
        for(unsigned ch=0;ch<BN_C;ch++){
            float d[BN_C];memcpy(d,delta,sizeof d);d[ch]=0;
            BNMod cf=mod_cell(&gnca_old,d,mask&~(UINT32_C(1)<<ch));
            float no_current=dend+intrinsic+3*cf.effect[EXC]-3*cf.effect[INH]-gnca_old.adaptation;
            float no_threshold=gnca_old.threshold+6*cf.effect[THRESH]+4*clip(gnca_old.recovery*.91f,0,1);
            unsigned no_fired=!gnca_old.refractory&&clip(v+no_current,-90,40)>=no_threshold;
            fprintf(gnca_chem,"%s,%llu,%u,%u,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%u,%u\n",gnca_phase,(unsigned long long)gnca_tick,gnca_id,ch,delta[ch],bn_read_receptor(&gnca_old,ch),m.effect[EXC]-cf.effect[EXC],m.effect[INH]-cf.effect[INH],m.effect[PLASTIC]-cf.effect[PLASTIC],m.effect[THRESH]-cf.effect[THRESH],m.effect[RECOVERY]-cf.effect[RECOVERY],m.effect[RELEASE]-cf.effect[RELEASE],c->last_current-no_current,threshold-no_threshold,c->fired,no_fired);
        }
    }
    /* Homeostasis adapts slowly toward a 2.5f% model firing rate. */
    c->rate=relax(c->rate,(float)c->fired,.005f);
    c->threshold=clip(c->threshold+.025f*(c->rate-.025f),-55,-44);
    /* Local concentration / activity dependent receptor adaptation.
       No external mood targets. Receptors are not tied to one shared profile. */
    const float activity_term=.15f*(.025f-c->rate);
    for(k=0;k<BN_C;k++){
        float target=clip(receptor_base[k]+activity_term,.5f,1.5f);
        bn_write_receptor(c,k,clip(relax(bn_read_receptor(c,k),target,.0004f),.5f,1.5f));
    }
    /* The reference scans all channels. Reserve updates are independent;
       iterate just the expressed transmitter bits from low to high. */
    uint32_t expressed=c->transmitters & ((UINT32_C(1)<<BN_C)-1);
    while(expressed){
        k=(unsigned)__builtin_ctz(expressed);
        expressed&=expressed-1;
        bn_write_reserve(c,k,relax(bn_read_reserve(c,k),1,.003f));
    }
}
void bn_cell_step(BNCell *c,const float drive[BN_D],const float chemistry[BN_C]){
    float delta[BN_C],receptor_base[BN_C];
    unsigned k;make_delta(delta,chemistry);
    for(k=0;k<BN_C;k++)receptor_base[k]=1.0f-.6f*delta[k];
    cell_step_delta(c,drive,delta,receptor_base,active_delta(delta));
}
static void release_delta(BNCell *c,float chemistry[BN_C],const float delta[BN_C],uint32_t mask){
    unsigned k;
    if(!c->fired)return;
    const float m=mod_release(c,delta,mask);
    for(k=0;k<BN_C;k++){
        if(!(c->transmitters&(UINT32_C(1)<<k))) continue;
        float amount=fminf(1-chemistry[k],bn_read_reserve(c,k)*.035f*(1+.5f*m));
        amount=fmaxf(0,amount);
        bn_write_reserve(c,k,bn_read_reserve(c,k)-amount);
        chemistry[k]+=amount;
    }
}
void bn_release(BNCell *c,float chemistry[BN_C]){
    if(!c->fired)return;
    float delta[BN_C];make_delta(delta,chemistry);release_delta(c,chemistry,delta,active_delta(delta));
}
void bn_field_init(BNField *f){
    unsigned r;for(r=0;r<BN_R;r++)memcpy(f->concentration[r],bn_baseline,sizeof bn_baseline);
}
void bn_field_diffuse(BNField *f,float rate){
    unsigned r,k;
    BNField old=*f;
    /* Symmetric nearest-neighbor exchange: mass conserving for diffusion only.
       rate <= 0.5f keeps three-region explicit update bounded. */
    rate=clip(rate,0,.5f);
    for(r=0;r<BN_R;r++)for(k=0;k<BN_C;k++){
        float x=old.concentration[r][k],delta=0;
        if(r)delta+=rate*(old.concentration[r-1][k]-x);
        if(r+1<BN_R)delta+=rate*(old.concentration[r+1][k]-x);
        f->concentration[r][k]=x+delta;
    }
}
void bn_field_decay(BNField *f){
    unsigned r,k;for(r=0;r<BN_R;r++)for(k=0;k<BN_C;k++)
        f->concentration[r][k]=bn_baseline[k]+(f->concentration[r][k]-bn_baseline[k])*decay_factor[k];
}
void bn_plasticity(BNSynapse *s,float pretrace,int pre,int post,float mod,int enabled){
    float e;
    if(!enabled)return;
    /* A causal, activity-gated eligibility trace. Fixed sign of synapses. */
    e=clip(.94f*s->eligibility+(post?pretrace:0)-(pre&&!post?.08f:0),-1,1);
    s->eligibility=e;
    s->weight=clip(s->weight+.012f*mod*e,s->inhibitory?-3:0,s->inhibitory?0:3);
}
void bn_network_init(BNNetwork *n){
    unsigned i,j,p=0;
    static const unsigned type[BN_N]={GLU,GLU,GABA,GLU,DA,GLU,GABA,ACH,NE,GLU};
    memset(n,0,sizeof *n);n->learning=1;
    bn_field_init(&n->field);
    for(i=0;i<BN_N;i++)bn_cell_init(&n->cell[i],UINT32_C(1)<<type[i],i);
    for(i=0;i<BN_N;i++)for(j=0;j<BN_N;j++)if(i!=j){
        BNSynapse *s=&n->syn[p++];
        s->source=(uint8_t)i;s->target=(uint8_t)j;
        s->branch=(uint8_t)((i+3*j)%BN_D);
        s->inhibitory=(uint8_t)(type[i]==GABA);
        /* All 90 slots exist. Ring backbone and deterministic extra edges.
           The edge weights are test parameters, not imported Ghost weights. */
        float w=((i+1)%BN_N==j)?2.7f:(((i*7+j*3)%5==0)?1.05f:0);
        s->weight=s->inhibitory?-w:w;
    }
}
void bn_step(BNNetwork *n,const float external[BN_N][BN_D]){
    unsigned i,k,p;
    float drive[BN_N][BN_D]={{0}};
    int prev[BN_N];
    float plastic_mod[BN_N];
    float delta[BN_R][BN_C],receptor_base[BN_R][BN_C];
    uint32_t active_chem[BN_R];
    BNField release_field=n->field;
    if(external)memcpy(drive,external,sizeof drive);
    for(i=0;i<BN_N;i++){prev[i]=n->cell[i].fired;n->pretrace[i]=.90f*n->pretrace[i]+(prev[i]?.1f:0);}
    unsigned active=0;
    for(i=0;i<BN_N;i++)active|=(unsigned)prev[i];
    if(active)for(p=0;p<BN_S;p++){
        BNSynapse *s=&n->syn[p];
        if(prev[s->source])drive[s->target][s->branch]+=s->weight;
    }
    for(i=0;i<BN_R;i++){
        make_delta(delta[i],n->field.concentration[i]);
        active_chem[i]=active_delta(delta[i]);
        for(k=0;k<BN_C;k++)receptor_base[i][k]=1.0f-.6f*delta[i][k];
    }
    /* Synchronous activation: all cells observe the same prior chemical field. */
    for(i=0;i<BN_N;i++)cell_step_delta(&n->cell[i],drive[i],delta[bn_region(i)],receptor_base[bn_region(i)],active_chem[bn_region(i)]);
    /* Each release is calculated against the same prior field, then summed.
       This avoids feedback from earlier cell releases in the same tick. */
    for(i=0;i<BN_N;i++){
        if(!n->cell[i].fired)continue;
        unsigned r=bn_region(i);
        float local[BN_C];
        memcpy(local,n->field.concentration[r],sizeof local);
        release_delta(&n->cell[i],local,delta[r],active_chem[r]);
        for(k=0;k<BN_C;k++)release_field.concentration[r][k]+=local[k]-n->field.concentration[r][k];
    }
    for(i=0;i<BN_R;i++)for(k=0;k<BN_C;k++)
        release_field.concentration[i][k]=clip(release_field.concentration[i][k],0,1);
    if(n->learning){
        for(i=0;i<BN_N;i++)plastic_mod[i]=mod_plastic(&n->cell[i],delta[bn_region(i)],active_chem[bn_region(i)]);
        for(p=0;p<BN_S;p++){
            BNSynapse *s=&n->syn[p];
            bn_plasticity(s,n->pretrace[s->source],prev[s->source],n->cell[s->target].fired,plastic_mod[s->target],1);
        }
    }
    n->field=release_field;
    bn_field_diffuse(&n->field,.025f);
    bn_field_decay(&n->field);
    n->tick++;
}
static int bounded(float x,float lo,float hi){return isfinite(x)&&x>=lo&&x<=hi;}
int bn_cell_valid(const BNCell *c){
    unsigned k;
    if(!bounded(c->v,-90,40)||!bounded(c->threshold,-55,-44)||!bounded(c->adaptation,0,8)||!bounded(c->rate,0,1)||!bounded(c->recovery,0,1)||!isfinite(c->last_current)||c->fired>1||c->refractory>5)return 0;
    for(k=0;k<BN_D;k++)if(!bounded(c->dendrite[k],-12,12))return 0;
    for(k=0;k<BN_G;k++)if(!bounded(c->gate[k],0,1))return 0;
    for(k=0;k<BN_C;k++)if(!bounded(bn_read_receptor(c,k),.5f,1.5f)||!bounded(bn_read_reserve(c,k),0,1))return 0;
    return 1;
}
int bn_network_valid(const BNNetwork *n){
    unsigned i,k;
    for(i=0;i<BN_N;i++)if(!bn_cell_valid(&n->cell[i])||!bounded(n->pretrace[i],0,1.000001f))return 0;
    for(i=0;i<BN_R;i++)for(k=0;k<BN_C;k++)if(!bounded(n->field.concentration[i][k],0,1))return 0;
    for(i=0;i<BN_S;i++){
        const BNSynapse *s=&n->syn[i];
        if(s->source>=BN_N||s->target>=BN_N||s->source==s->target||s->branch>=BN_D||
           !bounded(s->weight,s->inhibitory?-3:0,s->inhibitory?0:3)||!bounded(s->eligibility,-1,1))return 0;
    }
    return 1;
}
