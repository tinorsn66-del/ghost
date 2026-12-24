// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#ifndef EN_ENDOCRINE_H
#define EN_ENDOCRINE_H
#include <stdbool.h>
#include <stdint.h>
enum { EN_PRL=12, EN_CORT=17, EN_MEL=19, EN_ENDOCRINE_COUNT=3, EN_ENDOCRINE_CHANNELS=20 };
typedef struct {
    float demand_fast,demand_slow,prl_drive,cort_drive,mel_drive,phase,ambient_activity;
    float reserve[3], precursor[3], last_production[3], last_replenishment[3], pending[3];
    float recent_activity, cort_feedback;
} ENEndocrine;
/* activity,demand,sensory in [0,1]; concentration native [0,3].
 * One regional instance. Serialize all members; no external clock/RNG.
 * Call init once, then tick -> apply requested release -> commit actual.
 * tick and commit update only channel indices 12,17,19 of arrays. */
void en_endocrine_init(ENEndocrine *state);
void en_endocrine_tick(ENEndocrine *state,float activity01,float demand01,float sensory01,const float concentration[20],float requested[20]);
/* Actual nonnegative released mass per channel <= corresponding request.
 * Returns false, without changes, on invalid input. */
bool en_endocrine_commit(ENEndocrine *state,const float actual[20]);
#endif
