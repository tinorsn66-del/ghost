// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#define _POSIX_C_SOURCE 200809L
#include "r15_causal_driver.c"
#include "en_model.h"
#define C(x) do{if(!(x)){fprintf(stderr,"FAIL %d %s\n",__LINE__,#x);exit(1);}}while(0)
float r3_alpha=.035f,r3_decay=.985f,r3_load=1;R3Meter*r3_meter=NULL;
void p1_commit(int a){(void)a;}
void p1_storage_step(SNet*s,const float a[][BN_D]){en_scale_step(s,a);}
int main(int argc,char**argv){
 C(argc==8);unsigned fp=bn_fp_enter();R15 r={0};ENState e;C(load15(&r,argv[1]));FILE*f=fopen(argv[2],"rb");uint64_t h;C(f&&fread(&h,8,1,f)==1&&fread(&e,sizeof e,1,f)==1&&fclose(f)==0&&h==digest(&e,sizeof e)&&e.mask==EN_ALL);int learning=atoi(argv[3]),io=atoi(argv[4]),stop=atoi(argv[5]);C(learning>=0&&learning<=1&&io>=0&&io<=1&&stop>=0&&stop<=1);
 r.net.learning=learning;en_state=&e;en_events=NULL;en_dispatch=1;uint64_t before=r.net.tick;
 if(!stop){en_scale_step(&r.net,io?r.net.input:NULL);C(r.net.tick==before+1);}else C(r.net.tick==before);
 C(save15(&r,argv[6]));f=fopen(argv[7],"wb");h=digest(&e,sizeof e);C(f&&fwrite(&h,8,1,f)==1&&fwrite(&e,sizeof e,1,f)==1&&fclose(f)==0);scale_free(&r.net);bn_fp_leave(fp);return 0;
}
