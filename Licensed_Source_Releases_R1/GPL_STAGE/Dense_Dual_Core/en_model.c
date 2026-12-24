// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "en_model.h"
#include "en_hook.h"
#include <assert.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>
ENState *en_state;int en_dispatch;FILE *en_events;
static float native_per_cell[100][20];
static double before[20],nreserve[20],preres[20],after[20],dis[20];
static const unsigned pepch[7]={END,ENK,OXT,AVP,SP,DYN,ORX},endch[3]={PRL,CORT,MEL};
static float cl(float c){return fmaxf(0,fminf(1,c));}
static void fields(SNet*s,float (*f)[20],double a[20]){memset(a,0,20*sizeof(double));for(unsigned r=0;r<s->r;r++)for(int k=0;k<20;k++)a[k]+=f[r][k];}
static void native(SNet*s,double a[20]){memset(a,0,20*sizeof(double));for(unsigned i=0;i<s->n;i++){uint32_t m=s->cell[i].transmitters;while(m){unsigned k=__builtin_ctz(m);m&=m-1;a[k]+=bn_read_reserve(&s->cell[i],k);}}}
void en_init(ENState*e,SNet*s,uint32_t mask){memset(e,0,sizeof *e);e->magic=0x454e5231;e->mask=mask;assert(s->n==100&&s->r==30&&s->fanout==99&&s->facil_mode==FACIL_OFF);for(unsigned i=0;i<100;i++){en_fast_init(&e->fast[i],i,s->cell[i].transmitters);
#ifdef HAVE_PEPTIDES
 en_peptide_init(&e->pep[i],i,s->cell[i].transmitters);
 e->pep[i].phenotype&=mask;
#endif
 }for(unsigned i=0;i<30;i++)en_endocrine_init(&e->endo[i]);}
