// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Ray Mikael Puolakanaho
#define CL_TARGET_OPENCL_VERSION 120
#include <CL/cl.h>
#include <vector>
#include <iostream>
#include <cmath>
#include <algorithm>
#include <chrono>
#include <random>

#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <utility>
#include <sstream>
#include <iomanip>
#include <unistd.h>
#include <fcntl.h>
#include <cerrno>
#include <poll.h>
#include "continuity.hpp"
#include "neurochemistry_nc08.hpp"
#include "nc09_readout.hpp"
#include "nc10_readout.hpp"
#include "brain_regions.hpp"

#ifndef GHOST_N
#define GHOST_N 3000000
#endif
constexpr int N = GHOST_N;
constexpr int E = 200;
constexpr int INPUT_WIDTH=8192;
static_assert(N>2*INPUT_WIDTH,"input groups require enough neurons");
constexpr int TOTAL = N * E;

void check(cl_int err) {
    if (err != CL_SUCCESS) {
        std::cerr << "OpenCL error: " << err << "\n";
        std::exit(1);
    }
}


const char* source = R"CLC(

#pragma OPENCL EXTENSION cl_khr_fp16 : enable
#pragma OPENCL FP_CONTRACT OFF

__kernel void activate(
    __global const float* state,
    __global float* next,
    __global const uint* links,
    __global const half* weights,
    int block, int edges, int offset,
    float stimulus, float feedback_gain,
    __global float* gains, __global float* hist,
    __global float* flow_hist, int mode, int input_group,
    __global const float* concentrations, __global const half* receptors, int nc_on,
    __global const float* agc_offset, float chem_scale, int bounded, int ei, float distractor)
{
    int i = get_global_id(0);
    if(i >= block) return;

    int neuron = offset+i;
    float sum = 0.0f;

    for(int e=0; e<edges; e++) {
        int p=e*block+i;
        float pre=state[links[p]];
        if(ei) pre=fmax(pre,0.0f);
        sum=fma(pre,convert_float(weights[p]),sum);
    }

    float g=mode>=2?gains[neuron]:feedback_gain;
    g+=agc_offset[neuron/1000];
    if(nc_on){
        int region=neuron/1000;
        int c=region*20;
        int r=neuron*20;
        float d=0.0f;
        d+=0.02f*(concentrations[c]-0.35f)*convert_float(receptors[r]);
        d-=0.02f*(concentrations[c+1]-0.40f)*convert_float(receptors[r+1]);
        d+=0.008f*(concentrations[c+5]-0.25f)*convert_float(receptors[r+5]);
        d-=0.006f*(concentrations[c+6]-0.50f)*convert_float(receptors[r+6]);
        d-=0.006f*(concentrations[c+7]-0.15f)*convert_float(receptors[r+7]);
        d+=0.004f*(concentrations[c+10]-0.20f)*convert_float(receptors[r+10]);
        d+=0.012f*(concentrations[c+15]-0.25f)*convert_float(receptors[r+15]);
        d-=0.010f*(concentrations[c+17]-0.10f)*convert_float(receptors[r+17]);
        d+=0.008000f*(concentrations[c+2]-0.200000f)*convert_float(receptors[r+2]);
        d-=0.012000f*(concentrations[c+3]-0.300000f)*convert_float(receptors[r+3]);
        d-=0.008000f*(concentrations[c+4]-0.150000f)*convert_float(receptors[r+4]);
        d-=0.006000f*(concentrations[c+8]-0.150000f)*convert_float(receptors[r+8]);
        d-=0.005000f*(concentrations[c+9]-0.150000f)*convert_float(receptors[r+9]);
        d+=0.004000f*(concentrations[c+11]-0.150000f)*convert_float(receptors[r+11]);
        d-=0.006000f*(concentrations[c+12]-0.100000f)*convert_float(receptors[r+12]);
        d+=0.008000f*(concentrations[c+13]-0.100000f)*convert_float(receptors[r+13]);
        d-=0.008000f*(concentrations[c+14]-0.100000f)*convert_float(receptors[r+14]);
        d+=0.012000f*(concentrations[c+16]-0.100000f)*convert_float(receptors[r+16]);
        d+=0.008000f*(concentrations[c+18]-0.200000f)*convert_float(receptors[r+18]);
        d-=0.008000f*(concentrations[c+19]-0.100000f)*convert_float(receptors[r+19]);
        float dg=clamp(d*chem_scale,-0.005f*chem_scale,0.005f*chem_scale);
        g+=dg;
    }
    if(bounded) g=clamp(g,feedback_gain-0.020f,feedback_gain+0.008f);
    float recurrent=sum*0.015f*g;
    float z=state[neuron]*0.85f+recurrent+
        (neuron>=input_group*8192 && neuron<(input_group+1)*8192?stimulus:0.0f) +
        (neuron>=(1-input_group)*8192 && neuron<(2-input_group)*8192?distractor:0.0f);
    float x=mode==0?clamp(z,-1.0f,1.0f):tanh(z);
    next[neuron]=x;
    if(mode>=2){
        float h=hist[neuron]+0.01f*(fabs(x)-hist[neuron]);
        float f=flow_hist[neuron]+0.01f*(recurrent*recurrent-flow_hist[neuron]);
        hist[neuron]=h; flow_hist[neuron]=f;
        // Bounded local controller. Mode 3 is a flow-inspired heuristic,
        // not an exact reproduction of published flow control.
        float error=clamp((0.03f-h)/0.03f,-1.0f,1.0f);
        if(mode==3){
            float target=0.0225f*h*h;
            error=0.5f*error+0.5f*clamp((target-f)/(target+f+1e-8f),-1.0f,1.0f);
        }
        gains[neuron]=clamp(gains[neuron]+0.0002f*error,feedback_gain-0.15f,feedback_gain+0.15f);
    }
}

