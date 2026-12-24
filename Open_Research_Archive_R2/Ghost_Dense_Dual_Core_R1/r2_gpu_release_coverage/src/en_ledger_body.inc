/* Explicit canonical EN sidecar word offsets; double lanes kept IEEE FP64.
   Native ENState verified size73416; first[] is untouched (en_events=NULL).
   GPU uses one invocation in exact source and regional accumulation order. */
#define LF 4u
#define LP 3304u
#define LE 5904u
#define LD 6624u
#define EV (LD+640u)
#define SE (EV+40u)
#define SM (SE+5200u)
double getd(uint p){return packDouble2x32(uvec2(B(EN_FINAL+p),B(EN_FINAL+p+1u)));}
void putd(uint p,double x){uvec2 v=unpackDouble2x32(x);B(EN_FINAL+p)=v.x;B(EN_FINAL+p+1u)=v.y;}
void led(uint arr,uint k,double x){uint p=LD+2u*(arr*20u+k);putd(p,getd(p)+x);}
uint64_t getu(uint p){return uint64_t(B(EN_FINAL+p))|(uint64_t(B(EN_FINAL+p+1u))<<32);}
void putu(uint p,uint64_t x){B(EN_FINAL+p)=uint(x);B(EN_FINAL+p+1u)=uint(x>>32);}
void incu(uint p){uint64_t v=getu(p);if(v==uint64_t(0xfffffffffffffffful)){invalid_flag=true;return;}putu(p,v+1ul);}
void eventadd(uint src,uint k,float accepted){
 incu(EV+2u*k);incu(SE+2u*(src*20u+k));
 uint p=SM+2u*(src*20u+k);putd(p,getd(p)+double(accepted));
}
ENFast fast_load(uint i){uint a=EN_FINAL+LF+i*33u;ENFast s;
 for(uint j=0u;j<5u;j++){s.reserve[j]=F(a+j);s.precursor[j]=F(a+5u+j);s.production[j]=F(a+10u+j);s.replenish[j]=F(a+15u+j);s.loss[j]=F(a+20u+j);s.pending[j]=F(a+25u+j);}
 s.slow=F(a+30u);s.previous_ca=F(a+31u);s.phenotype=B(a+32u);return s;}
void fast_store(uint i,ENFast s){uint a=EN_FINAL+LF+i*33u;
 for(uint j=0u;j<5u;j++){B(a+j)=U(s.reserve[j]);B(a+5u+j)=U(s.precursor[j]);B(a+10u+j)=U(s.production[j]);B(a+15u+j)=U(s.replenish[j]);B(a+20u+j)=U(s.loss[j]);B(a+25u+j)=U(s.pending[j]);}
 B(a+30u)=U(s.slow);B(a+31u)=U(s.previous_ca);B(a+32u)=s.phenotype;}
ENPeptide pep_load(uint i){uint a=EN_FINAL+LP+i*26u;ENPeptide s;s.phenotype=B(a);
 for(uint j=0u;j<7u;j++){s.reserve[j]=F(a+1u+j);s.production[j]=F(a+8u+j);s.pending[j]=F(a+15u+j);}
 s.fast_activity=F(a+22u);s.slow_activity=F(a+23u);s.slow_calcium=F(a+24u);s.dendritic_prime=F(a+25u);return s;}
void pep_store(uint i,ENPeptide s){uint a=EN_FINAL+LP+i*26u;B(a)=s.phenotype;
 for(uint j=0u;j<7u;j++){B(a+1u+j)=U(s.reserve[j]);B(a+8u+j)=U(s.production[j]);B(a+15u+j)=U(s.pending[j]);}
 B(a+22u)=U(s.fast_activity);B(a+23u)=U(s.slow_activity);B(a+24u)=U(s.slow_calcium);B(a+25u)=U(s.dendritic_prime);}
ENEndocrine end_load(uint r){uint a=EN_FINAL+LE+r*24u;ENEndocrine s;
 s.demand_fast=F(a);s.demand_slow=F(a+1u);s.prl_drive=F(a+2u);s.cort_drive=F(a+3u);s.mel_drive=F(a+4u);s.phase=F(a+5u);s.ambient_activity=F(a+6u);
 for(uint j=0u;j<3u;j++){s.reserve[j]=F(a+7u+j);s.precursor[j]=F(a+10u+j);s.last_production[j]=F(a+13u+j);s.last_replenishment[j]=F(a+16u+j);s.pending[j]=F(a+19u+j);}
 s.recent_activity=F(a+22u);s.cort_feedback=F(a+23u);return s;}
