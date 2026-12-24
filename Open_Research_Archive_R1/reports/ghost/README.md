# Ghost AI: historical large-network research archive / historiallisen suurverkon tutkimusarkisto

## Suomeksi

Tämä on tekninen, yksityisyystarkastettu osajulkaisu. Se ei sisällä tutkimukseen liittymättömiä henkilökohtaisia tietoja. Alkuperäisiä verkkoja, tiloja, koodia tai repositoriohistoriaa ei muutettu tämän arkistointivaiheen aikana. Tutkimussarjojen kaikki vaiheet eivät ole toistettavissa tästä osajulkaisusta; alkuperäiset lokit, binääriset tilat, ulkoiset mallipainot, seka-aineistot, arkistojen sisäiset arkistot ja vahvistamattomat tiedostot on jätetty julkaisematta. Lisenssiä ei muuteta.

### Kehityshistoria

| Sarja | Arkiston kattavuus | Tulosten status |
|---|---|---|
| Varhaiset Ghost AI -sovellus-/palautusversiot | Inventaario, seka-aineistot jätetty julkaisematta | Ei varmennettu |
| Ghost 2.0 Neural Core 0.1–0.9 | Valikoitu laskentaydin, testit ja tekniset kuvaukset | Alkuperäisiä testejä ei ajettu uudelleen |
| Ghost NN Integrated 0.1–1.1 (NC01–NC10) | Valikoitu lähdekoodi, tutkimusparametrit, raportit; NC09/NC10 mittausrivien uudelleenanalyysi | NC09/NC10: ei tarkkuusetua, kaikki NC10:n vaikeiden tapausten parivaste-erot keskimäärin negatiivisia |
| Unified Core, Neural Academy, Merkitys -sarjat | Valikoitu tekninen koodi, kaikki kokeet eivät ole mukana | Ei itsenäisesti varmennettu |
| Ghost 2.0 Neural Core 0.10–0.10.2 Mega, 0.11 | Valikoitu koodi ja suunnitelmat; 0.10.2:n neljä pakattua alkuperäistä numeerista frame-aineistoa | Molemmat riippumattomat 0.10.2:n testit jäivät lukitusta hyväksymisrajasta; ulkoisen luokittimen tulokset eivät osoita natiivia oppimista |
| Mega 0.12 → 0.12.1 | Lähdekoodin tekninen osajulkaisu, alkuperäinen kuvaus sekä 64 poimittua PROBE-mittausriviä ja kahden paikallisen polkukentän osalta siistitty tulos | 0.12 keskeytyi GPU-ajurivirheeseen alkuperäisen raportin mukaan; 0.12.1:ssa kumpikin haara 15/16 ennen ja jälkeen; marginaaliero positiivinen, ei yleistämisnäyttöä |

### Varmennetut numerot

- NC09: neljä ajoa, 24 uusintamittausta; parittainen tarkkuusero 0, marginaaliero −0,0000196667.
- NC10: 24 ajoa, 240 uusintamittausta; kaikilla viidellä opetusehdolla tarkkuusero 0 ja vaikeiden kokeiden keskimääräinen marginaaliero negatiivinen. Numeerisesti läpäisty ajo ei tarkoita oppimisportin läpäisyä.
- Mega 0.10.2: 2 × 257 framea kummassakin replikassa, 6000 mitattua arvoa/frame. Alkuperäisen raportin kaikki neljä mittaritietuetta (myös permutaatiot, vertailut, sekaannusmatriisit) toistettiin raakadatasta täsmälleen. Oikean puoliskon ensisijainen tarkkuus 27/96 ja 25/96. Koko verkon toissijainen 30/96 ja 25/96. Neljästä luokasta sattumataso 25 %. Molemmat ensisijaiset portit epäonnistuivat.
- Mega 0.12.1: 64 raakaa PROBE-riviä. Molempien haarojen ennen/jälkeen tarkkuus 15/16. Oppivan haaran marginaalin muutos noin 1,94e−6, vertailun 6,36e−7; erotus 1,305326376e−6. Painomuutosten lukumäärää ei laskettu uudelleen binäärisistä tallenteista. Yksi siemen ja ennalta määrätty pari eivät osoita yleistämistä.

