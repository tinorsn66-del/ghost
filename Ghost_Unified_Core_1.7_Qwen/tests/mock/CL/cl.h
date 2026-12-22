#pragma once
// Test-only minimal OpenCL ABI-shaped declarations; never used in real builds.
#include <cstdint>
#include <cstddef>
#include <cstring>
using cl_int=int32_t;using cl_uint=uint32_t;using cl_ulong=uint64_t;
using cl_mem=void*;using cl_command_queue=void*;using cl_context=void*;using cl_platform_id=void*;using cl_device_id=void*;using cl_program=void*;using cl_kernel=void*;
constexpr cl_int CL_SUCCESS=0;constexpr int CL_TRUE=1,CL_DEVICE_TYPE_ALL=-1,CL_DEVICE_NAME=1,CL_DEVICE_MAX_MEM_ALLOC_SIZE=9,CL_DEVICE_GLOBAL_MEM_SIZE=2,CL_PROGRAM_BUILD_LOG=3,CL_MEM_READ_WRITE=4,CL_MEM_COPY_HOST_PTR=8;
inline cl_int clFinish(cl_command_queue){return 0;}
inline cl_int clEnqueueReadBuffer(cl_command_queue,cl_mem m,int,size_t o,size_t n,void* p,cl_uint,const void*,void*){std::memcpy(p,static_cast<char*>(m)+o,n);return 0;}
inline cl_int clEnqueueWriteBuffer(cl_command_queue,cl_mem m,int,size_t o,size_t n,const void* p,cl_uint,const void*,void*){std::memcpy(static_cast<char*>(m)+o,p,n);return 0;}
// Other calls are syntax-check declarations only.
cl_int clGetPlatformIDs(...);cl_int clGetDeviceIDs(...);cl_int clGetDeviceInfo(...);cl_context clCreateContext(...);cl_command_queue clCreateCommandQueue(...);cl_program clCreateProgramWithSource(...);cl_int clBuildProgram(...);cl_int clGetProgramBuildInfo(...);cl_kernel clCreateKernel(...);cl_mem clCreateBuffer(...);cl_int clSetKernelArg(...);cl_int clEnqueueNDRangeKernel(...);cl_int clEnqueueReadBufferRect(...);cl_int clReleaseMemObject(...);cl_int clReleaseKernel(...);cl_int clReleaseProgram(...);cl_int clReleaseCommandQueue(...);cl_int clReleaseContext(...);
