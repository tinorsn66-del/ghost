// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
/* Analyzer never modifies source snapshots; all probes restore complete local copies. */
#include "gnca_driver.c"
int gnca_enabled=0;
FILE *gnca_cells,*gnca_dend,*gnca_chem,*gnca_edges,*gnca_weights,*gnca_regions;
uint64_t gnca_tick;unsigned gnca_id;const char *gnca_phase="task";const float *gnca_external;
static void clone(R15*d,R15*s){Buf b={0};if(!encode(s,&b))fail("encode");R15 t={0};b.reading=1;b.at=0;codec(&b,&t);free(b.p);if(!b.ok||b.at!=b.len||!valid15(&t)||!equal15(&t,s))fail("copy exact");scale_free(&d->net);*d=t;}
static void pathjoin(char p[4096],const char*d,const char*f){if(snprintf(p,4096,"%s/%s",d,f)>=4096)fail("path too long");}
static void snap(R15*r,const char*d,const char*f){char p[4096];pathjoin(p,d,f);if(!save15(r,p))fail("save copy");}
static void reload(R15*r,const char*d,const char*f){char p[4096];pathjoin(p,d,f);R15 check={0};if(!load15(&check,p)||!equal15(&check,r))fail("restore parity");scale_free(&r->net);*r=check;}
static uint64_t idigest(R15*s){Buf b={0};if(!encode(s,&b))fail("digest");uint64_t h=digest(b.p,b.len);free(b.p);return h;}
static void logs(const char*d){
 gnca_cells=open_csv(d,"cells.csv","phase,tick,neuron,v_before,v_after,v_unclipped,v_integrated,threshold,threshold_base,threshold_chemical,threshold_recovery,dendritic_current,intrinsic_current,leak_current,na_current,k_current,ca_current,slow_k_current,hcn_current,total_current,refractory_before,fired,chemical_current,adaptation_current\n");
 gnca_dend=open_csv(d,"dendrites.csv","phase,tick,neuron,branch,dendrite_before,external,drive,dendrite_after,soma_term\n");
 gnca_chem=open_csv(d,"chemical_local.csv","phase,tick,neuron,channel,concentration_delta,receptor,exc_delta,inh_delta,plastic_delta,threshold_mod_delta,recovery_delta,release_delta,current_delta,threshold_delta,fired,fired_without\n");
 gnca_edges=open_csv(d,"edge_events.csv","phase,tick,edge,source,target,branch,weight,inhibitory,drive,drive_without,dendrite,dendrite_without,dendrite_contribution,fired,fired_without,current,current_without,eligibility\n");
 gnca_weights=open_csv(d,"weight_events.csv","phase,tick,edge,weight_before,weight_after,eligibility_before,eligibility_after,gate,gain,pre,post\n");
 gnca_regions=open_csv(d,"chemical_fields.csv","phase,tick,region,channel,before,after_release,after_diffusion_decay\n");
}
static void closelogs(void){fclose(gnca_cells);fclose(gnca_dend);fclose(gnca_chem);fclose(gnca_edges);fclose(gnca_weights);fclose(gnca_regions);}
static void parity(R15*a,R15*b){if(!equal15(a,b))fail("measurement changed complete serialized state");}
static unsigned count_spikes(SNet*s){unsigned n=0;for(unsigned i=0;i<N;i++)n+=s->cell[i].fired;return n;}
static int decision(unsigned count[4]){unsigned top=0,sec=0;int w=WAIT;for(unsigned k=0;k<4;k++){if(count[k]>top){sec=top;top=count[k];w=k;}else if(count[k]>sec)sec=count[k];}return top>=2&&top>sec?w:WAIT;}
static void count_action(SNet*s,unsigned count[4]){for(unsigned k=0;k<4;k++)for(unsigned n=60+10*k;n<70+10*k;n++)count[k]+=s->cell[n].fired;}
static void weightdiff(SNet*a,SNet*b,unsigned *changed,double *l1){*changed=0;*l1=0;for(unsigned p=0;p<N*F;p++){float x=a->syn[p].weight,y=b->syn[p].weight;*changed+=x!=y;*l1+=fabs((double)x-y);}}
static float replay[WINDOW][N][BN_D];
static void get_replay(const char*start){R15 t={0};if(!load15(&t,start)||t.phase!=R15_DECIDE||t.part)fail("replay requires decision start");for(unsigned k=0;k<WINDOW;k++){tick15(&t);memcpy(replay[k],t.net.input,sizeof replay[k]);}scale_free(&t.net);}
static void do_step(SNet*s,const float a[N][BN_D]){memcpy(s->input,a,N*sizeof *s->input);credit_scale_step(s,s->input);}
typedef struct{uint64_t digest;unsigned spikes;int action,outcome;unsigned windows,changed_cells,changed_weights;double weight_l1,field_l1;} Result;
static void compare_end(R15*a,R15*b,Result*r){for(unsigned n=0;n<N;n++)r->changed_cells+=memcmp(&a->net.cell[n],&b->net.cell[n],sizeof(BNCell))!=0;weightdiff(&a->net,&b->net,&r->changed_weights,&r->weight_l1);for(unsigned n=0;n<a->net.r;n++)for(unsigned k=0;k<BN_C;k++)r->field_l1+=fabs((double)a->net.field[n][k]-b->net.field[n][k]);}
static void init_intervention(R15*r,unsigned mask,unsigned id){if(mask==99){for(unsigned i=0;i<r->net.r;i++)r->net.field[i][id]=ref_bn_baseline[id];}else if(mask){r->intervention_kind=mask;r->intervention_id=id;r->intervention_until=(uint32_t)(r->net.tick+WINDOW);}}
static void clear_intervention(R15*r){r->intervention_kind=r->intervention_id=r->intervention_until=0;}
static Result execute(R15*r,int closed){Result z={0};unsigned counts[4]={0};unsigned old=r->trace.spikes;
 if(closed){while(r->phase!=R15_DONE)tick15(r);z.spikes=r->trace.spikes-old;z.outcome=r->outcome;z.action=r->decision.action;z.windows=r->score.windows;}
 else {for(unsigned k=0;k<WINDOW;k++){memcpy(r->net.input,replay[k],sizeof replay[k]);r15_mask=(r->intervention_kind&&r->net.tick<r->intervention_until)?(R15Mask){r->intervention_kind,r->intervention_id}:(R15Mask){0,0};if(r15_mask.kind)causal_scale_step(&r->net,r->net.input);else credit_scale_step(&r->net,r->net.input);r15_mask=(R15Mask){0,0};z.spikes+=count_spikes(&r->net);if(k>=4)count_action(&r->net,counts);}z.action=decision(counts);z.outcome=-1;z.windows=1;}
 clear_intervention(r);z.digest=idigest(r);return z;}
