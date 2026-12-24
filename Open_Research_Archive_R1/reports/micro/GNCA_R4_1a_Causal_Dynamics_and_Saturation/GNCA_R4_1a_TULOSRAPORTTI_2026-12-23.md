# GNCA R4.1a – Causal Dynamics and Saturation
## 23.12.2026 – paikallinen Bazzite-tutkimus

researcher hyväksyi GNCA R4.0 ja R4.1 tulokset, ei R4.1:n käyttöä tuotantoytimenä. Tavoitteena on selvittää miksi oppiminen heikentyi ja erottaa kyllästymisen syy, seuraus, hermoratojen sijainti, dynaaminen vahvistus, kalsiumtilan resoluutio ja refraktaarimuunnoksen numeerinen vaikutus. Tutkimus erillisenä Bazziten hakemistona `~/Ghost_Micro_Lab/GNCA_R4_1a_Causal_Dynamics_and_Saturation`. Kaikki 100 neuronia, 9 900 paikkaa ja 20 neurokemiallista kanavaa säilytetään; alkuperäinen oppimissääntö, hyväksymisrajat ja vanhat aineistot koskemattomina. Ei depressiota, ei R17 eikä uutta tuotantoydintä. Diagnostiset paino- ja tilainterventiot kohdistuvat yksinomaan erillisiin kopioihin, eikä niitä esitetä opittuina tiloina.

## 1. Miksi painot kyllästyvät?

### 1.1 Alkuperäisen kaavan aritmetiikka

`trace(t) = .90*trace(t−1) + (pre?.1:0)`; `e(t)=clip(.985*e(t−1)+(post?.15*trace:0)−(pre&&!post?.012:0),−1,1)`; DA-poikkeama alle `−.045` tai yli `+.045` avaa deadbandin ylittävän oppimisportin `gate`. Painon muutos `Δw=.035*gate*gain*e`; gain muodostuu kohteen DA-reseptorista ja muusta kemiallisesta plastisuusmodulaatiosta. Lopuksi paino leikataan E-välille[0,3] tai I-välille[−3,0]. Samanaikaiset impulssit voivat siis tuottaa kelpoisuusjälkeä myös täysin nollapainoiselle ja sillä hetkellä sähköisesti vaikutuksettomalle reitille: kaavassa ei ole sen todellista kausaalista kontribuutiota. Positiivisella DA-portilla ja positiivisella e:llä E-paino kasvaa, mutta I-paino siirtyy kohti nollaa, ei kohti vahvempaa inhibitiota. Negatiivinen e kääntää suunnan. Erityistä suuntausta tehtävän syyhyn ei lasketa.

Erillinen keinotekoinen **708 skalaaritapausta ×2000 tikkiä**, joka toistettiin täsmälleen samoilla tuloksilla, varmisti tämän (native FP32, FTZ, ei FMA, kiinteä gain=1, vakio DA, ennalta määrätyt pre/post-taajuudet, ei oikeaa neuroverkkoa). Nollasta aloittanut E-reitti, jonka pre/post-osumia on samassa vaiheessa 500/2000 tikkiä ja DA-poikkeama +.1, päätyy 2.698239:ään. Täsmälleen samat impulssimäärät mutta post vaiheessa1,2,3 päätyvät1.681971,1.438168,1.218885. +.3 DA:lla jaksossa4 raja3 saavutettiin indeksillä534, jaksossa5 indeksillä759, jaksossa20 paino jäi .985826. Tämän mallin rytmin ja vaihe-eron muutos voi siis muuttaa oppimisnopeutta ilman, että yksikään synapsi on erikseen todistettu tarpeelliseksi. Positiivinen DA ja aiemmin jäänyt e=.5 muutti painon .18→.243204 ilman yhtään uutta impulssia; I:−.18→−.116796. Portin sisällä painot pysyivät ennallaan. Nämä ovat laskennallisia mekanismidemonstraatioita, eivät mitattuja biologisia ilmiöitä tai todiste siitä, että sama vakio-DA vallitsi kurssilla. `branches/arithmetic`.

### 1.2 Todellinen jatkuva R4.1-oppiminen, mittaus ei muuta toimintaa

54/54 kurssia (18 FULL havaintomittaus päällä, 18 FULL pois, 18 LOCKED päällä) toisti arkistoidun tehtävä-CSV:n ja jokaisen checkpointin tavut. Samat kuusi siementä, alkuperäinen R4.1 OFF/DYNAMIC/TONIC, 1.86233713 tonic; alkuperäinen natiivi lasku jäi muuttumatta. LOCKED ja arviointisykli 2 ilman plastisuuspäivityksiä. Taulukossa kurssien syklit0–1, kuusi siementä/moodi.

