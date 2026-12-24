# Ghost Dense Dual Core – R2 full-tick source + lossless packing fixture
## English
Full-tick CPU reference and generated Vulkan shader input closure, plus packing test. CPU reference compiled, original Pack11 synthetic route test (1,600,000 combinations, invalid 4, signed zero/subnormal preserved) passed. 11 shader source files rebuilt using glslc/SPIR-V tools and validated; Vulkan host linked. Compile-only: no new GPU dispatch or checkpoint parity, no full tick running from omitted checkpoints, no 1,000/100,000 tick or 100k/250M validation. 500M offset assertion is arithmetic, not allocation.

## Suomeksi
R2:n CPU-viite ja 11 Vulkan-shaderia lähteinä sekä Pack11-häviötön pakkaustesti. CPU-ohjelma kääntyi, 1,6 miljoonaa synteettistä reittiyhdistelmää läpäisty ja neljä virheellistä syötettä hylätty. Kaikki 11 shaderia käännetty ja SPIR-V validoitu, Vulkan-host linkitetty. Ei GPU-ajoa eikä tilojen kopiointia.

## Build and verification / käännös ja varmennus
On a GNU/Linux workstation with the listed dependencies:
```sh
bash build_and_test.sh
```
The script only runs the small synthetic smoke/packing fixture. Environment variables CC, CXX, RUN and BUILD_DIR select local compiler/runner/output directory. No original checkpoints discovered automatically.
Optional compile-and-validate only: `BUILD_GPU=1 bash build_and_test.sh` (default build directory, required system shader tools and Vulkan SDK). No GPU execution.

Actual release-copy result / julkaisukopion todellinen tulos:
ROUTES_PASS 1600000 signed-zero and subnorm-bit-patterns, invalid=4, last_offset=5499999989; cpu_full compiled; all 11 shaders validated; OpFDiv=0 each; Vulkan host linked with existing C macro redefinition warning (not changed, not a runtime verification).

Dependencies / riippuvuudet: C99 compiler, math/C runtime, x86_64 SSE. Optional system Vulkan headers/loader, glslc, SPIRV-Tools and Python 3 for exact SPIR-V decoration; these are external toolchain, not copied. Original state fixtures, compiled shader objects and generated binary states not distributed.

## License and scope / lisenssi ja rajaus
Copyright (c) 2026 Ray Mikael Puolakanaho.
GPL-3.0-only applies only to the project owner's explicitly selected source
copies and new tests in this component. The GPL text is included verbatim
from the official SPDX license-list GPL-3.0-only text. See LICENSE,
THIRD_PARTY_NOTICES.md and PROVENANCE.tsv. AI-assisted implementation and
verification; research questions, scope and release decision from the project
owner. This attribution is not a warranty of ownership of every historical
line or any third-party material. All excluded original assets and licenses
remain separate; no rights are asserted over them.
Lisenssi koskee vain tätä rajattua omaa lähdekoodikokonaisuutta,
ei historiallisia kokeita, arkistoja, opittuja tiloja, ulkoista dataa,
malleja tai kolmannen osapuolen työkaluja. Tekoälyavusteinen toteutus.
Aiemmat lähdetiedostot säilyneet muuttumattomina.
