// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#pragma once
#include <vector>
#include <utility>
#include <stdexcept>
namespace nc09 {
inline std::vector<float> response(const std::vector<float>& pre,const std::vector<float>& post,size_t skip){
 if(pre.size()!=post.size()||skip>=pre.size())throw std::invalid_argument("response shape");
 std::vector<float> out(pre.size()-skip);for(size_t i=skip;i<pre.size();++i)out[i-skip]=post[i]-pre[i];return out;
}
inline std::pair<double,double> distances(const std::vector<float>& x,const std::vector<float>& a,const std::vector<float>& b){
 if(x.empty()||x.size()!=a.size()||x.size()!=b.size())throw std::invalid_argument("distance shape");
 double da=0,db=0;for(size_t i=0;i<x.size();++i){double u=double(x[i])-a[i],v=double(x[i])-b[i];da+=u*u;db+=v*v;}return {da,db};
}
inline double margin(double a,double b,int label){return (label==0?b-a:a-b)/(a+b+1e-20);}
}
