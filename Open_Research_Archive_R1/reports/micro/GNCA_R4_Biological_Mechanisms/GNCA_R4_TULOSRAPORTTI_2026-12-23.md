# GNCA R4 – Biological Mechanisms
## R4.0 ja R4.1 – koeraportti 22.–23.12.2026

**Tutkimuksen tarkoitus:** selvittää, parantaako presynaptiseen kalsiumhistoriaan perustuva tilapäinen synaptinen fasilitaatio olemassa olevan Micro Ghostin toimintaa, ilman valmiiksi ohjelmoituja muistisisältöjä, vastauksia tai tavoiteltuja toimintakuvioita. Tutkimus erillisenä Bazziten hakemistona `~/Ghost_Micro_Lab/GNCA_R4_Biological_Mechanisms`. Alkuperäinen 100 neuronin, 9 900 synapsipaikan ja 20 neurokemiallisen kanavan verkko säilyy. P4–P6-rajoja ei muutettu. Uusia fysiologisia mekanismeja ei lisätty fasilitaation lisäksi. R17 ei ole aloitettu.

## 1. R4.0 – numeerinen lähtötilan varmistus

- Käännettiin erilliset FP32- ja täydempää FP64-tilaa käyttävät versiot, joissa alkuperäisten FP32-vakioiden arvot nostettiin täsmällisesti FP64:ään. Tavoitteena eristää laskentatarkkuus eikä muuttaa samalla parametrien fysiologista merkitystä. Kaikki 184 096 verrattua impulssimaskia olivat identtisiä: kuusi historiallista koko verkon jaksoa ×10 000 tikkiä, neljä R3:n rajattua 14 neuronin piiriä ×1024 ja ×30 000. Kymmenen FP32-lopputilaa täsmäsi vanhaan arkistoon tavu tavulta. 14 FP64-alkutilan käänteismuunnos oli täsmällinen, 28 ajon tilapalautus ja 16 tikin jatko tarkistettu. Tämä testasi lukittuja verkkoja, ei FP64-oppimista.
- Koko verkossa END:n FP32-jäännös oli 10 000 tikissä noin 3.21865e-6; FP64 noin 3.63e-13–5.08e-11. Neljän rajatun piirin END-jäännös oli FP64:llä 30 000 tikissä vain 5.9952e-15, mutta viiden tikin rytmi ja refraktaariajan arvo 2 säilyivät. Tarkkuuden lisääminen ei siis yksin poista epäjatkuvuutta.
- Natiivin kaavan `uint16_t(clip(3+2*m.effect[RECOVERY],1,5))` R3:ssa havaittu modulaatio -5.98e-7 antaa FP32:lla 2.9999988079 ja FP64:llä 2.999998804: molemmat katkaistaan 2:een, kun tarkka nolla antaa 3. Äärimmäisen pieni -1e-16 pyöristyy jo ennen muunnosta kolmeen molemmilla tarkkuuksilla. Lähimpään kokonaislukuun pyöristäminen tuottaisi kyseisessä R3-tilanteessa 3, mutta myös muuttaisi muiden raja-arvojen käytöstä. Sitä ei käytetty R4.1:n varsinaisessa vertailussa.
- Ajallinen lähtökohta on koodin alkuperäisen R01-dokumentaation nimenomainen **1 ms simuloitua aikaa/tikki**, mallinnusvalinta, ei reaaliaikainen ajoitus eikä mitattu biologinen kalibraatio. Nykyiset kemian puolittumisajat 20–1000 tikkiä, dendriitin lineaarisen vaimennuksen e-kertainen aikavakio 2.804 tikkiä, reseptorin 2499.5 tikkiä. Viiden tikin rytmi on mallin nimellistä 5 ms, ei todistettu biologinen 200 Hz oskillaatio.
- BC-250 Bazzite, kuusi tilaa, 60 mitattua 5000 tikin toistoa; jokainen täsmäsi vastaavaan mittaamattomaan täydelliseen tilaan. Mediaanit lukittu 17.292–21.739 µs/tikki (46–58× nimellinen reaaliaika), oppiminen 63.777–75.119 µs/tikki (13–16×). Ei GPU- tai biologisen ajan mittaus, ei muutoksia käyttöjärjestelmään.

