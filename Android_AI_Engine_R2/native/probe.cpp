#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <vector>
#include <dlfcn.h>
#ifdef __aarch64__
#include <arm_neon.h>
#endif
#ifdef __ANDROID__
#include <vulkan/vulkan.h>
#endif
static bool cpu_test() {
    constexpr size_t n=1<<18;
    std::vector<float> a(n),b(n);
    for(size_t i=0;i<n;++i){a[i]=float(i%31); b[i]=float(i%13);}
    double expected=0;
    for(size_t i=0;i<n;++i) expected+=a[i]*b[i];
    auto start=std::chrono::steady_clock::now();
    float result=0;
#ifdef __aarch64__
    float32x4_t acc=vdupq_n_f32(0.f);
    for(size_t i=0;i<n;i+=4) acc=vmlaq_f32(acc,vld1q_f32(a.data()+i),vld1q_f32(b.data()+i));
    result=vaddvq_f32(acc);
    const char* backend="ARM64 NEON";
#else
    for(size_t i=0;i<n;++i) result+=a[i]*b[i];
    const char* backend="host scalar";
#endif
    double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count();
    bool ok=std::abs(result-expected)/expected<0.001;
    std::printf("CPU %s: %s ms=%.3f result=%.0f expected=%.0f\n",backend,ok?"PASS":"FAIL",ms,result,expected);
    return ok;
}
#ifdef __ANDROID__
static void vulkan_probe(){
    VkApplicationInfo ai{}; ai.sType=VK_STRUCTURE_TYPE_APPLICATION_INFO; ai.pApplicationName="AI Engine R1 Probe"; ai.apiVersion=VK_API_VERSION_1_0;
    VkInstanceCreateInfo ci{}; ci.sType=VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO; ci.pApplicationInfo=&ai;
    VkInstance instance{};
    VkResult r=vkCreateInstance(&ci,nullptr,&instance);
    std::printf("Vulkan vkCreateInstance=%d\n",r);
    if(r!=VK_SUCCESS)return;
    uint32_t n=0;
    if(vkEnumeratePhysicalDevices(instance,&n,nullptr)!=VK_SUCCESS || !n){puts("No Vulkan GPU");vkDestroyInstance(instance,nullptr);return;}
    std::vector<VkPhysicalDevice> devices(n);
    if(vkEnumeratePhysicalDevices(instance,&n,devices.data())!=VK_SUCCESS){vkDestroyInstance(instance,nullptr);return;}
    for(auto gpu:devices){
        VkPhysicalDeviceProperties p{};vkGetPhysicalDeviceProperties(gpu,&p);
        VkPhysicalDeviceMemoryProperties m{};vkGetPhysicalDeviceMemoryProperties(gpu,&m);
        uint32_t qn=0;vkGetPhysicalDeviceQueueFamilyProperties(gpu,&qn,nullptr);
        std::vector<VkQueueFamilyProperties> q(qn);vkGetPhysicalDeviceQueueFamilyProperties(gpu,&qn,q.data());
        std::printf("Vulkan device=%s api=%u.%u.%u driver=%u\n",p.deviceName,VK_VERSION_MAJOR(p.apiVersion),VK_VERSION_MINOR(p.apiVersion),VK_VERSION_PATCH(p.apiVersion),p.driverVersion);
        for(uint32_t i=0;i<m.memoryHeapCount;++i)std::printf("  heap %u: %.1f MiB flags=%u\n",i,double(m.memoryHeaps[i].size)/1048576,m.memoryHeaps[i].flags);
        for(uint32_t i=0;i<qn;++i)if((q[i].queueFlags&VK_QUEUE_COMPUTE_BIT)&&q[i].queueCount){
            float priority=1.f; VkDeviceQueueCreateInfo qi{};qi.sType=VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO;qi.queueFamilyIndex=i;qi.queueCount=1;qi.pQueuePriorities=&priority;
            VkDeviceCreateInfo di{};di.sType=VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO;di.queueCreateInfoCount=1;di.pQueueCreateInfos=&qi;
            VkDevice dev{};r=vkCreateDevice(gpu,&di,nullptr,&dev);std::printf("  compute queue=%u createDevice=%d (not a shader test)\n",i,r);if(r==VK_SUCCESS)vkDestroyDevice(dev,nullptr);break;
        }
    }
    vkDestroyInstance(instance,nullptr);
}
static void opencl_probe(){
    void* handle=dlopen("libOpenCL.so",RTLD_NOW|RTLD_LOCAL);
    if(!handle){std::printf("OpenCL unavailable in this process: %s\n",dlerror());return;}
    using GetPlatforms=int32_t(*)(uint32_t,void**,uint32_t*);
    auto fn=reinterpret_cast<GetPlatforms>(dlsym(handle,"clGetPlatformIDs"));
    uint32_t count=0;if(fn){int r=fn(0,nullptr,&count);std::printf("OpenCL clGetPlatformIDs=%d count=%u (not a kernel test)\n",r,count);}
    else puts("OpenCL symbol missing");
    dlclose(handle);
}
#endif
int main(){
    bool ok=cpu_test();
#ifdef __ANDROID__
    vulkan_probe();opencl_probe();
#else
    puts("Host only: Android Vulkan and OpenCL not tested.");
#endif
    return ok?0:1;
}
