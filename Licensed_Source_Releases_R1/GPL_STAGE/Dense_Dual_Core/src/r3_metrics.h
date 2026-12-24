// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#ifndef R3_METRICS_H
#define R3_METRICS_H
#include <math.h>
typedef struct {double actual,attempted,exc,inh;} R3Meter;
extern float r3_alpha,r3_decay,r3_load;
extern R3Meter *r3_meter;
#endif
