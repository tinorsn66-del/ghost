# Ghost Dense Dual Core – Historical GPU Baseline R1
24.12.2026 · Bazzite · vain historiallinen aineisto, ei GPU-ajoja

## 1. Alkuperäiset 10.12.2026 kokeet
Lähteet evidence/Lataukset/neural_test_05.txt (21:55) ja neural_test_06.txt
(22:10), vastaavat GFX1013_Research/Neural_Test C++-lähteet. Molemmat RustiCL
AMD BC-250 radeonsi gfx1013, 2M neuronia, 400M paikkaa, 8 × 250k neuronin lohkoa,
50M synapsipaikkaa/lohko. Samana päivänä erillisessä laitteistolokissa 38/40
CU aktiivisina ja reititettyinä, amdgpu ilmoitti 24; kyse ei ole samanaikaisesta
mittauksesta juuri laskentaytimessä. 6 CPU-ydintä/12 säiettä.

| Mittari | FP32 Test05 | FP16 painot Test06 | FP16 stokastinen Test07 |
|---|---:|---:|---:|
| ilmoitettu synapsipaikkaa/s | 2 157 720 000 | 2 296 200 000 | 2 297 700 000 |
| laskettu tick/s | 5.394296 | 5.740506 | 5.744243 |
| ms/tick | 185.3810 | 174.2007 | 174.0873 |
| nimetyt GPU-puskurit MiB | 3067.02 | 2304.08 | 2304.08 |
| näyte: muuttuneet painot / 25 600 | 25 581 | 479 | 25 213 |
| näyte: keskimääräinen painomuutos | 0.000772896 | 0.0000012122 | 0.000774222 |
| näytereferenssi tila/painovirhe | 0/0 | 2.98023e−8/3.05176e−5 | 0/0 |

Taulukko perustuu kolmeen 100 tikin vaiheeseen (lepo, ärsyke, lepo), vaiheiden
sekuntien summasta laskettu uudelleen. Käyttäjän 5.394/5.741 tick/s ja
185.4/174.2 ms vastaavat pyöristämällä lokia. FP16 nopeutui
6.418 %, puskurit pienenivät
24.876 %. FP16 viittaa painosäilytykseen,
ei koko laskennan FP16-muotoon: tilat FP32, linkit uint32. Viitevirhe
on näyte 8 askeleelta; ei täydellinen koko verkon bitintarkkuustesti.
Synapseja/s tarkoittaa tiheän askeleen paikkamäärää × tikit/s,
ei kaikkia erillisiä käskyjä, FLOPS:ia tai todellisia impulsseja.
GPU BUFFER on lähdekoodin laskema nimettyjen taulukkojen summa, ei VRAM:n,
GTT:n tai prosessin kokonaiskäyttö. FP32: N×1608 B; FP16 N×1208 B.
Loki ilmoitti OpenCL GLOBAL MEMORY 12534.8 MiB ja MAX ALLOCATION 829.707 MiB,
jotka ovat eri mittareita kuin puskurisumma.

**Keskeinen negatiivinen tulos**: lähimmän FP16-painopyöristyksen näennäinen
nopeushyöty hävitti lähes kaikki näytepainomuutokset (479 vs 25 581).
Test07:n stokastinen pyöristys palautti 25 213 muutosta samassa
mittakaavassa ja säilytti nopeuden. Ei automaattista hyväksyntää
nykyiseen Micro/Dense Dual Core -laskentaan tai oikeellisuutta muuttavaa
tarkkuuden vaihtoa. Nämä ovat eri mallin historiallisia kokeita.
Varhaisempi skaalautuvuus Test01–04: 2M/20M/100M/200M synapsipaikkaa
5.67588/5.03417/5.0765/4.06088 Gsyn/s, ei lineaarista skaalautuvuutta.

