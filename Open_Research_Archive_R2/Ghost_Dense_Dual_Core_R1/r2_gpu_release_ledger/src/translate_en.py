from pathlib import Path
import re
def extract(s,name):
 start=s.index(name);b=s.index('{',start);d=1;j=b+1
 while d:d+=(s[j]=='{')-(s[j]=='}');j+=1
 return s[start:j]
def common(x):
 x=x.replace('static ','').replace('unsigned ','uint ').replace('uint32_t','uint').replace('const ','').replace('s->','s.').replace('c->','c.').replace('fminf','min').replace('fmaxf','max').replace('fabsf','abs').replace('isfinite','finitef')
 x=x.replace('ENFast*s','inout ENFast s').replace('BNCell*c','inout BNCell c').replace('ENPeptide*s','inout ENPeptide s').replace('ENEndocrine *s','inout ENEndocrine s')
 x=x.replace('float q[20])','inout float q[20])').replace('float requested[20])','inout float requested[20])')
 x=x.replace('if(m&(1u<<GLY))','if((m&(1u<<GLY))!=0u)').replace('if(m&(1u<<ADO))','if((m&(1u<<ADO))!=0u)').replace('if(m&(1u<<HT5))','if((m&(1u<<HT5))!=0u)').replace('if(m&(1u<<AEA))','if((m&(1u<<AEA))!=0u)').replace('if(m&(1u<<EPI))','if((m&(1u<<EPI))!=0u)')
 x=x.replace('c.fired?','(c.fired!=0u)?').replace('if(fired){','if(fired!=0){').replace('sp=fired?','sp=(fired!=0)?')
 x=x.replace('if(!(s.phenotype&BIT(k)))','if((s.phenotype&BIT(k))==0u)').replace('if(!(s.phenotype&BIT(k))||','if((s.phenotype&BIT(k))==0u||')
 x=x.replace('assert(finitef(a)&&a>=0&&a<=s.pending[j]+1e-8f&&a<=s.reserve[j]+1e-8f);','if(!(finitef(a)&&a>=0&&a<=s.pending[j]+1e-8f&&a<=s.reserve[j]+1e-8f))invalid_flag=true;')
 x=re.sub(r'memset\(s\.(\w+),0,sizeof s\.\1\);',r'for(uint j=0u;j<5u;j++)s.\1[j]=0.f;',x)
 x=x.replace('(void)id;(void)native_mask;','')
 return x
fast=Path('modules/fast.c').read_text();pep=Path('modules/peptides.c').read_text();end=Path('modules/endocrine.c').read_text()
names=[('cl',fast,'static float cl'),('pos',fast,'static float pos'),('produce',fast,'static void produce'),('en_fast_tick',fast,'void en_fast_tick'),('en_fast_commit',fast,'void en_fast_commit'),('unit',pep,'static float unit'),('ramp',pep,'static float ramp'),('en_peptide_tick',pep,'void en_peptide_tick'),('en_peptide_commit',pep,'void en_peptide_commit'),('pos',end,'static float pos'),('unit',end,'static float unit'),('filt',end,'static float filt'),('en_endocrine_tick',end,'void en_endocrine_tick'),('en_endocrine_commit',end,'bool en_endocrine_commit')]
source=[];translated=[]
for name,mod,match in names:
 orig=extract(mod,match);source.append(orig);x=common(orig)
 if mod==fast:
  replacements=[('1.f/(1.f+2.f*pos(f[GLU]-.35f))','softdivide(1.f,1.f+2.f*pos(f[GLU]-.35f))'),('.014f*s.reserve[0]*comp/(1+2*s.slow)','softdivide(.014f*s.reserve[0]*comp,1+2*s.slow)'),('1.f/(1.f+4.f*pos(f[HT5]-.5f))','softdivide(1.f,1.f+4.f*pos(f[HT5]-.5f))')]
  for a,b in replacements:x=x.replace(a,b)
 elif mod==pep:
  for a,b in [('(x-low)/span','softdivide(x-low,span)'),('dend/18.f','softdivide(dend,18.f)'),('adaptation/8.f','softdivide(adaptation,8.f)')]:x=x.replace(a,b)
  x=re.sub(r'float (refill|maxreq)\[EN_PEPTIDE_N\]=\{([^}]+)\};',r'float \1[EN_PEPTIDE_N]=float[EN_PEPTIDE_N](\2);',x)
 elif mod==end:
  for a,b in [('s.prl_drive/(1.f+4.f*pos(c[5]))','softdivide(s.prl_drive,1.f+4.f*pos(c[5]))'),('c[EN_CORT]/3.f','softdivide(c[EN_CORT],3.f)'),('s.demand_slow/(1.f+8.f*s.cort_feedback)','softdivide(s.demand_slow,1.f+8.f*s.cort_feedback)'),('room/4096.f','softdivide(room,4096.f)')]:x=x.replace(a,b)
  x=x.replace('float rate[3]={.004f*prl,.008f*s.cort_drive,.006f*s.mel_drive};','float rate[3]=float[3](.004f*prl,.008f*s.cort_drive,.006f*s.mel_drive);')
  x=re.sub(r'\b(pos|unit|filt|ch)\b',lambda m:'end_'+m.group(0),x)
 translated.append(x)
Path('src/en_original_extracted.txt').write_text('\n'.join(source))
Path('src/en_modules.inc').write_text('\n'.join(translated))
