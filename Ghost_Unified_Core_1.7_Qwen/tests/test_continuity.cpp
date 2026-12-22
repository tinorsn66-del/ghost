#include <CL/cl.h>
#include <vector>
#include <string>
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <cassert>
#include <iostream>
#include "continuity.hpp"
int main(int argc,char** argv){
 assert(argc==2);std::string p=std::string(argv[1])+"/state";
 std::vector<char> gpu(5*1024*1024+17,'A');uint64_t cycle=123;
 std::vector<continuity::Part> parts={{gpu.data(),nullptr,gpu.size()},{nullptr,&cycle,sizeof(cycle)}};
 continuity::save(p,"test",nullptr,parts);
 std::fill(gpu.begin(),gpu.end(),'B');cycle=234;
 continuity::save(p,"test",nullptr,parts);
 std::fill(gpu.begin(),gpu.end(),0);cycle=0;
 continuity::load(p,"test",nullptr,parts);
 assert(cycle==234&&std::all_of(gpu.begin(),gpu.end(),[](char x){return x=='B';}));
 continuity::load(p+".previous","test",nullptr,parts);
 assert(cycle==123&&std::all_of(gpu.begin(),gpu.end(),[](char x){return x=='A';}));
 auto rejected=[&](const std::string& path,const std::string& tag){bool fail=false;try{continuity::load(path,tag,nullptr,parts);}catch(const std::runtime_error&){fail=true;}assert(fail);assert(cycle==123&&gpu[0]=='A'&&gpu.back()=='A');};
 rejected(p,"wrong-tag");
 {std::fstream f(p,std::ios::in|std::ios::out|std::ios::binary);f.seekp(100);f.put('Z');}
 rejected(p,"test");
 std::filesystem::resize_file(p,1024);rejected(p,"test");
 std::cout<<"PASS: multi-block mock GPU/host roundtrip, previous generation, wrong configuration, corrupt and truncated input rejected before restore\n";
}
