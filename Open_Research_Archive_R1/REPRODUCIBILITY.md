# Toistettavuus / Reproducibility
## Environment
- AMD BC-250, x86-64, Bazzite Linux (host). Research ran locally in the available development environment. Exact historical configurations vary by study; do not infer identical hardware or compiler flags for every test.
- The Micro Ghost experiments include C/C++ and Zig implementations, Python 3 analysis scripts, shell runners, binary/CSV measurements, and SHA-256 manifests. Many recent experiments use integer tick counters and FP32 state with explicit comparison/control branches.
- In the recent 100-neuron studies, 9,900 directed synaptic slots, 800 dendrite branches, 20 chemical channels and 30 regions are held constant. These are computational model quantities, not measurements from biological tissue.
- Historical large-network studies have distinct versions and state formats. A working run command for one version does not imply compatibility with another version.

## Reproduction
1. Read the study-specific report, protocol and source files in this archive.
2. Check SHA-256 before using a downloaded extract. From the directory of a supplied checksum manifest, use `sha256sum -c SHA256SUMS` if its relative paths match the extract. For generated compressed CSVs use `gzip -dc FILE.csv.gz` to recover the original bytes; compare the source and artifact hashes listed for that publication.
3. Review the build/run scripts; do not execute old scripts blindly. They may refer to local paths, private or excluded state files, external models, original compiler wrappers or dependencies. Adapt only an independent copy. A sanitized path in an archived source may require replacement.
4. Match initial state, seed, learning flag, parameters, evaluation data, task order, checkpoint format and FP settings. Do not silently substitute missing private checkpoints or fabricate results.
5. Where raw evidence is missing or not included, label a reproduction as incomplete. A source build or an aggregate count is not a full replication.

## Suomenkielinen huomio
Kokeet on tehty eri kehitysversioissa. Säilytä aina alkuperäiset tilat ja tee uudet ajot kopioissa. Aikaisempien komentojen paikalliset polut ja puuttuvat lähtötilat voivat vaatia sovitusta; puuttuvaa aineistoa ei saa korvata arvauksilla. Aineiston numerotarkistus ja uuden riippumattoman koeajon toistaminen ovat eri asioita.

## Archive extraction
The `bundles/` directory contains independently extractable ZIP files plus, where needed, numbered exact byte parts for large reviewed files. Run `python3 extract_archive.py NEW_EMPTY_DIRECTORY` from this archive folder after downloading the files. It checks every artifact SHA-256, CRC for the ZIP containers and every reconstructed member SHA-256, refuses unsafe paths and refuses to overwrite an existing destination file. It does not execute any research code. Directly browseable report copies are in `reports/`. `PUBLISHED_CONTENTS.csv` maps every reviewed staged file to its bundle or part group; `BUNDLE_INDEX.csv` lists the transport artifacts; `PARTS_INDEX.csv` maps byte parts. Compressed numeric source files are separately identified by the original study's provenance tables.
