// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include "neurochemistry.hpp"
#include "nc10_readout.hpp"
#include "brain_regions.hpp"
#include <cassert>
#include <cmath>
#include <iostream>
int main(){nc::Field f(2000);assert(f.regions==2&&f.values.size()==40);
float old=f.values[0];f.step(.1f,0,true);assert(f.values[0]>old&&f.values[20]==old);
std::vector<float> p{1,2},q{1,2};assert(std::abs(nc10::cosine(p,q)-1.0)<1e-12);
std::cout<<"NATIVE_CPU_HEADERS_PASS two-region chemical field and readout\n";}
