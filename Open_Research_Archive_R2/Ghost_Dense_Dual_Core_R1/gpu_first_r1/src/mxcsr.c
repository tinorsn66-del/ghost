#include <stdio.h>
#include <xmmintrin.h>
int main(void){unsigned a=_mm_getcsr();_mm_setcsr(a|0x8040u);unsigned b=_mm_getcsr();printf("MXCSR before=0x%08x after=0x%08x FTZ=%u DAZ=%u RoundingControl=%u (0=RNE)\n",a,b,(b>>15)&1,(b>>6)&1,(b>>13)&3);_mm_setcsr(a);return 0;}
