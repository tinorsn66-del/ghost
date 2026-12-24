// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#include <fstream>
#include <vector>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <stdexcept>
using namespace std;
int main(int argc,char**argv){
 if(argc!=3)return 2;
 ifstream a(argv[1],ios::binary), b(argv[2],ios::binary);
 string line;
 for(auto f:{&a,&b}){getline(*f,line);f->seekg(12000000,ios::cur);}
 long counts[2]={},tail=0;double sum=0;float peak=0;
 vector<_Float16>x(250000),y(250000);
 for(int k=0;k<12;k++){
  for(auto f:{&a,&b})f->seekg(200000000,ios::cur);
  for(int j=0;j<200;j++){
   if(!a.read((char*)x.data(),500000)||!b.read((char*)y.data(),500000))return 3;
   for(int i=0;i<250000;i++){
    if(x[i]==y[i] && (float)x[i]>=-.5f && (float)x[i]<=.5f)continue;
    float d=abs(float(x[i])-float(y[i]));
    if(!isfinite(d)||abs(float(x[i]))>.5f||abs(float(y[i]))>.5f)return 4;
    ++counts[(k>=4&&k<8)||k>=10];tail+=j>=16;sum+=d;peak=max(peak,d);
   }
  }
 }
 cout<<setprecision(12)<<"{\"left\":"<<counts[0]<<",\"right\":"<<counts[1]<<",\"changed\":"<<counts[0]+counts[1]<<",\"outside_first16\":"<<tail<<",\"max_abs_change\":"<<peak<<",\"mean_abs_change\":"<<sum/600000000<<"}\n";
}
