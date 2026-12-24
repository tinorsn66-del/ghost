# Ghost AI – Silvense

Tutkimme, miten yksi paikallisesti toimiva neuroverkko voisi oppia kokemuksista, säilyttää oppimaansa ja yhdistää havaintoja kieleen. Kehitämme järjestelmää AMD BC-250 -laitteistolla Bazzite Linuxissa.

Kokeissa seuraamme, miten hermosolujen aktiivisuus ja yhteyksien muutokset vaikuttavat tehtävistä suoriutumiseen. Pienellä Micro Lab -verkolla mittaamme myös tapahtumapohjaisen laskennan nopeutta ja muistinkulutusta.

Tavoitteena on kehittää kielellistä kykyä verkon omassa oppimisprosessissa. Työ on kokeellista. Yksittäisessä tehtävässä onnistuminen ei vielä osoita, että opittu taito siirtyisi uuteen tilanteeseen.

[Ghost-Mobile](https://github.com/tinorsn66-del/Ghost-Mobile) yhdistää Android-puhelimen tietokoneella toimivaan järjestelmään.

## Kokeet ja lähdekoodi

| Kansio | Mitä tutkitaan |
| --- | --- |
| [BN09 R14](BN09_R14/README_FI.md) | Tehtävien vaihtelu ilman verkon nollaamista |
| [NC10 Mega](Ghost_NN_Integrated_1.1_NC10_Mega/README_NC10_MEGA.md) | Suuren verkon aktiivisuus ja neurokemia |
| [Unified Core 1.7](Ghost_Unified_Core_1.7_Qwen) | Aiempi integrointikoe, johon sisältyy Qwen-liitäntä |
| [Academy 06](Ghost_Academy_06_Mega500K) | Kielellinen harjoittelu |
| [Neural Academy 2.12](Ghost_Neural_Academy_2.12) | Muisti ja unohtaminen |
| [Merkitys 37](Ghost_Merkitys_37_R1) | Synapsien palautuminen |

## Erilliset sivuprojektit

- [Android AI Engine R24.3](Android_AI_Engine_R24_3) tutkii puhelimessa toimivaa käyttöliittymää ja hahmoa. Mukana on myös [R2-työkalut](Android_AI_Engine_R2).
- [WorkBee R3](WorkBee_R3/README_R3_FI.md) on paikallinen työkalu ohjelmointitehtäviin ja projektihistorian hallintaan.

Kansiot ovat erillisiä kehitysversioita. Osa kokeista edellyttää aiempia harjoitusaineistoja tai erikseen hankittavia malleja. Yksityisiä muistitietokantoja, laiteasetuksia, mallipainoja ja ajolokeja ei ole mukana. Alkuperäisten ohjeiden viittaukset tulostiedostoihin koskevat paikallisia ajoja.

## Open Research Archive R1 — tutkimusaineisto / research archive

[Suomi / English: Open Research Archive R1](Open_Research_Archive_R1/README.md) kokoaa tietosuojatarkastetun teknisen tutkimusosajulkaisun varhaisista Ghost- ja Micro Ghost -versioista NSP–NSI-R1:een. Mukana on onnistuneita, epäonnistuneita ja keskeneräisiä kokeita, varmennettuja raakadataosajoukkoja, lähdekoodia ja tutkimusäänitteitä. Täydellisen paikallisen aineiston julkaisurajaukset ja tarkistamatta jääneet väitteet on dokumentoitu. No historical commit is rewritten and no license is changed.

## Open Research Archive R2 — latest verified public research

- [Archive R2: bilingual study index, architecture, provenance and reproducibility notes](Open_Research_Archive_R2/README.md).
- [GPU-first R2 Full Tick: technical evidence and limitations (pinned revision)](https://github.com/tinorsn66-del/ghost/tree/94aa43e6d47bd7fd413f82944e4d7d3dfe80ff4f/Open_Research_Archive_R2/R2_FULL_TICK_UPDATE).

The full-tick supplement records 32 byte-exact CPU–Vulkan comparison cases on the 100-neuron reference network, plus one system no-dispatch STOP sentinel. It preserves FP32 weights and eligibility and FP64 chemical accounting. This does not establish task STOP, general learning, large-network throughput or energy efficiency. The sources and selected numerical data are public; some original local fixtures are not distributed, so the package is not standalone. Larger-scale and continuous-dynamics validation are separate stages.

Suomeksi: täydennys sisältää 32 bittitarkkaa CPU–Vulkan-vertailua sadan neuronin verkossa sekä yhden järjestelmän pysäytyskontrollin. Suuren verkon suorituskykyä ja energiatehokkuutta ei vielä osoiteta näillä kokeilla. Toistettavuuden rajaukset on kuvattu täydennyksen README-tiedostossa.

- [GPU-first R2 continuous dynamics: 4 × 1,000 plus one 100,000-tick continuation](Open_Research_Archive_R2/R2_CONTINUITY_UPDATE/README.md). Every full state matched on the 100-neuron CPU–Vulkan reference; 10 long-run checkpoint pairs matched. No 250M-slot run or energy advantage claimed.
