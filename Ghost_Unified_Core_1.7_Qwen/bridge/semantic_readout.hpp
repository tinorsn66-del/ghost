#pragma once
#include <vector>
#include <cmath>
#include <ostream>
#include <stdexcept>
namespace semantic_readout {
// This is an observation of actual signed neuron values. It cannot change GPU state.
inline std::vector<double> group_means(const std::vector<float>& state, size_t width) {
    if (!width || state.size() < width) throw std::runtime_error("semantic readout shape");
    std::vector<double> out(state.size()/width, 0.0);
    for (size_t g=0; g<out.size(); ++g) {
        double sum=0;
        for (size_t i=g*width; i<(g+1)*width; ++i) {
            float v=state[i];
            if (!std::isfinite(v) || std::abs(v)>1.000001f) throw std::runtime_error("semantic readout invalid neuron");
            sum+=v;
        }
        out[g]=sum/double(width);
    }
    return out;
}
inline void json_array(std::ostream& out,const std::vector<double>& data) {
    out<<"[";
    for (size_t i=0;i<data.size();++i) {if(i)out<<",";out<<data[i];}
    out<<"]";
}
}
