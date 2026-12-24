#include "optimized.c"
#include "fp_env.h"
#include "codec.h"
int main(int argc,char**argv){
 CHECK(argc==3);uint32_t*b=readbuf(argv[1]);unsigned fp=bn_fp_enter();
 BNCell c[100];float field[30][20],release[30][20],delta[30][20];uint32_t mask[30];
 for(unsigned i=0;i<100;i++){c[i]=from(b+POSTCELL+i*L);CHECK(bn_cell_valid(&c[i]));}
 for(unsigned r=0;r<30;r++){mask[r]=b[MASK+r];for(unsigned k=0;k<20;k++){field[r][k]=f(b[FIELD+r*20+k]);release[r][k]=field[r][k];delta[r][k]=f(b[DELTA+r*20+k]);}}
 for(unsigned i=0;i<100;i++){if(!c[i].fired)continue;unsigned r=i*3u/10u;float local[20];memcpy(local,field[r],sizeof local);release_delta(&c[i],local,delta[r],mask[r]);for(unsigned k=0;k<20;k++)release[r][k]+=local[k]-field[r][k];}
 for(unsigned r=0;r<30;r++){for(unsigned k=0;k<20;k++)b[NATIVE_RELEASE+r*20+k]=u(clip(release[r][k],0,1));b[NATIVE_INVALID+r]=0;}
 for(unsigned i=0;i<100;i++){CHECK(bn_cell_valid(&c[i]));to(b+NATIVE_CELL+i*L,&c[i]);}
 bn_fp_leave(fp);writebuf(argv[2],b);free(b);return 0;
}
