#include "nc09_readout.hpp"
#include <cassert>
#include <iostream>
int main(){auto a=nc09::response({99,5,6},{-99,6,8},1);auto b=nc09::response({0,5,6},{0,4,4},1);assert(a.size()==2&&a[0]==1&&a[1]==2);auto d=nc09::distances(a,a,b);assert(d.first==0&&d.second==20&&nc09::margin(d.first,d.second,0)>.99&&nc09::margin(d.first,d.second,1)<-.99);assert(nc09::margin(0,0,0)==0);std::cout<<"NC09 READOUT SELFTEST PASS\n";}