### Toistaminen ja alkuperä

Avaa kunkin version alkuperäiset tekniset README-tiedostot. Alkuperäisissä kokeissa käytettiin Bazzite/Linux, AMD BC-250, C++ (_Float16), OpenCL/Rusticl FP16 ja Python 3.11+. Toteutetun numeerisen uudelleenanalyysin voi ajaa Pythonilla ja NumPyllä: `OPENBLAS_NUM_THREADS=1 python3 verify_mega_readout.py`. Verkon raskasta alkuperäisajoa ei tehty uudelleen. Tarkistussummat: `sha256sum -c SHA256SUMS`. Gzip-tiedostot ovat alkuperäisiä frame-json-tietoja häviöttömästi pakattuna; alkuperäinen ja pakattu SHA-256 on lisämanifestissa. Raakapoiminnat ovat vain tarkasti jäsennettyjä numeerisia rivejä, eivät täydellisiä stdout-lokeja.

Tekijyys: Ghost AI -projektin ylläpitäjä johti tutkimuksen tavoitteita ja hyväksymisrajoja; OpenAI:n tekoälyavustajia käytettiin tutkimuskoodin, kokeiden, dokumentoinnin ja varmennuksen tukena. Tuloksista ei päätellä tietoisuutta, tunteita tai itsenäistä semanttista oppimista.

## English

This is a privacy-reviewed technical **partial release** of the historical large-network research. Original networks, source code and learned states were not modified by archival work. Earlier applications and mixed restoration bundles are inventoried only; selected technical code and documentation cover the Ghost 2.0 Neural Core, Integrated NC01–NC10, Unified Core, Neural Academy and Merkitys experimental series. Mega 0.10.2 includes four complete losslessly compressed numerical frame datasets; Mega 0.12.1 includes 64 original numeric probe records and a report with two local filesystem paths removed.

NC09/NC10 numerical replay fields were independently checked against 264 raw records: no paired accuracy improvement, negative paired mean hard-case margins in NC10. The Mega 0.10.2 pooled external readout was independently recomputed from numerical frames: primary right hemisphere 27/96 and 25/96, both failed the locked gate; secondary whole network 30/96 and 25/96. All four report metric records matched exactly. Mega 0.12.1 had 15/16 correct per arm before and after, and a positive learning-vs-control margin change difference (approximately 1.3053e−6); weight change counts were not recalculated, and one seed does not prove generalization. Other historical numerical claims are not independently verified. Hypotheses, biological analogies, and external readouts are not proof of consciousness, emotion or native semantic learning.

Reproduce the readout with `OPENBLAS_NUM_THREADS=1 python3 verify_mega_readout.py` (Python + NumPy). Original experiments used Bazzite Linux, AMD BC-250, g++/_Float16, OpenCL/Rusticl FP16, and Python 3.11+. See original technical READMEs for individual commands; GPU/large checkpoints withheld, therefore some native experiments cannot be rerun from this tranche alone. Verify `sha256sum -c SHA256SUMS`.

Authorship: project maintainer directed research and acceptance criteria; OpenAI AI assistants assisted with implementation, execution, documentation and verification. No change to repository license is made.

### Inventory and exclusions / inventaario ja poissulut

- `PUBLISHED_FILES.csv`: exact-byte first-pass source/data copies, supplemented by `SUPPLEMENTAL_PROVENANCE.csv`.
- `RESEARCH_INVENTORY.csv` and `LARGE_FILE_HOLDS.csv`: counts and sizes of all initial enumerated records and held large items, including duplicates. Not unique physical disk usage. Supplemental curated records may originally appear held, since they were separately reviewed.
- `ARCHIVE_SUMMARY.json`: first-pass counts. Final public checksums in `SHA256SUMS`.
- 525 external archive containers: their member paths enumerated; 879 candidate member contents checked; 344 nested archive members withheld. No original archive containers, opaque binaries, third-party model/package material, personal media or mixed legacy/restoration data are included. Unreviewed material is not claimed to be safe. Raw traces with uncertain fields were withheld rather than automatically redacted. This archive is not the entirety of the local research holdings.
