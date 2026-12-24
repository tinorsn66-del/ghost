// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#ifndef EN_FAST_H
#define EN_FAST_H
#include <stdint.h>
#include "bn09.h"
/* Slots: GLY, ADO, HT5, AEA, EPI. Non-native state kept separate. */
#define EN_FAST_COUNT 5
static const unsigned en_fast_channels[EN_FAST_COUNT]={GLY,ADO,HT5,AEA,EPI};
typedef struct {float reserve[EN_FAST_COUNT],precursor[EN_FAST_COUNT],production[EN_FAST_COUNT],replenish[EN_FAST_COUNT],loss[EN_FAST_COUNT],pending[EN_FAST_COUNT],slow,previous_ca;uint32_t phenotype;} ENFast;
void en_fast_init(ENFast*,unsigned,uint32_t);
void en_fast_tick(ENFast*,uint32_t,BNCell*,float,const float[20],float[20]);
void en_fast_commit(ENFast*,const float[20]);
#endif
