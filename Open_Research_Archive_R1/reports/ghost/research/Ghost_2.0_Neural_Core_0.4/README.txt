Ghost 2.0 Neural Core 0.4 — reciprocal integration
Requires a successful 0.3 checkpoint (3M neurons, 600M incoming edges).
Run build.sh in bc250-rusticl, then python3 run.py SOURCE --seconds 60.
Use a 0.3 checkpoint, not a 0.4 checkpoint. Source is never written.
Each original block selects one incoming edge (last row) per 64 neurons.
Pairs are reciprocal with the four new blocks; half cross hemisphere boundaries.
62,512 selected slots, 31,256 reciprocal pairs, 15,628 cross-hemisphere pairs.
Selected weights become +0.125 (FP16); total edges unchanged. All other payload
bytes are independently compared before the run. Binding and checksum change.
Eight causal tests use the actual activation kernel with isolated source state
0.5 versus zero, restoring the original live state and tick before normal run.
Tests sample four block pairs in both directions, including cross-hemisphere.
This tests signal transmission, not cognition or learned communication.
Plasticity remains off. Allow at least 8 GiB free disk space. GPU test pending.
Local tests: C++ mock-header syntax, Python compile, mock continuity roundtrip,
12k-neuron migration and corruption tests. No real GPU available here.
