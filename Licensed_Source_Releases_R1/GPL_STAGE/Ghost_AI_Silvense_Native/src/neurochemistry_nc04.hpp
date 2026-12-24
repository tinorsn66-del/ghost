// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#pragma once
#include "neurochemistry_nc03.hpp"
#include <numeric>
namespace nc04 {
constexpr int INTERVAL=10;
constexpr float DT=nc::DT*INTERVAL, DIFF=0.08f, TARGET=0.012f, RATE=0.08f;
struct Control {
 nc::Field field;
 std::vector<float> ema, scratch;
 double released_glu=0, released_gaba=0;
 explicit Control(int n):field(n),ema(field.regions,TARGET),scratch(field.values.size()){}
 // Synthetic linear chain, reflecting ends, NOT an anatomical map.
 void update(const std::vector<float>& activity,bool diffuse,bool feedback) {
  if(activity.size()!=ema.size())throw std::invalid_argument("activity size");
  for(int r=0;r<field.regions;r++){
   if(!std::isfinite(activity[r])||activity[r]<0||activity[r]>1)throw std::invalid_argument("activity");
   ema[r]+=0.15f*(activity[r]-ema[r]);
   for(int k=0;k<nc::K;k++){
    int i=r*nc::K+k;
    float c=field.values[i];
    if(diffuse){float l=r?field.values[i-nc::K]:c, h=r+1<field.regions?field.values[i+nc::K]:c; c+=DIFF*(l-c)+DIFF*(h-c);}
    scratch[i]=nc::advance(c,k,DT);
   }
  }
  if(feedback)for(int r=0;r<field.regions;r++){
   float e=std::clamp((TARGET-ema[r])/TARGET,-1.f,1.f);
   int k=e>0?0:1; int i=r*nc::K+k;
   // Saturating production; no direct second gain controller or reward loop.
   float before=scratch[i];
   float add=RATE*DT*std::abs(e)*(1-before);
   scratch[i]=std::clamp(before+add,0.f,1.f);
   (k==0?released_glu:released_gaba)+=scratch[i]-before;
  }
  field.values.swap(scratch);
 }
 void local_pulse(int k,float amount=0.25f){
  if(k<0||k>=nc::K||!std::isfinite(amount)||amount<0)throw std::invalid_argument("pulse");
  field.values[k]=std::clamp(field.values[k]+amount,0.f,1.f);
 }
};
inline std::vector<float> regional_activity(const std::vector<float>& state){
 std::vector<float> a((state.size()+nc::REGION_SIZE-1)/nc::REGION_SIZE);
 for(size_t r=0;r<a.size();r++){
  size_t lo=r*nc::REGION_SIZE,hi=std::min(lo+nc::REGION_SIZE,state.size()); double sum=0;
  for(size_t i=lo;i<hi;i++){if(!std::isfinite(state[i]))throw std::invalid_argument("state");sum+=std::abs(state[i]);}
  a[r]=float(sum/(hi-lo));
 }
 return a;
}
}