| Havainto | OFF | DYNAMIC | TONIC |
|---|---:|---:|---:|
| Lasketut slot-tikkipäivitykset |362 894 400|474 606 000|337 392 000|
| Yritetty absoluuttinen muutosmassa |298455|333847|315146|
| Toteutunut absoluuttinen muutosmassa |80144|59859|49768|
| Toteutunut/yritetty |26.85%|17.93%|15.79%|
| Nollarajan ylittävät yritykset |55 163 891|94 536 581|71 478 302|
| Maksimirajan ylittävät yritykset |48 957 683|93 915 472|69 437 403|
| Maksimileikkaukset positiivisen DA-portin aikana |100%|100%|100%|
| Maksimileikkaus päätösvaiheessa ennen kyseisen tehtävän ensimmäistä pulssia |96.93%|99.59%|99.01%|
| E-synapsien osuus maksimileikkauksista |96.81%|95.91%|93.41%|
| Nollapainoisten slotien yritetty / toteutunut muutosmassa|74364 / 7.3|89034 / 4.8|88446 / 4.2|

Luvut ovat toistuvia slot×tikki-tapahtumia, eivät yksilöllisten synapsien lukumääriä. Toteutunut massa on per-tikki |w(t)−w(t−1)| eikä tehtäväjakson netto-L1. Dynaaminen vahvistus kasvattaa tässä aineistossa maksimileikkauksia lähes kaksinkertaiseksi, vaikka toteutunut painoliike pienenee. Lähes kaikki nollasta käynnistyvien reittien yritetty päivitysmassa jää rajoihin; ei väitetä että uudet reitit eivät voi muodostua. Ensimmäiset ≥99 maksimirajan lähellä olevaa 9900 slottia: OFF nollapohjaisessa tehtäväindeksissä [ei,22,15,23,ei,22], DYN [ei,6,11,6,22,6], TONIC [ei,6,7,6,ei,6]. Max-leikkaus voi siis alkaa huomattavasti aiemmin vahvistushaaroissa. Positiivinen DA-portti on tämän mitatun kyllästymisen välttämätön havaittu aritmeettinen ehto; ei universaali väite. Päätösvaiheen portti voi johtua aikaisempien tehtävien DA-jäännöksistä tai sisäisestä vapautuksesta, ei välttämättä nykyisen onnistumisen pulssista. Tehtävävirheet tai hitaat tehtävät voivat myös tuottaa enemmän tikkejä ja oppimismahdollisuuksia, eli pelkkä ajallinen yhteys ei riitä. Kohdeneuronit 84–86 näkyivät vahvasti leikkauksissa, mutta raw määrä ei ole kausaalinen dominanssimittari. Kaikista 20 kanavasta DA ainoana avaa portin suoraan; muut vaikuttavat gainiin ja epäsuoraan impulssien kautta. `branches/saturation_mechanism`.

## 2. Onko kyllästyminen heikentyneen suorituksen syy vai seuraus?

180 jatkuvaa arviointikurssia ×24 tehtävää =4320, 36 sham-kurssia ja 864 tarkkaa historiallisen tuloksen ja tilatiivisteen toistoa. Kuusi siementä/moodi, oppiminen lukittu kaikissa testeissä. Samasta syklin1 lopun täydellisestä tilasta muutetaan vain ennalta määriteltyjen painojen arvoja ennen kurssia, ei tilan nollausta tehtävien välillä. Tässä vaiheessa arviointi on sama lukittu R4.1 cycle2 -kurssi. Diagnostinen interventio, ei tapahtuneen oppimisen uudelleenarviointi. Kaikki reittitunnisteet, E/I ja muut fysiologiset tilat säilyvät. Saturoitunut määritellään |w|≥2.999. Muut kontrollit: vastaava satunnaisesti valittujen ei-kyllästyneiden paikkojen lukumäärä, absoluuttisen painomassan muutos erikseen E/I:lle, kaikki painot vaihtava vertailu.

**A. Opittu tila, kyllästyneiden painojen palauttaminen alkuperäisiin arvoihin** (onnistumiset/132 ratkaistavaa):

|moodi|Sham|Palautus, vain kyllästyneet|Lukumääräkontrolli|Ei-kyllästyneiden massakontrolli|Kaikki alkuperäiset painot|
|---|---:|---:|---:|---:|---:|
|OFF|25|51|25|37|41|
|DYNAMIC|14|70|14|14|48|
|TONIC|9|49|9|9|54|

Suurin korjaus +56 onnistumista Dynamic, kuuden siemenen paribootstrap +21.21…+60.61 prosenttiyksikköä vs oma opittu sham. OFF −3.03…45.45, TONIC11.36…49.24. Impulssit/tikki14.03→5.12,14.72→5.74,14.65→6.22. WAIT398→43,688→15,568→14. Palautuksen massakontrolli ei yltänyt samaan vähennysmäärään (E17–22%, I29–89%), joten yksinään se ei erota radan sijaintia ja kokonaisvaikutusta. 70/132 ylittää alkuperäisen P4:n kokonaismäärän 66/132, mutta tehtäväperhe-, mahdottoman STOP- ja siementen robustisuusehdot eivät täyty. Lisäksi kyseessä on käsin tehty diagnostinen reset, ei itsenäisesti oppinut toiminta. **P4 ei täyty.**

