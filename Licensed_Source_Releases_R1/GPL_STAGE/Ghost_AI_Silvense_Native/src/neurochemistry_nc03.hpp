// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#pragma once
#include <array>
#include <vector>
#include <cmath>
#include <algorithm>
#include <stdexcept>
namespace nc {
constexpr int K=20, REGION_SIZE=1000;
constexpr float DT=0.1f, MAX_DELTA=0.005f;
struct Channel { const char* id; float base, half_life; };
inline constexpr std::array<Channel,K> channels={{
    {"GLU",0.35f,2.0f},
    {"GABA",0.40f,5.0f},
    {"ACh",0.200000f,10.000000f},
    {"GLY",0.300000f,5.000000f},
    {"ADO",0.150000f,180.000000f},
    {"DA",0.25f,30.0f},
    {"5HT",0.50f,600.0f},
    {"END",0.15f,120.0f},
    {"AEA",0.150000f,60.000000f},
    {"ENK",0.150000f,90.000000f},
    {"OXT",0.20f,1800.0f},
    {"AVP",0.150000f,1200.000000f},
    {"PRL",0.100000f,300.000000f},
    {"SP",0.100000f,30.000000f},
    {"DYN",0.100000f,120.000000f},
    {"NE",0.25f,15.0f},
    {"EPI",0.100000f,5.000000f},
    {"CORT",0.10f,300.0f},
    {"ORX",0.200000f,120.000000f},
    {"MEL",0.100000f,900.000000f}
}};
inline float advance(float c,int k,float dt,float release=0.0f) {
    if(k<0 || k>=K || !std::isfinite(c) || !std::isfinite(dt) || dt<0 || !std::isfinite(release)) throw std::invalid_argument("NC invalid input");
    const auto &a=channels[k];
    if(a.half_life<=0) return a.base; // Reserved, no dynamics until calibrated.
    return std::clamp(a.base+(c-a.base)*std::exp(-0.6931471805599453f*dt/a.half_life)+release,0.0f,1.0f);
}
struct Field {
    int regions;
    std::vector<float> values;
    explicit Field(int n):regions((n+REGION_SIZE-1)/REGION_SIZE),values(regions*K) {
        for(int r=0;r<regions;r++)for(int k=0;k<K;k++)values[r*K+k]=channels[k].base;
    }
    void step(float dt,int pulse=-1,bool local=false) {
        for(int r=0;r<regions;r++)for(int k=0;k<K;k++) {
            float release=(k==pulse && (!local || r==0))?0.25f:0.0f;
            values[r*K+k]=advance(values[r*K+k],k,dt,release);
        }
    }
};
// Deliberately small, baseline-centered modulation. Not a biological receptor model.
inline float gain_delta(float glu,float gaba,float rglu,float rgaba) {
    return std::clamp(0.02f*((glu-channels[0].base)*rglu-(gaba-channels[1].base)*rgaba),-MAX_DELTA,MAX_DELTA);
}
// NC03: small provisional gain-only coefficients, not biological effects.
inline constexpr std::array<int,20> enabled={0,1,5,6,7,10,15,17,2,3,4,8,9,11,12,13,14,16,18,19};
inline constexpr std::array<float,20> coeff={0.020000f,-0.020000f,0.008000f,-0.006000f,-0.006000f,0.004000f,0.012000f,-0.010000f,0.008000f,-0.012000f,-0.008000f,-0.006000f,-0.005000f,0.004000f,-0.006000f,0.008000f,-0.008000f,0.012000f,0.008000f,-0.008000f};
inline float gain_delta20(const float* c,const _Float16* r){
    float d=0;
    for(int j=0;j<20;j++){int k=enabled[j];d+=coeff[j]*(c[k]-channels[k].base)*float(r[k]);}
    return std::clamp(d,-MAX_DELTA,MAX_DELTA);
}
}
