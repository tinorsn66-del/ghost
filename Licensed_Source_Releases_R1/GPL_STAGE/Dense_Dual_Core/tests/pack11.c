// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
typedef struct {uint8_t b[11];} Pack11;
typedef char exact11[(sizeof(Pack11)==11)?1:-1];
#define C(c) do{if(!(c)){fprintf(stderr,"FAIL %d %s\n",__LINE__,#c);return 1;}}while(0)
static uint32_t get32(const uint8_t*p){return (uint32_t)p[0]|(uint32_t)p[1]<<8|(uint32_t)p[2]<<16|(uint32_t)p[3]<<24;}
static void put32(uint8_t*p,uint32_t x){for(unsigned k=0;k<4;k++)p[k]=(uint8_t)(x>>(8*k));}
static int pack(Pack11*p,uint32_t w,uint32_t e,uint32_t t,unsigned d,unsigned i){if(t>=100000||d>=8||i>1)return 0;uint32_t q=t|(d<<17)|(i<<20);put32(p->b,w);put32(p->b+4,e);for(unsigned j=0;j<3;j++)p->b[8+j]=(uint8_t)(q>>(8*j));return 1;}
static int unpack(Pack11*p,uint32_t*w,uint32_t*e,uint32_t*t,unsigned*d,unsigned*i){uint32_t q=(uint32_t)p->b[8]|(uint32_t)p->b[9]<<8|(uint32_t)p->b[10]<<16;if(q>>21|| (q&131071)>=100000)return 0;*w=get32(p->b);*e=get32(p->b+4);*t=q&131071;*d=(q>>17)&7;*i=(q>>20)&1;return 1;}
int main(int argc,char**argv){
 Pack11 v[3];memset(v,0xA7,sizeof v);uint32_t w,e,t;unsigned d,i;
 const uint32_t bits[]={0,0x80000000,1,0x80000001,0x007fffff,0x00800000,0x3f800000,0xbf800000,0x40400000,0xc0400000};
 for(uint32_t q=0;q<100000;q++)for(unsigned b=0;b<8;b++)for(unsigned h=0;h<2;h++){uint32_t wb=bits[(q+b+h)%10],eb=bits[(q+2*b+h)%10];C(pack(&v[1],wb,eb,q,b,h)&&unpack(&v[1],&w,&e,&t,&d,&i)&&w==wb&&e==eb&&t==q&&d==b&&i==h);for(unsigned k=0;k<11;k++)C(v[0].b[k]==0xA7&&v[2].b[k]==0xA7);}
 C(!pack(&v[1],0,0,100000,0,0)&&!pack(&v[1],0,0,0,8,0)&&!pack(&v[1],0,0,0,0,2));v[1].b[10]|=0x20;C(!unpack(&v[1],&w,&e,&t,&d,&i));
 uint64_t end=(UINT64_C(500000000)-1)*sizeof(Pack11);C(end==UINT64_C(5499999989));printf("ROUTES_PASS 1600000 signed-zero and subnorm-bit-patterns, invalid=4, last_offset=%lu\n",(unsigned long)end);
 for(int n=1;n<argc;n++){
  FILE*f=fopen(argv[n],"rb");C(f);uint8_t head[57];C(fread(head,1,sizeof head,f)==sizeof head&&memcmp(head,"R15CKPT\004",8)==0&&get32(head+24)==4&&get32(head+28)==100&&get32(head+32)==99&&get32(head+36)==30);
  C(fseek(f,57+100*320,SEEK_SET)==0);Pack11*rows=malloc(9900*sizeof *rows);C(rows);
  for(unsigned p=0;p<9900;p++){uint8_t s[14];C(fread(s,1,14,f)==14);C(pack(&rows[p],get32(s),get32(s+4),get32(s+8),s[12],s[13]));}
  C(fseek(f,57+100*320,SEEK_SET)==0);
  for(unsigned p=0;p<9900;p++){uint8_t s[14];C(fread(s,1,14,f)==14&&unpack(&rows[p],&w,&e,&t,&d,&i)&&w==get32(s)&&e==get32(s+4)&&t==get32(s+8)&&d==s[12]&&i==s[13]);}
  free(rows);fclose(f);printf("STATE_LAYOUT_PASS %s 9900 slots 108900 B\n",argv[n]);
 }return 0;
}