static void probe(FILE*f,const char*start,unsigned mask,unsigned id,int closed){R15 a={0},b={0};if(!load15(&a,start)||!load15(&b,start)||!equal15(&a,&b))fail("probe restore");uint64_t h=idigest(&a);init_intervention(&b,mask,id);Result x=execute(&a,closed),y=execute(&b,closed);compare_end(&a,&b,&y);int same=equal15(&a,&b);if((mask==0||mask==R15_SHAM)&&!same)fail("probe sham mismatch");fprintf(f,"%s,%u,%u,%016llx,%016llx,%016llx,%d,%d,%d,%d,%u,%u,%u,%u,%u,%.12g,%.12g,%d\n",closed?"closed_loop":"fixed_input",mask,id,(unsigned long long)h,(unsigned long long)x.digest,(unsigned long long)y.digest,x.action,y.action,x.outcome,y.outcome,x.spikes,y.spikes,x.windows,y.windows,y.changed_cells,y.weight_l1,y.field_l1,same);scale_free(&a.net);scale_free(&b.net);}
static FILE*probe_header(const char*d){return open_csv(d,"controls.csv","mode,mask,id,start_hash,control_hash,probe_hash,control_action,probe_action,control_outcome,probe_outcome,control_spikes,probe_spikes,control_windows,probe_windows,changed_cells,weight_l1,field_l1,identical\n");}
static void memory_probe(const char*d,const char*start){
 FILE*f=open_csv(d,"memory.csv","branch,stage,pattern,tick,spikes,weight_changes_from_start,weight_l1_from_start,response_distance,hash\n");R15 origin={0};if(!load15(&origin,start))fail("memory origin");float zero[N][BN_D]={{0}};
 for(unsigned arm=0;arm<4;arm++){R15 r={0};clone(&r,&origin);r.net.learning=(arm%2==0);unsigned spike=0;for(unsigned i=0;i<4*WINDOW;i++){do_step(&r.net,arm<2?replay[i%WINDOW]:zero);spike+=count_spikes(&r.net);}unsigned changed;double l1;weightdiff(&origin.net,&r.net,&changed,&l1);fprintf(f,"%u,exposure,none,%llu,%u,%u,%.12g,0,%016llx\n",arm,(unsigned long long)r.net.tick,spike,changed,l1,(unsigned long long)idigest(&r));char name[80];snprintf(name,sizeof name,"memory_%u_exposure.bin",arm);snap(&r,d,name);reload(&r,d,name);
  unsigned delays[]={0,100,1000};unsigned previous=0;
  for(unsigned q=0;q<3;q++){spike=0;for(unsigned k=previous;k<delays[q];k++){do_step(&r.net,zero);spike+=count_spikes(&r.net);}previous=delays[q];weightdiff(&origin.net,&r.net,&changed,&l1);fprintf(f,"%u,delay%u,none,%llu,%u,%u,%.12g,0,%016llx\n",arm,delays[q],(unsigned long long)r.net.tick,spike,changed,l1,(unsigned long long)idigest(&r));snprintf(name,sizeof name,"memory_%u_delay%u.bin",arm,delays[q]);snap(&r,d,name);reload(&r,d,name);
   unsigned activity[2][N]={{0}};uint64_t hashes[2];unsigned totals[2]={0};for(unsigned p=0;p<2;p++){R15 v={0};clone(&v,&r);v.net.learning=0;for(unsigned k=0;k<WINDOW;k++){float in[N][BN_D];memcpy(in,replay[k],sizeof in);if(p)for(unsigned j=0;j<36;j++)memcpy(in[j],replay[k][(j+9)%36],sizeof in[j]);do_step(&v.net,in);for(unsigned n=0;n<N;n++){activity[p][n]+=v.net.cell[n].fired;totals[p]+=v.net.cell[n].fired;}}hashes[p]=idigest(&v);scale_free(&v.net);}
   unsigned dist=0;for(unsigned n=0;n<N;n++)dist+=abs((int)activity[0][n]-(int)activity[1][n]);for(unsigned p=0;p<2;p++)fprintf(f,"%u,recall%u,%s,%llu,%u,%u,%.12g,%u,%016llx\n",arm,delays[q],p?"novel":"familiar",(unsigned long long)(r.net.tick+WINDOW),totals[p],changed,l1,dist,(unsigned long long)hashes[p]);
  }scale_free(&r.net);
 }fclose(f);scale_free(&origin.net);
}
static void analyze(const char*d,const char*start){R15 a={0},b={0},initial={0};if(!load15(&a,start)||!load15(&b,start)||!load15(&initial,start)||!equal15(&a,&b)||a.phase!=R15_DECIDE||a.part)fail("checkpoint needs full decision-start state");snap(&a,d,"start.bin");reload(&b,d,"start.bin");logs(d);FILE*f=open_csv(d,"parity.csv","phase,tick,reference_hash,instrument_hash,exact\n");unsigned ticks=0,task_ticks=0;
 while(a.phase!=R15_DONE){gnca_phase=a.phase==R15_DECIDE?"decision":"feedback";gnca_enabled=0;tick15(&a);gnca_enabled=1;tick15(&b);gnca_enabled=0;parity(&a,&b);fprintf(f,"%s,%llu,%016llx,%016llx,1\n",gnca_phase,(unsigned long long)a.net.tick,(unsigned long long)idigest(&a),(unsigned long long)idigest(&b));if(++ticks==18){snap(&b,d,"mid.bin");reload(&b,d,"mid.bin");parity(&a,&b);}task_ticks++;}
 snap(&b,d,"task_end.bin");int outcome=b.outcome;gnca_phase="neutral";float zero[N][BN_D]={{0}};for(unsigned i=0;i<64;i++){memset(a.net.input,0,N*sizeof *a.net.input);memset(b.net.input,0,N*sizeof *b.net.input);credit_scale_step(&a.net,a.net.input);gnca_enabled=1;gnca_scale_step(&b.net,b.net.input);gnca_enabled=0;parity(&a,&b);fprintf(f,"neutral,%llu,%016llx,%016llx,1\n",(unsigned long long)a.net.tick,(unsigned long long)idigest(&a),(unsigned long long)idigest(&b));ticks++;}(void)zero;
 snap(&b,d,"neutral_end.bin");reload(&b,d,"neutral_end.bin");parity(&a,&b);fclose(f);closelogs();
 f=open_csv(d,"synapses.csv","edge,source,target,branch,inhibitory,weight_start,weight_end,eligibility_start,eligibility_end\n");for(unsigned p=0;p<N*F;p++){SSynapse*x=&initial.net.syn[p],*y=&b.net.syn[p];fprintf(f,"%u,%u,%u,%u,%u,%.9g,%.9g,%.9g,%.9g\n",p,p/F,x->target,x->branch,x->inhibitory,x->weight,y->weight,x->eligibility,y->eligibility);}fclose(f);
 get_replay(start);f=probe_header(d);unsigned masks[]={0,1,2,3,4,5,6,7,8},ids[]={0,0,16,66,16,0,0,66,16};for(unsigned i=0;i<sizeof masks/sizeof *masks;i++)for(unsigned closed=0;closed<2;closed++)probe(f,start,masks[i],ids[i],closed);for(unsigned ch=0;ch<BN_C;ch++)for(unsigned closed=0;closed<2;closed++)probe(f,start,99,ch,closed);fclose(f);
 memory_probe(d,start);f=open_csv(d,"run.csv","seed,cycle,index,start_tick,task_ticks,neutral_ticks,parity_ticks,task_outcome,initial_hash,final_hash\n");fprintf(f,"%u,%u,%u,%llu,%u,64,%u,%d,%016llx,%016llx\n",initial.seed,initial.cycle,initial.index,(unsigned long long)initial.net.tick,task_ticks,ticks,outcome,(unsigned long long)idigest(&initial),(unsigned long long)idigest(&b));fclose(f);scale_free(&a.net);scale_free(&b.net);scale_free(&initial.net);printf("GNCA PASS: %u exact complete-state comparisons; trace, 58 probes, memory diagnostics saved\n",ticks);
}
static void neutral_analyze(const char*d,const char*start){
 R15 a={0},b={0};if(!load15(&a,start)||!load15(&b,start)||!equal15(&a,&b))fail("neutral checkpoint");a.net.learning=b.net.learning=0;snap(&a,d,"locked_start.bin");reload(&b,d,"locked_start.bin");parity(&a,&b);logs(d);
 FILE*f=open_csv(d,"neutral_parity.csv","tick,reference_hash,instrument_hash,exact,sampled,spikes\n");unsigned total=0,last=0,first=0;
 for(unsigned k=0;k<1000;k++){
  memset(a.net.input,0,N*sizeof *a.net.input);memset(b.net.input,0,N*sizeof *b.net.input);credit_scale_step(&a.net,a.net.input);gnca_phase=k<32?"neutral_start":"neutral_end";int sample=k<32||k>=968;gnca_enabled=sample;gnca_scale_step(&b.net,b.net.input);gnca_enabled=0;parity(&a,&b);unsigned n=count_spikes(&b.net);total+=n;if(k<32)first+=n;if(k>=968)last+=n;fprintf(f,"%llu,%016llx,%016llx,1,%d,%u\n",(unsigned long long)b.net.tick,(unsigned long long)idigest(&a),(unsigned long long)idigest(&b),sample,n);
  if(k==499){snap(&b,d,"neutral_500.bin");reload(&b,d,"neutral_500.bin");parity(&a,&b);}
 }
 snap(&b,d,"neutral_1000.bin");reload(&b,d,"neutral_1000.bin");parity(&a,&b);closelogs();fclose(f);f=open_csv(d,"neutral_summary.csv","seed,ticks,traced_ticks,spikes,first32,last32\n");fprintf(f,"%u,1000,64,%u,%u,%u\n",a.seed,total,first,last);fclose(f);scale_free(&a.net);scale_free(&b.net);printf("GNCA NEUTRAL PASS: 1000 exact states, 64 fully traced ticks, spikes=%u first32=%u last32=%u\n",total,first,last);
}
unsigned char gnca_group_edges[N*F];
extern void gcausal_scale_step(SNet*,const float (*)[BN_D]);
static void neutral_groups(const char*d,const char*start){
 R15 origin={0};if(!load15(&origin,start))fail("group origin");origin.net.learning=0;snap(&origin,d,"group_locked_start.bin");reload(&origin,d,"group_locked_start.bin");
 FILE*f=open_csv(d,"neutral_groups.csv","group,tick,masked_edges,active_mask,control_spikes,probe_spikes,control_hash,probe_hash,exact\n");FILE*g=open_csv(d,"group_members.csv","group,edge,source,target\n");uint64_t root=idigest(&origin);
 for(unsigned group=0;group<4;group++){
  R15 a={0},b={0};clone(&a,&origin);clone(&b,&origin);if(idigest(&a)!=root||!equal15(&a,&b))fail("group clone");memset(gnca_group_edges,0,sizeof gnca_group_edges);unsigned count=0;
  for(unsigned p=0;p<N*F;p++){unsigned s=p/F;int member=group==1||(group==2&&s<10)||(group==3&&s/10==((s%10)*7+3)%10);if(member){gnca_group_edges[p]=1;count++;fprintf(g,"%u,%u,%u,%u\n",group,p,s,b.net.syn[p].target);}}
  unsigned first=0,last=0,cf=0,cl=0;
  for(unsigned k=0;k<128;k++){
   memset(a.net.input,0,N*sizeof *a.net.input);memset(b.net.input,0,N*sizeof *b.net.input);credit_scale_step(&a.net,a.net.input);r15_mask=(R15Mask){k<64?9:0,0};gcausal_scale_step(&b.net,b.net.input);r15_mask=(R15Mask){0,0};unsigned x=count_spikes(&a.net),y=count_spikes(&b.net);int exact=equal15(&a,&b);if(group==0&&!exact)fail("empty group not transparent");fprintf(f,"%u,%u,%u,%u,%u,%u,%016llx,%016llx,%d\n",group,k,count,k<64,x,y,(unsigned long long)idigest(&a),(unsigned long long)idigest(&b),exact);if(k<64){first+=y;cf+=x;}else{last+=y;cl+=x;}
  }printf("group=%u edges=%u control=%u/%u probe=%u/%u\n",group,count,cf,cl,first,last);scale_free(&a.net);scale_free(&b.net);
 }fclose(f);fclose(g);scale_free(&origin.net);puts("GNCA NEUTRAL GROUP PASS");
}
int main(int argc,char**argv){if(argc!=4&&argc!=6){fputs("usage: gnca analyze|neutral NEW_DIR CHECKPOINT | gnca probe NEW_DIR CHECKPOINT MASK ID\n",stderr);return 2;}unsigned old=bn_fp_enter();if(mkdir(argv[2],0700))fail("new directory required");if(!strcmp(argv[1],"analyze")&&argc==4)analyze(argv[2],argv[3]);else if(!strcmp(argv[1],"neutral")&&argc==4)neutral_analyze(argv[2],argv[3]);else if(!strcmp(argv[1],"neutral-groups")&&argc==4)neutral_groups(argv[2],argv[3]);else if(!strcmp(argv[1],"probe")&&argc==6){unsigned mask=(unsigned)strtoul(argv[4],0,10),id=(unsigned)strtoul(argv[5],0,10);if((mask>8&&mask!=99)||id>=((mask==5||mask==6)?N*F:mask==99?20:N))fail("mask/id");get_replay(argv[3]);FILE*f=probe_header(argv[2]);for(unsigned c=0;c<2;c++){probe(f,argv[3],1,0,c);probe(f,argv[3],mask,id,c);}fclose(f);puts("GNCA PROBE PASS");}else fail("arguments");bn_fp_leave(old);return 0;}
