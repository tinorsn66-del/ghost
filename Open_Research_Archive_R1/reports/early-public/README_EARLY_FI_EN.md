# Micro Ghost: varhaiset kokeet / Early experiments

**FI:** Tämän arkiston varhaiset kokeet ovat simuloidun hermoverkon tutkimushaaroja, eivät valmiin älykkyyden tai biologisen hermoston validointeja. Luvut ovat laskennallisia eivätkä biologisia mittauksia. Alla oleva historia on alkuperäisten paikallisten tiedostojen ja raporttien perusteella; puuttuva R10 ei tarkoita, ettei sitä koskaan ollut. Tulokset on säilytetty myös silloin kun koe epäonnistui.

**EN:** These early experiments are computational neural-network investigations, not validation of intelligence or biological nervous systems. Chemical values are computational proxies. The chronology is based on the locally available materials; an absent R10 is not evidence that it never existed. Failed experiments are retained.

| Versio / Version | Tutkimus / Investigation | Tila / Status |
|---|---|---|
| Atomic01 | 4-bittinen tila ja synapsit / packed state and synapses | Testit suoritettu / tests completed |
| Atomic02 | impulssin eteneminen / impulse propagation | Testit suoritettu / tests completed |
| Atomic03 | EVENT-vastaavuus / event equivalence | Testit suoritettu / tests completed |
| Atomic04 | suorituskykymittaus / performance benchmark | Testit suoritettu / tests completed |
| Atomic05 | BASE vs EVENT, välimuisti / benchmark and cache | Kolme toistoa; tarkistussummat täsmäävät / three repeats with equal checksums |
| BN09 R01 | FP64-vertailu / reference cell | Kokeellinen / experimental |
| BN09 R02 | tarkka optimointi / exact optimization | Kokeellinen / experimental |
| BN09 R03 | tilamuistin tarkkuus / memory precision | Kokeellinen / experimental |
| BN09 R04 | FP32, FTZ/DAZ | Kokeellinen / experimental |
| BN09 R05 | skalaari vs SSE / scalar vs SSE | Uusi optimointi ei nopeuttanut / new optimization slower |
| BN09 R06 | kemiallisen laskennan guard / guarded chemical computation | Kuormariippuvainen / load-dependent |
| BN09 R07 | harva kemiallinen aktiivisuus / sparse chemistry | Kuormariippuvainen / load-dependent |
| BN09 R08 | skaalaus / scale tests | Kokeellinen / experimental |
| BN09 R09 | fanout, 12 tavun synapsi / 12-byte synapse | Kokeellinen / experimental |
| BN09 R10 | Ei löydetty / not located | Aineisto puuttuu / unavailable |
| BN09 R11 | kontrolloitu oppiminen / controlled learning | Tutkimustulos, ei tuotantohyväksyntä / experimental only |
| BN09 R12 | palikkatesti / block task | Tutkimustulos, ei tuotantohyväksyntä / experimental only |
| BN09 R13 | mahdoton tehtävä ja kemiallinen palaute / impossible task and feedback | Tutkimustulos / experimental |
| BN09 R14 | jatkuva vaihteleva rata / uninterrupted varied course | Vertailuaineisto / reference data |
| R15 | Adaptive Cellular Core | P1 parity PASS, P4 FAIL |
| R16 | Causal Synaptic Learning | P4 FAIL, P5/P6 no acceptance |

## Tarkistetut tulokset / Verified numerical spot checks

Run `python3 verify_early.py` from this folder. The independent re-count reads archived small raw CSVs and Atomic05 measurements; its output is in `EARLY_NUMERICAL_SPOTCHECK.txt`. R15 parity was verified for 288 rows by comparing legacy and R15 digests and pass fields, not by executing the simulation anew. A reported 1,036 checkpoints is available in the original result text but not independently regenerated or verified here. The first R15 CSV attempt had a malformed concatenated header; original failure data retained; the exact count uses the successful rerun dated 20261222-204719. The R14 reference score is 46/132; R15/R16 learning-arm counts were independently recomputed. R16 zero-weight route recruitment was independently summed from six-seed raw route counts. R16 did not pass P4; recruitment alone does not demonstrate useful learning. Atomic05 repeated BASE/EVENT medians and checksums were independently extracted, not newly benchmarked. All other reported numerical claims, including biological interpretations, are **not independently verified during archive preparation** unless explicitly marked otherwise.

## Toistettavuus / Reproduction

Original target: local Bazzite Linux, AMD BC-250 x86-64, Zig 0.16.0 (Atomic), C99/GCC or Zig cc (BioNeuron), Python 3 for evaluation. GPU and RISC-V parity not demonstrated by the early studies. Use a fresh writable copy, never the original or the archive. Original per-study README and run scripts describe commands/flags. Examples:

```sh
zig test src/atomic01.zig -O ReleaseFast
zig test src/atomic05_base.zig -O ReleaseFast
zig test src/atomic05_event.zig -O ReleaseFast
cd BioNeuron/BN09_R14
bash run.sh
cd ../BN09_R15_Adaptive_Cell
bash run_p1.sh
bash run_learning.sh
cd ../BN09_R16_Causal_Synaptic_Learning
mkdir -p build
bash run_core.sh
bash run_restore_extra.sh
```

These are source-derived historical commands, not fresh execution results. Missing compiled artifacts/toolchain, withheld checkpoints, and redacted local absolute paths may require regeneration or manual adaptation. Some controls depend on exact historical checkpoints and cannot be replayed from the public subset alone. Use a suitable local C compiler; historical FTZ/DAZ tests use SSE and x86-64. Do not copy test results into an active neural core.

## Rajaukset ja eheys / Scope and integrity

The publication copies were prepared from the local early research tree; original files were not edited. File inventory records SHA-256, exact byte counts, status, omission reason, and publication hash. All 655 members of 16 historical ZIP packages were opened and CRC-checked; all regular text members were duplicates of already staged source. Duplicate ZIP files are not included. Text copies with private references have documented redactions; these include local home paths and private identity references, not scientific numbers. `EARLY_REDACTION_MANIFEST.csv` records source and publication digests. Source code that formerly depended on a local path may require replacing its placeholder with an appropriate location. No claims of complete replayability are made.

Opaque binary checkpoints and numeric arrays are withheld pending format-specific semantic/privacy review, as are compiled objects, generated assembly and toolchains. The exact omissions appear in the inventory; large reviewed UTF-8 data tables are compressed individually and separately indexed. No unreviewed archive, external toolchain, credentials, or personal conversations are included. A separate delivery decision determines which reviewed staged files are actually present on GitHub. All original project file size/mtime and SHA-256 were recomputed after preparation and matched the original inventory. The archive process did not execute network-learning tests.

Research and engineering were AI-assisted under the human project owner's guidance. Original design decisions and approvals remain attributed to the project owner; artificial intelligence assisted implementation, testing, analysis and archive preparation. No authorship claim about biological novelty or intellectual property is made.
