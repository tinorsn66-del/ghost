#include "optimized.c"
#include "fp_env.h"
#include "codec.h"
#include "en_model.h"
#include "en_hook.h"
int main(int argc,char**argv){
 CHECK(argc==3);uint32_t*b=readbuf(argv[1]);unsigned fp=bn_fp_enter();
 BNCell c[100];float field[30][20],release[30][20];SNet s={0};s.n=100;s.r=30;s.fanout=99;s.cell=c;s.field=field;s.release=release;s.facil_mode=FACIL_OFF;
 ENState e;CHECK(sizeof e==EN_WORDS*4);memcpy(&e,b+EN_IN,sizeof e);CHECK(e.magic==0x454e5231&&(e.mask&~EN_ALL)==0&&e.mask!=0);s.tick=e.ticks;en_state=&e;en_events=NULL;
 for(unsigned i=0;i<100;i++){c[i]=from(b+PRECELL+i*L);CHECK(bn_cell_valid(&c[i]));}
 for(unsigned r=0;r<30;r++)for(unsigned k=0;k<20;k++){field[r][k]=f(b[FIELD+r*20+k]);release[r][k]=f(b[NATIVE_RELEASE+r*20+k]);}
 en_begin(&s);
 for(unsigned i=0;i<100;i++)c[i]=from(b+POSTCELL+i*L);
 en_before_native_release(&s);
 for(unsigned i=0;i<100;i++)c[i]=from(b+NATIVE_CELL+i*L);
 en_after_native_release(&s,NULL);
 for(unsigned i=0;i<100;i++){CHECK(bn_cell_valid(&c[i]));to(b+EN_CELL+i*L,&c[i]);}
 for(unsigned r=0;r<30;r++)for(unsigned k=0;k<20;k++)b[EN_RELEASE+r*20+k]=u(release[r][k]);
 memcpy(b+EN_AFTER_RELEASE,&e,sizeof e);
 for(unsigned r=0;r<30;r++)for(unsigned k=0;k<20;k++){float x=release[r][k],d=0;if(r)d+=.025f*(release[r-1][k]-x);if(r+1<30)d+=.025f*(release[r+1][k]-x);field[r][k]=x+d;b[EN_DIFF+r*20+k]=u(field[r][k]);}
 en_after_diffusion(&s);
 for(unsigned r=0;r<30;r++)for(unsigned k=0;k<20;k++){field[r][k]=bn_baseline[k]+(field[r][k]-bn_baseline[k])*decay_factor[k];b[EN_FINAL_FIELD+r*20+k]=u(field[r][k]);}
 en_after_decay(&s);memcpy(b+EN_FINAL,&e,sizeof e);b[EN_INVALID]=0;en_state=NULL;bn_fp_leave(fp);writebuf(argv[2],b);free(b);return 0;
}
