// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#ifndef GNCA_TRACE_H
#define GNCA_TRACE_H
#include <stdio.h>
#include <stdint.h>
extern int gnca_enabled;
extern FILE *gnca_cells,*gnca_dend,*gnca_chem,*gnca_edges,*gnca_weights,*gnca_regions;
extern uint64_t gnca_tick;
extern unsigned gnca_id;
extern const char *gnca_phase;
extern const float *gnca_external;
#endif
