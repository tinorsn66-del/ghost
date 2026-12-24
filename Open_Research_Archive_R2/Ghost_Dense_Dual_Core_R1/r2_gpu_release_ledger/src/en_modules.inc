float cl(float x){return max(0,min(1,x));}
float pos(float x){return max(0,x);}
void produce(inout ENFast s,uint j,float amt){float old=s.reserve[j];s.reserve[j]=cl(old+amt);s.production[j]=s.reserve[j]-old;}
void en_fast_tick(inout ENFast s,uint enable,inout BNCell c,float dend,float f[20],inout float q[20]){
 for(uint j=0u;j<5u;j++)s.production[j]=0.f;for(uint j=0u;j<5u;j++)s.replenish[j]=0.f;for(uint j=0u;j<5u;j++)s.loss[j]=0.f;for(uint j=0u;j<5u;j++)s.pending[j]=0.f;
 uint m=enable&s.phenotype;float activity=cl(c.rate*3+c.fired*.5f+pos(dend-.5f)*.04f);s.slow+=.01f*(activity-s.slow);float ca=c.gate[3];
 if((m&(1u<<GLY))!=0u){
  /* Mixed inhibitory transmitter vesicle supply; high extracellular GLU competes with glycine. */
  float comp=softdivide(1.f,1.f+2.f*pos(f[GLU]-.35f));produce(s,0,.002f*(1-s.reserve[0])*comp);
  q[GLY]=s.pending[0]=(c.fired!=0u)?min(s.reserve[0],softdivide(.014f*s.reserve[0]*comp,1+2*s.slow)):0;
 }
 if((m&(1u<<ADO))!=0u){
  /* ATP-use equivalent, then product export, not transmitter vesicles. */
  float old=s.precursor[1];s.precursor[1]=cl(old+.002f*(1-old));s.replenish[1]=s.precursor[1]-old;
  float demand=cl(.6f*c.fired+.12f*pos(c.gate[0]-.08f)+.04f*pos(dend-1.f));float a=min(s.precursor[1],min(1-s.reserve[1],.004f*demand));
  float pold=s.precursor[1];s.precursor[1]-=a;produce(s,1,pold-s.precursor[1]);
  q[ADO]=s.pending[1]=s.reserve[1]*.03f;
 }
 if((m&(1u<<HT5))!=0u){
  /* Synthetic GLU/5HT dual-phenotype proxy, vesicle refilling and autoregulatory feedback (no subtype claimed). */
  produce(s,2,.0012f*(1-s.reserve[2]));float auto_inh=softdivide(1.f,1.f+4.f*pos(f[HT5]-.5f));
  q[HT5]=s.pending[2]=(c.fired!=0u)?.019f*s.reserve[2]*auto_inh:0;
 }
 if((m&(1u<<AEA))!=0u){
  /* Postsynaptic on-demand lipid precursor mobilization; intracellular hydrolysis. */
  float old=s.precursor[3];s.precursor[3]=cl(old+.001f*(1-old));s.replenish[3]=s.precursor[3]-old;
  float rold=s.reserve[3];s.reserve[3]*=.96f;s.loss[3]=rold-s.reserve[3];
  float signal=cl(pos(ca-.12f)*3.f)*cl(pos(dend-1.f)*.08f+pos(ca-s.previous_ca)*4);float a=min(s.precursor[3],min(1-s.reserve[3],.009f*signal));
  float pold=s.precursor[3];s.precursor[3]-=a;produce(s,3,pold-s.precursor[3]);q[AEA]=s.pending[3]=s.reserve[3]*.35f;
 }
 if((m&(1u<<EPI))!=0u){
  /* PNMT-inspired conversion from existing NE reserve, not creation of a new source neuron. */
  float ne=bn_read_reserve(c,NE),requested=min(ne,min(1-s.reserve[4],.0006f*s.slow));float newne=ne-requested;bn_write_reserve(c,NE,newne);produce(s,4,ne-newne);
  q[EPI]=s.pending[4]=(c.fired!=0u)?.016f*s.reserve[4]*cl(s.slow*3):0;
 }
 s.previous_ca=ca;
}
void en_fast_commit(inout ENFast s,float actual[20]){for(uint j=0;j<EN_FAST_COUNT;j++){float a=actual[en_fast_channels[j]];if(!(finitef(a)&&a>=0&&a<=s.pending[j]+1e-8f&&a<=s.reserve[j]+1e-8f))invalid_flag=true;s.reserve[j]=max(0,s.reserve[j]-a);}}
float unit(float x){return !finitef(x)||x<=0?0:x>=1?1:x;}
float ramp(float x,float low,float span){return unit(softdivide(x-low,span));}
void en_peptide_tick(inout ENPeptide s,uint id,uint native_mask,int fired,
                     float rate,float ca,float dend,float adaptation,
                     float conc[20],inout float requested[20]){
     /* fixed phenotype registered at initialization */
    float r=unit(rate),c=unit(ca),d=unit(softdivide(dend,18.f)),a=unit(softdivide(adaptation,8.f)),sp=(fired!=0)?1.f:0.f;
    s.fast_activity=unit(s.fast_activity+.15f*(sp-s.fast_activity));
    s.slow_activity=unit(s.slow_activity+.015f*(sp-s.slow_activity));
    s.slow_calcium=unit(s.slow_calcium+.04f*(c-s.slow_calcium));
    s.dendritic_prime=unit(s.dendritic_prime+.01f*(c*d-s.dendritic_prime));
    float gca=ramp(c,.015f,.12f);
    float f=s.fast_activity,slow=s.slow_activity,sc=s.slow_calcium,prime=s.dendritic_prime;
    /* Distinct experimental gates. Constants are dimensionless model choices,
       not measured concentration, membrane voltage, time or dose. */
    float gate[EN_PEPTIDE_N];
    gate[0]=gca*ramp(slow+.25f*sc,.025f,.20f)*(.5f+.5f*a);
    gate[1]=gca*ramp(f,.07f,.30f)*(1.f-.35f*a);
    gate[2]=gca*ramp(prime,.005f,.10f)*(.5f+.5f*d);
    gate[3]=gca*ramp(slow+r,.04f,.28f)*(1.f-.75f*unit(conc[EN_PEPTIDE_AVP]));
    gate[4]=gca*ramp(d,.10f,.70f); 
    gate[5]=gca*ramp(f,.18f,.35f)*ramp(slow+r,.06f,.30f);
    gate[6]=gca*ramp(slow,.03f,.20f)*(.3f+.7f*d)*(1.f-.5f*a);
    float refill[EN_PEPTIDE_N]=float[EN_PEPTIDE_N](.00045f,.00065f,.00030f,.00025f,.00055f,.00035f,.00040f);
    float maxreq[EN_PEPTIDE_N]=float[EN_PEPTIDE_N](.012f,.018f,.010f,.009f,.020f,.008f,.013f);
    for(uint i=0;i<EN_PEPTIDE_N;i++){
        uint k=en_peptide_channels[i];s.production[i]=0;s.pending[i]=0;requested[k]=0;
        if((s.phenotype&BIT(k))==0u)continue;
        float old=unit(s.reserve[i]),fill=refill[i]*(1.f-old)*(.5f+.5f*sc);
        s.reserve[i]=unit(old+fill);s.production[i]=s.reserve[i]-old;
        if(fired!=0){float amount=s.reserve[i]*maxreq[i]*unit(gate[i]);
            s.pending[i]=min(s.reserve[i],amount);requested[k]=s.pending[i];
        }
    }
}
void en_peptide_commit(inout ENPeptide s,float accepted[20]){
    for(uint i=0;i<EN_PEPTIDE_N;i++){
        uint k=en_peptide_channels[i];float got=accepted[k];
        if((s.phenotype&BIT(k))==0u||!finitef(got)||got<0)got=0;
        got=min(got,min(s.pending[i],s.reserve[i]));
        s.reserve[i]-=got;s.pending[i]=0;
    }
}
float end_pos(float v){return finitef(v)&&v>0?v:0;}
float end_unit(float v){return min(1,end_pos(v));}
float end_filt(float old,float x,float alpha){return end_unit(old+alpha*(x-old));}
void en_endocrine_tick(inout ENEndocrine s,float a,float d,float sensory,float c[20],inout float requested[20]){
    a=end_unit(a); d=end_unit(d); sensory=end_unit(sensory);
    s.phase += 1.f/4096.f;
    if(s.phase>=1.f)s.phase-=1.f;
    s.demand_fast=end_filt(s.demand_fast,d,1.f/32.f);
    s.demand_slow=end_filt(s.demand_slow,s.demand_fast,1.f/128.f);
    s.ambient_activity=end_filt(s.ambient_activity,sensory,1.f/32.f);
    s.recent_activity=end_filt(s.recent_activity,a,1.f/512.f);
    // DA inhibits secretion, not a goal value or a reward injection.
    s.prl_drive=end_filt(s.prl_drive,a,1.f/32.f); // filtered activity, inhibition below
    float prl=softdivide(s.prl_drive,1.f+4.f*end_pos(c[5]));
    // HPA proxy: demand integrator drives product synthesis; delayed feedback suppresses it.
    s.cort_feedback=end_filt(s.cort_feedback,end_unit(softdivide(c[EN_CORT],3.f)),1.f/64.f);
    s.cort_drive=end_filt(s.cort_drive,softdivide(s.demand_slow,1.f+8.f*s.cort_feedback),1.f/64.f);
    // Phase is a model clock, not a calibrated circadian pacemaker. Quiet alone cannot release MEL.
    float night=max(0.f,1.f-4.f*abs(s.phase-.75f));
    float quiet=(1.f-s.ambient_activity)*(1.f-a);
    s.mel_drive=end_filt(s.mel_drive,night*quiet*s.recent_activity,1.f/64.f);
    float rate[3]=float[3](.004f*prl,.008f*s.cort_drive,.006f*s.mel_drive);
    for(uint i=0;i<3;i++){
        // Precursor and product share end_unit-capacity resource; external metabolism replenishes slowly.
        float room=max(0.f,1.f-s.precursor[i]-s.reserve[i]);
        float refill=min(room,softdivide(room,4096.f));
        float p0=s.precursor[i]; s.precursor[i]+=refill;
        s.last_replenishment[i]=s.precursor[i]-p0;
        // PRL slowly refills a vesicular product pool. CORT/MEL synthesize only under stimulus.
        // No sustained steroid/melatonin product store: cap synthesis to unmet per-tick demand.
        float synth=i==0?min(.0005f,max(0.f,.25f-s.reserve[i])):max(0.f,rate[i]-s.reserve[i]);
        synth=min(synth,s.precursor[i]);
        float before=s.precursor[i]; s.precursor[i]-=synth;
        s.last_production[i]=before-s.precursor[i];
        s.reserve[i]+=s.last_production[i];
        s.pending[i]=min(end_unit(rate[i]),s.reserve[i]);
        requested[end_ch[i]]=s.pending[i];
    }
}
bool en_endocrine_commit(inout ENEndocrine s,float actual[20]){
    for(uint i=0;i<3;i++) if(!finitef(actual[end_ch[i]])||actual[end_ch[i]]<0||actual[end_ch[i]]>s.pending[i]||actual[end_ch[i]]>s.reserve[i])return false;
    for(uint i=0;i<3;i++){s.reserve[i]-=actual[end_ch[i]];s.pending[i]=0;}
    return true;
}