**R4.0 johtopäätös:** nykyisen rytmin osatekijä on laskennan raja-arvoefekti. FP64 ei itsessään korjaa sitä. Ei vaihtoa tuotantolaskentaan; kaikki R4.1:n kontrolleissa alkuperäinen FP32 ja alkuperäiset soluyhtälöt.

## 2. R4.1 – toteutettu fysiologinen hypoteesi

Olkoon `c` presynaptisen hitaan fasilitaatiovasteen dimensionless tila välillä [0,1], yksi FP32-arvo per lähdeneuroni eli homogeeniset pääteterminaalit. Nimellisellä 1 ms askelajalla valittiin etukäteen havainnollinen tau=50 tikkiä: `c ← c * exp(-1/50)` ennen edellisen impulssin saapumista. Synapsin hetkellinen johtava vaikutus on alkuperäinen signed paino `w * (1+c)`, minkä jälkeen impulssin lähettäneellä neuronilla `c ← c+.5*(1-c)`. Vastaava havainnollinen vapautumistodennäköisyyden tulkinta `p0=.25`, `pmax=.50`, `p=.25+.25*c`. E/I-merkit ja nollapainoiset paikat säilyvät. Ensimmäinen erillinen impulssi Ca=0 on täsmälleen natiivi. Vahvistus 1–2. Paino ei muutu fasilitaatiosta suoraan; jos natiivi oppiminen on päällä, entinen oppimissääntö voi reagoida uusiin impulssisarjoihin.