**B. Käänteinen siirtokoe: painot lukittuina olleeseen tilaan siirretään opitun kopion kyllästyneet painot** (onnistumiset/132):

|moodi|Sham|Kyllästyneiden reittien siirto|Lukumääräkontrolli|Ei-kyllästyneiden massakontrolli|Kaikki opitut painot|
|---|---:|---:|---:|---:|---:|
|OFF|46|35|53|43|29|
|DYNAMIC|52|12|69|56|14|
|TONIC|52|21|52|55|20|

Dynamic ja tonic massakontrollit täsmäyttivät molempien merkkien absoluuttisen painomuutosmäärän jokaisella ei-nollakohdesiemenellä, eivät vain yhteensä. Myös paikkalukumäärät lähes samat: DYN E12394 (kyllästyneet12385), I744 (737); TONIC E10420 (10416), I1296 (1287). Satunnaismassakontrollissa jopa enemmän impulsseja/tikki21.62/18.73 vs kyllästyneiden siirrossa14.44/13.31, silti onnistumiset56/55 vs12/21. OFF massakontrolli ei vastannut excitatory massaa (72.7%). Tämä on huomattavasti vahvempi todiste: DYN/TONIC kyseisten opittujen reittien painojen sijainti ja niiden aiheuttama verkollinen dynamiikka vaikuttavat toiminnallisesti, pelkkä massan tai impulssien kokonaismäärä ei selitä haittaa. Ei kuitenkaan eristä yksittäisen reitin tai painorajan merkitystä, sillä synapsipainojen sijainti vaikuttaa myös vaiheisiin ja todelliseen aktivoituneeseen virtaan. Ei yleistä kyllästymisen biologista haitallisuutta. Osalla siemenistä ei ollut kyllästyneitä painoja, interventio oikein no-op. `branches/saturation_causal`.

### 2.1 Riippumaton uusi tehtäväaineisto (vahvistuskoe)

Samat neuronien ja painojen lähtötilat, **uusi tehtäväsiemen 81001+709*k** (samat tehtäväperheet, eri tehtäväparametrit), kaikki viisi interventiota, samat täysin ennalta määritetyt muutos- ja valintasäännöt. 180 kurssia +36 sham-toistoa, 5184 tehtävää; sham-CSV ja kolme tallennettua tilaa tavuittain samat; kaikkien 180 intervention muutos- ja dose-CSV:t yhtenevät alkuperäiseen tutkimukseen. Ei P4-arviota eri tehtäväsiemenillä.

|moodi|Opittu sham→kyllästyneet palautettu|Lukittu sham→kyllästyneet siirretty|Lukittu ei-kyllästynyt massakontrolli|
|---|---:|---:|---:|
|OFF|40→67|66→51|64|
|DYNAMIC|17→74|72→19|66|
|TONIC|9→55|76→37|72|

Palautuksen kuuden siemenen bootstrap95 pp OFF[4.55,41.67],DYN[24.24,59.09],TONIC[14.39,55.30]. Siirto OFF[−25,0],DYN[−53.79,−22.73],TONIC[−48.48,−10.61]. Dynaamisen/tonicin sekä merkkimassan että paikkamäärän lähisovitetuissa kontrollisiirroissa onnistumiset66/72, vaikka impulssitiheys21.22/17.69 on edelleen suurempi kuin kyllästyneiden siirron14.15/13.17. Kausaalinen vaikutus säilyi uudella tehtävärandomoinnilla. Tärkein rajoitus: samat kuusi neuronien oppimishistoriaa, ei eri populaatioita; koe ei yksin todista että korkea numeroinen paino olisi aina haitallinen. `branches/saturation_causal/holdout/RESULTS.md`.

### 2.2 Ulkoisen kemiallisen palautteen osuus (erillinen NEUTRAL-kontrolli)

Natiivi NEUTRAL-tila poistaa ulkoisen onnistumis-/epäonnistumispulssin, jättää alkuperäisen oppimissäännön, kontaktisyötteen, tehtävät, endogeenisen kemian ja dynamiikan ennalleen. 18 ON/OFF paria täsmällinen CSV ja tilakopio, pulssi=0 tarkistettiin joka tikillä, oppiminen sykleissä0/1 ja lukittu arviointi2. Sama alkuperäinen jatkuva kurssi.

|moodi|Max-leikkaukset FULL→NEUTRAL|Lopun lähellä max ≥2.999 FULL→NEUTRAL|Onnistumiset FULL→NEUTRAL|Lukittu vertailu|
|---|---:|---:|---:|---:|
|OFF|48 957 683→0|12 774→0|25→46|46|
|DYNAMIC|93 915 472→0|13 122→0|14→37|52|
|TONIC|69 437 403→2 960 613|11 703→2256|9→15|52|

