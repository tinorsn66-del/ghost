// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#pragma once
#include <fstream>
#include <stdexcept>
#include <filesystem>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
namespace continuity {
struct Part {cl_mem gpu; void* host; size_t bytes;};
inline bool exists(const std::string& p){return std::filesystem::exists(p);}
inline void require(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
inline void clok(cl_int e){require(e==CL_SUCCESS,"checkpoint OpenCL transfer failed");}
inline void syncpath(const std::string& p){int fd=open(p.c_str(),O_RDONLY);require(fd>=0,"checkpoint fsync open");int r=fsync(fd);close(fd);require(r==0,"checkpoint fsync failed");}
inline uint64_t hash(uint64_t h,const char* p,size_t n){for(size_t i=0;i<n;++i){h^=static_cast<unsigned char>(p[i]);h*=1099511628211ULL;}return h;}
inline std::string header(const std::string& tag,const std::vector<Part>& parts){std::string h=tag;for(auto& x:parts)h+=":"+std::to_string(x.bytes);return h+"\n";}
inline void save(const std::string& path,const std::string& tag,cl_command_queue q,const std::vector<Part>& parts){
    std::string tmp=path+".tmp",prev=path+".previous",linktmp=prev+".tmp";
    // Single owner is enforced by the launcher. Never touch original legacy files.
    int fd=open(tmp.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);require(fd>=0,"checkpoint temporary file exists or cannot create");close(fd);
    try{
        clok(clFinish(q));std::ofstream f(tmp,std::ios::binary|std::ios::trunc);require(bool(f),"checkpoint open failed");
        auto h=header(tag,parts);f.write(h.data(),h.size());uint64_t sum=hash(14695981039346656037ULL,h.data(),h.size());
        std::vector<char> buf(4*1024*1024);
        for(auto& x:parts)for(size_t off=0;off<x.bytes;){size_t n=std::min(buf.size(),x.bytes-off);if(x.gpu)clok(clEnqueueReadBuffer(q,x.gpu,CL_TRUE,off,n,buf.data(),0,nullptr,nullptr));else memcpy(buf.data(),static_cast<char*>(x.host)+off,n);sum=hash(sum,buf.data(),n);f.write(buf.data(),n);require(bool(f),"checkpoint write failed");off+=n;}
        f.write(reinterpret_cast<char*>(&sum),sizeof(sum));f.flush();require(bool(f),"checkpoint flush failed");f.close();require(bool(f),"checkpoint close failed");syncpath(tmp);
        if(exists(path)){require(!exists(linktmp),"stale previous temporary link");std::filesystem::create_hard_link(path,linktmp);std::filesystem::rename(linktmp,prev);}
        std::filesystem::rename(tmp,path);syncpath(std::filesystem::path(path).parent_path().string());
    }catch(...){std::error_code e;std::filesystem::remove(tmp,e);throw;}
}
inline void load(const std::string& path,const std::string& tag,cl_command_queue q,const std::vector<Part>& parts){
    std::ifstream f(path,std::ios::binary);require(bool(f),"checkpoint open failed");auto h=header(tag,parts);std::string got(h.size(),'\0');f.read(got.data(),got.size());require(got==h,"checkpoint format or configuration mismatch");
    uint64_t sum=hash(14695981039346656037ULL,h.data(),h.size()),stored=0;std::vector<char> buf(4*1024*1024);
    // Verify the whole file before applying any bytes to the GPU.
    for(auto& x:parts)for(size_t off=0;off<x.bytes;){size_t n=std::min(buf.size(),x.bytes-off);f.read(buf.data(),n);require(bool(f),"checkpoint truncated");sum=hash(sum,buf.data(),n);off+=n;}
    f.read(reinterpret_cast<char*>(&stored),sizeof(stored));require(bool(f)&&stored==sum&&f.peek()==EOF,"checkpoint checksum or length mismatch");
    f.clear();f.seekg(h.size());
    for(auto& x:parts)for(size_t off=0;off<x.bytes;){size_t n=std::min(buf.size(),x.bytes-off);f.read(buf.data(),n);require(bool(f),"checkpoint reread failed");if(x.gpu)clok(clEnqueueWriteBuffer(q,x.gpu,CL_TRUE,off,n,buf.data(),0,nullptr,nullptr));else memcpy(static_cast<char*>(x.host)+off,buf.data(),n);off+=n;}
}
}
