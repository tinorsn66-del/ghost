#include "optimized.c"
#include "fp_env.h"
#include "codec.h"
int main(int argc,char**argv){
 CHECK(argc==4);uint32_t*b=readbuf(argv[1]);unsigned fp=bn_fp_enter();unsigned learning=b[LEARNING];CHECK(learning<=1);
 BNCell cell[N];float delta[30][20],pretrace[N],plastic[N];uint8_t prev[N];
 for(unsigned i=0;i<N;i++){cell[i]=from(b+POSTCELL+i*L);CHECK(bn_cell_valid(&cell[i]));prev[i]=b[PREV+i];pretrace[i]=.90f*f(b[TRACE+i])+(prev[i]?.1f:0);plastic[i]=f(b[PLASTIC+i]);}
 for(unsigned r=0;r<30;r++)for(unsigned k=0;k<20;k++)delta[r][k]=f(b[DELTA+r*20+k]);
 if(learning)for(unsigned i=0;i<N;i++){unsigned r=i*3u/10u;plastic[i]=mod_plastic(&cell[i],delta[r],b[MASK+r]);}
 for(unsigned i=0;i<N;i++){b[OUT_PREV+i]=prev[i];b[OUT_TRACE+i]=u(pretrace[i]);b[OUT_PLASTIC+i]=u(plastic[i]);b[OUT_PREP_INVALID+i]=0;}
 writebuf(argv[2],b);
 for(unsigned source=0;source<N;source++){
   const int pre=prev[source];const float trace=pretrace[source];
   for(unsigned p=source*99;p<(source+1)*99;p++){
    uint32_t route=b[ROUTE+p];unsigned target=route&131071u,inh=(route>>20)&1u;
    float w=f(b[W+p]),e=f(b[E+p]);
    if(learning){
     const int post=cell[target].fired;
     e=clip(.985f*e+(post?.15f*trace:0)-(pre&&!post?.012f:0),-1,1);
     const float da=delta[target*3u/10u][DA];
     const float gate=da>.045f?da-.045f:da<-.045f?da+.045f:0.0f;
     const float gain=bn_read_receptor(&cell[target],DA)*(1.0f+.25f*plastic[target]);
     const float dw=.035f*gate*gain*e;w=clip(w+dw,inh?-3:0,inh?0:3);
    }
    CHECK(isfinite(w)&&isfinite(e)&&w>=(inh?-3:0)&&w<=(inh?0:3)&&e>=-1&&e<=1);
    b[OUT_W+p]=u(w);b[OUT_E+p]=u(e);
   }b[OUT_LEARN_INVALID+source]=0;
 }
 bn_fp_leave(fp);writebuf(argv[3],b);free(b);return 0;
}
