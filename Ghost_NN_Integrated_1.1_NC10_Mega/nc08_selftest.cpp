#include "neurochemistry_nc08.hpp"
#include <cassert>
#include <iostream>
int main(){for(int v=0;v<20;v++){auto [p,n]=nc08::balance(5,2,2,1,nc08::norm_scale(v));assert(std::abs(5*p-2*n)<1e-5);assert(std::abs(std::sqrt((2*p*p+n*n)/3)-nc08::norm_scale(v))<1e-5);}
std::array<float,20> c;for(int k=0;k<20;k++)c[k]=nc::channels[k].base;auto old=c;nc08::coupling_all(c.data(),.01f);assert(c==old);nc08::production_all(c.data(),.008f,.5f,.5f,0);assert(c==old);nc08::production_all(c.data(),.008f,.5f,.5f,.001f);assert(c[0]>old[0]);for(int i=0;i<10000;i++){nc08::coupling_all(c.data(),.01f);nc08::production_all(c.data(),.008f,.5f,.5f,.001f);for(float x:c)assert(std::isfinite(x)&&x>=0&&x<=1);}std::cout<<"NC08 CPU SELFTEST PASS\n";}
