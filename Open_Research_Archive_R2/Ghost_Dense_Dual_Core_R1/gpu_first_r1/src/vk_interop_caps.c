#include <vulkan/vulkan.h>
#include <stdio.h>
#include <string.h>
#define C(x) do{if(!(x))return 1;}while(0)
int main(void){
 VkApplicationInfo ai={.sType=VK_STRUCTURE_TYPE_APPLICATION_INFO,.apiVersion=VK_API_VERSION_1_2};VkInstanceCreateInfo ci={.sType=VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO,.pApplicationInfo=&ai};VkInstance inst;C(vkCreateInstance(&ci,0,&inst)==VK_SUCCESS);
 VkPhysicalDevice list[16],p=VK_NULL_HANDLE;uint32_t n=16;C(vkEnumeratePhysicalDevices(inst,&n,list)==VK_SUCCESS);
 for(uint32_t i=0;i<n;i++){VkPhysicalDeviceProperties pr;vkGetPhysicalDeviceProperties(list[i],&pr);if(strstr(pr.deviceName,"BC-250"))p=list[i];}C(p);
 VkExternalMemoryHandleTypeFlagBits mh[]={VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_FD_BIT,VK_EXTERNAL_MEMORY_HANDLE_TYPE_DMA_BUF_BIT_EXT};const char*mn[]={"OPAQUE_FD","DMA_BUF"};
 for(int i=0;i<2;i++){VkPhysicalDeviceExternalBufferInfo q={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_EXTERNAL_BUFFER_INFO,.usage=VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,.handleType=mh[i]};VkExternalBufferProperties r={.sType=VK_STRUCTURE_TYPE_EXTERNAL_BUFFER_PROPERTIES};vkGetPhysicalDeviceExternalBufferProperties(p,&q,&r);printf("storage_buffer %s features=0x%x exportFromImported=0x%x compatible=0x%x\n",mn[i],r.externalMemoryProperties.externalMemoryFeatures,r.externalMemoryProperties.exportFromImportedHandleTypes,r.externalMemoryProperties.compatibleHandleTypes);}
 VkExternalSemaphoreHandleTypeFlagBits sh[]={VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_FD_BIT,VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_SYNC_FD_BIT};const char*sn[]={"OPAQUE_FD","SYNC_FD"};
 for(int i=0;i<2;i++){VkPhysicalDeviceExternalSemaphoreInfo q={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_EXTERNAL_SEMAPHORE_INFO,.handleType=sh[i]};VkExternalSemaphoreProperties r={.sType=VK_STRUCTURE_TYPE_EXTERNAL_SEMAPHORE_PROPERTIES};vkGetPhysicalDeviceExternalSemaphoreProperties(p,&q,&r);printf("binary_semaphore %s features=0x%x exportFromImported=0x%x compatible=0x%x\n",sn[i],r.externalSemaphoreFeatures,r.exportFromImportedHandleTypes,r.compatibleHandleTypes);}
 vkDestroyInstance(inst,0);return 0;
}
