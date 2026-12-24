# Ghost AI / Silvense native Mega 0.12.1
## English
Native C++ Mega source as an archival research component; no language model, identity store, corpus, checkpoints, GPU driver or imported model weights. CPU helper smoke, count and callosal audit compiled. The full native OpenCL app is NOT compiled or run for this release: OpenCL SDK header/library development environment unavailable in selected environment. Optional BUILD_GPU=1 requires system OpenCL SDK. Never launch GPU app automatically.

## Suomeksi
Historiallinen natiivi Mega C++ -komponentti. CPU-aputyökalut ja neurokemia/readout-testi käännetty; OpenCL-sovelluksen käännös ja ajo eivät ole varmennettuja tässä julkaisussa. Ei identiteettiä, opittuja tiloja tai Mega-kehityksen jatkamista.

## Build and verification / käännös ja varmennus
On a GNU/Linux workstation with the listed dependencies:
```sh
bash build_and_test.sh
```
The script only runs the small synthetic smoke/packing fixture. Environment variables CC, CXX, RUN and BUILD_DIR select local compiler/runner/output directory. No original checkpoints discovered automatically.
Optional compile only after installing the OpenCL SDK: `BUILD_GPU=1 bash build_and_test.sh`; not verified in this environment. No GPU execution.

Actual release-copy result / julkaisukopion todellinen tulos:
NATIVE_CPU_HEADERS_PASS two-region chemical field and readout; count.cpp and callosal_audit.cpp compile OK. Full GPU omitted (OpenCL dev headers absent).

Dependencies / riippuvuudet: C++17 compiler and standard library; optional Khronos OpenCL headers/loader and device implementation. No SDK, external model, old QR vendor, library binaries or driver copied.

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
