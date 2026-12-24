static void apply_gpu(R15*g,const uint32_t*v){
 SNet*s=&g->net;s->tick=(uint64_t)v[OUT_TICK]|((uint64_t)v[OUT_TICK+1]<<32);
 for(unsigned i=0;i<100;i++){
  const uint32_t*p=v+EN_CELL+i*63;BNCell*c=&s->cell[i];float f[60];memcpy(f,p,sizeof f);
  c->v=f[0];c->threshold=f[1];c->recovery=f[2];c->rate=f[3];c->adaptation=f[4];c->last_current=f[5];
  memcpy(c->dendrite,f+6,32);memcpy(c->gate,f+14,24);
  for(unsigned k=0;k<20;k++){c->receptor[k]=f[20+2*k];c->reserve[k]=f[21+2*k];}
  c->transmitters=p[60];c->refractory=(uint16_t)p[61];c->fired=(uint8_t)p[62];
  memcpy(&s->pretrace[i],v+OUT_TRACE+i,4);memcpy(&s->plastic[i],v+OUT_PLASTIC+i,4);s->prev[i]=(uint8_t)v[OUT_PREV+i];
  memcpy(s->drive[i],v+DRIVE+i*8,32);memcpy(s->input[i],v+INPUT+i*8,32);
 }
 for(unsigned i=0;i<9900;i++){SSynapse*a=&s->syn[i];uint32_t t=v[ROUTE+i];C(a->target==(t&131071u)&&a->branch==((t>>17)&7u)&&a->inhibitory==((t>>20)&1u));memcpy(&a->weight,v+OUT_W+i,4);memcpy(&a->eligibility,v+OUT_E+i,4);}
 for(unsigned r=0;r<30;r++){s->mask[r]=v[OUT_MASK+r];memcpy(s->field[r],v+EN_FINAL_FIELD+r*20,80);memcpy(s->delta[r],v+OUT_DELTA+r*20,80);memcpy(s->base[r],v+OUT_BASE+r*20,80);memcpy(s->release[r],v+EN_RELEASE+r*20,80);}
}
static int gpu_flags(const uint32_t*v){
 if(v[TICK_INVALID]||v[EN_INVALID])return 0;
 for(unsigned i=0;i<100;i++)if(v[OUT_INVALID+i]||v[OUT_PREP_INVALID+i]||v[OUT_LEARN_INVALID+i])return 0;
 for(unsigned i=0;i<30;i++)if(v[NATIVE_INVALID+i])return 0;
 return 1;
}
static void saveen(const char*p,ENState*e){FILE*f=fopen(p,"wb");uint64_t h=digest(e,sizeof *e);C(f&&fwrite(&h,8,1,f)==1&&fwrite(e,sizeof *e,1,f)==1&&fclose(f)==0);}
static void loaden(const char*p,ENState*e){FILE*f=fopen(p,"rb");uint64_t h;C(f&&fread(&h,8,1,f)==1&&fread(e,sizeof *e,1,f)==1&&fgetc(f)==EOF&&fclose(f)==0&&h==digest(e,sizeof *e)&&e->mask==EN_ALL);}
static void rawsave(const char*p,const void*b,size_t n){FILE*f=fopen(p,"wb");C(f&&fwrite(b,1,n,f)==n&&fclose(f)==0);}
static void checkpoint(const char*base,unsigned k,R15*a,R15*b,ENState*x,ENState*y,const uint32_t*v,size_t n){
 char p[1024],ep[1024];snprintf(p,sizeof p,"%s-t%u-cpu.bin",base,k);C(save15(a,p));snprintf(ep,sizeof ep,"%s-t%u-cpu.en",base,k);saveen(ep,x);
 snprintf(p,sizeof p,"%s-t%u-gpu.bin",base,k);C(save15(b,p));snprintf(ep,sizeof ep,"%s-t%u-gpu.en",base,k);saveen(ep,y);
 R15 z={0};ENState ze;C(load15(&z,p)&&equal15(&z,b));loaden(ep,&ze);C(!memcmp(y,&ze,sizeof ze));scale_free(&z.net);
 snprintf(p,sizeof p,"%s-t%u-gpu.buf",base,k);rawsave(p,v,n);
}
static unsigned count_fires(R15*r){unsigned n=0;for(unsigned i=0;i<100;i++)n+=r->net.cell[i].fired;return n;}
