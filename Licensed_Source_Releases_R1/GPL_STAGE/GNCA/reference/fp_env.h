// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#ifndef BN_FP_ENV_H
#define BN_FP_ENV_H
#if defined(BN_FTZ)
#if !defined(__x86_64__) || !defined(__SSE__)
#error "FTZ experiment requires x86-64 SSE"
#endif
#include <xmmintrin.h>
static inline unsigned bn_fp_enter(void){
    unsigned old=_mm_getcsr();
    _mm_setcsr(old|0x8040u); /* FTZ and DAZ, only in this process/thread */
    return old;
}
static inline void bn_fp_leave(unsigned old){_mm_setcsr(old);}
#else
static inline unsigned bn_fp_enter(void){return 0;}
static inline void bn_fp_leave(unsigned old){(void)old;}
#endif
#endif
