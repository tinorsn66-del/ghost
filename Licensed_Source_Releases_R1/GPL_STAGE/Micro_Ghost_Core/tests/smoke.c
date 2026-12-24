// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "en_model.h"
#include "r3_metrics.h"
#include "fp_env.h"
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
float r3_alpha=.035f,r3_decay=.985f,r3_load=1;R3Meter*r3_meter=NULL;
void en_scale_step(SNet*,const float[][BN_D]);
int main(void){unsigned fp=bn_fp_enter();SNet s={0};assert(scale_alloc(&s,100,99,0));scale_reset(&s,0);s.learning=0;assert(scale_valid(&s));
ENState *e=calloc(1,sizeof *e);assert(e);en_init(e,&s,EN_ALL);en_state=e;en_dispatch=1;en_events=NULL;
for(int t=0;t<3;t++){en_scale_step(&s,NULL);assert(scale_valid(&s));}
assert(s.tick==3&&e->ticks==3);printf("MICRO_EN_SMOKE_PASS n=%u slots=%u regions=%u ticks=%llu\n",s.n,s.n*s.fanout,s.r,(unsigned long long)s.tick);
en_state=NULL;free(e);scale_free(&s);bn_fp_leave(fp);return 0;}