uint mixbits(uint x) {
    x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15;
    x *= 0x846ca68bu; return x ^ (x >> 16);
}
half stochastic(float v, uint key) {
    half lo=convert_half_rtn(v), hi=convert_half_rtp(v);
    float a=convert_float(lo), b=convert_float(hi);
    if(a==b) return lo;
    float r=convert_float(mixbits(key)>>8)*0x1.0p-24f;
    return r<(v-a)/(b-a)?hi:lo;
}
__kernel void learn(__global const float* old, __global const float* next,
    __global const uint* links, __global half* weights, __global half* traces,
    int block, int edges, int offset, float reward, uint tick){
    int p=get_global_id(0); if(p>=block*edges) return;
    int post=offset+p%block; uint pre=links[p];
    float a=fmax(old[pre],0.0f), b=fmax(next[post],0.0f);
    float e=clamp(0.98f*convert_float(traces[p])+0.02f*a*b,0.0f,1.0f);
    half eh=convert_half_rte(e); traces[p]=eh;
    // Synthetic signed reward; no reward means no weight write.
    if(reward==0.0f) return;
    float w=convert_float(weights[p]);
    float v=w+0.002f*reward*convert_float(eh);
    v=pre%5==0?clamp(v,-1.0f,0.0f):clamp(v,0.0f,1.0f);
    weights[p]=stochastic(v,(uint)p+(uint)offset*(uint)edges ^ (tick*0x9e3779b9u));
}
__kernel void learn07(__global const float* old, __global const float* next,
    __global const uint* links, __global half* weights, int block, int offset,
    float reward, float rate, uint tick, int first){
    int i=get_global_id(0);
    if(i>=block || reward==0.0f)return;
    const float post=next[offset+i];
    for(int e=first;e<first+4 && e<200;e++){
        int p=e*block+i;
        float w=convert_float(weights[p]);
        float v=clamp(w+rate*reward*old[links[p]]*post,-0.5f,0.5f);
        weights[p]=stochastic(v,((uint)p+(uint)offset*200u) ^ (tick*0x9e3779b9u));
    }
}
)CLC";


