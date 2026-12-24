// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include <iostream>
#include <fstream>
#include <vector>
#include <array>
#include <stdexcept>
#include <cstdint>
#include "brain_regions.hpp"
// Actual incoming-edge layout: edge-major within each target block.
int main(int argc,char** argv){try{
 if(argc!=2)throw std::runtime_error("usage: callosal_audit checkpoint");
 std::ifstream f(argv[1],std::ios::binary);std::string header;
 if(!std::getline(f,header)||header.size()>8192)throw std::runtime_error("header");
 constexpr int N=3000000,B=250000,E=200;
 std::vector<uint8_t> area(N);for(int i=0;i<N;i++)area[i]=5*brain::hemisphere(i)+brain::region(i);
 uint64_t counts[10][10]={};
 f.seekg(N*4ull,std::ios::cur);std::vector<uint32_t> row(B);
 for(int b=0;b<12;b++){
  for(int e=0;e<E;e++){
   if(!f.read(reinterpret_cast<char*>(row.data()),B*4ull))throw std::runtime_error("truncated links");
   for(int i=0;i<B;i++){if(row[i]>=N)throw std::runtime_error("invalid source index");counts[area[row[i]]][area[b*B+i]]++;}
  }
  f.seekg(B*E*2ull,std::ios::cur);if(!f)throw std::runtime_error("weights seek");
 }
 std::cout<<"{\"matrix\":[";uint64_t total=0,lr=0,rl=0;
 for(int s=0;s<10;s++){if(s)std::cout<<',';std::cout<<'[';for(int t=0;t<10;t++){if(t)std::cout<<',';auto n=counts[s][t];std::cout<<n;total+=n;if(s<5&&t>=5)lr+=n;if(s>=5&&t<5)rl+=n;}std::cout<<']';}
 std::cout<<"],\"total\":"<<total<<",\"left_to_right\":"<<lr<<",\"right_to_left\":"<<rl<<"}\n";
 return total==600000000&&lr&&rl?0:1;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
