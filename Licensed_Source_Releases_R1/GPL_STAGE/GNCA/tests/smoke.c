// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "scale.h"
#include "fp_env.h"
#include <assert.h>
#include <stdio.h>
void credit_scale_step(SNet*,const float[][BN_D]);
void gnca_scale_step(SNet*,const float[][BN_D]);
int main(void){unsigned fp=bn_fp_enter();SNet a={0},b={0};assert(scale_alloc(&a,100,99,0)&&scale_alloc(&b,100,99,0));scale_reset(&a,0);scale_reset(&b,0);a.learning=b.learning=0;
assert(scale_equal(&a,&b));credit_scale_step(&a,NULL);gnca_scale_step(&b,NULL);assert(a.tick==1&&b.tick==1&&scale_equal(&a,&b));printf("GNCA_TRACE_OFF_SMOKE_PASS one neutral tick exact\n");scale_free(&a);scale_free(&b);bn_fp_leave(fp);return 0;}
