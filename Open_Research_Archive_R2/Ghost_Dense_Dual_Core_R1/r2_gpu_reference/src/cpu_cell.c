#include "optimized.c"
#include "fp_env.h"
#include <stdio.h>
#include <stdlib.h>
#include "cell_layout.h"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"FAIL %d %s\n",__LINE__,#c);return 1;}}while(0)
static float f(uint32_t x){float y;memcpy(&y,&x,4);return y;}
static uint32_t u(float x){uint32_t y;memcpy(&y,&x,4);return y;}
static BNCell from(const uint32_t*p){
 BNCell c;memset(&c,0,sizeof c);
 c.v=f(p[0]);c.threshold=f(p[1]);c.recovery=f(p[2]);c.rate=f(p[3]);c.adaptation=f(p[4]);c.last_current=f(p[5]);
 for(unsigned k=0;k<8;k++)c.dendrite[k]=f(p[6+k]);
 for(unsigned k=0;k<6;k++)c.gate[k]=f(p[14+k]);
 for(unsigned k=0;k<20;k++){c.receptor[k]=f(p[20+2*k]);c.reserve[k]=f(p[21+2*k]);}
 c.transmitters=p[60];c.refractory=(uint16_t)p[61];c.fired=(uint8_t)p[62];return c;
}
static void to(uint32_t*p,BNCell*c){
 p[0]=u(c->v);p[1]=u(c->threshold);p[2]=u(c->recovery);p[3]=u(c->rate);p[4]=u(c->adaptation);p[5]=u(c->last_current);
 for(unsigned k=0;k<8;k++)p[6+k]=u(c->dendrite[k]);
 for(unsigned k=0;k<6;k++)p[14+k]=u(c->gate[k]);
 for(unsigned k=0;k<20;k++){p[20+2*k]=u(c->receptor[k]);p[21+2*k]=u(c->reserve[k]);}
 p[60]=c->transmitters;p[61]=c->refractory;p[62]=c->fired;
}
int main(int argc,char**argv){
 CHECK(argc==5);uint32_t*b=calloc(WORDS,4);CHECK(b);FILE*in=fopen(argv[1],"rb");CHECK(in&&fread(b,4,WORDS,in)==WORDS&&fgetc(in)==EOF&&fclose(in)==0);FILE*syn=fopen(argv[2],"rb");CHECK(syn);
 unsigned fp=bn_fp_enter();float drive[N][8]={{0}};
 for(unsigned i=0;i<N;i++)for(unsigned q=0;q<99;q++){
  uint8_t row[14];CHECK(fread(row,1,14,syn)==14);float w;uint32_t target;memcpy(&w,row,4);memcpy(&target,row+8,4);CHECK(target<N&&row[12]<8);
  if(b[CELL+i*L+62])drive[target][row[12]]+=w;
 }CHECK(fgetc(syn)==EOF&&fclose(syn)==0);
 for(unsigned i=0;i<N;i++)for(unsigned k=0;k<8;k++)b[DRIVE+i*8+k]=u(drive[i][k]);
 FILE*out=fopen(argv[3],"wb");CHECK(out&&fwrite(b,4,WORDS,out)==WORDS&&fclose(out)==0);
 float delta[30][20],base[30][20];uint32_t mask[30];
 for(unsigned r=0;r<30;r++){float field[20];for(unsigned k=0;k<20;k++)field[k]=f(b[FIELD+r*20+k]);make_delta(delta[r],field);mask[r]=active_delta(delta[r]);b[OUT_MASK+r]=mask[r];for(unsigned k=0;k<20;k++){base[r][k]=1.0f-.6f*delta[r][k];b[OUT_DELTA+r*20+k]=u(delta[r][k]);b[OUT_BASE+r*20+k]=u(base[r][k]);}}
 for(unsigned i=0;i<N;i++){BNCell c=from(b+CELL+i*L);unsigned r=i*3u/10;CHECK(bn_cell_valid(&c));cell_step_delta(&c,drive[i],delta[r],base[r],mask[r]);CHECK(bn_cell_valid(&c));to(b+OUT_CELL+i*L,&c);b[OUT_PLASTIC+i]=u(mod_plastic(&c,delta[r],mask[r]));b[OUT_INVALID+i]=0;}
 bn_fp_leave(fp);out=fopen(argv[4],"wb");CHECK(out&&fwrite(b,4,WORDS,out)==WORDS&&fclose(out)==0);free(b);return 0;
}
