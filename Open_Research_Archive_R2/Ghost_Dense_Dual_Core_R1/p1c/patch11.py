from pathlib import Path
p=Path('src/scale.h');s=p.read_text()
needle='typedef struct {float weight,eligibility;uint32_t route;} PSynapse;'
assert s.count(needle)==1
s=s.replace(needle,needle+'''
/* P1c: physically compact, lossless FP32 lanes. No unaligned float pointer. */
typedef struct {uint8_t b[11];} P11Synapse;
typedef char p11_is_11[(sizeof(P11Synapse)==11)?1:-1];
''')
needle='typedef char wide_is_16'
i=s.index(needle)
s=s[:i]+'''static inline uint32_t p11_route(const P11Synapse *p){
    uint32_t q=(uint32_t)p->b[8]|((uint32_t)p->b[9]<<8)|((uint32_t)p->b[10]<<16);
    return route_make(q&131071u,(q>>17)&7u,(q>>20)&1u);
}
static inline int p11_valid_route(const P11Synapse*p){
    uint32_t q=(uint32_t)p->b[8]|((uint32_t)p->b[9]<<8)|((uint32_t)p->b[10]<<16);
    return !(q>>21)&&(q&131071u)<100000;
}
static inline PSynapse p11_read(const P11Synapse*p){
    PSynapse a; __builtin_memcpy(&a.weight,p->b,4);__builtin_memcpy(&a.eligibility,p->b+4,4);
    a.route=p11_route(p);return a;
}
static inline void p11_write_lanes(P11Synapse*p,const PSynapse*a){
    __builtin_memcpy(p->b,&a->weight,4);__builtin_memcpy(p->b+4,&a->eligibility,4);
}
static inline int p11_write(P11Synapse*p,const PSynapse*a){
    uint32_t t=route_target(a->route);if(t>=100000)return 0;
    uint32_t q=t|((uint32_t)route_branch(a->route)<<17)|((uint32_t)route_inhibitory(a->route)<<20);
    p11_write_lanes(p,a);p->b[8]=q;p->b[9]=q>>8;p->b[10]=q>>16;return 1;
}
''' + s[i:]
s=s.replace('PSynapse *psyn;','PSynapse *psyn;\n    P11Synapse *p11;')
p.write_text(s)
p=Path('src/scale_common.c');s=p.read_text()
s=s.replace('if(n<10||','if(packed<0||packed>2||n<10||',1).replace('s->packed=(uint8_t)(packed!=0);','s->packed=(uint8_t)packed;')
s=s.replace('if(s->packed){ALLOC(psyn,(size_t)n*fanout);}else','if(s->packed==2){ALLOC(p11,(size_t)n*fanout);}else if(s->packed){ALLOC(psyn,(size_t)n*fanout);}else',1)
s=s.replace('free(s->psyn);','free(s->psyn);free(s->p11);',1)
s=s.replace('const PSynapse *b=&s->psyn[p];','PSynapse local;const PSynapse *b; if(s->packed==2){local=p11_read(&s->p11[p]);b=&local;}else b=&s->psyn[p];',1)
s=s.replace('if(s->packed){PSynapse *b=&s->psyn[p];','if(s->packed==2){PSynapse b={a->weight,a->eligibility,route_make(a->target,a->branch,a->inhibitory)};if(!p11_write(&s->p11[p],&b))abort();}\n    else if(s->packed){PSynapse *b=&s->psyn[p];',1)
s=s.replace('if(s->packed)memset(s->psyn,','if(s->packed==2)memset(s->p11,0,(size_t)s->n*s->fanout*sizeof *s->p11);\n    else if(s->packed)memset(s->psyn,',1)
s=s.replace('const SSynapse a=scale_synapse(s,(size_t)i*s->fanout+q);','if(s->packed==2&&!p11_valid_route(&s->p11[(size_t)i*s->fanout+q]))return 0;\n            const SSynapse a=scale_synapse(s,(size_t)i*s->fanout+q);',1)
s=s.replace('return s->packed?sizeof(PSynapse):sizeof(SSynapse);','return s->packed==2?sizeof(P11Synapse):s->packed?sizeof(PSynapse):sizeof(SSynapse);',1)
p.write_text(s)
p=Path('src/scale_kernel.c');s=p.read_text()
s=s.replace('#ifdef BN_PACKED\ntypedef PSynapse KernelSynapse;', '''#ifdef BN_PACK11
typedef P11Synapse KernelSynapse;
#define ROW(s) ((s)->p11)
#define TARGET(a) route_target((a)->route)
#define BRANCH(a) route_branch((a)->route)
#define INHIB(a) route_inhibitory((a)->route)
#elif defined(BN_PACKED)
typedef PSynapse KernelSynapse;''',1)
s=s.replace('const KernelSynapse *a=&rows[p];','''#ifdef BN_PACK11
                const PSynapse local=p11_read(&rows[p]);const PSynapse*a=&local;
#else
                const KernelSynapse *a=&rows[p];
#endif''',1)
s=s.replace('KernelSynapse *a=&rows[p];uint32_t target=TARGET(a);','''#ifdef BN_PACK11
                PSynapse local=p11_read(&rows[p]);PSynapse*a=&local;
#else
                KernelSynapse *a=&rows[p];
#endif
                uint32_t target=TARGET(a);''',1)
needle='a->weight=clip(a->weight+.012f*s->plastic[target]*e,INHIB(a)?-3:0,INHIB(a)?0:3);\n#endif'
assert s.count(needle)==1
s=s.replace(needle,needle+'''
#ifdef BN_PACK11
                p11_write_lanes(&rows[p],a);
#endif''')
p.write_text(s)
