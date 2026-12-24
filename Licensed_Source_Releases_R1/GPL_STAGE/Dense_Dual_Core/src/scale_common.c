// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "scale.h"
#include <stdlib.h>
#include <string.h>
#include <math.h>

int scale_alloc(SNet *s,uint32_t n,uint32_t fanout,int packed){
    memset(s,0,sizeof *s);
    if(packed<0||packed>2||n<10||n>SCALE_MAX||n%10!=0||(n!=10&&n<100)||fanout<9||fanout>SCALE_MAX_FANOUT||fanout>=n)return 0;
    s->n=n;s->r=n*3u/10u;s->fanout=fanout;s->packed=(uint8_t)packed;
#define ALLOC(member,count) do { s->member=calloc((count),sizeof *s->member);if(!s->member){scale_free(s);return 0;} } while(0)
    ALLOC(cell,n); ALLOC(facil_ca,n); facil_config_default(s,FACIL_OFF);
    if(s->packed==2){ALLOC(p11,(size_t)n*fanout);}else if(s->packed){ALLOC(psyn,(size_t)n*fanout);}else{ALLOC(syn,(size_t)n*fanout);}
    ALLOC(field,s->r);ALLOC(pretrace,n);ALLOC(drive,n);ALLOC(input,n);
    ALLOC(plastic,n);ALLOC(prev,n);ALLOC(delta,s->r);ALLOC(base,s->r);ALLOC(release,s->r);ALLOC(mask,s->r);
#undef ALLOC
    return 1;
}
void scale_free(SNet *s){
    free(s->facil_ca);free(s->cell);free(s->syn);free(s->psyn);free(s->p11);free(s->sw);free(s->se);free(s->sr);free(s->srow);free(s->field);free(s->pretrace);
    free(s->drive);free(s->input);free(s->plastic);free(s->prev);
    free(s->delta);free(s->base);free(s->release);free(s->mask);
    memset(s,0,sizeof *s);
}
SSynapse scale_synapse(const SNet*s,size_t p){
    SSynapse a;memset(&a,0,sizeof a);
    if(!s->packed)return s->syn[p];
    PSynapse local;const PSynapse *b; if(s->packed>=3){local=s->packed==3?soa_read21(s,p):soa_readrow(s,p,(uint32_t)(p/s->fanout));b=&local;}else if(s->packed==2){local=p11_read(&s->p11[p]);b=&local;}else b=&s->psyn[p];
    a.weight=b->weight;a.eligibility=b->eligibility;
    a.target=route_target(b->route);a.branch=route_branch(b->route);a.inhibitory=route_inhibitory(b->route);
    return a;
}
static void set_synapse(SNet*s,size_t p,const SSynapse*a){
    if(s->packed>=3)abort();
    if(s->packed==2){PSynapse b={a->weight,a->eligibility,route_make(a->target,a->branch,a->inhibitory)};if(!p11_write(&s->p11[p],&b))abort();}
    else if(s->packed){PSynapse *b=&s->psyn[p];b->weight=a->weight;b->eligibility=a->eligibility;
        b->route=route_make(a->target,a->branch,a->inhibitory);}
    else{s->syn[p].weight=a->weight;s->syn[p].eligibility=a->eligibility;
        s->syn[p].target=a->target;s->syn[p].branch=a->branch;s->syn[p].inhibitory=a->inhibitory;}
}
static void add_offset(uint32_t offsets[],unsigned *count,unsigned limit,uint32_t v){
    if(!v||*count>=limit)return;
    for(unsigned k=0;k<*count;k++)if(offsets[k]==v)return;
    offsets[(*count)++]=v;
}
void scale_reset(SNet *s,int dense){
    if(s->packed>=3)abort(); /* immutable imported topology, no implicit reset */
    static const unsigned types[10]={GLU,GLU,GABA,GLU,DA,GLU,GABA,ACH,NE,GLU};
    s->tick=0;s->learning=1; memset(s->facil_ca,0,s->n*sizeof(float));
    if(s->packed==2)memset(s->p11,0,(size_t)s->n*s->fanout*sizeof *s->p11);
    else if(s->packed)memset(s->psyn,0,(size_t)s->n*s->fanout*sizeof *s->psyn);
    else memset(s->syn,0,(size_t)s->n*s->fanout*sizeof *s->syn);
    memset(s->pretrace,0,s->n*sizeof *s->pretrace);
    for(uint32_t r=0;r<s->r;r++){
        memcpy(s->field[r],ref_bn_baseline,sizeof s->field[r]);
        if(dense)for(unsigned k=0;k<BN_C;k++)s->field[r][k]+=.05f;
    }
    uint32_t offsets[SCALE_MAX_FANOUT];unsigned count=0;
    if(s->n==10){for(uint32_t k=1;k<10;k++)add_offset(offsets,&count,s->fanout,k);}
    else{
        const uint32_t original[9]={1,2,3,4,5,s->n/10,s->n/5,s->n/3,s->n/2};
        for(unsigned k=0;k<9;k++)add_offset(offsets,&count,s->fanout,original[k]);
        for(unsigned k=1;k<=s->fanout&&count<s->fanout;k++)
            add_offset(offsets,&count,s->fanout,(uint32_t)(((uint64_t)k*s->n)/(s->fanout+1)));
        for(uint32_t k=1;count<s->fanout&&k<s->n;k++)add_offset(offsets,&count,s->fanout,k);
    }
    for(unsigned q=1;q<count;q++){
        uint32_t v=offsets[q];unsigned k=q;
        while(k&&offsets[k-1]>v){offsets[k]=offsets[k-1];--k;}offsets[k]=v;
    }
    for(uint32_t i=0;i<s->n;i++){
        uint32_t mask=dense?((UINT32_C(1)<<(2*(i%10)))|(UINT32_C(1)<<(2*(i%10)+1))):(UINT32_C(1)<<types[i%10]);
        ref_bn_cell_init(&s->cell[i],mask,i);
        /* Rotating sorted offsets produces increasing target IDs, including wrap. */
        unsigned split=0;while(split<count&&offsets[split]<s->n-i)++split;
        for(unsigned q=0;q<s->fanout;q++){
            uint32_t j=(i+offsets[(split+q)%count])%s->n;
            SSynapse a;memset(&a,0,sizeof a);
            a.target=j;a.branch=(uint8_t)((i+3*j)%BN_D);
            a.inhibitory=(uint8_t)(types[i%10]==GABA);
            float w=((i+1)%s->n==j)?2.7f:(((i*7+j*3)%5==0)?1.05f:0.0f);
            a.weight=a.inhibitory?-w:w;
            set_synapse(s,(size_t)i*s->fanout+q,&a);
        }
    }
}
void scale_stimulus(SNet *s,uint64_t t){
    memset(s->input,0,s->n*sizeof *s->input);
    for(uint32_t block=0;block<s->n/10;block++){
        uint64_t phase=t+17u*(uint64_t)block;
        if(phase%211<25){
            uint32_t i=block*10+(uint32_t)((phase/211)%10);
            s->input[i][0]=6;s->input[i][7]=5;
        }
    }
}
static int bounded_f(float x,float lo,float hi){return isfinite(x)&&x>=lo&&x<=hi;}
int scale_valid(const SNet *s){
    if(!facil_valid(s)||(s->packed>=3&&!soa_metadata_valid(s)))return 0;
    for(uint32_t i=0;i<s->n;i++){
        if(!ref_bn_cell_valid(&s->cell[i])||!bounded_f(s->pretrace[i],0,1.000001f))return 0;
        uint32_t last=0;
        for(unsigned q=0;q<s->fanout;q++){
            if(s->packed==2&&!p11_valid_route(&s->p11[(size_t)i*s->fanout+q]))return 0;
            const SSynapse a=scale_synapse(s,(size_t)i*s->fanout+q);
            if(a.target>=s->n||a.target==i||(q&&a.target<=last)||a.branch>=BN_D||a.inhibitory>1||
                !bounded_f(a.weight,a.inhibitory?-3:0,a.inhibitory?0:3)||!bounded_f(a.eligibility,-1,1))return 0;
            last=a.target;
        }
    }
    for(uint32_t r=0;r<s->r;r++)for(unsigned k=0;k<BN_C;k++)if(!bounded_f(s->field[r][k],0,1))return 0;
    return 1;
}
int scale_equal(const SNet *a,const SNet *b){
    if(a->facil_mode!=b->facil_mode||a->facil_decay!=b->facil_decay||a->facil_gain!=b->facil_gain||a->facil_increment!=b->facil_increment||a->facil_tonic!=b->facil_tonic||a->n!=b->n||memcmp(a->facil_ca,b->facil_ca,a->n*sizeof(float)))return 0;
    if(a->n!=b->n||a->r!=b->r||a->fanout!=b->fanout||a->tick!=b->tick||a->learning!=b->learning||
        memcmp(a->cell,b->cell,a->n*sizeof *a->cell)||
        memcmp(a->field,b->field,a->r*sizeof *a->field)||
        memcmp(a->pretrace,b->pretrace,a->n*sizeof *a->pretrace))return 0;
    for(size_t p=0;p<(size_t)a->n*a->fanout;p++){
        SSynapse x=scale_synapse(a,p),y=scale_synapse(b,p);
        if(x.target!=y.target||x.branch!=y.branch||x.inhibitory!=y.inhibitory||
           memcmp(&x.weight,&y.weight,sizeof(float))||memcmp(&x.eligibility,&y.eligibility,sizeof(float)))return 0;
    }
    return 1;
}
static uint64_t hash_bytes(uint64_t h,const void *ptr,size_t bytes){
    const unsigned char*p=ptr;
    for(size_t i=0;i<bytes;i++){h^=p[i];h*=UINT64_C(1099511628211);}
    return h;
}
uint64_t scale_digest(const SNet *s){
    uint64_t h=UINT64_C(14695981039346656037);
    h=hash_bytes(h,&s->n,sizeof s->n);h=hash_bytes(h,&s->r,sizeof s->r);
    h=hash_bytes(h,&s->tick,sizeof s->tick);h=hash_bytes(h,&s->learning,sizeof s->learning);
    h=hash_bytes(h,s->cell,s->n*sizeof *s->cell);
    /* Canonical 16 bytes: original R08 order including explicit zero padding.
       Equal logical states have equal digests regardless of physical layout. */
    for(size_t p=0;p<(size_t)s->n*s->fanout;p++){
        SSynapse a=scale_synapse(s,p);uint8_t bytes[16]={0};
        memcpy(bytes,&a.weight,4);memcpy(bytes+4,&a.eligibility,4);
        memcpy(bytes+8,&a.target,4);bytes[12]=a.branch;bytes[13]=a.inhibitory;
        h=hash_bytes(h,bytes,sizeof bytes);
    }
    h=hash_bytes(h,s->field,s->r*sizeof *s->field);
    h=hash_bytes(h,s->pretrace,s->n*sizeof *s->pretrace);
    /* Historical OFF physiology digest retained for v1 task continuity. Full
       codec equality always includes config and Ca. */
    if(s->facil_mode==FACIL_OFF)return h;
    h=hash_bytes(h,&s->facil_mode,1);
    h=hash_bytes(h,&s->facil_decay,4);h=hash_bytes(h,&s->facil_gain,4);
    h=hash_bytes(h,&s->facil_increment,4);h=hash_bytes(h,&s->facil_tonic,4);
    return hash_bytes(h,s->facil_ca,s->n*sizeof(float));
}
size_t scale_synapse_bytes(const SNet*s){return s->packed>=3?8:s->packed==2?sizeof(P11Synapse):s->packed?sizeof(PSynapse):sizeof(SSynapse);}
size_t scale_state_bytes(const SNet*s){
    return (size_t)s->n*(sizeof *s->cell+s->fanout*scale_synapse_bytes(s)+sizeof *s->pretrace)+s->r*sizeof *s->field+
      (s->packed>=3?s->route_bytes+(s->packed==4?(size_t)s->n*sizeof(SoARow):0):0);
}
size_t scale_scratch_bytes(const SNet*s){
    return (size_t)s->n*(sizeof *s->drive+sizeof *s->input+sizeof *s->plastic+sizeof *s->prev)+
        (size_t)s->r*(sizeof *s->delta+sizeof *s->base+sizeof *s->release+sizeof *s->mask);
}
uint64_t scale_cross_edges(const SNet*s){
    uint64_t count=0;
    for(uint32_t i=0;i<s->n;i++)for(unsigned q=0;q<s->fanout;q++){
        const SSynapse a=scale_synapse(s,(size_t)i*s->fanout+q);
        if(i/10!=a.target/10&&a.weight!=0)++count;
    }
    return count;
}

