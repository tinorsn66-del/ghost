// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#ifndef R15_INTERVENTION_H
#define R15_INTERVENTION_H
#include <stdint.h>
enum { R15_NONE=0,R15_SHAM=1,R15_N1=2,R15_N2=3,R15_N3=4,R15_S1=5,R15_S2=6,R15_INCOMING=7,R15_OUTGOING=8,R4_BLOCK_ALL=9 };
typedef struct { uint32_t kind,id; } R15Mask;
extern R15Mask r15_mask;
#endif
