// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#pragma once
#include <vector>
#include <cmath>
#include <stdexcept>
namespace nc10 {
inline void center(std::vector<float>& v,const std::vector<float>& sham){if(v.size()!=sham.size())throw std::runtime_error("sham shape");for(size_t i=0;i<v.size();i++)v[i]-=sham[i];}
inline double cosine(const std::vector<float>& x,const std::vector<float>& y){if(x.empty()||x.size()!=y.size())throw std::runtime_error("cosine shape");double xy=0,xx=0,yy=0;for(size_t i=0;i<x.size();i++){double a=x[i],b=y[i];xy+=a*b;xx+=a*a;yy+=b*b;}return xx>0&&yy>0?xy/std::sqrt(xx*yy):0.;}
}