## 2. 22.12.2026 Mega 0.12 → 0.12.1
Alkuperäiset lokit evidence/Lataukset/Mega012/trial-isu6zvyr ja
Mega0121/trial-2rbi8vcn. 3M neuronia, 600M synapsipaikkaa,
12 × 250k, 50M paikkaa/lohko; 3 000 kemiallista aluetta, SIM_DT=0.1
(laskentamallin aika, ei seinäkello). Graafimatriisi sisältää tarkalleen
600M linkkiä, puoliskojen väliset määrät 150 026 794 ja 149 964 437,
noin puolet kokonaisverkosta. Yhteinen verkko, ei kaksi erillistä GPU:ta.
PLASTICITY OFF (base.log), REWARD GATED 200/200 EDGES (plastic.log).
Molemmissa sampled ref STATE/CONTROL/WEIGHT/TRACE MAX ERROR=0,
CHECKPOINT_RESTORED cycle=559175. Base tallensi ja latasi cycle561799,
TRIAL_DONE cycle562311. Eri kuin hyväksytty 2 000 rivin Genesis R4
checkpoint cycle850881: tiloja tai käyttömuistimääriä ei saa yhdistää.

**Olennainen oikaisu**: 10.71 GiB on 10968.1 MiB / 1024, RustiCL:n
CL_DEVICE_GLOBAL_MEM_SIZE -ilmoittama käytettävissä olevan laitemuistin
ominaisuus. Se EI ole mitattu puskurin tai ajon kokonaismuistinkäyttö.
MAX ALLOCATION 1206.04 MiB. Mega0121 soft-moodin lähdekoodissa näkyvien
clCreateBuffer-pyyntöjen summa 3 780 252 000 B ≈ 3.52 GiB:
3.6 GB linkit ja FP16-painot, 60 MB viisi FP32 N-taulukkoa,
120 MB 20 FP16-reseptoria/neuron, 240 kB pitoisuudet ja 12 kB alueoffset.
Trace-taulukot vain mode==5, tässä soft mode==1. Summa ei sisällä
ajurin varausta, GPU/CPU:n tilapäistä kopiota, muuta ohjelmaa, GTT:tä
tai muistialueen käyttöasteita. Koneen tämänhetkistä kapasiteettia ei mitattu tässä.

0.12 plastic.log: ensimmäisen STATUS-rivin jälkeen amdgpu:
"The CS has cancelled because the context is lost. This context is guilty of a hard recovery."
Tarkka juurisyy avoin. 0.12.1 lähdekoodi 470–490: clFinish ennen päivitystä,
250k kohdeneuronia × 4 paikkaa / learn07-pyyntö, 50 erää/lohko ×12, clFinish
jokaisen jälkeen, usleep(250) lohkojen välissä, swap ja tick vasta päivitysten
jälkeen. Todellisessa myöhemmässä lokissa BATCH_BEGIN, BLOCK_UPDATED,
UPDATE_BEGIN, RELOAD_OK ja TRIAL_DONE. README:n alkuperäinen
"GPU-ajoa ei varmennettu" on julkaisuhetken varaus; myöhemmät paikalliset
lokit todistavat tämän yksittäisen GPU-ajon valmistumisen.
Vertailuhaara käytti aiemman 0.12:n onnistunutta lokia ja tulosta
(source base_reused_from). 0.12.1:n onnistunut ajo ei yksin osoita
ajuriongelman täsmällistä syytä tai että kaikki suuret ajot ovat vakaita.
Samassa lähtötilassa 15/16 tehtävää sekä lukitussa että oppivassa haarassa
ennen ja jälkeen; 82 647 856 painoa muuttui; ei tarkkuuden kasvua.
Alkuperäinen input SHA on tulosraportissa ilmoitettu muuttumattomaksi,
ei rehashattu gigatavujen tilaa tämän auditoinnin aikana.