int facil_config(SNet*s,unsigned mode,float decay,float gain,float inc,float tonic){
 if(!s->facil_ca||mode>FACIL_SHAM||!bounded_f(decay,0,1)||!bounded_f(gain,0,1)||!bounded_f(inc,0,1)||!bounded_f(tonic,1,2))return 0;
 s->facil_mode=mode;s->facil_decay=decay;s->facil_gain=gain;s->facil_increment=inc;s->facil_tonic=tonic;
 if(mode==FACIL_OFF)memset(s->facil_ca,0,s->n*sizeof(float));
 return 1;
}
int facil_config_default(SNet*s,unsigned mode){return facil_config(s,mode,.9801986733067553f,1.f,.5f,1.f);}
int facil_valid(const SNet*s){
 if(!s->facil_ca||s->facil_mode>FACIL_SHAM||!bounded_f(s->facil_decay,0,1)||!bounded_f(s->facil_gain,0,1)||!bounded_f(s->facil_increment,0,1)||!bounded_f(s->facil_tonic,1,2))return 0;
 for(unsigned i=0;i<s->n;i++)if(!bounded_f(s->facil_ca[i],0,1)||(s->facil_mode==FACIL_OFF&&s->facil_ca[i]!=0.f))return 0;
 return 1;
}

static unsigned width32(uint32_t x){unsigned n=0;while(x){n++;x>>=1;}return n;}
static void set_bits(uint8_t*r,uint64_t bit,unsigned n,uint32_t val){
 for(unsigned k=0;k<n;k++)if((val>>k)&1u)r[(bit+k)>>3]|=(uint8_t)(1u<<((bit+k)&7));
}
int soa_metadata_valid(const SNet*s){
 if(s->packed!=3&&s->packed!=4)return 0;
 if(!s->sw||!s->se||!s->sr)return 0;
 uint64_t bit=0;
 if(s->packed==3){if(s->srow)return 0;bit=(uint64_t)s->n*s->fanout*21;}
 else{
  if(!s->srow)return 0;
  for(unsigned i=0;i<s->n;i++){const SoARow*r=&s->srow[i];
    if(r->bit_offset!=bit||r->base>=s->n||r->width>17||r->flag>2||r->reserved[0]||r->reserved[1])return 0;
    bit+=(uint64_t)s->fanout*(r->width+3+(r->flag==2));
  }
 }
 if(s->route_bytes!=(size_t)((bit+7)/8)+3)return 0;
 if(bit&7){uint8_t mask=(uint8_t)(0xffu<<(bit&7));if(s->sr[bit>>3]&mask)return 0;}
 for(size_t p=(size_t)((bit+7)/8);p<s->route_bytes;p++)if(s->sr[p])return 0;
 return 1;
}
int soa_convert(SNet*s,unsigned layout){
 if(s->packed||!s->syn||(layout!=3&&layout!=4)||!scale_valid(s))return 0;
 size_t count=(size_t)s->n*s->fanout;uint64_t bit=0;
 float*w=malloc(count*sizeof *w),*e=malloc(count*sizeof *e);
 SoARow*row=layout==4?calloc(s->n,sizeof *row):NULL;
 if(!w||!e||(layout==4&&!row)){free(w);free(e);free(row);return 0;}
 if(layout==4){
  for(unsigned i=0;i<s->n;i++){
   size_t b=(size_t)i*s->fanout;uint32_t lo=s->syn[b].target,hi=s->syn[b+s->fanout-1].target;unsigned flag=s->syn[b].inhibitory;
   for(unsigned q=1;q<s->fanout;q++)if(s->syn[b+q].inhibitory!=flag)flag=2;
   row[i].base=lo;row[i].width=width32(hi-lo);row[i].flag=flag;row[i].bit_offset=bit;
   bit+=(uint64_t)s->fanout*(row[i].width+3+(flag==2));
  }
 }else bit=(uint64_t)count*21;
 size_t bytes=(size_t)((bit+7)/8)+3;
 uint8_t*route=calloc(bytes,1);if(!route){free(w);free(e);free(row);return 0;}
 for(unsigned i=0;i<s->n;i++)for(unsigned q=0;q<s->fanout;q++){
   size_t p=(size_t)i*s->fanout+q;SSynapse*a=&s->syn[p];w[p]=a->weight;e[p]=a->eligibility;
   if(layout==3)set_bits(route,(uint64_t)p*21,21,a->target|((uint32_t)a->branch<<17)|((uint32_t)a->inhibitory<<20));
   else{SoARow*r=&row[i];unsigned ww=r->width,mixed=r->flag==2,bits=ww+3+mixed;
    uint32_t val=(a->target-r->base)|((uint32_t)a->branch<<ww)|(mixed?((uint32_t)a->inhibitory<<(ww+3)):0);
    set_bits(route,r->bit_offset+(uint64_t)q*bits,bits,val);
   }
 }
 SSynapse*old=s->syn;s->syn=NULL;s->sw=w;s->se=e;s->sr=route;s->srow=row;s->route_bytes=bytes;s->packed=layout;
 if(!scale_valid(s)){s->syn=old;s->sw=s->se=NULL;s->sr=NULL;s->srow=NULL;s->route_bytes=0;s->packed=0;free(w);free(e);free(route);free(row);return 0;}
 for(size_t p=0;p<count;p++){SSynapse a=scale_synapse(s,p);if(memcmp(&a.weight,&old[p].weight,4)||memcmp(&a.eligibility,&old[p].eligibility,4)||a.target!=old[p].target||a.branch!=old[p].branch||a.inhibitory!=old[p].inhibitory)abort();}
 free(old);return 1;
}
