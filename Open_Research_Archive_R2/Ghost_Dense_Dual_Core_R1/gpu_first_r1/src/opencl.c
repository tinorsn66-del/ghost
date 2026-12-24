#define _POSIX_C_SOURCE 200809L
#define CL_TARGET_OPENCL_VERSION 120
#include <CL/cl.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "layout.h"
#define C(x) do{if(!(x)){fprintf(stderr,"FAIL %d %s\n",__LINE__,#x);exit(1);}}while(0)
#define CL(x) do{cl_int e=(x);if(e!=CL_SUCCESS){fprintf(stderr,"CL_FAIL %d err=%d %s\n",__LINE__,e,#x);exit(1);}}while(0)
static void*readfile(const char*p,size_t*n){FILE*f=fopen(p,"rb");C(f&&fseek(f,0,SEEK_END)==0);long z=ftell(f);C(z>0&&z<1048576&&fseek(f,0,SEEK_SET)==0);*n=z;void*b=malloc(*n+1);C(b&&fread(b,1,*n,f)==*n&&fclose(f)==0);((char*)b)[*n]=0;return b;}
int main(int argc,char**argv){
 C(argc==4);cl_uint n=0;CL(clGetPlatformIDs(0,0,&n));C(n&&n<=16);cl_platform_id ps[16],p=NULL;CL(clGetPlatformIDs(n,ps,0));char name[256];
 for(cl_uint i=0;i<n;i++){CL(clGetPlatformInfo(ps[i],CL_PLATFORM_NAME,sizeof name,name,0));if(!strcmp(name,"rusticl")){p=ps[i];break;}}C(p);
 cl_device_id dev;CL(clGetDeviceIDs(p,CL_DEVICE_TYPE_GPU,1,&dev,0));CL(clGetDeviceInfo(dev,CL_DEVICE_NAME,sizeof name,name,0));C(strstr(name,"BC-250"));printf("platform=rusticl device=%s\n",name);
 cl_int e;cl_context ctx=clCreateContext(0,1,&dev,0,0,&e);CL(e);cl_command_queue q=clCreateCommandQueue(ctx,dev,CL_QUEUE_PROFILING_ENABLE,&e);CL(e);
 size_t sn,bn;char*s=readfile(argv[1],&sn);uint32_t*b=readfile(argv[2],&bn);C(bn==WORDS*4u);cl_program prog=clCreateProgramWithSource(ctx,1,(const char**)&s,&sn,&e);CL(e);free(s);
 e=clBuildProgram(prog,1,&dev,"-cl-std=CL1.2 -cl-denorms-are-zero",0,0);if(e){size_t z=0;clGetProgramBuildInfo(prog,dev,CL_PROGRAM_BUILD_LOG,0,0,&z);char*log=malloc(z+1);if(log){clGetProgramBuildInfo(prog,dev,CL_PROGRAM_BUILD_LOG,z,log,0);log[z]=0;fprintf(stderr,"%s\n",log);free(log);}CL(e);}
 cl_kernel k=clCreateKernel(prog,"fixture",&e);CL(e);cl_mem mem=clCreateBuffer(ctx,CL_MEM_READ_WRITE|CL_MEM_COPY_HOST_PTR,bn,b,&e);CL(e);size_t actual=0;CL(clGetMemObjectInfo(mem,CL_MEM_SIZE,sizeof actual,&actual,0));printf("requested=%zu CL_MEM_SIZE=%zu (physical residency unknown)\n",bn,actual);CL(clSetKernelArg(k,0,sizeof mem,&mem));
 size_t global=((ITEMS+63)/64)*64,local=64;cl_event ev;CL(clEnqueueNDRangeKernel(q,k,1,0,&global,&local,0,0,&ev));CL(clWaitForEvents(1,&ev));cl_ulong st,et;CL(clGetEventProfilingInfo(ev,CL_PROFILING_COMMAND_START,sizeof st,&st,0));CL(clGetEventProfilingInfo(ev,CL_PROFILING_COMMAND_END,sizeof et,&et,0));printf("kernel_profile_ns=%llu\n",(unsigned long long)(et-st));CL(clEnqueueReadBuffer(q,mem,CL_TRUE,0,bn,b,0,0,0));FILE*out=fopen(argv[3],"wb");C(out&&fwrite(b,1,bn,out)==bn&&fclose(out)==0);
 free(b);clReleaseEvent(ev);clReleaseMemObject(mem);clReleaseKernel(k);clReleaseProgram(prog);clReleaseCommandQueue(q);clReleaseContext(ctx);puts("CL_COMPLETE");return 0;
}
