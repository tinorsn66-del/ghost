// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#define _POSIX_C_SOURCE 200809L
#include <vulkan/vulkan.h>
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
int main(int argc,char**argv){
 C(argc==4);
 VkApplicationInfo ai={.sType=VK_STRUCTURE_TYPE_APPLICATION_INFO,.pApplicationName="GPU FIRST R1 diagnostic",.apiVersion=VK_API_VERSION_1_2};
 VkInstanceCreateInfo ii={.sType=VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO,.pApplicationInfo=&ai};VkInstance inst;VK(vkCreateInstance(&ii,0,&inst));
 uint32_t nd=0;VK(vkEnumeratePhysicalDevices(inst,&nd,0));C(nd&&nd<=16);VkPhysicalDevice devs[16],pd=VK_NULL_HANDLE;VK(vkEnumeratePhysicalDevices(inst,&nd,devs));
 VkPhysicalDeviceProperties props;for(uint32_t i=0;i<nd;i++){vkGetPhysicalDeviceProperties(devs[i],&props);if(strstr(props.deviceName,"BC-250")&&props.deviceType!=VK_PHYSICAL_DEVICE_TYPE_CPU){pd=devs[i];break;}}C(pd);printf("device=%s\n",props.deviceName);
 VkPhysicalDeviceFloatControlsProperties fc={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FLOAT_CONTROLS_PROPERTIES};
 VkPhysicalDeviceProperties2 p2={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2,.pNext=&fc};vkGetPhysicalDeviceProperties2(pd,&p2);
 C(fc.shaderDenormFlushToZeroFloat32&&fc.shaderRoundingModeRTEFloat32&&fc.shaderSignedZeroInfNanPreserveFloat32&&fc.shaderDenormFlushToZeroFloat64&&fc.shaderRoundingModeRTEFloat64&&fc.shaderSignedZeroInfNanPreserveFloat64);
 uint32_t nq=0;vkGetPhysicalDeviceQueueFamilyProperties(pd,&nq,0);C(nq&&nq<32);VkQueueFamilyProperties qs[32];vkGetPhysicalDeviceQueueFamilyProperties(pd,&nq,qs);uint32_t qf=UINT32_MAX;for(uint32_t i=0;i<nq;i++)if(qs[i].queueFlags&VK_QUEUE_COMPUTE_BIT){qf=i;break;}C(qf!=UINT32_MAX);
 float pri=1;VkDeviceQueueCreateInfo qi={.sType=VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO,.queueFamilyIndex=qf,.queueCount=1,.pQueuePriorities=&pri};VkPhysicalDeviceFeatures supported;vkGetPhysicalDeviceFeatures(pd,&supported);C(supported.shaderFloat64&&supported.shaderInt64);VkPhysicalDeviceFeatures features={.shaderFloat64=VK_TRUE,.shaderInt64=VK_TRUE};VkDeviceCreateInfo di={.sType=VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO,.queueCreateInfoCount=1,.pQueueCreateInfos=&qi,.pEnabledFeatures=&features};VkDevice dev;VK(vkCreateDevice(pd,&di,0,&dev));VkQueue queue;vkGetDeviceQueue(dev,qf,0,&queue);
 size_t n;void*input=readfile(argv[2],&n);C(n==WORDS*4u);uint32_t stop=((uint32_t*)input)[STOP_FLAG];C(stop<=1u);
 VkBufferCreateInfo bi={.sType=VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO,.size=n,.usage=VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,.sharingMode=VK_SHARING_MODE_EXCLUSIVE};VkBuffer buf;VK(vkCreateBuffer(dev,&bi,0,&buf));VkMemoryRequirements mr;vkGetBufferMemoryRequirements(dev,buf,&mr);C(mr.size<1048576);
 VkPhysicalDeviceMemoryProperties mp;vkGetPhysicalDeviceMemoryProperties(pd,&mp);uint32_t mt=UINT32_MAX;
 for(uint32_t i=0;i<mp.memoryTypeCount;i++)if((mr.memoryTypeBits&(1u<<i))&&(mp.memoryTypes[i].propertyFlags&(VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT|VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT))==(VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT|VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)){mt=i;break;}C(mt!=UINT32_MAX);
 VkMemoryAllocateInfo mi={.sType=VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,.allocationSize=mr.size,.memoryTypeIndex=mt};VkDeviceMemory mem;VK(vkAllocateMemory(dev,&mi,0,&mem));VK(vkBindBufferMemory(dev,buf,mem,0));void*mapped;VK(vkMapMemory(dev,mem,0,mr.size,0,&mapped));memcpy(mapped,input,n);free(input);
 printf("requested=%zu allocation=%llu memoryType=%u heap=%u flags=0x%x\n",n,(unsigned long long)mr.size,mt,mp.memoryTypes[mt].heapIndex,mp.memoryTypes[mt].propertyFlags);
 enum { STAGES=11 };const char*names[STAGES]={"init","en_begin","gather","cell","en_before","native","en_after","plastic_prep","learn","diff","commit"};
 unsigned counts[STAGES]={800,1,800,100,1,30,1,100,100,1,1};
 VkShaderModule shader[STAGES];for(unsigned j=0;j<STAGES;j++){char path[1024];C(snprintf(path,sizeof path,"%s/%s.spv",argv[1],names[j])<(int)sizeof path);size_t sn;uint32_t*code=readfile(path,&sn);C(sn%4==0);VkShaderModuleCreateInfo smi={.sType=VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO,.codeSize=sn,.pCode=code};VK(vkCreateShaderModule(dev,&smi,0,&shader[j]));free(code);}
 VkDescriptorSetLayoutBinding bind={.binding=0,.descriptorType=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,.descriptorCount=1,.stageFlags=VK_SHADER_STAGE_COMPUTE_BIT};
 VkDescriptorSetLayoutCreateInfo li={.sType=VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO,.bindingCount=1,.pBindings=&bind};VkDescriptorSetLayout layout;VK(vkCreateDescriptorSetLayout(dev,&li,0,&layout));
 VkPipelineLayoutCreateInfo pli={.sType=VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO,.setLayoutCount=1,.pSetLayouts=&layout};VkPipelineLayout pl;VK(vkCreatePipelineLayout(dev,&pli,0,&pl));
 VkPipeline pipe[STAGES];for(unsigned j=0;j<STAGES;j++){VkComputePipelineCreateInfo ci={.sType=VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO,.stage={.sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,.stage=VK_SHADER_STAGE_COMPUTE_BIT,.module=shader[j],.pName="main"},.layout=pl};VK(vkCreateComputePipelines(dev,VK_NULL_HANDLE,1,&ci,0,&pipe[j]));}
 VkDescriptorPoolSize ps={.type=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,.descriptorCount=1};VkDescriptorPoolCreateInfo pi={.sType=VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO,.maxSets=1,.poolSizeCount=1,.pPoolSizes=&ps};VkDescriptorPool pool;VK(vkCreateDescriptorPool(dev,&pi,0,&pool));VkDescriptorSetAllocateInfo dsi={.sType=VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO,.descriptorPool=pool,.descriptorSetCount=1,.pSetLayouts=&layout};VkDescriptorSet ds;VK(vkAllocateDescriptorSets(dev,&dsi,&ds));VkDescriptorBufferInfo db={.buffer=buf,.offset=0,.range=n};VkWriteDescriptorSet dw={.sType=VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET,.dstSet=ds,.dstBinding=0,.descriptorCount=1,.descriptorType=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,.pBufferInfo=&db};vkUpdateDescriptorSets(dev,1,&dw,0,0);
 VkCommandPoolCreateInfo cpi={.sType=VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO,.queueFamilyIndex=qf};VkCommandPool cp;VK(vkCreateCommandPool(dev,&cpi,0,&cp));VkCommandBufferAllocateInfo cai={.sType=VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,.commandPool=cp,.level=VK_COMMAND_BUFFER_LEVEL_PRIMARY,.commandBufferCount=1};VkCommandBuffer cmd;VK(vkAllocateCommandBuffers(dev,&cai,&cmd));VkCommandBufferBeginInfo begin={.sType=VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO,.flags=VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT};VK(vkBeginCommandBuffer(cmd,&begin));
 VkMemoryBarrier hb={.sType=VK_STRUCTURE_TYPE_MEMORY_BARRIER,.srcAccessMask=VK_ACCESS_HOST_WRITE_BIT,.dstAccessMask=VK_ACCESS_SHADER_READ_BIT|VK_ACCESS_SHADER_WRITE_BIT};vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_HOST_BIT,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,0,1,&hb,0,0,0,0);
 vkCmdBindDescriptorSets(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,pl,0,1,&ds,0,0);
 if(!stop){for(unsigned j=0;j<STAGES;j++){vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,pipe[j]);vkCmdDispatch(cmd,(counts[j]+63)/64,1,1);VkMemoryBarrier sb={.sType=VK_STRUCTURE_TYPE_MEMORY_BARRIER,.srcAccessMask=VK_ACCESS_SHADER_WRITE_BIT,.dstAccessMask=VK_ACCESS_SHADER_READ_BIT|VK_ACCESS_SHADER_WRITE_BIT};vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,0,1,&sb,0,0,0,0);}}else puts("STOP_GATE no dispatch");
 VkMemoryBarrier bh={.sType=VK_STRUCTURE_TYPE_MEMORY_BARRIER,.srcAccessMask=VK_ACCESS_SHADER_WRITE_BIT,.dstAccessMask=VK_ACCESS_HOST_READ_BIT};vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,1,&bh,0,0,0,0);VK(vkEndCommandBuffer(cmd));
 VkSubmitInfo si={.sType=VK_STRUCTURE_TYPE_SUBMIT_INFO,.commandBufferCount=1,.pCommandBuffers=&cmd};uint64_t st=ns();VK(vkQueueSubmit(queue,1,&si,VK_NULL_HANDLE));VK(vkQueueWaitIdle(queue));printf("dispatch_wait_ns=%llu\n",(unsigned long long)(ns()-st));
 FILE*out=fopen(argv[3],"wb");C(out&&fwrite(mapped,1,n,out)==n&&fclose(out)==0);
 vkUnmapMemory(dev,mem);vkDestroyCommandPool(dev,cp,0);vkDestroyDescriptorPool(dev,pool,0);for(unsigned j=0;j<STAGES;j++)vkDestroyPipeline(dev,pipe[j],0);vkDestroyPipelineLayout(dev,pl,0);vkDestroyDescriptorSetLayout(dev,layout,0);for(unsigned j=0;j<STAGES;j++)vkDestroyShaderModule(dev,shader[j],0);vkDestroyBuffer(dev,buf,0);vkFreeMemory(dev,mem,0);vkDestroyDevice(dev,0);vkDestroyInstance(inst,0);puts("VK_COMPLETE");return 0;
}