void end_store(uint r,ENEndocrine s){uint a=EN_FINAL+LE+r*24u;
 B(a)=U(s.demand_fast);B(a+1u)=U(s.demand_slow);B(a+2u)=U(s.prl_drive);B(a+3u)=U(s.cort_drive);B(a+4u)=U(s.mel_drive);B(a+5u)=U(s.phase);B(a+6u)=U(s.ambient_activity);
 for(uint j=0u;j<3u;j++){B(a+7u+j)=U(s.reserve[j]);B(a+10u+j)=U(s.precursor[j]);B(a+13u+j)=U(s.last_production[j]);B(a+16u+j)=U(s.last_replenishment[j]);B(a+19u+j)=U(s.pending[j]);}
 B(a+22u)=U(s.recent_activity);B(a+23u)=U(s.cort_feedback);}
void fields(uint at,out double a[20]){for(uint k=0u;k<20u;k++)a[k]=0.0lf;for(uint r=0u;r<30u;r++)for(uint k=0u;k<20u;k++)a[k]+=double(F(at+r*20u+k));}
void native_sum(uint at,out double a[20]){for(uint k=0u;k<20u;k++)a[k]=0.0lf;for(uint i=0u;i<100u;i++){BNCell c=loadcell(at+i*L);uint m=c.transmitters;for(uint k=0u;k<20u;k++)if((m&(1u<<k))!=0u)a[k]+=double(c.reserve[k]);}}
float grant(uint at,float req){
 if(!(req>0.f))return 0.f;if(!finitef(req)){invalid_flag=true;return 0.f;}
 float old=F(at),nxt=min(1.f,old+req);
 if(nxt-old>req){if(nxt>old&&nxt>0.f)nxt=FROM(U(nxt)-1u);else{invalid_flag=true;return 0.f;}}
 float a=nxt-old;
 if(!(a>=0.f&&a<=req&&nxt<=1.f)){invalid_flag=true;return 0.f;}
 B(at)=U(nxt);return a;
}
void release_event(uint src,uint k,uint r,float req,inout float accepted[20],uint mask){
 if((mask&(1u<<k))==0u){invalid_flag=true;return;}
 float a=grant(EN_RELEASE+r*20u+k,req);accepted[k]=a;led(7u,k,double(req));led(8u,k,double(a));if(a>0.f)eventadd(src,k,a);
}
void main(){
 if(gl_GlobalInvocationID.x!=0u)return;
 for(uint j=0u;j<EN_WORDS;j++)B(EN_FINAL+j)=B(EN_IN+j);
 for(uint j=0u;j<600u;j++)B(EN_RELEASE+j)=B(NATIVE_RELEASE+j);
 for(uint i=0u;i<100u;i++)storecell(EN_CELL+i*L,loadcell(NATIVE_CELL+i*L));
 uint mask=B(EN_FINAL+1u);if(B(EN_FINAL)!=0x454e5231u||(mask==0u||(mask&~1015768u)!=0u)){B(EN_INVALID)=1u;return;}
 double before[20],nreserve[20],preres[20],nres[20],after[20],dis[20];
 fields(FIELD,before);native_sum(PRECELL,nreserve);
 if(getu(2u)==0ul)for(uint k=0u;k<20u;k++){putd(LD+2u*k,before[k]);putd(LD+2u*(20u+k),nreserve[k]);}
 native_sum(POSTCELL,preres);
 for(uint k=0u;k<20u;k++)led(4u,k,preres[k]-nreserve[k]);
 native_sum(NATIVE_CELL,nres);fields(EN_RELEASE,after);
 for(uint k=0u;k<20u;k++){double debit=preres[k]-nres[k],acc=after[k]-before[k];led(5u,k,debit);led(6u,k,acc);led(15u,k,debit-acc);}
 for(uint i=0u;i<100u;i++){BNCell c=loadcell(NATIVE_CELL+i*L),old=loadcell(POSTCELL+i*L);if(c.fired!=0u){uint m=c.transmitters;for(uint k=0u;k<20u;k++)if((m&(1u<<k))!=0u){float x=old.reserve[k]-c.reserve[k];if(x>0.f)eventadd(i,k,x);}}}
 if(mask!=0u){
 float a[30],d[30],sens[30];uint count[30];for(uint r=0u;r<30u;r++){a[r]=0.f;d[r]=0.f;sens[r]=0.f;count[r]=0u;}
 for(uint i=0u;i<100u;i++){
  uint r=i*3u/10u;BNCell c=loadcell(EN_CELL+i*L);float dend=0.f,absd=0.f,external_drive=0.f;
  for(uint z=0u;z<8u;z++){dend+=c.dendrite[z];absd+=abs(c.dendrite[z]);}
  count[r]++;a[r]+=cl(c.rate*3+float(c.fired)*.5f);d[r]+=cl(softdivide(c.adaptation,8.f)+softdivide(absd,96.f)+float(c.fired)*.25f);sens[r]+=cl(softdivide(external_drive,12.f));
  float q[20],accept[20],ne=c.reserve[NE],field[20];for(uint k=0u;k<20u;k++){q[k]=0.f;accept[k]=0.f;field[k]=F(FIELD+r*20u+k);}
  ENFast fast=fast_load(i);en_fast_tick(fast,mask,c,dend,field,q);led(14u,NE,double(ne-c.reserve[NE]));
  for(uint j=0u;j<5u;j++){uint k=en_fast_channels[j];if((mask&(1u<<k))!=0u){led(9u,k,double(fast.production[j]));led(10u,k,double(fast.replenish[j]));led(11u,k,double(fast.loss[j]));if(q[k]>0.f)release_event(i,k,r,q[k],accept,mask);}}
  en_fast_commit(fast,accept);fast_store(i,fast);
  for(uint k=0u;k<20u;k++){q[k]=0.f;accept[k]=0.f;}
  ENPeptide pep=pep_load(i);en_peptide_tick(pep,i,c.transmitters,int(c.fired),c.rate,c.gate[3],dend,c.adaptation,field,q);
  for(uint j=0u;j<7u;j++){uint k=en_peptide_channels[j];if((mask&(1u<<k))!=0u){led(9u,k,double(pep.production[j]));if(q[k]>0.f)release_event(i,k,r,q[k],accept,mask);}}
  en_peptide_commit(pep,accept);pep_store(i,pep);storecell(EN_CELL+i*L,c);
 }
 if((mask&((1u<<PRL)|(1u<<CORT)|(1u<<MEL)))!=0u)for(uint r=0u;r<30u;r++){
   float q[20],accept[20],field[20];for(uint k=0u;k<20u;k++){q[k]=0.f;accept[k]=0.f;field[k]=F(FIELD+r*20u+k);}
   if(count[r]==0u){invalid_flag=true;continue;}
   ENEndocrine en=end_load(r);en_endocrine_tick(en,softdivide(a[r],float(count[r])),softdivide(d[r],float(count[r])),softdivide(sens[r],float(count[r])),field,q);
   for(uint j=0u;j<3u;j++){uint k=end_ch[j];if((mask&(1u<<k))!=0u){led(9u,k,double(en.last_production[j]));led(10u,k,double(en.last_replenishment[j]));if(q[k]>0.f)release_event(100u+r,k,r,q[k],accept,mask);}}
   if(!en_endocrine_commit(en,accept))invalid_flag=true;end_store(r,en);
 }
 }
 fields(EN_RELEASE,after);
 for(uint j=0u;j<EN_WORDS;j++)B(EN_AFTER_RELEASE+j)=B(EN_FINAL+j);
 for(uint r=0u;r<30u;r++)for(uint k=0u;k<20u;k++){uint i=r*20u+k;float x=F(EN_RELEASE+i),d=0.f;if(r>0u)d+=.025f*(F(EN_RELEASE+i-20u)-x);if(r+1u<30u)d+=.025f*(F(EN_RELEASE+i+20u)-x);B(EN_DIFF+i)=U(x+d);}
 fields(EN_DIFF,dis);for(uint k=0u;k<20u;k++)led(12u,k,dis[k]-after[k]);
 for(uint r=0u;r<30u;r++)for(uint k=0u;k<20u;k++){uint i=r*20u+k;float v=FROM(baseline_bits[k])+(F(EN_DIFF+i)-FROM(baseline_bits[k]))*FROM(decay_bits[k]);B(EN_FINAL_FIELD+i)=U(v);}
 fields(EN_FINAL_FIELD,after);for(uint k=0u;k<20u;k++){led(13u,k,after[k]-dis[k]);putd(LD+2u*(3u*20u+k),after[k]);}incu(2u);
 for(uint i=0u;i<100u;i++)for(uint j=0u;j<60u;j++)if(!finiteword(B(EN_CELL+i*L+j)))invalid_flag=true;
 for(uint i=0u;i<600u;i++)if(!finiteword(B(EN_RELEASE+i))||!finiteword(B(EN_DIFF+i))||!finiteword(B(EN_FINAL_FIELD+i)))invalid_flag=true;
 B(EN_INVALID)=invalid_flag?1u:0u;
}
