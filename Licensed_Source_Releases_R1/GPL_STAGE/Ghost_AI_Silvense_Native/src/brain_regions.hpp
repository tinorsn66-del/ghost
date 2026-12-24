// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#pragma once
namespace brain {
constexpr int B=250000;
constexpr const char* names[]={"frontal","parietal","temporal","occipital","limbic"};
constexpr int sizes[]={500000,250000,375000,250000,125000};
constexpr int hemisphere(int id){int b=id/B;return ((b>=4&&b<8)||b>=10)?1:0;}
constexpr int local(int id){int b=id/B;return (b<4?id:b<8?id-4*B:b<10?id-4*B:id-6*B);}
constexpr int region(int id){int x=local(id);return x<500000?0:x<750000?1:x<1125000?2:x<1375000?3:4;}
}
