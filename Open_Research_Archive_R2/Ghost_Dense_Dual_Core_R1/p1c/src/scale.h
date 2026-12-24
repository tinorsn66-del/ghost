#ifndef BN_SCALE_H
#define BN_SCALE_H
#include "bn09.h"
enum { SCALE_MAX_FANOUT=200, SCALE_MAX=100000 };
typedef struct {
    float weight, eligibility;
    uint32_t target;
    uint8_t branch, inhibitory;
} SSynapse;
typedef struct {float weight,eligibility;uint32_t route;} PSynapse;
/* P1c: physically compact, lossless FP32 lanes. No unaligned float pointer. */
typedef struct {uint8_t b[11];} P11Synapse;
typedef char p11_is_11[(sizeof(P11Synapse)==11)?1:-1];

#define ROUTE_TARGET_MASK UINT32_C(0x0fffffff)
static inline uint32_t route_make(uint32_t target,uint8_t branch,uint8_t inhibitory){
    return target|((uint32_t)branch<<28)|((uint32_t)inhibitory<<31);
}
static inline uint32_t route_target(uint32_t route){return route&ROUTE_TARGET_MASK;}
static inline uint8_t route_branch(uint32_t route){return (uint8_t)((route>>28)&7u);}
static inline uint8_t route_inhibitory(uint32_t route){return (uint8_t)(route>>31);}
static inline uint32_t p11_route(const P11Synapse *p){
    uint32_t q=(uint32_t)p->b[8]|((uint32_t)p->b[9]<<8)|((uint32_t)p->b[10]<<16);
    return route_make(q&131071u,(q>>17)&7u,(q>>20)&1u);
}
static inline int p11_valid_route(const P11Synapse*p){
    uint32_t q=(uint32_t)p->b[8]|((uint32_t)p->b[9]<<8)|((uint32_t)p->b[10]<<16);
    return !(q>>21)&&(q&131071u)<100000;
}
static inline PSynapse p11_read(const P11Synapse*p){
    PSynapse a; __builtin_memcpy(&a.weight,p->b,4);__builtin_memcpy(&a.eligibility,p->b+4,4);
    a.route=p11_route(p);return a;
}
static inline void p11_write_lanes(P11Synapse*p,const PSynapse*a){
    __builtin_memcpy(p->b,&a->weight,4);__builtin_memcpy(p->b+4,&a->eligibility,4);
}
static inline int p11_write(P11Synapse*p,const PSynapse*a){
    uint32_t t=route_target(a->route);if(t>=100000)return 0;
    uint32_t q=t|((uint32_t)route_branch(a->route)<<17)|((uint32_t)route_inhibitory(a->route)<<20);
    p11_write_lanes(p,a);p->b[8]=q;p->b[9]=q>>8;p->b[10]=q>>16;return 1;
}
typedef char wide_is_16[(sizeof(SSynapse)==16)?1:-1];
typedef char packed_is_12[(sizeof(PSynapse)==12)?1:-1];
typedef struct {
    uint32_t n,r,fanout;
    uint8_t packed;
    uint64_t tick;
    uint8_t learning;
    uint8_t facil_mode;
    float facil_decay,facil_gain,facil_increment,facil_tonic;
    float *facil_ca; /* per-source homogeneous residual calcium proxy */
    /* Persistent state (source is implicit: fanout ordered slots per source). */
    BNCell *cell;
    SSynapse *syn;
    PSynapse *psyn;
    P11Synapse *p11;
    float (*field)[BN_C];
    float *pretrace;
    /* Reusable scratch; not persistent model state. */
    float (*drive)[BN_D],(*input)[BN_D];
    float *plastic;
    uint8_t *prev;
    float (*delta)[BN_C],(*base)[BN_C],(*release)[BN_C];
    uint32_t *mask;
} SNet;
enum { FACIL_OFF=0,FACIL_DYNAMIC=1,FACIL_TONIC=2,FACIL_SHAM=3 };
int facil_config(SNet*,unsigned,float,float,float,float);
int facil_config_default(SNet*,unsigned);
int facil_valid(const SNet*);
typedef void (*ScaleStep)(SNet *,const float (*)[BN_D]);
int scale_alloc(SNet *s,uint32_t n,uint32_t fanout,int packed);
SSynapse scale_synapse(const SNet *s,size_t p);
size_t scale_synapse_bytes(const SNet *s);
void scale_free(SNet *s);
void scale_reset(SNet *s,int dense);
void scale_stimulus(SNet *s,uint64_t t);
int scale_valid(const SNet *s);
int scale_equal(const SNet *a,const SNet *b);
uint64_t scale_digest(const SNet *s);
size_t scale_state_bytes(const SNet *s);
size_t scale_scratch_bytes(const SNet *s);
uint64_t scale_cross_edges(const SNet *s);
void ref_scale_step(SNet *s,const float input[][BN_D]);
void wide_scale_step(SNet *s,const float input[][BN_D]);
void packed_scale_step(SNet *s,const float input[][BN_D]);
void ref_bn_cell_init(BNCell *c,uint32_t mask,unsigned id);
int ref_bn_cell_valid(const BNCell *c);
void ref_bn_network_init(BNNetwork *n);
void ref_bn_step(BNNetwork *n,const float input[BN_N][BN_D]);
extern const float ref_bn_baseline[BN_C];
#endif
