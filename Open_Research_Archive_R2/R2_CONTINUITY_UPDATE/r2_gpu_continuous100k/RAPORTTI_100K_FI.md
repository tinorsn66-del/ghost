# Ghost Dense Dual Core – GPU FIRST R2: 100 000 tikin varmennus
**Päivä 24.12.2026 — PASS rajatulle alkuperäisen 100 neuronin verkon kokeelle. Ei 250 miljoonan synapsin koetta.**

Tutkittava verkko on Micro Ghost EN-R1:n todellinen FP32-kopio (100 neuronia, 9 900 paikkaa, 800 dendriittihaaraa, 20 kemiallista kanavaa, 30 aluetta). Ei uusia mekanismeja, ei FP16:ta, ROCm:ää, topologiamuutoksia, opetusta tai tuotantopäivitystä. Käytössä aktiivinen oppiva historiallinen r0-l1-tila; neutraalia ärsykkeetöntä jatkoa. Aiemman 1 000 tikin todennetun ajon täydellinen GPU-tilapuskuri ja kanoninen CORE+EN-tila palautettiin sellaisenaan; 99 000 lisätikkiä jatkettiin yhtenäisesti ilman mallin nollausta. Verkon alkuperäinen kello 102301–202300, tutkimusordinaalit 1–100000.

## Todellinen tulos
- 100 000/100 000 tikkiä tarkastettu; jokaisessa bittitarkka CPU–Vulkan-vastaavuus koko kanonisessa v4-tilassa ja EN-raakatilassa, ei pelkkä tiivistevertailu. Kaikki 99 000 lisätikkiä läpäisivät vertailun. Prosessi päättyi exit0 / VK_COMPLETE.
- 1 393 691 laukaisua koko jatkumossa (lisäajossa 1 379 691); viimeisillä 256 tikillä 3 437. Aktiivisuus säilyi; ei todistetta tehtäväoppimisesta tai sisällöllisestä muistista.
- Jokainen kymmenestä 10 000 tikin välein tallennetusta checkpointista: 182 114 B kanoninen CORE ja 73 424 B EN CPU/GPU-identtisiä; 599 928 B GPU-raakapuskurit mukana. Alkuperäinen v4-tallennus/palautus tarkastettu checkpointissa. Varsinainen GPU-prosessin palautus jo tehty 1000 tikin paketissa t500→564 sekä tämän ajon alussa t1000→100000. Uutta erillistä t100000:n jälkeistä palautusajoa ei tehty.
- Sama GPU-shaderien bittisisältö kuin edellisessä 1000 tikin tutkimuksessa. Ainoat lisäykset mittausohjelmaan resurssivahti ja tallennusaikataulu. Kaikki alkuperäiset 16 lähdetilatiedostoa SHA256-vertailussa ennallaan. Aiemmat ZIP-paketit ennallaan.
- Ei poikkeamia, STOP- tai resurssirajanylityksiä 990 resurssinäytteessä. Käytettävissä oleva RAM min 4 766 116 KiB (4,55 GiB), swap-vapaus min 53,1435 %, swap-out-lisäys 0 sivua; GPU max 47,0 °C, CPU max 47,125 °C, levyvapaus min 539 632 844 800 B.
- Todellinen AMD BC-250 RADV GFX1013, Vulkan, jaettu 599 936 B allokaatio, memoryType3 / heap1 / flags 0x7 (DEVICE_LOCAL+HOST_VISIBLE+HOST_COHERENT). Prosessin maxRSS 40 728 KiB (~39,77 MiB); ei suuren allokaation mittausta eikä energiavertailua.
- 99k lisäajon mitattu GPU-komentojen lähetys+odotus keskimäärin 7,071914 ms/tikki; CPU-alkuperäinen 0,110434 ms/tikki; täydellinen vertailu 6,838249 ms/tikki. Ajo kesti noin 30 min 40 s myös tarkastuksineen. Tämä pieni GPU-toteutus on CPU:ta hitaampi; tulos ei ole suurverkon läpäisy- tai nopeuslupaus.

## Rajaukset ja seuraava portti
Yksi pitkä aktiivinen oppiva lähtötila; riippumattoman hiljaisen lukitun 100k ajon varmennusta ei tässä tehty. Aiempi 1000 tikin paneeli sisältää myös hiljaisen lukitun/oppivan ja aktiivisen lukitun reitin. Tämä ei osoita uusien tehtävien oppimista, biologista vastaavuutta, P4–P6 läpäisyä tai tuotantovalmiutta. STOP-tiedosto tarkistettiin jokaisella tikillä mutta STOPia ei tässä ajossa aktivoitu; aito sentinel-testitulos erillisessä full-tick-paketissa. Seuraava erillinen vaihe on skaalautuvuus- ja palautusportti: 250M paikkaa, 100k neuronia; nykyiset kuusi 32-bittistä W/E/ROUTE/IX/OUT_W/OUT_E-taulukkoa yksin 6,0 GB, yli nykyisen yhden Vulkan-storage-puskurin rajan. Häviötön pysyvä 11 B/slot ei tarkoita 11 B koko GPU-ajonaikaista tilaa. Tarvitaan rajattu chunking, todelliset coherent-heap budjetit, allocation/range-rajat, täsmällinen reititys ja alkuperäisen kertymäjärjestyksen säilytys. Ei uusia suuriakaan allokaatioita ennen erillisiä portteja. 500M siirretty myöhemmäksi. Sarjallisen EN:n optimointi vasta täsmällisen vertailun avulla.

## Toistaminen
ZIP:n tutkimushaarat säilyttävät suhteelliset polut. Aja pitkähaaran `python3 verify_100k.py` tarkistaaksesi kaikki alkuperäiset mittausrivit, peräkkäiset kellot, resurssinäytteet ja checkpoint-parit. `summary_100k.json` sisältää laskettujen tulosten lisäksi kaikkien kymmenen tallennuspisteen SHA256:t. Mukana on käytetty SPIR-V, CPU/GPU-vertaimen lähdekoodi, shaderien edellisen vaiheen lähdekoodi, alkuperäinen lukittu tutkimusprotokolla ja aloituscheckpoint. Bazziten isäntäympäristössä käytetty kääntäjä ja shader-työkalut dokumentoitu aiemman full-tick-haaran build.sh:ssa. Ajokomento oli:
```bash
cd r2_gpu_continuous100k
bash preflight.sh long-active
p="$PWD/../r2_gpu_continuous1000/checkpoints/r0-l1-t1000-gpu"
host-spawn --no-pty env VK_DRIVER_FILES=/usr/share/vulkan/icd.d/radeon_icd.x86_64.json timeout 2400s "$PWD/build/vulkan_continuous" "$PWD/build" "$p.buf" "$p.bin" "$p.en" "$PWD/checkpoints/r0-l1-long" "$PWD/STOP" 99000 1 1000
```
Älä toista tähän samaan hakemistoon, sillä ajon tiedostot ylikirjoittuvat. Käytä erillistä kopiohakemistoa ja ajon resurssivahteja. Ei käynnistystä pelkästään raportin lukemiseksi. Vanhojen tutkimuspakettien tarkisteet: logs/prior_zips_after.sha256.
