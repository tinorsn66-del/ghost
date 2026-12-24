// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "fast.h"
#include <math.h>
#include <string.h>
#include <assert.h>
static float cl(float x){return fmaxf(0,fminf(1,x));}
static float pos(float x){return fmaxf(0,x);}
static void produce(ENFast*s,unsigned j,float amt){float old=s->reserve[j];s->reserve[j]=cl(old+amt);s->production[j]=s->reserve[j]-old;}
void en_fast_init(ENFast*s,unsigned id,uint32_t mask){memset(s,0,sizeof *s);s->phenotype=(1u<<ADO)|(1u<<AEA);if(mask&(1u<<GABA))s->phenotype|=1u<<GLY;if((mask&(1u<<GLU))&&id%10==0)s->phenotype|=1u<<HT5;if(mask&(1u<<NE))s->phenotype|=1u<<EPI;s->precursor[1]=1;s->precursor[3]=1;}
void en_fast_tick(ENFast*s,uint32_t enable,BNCell*c,float dend,const float f[20],float q[20]){
 memset(s->production,0,sizeof s->production);memset(s->replenish,0,sizeof s->replenish);memset(s->loss,0,sizeof s->loss);memset(s->pending,0,sizeof s->pending);
 uint32_t m=enable&s->phenotype;float activity=cl(c->rate*3+c->fired*.5f+pos(dend-.5f)*.04f);s->slow+=.01f*(activity-s->slow);float ca=c->gate[3];
 if(m&(1u<<GLY)){
  /* Mixed inhibitory transmitter vesicle supply; high extracellular GLU competes with glycine. */
  float comp=1.f/(1.f+2.f*pos(f[GLU]-.35f));produce(s,0,.002f*(1-s->reserve[0])*comp);
  q[GLY]=s->pending[0]=c->fired?fminf(s->reserve[0],.014f*s->reserve[0]*comp/(1+2*s->slow)):0;
 }
 if(m&(1u<<ADO)){
  /* ATP-use equivalent, then product export, not transmitter vesicles. */
  float old=s->precursor[1];s->precursor[1]=cl(old+.002f*(1-old));s->replenish[1]=s->precursor[1]-old;
  float demand=cl(.6f*c->fired+.12f*pos(c->gate[0]-.08f)+.04f*pos(dend-1.f));float a=fminf(s->precursor[1],fminf(1-s->reserve[1],.004f*demand));
  float pold=s->precursor[1];s->precursor[1]-=a;produce(s,1,pold-s->precursor[1]);
  q[ADO]=s->pending[1]=s->reserve[1]*.03f;
 }
 if(m&(1u<<HT5)){
  /* Synthetic GLU/5HT dual-phenotype proxy, vesicle refilling and autoregulatory feedback (no subtype claimed). */
  produce(s,2,.0012f*(1-s->reserve[2]));float auto_inh=1.f/(1.f+4.f*pos(f[HT5]-.5f));
  q[HT5]=s->pending[2]=c->fired?.019f*s->reserve[2]*auto_inh:0;
 }
 if(m&(1u<<AEA)){
  /* Postsynaptic on-demand lipid precursor mobilization; intracellular hydrolysis. */
  float old=s->precursor[3];s->precursor[3]=cl(old+.001f*(1-old));s->replenish[3]=s->precursor[3]-old;
  float rold=s->reserve[3];s->reserve[3]*=.96f;s->loss[3]=rold-s->reserve[3];
  float signal=cl(pos(ca-.12f)*3.f)*cl(pos(dend-1.f)*.08f+pos(ca-s->previous_ca)*4);float a=fminf(s->precursor[3],fminf(1-s->reserve[3],.009f*signal));
  float pold=s->precursor[3];s->precursor[3]-=a;produce(s,3,pold-s->precursor[3]);q[AEA]=s->pending[3]=s->reserve[3]*.35f;
 }
 if(m&(1u<<EPI)){
  /* PNMT-inspired conversion from existing NE reserve, not creation of a new source neuron. */
  float ne=bn_read_reserve(c,NE),requested=fminf(ne,fminf(1-s->reserve[4],.0006f*s->slow));float newne=ne-requested;bn_write_reserve(c,NE,newne);produce(s,4,ne-newne);
  q[EPI]=s->pending[4]=c->fired?.016f*s->reserve[4]*cl(s->slow*3):0;
 }
 s->previous_ca=ca;
}
void en_fast_commit(ENFast*s,const float actual[20]){for(unsigned j=0;j<EN_FAST_COUNT;j++){float a=actual[en_fast_channels[j]];assert(isfinite(a)&&a>=0&&a<=s->pending[j]+1e-8f&&a<=s->reserve[j]+1e-8f);s->reserve[j]=fmaxf(0,s->reserve[j]-a);}}