void en_store_mass(ENState*e,double product[20],double prec[20]){memset(product,0,20*sizeof(double));memset(prec,0,20*sizeof(double));for(unsigned i=0;i<100;i++){for(int j=0;j<5;j++){unsigned k=en_fast_channels[j];if(e->mask&(1u<<k)){product[k]+=e->fast[i].reserve[j];prec[k]+=e->fast[i].precursor[j];}}for(int j=0;j<7;j++){unsigned k=pepch[j];if(e->mask&(1u<<k))product[k]+=e->pep[i].reserve[j];}}for(unsigned r=0;r<30;r++)for(int j=0;j<3;j++){unsigned k=endch[j];if(e->mask&(1u<<k)){product[k]+=e->endo[r].reserve[j];prec[k]+=e->endo[r].precursor[j];}}}
void en_begin(SNet*s){if(!en_state)return;fields(s,s->field,before);native(s,nreserve);if(!en_state->ticks)for(int k=0;k<20;k++){en_state->ledger.field0[k]=before[k];en_state->ledger.native0[k]=nreserve[k];}}
void en_before_native_release(SNet*s){if(!en_state)return;native(s,preres);for(unsigned i=0;i<100;i++){uint32_t m=s->cell[i].transmitters;while(m){unsigned k=__builtin_ctz(m);m&=m-1;native_per_cell[i][k]=bn_read_reserve(&s->cell[i],k);}}for(int k=0;k<20;k++)en_state->ledger.native_replenish[k]+=preres[k]-nreserve[k];}
static float grant(float*field,float req){if(!(req>0))return 0;assert(isfinite(req));float old=*field,next=fminf(1.f,old+req);if(next-old>req)next=nextafterf(next,old);float a=next-old;assert(a>=0&&a<=req&&next<=1);*field=next;return a;}
static void release(SNet*s,unsigned src,unsigned k,unsigned r,float req,float*accepted,float rate,float ca,float dend,float adapt,int fired,float synth){ENState*e=en_state;ENLedger*l=&e->ledger;assert(e->mask&(1u<<k));float old=s->release[r][k];float a=grant(&s->release[r][k],req);accepted[k]=a;l->extra_request[k]+=req;l->extra_accepted[k]+=a;if(a>0){l->events[k]++;l->source_events[src][k]++;l->source_mass[src][k]+=a;if(!e->first[src][k]&&en_events){fprintf(en_events,"%llu,%u,%u,%u,%d,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g\n",(unsigned long long)s->tick,src,r,k,fired,rate,ca,dend,adapt,old,synth,req,a);e->first[src][k]=1;}}}
void en_after_native_release(SNet*s,const float(*input)[BN_D]){if(!en_state)return;ENState*e=en_state;ENLedger*l=&e->ledger;double nres[20];native(s,nres);fields(s,s->release,after);for(int k=0;k<20;k++){double debit=preres[k]-nres[k],acc=after[k]-before[k];l->native_debit[k]+=debit;l->native_accepted[k]+=acc;l->cap_loss[k]+=debit-acc;}
 for(unsigned i=0;i<100;i++){BNCell*c=&s->cell[i];if(c->fired){uint32_t m=c->transmitters;while(m){unsigned k=__builtin_ctz(m);m&=m-1;float x=native_per_cell[i][k]-bn_read_reserve(c,k);if(x>0){l->events[k]++;l->source_events[i][k]++;l->source_mass[i][k]+=x;if(!e->first[i][k]&&en_events){float dn=0;for(int z=0;z<8;z++)dn+=c->dendrite[z];fprintf(en_events,"%llu,%u,%u,%u,%d,%.9g,%.9g,%.9g,%.9g,%.9g,0,%.9g,%.9g\n",(unsigned long long)s->tick,i,i*3/10,k,c->fired,c->rate,c->gate[3],dn,c->adaptation,s->field[i*3/10][k],x,x);e->first[i][k]=1;}}}}}
 if(e->mask){float a[30]={0},d[30]={0},sens[30]={0};unsigned count[30]={0};for(unsigned i=0;i<100;i++){unsigned r=i*3/10;BNCell*c=&s->cell[i];float dend=0,absd=0,external=0;for(int z=0;z<8;z++){dend+=c->dendrite[z];absd+=fabsf(c->dendrite[z]);if(input&&i<36)external+=fabsf(input[i][z]);}count[r]++;a[r]+=cl(c->rate*3+c->fired*.5f);d[r]+=cl(c->adaptation/8.f+absd/96.f+c->fired*.25f);sens[r]+=cl(external/12.f);float q[20]={0},accept[20]={0},ne=bn_read_reserve(c,NE);
 en_fast_tick(&e->fast[i],e->mask,c,dend,s->field[r],q);
 l->native_conversion[NE]+=ne-bn_read_reserve(c,NE);
 for(int j=0;j<5;j++){unsigned k=en_fast_channels[j];ENFast*v=&e->fast[i];if(e->mask&(1u<<k)){l->synth[k]+=v->production[j];l->refill[k]+=v->replenish[j];l->loss[k]+=v->loss[j];if(q[k]>0)release(s,i,k,r,q[k],accept,c->rate,c->gate[3],dend,c->adaptation,c->fired,v->production[j]);}}
 en_fast_commit(&e->fast[i],accept);
#ifdef HAVE_PEPTIDES
 memset(q,0,sizeof q);memset(accept,0,sizeof accept);en_peptide_tick(&e->pep[i],i,c->transmitters,c->fired,c->rate,c->gate[3],dend,c->adaptation,s->field[r],q);for(int j=0;j<7;j++){unsigned k=pepch[j];if(e->mask&(1u<<k)){l->synth[k]+=e->pep[i].production[j];if(q[k]>0)release(s,i,k,r,q[k],accept,c->rate,c->gate[3],dend,c->adaptation,c->fired,e->pep[i].production[j]);}}en_peptide_commit(&e->pep[i],accept);
#endif
 }
 if(e->mask&((1u<<PRL)|(1u<<CORT)|(1u<<MEL))){for(unsigned r=0;r<30;r++){float q[20]={0},accept[20]={0};en_endocrine_tick(&e->endo[r],a[r]/count[r],d[r]/count[r],sens[r]/count[r],s->field[r],q);for(int j=0;j<3;j++){unsigned k=endch[j];if(e->mask&(1u<<k)){l->synth[k]+=e->endo[r].last_production[j];l->refill[k]+=e->endo[r].last_replenishment[j];if(q[k]>0)release(s,100+r,k,r,q[k],accept,a[r]/count[r],0,d[r]/count[r],sens[r]/count[r],0,e->endo[r].last_production[j]);}}assert(en_endocrine_commit(&e->endo[r],accept));}}
 }
 fields(s,s->release,after);}
void en_after_diffusion(SNet*s){if(!en_state)return;fields(s,s->field,dis);for(int k=0;k<20;k++)en_state->ledger.diffusion[k]+=dis[k]-after[k];}
void en_after_decay(SNet*s){if(!en_state)return;fields(s,s->field,after);for(int k=0;k<20;k++){en_state->ledger.decay[k]+=after[k]-dis[k];en_state->ledger.fieldend[k]=after[k];}en_state->ticks++;}