Tämä on deterministinen vapautuksen odotusarvon ja hitaan sensorin approksimaatio. Ei mitattu Ca-pitoisuus, ei bouton-kohtaisia erilaisia parametreja, ei stokastisia vesikkelin vapautuksia, ei depressiota, ei resurssikatoa eikä uusia postsynaptisia ionivirtoja. Alkuperäisten 20 kentän endogeeninen vapautussääntö ennallaan. Biologinen peruste: Atluri & Regehr (1996) [PMID8795622](https://pubmed.ncbi.nlm.nih.gov/8795622/) ja Dittman ym. (2000) [PMID10662828](https://pubmed.ncbi.nlm.nih.gov/10662828/) raportoivat kokeellisia lyhytkestoisen fasilitaation aika-asteikkoja noin 100–200 ms tietyissä synapseissa. Jackman ym. (2016) [Nature](https://doi.org/10.1038/nature16507) osoittavat korkean affiniteetin synaptotagmiini-7:n roolin: residuaalinen kalsium yksin ei selitä koko mekanismia. Arvot eivät ole universaaleja eikä mallia sovitettu biologisiin mittauksiin. Yksityiskohtaiset lähteet `R4_1/biology/EVIDENCE_PROTOCOL.md`.

Kontrollit: OFF = muuttamaton natiivikäytös; SHAM = Ca päivittyy mutta vahvistus1; DYNAMIC = Ca ohjaa hetkellistä synaptista välitystä; TONIC = vakioinen vahvistus, Ca mitataan mutta ei ohjaa välitystä. Tonic kalibroitiin riippumattomilla ärsykkeillä/siemenillä: dynamiikka, piiloinformaatio ja myöhempi tehtävä 1.50101411 (171 lähdeimpulssia, painotettu absoluuttisella johtomassalla), alkuperäisen tehtäväkurssin TONIC erikseen eri kuuden kalibrointisiemenen harjoituskursseilla 1.86233713. Kaikki arvot lukittiin ennen arviointikokeita; suljetussa verkossa todellinen vaikutus voi erota, joten staattista vertailua ei kutsuta täydellisesti sovitetuksi joka tilassa.

### 2.1 Oikeellisuus ja kustannus

- 60 006 alkuperäisen kanonisen tilan per-tikki-tiivistettä (kuusi historiallista tilaa) täsmäsi OFF:iin ja SHAM:iin: 120 012 parivertailua sisältäen väliaikaiset muuttujat. Lisäksi 48 tavuvertailua täsmäsi. Vanha v1-tila avataan muuttamatta alkuperäistä ja uusi Ca aloitetaan 0:sta; v2 tallentaa kaiken muun lisäksi kaikki 100 Ca-arvoa ja mekanismin konfiguraation. Kuusi nollasta poikkeavaa Ca-tilaa palautettiin täsmälleen. 24 rikottua tilatiedostoa hylättiin tilaa muuttamatta. Todellisessa tehtäväajurissa palautus kesken päätösikkunan antoi 28 tikin identtisen jatkon lopputulokseen asti.
- Alkuperäinen signed +/-1.25 pulssi vastasi täysin mallia: toisella 5 tikin välin jälkeen +/-1.81552339, 20. tikillä +/-1.92248642, 200. tikillä +/-1.27626479. Muut johtovirrat nollia, lukitut painot/eligibility ennallaan. Kokeellinen tilakopio, ei vastauksia tai uutta toimintamallia.
- 72 suorituskykymittausta (6 tilaa ×4 moodia ×3 toistoa, 10 000 tikkiä). Pooled mediaani OFF20.549 µs/tikki, DYNAMIC21.130 (+2.82%), SHAM20.656, TONIC21.302 (tässä pelkkä tekninen 1.3 kerroin). Toistojen lopputilan tiivisteet identtisiä moodin sisällä. Kuormaa samanaikaisista tutkimuksista, siksi kuvaileva eikä tarkka laitteistotason yläraja.
- Täydellisen snapshotin koko 181 693 →182 110 B (+417 B, noin 0.23%). 400 B Ca (100 ×4), 17 B serialisoitu konfiguraatio. Mallin operatiivinen persistent-state 186 417 B ilman scratchia/allokaattoria. Homogeeninen lähdekohtainen malli välttää 39 600 B:n synapsikohtaisen Ca-taulun; ei väitetä vastaavuutta heterogeeniseen biologiseen terminaaliin.

## 3. Oppiminen ja alkuperäinen lukittu P4-kurssi

48 jatkuvaa kurssia (4 moodia ×2 oppimisehtoa ×6 siementä; 3456 tehtävää) + 6 erillistä kalibrointikurssia (144 tehtävää). Sama 24 tehtävän järjestys, 2 harjoitussykliä ja 1 lukittu arviointisykli, ei neuroverkon nollausta tehtävien välillä. 864 OFF-tehtävää toisti historialliset tulokset ja alku/lopputiivisteet täsmälleen; 864 SHAM-tehtävää vastasi OFF:n lähtöä, tuloksia ja painomuutoksia.

| Ehto | Oppiminen päällä onnistuneet /132 | Painot lukittuina /132 | Arviointisyklin oppinut impulssit/tikki | WAIT (oppinut) | Aikakatkaisut (oppinut) |
|---|---:|---:|---:|---:|---:|
| OFF |25|46|14.03|398|56|
| SHAM |25|46|14.03|398|56|
| DYNAMIC |14|52|14.72|688|85|
| TONIC |9|52|14.65|568|71|

**P4 hylätty kaikissa oppimishaaroissa.** Historiallinen lukittu 46/132, vähintään 66/132 tarvitaan +15 pp rajaan; kaikkien ratkaistavien perheiden ≥50%, mahdoton STOP≥60% ja vähintään 15 pp ratkaistavia suurempi sekä vähintään 4/6 siementä +10 pp. Dynaaminen 14/132 = −24.24 pp suhteessa 46/132, −28.79 pp omaan lukittuun 52/132. Tonic9/132. Kumpikaan fasilitaatiohaara ei läpäise P4:n ensimmäistäkään viidestä ehdosta oppineena. Ei P5/P6 eikä verkon kasvua. Lukitut dynamic/tonic molemmat 52, +4.55 pp; niistä 48 samaa, 4 kummankin ainutlaatuista, eli kokonaismäärä ei tarkoita identtistä toimintaa. Tässä lukitussa vertailussa todellinen dynamiikkakerroin1.63996 vs tonic1.86234 ei ole täysin sovitettu; oppineena 1.85840 vs1.86234 (noin0.21% ero). Dynamic oppineena viisi lisäonnistumista tonic-haaran yhdeksän päälle, ei näyttöä positiivisesta oppimishyödystä.

**Odottamaton havainto:** natiivin oppimisen kanssa kaikki haarat menettivät tehtäväjoustavuutta: trivial-block onnistumiset19/72→8→3; kaikki tasapaino- ja tarkkuuspomputtelutehtävät epäonnistuivat oppineina. Arviointia edeltävässä painotilassa lähes maksimaaliset |w|≥2.999: OFF12 774, DYNAMIC13 122, TONIC11 703/59 400 synapsipaikkaa (kuusi siementä yhdessä), lukitut0. Keskimääräinen |w| .8213/.8686/.7619, lukittu .04864. L1-kokonaismuutos vastaavasti 77 704/59 230/49 227, joten pienempi kumulatiivinen muutos ei takaa vähemmän kyllästymistä. Lisääntynyt WAIT voi liittyä muuttuneeseen päätösten erottuvuuteen; ei mahdollista eristää tasatilanteita tai liian pieniä impulsseja ilman ikkunoiden erillistä mittausta. Havainto sopii yhteen nykyisen plastisuuden ja suuremman rekurrentin efektiivisen vahvistuksen haitallisen yhteisvaikutuksen kanssa, ei osoita yksittäistä välittävää mekanismia tai sitä, että biologinen fasilitaatio yleisesti olisi haitallinen.

## 4. Piilevä informaatio, järjestys ja näkyvä vaste

ABC/BAC, sama C ja 8 neutraalia tikkiä, 192 paria/moodi/viive (6 historiallista siementä, 16 R3 kalibrointivarianttia +16 uutta varianttia 32–47). Kaikki 768 vanhan kalibrointialijoukon OFF-tilan tiivisteet täsmäävät R3:een. 5760 64-tikin parivertailua = 368 640 parillista impulssimaskivertailua, 240 etukäteen valittua Ca-vaihtoparia, 180 täydellistä tiedostopalautusta ja 11 520 sham-tikkivertailua.

| Viive | OFF erilaiset loogiset tilat /192 | DYNAMIC | TONIC | DYNAMIC Ca-ero>.001 /192 | suurin Ca-ero |
|---:|---:|---:|---:|---:|---:|
|0|192|192|192|64|.220216|
|36|192|192|192|64|.107191|
|100|188|188|188|64|.029803|
|1000|94|73|73|0|4.54e-10|
|10000|94|73|73|0|0|

Kahdessa hiljaisessa siemenessä kaikki 32 paria kantoivat >.001 Ca-eroa vielä 100 tikissä; neljässä aktiivisessa siemenessä tällaisia eroja ei ollut. TONIC-havaintotila vastaavaa suuruutta, vaikka Ca ei vaikuta tonic-johtoon. Lyhytkestoinen piilevä tila on todellinen, mutta itsenäistä toiminnallista muistihyötyä ei ole automaattisesti osoitettu. Kaikissa ensisijaisissa neutraaleissa 64-tikin jaksoissa ja samassa 4-tikin amplitude1 C-probessa impulssimaskit täsmäsivät pareittain; myöskään 240 Ca-vaihtokontrollia ei muuttanut maskia. Tämä ei sulje pois erilaisiin probeihin liittyviä vaikutuksia. Täydellisissä tiloissa säilyviä eroja 10k tikissä ei voi pitää hyödyllisenä muistina sellaisenaan; Ca-ero oli jo 0.

### 4.1 Riippumaton ulkoinen dekoodaus

Eri siemenen ja uusien varianttien todellinen holdout: malli sovitettiin viiden muun siemenen 0–15 variantteihin, testattiin pois jätetyllä siemenellä ja uusilla 32–47 varianteilla. 192 yksittäistä tilaa/96 paria testissä per moottori ja aikaviive. 6000 sisäistä tilamuuttujaa, 11 ominaisuusryhmää ja 200 harjoitusluokkien parin sisäistä satunnaisvaihtoa per siemenfold. Ei luokitinta hermoverkon sisällä. 825 ryhmä/tarkkuus/yhdistelmäkoostetta, 4950 foldia, 990 000 satunnaisvertailun fold-tulosta. Yksittäisen tilan luokittelu on vaikeampi ja lähempänä mahdollista aidosti saatavilla olevaa informaatiota kuin pariluokitin, joka näkee molemmat vaihtoehtoiset tilat.

| Viive | Yksittäinen tila, 1e-3 kvantisointi OFF/DYN/TONIC | Parin suunnan tunnistus 1e-3 absoluuttinen+suhteellinen raja OFF/DYN/TONIC | Ca-pari DYN/TONIC |
|---:|---|---|---|
|0|61.98 / 61.46 / 60.94 %|96.88 / 96.88 / 97.92 %|61.46 / 64.58 %|
|36|51.56 / 50 / 55.73 %|69.79 / 66.67 / 64.58 %|61.46 / 64.58 %|
|100|50 / 51.56 / 50 %|68.75 / 66.67 / 63.54 %|65.62 / 64.58 %|
|1000|50 / 50 / 50 %|50 / 50 / 50 %|50 / 50 %|
|10000|50 / 50 / 50 %|50 / 50 / 50 %|50 / 50 %|

D0 robustin parin 95% siemenbootstrap: OFF92.7–100, DYN92.7–100, TONIC93.8–100; shuffle-alueet vastaavasti21.9–78.2,23.9–77.1,22.9–75.0. DYN–OFF erotus 0 pp d0, -3.12 pp d36, -2.08 pp d100. Ca-only tulos kahdesta hiljaisesta siemenestä; neljä muuta täsmälleen sattumatasolla. Ca-only 95% siemenbootstrap sisältää 50%. Tarkka raakadekoodaus saattaa löytää numeerisia jäännöksiä vielä pitkään, mutta karkeasuojatut luokittimet ovat sattumatasolla 1000/10000. Ei johdonmukaista dynaamisen fasilitaation omaa lisäarvoa lyhyen tai pitkän piiloinformaation lukemisessa. Useat vertailut ja vain kuusi siementä ovat kuvailevia, eivät yleistettävä tilastollinen varmuus. Ks. `R4_1/biology/decoder/REPORT.md`.

## 5. Aikaisempi kokemus ja uusi riippumaton natiivitehtävä

Uudet 32–47 ärsykevariantit, kaikki kuusi historiallista siementä ja riippumattomien tehtävien siemenet 37001+709*k. AB/BA +8 yhteistä neutraalia tikkiä, viiveet. Sama native task molemmille kopioille, ei luokitinta, tehtäväpalkkiota tai oppimista; tila jatkuu altistuksesta tehtävään. 1440 paria (2880 tehtäväkopiota); kullakin moodilla/viiveellä 192 tehtäväkopiota (168 ratkaistavaa +24 mahdotonta). Kaikki alkuperäiset painot, oppimisjäljet, reitit ja sample-sham/tilapalautukset täsmäsivät.

| Viive | OFF onnistumiset /168 | DYNAMIC | TONIC | AB/BA erilainen lopputulos OFF/DYN/TONIC |
|---:|---:|---:|---:|---:|
|0|52|52|50|0/0/2|
|36|54|52|52|2/0/0|
|100|50|45|46|0/3/2|
|1000|48|40|48|0/0/0|
|10000|42|20|30|0/0/0|
|Yhteensä /840|246|209|226|2/3/4|

Onnistunut vain toisella AB/BA-järjestyksellä: OFF0/480, DYN1/480 (seed17001, v47, 100 tikkiä, AB onnistui, BA STOP), TONIC4/480 (vastakkaisiakin suuntia). DYN verrattuna OFF:iin viiveellä10 000: 24 menetettyä aiempaa onnistumista, 2 uutta; TONIC-verrattuna 12 menetystä ja 2 uutta. Pitkän viiveen huonompi suoritus ei ole sama kuin järjestysmuistin häviäminen. Ainoa dynaaminen AB/BA-onnistumiserotus kertoo tilan historiariippuvaisesta vaikutuksesta, ei muistisisällön hyödyntämisestä; tonic tuotti enemmän harvinaisia eroja. Ei näyttöä dynaamisen fasilitaation parantamasta käyttökelpoisesta muistista. Tämä ei ole P5/P6 eikä niiden hyväksymisrajoja käytetty uudelleen tulosten perusteella.

## 6. Spontaani ja rekurrentti toiminta, rytmit ja kemia

Kuusi alkuperäistä oppinutta R15 Map-start-tilaa, lukittu oppiminen, ei syötettä tai palautepulssia. 10 240 tikin peruskoe ja kontrolloitu 128 alkutikkiä /64 tikin väliaikainen signaloinnin katkaisu /1024 tikin jatko. 4 moodia, 6 siementä, 5 erillistä haaraa (pitkä peruskoe, tyhjä sham-cut, yksittäinen voimakkain paino, sama lähdeneuronin 99 yhteyden ryhmä, kaikki9900 yhteyttä). Kaikki 20 kenttää mitattiin 30 alueella. Ca ei kadonnut estokokeessa; estettiin vain signaalin kulku. Todelliset estetyt lähetysmahdollisuudet kirjattiin ja koko tila palautettiin ennen/kesken/jälkeen. SHAM vastasi perusfysiologiaa täsmälleen.

| Siemen | OFF jakso | DYNAMIC jakso | TONIC jakso | viimeinen512 tikkiä impulssit OFF/DYN/TONIC |
|---:|---:|---:|---:|---|
|17001|hiljainen|hiljainen|hiljainen|0/0/0|
|17710|4|4|4|11264/11264/11264|
|18419|20|4|4|7654/7680/7680|
|19128|4|4|4|6912/6912/6912|
|19837|hiljainen|hiljainen|hiljainen|0/0/0|
|20546|5|4|5|4410/5504/4429|

Kaikilla moodeilla neljä kuudesta säilyi aktiivisena; kumpikaan hiljaisista ei käynnistynyt jatkuvasti. OFF/DYN/TONIC kokonaisimpulssit614 842/635 606/616 285; SHAM614 842. Osallistuneiden neuronien määrät aktiivisissa tiloissa88/60/54/43 pysyivät samoina. Seed20546 dynaaminen muutos 5→4, tonic pysyy5: dynaaminen vahvistus muuttaa tässä rytmiä tavalla jota testattu vakio ei toista, mutta erilaisten suljetun silmukan vahvistusmäärien vuoksi ei voida eristää historiaefektiä yksin. Monen neuronin samanaikaisen aktivoinnin osuus aktiivisista tikeistä tässä tilassa .5→1, tonic myös1. Seed18419 rytmi20→4 molemmilla vahvistuksilla, joten ei dynamiikalle ominainen. Ei automaattista oppimis- tai muistihyötyä rytmin muutoksesta.

Yksittäisen voimakkaimman synapsin estäminen (74 todellista lähtöimpulssimahdollisuutta kussakin moodissa) ei muuttanut koejaksojen kokonaisimpulssimääriä. Ryhmäestossa (6831 native vs7326 dynamic/tonic mahdollisuutta) OFF 79 291 vs tyhjä81 657, DYN 82 578 vs tyhjä82 578, TONIC82 521 vs tyhjä82 521. Kaikkien yhteyksien 64-tikin katkaisu sammutti jokaisen neljästä aktiivisesta tilasta kaikissa moodeissa, ei palautumista 1024 tikissä. Ca-historia ei yksin pidä rekurrenttia verkkoa käynnissä, eikä näytä korvaavan johtumisen tarvetta. Nämä eivät todista, ettei muilla estokokeilla olisi vaikutusta.

Dynamiikan raakadata: 120 haaraa, 362 496 tikkiä, 90 624 täsmällistä OFF–SHAM per-tikki-tilavertailua, 552 v2-snapshotia joista 16 tikin täsmällinen jatko, 3 398 400 kemiariviä. Seed20546:n group-cut muutti native-late-maskia 8893 Hamming-bittiä, mutta sekä dynamic että tonic säilyttivät täsmälleen oman tyhjän cut-verrokkinsa impulssikuvion. Ei siis uniikkia fasilitaation suojaefektiä. Seed18419 samasta kokonaisimpulssimäärästä huolimatta DYN ja TONIC erosivat 5120/10240 maskissa; seed20546 9408/10240 maskissa, ensimmäinen ero t829. Loppuhetken aluekeskiarvoissa DYN vs OFF erosi yhdeksässä siemen-kanavaparissa, ainoastaan 18419 ja20546. Suurin keskimääräinen muutos +.004592 DA-kanavassa seed20546; myös GLU,GABA,ACh,NE. Kemian omat säännöt eivät muuttuneet, mutta muuttunut aktiivisuus muuttaa kenttiä suljetussa verkossa. Ei osoitusta biologisesti kalibroidusta tasapainosta eikä tunne- tai toimintatulkintaa. Ks. `R4_1/dynamics/RESULT.md`.

## 7. Aikaisemman GNCA R3 -ärsykepatteriston täsmällinen toisto

Erillinen R3:n aikaisempi 16–31 holdout-variantin kontrollitoisto kaikilla kuudella historiallisella siemenellä, kahdella samalla R3-motiivilla, amplitudit .25/1/2 ×4 tikkiä ja 64 tikin maskit, 0-probe sham. Tämä on varsinainen R3:n toistettavuusvertailu; uusi 32–47 holdout on kohdissa 4 ja 5. 10 080 vertailukoetta kolmen moodin välillä +120 Ca-swap-paria, 652 800 parillista tikki-riviä ja 184 320 tarkkaa saman tilan shamtikkiä. Kaikki 215 040 OFF-raakadatariviä täsmäävät R3:een kaikilla 18 sarakkeella. Ei uusia vasteita kirjoitettu hermoverkkoon.

| Viive | OFF erilainen maskisarja /576 | DYNAMIC | TONIC |
|---:|---:|---:|---:|
|0|52|59|60|
|36|11|15|12|
|100|21|21|22|
|1000|0|0|0|
|10000|0|0|0|

Palautettavissa on lyhyttä historiariippuvaista vaste-eroa myös dynaamisessa haarassa, mutta samalla ennalta määritetyllä ärsykepatteristolla staattinen vahvistus tuotti samankaltaisen määrän eroja. Ei havaittu kestävää impulssivasteen palautusta 1000 tai 10 000 tikissä. 120 ennalta valitussa dynaamisessa Ca-vaihtoparissa neljä maskisarjaa erosi ennen interventiota ja samat neljä sen jälkeen: Ca:n vastavuoroinen vaihtaminen ei muuttanut yhtään yksittäisen kopion impulssimaskisarjaa, eikä siirtänyt, poistanut tai luonut vaste-eroa. Havainnon rajaus: yhden motiivin amplitude1, tietyt variantit; Ca voi vaikuttaa vahvistukseen analyyttisesti todistetulla tavalla, mutta näillä koepisteillä ei eristetty Ca-jälkeä todennetuksi natiivin muistivasteen syyksi. Negatiivinen koe ei todista Ca:ta merkityksettömäksi kaikissa tilanteissa.

## 8. Johtopäätökset ja suositus

**Varmennetut havainnot:**
1. FP64 vähentää numeerisen kemiajäännöksen kokoa, mutta ei poista refraktaarimuunnoksen epäjatkuvuutta tai tarkasteltua viiden tikin rytmiä. Simuloitu 1 ms ei ole biologisesti kalibroitu.
2. Fasilitaation pieni Ca-tila toimii täsmälleen toteutettuna ja tilapalautettuna, matalalla tutkitulla laskenta- ja muistilisällä. Se säilyttää kokemukseen liittyvää lyhyttä impulssihistoriaa ja muuttaa kahden ennestään aktiivisen tilan rytmejä. Yleistä jatkuvan aktiivisuuden käynnistymistä ei havaittu.
3. Oppimisen ja dynaamisen vahvistuksen yhteiskokeissa tulos heikkeni, ei parantunut; kiinteä vahvistus heikensi myös. Lukittu 52/132 ei riitä P4:ään. Oppineiden painojen korkea saturaatio, WAIT ja aikakatkaisut kasvavat verrattuna lukittuun. Vahvistuksen ja nykyisen oppimissäännön yhteisvaikutuksen selvittäminen on tärkeämpää kuin uuden mekanismin lisääminen heti.
4. Ulkoinen dekoodaus löytää lyhyen piilevän jäljen, ei johdonmukaista dynaamista etua verrattuna OFF/TONIC. Näillä probekokeilla ei osoitettu Ca:n yksin tuottavan historiallisesti erilaista impulssivastetta. Riippumattoman myöhemmän tehtävän onnistuminen ei parantunut. Ei käyttökelpoisen pitkäkestoisen muistin näyttöä.

**Vaihtoehtoiset selitykset:** a) suuri efektiivinen rekurrentti vahvistus voi jo pelkästään riittää muuttamaan rytmiä ja kasvattaa väärin suuntautuvaa plastisuutta; b) rajallinen, homogeeninen Ca-malli voi hävittää terminaalikohtaisia eroja joita oikea biologia käyttää; c) dynaaminen ja tonic eivät aina sovitu suljetussa silmukassa, joten dynaamisen yksilöllistä vaikutusta ei voi kaikkialla eristää; d) alkuperäisen numeerisen kynnysilmiön vaikutus säilyy; e) tehtävä- ja aistiavaruuden rajallisuus sekä kuusi siementä rajaavat johtopäätösten yleistettävyyttä. Testit eivät osoita, että biologinen synaptinen fasilitaatio olisi yleisesti hyödytön tai että se pitäisi poistaa kaikista tulevista malleista.

