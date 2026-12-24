#define _POSIX_C_SOURCE 200809L
#include "r15_causal_driver.c"
#include "en_model.h"
#include <vulkan/vulkan.h>
#include <sys/resource.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "unified_layout.h"
#define C(x) do{if(!(x)){fprintf(stderr,"FAIL %d %s\n",__LINE__,#x);exit(1);}}while(0)
#define VK(x) do{VkResult e=(x);if(e!=VK_SUCCESS){fprintf(stderr,"VK_FAIL %d result=%d %s\n",__LINE__,e,#x);exit(1);}}while(0)
static uint64_t ns(void){struct timespec t;C(!clock_gettime(CLOCK_MONOTONIC,&t));return (uint64_t)t.tv_sec*1000000000+t.tv_nsec;}
static void* readfile(const char*p,size_t*n){FILE*f=fopen(p,"rb");C(f&&fseek(f,0,SEEK_END)==0);long z=ftell(f);C(z>0&&z<1048576&&fseek(f,0,SEEK_SET)==0);*n=(size_t)z;void*b=malloc(*n);C(b&&fread(b,1,*n,f)==*n&&fclose(f)==0);return b;}
float r3_alpha=.035f,r3_decay=.985f,r3_load=1;R3Meter*r3_meter=NULL;
void p1_commit(int a){(void)a;}
void p1_storage_step(SNet*s,const float a[][BN_D]){en_scale_step(s,a);}
#include "continuous_helpers.inc"
#include "resource_guard.inc"
int main(int argc,char**argv){
 C(argc==10);unsigned ticks=(unsigned)strtoul(argv[7],NULL,10),resume=(unsigned)atoi(argv[8]),start_count=(unsigned)strtoul(argv[9],NULL,10);C(ticks>0&&ticks<=100000&&resume<=1);
 VkApplicationInfo ai={.sType=VK_STRUCTURE_TYPE_APPLICATION_INFO,.pApplicationName="GPU FIRST R1 diagnostic",.apiVersion=VK_API_VERSION_1_2};
 VkInstanceCreateInfo ii={.sType=VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO,.pApplicationInfo=&ai};VkInstance inst;VK(vkCreateInstance(&ii,0,&inst));
 uint32_t nd=0;VK(vkEnumeratePhysicalDevices(inst,&nd,0));C(nd&&nd<=16);VkPhysicalDevice devs[16],pd=VK_NULL_HANDLE;VK(vkEnumeratePhysicalDevices(inst,&nd,devs));
 VkPhysicalDeviceProperties props;for(uint32_t i=0;i<nd;i++){vkGetPhysicalDeviceProperties(devs[i],&props);if(strstr(props.deviceName,"BC-250")&&props.deviceType!=VK_PHYSICAL_DEVICE_TYPE_CPU){pd=devs[i];break;}}C(pd);printf("device=%s\n",props.deviceName);
 VkPhysicalDeviceFloatControlsProperties fc={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FLOAT_CONTROLS_PROPERTIES};
 VkPhysicalDeviceProperties2 p2={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2,.pNext=&fc};vkGetPhysicalDeviceProperties2(pd,&p2);
 C(fc.shaderDenormFlushToZeroFloat32&&fc.shaderRoundingModeRTEFloat32&&fc.shaderSignedZeroInfNanPreserveFloat32&&fc.shaderDenormFlushToZeroFloat64&&fc.shaderRoundingModeRTEFloat64&&fc.shaderSignedZeroInfNanPreserveFloat64);
 uint32_t nq=0;vkGetPhysicalDeviceQueueFamilyProperties(pd,&nq,0);C(nq&&nq<32);VkQueueFamilyProperties qs[32];vkGetPhysicalDeviceQueueFamilyProperties(pd,&nq,qs);uint32_t qf=UINT32_MAX;for(uint32_t i=0;i<nq;i++)if(qs[i].queueFlags&VK_QUEUE_COMPUTE_BIT){qf=i;break;}C(qf!=UINT32_MAX);
 float pri=1;VkDeviceQueueCreateInfo qi={.sType=VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO,.queueFamilyIndex=qf,.queueCount=1,.pQueuePriorities=&pri};VkPhysicalDeviceFeatures supported;vkGetPhysicalDeviceFeatures(pd,&supported);C(supported.shaderFloat64&&supported.shaderInt64);VkPhysicalDeviceFeatures features={.shaderFloat64=VK_TRUE,.shaderInt64=VK_TRUE};VkDeviceCreateInfo di={.sType=VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO,.queueCreateInfoCount=1,.pQueueCreateInfos=&qi,.pEnabledFeatures=&features};VkDevice dev;VK(vkCreateDevice(pd,&di,0,&dev));VkQueue queue;vkGetDeviceQueue(dev,qf,0,&queue);
 size_t n;void*input=readfile(argv[2],&n);C(n==WORDS*4u);uint32_t stop=((uint32_t*)input)[STOP_FLAG];C(stop==0u);
 VkBufferCreateInfo bi={.sType=VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO,.size=n,.usage=VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,.sharingMode=VK_SHARING_MODE_EXCLUSIVE};VkBuffer buf;VK(vkCreateBuffer(dev,&bi,0,&buf));VkMemoryRequirements mr;vkGetBufferMemoryRequirements(dev,buf,&mr);C(mr.size<1048576);
 VkPhysicalDeviceMemoryProperties mp;vkGetPhysicalDeviceMemoryProperties(pd,&mp);uint32_t mt=UINT32_MAX;
 for(uint32_t i=0;i<mp.memoryTypeCount;i++)if((mr.memoryTypeBits&(1u<<i))&&(mp.memoryTypes[i].propertyFlags&(VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT|VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT))==(VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT|VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)){mt=i;break;}C(mt!=UINT32_MAX);
 VkMemoryAllocateInfo mi={.sType=VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,.allocationSize=mr.size,.memoryTypeIndex=mt};VkDeviceMemory mem;VK(vkAllocateMemory(dev,&mi,0,&mem));VK(vkBindBufferMemory(dev,buf,mem,0));void*mapped;VK(vkMapMemory(dev,mem,0,mr.size,0,&mapped));memcpy(mapped,input,n);free(input);
 printf("requested=%zu allocation=%llu memoryType=%u heap=%u flags=0x%x\n",n,(unsigned long long)mr.size,mt,mp.memoryTypes[mt].heapIndex,mp.memoryTypes[mt].propertyFlags);
 enum { STAGES=12 };const char*names[STAGES]={"advance","init","en_begin","gather","cell","en_before","native","en_after","plastic_prep","learn","diff","commit"};
 unsigned counts[STAGES]={18354,800,1,800,100,1,30,1,100,100,1,1};
 VkShaderModule shader[STAGES];for(unsigned j=0;j<STAGES;j++){char path[1024];C(snprintf(path,sizeof path,"%s/%s.spv",argv[1],names[j])<(int)sizeof path);size_t sn;uint32_t*code=readfile(path,&sn);C(sn%4==0);VkShaderModuleCreateInfo smi={.sType=VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO,.codeSize=sn,.pCode=code};VK(vkCreateShaderModule(dev,&smi,0,&shader[j]));free(code);}
 VkDescriptorSetLayoutBinding bind={.binding=0,.descriptorType=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,.descriptorCount=1,.stageFlags=VK_SHADER_STAGE_COMPUTE_BIT};
 VkDescriptorSetLayoutCreateInfo li={.sType=VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO,.bindingCount=1,.pBindings=&bind};VkDescriptorSetLayout layout;VK(vkCreateDescriptorSetLayout(dev,&li,0,&layout));
 VkPipelineLayoutCreateInfo pli={.sType=VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO,.setLayoutCount=1,.pSetLayouts=&layout};VkPipelineLayout pl;VK(vkCreatePipelineLayout(dev,&pli,0,&pl));
 VkPipeline pipe[STAGES];for(unsigned j=0;j<STAGES;j++){VkComputePipelineCreateInfo ci={.sType=VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO,.stage={.sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,.stage=VK_SHADER_STAGE_COMPUTE_BIT,.module=shader[j],.pName="main"},.layout=pl};VK(vkCreateComputePipelines(dev,VK_NULL_HANDLE,1,&ci,0,&pipe[j]));}
 VkDescriptorPoolSize ps={.type=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,.descriptorCount=1};VkDescriptorPoolCreateInfo pi={.sType=VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO,.maxSets=1,.poolSizeCount=1,.pPoolSizes=&ps};VkDescriptorPool pool;VK(vkCreateDescriptorPool(dev,&pi,0,&pool));VkDescriptorSetAllocateInfo dsi={.sType=VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO,.descriptorPool=pool,.descriptorSetCount=1,.pSetLayouts=&layout};VkDescriptorSet ds;VK(vkAllocateDescriptorSets(dev,&dsi,&ds));VkDescriptorBufferInfo db={.buffer=buf,.offset=0,.range=n};VkWriteDescriptorSet dw={.sType=VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET,.dstSet=ds,.dstBinding=0,.descriptorCount=1,.descriptorType=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,.pBufferInfo=&db};vkUpdateDescriptorSets(dev,1,&dw,0,0);
 VkCommandPoolCreateInfo cpi={.sType=VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO,.queueFamilyIndex=qf};VkCommandPool cp;VK(vkCreateCommandPool(dev,&cpi,0,&cp));VkCommandBufferAllocateInfo cai={.sType=VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,.commandPool=cp,.level=VK_COMMAND_BUFFER_LEVEL_PRIMARY,.commandBufferCount=2};VkCommandBuffer cmd[2];VK(vkAllocateCommandBuffers(dev,&cai,cmd));
 for(unsigned which=0;which<2;which++){
 VkCommandBufferBeginInfo begin={.sType=VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO,.flags=0};VK(vkBeginCommandBuffer(cmd[which],&begin));
 VkMemoryBarrier hb={.sType=VK_STRUCTURE_TYPE_MEMORY_BARRIER,.srcAccessMask=VK_ACCESS_HOST_WRITE_BIT|VK_ACCESS_SHADER_WRITE_BIT,.dstAccessMask=VK_ACCESS_SHADER_READ_BIT|VK_ACCESS_SHADER_WRITE_BIT};vkCmdPipelineBarrier(cmd[which],VK_PIPELINE_STAGE_HOST_BIT|VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,0,1,&hb,0,0,0,0);
 vkCmdBindDescriptorSets(cmd[which],VK_PIPELINE_BIND_POINT_COMPUTE,pl,0,1,&ds,0,0);
 for(unsigned j=which?0:1;j<STAGES;j++){vkCmdBindPipeline(cmd[which],VK_PIPELINE_BIND_POINT_COMPUTE,pipe[j]);vkCmdDispatch(cmd[which],(counts[j]+63)/64,1,1);VkMemoryBarrier sb={.sType=VK_STRUCTURE_TYPE_MEMORY_BARRIER,.srcAccessMask=VK_ACCESS_SHADER_WRITE_BIT,.dstAccessMask=VK_ACCESS_SHADER_READ_BIT|VK_ACCESS_SHADER_WRITE_BIT};vkCmdPipelineBarrier(cmd[which],VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,0,1,&sb,0,0,0,0);}
 VkMemoryBarrier bh={.sType=VK_STRUCTURE_TYPE_MEMORY_BARRIER,.srcAccessMask=VK_ACCESS_SHADER_WRITE_BIT,.dstAccessMask=VK_ACCESS_HOST_READ_BIT};vkCmdPipelineBarrier(cmd[which],VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,1,&bh,0,0,0,0);VK(vkEndCommandBuffer(cmd[which]));}
 R15 cpu={0},gpu={0};ENState ce,ge;C(load15(&cpu,argv[3])&&load15(&gpu,argv[3]));loaden(argv[4],&ce);ge=ce;
 uint32_t*v=mapped;cpu.net.learning=gpu.net.learning=v[LEARNING];C(cpu.net.learning<=1&&v[INPUT_MODE]==0);
 if(resume){C(gpu_flags(v));apply_gpu(&gpu,v);memcpy(&ge,v+EN_FINAL,sizeof ge);C(equal15(&cpu,&gpu)&&!memcmp(&ce,&ge,sizeof ce));}
 unsigned fp=bn_fp_enter();char logpath[1024];snprintf(logpath,sizeof logpath,"%s-ticks.csv",argv[5]);FILE*log=fopen(logpath,"w");C(log);
 fprintf(log,"ordinal,clock,cpu_ns,gpu_ns,compare_ns,cpu_FNV,gpu_FNV,EN_FNV,spikes,exact\n");
 char monitor_path[1024];snprintf(monitor_path,sizeof monitor_path,"%s-resources.csv",argv[5]);FILE*monitor=fopen(monitor_path,"w");C(monitor);
 fprintf(monitor,"ordinal_before,available_kib,swap_total_kib,swap_free_kib,pswpout,delta_pswpout,streak,gpu_mC,cpu_mC,disk_free_B,pass\n");
 long long prev_swap=-1;unsigned swap_streak=0;
 void*prevraw=malloc(n);C(prevraw);unsigned completed=0;uint64_t totalgpu=0,totalcpu=0,totalcmp=0,totalsp=0;
 for(unsigned k=1;k<=ticks;k++){
   if(access(argv[6],F_OK)==0){printf("STOP_FILE before ordinal=%u\n",start_count+k);break;}
   if(k==1||((start_count+k-1)%100)==0){if(!resource_guard(monitor,start_count+k-1,&prev_swap,&swap_streak,".")){printf("RESOURCE_STOP before ordinal=%u\n",start_count+k);break;}}
   memcpy(prevraw,v,n);Buf old={0};C(encode(&cpu,&old));ENState olden=ce;
   uint64_t a=ns();en_state=&ce;en_events=NULL;en_dispatch=1;en_scale_step(&cpu.net,NULL);uint64_t ct=ns()-a;
   unsigned which=(k==1&&!resume)?0:1;VkSubmitInfo si={.sType=VK_STRUCTURE_TYPE_SUBMIT_INFO,.commandBufferCount=1,.pCommandBuffers=&cmd[which]};
   a=ns();VK(vkQueueSubmit(queue,1,&si,VK_NULL_HANDLE));VK(vkQueueWaitIdle(queue));uint64_t gt=ns()-a;
   a=ns();int okay=gpu_flags(v);
   if(okay){apply_gpu(&gpu,v);memcpy(&ge,v+EN_FINAL,sizeof ge);}
   Buf ca={0},ga={0};C(encode(&cpu,&ca));if(okay)C(encode(&gpu,&ga));uint64_t ch=digest(ca.p,ca.len),gh=okay?digest(ga.p,ga.len):0,eh=digest(&ce,sizeof ce);
   okay=okay&&ca.len==ga.len&&!memcmp(ca.p,ga.p,ca.len)&&!memcmp(&ce,&ge,sizeof ce)&&valid15(&cpu)&&valid15(&gpu);
   uint64_t comp=ns()-a;unsigned sp=count_fires(&cpu);
   fprintf(log,"%u,%llu,%llu,%llu,%llu,%016llx,%016llx,%016llx,%u,%d\n",start_count+k,(unsigned long long)cpu.net.tick,(unsigned long long)ct,(unsigned long long)gt,(unsigned long long)comp,(unsigned long long)ch,(unsigned long long)gh,(unsigned long long)eh,sp,okay);fflush(log);
   free(ca.p);free(ga.p);
   if(!okay){char p[1024];R15 prev={0};old.reading=1;old.at=0;codec(&old,&prev);C(old.ok&&old.at==old.len);
    snprintf(p,sizeof p,"%s-mismatch-prior.bin",argv[5]);C(save15(&prev,p));snprintf(p,sizeof p,"%s-mismatch-prior.en",argv[5]);saveen(p,&olden);snprintf(p,sizeof p,"%s-mismatch-prior.buf",argv[5]);rawsave(p,prevraw,n);
    snprintf(p,sizeof p,"%s-mismatch-cpu.bin",argv[5]);C(save15(&cpu,p));snprintf(p,sizeof p,"%s-mismatch-cpu.en",argv[5]);saveen(p,&ce);snprintf(p,sizeof p,"%s-mismatch-gpu.buf",argv[5]);rawsave(p,v,n);printf("FIRST_MISMATCH %u\n",start_count+k);fflush(stdout);exit(4);}
   free(old.p);completed=k;totalgpu+=gt;totalcpu+=ct;totalcmp+=comp;totalsp+=sp;
   unsigned ordinal=start_count+k;int due=(ordinal%10000==0||k==ticks);
   if(due)checkpoint(argv[5],ordinal,&cpu,&gpu,&ce,&ge,v,n);
   if(k%100==0){printf("PASS ordinal=%u gpu_avg_us=%.3f cpu_avg_us=%.3f\n",ordinal,totalgpu/(1000.0*k),totalcpu/(1000.0*k));fflush(stdout);}
 }
 if(completed&&completed<ticks)checkpoint(argv[5],start_count+completed,&cpu,&gpu,&ce,&ge,v,n);
 printf("COMPLETE count=%u totalspikes=%llu gpu_ns=%llu cpu_ns=%llu comparator_ns=%llu\n",completed,(unsigned long long)totalsp,(unsigned long long)totalgpu,(unsigned long long)totalcpu,(unsigned long long)totalcmp);
 struct rusage ru;C(!getrusage(RUSAGE_SELF,&ru));printf("maxrss_kib=%ld\n",ru.ru_maxrss);
 fclose(monitor);fclose(log);free(prevraw);scale_free(&cpu.net);scale_free(&gpu.net);bn_fp_leave(fp);
 vkUnmapMemory(dev,mem);vkDestroyCommandPool(dev,cp,0);vkDestroyDescriptorPool(dev,pool,0);for(unsigned j=0;j<STAGES;j++)vkDestroyPipeline(dev,pipe[j],0);vkDestroyPipelineLayout(dev,pl,0);vkDestroyDescriptorSetLayout(dev,layout,0);for(unsigned j=0;j<STAGES;j++)vkDestroyShaderModule(dev,shader[j],0);vkDestroyBuffer(dev,buf,0);vkFreeMemory(dev,mem,0);vkDestroyDevice(dev,0);vkDestroyInstance(inst,0);puts("VK_COMPLETE");return completed==ticks?0:3;
}
