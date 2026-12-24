// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#pragma once
#include "neurochemistry_nc06.hpp"
namespace nc07 {
// Synthetic, testable coupling hypotheses, NOT biological concentration or emotion models.
constexpr std::array<int,20> target={1,0,5,0,18,14,15,12,17,13,17,10,5,10,5,17,1,6,19,18};
constexpr std::array<int,20> sign={1,-1,1,-1,-1,1,-1,1,-1,1,-1,1,-1,1,-1,1,1,-1,-1,-1};
inline float interaction(float source,int k,float strength){return strength*sign[k]*(source-nc::channels[k].base);}
inline float production(int k,float activity,float novelty,float load,float strength){
 // Each channel receives a different deterministic combination of activity deficit,
 // excess, change and load. These are provisional synthetic control inputs.
 float low=std::clamp((nc04::TARGET-activity)/nc04::TARGET,0.f,1.f);
 float high=std::clamp((activity-nc04::TARGET)/nc04::TARGET,0.f,1.f);
 float v=0;
 switch(k){case 0:v=low;break;case 1:v=high;break;case 2:v=novelty;break;case 3:v=high;break;case 4:v=load;break;case 5:v=novelty;break;case 6:v=low;break;case 7:v=high;break;case 8:v=load;break;case 9:v=high;break;case 10:v=novelty;break;case 11:v=novelty*load;break;case 12:v=load;break;case 13:v=high*novelty;break;case 14:v=high;break;case 15:v=low+novelty;break;case 16:v=high+novelty;break;case 17:v=high+load;break;case 18:v=low;break;case 19:v=load*(1-novelty);break;}
 return strength*std::clamp(v,0.f,1.f);
}
inline float receptor(float current,float c,int k,float rate){
 // Slow desensitization toward bounded sensitivity; no claim of learning.
 float goal=std::clamp(1.f-2.f*(c-nc::channels[k].base),0.5f,1.5f);
 return std::clamp(current+rate*(goal-current),0.5f,1.5f);
}
inline float learn(float w,float pre,float post,float reward,float rate){return reward==0?w:std::clamp(w+rate*reward*pre*post,-.5f,.5f);}
}
