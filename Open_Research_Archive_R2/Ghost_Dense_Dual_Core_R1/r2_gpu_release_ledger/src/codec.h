#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "bn09.h"
#include "release_layout.h"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"FAIL %d %s\n",__LINE__,#c);exit(1);}}while(0)
static float f(uint32_t x){float y;memcpy(&y,&x,4);return y;}
static uint32_t u(float x){uint32_t y;memcpy(&y,&x,4);return y;}
static BNCell from(const uint32_t*p){BNCell c;memset(&c,0,sizeof c);
 c.v=f(p[0]);c.threshold=f(p[1]);c.recovery=f(p[2]);c.rate=f(p[3]);c.adaptation=f(p[4]);c.last_current=f(p[5]);
 for(unsigned k=0;k<8;k++)c.dendrite[k]=f(p[6+k]);for(unsigned k=0;k<6;k++)c.gate[k]=f(p[14+k]);
 for(unsigned k=0;k<20;k++){c.receptor[k]=f(p[20+2*k]);c.reserve[k]=f(p[21+2*k]);}
 c.transmitters=p[60];c.refractory=(uint16_t)p[61];c.fired=(uint8_t)p[62];return c;}
static void to(uint32_t*p,BNCell*c){
 p[0]=u(c->v);p[1]=u(c->threshold);p[2]=u(c->recovery);p[3]=u(c->rate);p[4]=u(c->adaptation);p[5]=u(c->last_current);
 for(unsigned k=0;k<8;k++)p[6+k]=u(c->dendrite[k]);for(unsigned k=0;k<6;k++)p[14+k]=u(c->gate[k]);
 for(unsigned k=0;k<20;k++){p[20+2*k]=u(c->receptor[k]);p[21+2*k]=u(c->reserve[k]);}p[60]=c->transmitters;p[61]=c->refractory;p[62]=c->fired;}
static uint32_t*readbuf(const char*p){uint32_t*b=malloc(WORDS*4);FILE*f=fopen(p,"rb");CHECK(b&&f&&fread(b,4,WORDS,f)==WORDS&&fgetc(f)==EOF&&fclose(f)==0);return b;}
static void writebuf(const char*p,uint32_t*b){FILE*f=fopen(p,"wb");CHECK(f&&fwrite(b,4,WORDS,f)==WORDS&&fclose(f)==0);}
