#ifndef PACK8_H
#define PACK8_H
#include <stdint.h>
#include <math.h>
#include <immintrin.h>
#include <string.h>
typedef uint64_t Pack8;
typedef char eight_bytes[(sizeof(Pack8)==8)?1:-1];
/* F16C, immediate 0 = nearest, ties-to-even (not MXCSR rounding).
   Binary16 subnormals are stored; F16C conversion does not flush them. */
static inline uint16_t half(float x){return _cvtss_sh(x,0);}
static inline float unhalf(uint16_t h){return _cvtsh_ss(h);}
static inline int pack8(float w,float e,uint32_t t,unsigned b,unsigned inh,Pack8*out){
 if(!isfinite(w)||!isfinite(e)||e < -1||e>1||t>=100000||b>=8||inh>1||w<(inh?-3:0)||w>(inh?0:3))return 0;
 *out=(uint64_t)half(w)|((uint64_t)half(e)<<16)|((uint64_t)t<<32)|((uint64_t)b<<49)|((uint64_t)inh<<52);return 1;
}
static inline int unpack8(Pack8 z,float*w,float*e,uint32_t*t,unsigned*b,unsigned*inh){
 if(z>>53)return 0;*w=unhalf(z&65535);*e=unhalf((z>>16)&65535);*t=(z>>32)&131071;*b=(z>>49)&7;*inh=(z>>52)&1;
 return isfinite(*w)&&isfinite(*e)&&*t<100000&&*e>=-1&&*e<=1&&*w>=(*inh?-3:0)&&*w<=(*inh?0:3);
}
#endif
