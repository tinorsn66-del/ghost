// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#pragma once
#include "neurochemistry_nc05.hpp"
#include <string>
namespace nc06 {
inline float initial_scale(const std::string& c){
 if(c=="chem4"||c=="dual4")return 4.f;
 if(c=="chem6"||c=="dual6")return 6.f;
 if(c=="chem8")return 8.f;
 return 1.f;
}
// Global multiplier, regional NC04 chemistry and NC05 AGC remain local.
// Both signs of error increase feedback authority; chemistry determines sign.
inline float next_scale(float current,const std::vector<float>& ema){
 if(ema.empty()||!std::isfinite(current)||current<1||current>8)throw std::invalid_argument("scale");
 double sum=0;for(float x:ema){if(!std::isfinite(x)||x<0||x>1)throw std::invalid_argument("EMA");sum+=x;}
 float err=std::max(0.f,std::abs(nc04::TARGET-float(sum/ema.size()))-nc05::DEAD);
 float goal=std::clamp(1.f+7.f*err/0.0045f,1.f,8.f);
 return std::clamp(current+std::clamp(0.15f*(goal-current),-0.25f,0.25f),1.f,8.f);
}
}