Ilman ulkoisia pulsseja kaikki nollasta poikkeavat päivitysyritykset tapahtuvat positiivisella DA-portilla. OFF ja DYNAMIC eivät tässä kokeessa kyllästy, TONIC:n oma sisäinen DA riittää edelleen kyllästymiseen kahdessa siemenessä. Yritetty muutosmassa putosi OFF298455→5488, DYN333847→11443, TONIC315146→39273. Ulkoisen palautteen mukanaolo vaikuttaa kausaalisesti kokonaisen kurssin kyllästymiseen; ei eristä yksittäisen palautehetken välitöntä vaikutusta tai pitkäaikaisen jäännöksen ja tapahtumaketjun osuutta. Palautteen poisto ei tuottanut omaa lukittua vertailua parempaa oppimistulosta. Yhdessä painojen palautus- ja siirtokokeiden kanssa tulokset tukevat kaksisuuntaista ilmiötä: toistuva DA/aktiivisuus voi kasvattaa painoja, opitut suuret painot voivat puolestaan huonontaa seuraavaa suoritusta. Alkuperäisen oppimisen ongelma ei ratkea yksinkertaisesti poistamalla kaikki palaute. `branches/saturation_mechanism/neutral/REPORT.md`.

## 3. Hallitsevat neuronit ja hermoradat

36 alkuperäistä loppusnapshotia (6 siementä×3 moodia×oppinut/lukittu). Ensimmäinen 512 neutraalin tikin kartoitus (2268 tehtävää kontrollikokeineen) näytti suurta näennäistä motiivien keskittymistä: kaikissa 18 oppineessa lepotilassa vain0–14 impulssia, yhden siemenen DYNAMIC täysin hiljainen. Viiden suurimman välitysmassan mediaaniosuus89.7–95.9% oppineet vs9.1–9.8% vertailu, mutta pieni tapahtumamäärä tekee tästä epäluotettavan dominanssin kartan. Siksi erillinen tehtävä-aktiivisuuden kartoitus: riippumaton 80001+709*k tehtäväsiemen, seitsemän kiinteää kalibrointitehtävää, todellinen lähetetty signed paino×gain, ei tuloksen perusteella valintaa. Tämän jälkeen alkuperäisestä samasta snapshotista eri 90001+709*k tehtäväsiemenellä seitsemän muuta kiinteää tehtäväindeksiä, jatkuva tila. Kummassakin 36×9×7=2268 tehtävää, exact 252 sham-vertailua, 324 tarkkaa tilapalautusta ja jatkotestiä, 36 final-byte-vertausta. Erillinen ryhmämaski ainoastaan estää lähdeneuroonien sähköisen transmission ensimmäiset36 tikkiä; itse soma, kemia ja painot ennallaan. Ryhmän kiinteä maski on kokeen konfiguraatio, ei pysyvä muutos. Matched random ja low-activity ryhmät vastaavat kokoa ja päätös-/aistipoolien koostumusta, eivät välttämättä estettyä todellista virtaa.

**Aktiivisuuskartta aidosti tehtäviä suorittaessa:** kaikki oppineet ranking-tilat tuottivat1839–4554 impulssia, aktiivisia93–100 neuronia. Median top5 osuus toimitetusta absoluuttisesta synapsiliikenteestä:

|moodi|Lukittu|Oppinut|Aistineuronit0–35, osuus lukittu→oppinut|
|---|---:|---:|---:|
|OFF|9.76%|18.54%|39.0→68.5%|
|DYNAMIC|9.37%|19.74%|35.8→66.5%|
|TONIC|9.12%|19.11%|33.8→62.0%|

Riippumaton aggregointi (`branches/route_audit`) 18 oppineesta tilasta: **neuroni 31 on top5-liikenteessä 18/18**, aktiivisin 16/18 ja suurimman lähdeliikenteen neuroni13/18. Seuraavat top5-tunnisteet34 (13/18),13 (11/18),28 (7/18),12 ja19 (6/18 kumpikin). Vahvin yksittäinen E-reitti 16/18 tapauksessa lähteestä31: paikka3110 31→42 (dendriitti5; 6 tilassa),3115 31→47 (haara4;3),3127 31→59 (haara0;3),3117 31→49 (haara2;3),3128 31→60 (haara3;1) eli 16/18 lähteestä31; 1335 13→49 (haara0;2). Nämä ovat toteutuneen synaptisen johtomassan suurimmat, eivät itsessään todiste siitä, että ratkaisu olisi koodattu näihin reitteihin. Neuroni31 aistipoolissa, koodin `sense()` neljännen 9-neuronin näkymän keskimmäinen bini: tasapainossa kiinteä keskikohta32 stimuloi sitä, pomputuksessa alaspäin suuntautuva nopeus stimuloi sitä ja palikoissa neljännen kuvan keskibitti. Mahdollinen yhteinen syy korkealle toistuvuudelle on toistuvasti käytetty aistisignaali, ei universaali päätöksentekohubi. Tarkka kausaalinen tulos ratkaisee.