**Oma tekninen näkemys:** en yhdistäisi tätä R4.1-versiota varsinaisen verkon seuraavaksi oppivaksi ytimeksi. Malli on onnistunut fysiologian tutkimuskontrolli, mutta oppimisen hyväksymisehto hylättiin. En lisäisi depressiota tai muita mekanismeja automaattisesti. Seuraava hyväksyntää vaativa tutkimuspäätös voisi olla tutkittujen ilmiöiden kausaalinen eristäminen käyttämällä samaa tallennettua presynaptista tapahtumajaksoa staattisesti ja dynaamisesti täsmäytetyllä johtomassalla, sekä erillinen refraktaari-/numeerinen kontrolli. Vasta sitten voisi arvioida, mitä uutta biologista dataperustaista mekanismia kannattaa lisätä. Ei tulosperusteista hyväksymisrajan tai tämän koesarjan parametrien jälkisäätöä.

## 9. Tarkistukset, negatiiviset kokeet ja raakadata

Aiemman BioNeuron- ja GNCA R1–R3 -puun 23 220 tiedostoa (samat tiedostomäärät ennen ja jälkeen) tarkistettiin SHA-256:lla: kaikki täsmäävät. Koeprotokollat, lähdekoodit, käännös- ja ajolokit, mittaus- ja snapshot-raakadata tallessa oman R4-hakemiston alla. Kaikki aiemmat tilat, lähdekoodit ja oppimissäännöt säilyivät. Alkukokeen litterointitarkistuksessa FP64-inversiolukijan Score-lukumäärä korjattu11→10, ainoastaan analyysikoodiin; aika-ajon komentotiedoston syntaksivirhe korjattu ennen uusinta-ajoa; testiapurin nimen törmäys korjattu, ei ytimen muutosta; dekooderin kirjoitusyritys lukusuojatussa tilassa ei kirjoittanut mitään, sen jälkeen rajatulla luvalla; myöhemmän TONIC-tehtävän analyysi valitsi aluksi SHA-tiedoston eikä koehakemistoa, korjattu analyysipolku ilman neuroverkon uudelleenajoa. Näiden epäonnistumiset eivät johtaneet hyväksymisrajojen muuttamiseen. Työn tekninen varmennus läpäisty; oppimisen toiminnallinen P4 ei läpäisty.

Raakadatan kartta:
- `R4_0/numerics/REPORT.md`, `R4_0/time/RESULT.md`
- `R4_1/engine/RESULT.md`, `R4_1/biology/EVIDENCE_PROTOCOL.md`
- `R4_1/tasks/RESULTS.md`, `R4_1/dynamics/RESULT.md`, `R4_1/silent/RESULT.md`
- `R4_1/biology/decoder/REPORT.md`, `R4_1/later_task/RESULT.md`
- `R4_1/probe_grid/logs/grid-20261223-000238-989050/summary.json`
- `manifests/originals-before.sha256`, `logs/originals-after.txt`, lopullinen `manifests/r4-final.sha256`.

**Pysähtymiskohta:** R4.0 ja R4.1 valmiit. R4.2 (tai mikään muu biologinen mekanismi), P5, P6 ja Micro Ghost R17 eivät ole käynnissä. Odotan researcher hyväksyntää seuraavaan vaiheeseen.
