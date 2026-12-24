#include <glob.h>
#include <sys/statvfs.h>
static long long procval(const char*path,const char*key){
 FILE*f=fopen(path,"r");if(!f)return -1;char line[256];long long value=-1;
 size_t n=strlen(key);while(fgets(line,sizeof line,f))if(!strncmp(line,key,n)){char c=line[n];if(c==':'||c==' '||c=='\t'){char *p=line+n+(c==':');value=strtoll(p,NULL,10);break;}}
 fclose(f);return value;
}
static long temp_named(const char*name){
 glob_t g;memset(&g,0,sizeof g);long max=-1;
 if(glob("/sys/class/hwmon/hwmon*/name",0,0,&g))return -1;
 for(size_t i=0;i<g.gl_pathc;i++){FILE*f=fopen(g.gl_pathv[i],"r");char s[128]={0};if(!f)continue;if(!fgets(s,sizeof s,f)){fclose(f);continue;}fclose(f);s[strcspn(s,"\r\n")]=0;if(strcmp(s,name))continue;
  char path[512];size_t len=strlen(g.gl_pathv[i]);if(len<5||len-4+20>=sizeof path)continue;memcpy(path,g.gl_pathv[i],len-4);strcpy(path+len-4,"temp*_input");
  glob_t tg;memset(&tg,0,sizeof tg);if(!glob(path,0,0,&tg)){for(size_t j=0;j<tg.gl_pathc;j++){FILE*t=fopen(tg.gl_pathv[j],"r");long v;if(t){if(fscanf(t,"%ld",&v)==1&&v>max)max=v;fclose(t);}}globfree(&tg);}
 }
 globfree(&g);return max;
}
static int resource_guard(FILE*log,unsigned ordinal,long long*last_swap,unsigned*streak,const char*dir){
 long long ram=procval("/proc/meminfo","MemAvailable"),st=procval("/proc/meminfo","SwapTotal"),sf=procval("/proc/meminfo","SwapFree"),outs=procval("/proc/vmstat","pswpout");
 uint64_t disk=0;struct statvfs v;if(statvfs(dir,&v)==0)disk=(uint64_t)v.f_bavail*(uint64_t)v.f_frsize;
 long gpu=temp_named("amdgpu"),cpu=temp_named("k10temp");long long diff=*last_swap<0?0:outs-*last_swap;*last_swap=outs;
 if(diff>0)(*streak)++;else *streak=0;
 int ok=ram>=1212416&&st>0&&sf>=0&&sf*2>=st&&disk>=UINT64_C(1073741824)&&outs>=0&&diff>=0&&*streak<2&&gpu>0&&gpu<=85000&&cpu>0&&cpu<=85000;
 fprintf(log,"%u,%lld,%lld,%lld,%lld,%lld,%u,%ld,%ld,%llu,%d\n",ordinal,ram,st,sf,outs,diff,*streak,gpu,cpu,(unsigned long long)disk,ok);fflush(log);return ok;
}