**Väliaikainen estokoe riippumattomilla tehtävillä:**

|Oppinut haara|OFF /42|DYNAMIC /42|TONIC /42|
|---|---:|---:|---:|
|Tyhjä sham|7|9|9|
|Aktiivisin yksittäinen lähde|6|9|9|
|Suurin toteutunut lähdevirta|6|10|10|
|Top5 absoluuttinen lähdevirta|7|8|8|
|Satunnainen pool-täsmäytetty5|7|8|7|
|Vähäaktiivinen pool-täsmäytetty5|7|9|8|
|Top5 negatiivinen lähdevirta|9|9|11|
|Suurin yksittäinen synapsi|7|8|9|

Top5 abs-esto yhteensä2 uutta/4 menetettyä onnistumista; matched random2/5; low2/3. Suurin lähdevirta yksittäin4 uutta/3 menetettyä. Top5 miinusryhmän mitattu estetty ei-nollainen virta oli kaikissa näissä tiloissa inhiboivaa, 7 uutta ja3 menetettyä onnistumista (OFF3/1,DYN2/2,TONIC2/0). Osa inhibitiosta siis auttaa joitain tehtäviä ja haittaa toisia. Ensimmäisen päätösikkunan voittaja muuttui abs-top5 tapauksessa 8/7/7 tehtävässä42:sta; miinusryhmä11/13/8, mukaan lukien WAIT. Korkea lähdeliikenne ennustaa aktiivisuutta, mutta ei yksikäsitteistä tehtävän ratkaisun tarpeellisuutta. Valittu joukko ei yksilöi jokaisen sen neuronin kausaalista vaikutusta, eikä esto kohdistunut kaikkiin ikkunan ulkopuolisiin tapahtumiin. Uudet tehtävät sisältävät vain kuusi perhekoetta/moodi, eivät virallinen P4. `branches/dominance/evoked/RESULT.md`, kaikki verkon n100/s9900 kartoitukset `nodes.csv`, `wires.csv`, valinnat ja raakamaskeihin sidotut tulokset.

## 4. Fasilitaation dynaaminen vaikutus vs aidosti täsmäytetty staattinen vahvistus

R4.1:n tonic oli kalibroitu riippumattomalle liikenteelle mutta todellinen liikemäärä erosi suljetussa verkossa. R4.1a:ssa kaksi erillistä asetelmaa.

**A. Sama kirjattu tapahtumajono (open-loop, lukitut painot):** kuusi historiallista alkutilaa×2048 tikkiä, kirjataan DYNAMIC:n toteutuneet lähtöimpulssit ja syötteet. Sama synaptinen lähetysjono syötetään natiivin rekurrentin siirron tilalle samassa FP32 source-major järjestyksessä. Dynaaminen replay vastaa 12 288/12 288 tikissä alkuperäistä impulssimaskia, kaikki solukentät, painot/eligibility, kemia, input/drive, kaikki scratch-alueet ja perusfysiologian tiiviste **tavuittain**. Ca/moodin metadata jätetään tästä vertailusta tarkoituksellisesti pois, koska tässä replay-tekniikassa Ca on jo kirjattu gainin osana. Kaikki kolme staattista varianttia lasketaan samasta kirjatusta lähtötapahtumajonosta (ei tehtävätuloksia): yksi globaali gain, eri gain E/I, ja lähdeneuronikohtainen gain. Viimeinen on homogeenisen R4.1:n tapauksessa samalla jokaisen synapsireitin kumulatiivisen absoluuttisen välitysmassan täsmäytys: matemaattinen max-virhe8.78e-11 per reitti; toteutuneessa FP32:ssa enintään .00023 per reitti, kokonaisjäännös noin1.13 /41.9 miljoonaa. Globaali gain voi vielä siirtää ±3576.5 massaa E/I:n välillä; merkkiryhmätäsmäytys poistaa sen, lähdekohtainen myös reittien erot. Silti kaikki kolme staattista kontrollia poikkesivat dynaamisen impulssimaskeista **1028/12 288 tikissä** ja sisäiset solutiivisteet joka tikissä. Sama määrä eri maskeja ei tarkoita että kaikki staattiset kuviot olisivat keskenään identtisiä. Tämä osoittaa gainin ajallisen kohdentumisen olevan kausaalisesti merkityksellistä tietyllä kirjatulla tapahtumavirralla, vaikka jokaisen reitin kumulatiivinen massa täsmää. Ei todista parantunutta tehtävänratkaisua, ja replay ei ole luonnollinen suljettu silmukka.

