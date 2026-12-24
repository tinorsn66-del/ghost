Ghost 2.0 Neural Core 0.6 — Corpus Callosum baseline
Use successful 0.5 checkpoint. build.sh then python3 run.py SOURCE --seconds 60.
No graph rewiring. Full 600M incoming-edge topology census, source x target region matrix
(order left frontal, parietal, temporal, occipital, limbic, then right same order).
16 isolated GPU probes, eight cross-hemisphere (four each direction), eight within.
No dedicated callosal tract or learned specialization yet. Plasticity off.
Graph census counts all connections, including zero-weight links; not bandwidth.
Checkpoint and source hashes preserved; GPU restore validates internal checksum.
