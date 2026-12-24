// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#pragma once
#include "neurochemistry_nc07.hpp"
namespace nc08 {
inline int inhibitory_pct(int v){return 10+5*(v/4);}
inline bool rectified(int v){return v%4>=2;}
inline float norm_scale(int v){constexpr float scales[]={1.f,1.005f,1.f,1.4f};return scales[v%4];}
// Equal positive/negative incoming magnitude; retain original row L2 norm up to a test multiplier.
inline std::pair<float,float> balance(double pos,double neg,double p2,double n2,float scale){
 if(pos<=0||neg<=0||p2+n2<=0)throw std::invalid_argument("empty E/I row");
 double ratio=pos/neg, g=scale*std::sqrt((p2+n2)/(p2+ratio*ratio*n2));
 return {float(g),float(g*ratio)};
}
inline void production_all(float* c,float a,float novelty,float load,float strength){
 for(int k=0;k<20;k++) c[k]=std::clamp(c[k]+nc07::production(k,a,novelty,load,strength)*(1-c[k]),0.f,1.f);
}
inline void coupling_all(float* c,float strength){
 std::array<float,20> old,delta{};std::copy(c,c+20,old.begin());
 for(int k=0;k<20;k++)delta[nc07::target[k]]+=nc07::interaction(old[k],k,strength);
 for(int k=0;k<20;k++)c[k]=std::clamp(old[k]+delta[k],0.f,1.f);
}
}
