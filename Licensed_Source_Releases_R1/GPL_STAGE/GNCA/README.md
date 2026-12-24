# Ghost Neural Causal Analyzer R1
## English
Native GNCA analyzer with own R15 reference and trace/group kernels. Actual CLI compiled. Fresh synthetic networks: one neutral tick, tracing disabled, credit vs GNCA complete scale_equal. Usage exit 2 verified. Full analyzer task/probe/report GUI requires a valid user-provided R15 decision-start checkpoint, which is not distributed; no full analyzer run or claim that trace-enabled parity was retested here.

## Suomeksi
GNCA R1:n analysaattori ja oma R15-viiteydin. CLI käännetty; synteettisistä verkoista yksi neutraali tikki, mittaus pois päältä, tilavertailu täsmää. Varsinainen analyysi tarvitsee käyttäjän erillisen validin R15-tilan, ei mukana. Ei uudelleentestausta aiemmille trace-enabled tuloksille.

## Build and verification / käännös ja varmennus
On a GNU/Linux workstation with the listed dependencies:
```sh
bash build_and_test.sh
```
The script only runs the small synthetic smoke/packing fixture. Environment variables CC, CXX, RUN and BUILD_DIR select local compiler/runner/output directory. No original checkpoints discovered automatically.

Actual release-copy result / julkaisukopion todellinen tulos:
GNCA_TRACE_OFF_SMOKE_PASS one neutral tick exact; CLI printed usage and exited 2. First build test adapter main macro collision resolved by generating separate temporary translation unit with final entry renamed; original GNCA source unmodified except license notice.

Dependencies / riippuvuudet: C99 compiler, math and C runtime, x86_64 SSE FTZ/DAZ. No external neural or data dependencies; complete task traces/checkpoints not supplied.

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
