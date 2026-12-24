// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#ifndef BN09_H
#define BN09_H

#include <stdint.h>
#include <stddef.h>

enum { BN_N=10, BN_D=8, BN_G=6, BN_C=20, BN_R=3, BN_S=90 };
enum { GLU, GABA, ACH, GLY, ADO, DA, HT5, END, AEA, ENK, OXT, AVP, PRL, SP, DYN, NE, EPI, CORT, ORX, MEL };
enum { EXC, INH, PLASTIC, THRESH, RECOVERY, RELEASE, BN_EFFECTS };

/* Native float arithmetic in all candidate modes. Cold storage:
 * 1 = FP32, 2 = Q16, 3 = packed unsigned Q24. */
#ifndef BN_MODE
#define BN_MODE 1
#endif
typedef float BNHot;
#if BN_MODE == 1
typedef float BNCold;
#elif BN_MODE == 2
typedef uint16_t BNCold;
#elif BN_MODE == 3
typedef struct { uint8_t b[3]; } BNCold;
#else
#error "Unsupported BN_MODE"
#endif

typedef struct {
    BNHot v, threshold, recovery, rate, adaptation, last_current;
    BNHot dendrite[BN_D], gate[BN_G];
    BNCold receptor[BN_C], reserve[BN_C];
    uint32_t transmitters;
    uint16_t refractory;
    uint8_t fired;
} BNCell;

static inline float bn_decode(BNCold x){
#if BN_MODE == 2
    return (float)x*(1.0f/65535.0f);
#elif BN_MODE == 3
    uint32_t q=(uint32_t)x.b[0]|((uint32_t)x.b[1]<<8)|((uint32_t)x.b[2]<<16);
    return (float)q/16777215.0f;
#else
    return x;
#endif
}
static inline BNCold bn_encode(float x){
    if(x<0.0f)x=0.0f;
    if(x>1.0f)x=1.0f;
#if BN_MODE == 2
    return (uint16_t)(x*65535.0f+0.5f);
#elif BN_MODE == 3
    /* Round to nearest via fractional part: adding 0.5f near the
       top of a 24-bit code can round twice in native FP32. */
    float scaled=x*16777215.0f;
    uint32_t q=(uint32_t)scaled;
    if(scaled-(float)q>=0.5f && q<16777215u)++q;
    BNCold out={{(uint8_t)q,(uint8_t)(q>>8),(uint8_t)(q>>16)}};
    return out;
#else
    return x;
#endif
}
static inline float bn_read_receptor(const BNCell *c,unsigned k){
#if BN_MODE == 1
    return c->receptor[k];
#else
    return 0.5f+bn_decode(c->receptor[k]);
#endif
}
static inline float bn_read_reserve(const BNCell *c,unsigned k){
    return bn_decode(c->reserve[k]);
}
static inline void bn_write_receptor(BNCell *c,unsigned k,float x){
#if BN_MODE == 1
    c->receptor[k]=x;
#else
    c->receptor[k]=bn_encode(x-0.5f);
#endif
}
static inline void bn_write_reserve(BNCell *c,unsigned k,float x){
#if BN_MODE == 1
    c->reserve[k]=x;
#else
    c->reserve[k]=bn_encode(x);
#endif
}

typedef struct {
    float concentration[BN_R][BN_C];
} BNField;

typedef struct {
    float weight, eligibility;
    uint8_t source, target, branch, inhibitory;
} BNSynapse;

typedef struct {
    BNCell cell[BN_N];
    BNSynapse syn[BN_S];
    BNField field;
    float pretrace[BN_N];
    uint64_t tick;
    uint8_t learning;
} BNNetwork;

typedef struct {
    float effect[BN_EFFECTS];
} BNMod;

extern const char *const bn_names[BN_C];
extern const float bn_baseline[BN_C];
extern const float bn_half_life[BN_C];

void bn_cell_init(BNCell *c, uint32_t transmitters, unsigned id);
void bn_field_init(BNField *f);
void bn_network_init(BNNetwork *n);
BNMod bn_modulation(const BNCell *c, const float concentration[BN_C]);
void bn_cell_step(BNCell *c, const float drive[BN_D], const float chemistry[BN_C]);
void bn_release(BNCell *c, float chemistry[BN_C]);
void bn_field_diffuse(BNField *f, float rate);
void bn_field_decay(BNField *f);
void bn_plasticity(BNSynapse *s, float pretrace, int pre, int post, float mod, int enabled);
void bn_step(BNNetwork *n, const float external[BN_N][BN_D]);
int bn_cell_valid(const BNCell *c);
int bn_network_valid(const BNNetwork *n);
unsigned bn_region(unsigned neuron);
#endif
