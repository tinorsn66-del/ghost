#!/usr/bin/env python3
"""Build a read-only instrumentation overlay, keeping original GPU sources/hash intact.
No checkpoint conversion; no change to kernel, weights, topology, or checkpoint format.
The base digest is checked explicitly before applying the four isolated source insertions.
"""
import argparse, hashlib, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE_DIGEST='cbe3306e679494d80e22abb2548c09878354aa623d89ac986cbd47f26cc4ff20'
CPP_DIGEST='53ef64ef69be4ebdf0b1cbd0c0fb8dc776cb6c17aa53129866fde59513591380'

def base_digest():
    h=hashlib.sha256()
    for p in sorted((ROOT/'core/neural').glob('*')):
        if p.suffix in ('.hpp','.cpp'):
            h.update(p.name.encode());h.update(p.read_bytes())
    return h.hexdigest()

def instrument():
    p=ROOT/'core/neural/ghost_nn_live.cpp';raw=p.read_bytes()
    if base_digest()!=BASE_DIGEST or hashlib.sha256(raw).hexdigest()!=CPP_DIGEST:
        raise ValueError('Unrecognized original GPU source; no checkpoint compatibility assumption allowed')
    text=raw.decode('utf-8')
    changes=[
        ('#include "nc10_readout.hpp"\n', '#include "nc10_readout.hpp"\n#include "semantic_readout.hpp"\n'),
        ('    auto report=[&](uint64_t ack){', '''    // Read-only transport measurements, not serialized to the GPU checkpoint.
    uint64_t bridge_start=cycle; int bridge_steps=0;
    std::vector<double> bridge_pre;
    auto report=[&](uint64_t ack){'''),
        ('        std::cout<<"}}"<<std::endl;', '''        std::cout<<"}";
        if(ack){
            auto bridge_post=semantic_readout::group_means(next, INPUT_WIDTH);
            std::cout<<",\\\"semantic_readout\\\":{\\\"start\\\":"<<bridge_start<<",\\\"steps\\\":"<<bridge_steps<<",\\\"pre\\\":";
            semantic_readout::json_array(std::cout, bridge_pre);
            std::cout<<",\\\"post\\\":";
            semantic_readout::json_array(std::cout, bridge_post);
            std::cout<<"}";
        }
        // A quiet readout excludes ongoing and just-completed command pulses.
        uint64_t last_pulse_end=bridge_start+bridge_steps;
        if(!ack && !left && cycle>=last_pulse_end && cycle-last_pulse_end>=40){
            auto free_groups=semantic_readout::group_means(next, INPUT_WIDTH);
            std::cout<<",\\\"free_state\\\":{\\\"stimulus_seq\\\":"<<seq<<",\\\"quiet_cycles\\\":"<<(cycle-last_pulse_end)<<",\\\"groups\\\":";
            semantic_readout::json_array(std::cout, free_groups);
            std::cout<<"}";
        }
        std::cout<<"}"<<std::endl;'''),
        ('            seq=id;group=g;amplitude=amp;left=steps;live_reward=requested;', '''            // Snapshot at command receipt, immediately before the first stimulus step.
            // Use a private host buffer; don't overwrite the simulation's state vector.
            {
                std::vector<float> bridge_snapshot(N);
                read_state(bridge_snapshot);
                bridge_pre=semantic_readout::group_means(bridge_snapshot,INPUT_WIDTH);
                bridge_start=cycle;bridge_steps=steps;
            }
            seq=id;group=g;amplitude=amp;left=steps;live_reward=requested;''')
    ]
    for before,after in changes:
        if text.count(before)!=1:raise ValueError('nonunique overlay anchor')
        text=text.replace(before,after,1)
    # Reversibility: only the reviewed regions may differ from the original.
    restored=text
    for before,after in reversed(changes):
        if restored.count(after)!=1:raise ValueError('overlay reverse anchor')
        restored=restored.replace(after,before,1)
    if restored.encode()!=raw:raise ValueError('overlay changed original logic')
    return text

def main():
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args()
    text=instrument();a.out.parent.mkdir(parents=True,exist_ok=True)
    if not a.out.exists() or a.out.read_text()!=text:
        tmp=a.out.with_suffix('.tmp');tmp.write_text(text);os.replace(tmp,a.out)
    print('GPU observation overlay: original state format and source digest retained',flush=True)
if __name__=='__main__':main()
