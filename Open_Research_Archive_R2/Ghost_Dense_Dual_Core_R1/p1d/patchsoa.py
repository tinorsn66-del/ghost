from pathlib import Path
p=Path('src/scale.h');s=p.read_text()
s=s.replace('typedef struct {\n    uint32_t n,r,fanout;', '''typedef struct { uint64_t bit_offset;uint32_t base;uint8_t width,flag,reserved[2]; } SoARow;
typedef char row16[(sizeof(SoARow)==16)?1:-1];
typedef struct {
    uint32_t n,r,fanout;''',1)
s=s.replace('P11Synapse *p11;', '''P11Synapse *p11;
    float *sw,*se;uint8_t *sr;SoARow *srow;size_t route_bytes;''',1)
i=s.index('enum { FACIL_OFF')
s=s[:i]+'''/* 4-byte little-endian bit access, with three explicit zero pad bytes allocated.
 * Bits are immutable after construction. Range metadata is source-specific.
 * All FP32 weights and eligibility are separately aligned arrays. */
static inline uint32_t soa_bits(const uint8_t*r,uint64_t bit,unsigned n){
 const uint8_t*p=r+(bit>>3);uint32_t q=(uint32_t)p[0]|((uint32_t)p[1]<<8)|((uint32_t)p[2]<<16)|((uint32_t)p[3]<<24);
 return (q>>(bit&7))&((1u<<n)-1u);
}
static inline PSynapse soa_read21(const SNet*s,size_t p){
 uint32_t q=soa_bits(s->sr,(uint64_t)p*21u,21);
 PSynapse a={s->sw[p],s->se[p],route_make(q&131071u,(q>>17)&7u,(q>>20)&1u)};
 return a;
}
static inline PSynapse soa_readrow(const SNet*s,size_t p,uint32_t source){
 const SoARow*r=&s->srow[source];unsigned w=r->width, mixed=r->flag==2,bits=w+3+mixed;
 uint64_t pos=r->bit_offset+(uint64_t)(p-(size_t)source*s->fanout)*bits;
 uint32_t q=soa_bits(s->sr,pos,bits);
 uint32_t t=r->base+(q&((1u<<w)-1u));unsigned d=(q>>w)&7u,inh=mixed?((q>>(w+3))&1u):r->flag;
 PSynapse a={s->sw[p],s->se[p],route_make(t,d,inh)};return a;
}
static inline size_t soa_payload(const SNet*s){
 return (size_t)s->n*s->fanout*8+s->route_bytes+(s->packed==4?(size_t)s->n*sizeof(SoARow):0);
}
int soa_convert(SNet*s,unsigned layout);
int soa_metadata_valid(const SNet*s);
''' + s[i:]
p.write_text(s)
p=Path('src/scale_common.c');s=p.read_text()
s=s.replace('free(s->p11);','free(s->p11);free(s->sw);free(s->se);free(s->sr);free(s->srow);',1)
s=s.replace('if(s->packed==2){local=p11_read','if(s->packed>=3){local=s->packed==3?soa_read21(s,p):soa_readrow(s,p,(uint32_t)(p/s->fanout));b=&local;}else if(s->packed==2){local=p11_read',1)
s=s.replace('    if(s->packed==2){PSynapse b=', '    if(s->packed>=3)abort();\n    if(s->packed==2){PSynapse b=',1)
s=s.replace('void scale_reset(SNet *s,int dense){','void scale_reset(SNet *s,int dense){\n    if(s->packed>=3)abort(); /* immutable imported topology, no implicit reset */',1)
s=s.replace('if(!facil_valid(s))return 0;','if(!facil_valid(s)||(s->packed>=3&&!soa_metadata_valid(s)))return 0;',1)
s=s.replace('return s->packed==2?sizeof(P11Synapse):','return s->packed>=3?8:s->packed==2?sizeof(P11Synapse):',1)
s=s.replace('return (size_t)s->n*(sizeof *s->cell+s->fanout*scale_synapse_bytes(s)+sizeof *s->pretrace)+s->r*sizeof *s->field;', '''return (size_t)s->n*(sizeof *s->cell+s->fanout*scale_synapse_bytes(s)+sizeof *s->pretrace)+s->r*sizeof *s->field+
      (s->packed>=3?s->route_bytes+(s->packed==4?(size_t)s->n*sizeof(SoARow):0):0);''',1)
s+='''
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
'''
p.write_text(s)
p=Path('src/scale_kernel.c');s=p.read_text()
needle='#ifdef BN_PACK11\ntypedef P11Synapse KernelSynapse;'
s=s.replace(needle,'''#if defined(BN_SOA21)||defined(BN_SOAROW)
#define TARGET(a) route_target((a)->route)
#define BRANCH(a) route_branch((a)->route)
#define INHIB(a) route_inhibitory((a)->route)
#elif defined(BN_PACK11)
typedef P11Synapse KernelSynapse;''',1)
s=s.replace('    KernelSynapse *const rows=ROW(s);','''#if !defined(BN_SOA21)&&!defined(BN_SOAROW)
    KernelSynapse *const rows=ROW(s);
#endif''',1)
s=s.replace('''#ifdef BN_PACK11
                const PSynapse local=p11_read''','''#if defined(BN_SOA21)
                const PSynapse local=soa_read21(s,p);const PSynapse*a=&local;
#elif defined(BN_SOAROW)
                const PSynapse local=soa_readrow(s,p,i);const PSynapse*a=&local;
#elif defined(BN_PACK11)
                const PSynapse local=p11_read''',1)
s=s.replace('''#ifdef BN_PACK11
                PSynapse local=p11_read''','''#if defined(BN_SOA21)
                PSynapse local=soa_read21(s,p);PSynapse*a=&local;
#elif defined(BN_SOAROW)
                PSynapse local=soa_readrow(s,p,source);PSynapse*a=&local;
#elif defined(BN_PACK11)
                PSynapse local=p11_read''',1)
s=s.replace('''#ifdef BN_PACK11
                p11_write_lanes''','''#if defined(BN_SOA21)||defined(BN_SOAROW)
                s->sw[p]=a->weight;s->se[p]=a->eligibility;
#elif defined(BN_PACK11)
                p11_write_lanes''',1)
p.write_text(s)
