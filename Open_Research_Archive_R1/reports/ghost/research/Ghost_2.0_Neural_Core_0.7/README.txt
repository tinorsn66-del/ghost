Ghost 2.0 Neural Core 0.6 — Corpus Callosum baseline
Use successful 0.5 checkpoint. build.sh then python3 run.py SOURCE --seconds 60.
No graph rewiring. Full 600M incoming-edge topology census, source x target region matrix
(order left frontal, parietal, temporal, occipital, limbic, then right same order).
16 isolated GPU probes, eight cross-hemisphere (four each direction), eight within.
No dedicated callosal tract or learned specialization yet. Plasticity off.
Graph census counts all connections, including zero-weight links; not bandwidth.
Checkpoint and source hashes preserved; GPU restore validates internal checksum.

0.7 – Neural Fusion / vaihe A
run.py säilyttää 0.6:n testit ja tallentaa 256 etumerkillistä GPU-neuronitilaa joka raportilla (128 vasemmasta otsalohkosta, 128 vasemmasta ohimolohkosta). Ei muuta synapseja.
qwen_probe.py on erillinen kokeellinen CPU-ajo paikalliselle GGUF-mallille. Vaatii numpy ja yhteensopivan llama-cpp-python-kirjaston. Käyttää suoraan llama_batch.embd-syötettä, ei tekstiä eikä HTTP:tä. Satunnainen kiinteä projektio ei ole koulutettu; testi mittaa vain numeerista vaikutusta mallin palauttamaan vektoriin. Ei vielä kaksisuuntaista live-integraatiota. Qwen-mallia tai llama-cpp-python-rajapintaa ei ole testattu tässä ympäristössä. Aja Qwen-koe vasta GPU-testin päätyttyä muistin säästämiseksi. Mallipainoja ei muuteta.
