// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#ifndef EN_MODEL_H
#define EN_MODEL_H
#include "scale.h"
#include "fast.h"
#include "endocrine.h"
#ifdef HAVE_PEPTIDES
#include "peptides.h"
#else
typedef struct {float reserve[7],production[7],pending[7];uint32_t phenotype;} ENPeptide;
#endif
#include <stdio.h>
#define EN_ALL (((1u<<20)-1)&~((1u<<GLU)|(1u<<GABA)|(1u<<ACH)|(1u<<DA)|(1u<<NE)))
typedef struct {double field0[20],native0[20],nativepre[20],fieldend[20],native_replenish[20],native_debit[20],native_accepted[20],extra_request[20],extra_accepted[20],synth[20],refill[20],loss[20],diffusion[20],decay[20],native_conversion[20],cap_loss[20]; uint64_t events[20],source_events[130][20];double source_mass[130][20];} ENLedger;
typedef struct {uint32_t magic,mask;uint64_t ticks;ENFast fast[100];ENPeptide pep[100];ENEndocrine endo[30];ENLedger ledger;uint8_t first[130][20];} ENState;
extern ENState* en_state;
extern int en_dispatch;
extern FILE*en_events;
void en_init(ENState*,SNet*,uint32_t);
void en_store_mass(ENState*,double[20],double[20]);
#endif
