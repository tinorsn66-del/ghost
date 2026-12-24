// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#pragma once
#include "neurochemistry_nc04.hpp"
namespace nc05 {
constexpr float LOW=-0.020f, HIGH=0.008f, DEAD=0.0003f, RATE=0.0004f, MAX_STEP=0.00025f;
constexpr int INTERVAL=50;
inline float chemical_delta(const float* c,const _Float16* r,float scale){
 float d=0;
 for(int j=0;j<20;j++){int k=nc::enabled[j];d+=nc::coeff[j]*(c[k]-nc::channels[k].base)*float(r[k]);}
 return std::clamp(d*scale,-nc::MAX_DELTA*scale,nc::MAX_DELTA*scale);
}
inline float effective(float base,float offset,float delta,bool bounded){
 float g=(base+offset)+delta;
 return bounded?std::clamp(g,base+LOW,base+HIGH):g;
}
struct AGC {
 std::vector<float> offset;
 explicit AGC(int regions):offset(regions,0.f){}
 void update(const std::vector<float>& ema){
  if(ema.size()!=offset.size())throw std::invalid_argument("AGC size");
  for(size_t r=0;r<offset.size();r++){
   if(!std::isfinite(ema[r])||ema[r]<0||ema[r]>1)throw std::invalid_argument("AGC activity");
   float e=nc04::TARGET-ema[r];
   if(std::abs(e)<=DEAD)continue;
   float u=RATE*(e-std::copysign(DEAD,e))/nc04::TARGET;
   offset[r]=std::clamp(offset[r]+std::clamp(u,-MAX_STEP,MAX_STEP),LOW,HIGH);
  }
 }
};
}
