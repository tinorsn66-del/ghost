#include "nc10_readout.hpp"
#include <cassert>
#include <iostream>
int main(){std::vector<float> a={2,1},b={1,2},s={1,1};nc10::center(a,s);nc10::center(b,s);assert(nc10::cosine(a,a)==1&&nc10::cosine(a,b)==0);assert(nc10::cosine(a,{.01f,0})>.999999);assert(nc10::cosine(a,{0,0})==0);std::cout<<"NC10 READOUT SELFTEST PASS\n";}