**B. Luonnollinen suljettu silmukka (closed-loop):** ensin kolmesta uudesta alustetusta kalibrointisiemenestä45001..45003 saatiin vakio1.08923221. Se ei vastannut aktiivisten historiallisten tilojen liikennettä (sensory DYN41.89M, TONIC24.13M, OFF22.14M). Tätä ei piilotettu. Ennalta määritetty täydentävä kalibrointi käytti kuutta eri historiallista tilaa (R4.1 OFF FULL c1_t23, samat siementunnukset mutta eri tilat kuin Map-start; eri 19 tikin ärsykejono, ei valintaa suoritustuloksista). Jäädytettiin pooled global gain1.85886586 ja jokaisen siemenen source-specific gainit ennen arviointia. Testi alkuperäisillä kuudella Map-startilla ja 2048 tikin samalla 16-periodin sensory-ärsykkeellä; lisäksi jatkuva 24 tehtävän lukittu arviointi (144 tehtävää per moodi, mukana myös mahdottomat). 

| Toteutunut kiertävä absoluuttinen johtomassa | DYNAMIC | Staattinen globaali | Staattinen lähdekohtainen |
|---|---:|---:|---:|
|Sensory|41 887 816|41 843 557 (−0.106%)|41 830 364 (−0.137%)|
|24 tehtävää ×6|100 550 138|100 613 965 (+0.0635%)|100 423 163 (−0.126%)|

Edelleen maskit poikkesivat DYNAMIC:sta global1058/12288, source1032/12288, OFF2027/12288. Onnistumiset OFF28/144, DYNAMIC26, global26, source26. Pooled massat täsmäävät nyt erittäin lähelle, mutta erityisesti hiljaisten siementen sisällä erot voivat olla suuria; suljettu silmukka ei ole tarkasti täsmäytetty tikki- tai reittitasolla. Tulos: ajallinen dynaaminen gain todella muuttaa impulssitoimintaa massasta riippumatta, mutta tällä testillä se ei tuottanut staattisesta gainista erottuvaa tehtävähyötyä. Tuttu rytmin muutos ei siis vielä tarkoita parempaa oppimista. Raakadata `branches/gain_match/RESULT.md`, testit ja lähdekoodit; lähdekohtaisen vakiohaaran ulkoinen konfiguraatio tallennettu erikseen, ei uusi pysyvä fysiologia.

## 5. Lähdeneuronikohtainen ja synapsipäätekohtainen kalsiumtila

Matemaattinen vastaavuus: jos lähteen kaikilla 99 synapsipäätteellä on sama lähtö-Ca, sama impulssihistoria ja sama parametri, sama FP32-rekurrenssi tekee jokaisesta päätteestä bittitarkasti saman kuin lähdeneuronikohtaisesta proxy-arvosta, riippumatta siitä onko w=0 tai estettiinkö signaalin siirto, koska Ca-päivitys riippuu lähdeimpulssista eikä todellisesta vapautuneesta välittäjäaineesta. Tutkittiin eksplisiittisellä 9900 terminaalin Ca-taululla ja uudella v3 tilakopiomuodolla, vanhojen v1/v2 lukeminen säilytetty.

- 6×10000 lukittua tikkiä: jokaisen 9900 päätteen arvo, koko natiivi fysiologia, kemia, W/E, pretrace ja scratch-alueet **joka tikillä** tarkalleen sama kuin 100 lähdearvon mallissa. 64-tikin kaikkien synaptisten signaalien esto ja64 tikin palautus per siemen, sham jokaisella tikillä sama. Ei oppimismuutosta.
- Riippumattomasti käännetty R4.1 native engine toisti66 snapshotia ja 24 jatkuvan oppimistehtävän (1976 tikkiä, ensimmäinen siemen) päätepisteet; jokaisessa tikissä fysiologia sama. V3 palautti myös ei-homogeenisen Ca-tilan ja seuraavan tikin täsmälleen. Vanha ei-nolla Ca v2→v3 siirto toisti homogeenisen projektion.
- Rajatussa paikallisen Ca:n kontrollikokeessa (ei natiivia tehtävää, kaksi E/I-reittiä kummastakin saman lähteen tapahtumia, painon abs1.25, muut nolla): Ca0 antaa ±1.25, Ca.75 antaa ±2.16893625. Kahden saman lähteen eri kohteiden Ca:n vaihtaminen keskenään siirtää vahvistuksen eri kohteeseen. 200 tikin kohdalla edelleen1.27836871 vs1.27626479. Tämä osoittaa matemaattisen ilmaisuvoiman mahdollisuuden, **ei** synapsikohtaisen eriytymisen omaehtoista syntymistä tai hyödyllistä oppimista. Tähän ei lisätty mitään paikallista fysiologista eriytymismekanismia.
- Kustannus: eksplisiittinen 9900×4B Ca lisää39 600 tavua (21.24% verrattuna natiiviin+100 Ca array-footprintiin) ja laskentaa lukitussa 1000-tikin mediaanikokeessa 17.64–20.09%, kuusi siementä×3 toistoa; kuormitusta samanaikaisista testeistä. Mallissa säilytetty 400B lähdeproxy vain diagnostisena vertailuna; sitä ilman nettolisä39 200 B. Täydellinen v3 checkpoint221711 B. Uusi tutkimusversio, ei tuotantoydin.

