#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <xmmintrin.h>
enum {Q=32768};
int main(int argc,char**argv){
 if(argc!=3)return 1;
 uint32_t*p=malloc(3u*Q*4u);FILE*f=fopen(argv[1],"rb");if(!p||!f||fread(p,4,Q*3,f)!=Q*3||fclose(f))return 2;
 unsigned old=_mm_getcsr();_mm_setcsr(old|0x8040u);
 for(unsigned i=0;i<Q;i++){float a,b,v;memcpy(&a,p+i,4);memcpy(&b,p+Q+i,4);v=a/b;memcpy(p+2*Q+i,&v,4);}
 _mm_setcsr(old);f=fopen(argv[2],"wb");if(!f||fwrite(p,4,Q*3,f)!=Q*3||fclose(f))return 3;free(p);return 0;
}
