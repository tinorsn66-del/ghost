# GHOST DENSE DUAL CORE R1 – P0
**Kartoitus tehty. 100k rakentamisen resurssiportti EI LÄPÄISE.** Lähteet ja todelliset tilat säilytetty. Ei Mega- tai Micro-verkon muuttamista. P1 sallitaan ainoastaan pieninä erillisinä laskentakokeina.

## Topologia ja nykyinen lähde
Tavoite 500 miljoonaa suunnattua synapsipaikkaa, 2 × 50 000 neuronia, lähdeneuronia kohti 4500 omaan puoliskoon, 500 toiseen. Sisäiset 225m/puoli, ristikkäiset 25m/suunta. Ei itsekaaria eikä duplikaatteja. Kohteiden kasvava globaali järjestys säilyttää deterministisen kumulatiivisen FP32-päivitysjärjestyksen. Yhtenäinen aikajana: edellisen tikin impulssit kummastakin puolesta, signaalien välitys, solujen päivitys, vapautuminen, plastisuus ja diffuusio/vaimennus, seuraavan tikin barriääri. Rinnakkaistaminen ei saa muuttaa summien järjestystä huomaamatta. Tämä on suunnitelma, ei 100k-toteutus.

R09 (BioNeuron/BN09_R09/src/scale.h, scale_common.c, scale_kernel.c) jo toteuttaa 16B wide ja 12B lossless packed. 12B: kaksi FP32 ja 28-bittinen kohde + 3 dendriitti + 1 E/I. Lähde implisiittinen järjestetyssä lähderivissä. 100k kohteeseen riittää 17 bittiä; 8B ehdotus sisältää FP16 w/e ja 21 reittibittiä sekä 11 varabittiä. Ei poista synapsipaikkoja. F=5000 ylittää SCALE_MAX_FANOUT=200. Nykyinen scale_reset käyttää yhteisiä rengassiirtoja, ei haluttua kahden puoliskon rakennetta; alkuperäistä alustusta ei voi krediitin/task-apuna kopioida, erillinen neutraali topologiakoodi tarvitaan. N=100000 on nykyisen sallitun neuronimäärän yläraja, ei todistettu kapasiteetti.

Neural_Repair_R1/accepted/engine/src sisältää hyväksytyt ohjelmointikorjaukset, ei tuotantohyväksyntää. P4 ei täyttynyt. R16:n erillisen oppijan checkpoint v5 ei ole sama kuin R4.1/R15 v4. EN_R1/engine/src perustuu korjauskandidaattiin ja lisää R3-mittarit sekä EN hookit; EN täydentää 5 natiivia kanavaa 15 lisäkanavalla. Ei yhteensulautuksen tai uuden oppimissäännön hyväksyntää; baseline .035/.985 käytetään P1:n tarkkuusdiagnostiikassa.

## Mitattu ABI ja muisti
abi.csv: BNCell 248, SSynapse 16, PSynapse 12, SNet 160, ENFast 132, ENPeptide 104, ENEndocrine 96, ENLedger 44320, ENState 73416 tavua. Jälkimmäinen vain N100/r30. ENState:n skaalausarvio sisältää 236 B per solu, 96 B per kemiallinen alue, per-source provenance 340 B per solu tai alue (20 × (8 B tapahtumalaskuri + 8 B massa +1 B first)), ja 2736 B kiinteää. Core 256 B/solu (248+4 pretrace+4 Ca), kenttä80 B/alue; scratch69 B/solu (drive/input/plastic/prev) +244 B/alue. EN scratch vähintään 80 B/solu native_per_cell +16 B/alue summat. Arviot eivät ole RSS-mittauksia; eivät sisällä allokaattori-/OS-, mahdollisia työskentelykopioita, historiakokoelmia, GPU:n puskuria/siirtoa tai tile-laskennan työtilaa.

30 aluetta säilyttäisi alkuperäisen lukumäärän, mutta alueiden fysiologinen keskiarvo ja diffuusio muuttuisivat valtavasti. Tiheyden säilytys tuottaa 30 000 aluetta; tätä ei päätetä ilman erillistä mallivarmennusta. Molemmat laskettu memory_estimates.csv. Kun R=30000:

| layout | slot payload (GB) | minimaalinen runtime (GB / GiB) | kaksi runtimea (GB) |
|---|---:|---:|---:|
| 8B |4,000|4,121 / 3,838|8,243|
| 12B |6,000|6,121 / 5,701|12,243|
| 16B |8,000|8,121 / 7,564|16,243|

