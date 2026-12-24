# Micro Ghost Core – EN-R1
## English
EN-R1 C engine and its own fast, peptide and endocrine modules. Fresh 100-neuron synthetic state, 9,900 slots, 800 dendritic branches, 20 chemical channels, 30 regions, learning locked, 3 neutral ticks only. No original learned state or experiment corpus supplied. No claim of natural release of every channel in this smoke test or task learning.

## Suomeksi
Oma EN-R1-laskentaydin ja fast/peptide/endocrine-moduulit. Synteettisen 100 neuronin tilan kolme neutraalia tikkiä, 9900 slottia, 30 aluetta, oppiminen lukittu. Ei alkuperäistä tilaa, laajaa tutkimusajoa tai uutta hyväksymisporttia.

## Build and verification / käännös ja varmennus
On a GNU/Linux workstation with the listed dependencies:
```sh
bash build_and_test.sh
```
The script only runs the small synthetic smoke/packing fixture. Environment variables CC, CXX, RUN and BUILD_DIR select local compiler/runner/output directory. No original checkpoints discovered automatically.

Actual release-copy result / julkaisukopion todellinen tulos:
MICRO_EN_SMOKE_PASS n=100 slots=9900 regions=30 ticks=3

Dependencies / riippuvuudet: C99 compiler, math and C runtime, x86_64 SSE FTZ/DAZ for selected experiment. No external NN library, font/visualization or model weights copied.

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