**Suositus:** älä kasvata Ca-tilaa 99-kertaiseksi, kunnes on tarve mallintaa aidosti erillistä paikallista mekanismia. Homogeeninen lähdeproxy on nykyisessä mallissa täsmälleen sama laskenta, paljon edullisempi. Paikallinen Ca-erotus voisi joskus mahdollistaa saman lähteen erilaisten reittien erilaisen hetkellisen välitysvoiman, mutta tähän ei ole vielä osoitettu hyödyllistä biologista tai tehtäväkohtaista perustetta. Ei depressiota. `branches/terminal_calcium/RESULT.md`.

## 6. Refraktaariajan numeerinen epäjatkuvuus

R4.0 osoitti FP64:n pienentävän END-jäännöstä mutta ei poistavan kokonaislukuvaihetta, R3:n rajatut piirit muuttuivat END-nollauksella 5→6. Uudet erilliset diagnostiset kopiot: natiivi kokonaisluvun katkaisu; kiinteä `abs(net RECOVERY)≤1e−6` →3 (R3:n havaittua residuaalin suuruusluokkaa, ei yleinen fysiologinen perustelu); lähimpään kokonaislukuun pyöristys `floor(clipped+.5)`. Vain assignment-politiikka eroaa; ei muutoksia oppimis-, kemia-, kalsium- tai neuronisääntöihin muissa haaroissa. 28 lähtötilaa×4 haaraa =112 ajoa. 6 historiallista 10k autonomaista, 4 rajattua piiriä 1024 tikkiä, 18 R4.1 oppinutta lukittua cycle2-kurssia per haara. 28 natiivi–riippumaton referenssi täsmälleen maskit ja päätepisteet; 18 oppineen tilan kurssipäätepisteet tavuittain arkistoidut, 10 v1 historiallisten kuormien payloadia samat v2 lisäyksen ulkopuolella. Kolme tilapalautus/jatkokoetta/ajo; W/E lukittu.

Molemmat diagnostiset muunnokset muuttavat kunkin neljän rajatun piirin rytmin5→6 ja säilyttävät aktiivisuuden. Täysissä kuudessa historiallisessa verkossa silti samat periodit4/20/4/5 ja kaksi hiljaista; deadband muutti vain yhden castin seed19128, lähimpään pyöristäminen23 240 castia. Täysien verkkojen vaihe ja koko fysiologinen tila eivät tästä seuraa yhteneviksi. Seed20546 viimeisen512 impulssit4410→4386 nearest vaikka periodi samana5.

| R4.1 oppineiden tilojen arviointi | Natiivi /132 | Deadband | Nearest |
|---|---:|---:|---:|
|OFF|25|25|19|
|DYNAMIC|14|14|7|
|TONIC|9|9|6|

Deadband vaihtoi koko 18 kurssissa yhteensä7 assignmentia, **ei yhtään päätösikkunan toimintavalintaa eikä lopputulosta**. Nearest vaihtoi yhteensä28 947 assignmentia (17 021+7209+4717) ja 190 tehtävä-/ikkuna-avaimen toimintavalintaa mukaan lukien puuttuvat/uudet ikkunat. Mahdoton STOP natiivi/deadband3,3,4/12 vs nearest2,2,4. Näin tarkastellun pienen epäjatkuvuuden korjaaminen ei auttanut havaittua heikkoa oppimista näissä jäädytetyissä tiloissa (oppimista ei tehty uudelleen). Laaja pyöristyspolitiikan muutos jopa heikensi tehtäviä. Kaikissa muuttuneissa deadband-tapahtumissa oli vähintään yksi todellinen kemiallisen kentän poikkeama >1e−5; pieni net RECOVERY voi syntyä myös vastakkaisten vaikutusten kumoutumisesta eikä pelkästään liukulukuvirheestä. Ei siis perustetta yleiselle deadbandin tuotantokorjaukselle. Per-event raakakemia sample ensimmäiset100 muutosta/ajo, kaikki määrät, ääripäät ja maskit kirjattu. `branches/refractory/REPORT.md`.

## 7. Yhdistetty tekninen näkemys ja seuraava päätös

**Todettu kausaalinen tulos:** tämän natiivin oppimissäännön ja R4.1:n vahvistuksen yhdistelmän oppimat kyllästyneet reittiryhmät ovat olleet haitallisia testatussa verkossa. Palautus paransi suoritusta ja käänteinen siirto tuhosi sitä uusillakin tehtävillä. Täsmäytetyllä E/I-painomassalla ja korkeammallakin kokonaisaktiivisuudella satunnaiset muutokset eivät aiheuttaneet samaa. Pelkkä verkon impulssien määrä, oppimisnopeus tai kokonaispainomassa ei selitä toimintaa. Tämä ei ole lupa automaattiseen maksipainon leikkaamiseen: emme osoittaneet että jokainen kyllästyvä reitti on haitallinen, että sama vaikutus olisi kaikilla arkkitehtuureilla tai että kyllästymisen ehkäisy toimisi jatkuvassa oppimisessa.