Uuden suoratoistettavan tiiviin checkpointin optimistinen arvio 4,113/6,113/8,113 GB. Vanhan v4:n 14 byte/slot looginen sarjallistus kuluttaisi yksin 7 GB ja 1 MiB LIMIT estää tallentamisen jo paljon aikaisemmin. Legacy encode varaa koko puskurin ja load varaa tiedoston sekä uuden tilan; skaalaus edellyttää paloiteltua, eheystarkistettua, versioitua atomista tallennusta, etukäteisvalidointia ja virhepalautumia. Älä korvaa vanhaa schemaa. Tarvitaan myös EN-sidecarin kaikki tilat ja checkpointista palautettu sama seuraava tick; alkuperäinen sidecar on ABI-dependent raakastruktuuri hashillä, ei siirrettävä vNext.

Tämänhetkisessä Bazziten mittauksessa n. 9,42 GiB RAM /3,4 GiB MemAvailable, swap ~3,8 GiB käytössä /~0,94 GiB vapaana, GPU raportoitu 6 GiB VRAM (≈4,31 GiB vapaana). Jaettu BC250-muisti: VRAM:n ja RAM:n suora summa ei ole turvallinen kapasiteettilaskenta. SSD ≈503 GiB vapaana. Minimaalinen 8B runtime 3,838 GiB ylittää nykyisen vapaan RAM:n ilman kopioita tai marginaalia; 1,25× runtime +1GiB =5,80 GiB, ja swap-free <50%. **Ei allokoida.** Yksittäistäkään 500m-verkon käynnistystä ei tehty. Näiden arvojen muuttuessa portti tarkistettava uudestaan, myös työskentelykopioiden tarpeet huomioiden.

## Porttauksen riippuvuudet
- scale.h: F<=200, N<=100000, packed12 toimii vain BN_PACKED-käännöksessä; nykyinen kurssi ja kaikki interventio/codec suorat syn-osoitteet vaativat layout-abstraktion.
- scale_common.c: r=N*3/10; sorted unique target; no self; size_t-kertolaskut ja uint64 rollup. 500m mahtuu u32-indeksiin, mutta 4–8GB byte offset ei mahdu u32; kaikki pituudet, offsetit, checksum/IO, tick-/spike-laskurit tarkistettava 64-bittisiksi. Vanhat stats unsigned voivat ylivuotaa.
- course.c: N100,F99, aistit 0..35, konteksti 36..38, kontakti39, päätöspoolit60..99 ovat ainoat säilytettävät ulkoisen IO:n roolit. Ei kasvateta ohjelmoituja rooleja, ei vaihdeta vastausoraakkeliin eikä ohjata muita neuroneita tehtäväluokituksella. STOP=3, WAIT=-1; myös erillinen järjestelmän keskeytys testattava. Alustuksen tehtäväaluepainot eivät ole automaattinen hyväksytty 100k topologia.
- EN_R1/engine/en_model.h/c: 100/30/130 kiinteät taulukot ja assert; en_init/loops, src100+r, native_per_cell[100][20], aluekohtaiset summat ja i<36 aisti-input, globaalit en_state/en_dispatch ja ledger. Dynaaminen dimensionointi, turvallinen allokointi, zero-area handling ja deterministinen alueaggregointi pakollisia. Kemia, reseptorit, 20 kanavaa ja EN kaikki mekanismit säilytettävä; 30 vs30000 alueen fysiologia erikseen.
- r15_causal_driver.c: v4 codec N/F/packed==0, 1MiB LIMIT, direct syn loop; legacy trace.unique[N], uint32 counts, checkpoint semanttiset tarkistukset, valid_control ja STOP. Tilan aikajana ja kaikki tallennuskentät säilytettävä. Scratch on osaksi serialisoitu juuri täydellisen tilapalautuksen vuoksi.
- Historiallinen R09 10000/200/20 dense packed benchmark 0,984168 s /100 ticks (~9,84 ms/tick), eri ydin ja kuorma, ei 500m ennuste. 500m päivittäminen oppimistikillä on jo raskauden alaraja; mitattava muistiväylä/kuormitus pienin askelin eikä väitettävä lineaarista skaalausta. Minimi 4–6 GB slot-lukeminen per täysi plastisuustikki; kirjoitus ja reread lisää liikennettä.

P0:n lähdecheck ja ABI on toteutettu. P0:n resurssihyväksyntä on nimenomaisesti hylätty. P1: protokolla lukittu ennen kokeita; 8B ei ole lossless, FP32 laskenta + FP16 tallennus voi silti aiheuttaa pysyvää oppimisjäljen häviämistä tai stagnointia. P2 ei käynnisty tässä vaiheessa.