int run_main(int argc, char** argv) {
    if(argc!=10){std::cerr<<"USAGE: ghost_nn_nc09 soft 2.45 CYCLES free|probe chem8 EXP VARIANT STRENGTH SEED\n";return 2;}
    std::string name=argv[1], scenario=argv[4];
    std::vector<std::string> modes={"clamp","soft","homeo","flow","ei","learn"};
    auto found=std::find(modes.begin(),modes.end(),name);
    if(found==modes.end() || (scenario!="free" && scenario!="probe")) return 2;
    int mode=int(found-modes.begin());
    std::string chem=argv[5];
    std::string exp=argv[6]; int variant=std::stoi(argv[7]), seed=std::stoi(argv[9]); float strength=std::stof(argv[8]);
    if(seed<0||seed>100000||variant<0||variant>19||!std::isfinite(strength)||strength<0||strength>1) return 2;
    if(exp!="base"&&exp!="interaction"&&exp!="production"&&exp!="ei"&&exp!="receptor"&&exp!="plastic"&&exp!="probe"&&exp!="state"&&exp!="allprod"&&exp!="allcouple"&&exp!="receptor08"&&exp!="integrated")return 2;
    if((exp!="base" && exp!="plastic") || scenario!="free" || variant!=0 || (exp=="base" ? strength!=0 : !(strength>0 && strength<=0.0001f))) return 2;
    bool ei_graph=exp=="ei"; int ei=ei_graph&&nc08::rectified(variant); bool plastic=exp=="plastic";
    std::cout<<"NC08 EXP: "<<exp<<" VARIANT: "<<variant<<" STRENGTH: "<<strength<<" SEED: "<<seed<<"\n";
    if(chem!="chem8")return 2;
    if(mode!=1) return 2; // isolate chemical effects; homeostasis separate in NC01 run.sh.
    if(chem!="off"&&chem!="neutral"&&chem!="chem4"&&chem!="chem6"&&chem!="chem8"&&chem!="dual4"&&chem!="dual6"&&chem!="adaptive")return 2;
    int nc_on=chem!="off";
    bool dynamic_scale=chem=="adaptive";
    bool adaptive=chem=="dual4"||chem=="dual6"||dynamic_scale;
    int bounded=chem!="off"&&chem!="neutral";
    float chem_scale=nc06::initial_scale(chem);
    nc04::Control control(N);
    auto& field=control.field;
    nc05::AGC agc(field.regions);
    bool diffuse=bounded;
    bool feedback=diffuse;
    bool new_control=diffuse||feedback||adaptive;
    bool local_pulse=chem.size()>6 && chem.substr(chem.size()-6)=="-local";
    std::string base=local_pulse?chem.substr(0,chem.size()-6):chem;
    const std::array<std::string,20> names={"glu","gaba","da","5ht","end","oxt","ne","cort","ach","gly","ado","aea","enk","avp","prl","sp","dyn","epi","orx","mel"};
    int channel=-1;
    for(int j=0;j<20;j++)if(base==names[j])channel=nc::enabled[j];
    bool combined=base=="mix"||chem=="diff";
    if(chem=="diff")local_pulse=true;
    bool has_pulse=channel>=0||combined;
    if(!has_pulse && !new_control && (local_pulse||(base!="off"&&base!="neutral")))return 2;
    std::cout<<"NC SCENARIO: "<<chem<<" REGIONS: "<<field.regions<<" SIM_DT: "<<nc::DT<<"\n";
    float feedback_gain=0; int cycles=0;
    try { size_t n=0; feedback_gain=std::stof(argv[2],&n);
      if(n!=std::strlen(argv[2])) return 2;
      cycles=std::stoi(argv[3],&n); if(n!=std::strlen(argv[3])) return 2;
    } catch(...) {return 2;}
    if(!std::isfinite(feedback_gain)||feedback_gain<0.2f||feedback_gain>4||cycles<100||cycles>100000||cycles%300) return 2;
    if(bounded && std::abs(feedback_gain-2.45f)>1e-6f){std::cerr<<"NC06 experimental controllers calibrated only at gain 2.45\n";return 2;}
    std::cout<<"NC06 CONFIG: SCALE "<<chem_scale<<" AGC "<<adaptive<<" BOUNDED "<<bounded<<"\n";
    std::cout<<"MODE: "<<name<<" GAIN: "<<feedback_gain<<" CYCLES: "<<cycles<<" SCENARIO: "<<scenario<<"\n";
    std::cout<<"WORKGROUP: 256\nPLASTICITY: "<<(plastic?"REWARD GATED 200/200 EDGES":"OFF")<<"\n";
    cl_int err;
    cl_uint np = 0;
    check(clGetPlatformIDs(0, nullptr, &np));
    if(!np) return 1;

    std::vector<cl_platform_id> platforms(np);
    check(clGetPlatformIDs(np, platforms.data(), nullptr));

    cl_device_id dev = nullptr;

    for(auto p : platforms) {
        cl_uint nd = 0;
        if(clGetDeviceIDs(p, CL_DEVICE_TYPE_ALL,
                          0, nullptr, &nd) != CL_SUCCESS)
            continue;

        std::vector<cl_device_id> ds(nd);
        check(clGetDeviceIDs(p, CL_DEVICE_TYPE_ALL,
                             nd, ds.data(), nullptr));

        for(auto d : ds) {
            char name[256] = {};
            check(clGetDeviceInfo(d, CL_DEVICE_NAME,
                                   sizeof(name), name, nullptr));

            std::string s(name);
            if(s.find("GFX1013")!=std::string::npos || s.find("Cyan Skillfish")!=std::string::npos || s.find("BC-250") != std::string::npos ||
               s.find("gfx1013") != std::string::npos) {
                dev = d;
                std::cout << "DEVICE: " << name << "\n";
                break;
            }
        }

        if(dev) break;
    }

    if(!dev) {
        std::cerr << "BC250 NOT FOUND\n";
        return 1;
    }

    cl_context ctx = clCreateContext(
        nullptr, 1, &dev, nullptr, nullptr, &err);
    check(err);

    cl_command_queue q = clCreateCommandQueue(
        ctx, dev, 0, &err);
    check(err);

    cl_program prog = clCreateProgramWithSource(
        ctx, 1, &source, nullptr, &err);
    check(err);

    err = clBuildProgram(prog, 1, &dev, "", nullptr, nullptr);

    if(err != CL_SUCCESS) {
        size_t len = 0;
        clGetProgramBuildInfo(prog, dev,
            CL_PROGRAM_BUILD_LOG, 0, nullptr, &len);
        std::vector<char> log(len);
        clGetProgramBuildInfo(prog, dev,
            CL_PROGRAM_BUILD_LOG, len, log.data(), nullptr);
        std::cerr << log.data() << "\n";
        check(err);
    }

    cl_kernel act = clCreateKernel(prog, "activate", &err);
    check(err);



    cl_kernel learn=clCreateKernel(prog,"learn",&err); check(err);
    cl_kernel learn07=clCreateKernel(prog,"learn07",&err); check(err);
    constexpr int B=250000;
    static_assert(N==3000000,"expanded core requires 12 blocks");
    constexpr int K=N/B;
    constexpr int M=B*E;
    constexpr int S=16;

    cl_ulong maxalloc=0, globalmem=0;

    check(clGetDeviceInfo(dev,
        CL_DEVICE_MAX_MEM_ALLOC_SIZE,
        sizeof(maxalloc),&maxalloc,nullptr));

    check(clGetDeviceInfo(dev,
        CL_DEVICE_GLOBAL_MEM_SIZE,
        sizeof(globalmem),&globalmem,nullptr));

    std::cout << "MAX ALLOCATION MiB: "
              << maxalloc/1048576.0 << "\n";

    std::cout << "GLOBAL MEMORY MiB: "
              << globalmem/1048576.0 << "\n";

    if(maxalloc < size_t(M)*4 ||
       globalmem < size_t(N)*1220+size_t(N)*nc::K*2+field.values.size()*4+agc.offset.size()*4 || maxalloc < size_t(N)*nc::K*2)
        return 2;

    std::mt19937 rng(seed);

    std::vector<float> state(N), next(N);

    for(auto &x:state)
        x=float(int(rng()%201)-100)*0.001f;

    auto buffer=[&](size_t bytes,void* data){
        cl_mem m=clCreateBuffer(ctx,
            CL_MEM_READ_WRITE |
            (data?CL_MEM_COPY_HOST_PTR:0),
            bytes,data,&err);
        check(err);
        return m;
    };

    cl_mem a=buffer(N*4,state.data());
    cl_mem b=buffer(N*4,nullptr);

    std::vector<cl_mem> links(K),weights(K),traces(K,nullptr);
    std::vector<float> gains_host(N,feedback_gain),hist_host(N,0.03f),flow_host(N,0.0f);
    cl_mem gains=buffer(N*4,gains_host.data());
    cl_mem hist=buffer(N*4,hist_host.data());
    cl_mem flow=buffer(N*4,flow_host.data());
    // Independent deterministic receptor initialization, does not alter graph RNG.
    std::vector<_Float16> receptor_host(size_t(N)*nc::K,static_cast<_Float16>(0));
    for(int i=0;i<N;i++){
        receptor_host[size_t(i)*nc::K]=static_cast<_Float16>(0.75f+0.5f*float(i%101)/100.0f);
        receptor_host[size_t(i)*nc::K+1]=static_cast<_Float16>(0.75f+0.5f*float((i*37)%101)/100.0f);
        for(int k:nc::enabled)if(k>1)receptor_host[size_t(i)*nc::K+k]=static_cast<_Float16>(0.75f+0.5f*float((i*(37+k*2)+k*17)%101)/100.0f);
    }
    cl_mem concentrations=buffer(field.values.size()*4,field.values.data());
    cl_mem receptors=buffer(receptor_host.size()*2,receptor_host.data());
    cl_mem offsets=buffer(agc.offset.size()*4,agc.offset.data());
    cl_uint tick=0;
    std::vector<float> sample_trace(K*S*E,0.0f), predicted_weights(K*S*E);
    std::vector<float> expected_trace(K*S*E,0.0f);

    std::vector<cl_uint> sample_links(K*S*E);
    std::vector<float> sample_weights(K*S*E);
    std::vector<float> initial_samples(K*S*E);

    std::cout << "NEURONS: " << N << "\n";
    std::cout << "SYNAPSES: " << TOTAL << "\n";
    std::cout << "BLOCKS: " << K << "\n";

    {
        std::vector<cl_uint> l(M);
        std::vector<_Float16> w(M);

        for(int k=0;k<K;k++){

            for(int e=0;e<E;e++){
                for(int i=0;i<B;i++){
                    int p=e*B+i;

                    l[p]=rng()%N;
                    float raw=float(int(rng()%1001)-500)*0.001f;
                    if(ei_graph) raw=std::abs(raw)*(int(l[p]%100)<nc08::inhibitory_pct(variant)?-1.f:1.f);
                    w[p]=static_cast<_Float16>(raw);

                    if(i<S){
                        int q=(k*E+e)*S+i;
                        sample_links[q]=l[p];
                        sample_weights[q]=w[p];
                        initial_samples[q]=w[p];
                    }
                }
            }

            if(ei_graph){
                double max_balance=0,max_norm_error=0; int degenerate=0;
                for(int i=0;i<B;i++){
                    double pos=0,neg=0,p2=0,n2=0;
                    for(int e=0;e<E;e++){float v=float(w[e*B+i]);if(v>0){pos+=v;p2+=v*v;}else{neg-=v;n2+=v*v;}}
                    if(pos==0||neg==0){++degenerate;continue;}
                    auto scales=nc08::balance(pos,neg,p2,n2,nc08::norm_scale(variant));
                    double afterp=0,aftern=0,after2=0;
                    for(int e=0;e<E;e++){int p=e*B+i;float v=float(w[p]);w[p]=static_cast<_Float16>(v*(v>=0?scales.first:scales.second));v=float(w[p]);afterp+=std::max(v,0.f);aftern+=std::max(-v,0.f);after2+=v*v;}
                    max_balance=std::max(max_balance,std::abs(afterp-aftern)/(afterp+aftern));
                    max_norm_error=std::max(max_norm_error,std::abs(std::sqrt(after2/(p2+n2))-nc08::norm_scale(variant)));
                }
                std::cout<<"NC08 EI BLOCK: "<<k<<" DEGENERATE: "<<degenerate<<" BALANCE_ERROR: "<<max_balance<<" NORM_ERROR: "<<max_norm_error<<"\n";
                if(degenerate||max_balance>.002||max_norm_error>.002){std::cerr<<"NC08 EI NORMALIZATION GUARD\n";return 7;}
                for(int e=0;e<E;e++)for(int i=0;i<S;i++){int j=(k*E+e)*S+i;sample_weights[j]=initial_samples[j]=float(w[e*B+i]);}
            }
            links[k]=buffer(size_t(M)*4,l.data());
            weights[k]=buffer(size_t(M)*2,w.data());
            if(mode==5){std::fill(w.begin(),w.end(),static_cast<_Float16>(0));traces[k]=buffer(size_t(M)*2,w.data());}

            std::cout << "BLOCK READY: "
                      << k+1 << "/" << K << "\n";
        }
    }


    auto step=[&](float stimulus,int group=0,float reward=0.0f,float distractor=0.0f){

        int block=B,edges=E;
        size_t local=256;

        for(int k=0;k<K;k++){

            int offset=k*B;

            check(clSetKernelArg(act,0,sizeof(a),&a));
            check(clSetKernelArg(act,1,sizeof(b),&b));
            check(clSetKernelArg(act,2,sizeof(cl_mem),&links[k]));
            check(clSetKernelArg(act,3,sizeof(cl_mem),&weights[k]));
            check(clSetKernelArg(act,4,sizeof(int),&block));
            check(clSetKernelArg(act,5,sizeof(int),&edges));
            check(clSetKernelArg(act,6,sizeof(int),&offset));
            check(clSetKernelArg(act,7,sizeof(float),&stimulus));
            check(clSetKernelArg(act,8,sizeof(float),&feedback_gain));
            check(clSetKernelArg(act,9,sizeof(cl_mem),&gains));
            check(clSetKernelArg(act,10,sizeof(cl_mem),&hist));
            check(clSetKernelArg(act,11,sizeof(cl_mem),&flow));
            check(clSetKernelArg(act,12,sizeof(int),&mode));
            check(clSetKernelArg(act,13,sizeof(int),&group));
            check(clSetKernelArg(act,14,sizeof(cl_mem),&concentrations));
            check(clSetKernelArg(act,15,sizeof(cl_mem),&receptors));
            check(clSetKernelArg(act,16,sizeof(int),&nc_on));
            check(clSetKernelArg(act,17,sizeof(cl_mem),&offsets));
            check(clSetKernelArg(act,18,sizeof(float),&chem_scale));
            check(clSetKernelArg(act,19,sizeof(int),&bounded));
            check(clSetKernelArg(act,20,sizeof(int),&ei));
            check(clSetKernelArg(act,21,sizeof(float),&distractor));

            size_t g=((B+local-1)/local)*local;

            check(clEnqueueNDRangeKernel(q,act,1,
                nullptr,&g,&local,0,nullptr,nullptr));
        }

        if(mode==5){
            for(int k=0;k<K;k++){
                int offset=k*B;
                check(clSetKernelArg(learn,0,sizeof(a),&a));
                check(clSetKernelArg(learn,1,sizeof(b),&b));
                check(clSetKernelArg(learn,2,sizeof(cl_mem),&links[k]));
                check(clSetKernelArg(learn,3,sizeof(cl_mem),&weights[k]));
                check(clSetKernelArg(learn,4,sizeof(cl_mem),&traces[k]));
                check(clSetKernelArg(learn,5,sizeof(int),&block));
                check(clSetKernelArg(learn,6,sizeof(int),&edges));
                check(clSetKernelArg(learn,7,sizeof(int),&offset));
                check(clSetKernelArg(learn,8,sizeof(float),&reward));
                check(clSetKernelArg(learn,9,sizeof(tick),&tick));
                size_t g=((size_t(M)+local-1)/local)*local;
                check(clEnqueueNDRangeKernel(q,learn,1,nullptr,&g,&local,0,nullptr,nullptr));
            }
        }
        if(plastic && reward!=0 && strength>0){
            static int updates=0;
            ++updates;
            check(clFinish(q));
            if(updates==1 || updates%32==0)std::cout<<"UPDATE_BEGIN "<<updates<<"/512"<<std::endl;
            for(int k=0;k<K;k++){
                int offset=k*B,block=B;size_t g=((size_t(B)+127)/128)*128,local=128;
                check(clSetKernelArg(learn07,0,sizeof(a),&a));check(clSetKernelArg(learn07,1,sizeof(b),&b));
                check(clSetKernelArg(learn07,2,sizeof(cl_mem),&links[k]));check(clSetKernelArg(learn07,3,sizeof(cl_mem),&weights[k]));
                check(clSetKernelArg(learn07,4,sizeof(int),&block));check(clSetKernelArg(learn07,5,sizeof(int),&offset));
                check(clSetKernelArg(learn07,6,sizeof(float),&reward));check(clSetKernelArg(learn07,7,sizeof(float),&strength));check(clSetKernelArg(learn07,8,sizeof(tick),&tick));
                for(int first=0;first<E;first+=4){
                    if(updates==1 && (k==0 || first==0))
                        std::cout<<"BATCH_BEGIN block="<<k+1<<" edges="<<first+1<<"-"<<first+4<<std::endl;
                    check(clSetKernelArg(learn07,9,sizeof(int),&first));
                    check(clEnqueueNDRangeKernel(q,learn07,1,nullptr,&g,&local,0,nullptr,nullptr));
                    check(clFinish(q));
                }
                if(updates==1)std::cout<<"BLOCK_UPDATED "<<k+1<<"/12"<<std::endl;
                usleep(250);

            }
        }
        std::swap(a,b); ++tick;
    };

    auto read_state=[&](std::vector<float>& v){
        check(clEnqueueReadBuffer(q,a,CL_TRUE,
            0,size_t(N)*4,v.data(),0,nullptr,nullptr));

        for(float x:v)
            if(!std::isfinite(x)) std::exit(3);
    };

    auto read_samples=[&](std::vector<float>& out,const std::vector<cl_mem>& source_buffers){
        std::vector<_Float16> tmp(K*S*E);

        for(int k=0;k<K;k++){

            size_t origin[3]={0,0,0};
            size_t region[3]={S*2,E,1};

            check(clEnqueueReadBufferRect(
                q,source_buffers[k],CL_TRUE,
                origin,origin,region,
                size_t(B)*2,0,
                S*2,0,
                tmp.data()+k*S*E,
                0,nullptr,nullptr));
        }

        for(size_t p=0;p<tmp.size();p++)
            out[p]=float(tmp[p]);
    };

    float state_error=0, weight_error=0, trace_error=0, gain_error=0;
    std::vector<float> observed(K*S*E),predicted(K*S),g_expected(K*S),h_expected(K*S),f_expected(K*S);
    auto refresh_control=[&](){
      for(auto pair: {std::make_pair(gains,&gains_host),std::make_pair(hist,&hist_host),std::make_pair(flow,&flow_host)}){
        check(clEnqueueReadBuffer(q,pair.first,CL_TRUE,0,N*4,pair.second->data(),0,nullptr,nullptr));
        for(float x:*pair.second) if(!std::isfinite(x)) std::exit(3);
      }
    };
    // CPU checks on 128 neurons / 25,600 synapses; no reward in free scenario.
    for(int t=0;t<8;t++){
        float reward=mode==5&&scenario=="probe"?(t==3?1.0f:t==6?-1.0f:0.0f):0.0f;
        for(int k=0;k<K;k++) for(int i=0;i<S;i++){
            int neuron=k*B+i, idx=k*S+i; float sum=0;
            for(int e=0;e<E;e++){
                int p=(k*E+e)*S+i;float pre=state[sample_links[p]];
                if(ei)pre=std::max(pre,0.0f);
                sum=std::fma(pre,sample_weights[p],sum);
            }
            float g=mode>=2?gains_host[neuron]:feedback_gain;
            float recur=sum*0.015f*g;
            float z=state[neuron]*0.85f+recur+0.0f;
            float x=mode==0?std::clamp(z,-1.0f,1.0f):std::tanh(z);
            predicted[idx]=x;
            if(mode>=2){
                float h=hist_host[neuron]+0.01f*(std::abs(x)-hist_host[neuron]);
                float f=flow_host[neuron]+0.01f*(recur*recur-flow_host[neuron]);
                float er=std::clamp((0.03f-h)/0.03f,-1.0f,1.0f);
                if(mode==3){float target=0.0225f*h*h;er=0.5f*er+0.5f*std::clamp((target-f)/(target+f+1e-8f),-1.0f,1.0f);}
                g_expected[idx]=std::clamp(g+0.0002f*er,feedback_gain-0.15f,feedback_gain+0.15f);
                h_expected[idx]=h;f_expected[idx]=f;
            }
        }
        step(0.0f,0,reward); read_state(next); read_samples(observed,weights);
        if(mode>=2)refresh_control();
        for(int k=0;k<K;k++)for(int i=0;i<S;i++){
            int n=k*B+i,idx=k*S+i;
            state_error=std::max(state_error,std::abs(next[n]-predicted[idx]));
            if(mode>=2){gain_error=std::max({gain_error,std::abs(gains_host[n]-g_expected[idx]),std::abs(hist_host[n]-h_expected[idx]),std::abs(flow_host[n]-f_expected[idx])});}
        }
        if(mode==5){
            for(int k=0;k<K;k++)for(int e=0;e<E;e++)for(int i=0;i<S;i++){
                int p=(k*E+e)*S+i;float pre=std::max(state[sample_links[p]],0.0f),post=std::max(next[k*B+i],0.0f);
                expected_trace[p]=float(static_cast<_Float16>(std::clamp(0.98f*sample_trace[p]+0.02f*pre*post,0.0f,1.0f)));
                float v=sample_weights[p]+0.002f*reward*expected_trace[p];
                predicted_weights[p]=sample_links[p]%5==0?std::clamp(v,-1.0f,0.0f):std::clamp(v,0.0f,1.0f);
            }
            read_samples(sample_trace,traces);
        }
        for(size_t p=0;p<observed.size();p++){
            if(!std::isfinite(observed[p]))return 3;
            if(mode==5){
                if(!std::isfinite(sample_trace[p]))return 3;
                trace_error=std::max(trace_error,std::abs(sample_trace[p]-expected_trace[p]));
                if(reward==0.0f && observed[p]!=sample_weights[p])return 5;
                weight_error=std::max(weight_error,std::abs(observed[p]-predicted_weights[p]));
                if(sample_links[p]%5==0?observed[p]>0:observed[p]<0)return 5;
            }else if(observed[p]!=sample_weights[p])return 5;
        }
        sample_weights=observed;state.swap(next);
        std::cout<<"REFERENCE STEP: "<<t+1<<"/8\n";
    }
    std::cout<<"STATE MAX ERROR: "<<state_error<<" CONTROL ERROR: "<<gain_error<<" WEIGHT ERROR: "<<weight_error<<" TRACE ERROR: "<<trace_error<<"\n";
    // FP16 stochastic rounding can differ from the unrounded CPU expectation by one ULP.
    if(state_error>1e-4f||gain_error>1e-4f||weight_error>0.0005f||trace_error>0.0001f)return 4;
    std::cout<<"SAMPLED REFERENCE: PASS\n";
    // Continuous worker; plasticity remains opt-in and reward-gated.
    std::cout << std::setprecision(9) << "LIVE_READY" << std::endl;
    int flags=fcntl(STDIN_FILENO,F_GETFL,0);
    if(flags<0 || fcntl(STDIN_FILENO,F_SETFL,flags|O_NONBLOCK)<0) return 7;
    std::string input; bool stopping=false; uint64_t cycle=0, seq=0;
    int left=0, group=0; float amplitude=0, live_reward=0; bool healthy=true;
    const char* checkpoint_path=std::getenv("GHOST_CHECKPOINT");
    const bool initialize=std::getenv("GHOST_INITIALIZE") && std::string(std::getenv("GHOST_INITIALIZE"))=="1";
    std::vector<continuity::Part> parts;
    auto hostpart=[&](void* ptr,size_t n){parts.push_back({nullptr,ptr,n});};
    auto gpupart=[&](cl_mem ptr,size_t n){parts.push_back({ptr,nullptr,n});};
    // a is the current state; rebuild this entry whenever the ping-pong buffers swap.
    gpupart(a,N*4ull);
    for(int k=0;k<K;k++){gpupart(links[k],size_t(M)*4);gpupart(weights[k],size_t(M)*2);}
    gpupart(gains,N*4ull);gpupart(hist,N*4ull);gpupart(flow,N*4ull);
    gpupart(receptors,receptor_host.size()*2);gpupart(offsets,agc.offset.size()*4);
    hostpart(field.values.data(),field.values.size()*4);hostpart(control.ema.data(),control.ema.size()*4);
    hostpart(&control.released_glu,sizeof(double));hostpart(&control.released_gaba,sizeof(double));
    hostpart(&tick,sizeof(tick));hostpart(&cycle,sizeof(cycle));hostpart(&group,sizeof(group));
    const char* binding=std::getenv("GHOST_BINDING");
    if(!binding || std::strlen(binding)!=64 || std::string(binding).find_first_not_of("0123456789abcdef")!=std::string::npos){std::cerr<<"GHOST_BINDING required\n";return 8;}
    const std::string tag="GHOST11-v1:"+std::string(binding)+":"+std::to_string(N)+":"+std::to_string(E)+":"+std::to_string(seed)+":"+exp+":"+std::to_string(strength);
    if(!checkpoint_path){std::cerr<<"GHOST_CHECKPOINT required\n";return 8;}
    if(continuity::exists(checkpoint_path)){
        if(initialize){std::cerr<<"Refusing initialize over existing checkpoint\n";return 8;}
        // Both arms start from the exact same base checkpoint, validated by its original tag.
        std::string base_tag="GHOST11-v1:"+std::string(binding)+":3000000:200:250:base:0.000000";
        continuity::load(checkpoint_path,base_tag,q,parts);
        if(group<0||group>=N/INPUT_WIDTH)throw std::runtime_error("invalid restored group");
        check(clEnqueueWriteBuffer(q,concentrations,CL_TRUE,0,field.values.size()*4,field.values.data(),0,nullptr,nullptr));
        std::cout<<"CHECKPOINT_RESTORED cycle="<<cycle<<std::endl;
    }else if(!initialize){std::cerr<<"No checkpoint; explicit initialization required\n";return 8;}
    else throw std::runtime_error("Existing checkpoint required");
    const char* dest=std::getenv("MEGA_OUTPUT");
    if(!dest || continuity::exists(dest)) throw std::runtime_error("Fresh output path required");
    auto refresh=[&](){parts[0].gpu=a;parts[parts.size()-7].host=field.values.data();};
    auto pulse=[&](int g,float amp,int count,float r){
        group=g;
        for(int i=0;i<count;i++){
            if(cycle && cycle%nc04::INTERVAL==0){
                read_state(next);control.update(nc04::regional_activity(next),true,true);
                check(clEnqueueWriteBuffer(q,concentrations,CL_TRUE,0,field.values.size()*4,field.values.data(),0,nullptr,nullptr));
            }
            step(amp,g,r,0.f);++cycle;
        }
        check(clFinish(q));
    };
    auto status=[&](int n){
        read_state(next);double sum=0;int sat=0;
        for(float x:next){
            if(!std::isfinite(x))throw std::runtime_error("Nonfinite activity");
            sum+=std::abs(x);sat+=std::abs(x)>=.999f;
        }
        std::cout<<"STATUS "<<n<<" cycle="<<cycle<<" mean_abs="<<sum/N<<" saturated="<<sat<<std::endl;
        if(sat)throw std::runtime_error("Saturation guard");
    };
    status(0);
    // Groups 0,1 are left. Groups 128,129 are right, disjoint from the cues.
    auto mean_group=[&](int g){double v=0;for(int i=g*INPUT_WIDTH;i<(g+1)*INPUT_WIDTH;i++)v+=next[i];return v/INPUT_WIDTH;};
    auto probe=[&](const char* phase){
        for(int j=0;j<16;j++){
            int cue=(j^(j>>1))&1;
            pulse(0,0,24,0);read_state(next);
            double pre=mean_group(128+cue)-mean_group(129-cue);
            pulse(cue,.0175f,6,0);pulse(0,0,2,0);read_state(next);
            double score=mean_group(128+cue)-mean_group(129-cue)-pre;
            if(!std::isfinite(score))throw std::runtime_error("invalid response");
            std::cout<<"PROBE "<<phase<<" "<<j<<" "<<cue<<" "<<std::setprecision(14)<<score<<std::endl;
        }
    };
    probe("before");status(0);
    std::mt19937 order(12012);
    for(int j=0;j<64;j++){
        static int first=0;
        if(j%2==0)first=order()&1;
        int cue=first^(j&1);
        pulse(0,0,16,0);
        pulse(cue,.025f,8,0);
        pulse(128+cue,.025f,8,plastic?1.f:0.f);
        if(j<4 || (j+1)%4==0)status(j+1);
    }
    pulse(0,0,64,0);status(65);refresh();
    std::cout<<"SAVING "<<dest<<std::endl;
    continuity::save(dest,tag,q,parts);
    continuity::load(dest,tag,q,parts);
    check(clEnqueueWriteBuffer(q,concentrations,CL_TRUE,0,field.values.size()*4,field.values.data(),0,nullptr,nullptr));
    std::cout<<"RELOAD_OK "<<cycle<<std::endl;
    probe("after");status(66);
    std::cout<<"TRIAL_DONE"<<std::endl;
    clReleaseMemObject(offsets);clReleaseMemObject(concentrations);clReleaseMemObject(receptors);
    clReleaseMemObject(gains);clReleaseMemObject(hist);clReleaseMemObject(flow);
    for(auto m:traces)if(m)clReleaseMemObject(m);
    clReleaseKernel(learn07);clReleaseKernel(learn);
    clReleaseMemObject(a);
    clReleaseMemObject(b);

    for(auto m:links) clReleaseMemObject(m);
    for(auto m:weights) clReleaseMemObject(m);

    clReleaseKernel(act);
    clReleaseProgram(prog);
    clReleaseCommandQueue(q);
    clReleaseContext(ctx);

    return 0;
}

int main(int argc,char** argv){
    try{return run_main(argc,argv);}
    catch(const std::exception& e){std::cerr<<"Continuity error: "<<e.what()<<std::endl;return 8;}
}