**Todennäköinen mutta osittain vielä avoin ketju:** toistuvat DA-portin avaukset ja impulssivaiheiden yhteensopivuus → samanlaisia kelpoisuusjälkiä suurelle reittiryhmälle, vaikka yksittäinen reitti ei vaikuttaisi hyödyllisesti → positiivisten/negatiivisten painojen epäsymmetriset rajat ja pitkäaikaisen muutoksen kasaantuminen → reittiryhmien keskittyminen, muuttunut kilpailu/ajoitus → tehtäväsuoritusten heikkeneminen. Virheistä syntyvät pitkät tehtävät voivat edelleen lisätä päivityksiä, eli syy ja seuraus muodostavat palautesilmukan. R4.1a:ssa kontrollikokeet osoittivat ketjun tärkeitä osia, mutta koko välittävä mekanismi ja kunkin kanavan riippumaton tehtävävaikutus ei ole vielä osoitettu. Natiivi DA-palautteen kokonaispoisto vähensi kyllästymistä mutta ei tuottanut oppimishyötyä. Dynaaminen Ca vaikuttaa rytmiin aidosti, mutta täsmäytetty staattinen gain antoi saman onnistumismäärän. Terminaalikohtaista Ca-taulukkoa eikä refraktaarin nearest-korjausta kannata lisätä nyt.

**Oma ehdotukseni seuraavaa hyväksyntää varten:** ensin arvioida nykyisen oppimissäännön virheluoton kausaalisuus eikä lisätä synaptista depressiota. Tutkimus voisi erottaa DA:n ajan ja sijainnin, impulssin aikaisen todellisen dendriittivaikutuksen, reittien kyllästymisen ja synkronian toisistaan ennalta lukituilla yhden tekijän kontrollihaaroilla (esimerkiksi yhteisen tallennetun impulssivirran varjolaskut, jotka eivät syötä tuloksia takaisin hermoverkkoon, ja erilliset tilakopioiden kontrollit). Jos myöhemmin hyväksytään uuden oppimissäännön kehittely, sen pitäisi osoittaa tehtävän syitä vahvistavaa, ei pelkästään toistuvaa aktiivisuutta; älä oleta biologista toimintaa automaattisesti tarpeelliseksi. Tämän tutkimuksen päättymiseen saakka mitään tällaista sääntöä ei muutettu. Ei R4.2, ei R17, ei P5/P6. Alkuperäiset portit pidetään ennallaan.

## 8. Tarkistukset ja epäonnistuneet kokeet

Raakadata, käännös- ja ajolokit, checkpointit ja tarkistussummat ovat alihakemistoissa. Huomattavat epäonnistumiset: saturoitumisen palautuksen massakontrolli ei voinut vastata tarvittavaa E-massaa, siksi ei käytetty näyttönä täydestä matchingista; tuoreen/tyhjän verkon gain-kalibraatio1.089 ei vastannut historiallista aktiivista verkkoa, säilytettiin tuloksena ja tehtiin erikseen ennalta määritetty toisen tilavaiheen kalibraatio. Terminaalikokeen ensimmäinen swap-kopio oli vahingossa learning=1, rajattu alkuperäinen koe säilytetty hylättynä ja korjattu kaikki kopiot lukittuiksi + painoinvarianssi. Dominanssin ensimmäinen käännös epäonnistui `masks`-nimen törmäykseen, ei ajettu ennen korjausta; gain-driverissä main-makron törmäys korjattiin ennen ajoa. NEUTRAL-ajo ensimmäinen kertaa ei käynnistynyt loaderin suhteellisen nimen vuoksi; korjattu ./course, ei simulaatiota epäonnistuneessa yrityksessä. Numeerisessa kontrollissa ei muuttunut hyväksymisraja. Kokeellinen konfiguraatio (maski, per-source staattinen gain, refrac-politiikka) tallennetaan testin sivuaineistossa, jotta sama täydellinen natiivi tila voidaan palauttaa samalla kontrollilla. Alkuperäisiä checkpoint-tiedostoja ei avata kirjoitettaviksi.

Alaosaraportit `branches/arithmetic/RESULT.md`, `branches/saturation_mechanism/REPORT.md` ja `neutral/REPORT.md`, `branches/saturation_causal/RESULTS.md` ja `holdout/RESULTS.md`, `branches/dominance/RESULT.md` ja `evoked/RESULT.md`, `branches/route_audit/route_frequency.json`, `branches/gain_match/RESULT.md`, `branches/terminal_calcium/RESULT.md`, `branches/refractory/REPORT.md`. Tutkimuksen lopullinen manifesti `manifests/r4_1a-final.sha256`.

Lopullinen alkuperäisten tiedostojen varmennus: 26 556/26 556 SHA-256 täsmäsi, sama tiedostojen lukumäärä ennen ja jälkeen. R4.1a on pysäytetty odottamaan researcher hyväksyntää.
