Ghost 2.0 Neural Core 0.8 – Neural Feedback
Based on 0.7. No graph changes. Offline reciprocal causal test only, not a learned mapping or live language integration.
1. Build with bash build.sh in the OpenCL container.
2. In qwen-env, run feedback.py STATES MODEL OUTPUT (new file). It uses the two actual Qwen hidden outputs, maps them with the transpose of the fixed forward projection, matches norms and bounds perturbations to 0.02.
3. Run run.py SOURCE --feedback OUTPUT --seconds 60. SOURCE must be the exact final 0.7 checkpoint corresponding to STATES. The restored cycle and 256 values are checked.
The GPU performs zero/A/B/A trials from the identical original state. Only 256 left frontal/temporal neurons receive direct perturbations. Differences in all other neurons are measured by hemisphere. State and tick are restored before normal running. Weights, links and source file preserved. No ongoing feedback or semantic learning demonstrated. CPU-only Qwen and GPU tests sequential.
