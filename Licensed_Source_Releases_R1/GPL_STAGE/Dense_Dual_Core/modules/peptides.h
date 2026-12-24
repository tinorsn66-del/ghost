// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#ifndef EN_PEPTIDES_H
#define EN_PEPTIDES_H
#include <stdint.h>
/* Channel order is END, ENK, OXT, AVP, SP, DYN, ORX.
   phenotype is a channel-space bitmask using original 20 channel IDs.
   production is actual refill into each reserve for the last tick.
   pending is this tick's proposed amount; commit consumes only accepted. */
enum { EN_PEPTIDE_N=7, EN_PEPTIDE_END=7, EN_PEPTIDE_ENK=9, EN_PEPTIDE_OXT=10,
       EN_PEPTIDE_AVP=11, EN_PEPTIDE_SP=13, EN_PEPTIDE_DYN=14, EN_PEPTIDE_ORX=18 };
typedef struct {
    uint32_t phenotype;
    float reserve[EN_PEPTIDE_N], production[EN_PEPTIDE_N], pending[EN_PEPTIDE_N];
    float fast_activity, slow_activity, slow_calcium, dendritic_prime;
} ENPeptide;
extern const unsigned en_peptide_channels[EN_PEPTIDE_N];
void en_peptide_init(ENPeptide*,unsigned id,uint32_t native_mask);
void en_peptide_tick(ENPeptide*,unsigned id,uint32_t native_mask,int fired,
                     float rate,float ca,float dend,float adaptation,
                     const float conc[20],float requested[20]);
void en_peptide_commit(ENPeptide*,const float accepted[20]);
#endif
