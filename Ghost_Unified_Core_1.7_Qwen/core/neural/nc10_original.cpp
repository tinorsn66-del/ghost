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
#include "neurochemistry_nc08.hpp"
#include "nc09_readout.hpp"
#include "nc10_readout.hpp"

#ifndef GHOST_N
#define GHOST_N 2000000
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
    float reward, float rate, uint tick){
    int p=get_global_id(0); if(p>=block*16||reward==0.0f)return;
    float w=convert_float(weights[p]);
    float v=clamp(w+rate*reward*old[links[p]]*next[offset+p%block],-0.5f,0.5f);
    weights[p]=stochastic(v,(uint)p+(uint)offset*16u ^ (tick*0x9e3779b9u));
}
)CLC";


int main(int argc, char** argv) {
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
    std::cout<<"WORKGROUP: 256\nPLASTICITY: "<<(plastic?"REWARD GATED 16/200 EDGES":"OFF")<<"\n";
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
            if(s.find("BC-250") != std::string::npos ||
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
    constexpr int B=N/8;
    static_assert(N%8==0 && B>=256,"N must be divisible by 8 and >=2048");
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
            for(int k=0;k<K;k++){
                int offset=k*B,block=B;size_t g=((size_t(B)*16+255)/256)*256,local=256;
                check(clSetKernelArg(learn07,0,sizeof(a),&a));check(clSetKernelArg(learn07,1,sizeof(b),&b));
                check(clSetKernelArg(learn07,2,sizeof(cl_mem),&links[k]));check(clSetKernelArg(learn07,3,sizeof(cl_mem),&weights[k]));
                check(clSetKernelArg(learn07,4,sizeof(int),&block));check(clSetKernelArg(learn07,5,sizeof(int),&offset));
                check(clSetKernelArg(learn07,6,sizeof(float),&reward));check(clSetKernelArg(learn07,7,sizeof(float),&strength));check(clSetKernelArg(learn07,8,sizeof(tick),&tick));
                check(clEnqueueNDRangeKernel(q,learn07,1,nullptr,&g,&local,0,nullptr,nullptr));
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
            float z=state[neuron]*0.85f+recur+(neuron<INPUT_WIDTH?0.1f:0.0f);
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
        step(0.1f,0,reward); read_state(next); read_samples(observed,weights);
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
    constexpr int REPORT=100; double total_time=0;
    constexpr int pulseA=400,pulseB=800,replayA=1000;
    if(cycles!=2400 || !plastic || scenario!="probe" || variant>3 || (variant!=0 && strength<=0)) return 2;
    const int labels[12]={0,1,0,1,1,0,0,1,1,0,0,1};
    const float amps[12]={0,0,.005f,.005f,.015f,.015f,.025f,.025f,.05f,.05f,.1f,.1f};
    const float distractors[12]={0,0,0,0,.014f,.014f,.02f,.02f,0,0,0,0};
    std::vector<float> centroidA,centroidB,pre_probe(N),checkpoint(N),baseline_sham,replay_sham;
    nc04::Control saved_control(N);
    auto vector_hash=[](const std::vector<float>& v){uint64_t h=14695981039346656037ull;for(float x:v){uint32_t b;std::memcpy(&b,&x,4);h=(h^b)*1099511628211ull;}return h;};
    auto restore=[&](){
      check(clEnqueueWriteBuffer(q,a,CL_TRUE,0,size_t(N)*4,checkpoint.data(),0,nullptr,nullptr));
      control.ema=saved_control.ema;field.values=saved_control.field.values;
      check(clEnqueueWriteBuffer(q,concentrations,CL_TRUE,0,field.values.size()*4,field.values.data(),0,nullptr,nullptr));
    };
    std::cout<<"NC10 INPUT WIDTH: "<<INPUT_WIDTH<<" DOWNSTREAM: "<<N-2*INPUT_WIDTH<<"\n";
    // Independent chemical pulse; not a reward or a report of feeling.
    int nc_pulse=cycles/3;
    std::vector<float> probe_state(N);
    std::vector<float> region_state(N);
    int updates=0;
    std::vector<float> prior_activity(field.regions,nc04::TARGET);
    double experiment_delta=0, experiment_abs=0; double receptor_change=0; double receptor_gain_effect=0; int intervention_count=0;
    auto modify_field=[&](const std::vector<float>& activity,int t){
        if(exp=="interaction"){
            int k=variant,d=nc07::target[k];
            // Pulse source in 20 regions once; coupling uses the same pre-update source value.
            if(t==nc_pulse)for(int r=0;r<20;r++){int i=r*nc::K+k;field.values[i]=std::min(1.f,field.values[i]+.10f);}
            for(int r=0;r<field.regions;r++){int i=r*nc::K+d;float b=field.values[i];field.values[i]=std::clamp(b+nc07::interaction(field.values[r*nc::K+k],k,strength),0.f,1.f);experiment_delta+=field.values[i]-b;experiment_abs+=std::abs(field.values[i]-b);}
            ++intervention_count;
        }else if(exp=="production"){
            int k=variant;
            for(int r=0;r<field.regions;r++){float novelty=std::clamp(std::abs(activity[r]-prior_activity[r])/.003f,0.f,1.f);float load=std::clamp(control.ema[r]/.024f,0.f,1.f);int i=r*nc::K+k;float b=field.values[i];field.values[i]=std::min(1.f,b+nc07::production(k,control.ema[r],novelty,load,strength)*(1-b));experiment_delta+=field.values[i]-b;experiment_abs+=std::abs(field.values[i]-b);}
            ++intervention_count;
        }else if(exp=="allprod"||exp=="allcouple"||exp=="integrated"||exp=="receptor08"){
            for(int r=0;r<field.regions;r++){
                float* c=&field.values[r*nc::K]; std::array<float,20> old;std::copy(c,c+20,old.begin());
                if(t==nc_pulse&&r<20&&exp!="allprod"){
                    for(int k=4*(variant/2);k<4*(variant/2)+4;k++)c[k]=std::min(1.f,c[k]+.10f);
                }
                float novelty=std::clamp(std::abs(activity[r]-prior_activity[r])/.003f,0.f,1.f);
                float load=std::clamp(control.ema[r]/.024f,0.f,1.f);
                if(exp=="allprod")nc08::production_all(c,control.ema[r],novelty,load,strength);
                if(exp=="allcouple")nc08::coupling_all(c,strength);
                if(exp=="integrated" && variant%2){nc08::production_all(c,control.ema[r],novelty,load,strength);nc08::coupling_all(c,.001f);}
                for(int k=0;k<20;k++){experiment_delta+=c[k]-old[k];experiment_abs+=std::abs(c[k]-old[k]);}
            }
            ++intervention_count;
        }else if(exp=="state" && t==nc_pulse){
            // Six distinct synthetic stimulus vectors, no emotional labels.
            const int profiles[6][4]={{5,7,10,15},{2,5,15,18},{0,13,16,17},{4,8,12,19},{1,3,6,9},{7,10,11,14}};
            for(int r=0;r<20;r++)for(int k:profiles[variant%6]){int i=r*nc::K+k;float b=field.values[i];field.values[i]=std::min(1.f,b+strength);experiment_delta+=field.values[i]-b;experiment_abs+=std::abs(field.values[i]-b);}++intervention_count;
        }
        prior_activity=activity;
    };
    double max_reference_error=0;
    auto drive=[&](int t){
        if(t==100){read_state(checkpoint);saved_control=control;std::cout<<"NC10 CHECKPOINT: "<<vector_hash(checkpoint)<<" FIELD: "<<vector_hash(field.values)<<" EMA: "<<vector_hash(control.ema)<<"\n";}
        if(t==200||t==300||t==400||t==500||t==700||t==800||(t>=replayA&&t<replayA+360&&(t-replayA)%30==0))restore();
        bool updated=new_control && t%nc04::INTERVAL==0;
        if(updated){
            read_state(region_state);
            auto activity=nc04::regional_activity(region_state);
            // No elapsed control interval at t=0.
            if(t>0){control.update(activity,diffuse,feedback);++updates;
                modify_field(activity,t);
                if((exp=="receptor"||exp=="receptor08")&&t%100==0){
                    // Groups of five receptors, full neuron population; bounded local sensitivity.
                    int group_width=exp=="receptor08"?4:5;
                    for(int n=0;n<N;n++){
                      const float* cfield=&field.values[(n/nc::REGION_SIZE)*nc::K];
                      auto* rec=&receptor_host[size_t(n)*nc::K];
                      float before=n%1000==0?nc05::chemical_delta(cfield,rec,chem_scale):0.f;
                      for(int k=group_width*(variant/2);k<group_width*(variant/2)+group_width;k++){
                        size_t i=size_t(n)*nc::K+k;float b=float(receptor_host[i]);float c=field.values[(n/nc::REGION_SIZE)*nc::K+k];
                        receptor_host[i]=static_cast<_Float16>(nc07::receptor(b,c,k,strength));receptor_change+=std::abs(float(receptor_host[i])-b);
                      }
                      if(n%1000==0)receptor_gain_effect+=std::abs(nc05::chemical_delta(cfield,rec,chem_scale)-before);
                    }
                    check(clEnqueueWriteBuffer(q,receptors,CL_TRUE,0,receptor_host.size()*2,receptor_host.data(),0,nullptr,nullptr));++intervention_count;
                }
                if(dynamic_scale) chem_scale=nc06::next_scale(chem_scale,control.ema);
                if(adaptive && t%nc05::INTERVAL==0){agc.update(control.ema);check(clEnqueueWriteBuffer(q,offsets,CL_TRUE,0,agc.offset.size()*4,agc.offset.data(),0,nullptr,nullptr));}
            }
        }
        if(chem=="diff" && t==nc_pulse){
            for(int k:nc::enabled)control.local_pulse(k);
        }
        if(!new_control && has_pulse && t>=nc_pulse){
            field.step(nc::DT,t==nc_pulse?channel:-1,local_pulse);
            if(combined && t==nc_pulse)for(int r=0;r<field.regions;r++)if(!local_pulse||r==0)
                for(int k:nc::enabled)field.values[r*nc::K+k]=nc::advance(field.values[r*nc::K+k],k,0.0f,0.25f);
        }
        if(updated || (!new_control && has_pulse && t>=nc_pulse))
            check(clEnqueueWriteBuffer(q,concentrations,CL_TRUE,0,field.values.size()*4,field.values.data(),0,nullptr,nullptr));
        float amplitude=0.f,distractor=0.f,reward=0.f;int group=0;
        int ref=-1,replay_index=-1;
        for(int j=0;j<3;j++)if(t>=100+j*100&&t<108+j*100)ref=j;
        if(ref>=0){group=ref==1?1:0;amplitude=ref==2?0.f:.1f;}
        const int train_start[4]={400,500,700,800};
        for(int j=0;j<4;j++)if(t>=train_start[j]&&t<train_start[j]+16){group=j%2;amplitude=.1f;reward=variant==0?0.f:variant==1?1.f:variant==2?-1.f:group==0?1.f:-1.f;}
        for(int j=0;j<12;j++)if(t>=replayA+j*30&&t<replayA+j*30+8){replay_index=j;group=labels[j];amplitude=amps[j];distractor=distractors[j];}
        if((ref>=0&&t==100+ref*100)||(replay_index>=0&&t==replayA+replay_index*30)){
            read_state(pre_probe);auto h=vector_hash(pre_probe);if(h!=vector_hash(checkpoint))std::exit(5);
            std::cout<<"NC10 PROBE START: "<<t<<" STATE: "<<h<<" FIELD: "<<vector_hash(field.values)<<" EMA: "<<vector_hash(control.ema)<<"\n";
        }
        bool plastic_write=plastic&&reward!=0&&strength>0;
        if((has_pulse && t==nc_pulse) || (updated && t%100==0) || plastic_write){
            read_state(state);
            if(plastic)read_samples(sample_weights,weights);
            float stim=amplitude;
            std::vector<float> expect(K*S);
            for(int k=0;k<K;k++)for(int i=0;i<S;i++){
                int n=k*B+i;float sum=0;
                for(int e=0;e<E;e++){int p=(k*E+e)*S+i;sum=std::fma(ei?std::max(state[sample_links[p]],0.f):state[sample_links[p]],sample_weights[p],sum);}
                int c=(n/nc::REGION_SIZE)*nc::K;
                float dg=nc_on?nc05::chemical_delta(&field.values[c],&receptor_host[size_t(n)*nc::K],chem_scale):0.f;
                float z=state[n]*0.85f+sum*0.015f*nc05::effective(feedback_gain,agc.offset[n/nc::REGION_SIZE],dg,bounded)+(n>=group*INPUT_WIDTH&&n<(group+1)*INPUT_WIDTH?stim:0.0f)+(n>=(1-group)*INPUT_WIDTH&&n<(2-group)*INPUT_WIDTH?distractor:0.0f);
                expect[k*S+i]=std::tanh(z);
            }
            step(stim,group,reward,distractor);read_state(probe_state);
            if(plastic){
                read_samples(observed,weights);float errw=0;int changes=0;
                for(int k=0;k<K;k++)for(int e=0;e<E;e++)for(int i=0;i<S;i++){
                    int p=(k*E+e)*S+i;float w=sample_weights[p];
                    float want=plastic_write&&e<16?nc07::learn(w,state[sample_links[p]],probe_state[k*B+i],reward,strength):w;
                    if(!std::isfinite(observed[p])||(!plastic_write||e>=16?observed[p]!=w:std::abs(observed[p]-want)>.0005f))std::exit(5);
                    errw=std::max(errw,std::abs(observed[p]-want));changes+=observed[p]!=w;
                }
                if(plastic_write)std::cout<<"NC07 PLASTIC STEP: "<<t+1<<" ERROR: "<<errw<<" CHANGES: "<<changes<<" REWARD: "<<reward<<"\n";
            }
            float error=0;
            for(int k=0;k<K;k++)for(int i=0;i<S;i++){if(!std::isfinite(probe_state[k*B+i])||!std::isfinite(expect[k*S+i]))std::exit(4);error=std::max(error,std::abs(probe_state[k*B+i]-expect[k*S+i]));}
            max_reference_error=std::max(max_reference_error,double(error));
            std::cout<<"NC06 LIVE REFERENCE ERROR: "<<error<<"\n";
            if(has_pulse && t==nc_pulse){
            for(int k:nc::enabled)std::cout<<"NC PULSE FIELD: "<<nc::channels[k].id<<" R0: "<<field.values[k]<<" LAST: "<<field.values[(field.regions-1)*nc::K+k]<<"\n";
            double d0=0,dr=0;float mn=0,mx=0;
            for(int n=0;n<N;n++){float d=nc::gain_delta20(&field.values[(n/nc::REGION_SIZE)*nc::K],&receptor_host[size_t(n)*nc::K]); if(n<nc::REGION_SIZE)d0+=d;else dr+=d;mn=std::min(mn,d);mx=std::max(mx,d);}
            std::cout<<"NC PULSE GAIN DELTA R0: "<<d0/nc::REGION_SIZE<<" REST: "<<dr/(N-nc::REGION_SIZE)<<" MIN: "<<mn<<" MAX: "<<mx<<"\n";
            if(local_pulse && dr!=0.0)std::exit(6);
            }
            if(error>1e-4f)std::exit(4);
        }else step(amplitude,group,reward,distractor);
        if((ref>=0&&t==107+ref*100)||(replay_index>=0&&t==replayA+replay_index*30+7)){
            read_state(probe_state);auto features=nc09::response(pre_probe,probe_state,2*INPUT_WIDTH);
            if(ref==0)centroidA=std::move(features);
            else if(ref==1)centroidB=std::move(features);
            else if(ref==2){baseline_sham=features;nc10::center(centroidA,baseline_sham);nc10::center(centroidB,baseline_sham);std::cout<<"NC10 TEMPLATES: "<<vector_hash(centroidA)<<" "<<vector_hash(centroidB)<<" SHAM: "<<vector_hash(baseline_sham)<<"\n";}
            else if(replay_index==0){replay_sham=features;auto d=nc09::distances(features,baseline_sham,baseline_sham);std::cout<<"NC10 SHAM: 0 HASH: "<<vector_hash(features)<<" CHANGE: "<<d.first<<"\n";}
            else if(replay_index==1){auto d=nc09::distances(features,replay_sham,replay_sham);std::cout<<"NC10 SHAM: 1 HASH: "<<vector_hash(features)<<" CHANGE: "<<d.first<<"\n";if(d.first!=0)std::exit(5);}
            else {nc10::center(features,replay_sham);double ca=nc10::cosine(features,centroidA),cb=nc10::cosine(features,centroidB);int label=labels[replay_index];double margin=label==0?ca-cb:cb-ca;
              std::cout<<"NC10 REPLAY: "<<replay_index<<" LABEL: "<<label<<" AMP: "<<amplitude<<" DISTRACTOR: "<<distractor<<" CA: "<<ca<<" CB: "<<cb<<" MARGIN: "<<margin<<" HASH: "<<vector_hash(features)<<"\n";}
        }
        if(t==1337){read_state(probe_state);double a=0;for(float x:probe_state)a+=std::abs(x);std::cout<<"NC10 RECOVERY START: "<<a/N<<"\n";}
        if(scenario=="probe" && (t==pulseA-1 || t==pulseA+7 || t==pulseA+23 || t==pulseB-1 || t==pulseB+7 || t==pulseB+23)){
            read_state(probe_state);double aa=0,bb=0,rest=0;
            for(int i=0;i<INPUT_WIDTH;i++){aa+=std::abs(probe_state[i]);bb+=std::abs(probe_state[i+INPUT_WIDTH]);}
            for(int i=2*INPUT_WIDTH;i<N;i++)rest+=std::abs(probe_state[i]);
            std::cout<<"PROBE STEP: "<<t+1<<" A: "<<aa/INPUT_WIDTH<<" B: "<<bb/INPUT_WIDTH<<" REST: "<<rest/(N-2*INPUT_WIDTH)<<" REWARD: "<<reward<<"\n";
        }
    };
    std::vector<float> previous_weights=sample_weights;
    for(int t=0;t<cycles;t+=REPORT){
        auto start=std::chrono::steady_clock::now();
        for(int j=0;j<REPORT-1;j++){drive(t+j);if(j%10==9)check(clFinish(q));}
        read_state(state);drive(t+REPORT-1);read_state(next);
        double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();total_time+=sec;
        double abs_sum=0,signed_sum=0,delta_sq=0;float max_abs=0;int active=0,saturated=0;
        for(int i=0;i<N;i++){if(!std::isfinite(next[i])||!std::isfinite(state[i]))return 3;float v=std::abs(next[i]);double d=double(next[i])-state[i];abs_sum+=v;signed_sum+=next[i];delta_sq+=d*d;max_abs=std::max(max_abs,v);if(v>0.01f)active++;if(v>=0.999f)saturated++;}
        read_samples(observed,weights);
        int changed=0;double weight_delta=0;
        bool reward_window=false; for(int p: {400,500,700,800}) if(t<p+16&&t+REPORT>p)reward_window=true;
        for(size_t p=0;p<observed.size();p++){
            if(!std::isfinite(observed[p]))return 3;
            if(!reward_window&&observed[p]!=previous_weights[p]){std::cerr<<"UNEXPECTED WEIGHT CHANGE\n";return 5;}
            if(ei_graph){int pct=nc08::inhibitory_pct(variant);if(int(sample_links[p]%100)<pct?observed[p]>0:observed[p]<0)return 5;}
            changed+=observed[p]!=initial_samples[p];weight_delta+=std::abs(observed[p]-initial_samples[p]);
        }
        if(mode==5){read_samples(sample_trace,traces);for(float e:sample_trace)if(!std::isfinite(e)||e<0||e>1)return 5;}
        previous_weights=observed;
        if(mode>=2)refresh_control();
        double avg_gain=0;float min_gain=gains_host[0],max_gain=gains_host[0];
        for(float g:gains_host){avg_gain+=g;min_gain=std::min(min_gain,g);max_gain=std::max(max_gain,g);}
        double groupA=0,groupB=0;for(int i=0;i<INPUT_WIDTH;i++){groupA+=std::abs(next[i]);groupB+=std::abs(next[i+INPUT_WIDTH]);}
        std::cout<<"NC FIELD STEP: "<<t+REPORT<<" GLU_R0: "<<field.values[0]<<" GABA_R0: "<<field.values[1]<<" GLU_LAST: "<<field.values[(field.regions-1)*nc::K]<<" GABA_LAST: "<<field.values[(field.regions-1)*nc::K+1]<<"\n";
        double r0_activity=0; int r0n=std::min(N,nc::REGION_SIZE);
        for(int i=0;i<r0n;i++)r0_activity+=std::abs(next[i]);
        std::cout<<"NC R0 ACTIVITY: "<<r0_activity/r0n<<"\n";
        for(int k:nc::enabled)std::cout<<"NC CONCENTRATION: "<<t+REPORT<<" "<<nc::channels[k].id<<" R0: "<<field.values[k]<<" LAST: "<<field.values[(field.regions-1)*nc::K+k]<<"\n";
        double dg_sum=0,dg_r0=0;float dg_min=10,dg_max=-10;int capped=0, near_high=0, near_low=0;
        for(int n=0;n<N;n++){int r=n/nc::REGION_SIZE;float d=nc_on?nc05::chemical_delta(&field.values[r*nc::K],&receptor_host[size_t(n)*nc::K],chem_scale):0.f;float raw=(feedback_gain+agc.offset[r])+d;float g=nc05::effective(feedback_gain,agc.offset[r],d,bounded);capped+=g!=raw;near_high+=bounded && g>=feedback_gain+nc05::HIGH-1e-6f;near_low+=bounded && g<=feedback_gain+nc05::LOW+1e-6f;dg_sum+=g;if(n<r0n)dg_r0+=g;dg_min=std::min(dg_min,g);dg_max=std::max(dg_max,g);}
        std::cout<<"NC EFFECTIVE GAIN: "<<dg_sum/N<<" R0: "<<dg_r0/r0n<<" MIN_BOUND: "<<dg_min<<" MAX_BOUND: "<<dg_max<<"\n";
        std::cout<<"NC06 SCALE STEP: "<<t+REPORT<<" SCALE: "<<chem_scale<<" NEAR_HIGH: "<<near_high<<" NEAR_LOW: "<<near_low<<"\n";
        double offsetmean=0;for(float x:agc.offset)offsetmean+=x;
        std::cout<<"NC06 AGC STEP: "<<t+REPORT<<" MEAN: "<<offsetmean/agc.offset.size()<<" MIN: "<<*std::min_element(agc.offset.begin(),agc.offset.end())<<" MAX: "<<*std::max_element(agc.offset.begin(),agc.offset.end())<<" CAPPED: "<<capped<<"\n";

        auto ra=nc04::regional_activity(next);
        double rm=std::accumulate(ra.begin(),ra.end(),0.0)/ra.size(),rv=0,adj=0,errabs=0;
        for(size_t r=0;r<ra.size();r++){double d=ra[r]-rm;rv+=d*d;errabs+=std::abs(ra[r]-nc04::TARGET);if(r)adj+=(ra[r]-rm)*(ra[r-1]-rm);}
        std::cout<<"NC06 DYNAMICS STEP: "<<t+REPORT<<" REGIONAL_SD: "<<std::sqrt(rv/ra.size())<<" ADJACENT_SPATIAL_AUTOCORR: "<<(rv>0?adj/rv:0)<<" REGIONAL_MAE: "<<errabs/ra.size()<<"\n";
        double mean_ema=0;for(float x:control.ema)mean_ema+=x;
        std::cout<<"NC04 CONTROL STEP: "<<t+REPORT<<" UPDATES: "<<updates<<" GLU_RELEASE: "<<control.released_glu<<" GABA_RELEASE: "<<control.released_gaba<<" EMA: "<<mean_ema/control.ema.size()<<" R0: "<<ra[0]<<" R1: "<<ra[1]<<" LAST: "<<ra.back()<<"\n";
        for(int k:nc::enabled){
            double mass=0;float mn=1,mx=0;int spread=0;
            for(int r=0;r<field.regions;r++){float c=field.values[r*nc::K+k];if(!std::isfinite(c)||c<0||c>1)return 6;mass+=double(c)-nc::channels[k].base;mn=std::min(mn,c);mx=std::max(mx,c);spread+=std::abs(c-nc::channels[k].base)>1e-6f;}
            std::cout<<"NC04 FIELD: "<<t+REPORT<<" "<<nc::channels[k].id<<" R0: "<<field.values[k]<<" R1: "<<field.values[nc::K+k]<<" R2: "<<field.values[2*nc::K+k]<<" LAST: "<<field.values[(field.regions-1)*nc::K+k]<<" MASS: "<<mass<<" SPREAD: "<<spread<<" MIN: "<<mn<<" MAX: "<<mx<<"\n";
        }
        // Deterministic hash of the full FP32 state for neutral regression.
        uint64_t hash=14695981039346656037ull;
        for(float x:next){uint32_t bits;std::memcpy(&bits,&x,4);hash=(hash^bits)*1099511628211ull;}
        std::cout<<"NC08 RECEPTOR_GAIN_EFFECT: "<<receptor_gain_effect<<"\n";
        std::cout<<"NC07 INTERVENTION STEP: "<<t+REPORT<<" COUNT: "<<intervention_count<<" DELTA: "<<experiment_delta<<" ABS: "<<experiment_abs<<" RECEPTOR_CHANGE: "<<receptor_change<<"\n";
        std::cout<<"STATE HASH: "<<hash<<"\n";
        std::cout<<"STEP: "<<t+REPORT<<" ACTIVITY: "<<abs_sum/N<<" SIGNED_MEAN: "<<signed_sum/N<<" RMS_STEP_CHANGE: "<<std::sqrt(delta_sq/N)<<" MAX_ACTIVITY: "<<max_abs<<" ACTIVE: "<<active<<" SATURATED: "<<saturated<<" GAIN_MEAN: "<<avg_gain/N<<" GAIN_MIN: "<<min_gain<<" GAIN_MAX: "<<max_gain<<" INPUT_A: "<<groupA/INPUT_WIDTH<<" INPUT_B: "<<groupB/INPUT_WIDTH<<" CHANGED_SAMPLE: "<<changed<<" MEAN_WEIGHT_DELTA: "<<weight_delta/observed.size()<<"\n";
        if(bounded && (saturated>0 || abs_sum/N>0.05)){std::cerr<<"NC06 GUARD STOP: sampled saturation or mean activity > 0.05\n";return 7;}
    }
    std::cout<<"ACTIVATION CYCLES/s: "<<cycles/total_time<<" GSYNAPSES/s: "<<double(TOTAL)*cycles/total_time/1e9<<"\n";
    std::cout<<"GPU BUFFER MiB: "<<(double(N)*(1220+nc::K*2)+field.values.size()*4+agc.offset.size()*4)/1048576<<"\n";
    std::cout<<"NC06 MAX LIVE REFERENCE ERROR: "<<max_reference_error<<"\n";
    std::cout<<"GHOST NN INTEGRATED: NUMERICAL SAMPLE PASS (NOT LEARNING OR DYNAMICAL PASS)\n";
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