## 3. CPU, Vulkan ja RustiCL
8.12. CPU AVX2/FMA/OpenMP viisi toistoa: 6c/12t
139.47–153.84 GFLOPS;
8c/16t 171.05–204.93 GFLOPS,
testit nollavirheitä. Vulkan FP32 FMA (16 777 216 elementtiä) 5898.91 GFLOPS.
RustiCL FP32 FMA lokit mukana, eri ajastukset ja toteutukset. Ärsykeverkon
identtisen CPU/GPU-kokonaismallin nopeussuhdetta ei johdeta näistä.
9.12. 10 sekunnin synkronoitu testi samalla fyysisellä GPU:lla:
Vulkan yksin 10.407565 TFLOPS, RustiCL yksin 8.559440 TFLOPS;
yhdessä Vulkan 5.991479 + RustiCL 5.990620 = 11.982099 TFLOPS.
Kummankin benchmarkin oma tarkistus PASS ja virheitä 0.
Skriptissä READY-tiedot, yhteinen monotonic start -tiedosto, erilliset
prosessit ja 100 s timeout. Ei todiste natiivista yhteisestä verkosta,
nollakopio-IPC:stä, erillisistä CU-resursseista tai jaetusta laskentatilasta.
Toinen loki sisältää CPU+GPU-aikaisia testejä, Vulkan+RustiCL 11.821468
TFLOPS; CPU-baseline 167.04 GFLOPS, samalla GPU-aikana esimerkkitoistot
191.99 ja147.56 GFLOPS vaihtelivat. Ei yksinkertaista nopeuksien yhteenlaskua.
Kaikki luvut ovat kontrolloitujen FMA-kernelien, eivät neuronien, tuloksia.

## 4. Siirrettävät tekniset opit – ei Megan mallin siirtämistä
1. Pidä uint-indeksit, painot ja tilat erillisinä taulukoina; raportoi
   nimettyjen puskurien tavut, yksittäisen allokaation rajat, todellinen
   VRAM/GTT/RAM sekä ajurivaraus erikseen. Ei kapasiteetin kaksoislaskentaa.
2. Kohdeneuronien lohkotus 250k tai uusi empiirinen pieni eräkoko,
   yhteinen vanha tila ja sama uusi tila, eksplisiittiset valmistumisrajat.
   Älä muuta summauksen järjestystä; todenna FP32 bit-tarkasti jokainen
   päivitysvaihe. Käytä jo tehtyä diagnostic correctly-rounded FP32
   -divisiofixturea, älä muuta sitä tai päättele FMA-luvuista parityä.
3. Erilliset Vulkan/RustiCL-käynnistykset jakavat saman laitteiston.
   Yksi yhteinen tick-kommitointi, eksplisiittiset buffer-omistukset,
   ei kaksoispäivitystä, ei automaattista fallbackia kesken tikin.
   Mahdollista kaksijakoa testataan vain pienissä kopioissa myöhemmin.
4. Suojaa checkpoint täydellä tilalla, version/tick-metatiedoilla,
   semanttisella validoinnilla sekä hashilla. STOP ja rollback turvalliseen
   commitoituun rajaan. Kirjaa epäonnistunut dispatch erikseen, älä
   poista virhelokeja tai pidennä ajurin timeoutia kokeen vuoksi.
5. Oppimisen oikeellisuus ennen muistia tai vauhtia. FP16:n historiallinen
   vähäinen painomuutos on konkreettinen vastanäyttö suorituskykyoptimoinnin
   automaattiselle hyväksymiselle. Ei uuden mallin käyttöönottoa.
6. Rayn uusi R2-tavoite 100 000 neuronia ja 250M synapsia tarkoittaa
   keskimäärin 2500 synapsia/neuron, 12.5-kertaisesti Mega:n 200 verrattuna.
   Historiallinen FP32 2.15772 Gsyn/s jaettuna 250M:lla = 8.63088 tick/s
   vain aritmeettisena laskelmana. Ei realistinen suorituskykyennuste:
   topologia, mallin laskenta, kemia, muisti, rytmi ja oppiminen eroavat.
   500M siirretty myöhemmäksi. Ei laajaa ajoa tai muutosta tässä auditoinnissa.

Ei alkuperäisten tiedostojen muutoksia, ei uusia ajureita, GPU-kuormia,
verkkoajoja tai ulkoista liikennettä. Mega arkistossa. Käyttökelpoinen
periaate ei tarkoita lähdekoodin tai identiteetin tuomista Micro Ghostiin.

## 5. Todentaminen
SOURCE_SHA256.tsv: paikallisten alkuperäisten tiedostojen ja kopioiden
SHA256, koko ja mtime. RECALCULATED.json: vaiheiden ajoista lasketut
määrät ja graafimatriisin summa. Evidence sisältää pienet alkuperäiset
lähdetiedostot ja lokit. Kaikki lähde- ja kopiohashit täsmäävät.
Ei gigatavujen checkpointteja, henkilötietoja tai identiteettimuistoja.
