# Micro Ghost – NSB-R1: Neural Signal Buffering
Paikallinen Bazzite / 23.–24.12.2026

## Päätulos

Erillinen rajattu dendriittien tulovirran siirtovaranto **parantaa joidenkin aktiivisten verkkojen aisti-informaation erottelua mutta ei läpäissyt riippumatonta hyväksymisporttia**. Kolmen tikin B3 oli kuudessa aiemmassa NSA:n aktiivisessa vertailujuuressa 4/6, mutta täysin uusien ennalta valittujen juurten ensisijainen tulos oli 3/6 (vaatimus 4/6). Kaikki uuden aineiston aktiiviset juuret 6/11; tätä ei käytetä asetetun portin korvaamiseen. Pelkkä dendriitin vaimenemisen hidastaminen A2 jäi 1/6 uuteen aineistoon; välitön annoskontrolli 0/6. B3:n kaikki 240 natiivia heldout-kyselyä uusissa kuudessa ensisijaisessa juuressa vastaamattomia. Ei näyttöä natiivista symbolin merkityksen oppimisesta.

NSL-opetusta ei käynnistetty. NSB jää tutkimuskopioksi; NSP-R1, GNCA R4.2, R17 ja tuotantoydin odottavat. Kaikki 100 neuronia, 9 900 paikkaa, 800 haaraa sekä 20 neurokemiallista kanavaa 30 alueella säilyivät. STOP, nykyinen neurokemia, oppimissäännöt, haaran ±12 raja ja laukaisukynnykset ennallaan. Alkuperäiseen verkkoon, Mega/Silvenseen tai opittuihin tiloihin ei kirjoitettu.

## 1. Lähtötilan varmistus

Natiivin laskentajärjestys EN-R1:n optimized.c:n riveillä791–816: d[t+1]=clip(0.70d[t]+drive[t],−12,+12). Somaattinen dendriittitermi d/(1+.12|d|) summataan kahdeksalta haaralta ennen porttitiloja ja refraktaarista jännitepäivitystä. Refraktaari pakottaa V:n −67:ään, mutta **dendriittitila ja laskettu virta päivittyvät jo sillä tikillä**. Laukaisu nollaa soman V:n eikä dendriittiä. Ilman uutta syöttöä ja leikkausta haaran puoliintumisaika on ln(.5)/ln(.7)=1.943 tikkiä.

144 eristettyä natiivia neuronia, 32 tikkiä/kopio, 4 608 mitattua tikkiä (+ identtiset shamit). Refraktaari0…5, ±.2/2/12/20. Yksi +2 impulssi ref3-tilassa jättää ensimmäisellä sallitulla tikillä +.686 haaratilaan ja +.633827 jännite-eron shamiin; kolme aiempaa soma-eroa täsmälleen nolla, vaikka virtaerot olivat 1.6129/1.1986/.8769. −2 peilikuva. +20 leikataan +12:een ja ref3:n jälkeen +4.116 jäljellä. Täsmävastakkainen seuraava −1.4 kumoaa saman haaran +2 muistijäljen. Vastakkaiset +2/−2 eri haaroissa jäävät signed-tilaan mutta somaattinen summatermi on nolla. Samaa haaraan jäänyttä osaa ei saa laskea uudelleen.

140 alkuperäistä NCA100/100 GNCA-jälkeä: 14 000 tikkiä, kaikki 138.6 miljoonaa synapsipaikka-tikkiä/11.2M haaratikkiä/1.4M neuronitikkiä tarkastettu; 140/140 C-tarkistin ja core+EN bytes tarkistus PASS. Yksittäistä haaraa myöden kaikki 800/100 kartoitettu. Aistineuronien refraktaariosuus aktiivisissa 4,5, vahva s0, NSA tuore aktiivinen ja hiljainen vastaavasti47.92/38.50/38.45/33.28/23.98 %. Alarajaleikkaus näissä 9 360/10 002/9 984/12 926/0 kelvollisessa tilassa. Kaikkien aktiivisten kontekstien refraktaarin lopussa oli säilynyttä dendriittiarvoa kaikissa tarkastelluissa haaroissa (80 640/80 640,77 104/77 104,77 632/77 632,85 248/85 248). Ensimmäisellä ref-jälkeisellä tikillä usein vanha haaratila ei-nolla vaikka uusi drive0. Laukeaminen heti refraktaarin jälkeen 4-tikki 9812/9812; 5-tikki vain30/9414; vahva0/9408; NSA tuore0/10248. Vaikka säilynyt tila on todellinen, ei-nolla ei ole itsessään säilynyt tunnistettava symboli.

Kumoutuminen, haaraleikkaus, vaimeneminen ja somaattinen ohitus eritellään (esim p4 111 348 raaka-arvon leikkaustapausta, vastakkaisen uuden E/I-virran massa 3528.00 ja vanhan tilan vastakkaisuus2901.93, 924 haaran merkinvaihtoa). Nämä ovat laskennallisia signaali-/massamittareita, eivät mitattua Shannon-informaatiota, biologisia molekyyliannoksia tai väite että jokainen estetty impulssi olisi informaatiota. Koostaja ja tarkat per-haara/per-neuroni tulokset branches/baseline, 581 SHA-tarkistetta.

## 2. Kaksi erillistä mekanismia, varjo- ja annoskontrolli

- **A – säilytetään olemassa oleva dendriitti.** Ensimmäiset H havaitut pre-refraktaaritikit vanha haaratila säilytetään ilman .70-vaimenemista, silti lisätään uusi natiivi drive kerran ja sama clip ±12. Muulloin alkuperäinen .70. Ei ylimääräistä sähköistä signaalikopiota eikä pysyvää rajamuutosta. Refraktaarin ja laukaisuresetin toiminta ennallaan.
- **B – erillinen rajattu varanto.** Pre-refraktaarissa nykyisen haaran saapuva signaali siirretään (ei kopioida) etumerkkikohtaisiin E- ja I-varoihin ennen syntyvää nettokumoutumista. Cap12 per sign per haara; uusi age0. Jokaisella seuraavalla tikillä .70 vaimeneminen, ehdoton viimeistään H:n iässä (age>H hylätään), ensimmäisellä kelvollisella tikillä annetaan jäljellä oleva signed määrä kerran ja poistetaan varannosta. Jos kapasiteetti täyttyy, ylijäämä hylätään ja kirjataan. Natiivin dendriitin vanha tila vaimenee edelleen .70 eikä sitä kopioida. Somassa alkuperäinen reset/ref/clip. Varannon sisäinen ajallinen siirto on tutkittu mekanismi; ulkoinen aistiärsyke tulee aina alkuperäisellä hetkellä.
- **Varjo**: B:n varantoa mitataan mutta ydin saa natiivin driven ja varannosta ei syötetä mitään. Tällä varmistetaan passiivisuus.
- **Annoskontrolli**: sama paikallisen varannon hyväksyntä ja vaimenemalla annostäsmäytetty accepted×.70^preRef jos preRef≤H, mutta annetaan alkuperäisellä saapumistikeillä; varjon myöhempi purku ei vaikuta ytimeen. Vastakkaiset etumerkit säilyvät. Täsmälleen samoilla open-loop syötteillä ja ref-aikataululla toteutunut E/I-annos vastaa B:tä (itsenäinen tasekoe). Closed-loopissa eri verkkojen piirien aktivoituminen muuttaa toteutunutta annosta, joten tämä EI ole täydellinen toteutuneen kokonaisannoksen vastinpari; raportoitava ero mitattiin erikseen.

A, B H0 natiivi, H1,2,3,4,5,8,16. Lisäksi varjo ja annos H5/16. Yksi 0-baseline, yhteensä19 erillistä asetusta. Teoreettisesti H5/8/16 sama kun ref enintään5 ja purku ensimmäisellä sallitulla tikillä. H3–H16 sama tietyssä valintarootin aineistossa, EI yleinen yhtäläisyys kaikkien tilojen ja pitkien ajoketjujen yli. Mode/H valitaan riippumattoman analyysin perusteella, ei symbolin/tehtävän mukaan. Varanto alkaa identtisessä trial-rootissa tyhjänä; saman koeajon jokaisella tikillä jatketaan täydestä core+EN+NSB-tilasta. Ulkoista muistia, valmisvastausta, oppimissääntöä tai uutta kemiaa ei lisätty.

## 3. Valintamatriisi ja riippumaton varmennus

Kuusi NSA:n aiemmin aktiivista discovery-juurta + kuusi parillista hiljaista; molemmat oppimisliput, 36 alkuperäistä aistiärsyketikkiä (2/.2, 100/100) +64 neutraalia, kaksi heldout-renderiä, saman aktiivipikselimäärän satunnaiskuvat ja ei-syötettä. Kaikki eksaktin pienen periodin vaiheet, ei-jaksollisissa viisi peräkkäistä offsetia eikä väitettä eksaktista syklistä.

Portti identtinen NSA/NCA: molemmat renderit päätös-H yli native100/100, crossrender (eri-saman merkin etäisyys) >0, >baseline ja >satunnaiskontrolli, jokainen 16 tikin neljännes jälkineutraalissa 64 tikissä aktiivinen. Vähintään4/6 uutta ensisijaista aktiivista juurta. Vaiheita/tikkejä ei lasketa riippumattomiksi siemeniksi.

| Valinta | H1/H2 | cross margin | portti/6 | 64 neutraalin keskiarvo spike |
|---|---:|---:|---:|---:|
|Natiivi0|.02050/.02191|+.01246|0|782.50|
|A1|.00114/.01030|+.00100|0|—|
|A2|.00049/.00049|+.00049|1|772.26|
|A3–16|.00042/.00042|+.00042|0|—|
|B1|.05078/.05732|+.00917|0|57.04|
|B2|.03376/.03690|+.01045|0|727.03|
|B3–16|.08786/.11185|+.06087|4|945.38|
|Varjo5/16|.02050/.02191|+.01246|0|782.50|
|Annos5/16|.16008/.15710|+.06062|0|580.99|

B1 kaikissa discovery-aktiivisissa kirjauskoeissa loppuvaiheen aktiivisuusneljännekset eivät säilyneet. B2 säilytti .942/.925 paneeleista, B3 kaikki. B3:n korkeampi Hamming ei johdu yleisestä hiljentämisestä, mutta kokonaisaktiivisuus kasvoi. Annoskontrolli tuottaa vielä suurempia raakoja eroja samalla kun aktiivisuutta menetetään; tästä syystä Hamming yksin ei riitä. A2: yksi siemen täytti ehdot vaikka kohortin keskimääräinen erottelu heikkeni merkittävästi. Valittiin perheittäin paras A2 ja B3, lukittu rank #wins, cross-render, pienin molempien H-delta, tasa-asetuksissa pienempi H. Käytettiin uusia siemeniä vasta valinnan jälkeen.

Kaikki matriisin 24 624 koeuraa /2 462 400 tikkiä varmennettu, 1 296 natiivia 100/100:tä täsmällisesti alkuperäiseen NCA, 2 592 varjoa täsmällisesti natiiviin, 7 776 H5/8/16 identiteettiä. 2 808 täydellistä checkpointtia dekoodattu, 1 440 identtistä jatkoa. Kaksi riippumatonta gate-laskutapaa 114 per-siementä täsmäsivät. Yksityiskohtaiset branches/matrix/{gate,matrix,cohort_summary}.csv, 19 asetusta delivery/NSB_R1_puskurimatriisi.csv, SVG/PNG. Mittarit per tick, sidecar state, kaikki maskit tallessa.

Oppilippu ON: B3 H .08791/.11810, margin .06091, neutral945.38, A2 H .00049/.00052, neutral772.26, native H .02046/.02188, neutral782.50. B1 ON neutral57.14, ei sustained. B3 locked keskimääräinen varannosta purkautunut E55129.96/I17.00 (100-tikin koesarja) ja lopussa E-varanto 2348.57; vertailuannos5 E34366.18/I14.52 hypoteettinen purettava massa, toteutunut immediate-annos raportoitu varsinaisessa ledgerissä. Aktiivinen dominantti palaute suuri E, ei vain ulkoista ärsykettä. Nämä eivät todista oppimista. Alkuperäinen P4–P6-opetusportti pysyi muuttumattomana.

### Uudet riippumattomat 12 juuriparia

Uudet neural seed610701+709*k/task seed620701+709*k k0..11. Alkuperäinen 48 tehtävän jatkuva historia +100k neutraali frozen. 11/12 active native, 0/12 paired locked active; ensisijaiset s0–5 valittu ennen symbolituloksia. Sama gate ja native STOP.

|Asetus|Lukittu ensi 6 portti|H1/H2|cross margin|
|---|---:|---:|---:|
|Native0|0/6|.02360/.02402|+.01986|
|A2|1/6|.02747/.03583|+.01922|
|B3|3/6|.05662/.09273|+.01948|
|Varjo3|0/6|.02360/.02402|+.01986|
|Annos3|0/6|.10662/.10022|+.02585|

B3 paransi ensisijaisesti s0,s3,s4; s2:n H/margin heikkeni native .141575/.140442/.119150→.039725/.074550/.031825; s1 vain toisen renderin parannus, s5 ei muutosta. Lisäaktiivisista s8,s9,s11 (3/5) =>6/11; tämä on heterogeeninen vaikutus eikä uusi hyväksymisraja. Late64 säilyi kaikkien ensisijaisten B3 symbolikokeiden kaikissa neljänneksissä. B3:H1/H2 kasvavat mutta koko uuden kohortin marginaali ei ylitä natiivia; vain kolme juurta täyttää kaikki vaatimukset. Annos3:n suuremmat raakaerot ja .675 säilyvyys eivät riitä.

240 ensisijaisen B3:n natiivia symbolikyselyä: kaikki abstain. Native ja shadow229 abstain+11STOP, ei validia. A2 227 abstain+13STOP, ei validia. Annos3 205 abstain+27STOP+8 code11, ei näyttöä neljään merkitykseen. Sama lähtötilakopio, ei ulkoisen dekooderin tuottamia vastauksia. **Ei NSL-uusintaa.**

240 ensis. lukittua B3 passiivista glyph-probea: emitted E15 518 959.94/I12 719.06; annos3 immediate E8 470 196.22/I5 913.32. E/I todellinen nettovälitys native/shadow E50 107 132.81/I6 008 520.46; B3 E28 301 684.88/I6 947 512.28; annos3 E16 939 717.45/I4 656 264.31. Todellinen closed-loop annos ei täsmää, koska reitit ja aktiivisuus muuttuvat; open-loop annostäsmäytystä ei saa käyttää perusteluna viivästyksen erilliselle kausaaliväitteelle kaikilla verkon dynaamisilla trajectoreilla. Ensisijainen ON myös B3 3/6, A2 1/6, dose3 0. B3 vähensi hold1 clippingiä 4515.89→2106.29 (−53.36%), A2 kasvatti →6769.60 (+49.91%). Annos3: clipping663.46, mutta aktiivisuus useammin sammui. Uusi 13 hiljaisesta/quiet-class juuresta yhdellä stimulus voi käynnistää aktiivisuutta; ei väitettä että spontaani aktiivisuus olisi palautunut. 96 ajoa 14 688 passiivista koetta/1 468 800 tikkiä +1 029 456 natiivi-tikkiä, kaikki raakamaskeihin ja massoihin täsmää.

## 4. Historialliset tilat, signaalit ja natiivi ulostulo

Täsmäperiodit4/5 ja NSL:n vahvasti lukkiutunut s0: A1/3/5 ei eriytä päätösimpulsseja, kaikki abstain, aktiivisuus säilyy. B1 hiljentää p4 ja vahvan; p5 säilyy vain 2/40 symbolikokeessa. B3–H≥3 p4 päätösimpulssit identtisiä, aktiivisuus säilyy. P5:n lukitussa arkistossa H1/H2/cross867.867 cell×tick, shuffle cross−178.633; vahva s0 544.533/544.533/544.533, shuffle118.567. Molemmissa 40/40 aktiivisuutta säilyy. Mutta kaikki natiivit B3+ p5/strong abstain. Kaksi dynaamista attractor-kuviota (ei neljä luokkaa) selittää eron suurelta osin: p5 vaihe0 token0/2 vs1/3 385/509 neutral decision spikes, vaihe1–4 kaikki512, ajoitusvaihe-erot. Strong phase0–3 token0/2 = blank, 1/3 changed, phase4 kaikki samat. B2 strong:n vaihe2 token0/2 molemmat renderit code00, muut abstain, vain yksi koodi (4/40 validia) eikä neljän käsitteen tunnistusta.

Natiivi erillinen query-haara 25 650 kyselyä/1 829 196 oikeasti suoritettua tikkiä; 1 350 native tarkalleen NCA-arkistoon, 2 700 varjoa nativeen, 5 400 A/B H5/8/16 täsmälliset maskit/core/EN. Ensisijainen vanha kuusi NSA: native 80/480 validia (vain00) A5 80/480, B1 96/480 ja B2 90/480, B5 80/480, annos5 84/480. Kaikissa mode×H paneeleissa 0/60 vakaasti kaksi erilaista validia koodia, ei neljää. B1:n suurempi validimäärä ei tarkoita symbolitunnistusta: aktiivisuus romahti passiivisissa ja blank-ero kasvaa. Kaikki 2×36 natiivi ikkunat, STOP välittömästi. Historiallisissa natiiveissa p5 B5 H181.8, external strict mask0/80; vahva B5 H137.18, external8/80. Ne ovat diagnostiikkaa, eivät natiivia oppimista. NSL-adapteri käännetty, sitä ei ajettu.

45 täydellistä yksityiskohtaista jälkeä, 3 204 toteutunutta tikkiä, 31 719 600 slot×tick signed E/I FP32-tarkistusta. Instrumentointi on/off täsmälleen samat täydet tilat. Kartat 445 500 slot-riviä,36 000 haarariviä,4 500 neuroniriviä,27 000 kemiallista alue/kanavariviä,225 signaalierojen etenemistä kuvaavaa paririviä. Mittarit kaikki 100/9900/800 ja 20×30, signaalin todellinen etumerkki, cap, jokaisen tikin varantosisältö, vastaanotettu/purettu/hylätty/vanhentunut, soma, ref/reset ja alkuperäinen äänekoodi. 280 varmennettua WAV-sonifikaatiota todellisista spike-maskeista. Ei synteettistä puhetta eikä biologia-aikaoletusta.

Historiallinen täysimatriisi (30 juuri/oppimislippu-ajoa): 31 654 passiivista koeuraa, 3 165 400 mittaustikkiä, 1 053 360 natiivia query-tikkiä. 1 666/1 666 NCA-natiivia täsmäsi, 3 332/3 332 varjoa nativeen ja 9 996/9 996 H5/8/16 kontrollia täsmällisiä. 300 detailed trace 24M haaratikkiä, 569 772 alkuperäistä E/I-reittiriviä ja 6 000 20-kanavaista yhteenvetoriviä. Kuudessa vanhassa alkuperäisessä aktiivisessa NPM/NCIS-historiajuuressa B3+ läpäisi juuritasolla 5/6 (s1–s5) molemmissa oppimislipuissa, mutta natiivien symbolivastausten monipuolisuus ei parantunut (40/232 validia, vain s2 code11, muut abstain/STOP). A1/A2 vain2/6, A3+0/6, B1 nolla aktiivista, B2 vain2/6 onnistumista ja 3/6 säilyttäen kaikkien vaiheiden aktiivisuuden, annos0/6 ja 2/6 aktiivisuus. Historiallinen ei käy riippumattoman uuden testin asemasta. Kaikki 6 877 SHA-tarkistussummaa täsmäävät.

## 5. Varannon riippumaton tase, suorituskyky ja täydellinen tila

Alkuperäisestä source-major järjestyksestä rekonstruoitiin FP32 E/I kaikille todellisille aktiivisten lähteiden synapseille; erillinen age/cohort-oracle ei käytä nsb_model.c:tä laskemaan odotettuja arvoja. 198 koko EN-koetta kuudessa kontekstissa ja 33 eristettyä open-loop koetta kaikilla H:illa. Alkuperäisen E/I:n 15 840 000 haaratikkiä bitintarkkoja; riippumattoman age/ledgerin 16 420 800 raakahaara-tikkiä täsmällisiä (max_float_delta=0/max_mass_residual=0/max_meter_delta=0). Vastaanotettu signaali=hyväksytty+hylätty, vanha varanto+hyväksytty=vaimentunut+vanhentunut+purettu+uusi varanto, molemmat etumerkit erikseen. Cap12/sign ei ylitetty. Ei saman syötteen kaksinkertaista toimitusta. 594 täyttä checkpointtia (186 varanto ei-tyhjä), tarkistetut jatkot; FNV bitintarkka. 14 virheellistä sidecaria hylättiin ja validi ei-tyhjä hyväksyttiin. 19 800 tarkistustikkiä frame/meter pois päältä sama raakamaski, core+EN+NSB-digest kuin mitatulla ajolla. Varanto H5/8/16 samat (metadata H erotetaan fys. tilasta), H0 ja varjo täsmäsivät natiiviin.

Open-loop eristettyjen syötteiden B purku vs annoskontrolli täsmälleen sama signed kokonaisannos jokaisella H:lla (ero0.0). B:llä H1→H2 E:n purettu määrä **pienenee** 21.952→21.854, koska rajallisen kapasiteetin täyttyminen ja hylkäys yhteisvaikuttavat; H5 38.623, I vastaavasti16.252/18.182/29.010. Ei monotonia-vaatimusta eikä massataseongelmaa. Closed-loop fresh active H5 B E56137.156 vs annos5 immediate41656.473; p4 E66533.088 vs43527.379. Ne eivät ole suljetun silmukan täsmäannoksia. Dominantti aktiivinen rekurrentti E tuotti B H2/H5 kaapattua I=0 näissä muutamassa testijuuressa, vaikka I-syöte muissa haaroissa edelleen vaikuttaa. B H1 active neutral69 vs native774, historiallinen p4 B1 neutral74 vs native896. Suorituskykyä ei arvioida hiljentämällä verkkoa.

**Lisämuisti:** todellinen NSBState 38 624 tavua (q38 400, metadata/counters224), EN73 416 + natiivi core182 090 =255 506 B, kokeellinen core+EN+NSB294 130 B (+15.12 %). A:n tarvitseman aktiivisen vastelaskurin teknisesti voisi esittää pienemmällä datalla (q käyttämätön), mutta toteutuksessa yhteinen sidecar on yhtä suuri; ei väitetä pienempää mitattua kulutusta. Natiivin heap arrays+EN274 036 B; NSBState:n kanssa312 660 (+14.09%), ei sisällä allokaattorimetadataa/SNet. Kokeellisen moduulin kiinteä scratch12 800 B, valinnainen observer frame70 400 B ja meter320 B.

810 000 ajastettua tikkiä (+41 472 warmup), 162 thread CPU mittausta (3×5000), valtamerkillä sama kuormitus ja actual spike count raportoitu. 
| Konteksti | Alkuperäinen µs/tikki | NSB native µs | A5 µs | B5 µs | Varjo5 µs |
|---|---:|---:|---:|---:|---:|
| fresh aktiivinen locked |83.77|88.52|88.69|107.12|107.06|
| fresh aktiivinen ON |164.39|173.63|177.77|194.84|191.42|
| historiallinen p4 locked |79.44|—|—|112.70|107.97|
| historiallinen p4 ON |158.63|—|—|192.62|200.87|
| hiljainen OFF |75.01|78.85|—|78.25|78.15|
| hiljainen ON |162.39|—|—|167.40|—|

NSB:n välitön overhead itsessään mitattava (active locked5.67%), B5 noin27.8% lisä alkuperäiseen active locked kontekstissa. CPU-arvot ovat thread CPU:n mediaaneja ja kuormitushistoria riippuu dynamiikasta, ei MHz/energiamittausta. B1 ON näennäisesti164µs mutta timed spikes0, native61000; tämä on toiminnan sammuminen, ei tehokkuusetu. Taulukon — arvojen kaikki raakaversiot branches/ledger/cpu-summary.csv. 134/134 ledger SHA-tarkistettu.

Riippumattoman varmennuksen kaikki 96 ajoa 14 688 passiivista koetta/1 468 800 tikkiä +1 029 456 natiivitikkiä, shortlisted 36 856 täydellistä checkpointtia + baseline5 032, 2 176 exact continuation +272 baseline. Native_engine/shadow3 kaikki 4 896 passiivista ja4 896 natiivia kyselyä täsmällisiä alkuperäissignaaliin ja 9 928 serialized core+EN tila identtisiä. 1 447/1 447 SHA. Ensisijaista 4/6-rajaa ei siirretty lisäsiementen perusteella.

## 6. Miljoonan tikin muisti – tärkeä uusi kontrolli

NCA-R1:n aiempi 200/35:n aktiivinen locked seed6 ja seed7 historiallinen jälki varmistettiin lähtötiloista; varsinaisessa NSB-kokeessa käytettiin alkuperäistä 100/100-kuvasignaalia. Arkistoviitteet ja uudet natiivit jatkot käsitellään erikseen. Seed7 osoitti jäljen myös ilman kontrastivahvistusta 100/100: sekä OFF/ON kahden symbolihistorian loppu4096 maskit eroavat4096/4096, bestlag ±16 edelleen4064/4064, yhteinen neutral64 kaikki64 eroavat mutta sama code3 (=11) kaikille. Seed6 natiivi100/100 sekä OFF/ON lopun maski ja yhteinen readout identtisiä glypheille/nollasyötteelle, kun taas 200/35 aiempi tulos 1737/4096 alt eroa OFF ja3277/4096 ON (ON-esimerkissä STOP-ero). Historiallinen p4/p5 native 1M tarkalleen sama; hiljaiset quiet verkot pysyvät hiljaisina. Tämä korjaa syyhypoteesin: kontrastivahvistus ei ole yleinen tai ainoa 1M jäljen syy.

H5 varannon short screen ja valittujen A2/B3 screen: 168 kummassakin, samat 28 kontekstia (22 aktiivista,6 hiljaista) ×2 mekanismia ×3 glyph0/glyph1/blank. B3 alt viime4096 maskit 14/22 aktiivisista eri ja päätös14/22 10k:ssa, A2 0/22, A5 4/22 mutta ei päätöseroa. Yhteinen neutraali probe B3 alt mask/divergence 18/14/14 100/1k/10k, päätös14/14/14; A2 alt6/1/0, päätös0. Kaikki H3 B:n vanhat altistushetken varantotagit **poistuneet viimeistään kolmannen tikin jälkeen** 84/84 (66 age3,10 age2,2 age1,6 jo tyhjä) vaikka uusi rekurrentti syöte voi edelleen pitää tuhansia yksiköitä varannossa. Varannon H5→H3 ei ole samanlainen koko dynaamisessa pitkässä kokeessa: pelkkä valintamatriisin ekvivalentti Hamming ei oikeuta tilan uudelleenkäyttöä.

| Valinta ja siemen | 1M late4096 glyph0↔1 | sama neutral64 alt | päätös-H neutral64 | native output |
|---|---:|---:|---:|---|
| A2 seed6 active locked |0/4096|0/64|0|kaikki abstain|
| A2 seed7 active locked |0/4096|0/64|0|kaikki code11|
| B3 seed6 active locked |1548/4096|39/64|0|kaikki abstain|
| B3 seed7 active locked |3277/4096|51/64|306|kaikki code11|

B3 seed6 late best±16 edelleen1532/4064 ja output late H2052; last256 3117 molemmat vs blank3151; probessa 795 molemmat vs blank760 mutta päätösryhmän neutral alt täysin sama, kun 200/35 NCA:ssa outputH25. B3 seed7 late best±16 edelleen3251/4064, output H19662; glyph0/1 period5 ja last2562101, blank aperiodinen2102; probe 523 molemmat, blank522, code11 jokaiselle. Natiivi seed7 100/100:ssa oli jo 1M historia riippumatta puskurista, A2 muuttaa käsillä olevan funktionaalisen muistiluvun nollaan kummallakin seedillä. Kaikki lukitut W/E identtiset vaihtoehtoisten ärsykehistorioiden välillä. B3:n uusiaktivoitu varanto 1M:n kohdalla ei ollut vanhaa altistussisältöä. 

Seed6 oppiva A2/1M: glyph0/1/blank late4096 maskit samat period5, last2563153, neutraali probe751 spike kaikissa, kaikki abstain. B3 oppiva: glyph0/1 late4096 ja koko q-sidecar täsmälleen samat, last2563111. Blank eroaa4089/4096, mutta best±16 lag vain35/4064 eroa (enimmäkseen vaihetta); glyph0/1 neutral793 täsmälleen sama, blank791 H64/64 ja output1014, kaikki abstain. Tämä muuntaa kaksi glyph-historiaa samaksi natiiviksi reaktioksi ja erottaa yleisen blank-attractorin. Seed6 hiljainen locked A2/B3 1M kaikki glyph0/1/blank zero late4096, q zero, sama neutral6 spike ja abstain, latent core differences mutta ei functional readoutia.

### Onko vanhan inputin data vielä puskurissa?

Kaikki 84 B3 lyhyttä tracea: merkitty altistuksen loppuhetken q poistuu viimeistään kolmessa tikissä (ikä0–3). Myöhemmässä q:ssa on uusia sähköisen rekurrenssin tapahtumia, ei miljoonan tikin takaista kuvaa. 36 completed 100k/1M kopiossa myös kaikki tuore q merkitty ja sen jäljellä oleva osa seurattu ilman ulkoista syötettä: kaikki merkityt erät hävisivät viimeistään neljännen tikin aikana (age0…4), vaikka uusi q jatkoi täyttymistä. Tämä vastaa H3:n ikämatematiikkaa. Ei pitkäaikaista muistidataa varastoituna itse puskurissa.

Kysymys on silti dynaamisesta tilasta: seed6 B3, aktiivinen locked1k, erillisessä kausaalikopiossa tyhjennettiin vain current q/pending ja sama probe vaihtui977–978 spike→0, W/E samoina. Tätä ei tehty varsinaisessa jatkuvassa koepolussa. Uusilla 10k/1M vaiheilla queue-clear ei aina muuttanut kumpaakaan glyph-readoutia (seed6/7 active locked 1M kaikki samat neutral maskit ennen/jälkeen clear), joten varannon kausaalinen tarpeellisuus on tilajaksosta riippuva eikä pysyvä muisto. Seed6 ON B3 1M blank-q4710.6 clear-copy vähensi791→3 impulse, outputH507; glyph q1507/1507 clear unchanged793. Havaittu pitkäkestoinen historia voi säilyä muuttuneessa sähköisessä/kemiallisessa attractorissa ja joskus tuore rekurrentti q ylläpitää sitä. A2: queue ei ole aktiivinen, clear on näennäisinterventio. Tilojen ero ei osoita tiettyä merkitystä, sillä riippumaton sama glyph2 ei saa erilaista johdonmukaista natiivivastausta.

### Todellinen puskurin täyttö ja viive (valintamatriisin aktiiviset locked symbolit)

Mitatut age_mass-cohortit NSBMeter.bin tiedostoista, root-painotettu signed viive ja varannon tasehistoria jokaiselta tikiltä. Täyttymä on verkon 800 haaran sign-kohtaisen kapasiteetin 800×12 osuus; peak yksittäisellä haaralla voi olla100 %. Täysi CSV delivery/NSB_R1_varannon_viive_ja_taytto.csv. 

| B-horisontti | Massapainotettu E/I purkuikä (tikki) | E-varannon keskitäyttö | kokeen sisäinen keski-peak | E hylätty/tarjottu | 
|---|---:|---:|---:|---:|
|1|1.000/1.000|4.82%|53.49%|15.47%|
|2|1.832/1.663|21.89%|50.66%|17.63%|
|3|2.391/1.988|27.75%|50.25%|17.46%|
|5/8/16|2.391/1.988|27.75%|50.25%|17.46%|

I-hylkäys 0 näissä valintakohortin glyph-ajoissa (ei yleinen takuu). Toistuvasta aktiivisuudesta huolimatta rajattu erillinen varanto ei voi kasvaa hallitsemattomasti, jokainen haaran etumerkkikohtainen massa max12 ja jokainen kohortti purkautuu tai vanhenee. Koko fysiologinen rekurrentti aktiivisuus voi silti lukkiutua tai sammua, kuten B1 ja annoskontrolli osoittivat. Laskennallisia signaaliyksiköitä, ei fyysinen molekyylin massatase.

Muistin lopullinen koepeitto: 426 toteutettua trajektoria (sis.5 smoke), 52 876 440 päätutkimuksen raakatikkiä. 7 669 core+EN+NSB tilatallennetta FNV-verifioitu, 85 identtistä jatkuvan jatkon entryä, kaikki 60 selected long (24×1M ja36×100k), kaikki 25 aiemmin puuttunutta natiivia miljoonan tikin jatkoa. 52 uniikkia aiempaa arkistopolkua varmistettu SHA:lla ja täydellisellä datalla, ei laskettu niitä uusiksi pitkiksi simulaatioiksi. 21 112 fysiologista ryhmävertailua, 728 varantoryhmää, 700 recovery matched, 476 probe comparison, 1 428 clear+heldout queryä (1298 abstain,114 code11,16 code00, ei code10, ei STOP näissä kyseisissä query-urissa). Lukituilla vaihtoehtoisilla kuva-/blank-historioilla W/E yhtä suurten lähtötilojen kohdalla bitintarkasti identtiset.

| Valittu mekanismi | Havaittuja 100k alt loppumaskieroja | 100k yhteinen probe ero | 1M alt loppumaskieroja | 1M yhteinen probe ero | 1M native code alt |
|---|---:|---:|---:|---:|---:|
| A2 |0/10|0/10|0/4|0/4|0|
| B3 |4/10, output4|4/10, output3|2/4, output2|2/4, output1|0|

42/42 recent-current-q-tagged kopiota 100k/1M: kaikki merkityt erät hävinneet viimeistään neljännen tikin aikana (15 jo tyhjää,2 age1,5 age2,17 age3,3 age4), vaikka uusi sähköinen rekurrentti syöte voi täyttää varantoa. B3 clear-probe muutti 100k 9/30 ja1M 1/12 kopiota. 1M muutos oli edellä seed6 ON blank791→3, ei lukittujen seed6/7 glyph0/1:n neutraali probe-ero. Näissä 1M testatuissa konteksteissa varannon tyhjäksi tekeminen ei selitä glyph-historian eroa pelkkänä vanhan datan lukemisena, eikä natiivin eri koodin puuttuessa osoita oppimista. Historiallinen p4/p5 ja muut lyhyemmät selected kontekstit ajettiin 100k:hon. Emme väitä miljoonan tikin tulosta jokaiselle historialliselle lähtötilalle.

## 7. Tekninen arvio ja seuraavan vaiheen raja

A hidastaa olemassa olevaa vaimennusta, mutta se voi vahvistaa jo kyllästynyttä rekurrenttia dendriittivirtaa ja samalla vähentää symbolieroa. B vähentää leikkautumista ja siirtää joitakin saapuvia eroja vastaanottokykyiseen hetkeen niin, että eri aktiivisuustilat syntyvät alkuperäistä helpommin. H1/H2 menettää kuitenkin suuren osan aktiivisuuden ylläpidosta; H3+ muuttaa toiminnallista rytmijärjestystä, ei pelkästään "säästä muistia". Etumerkkikohtaiset varannot estävät yksinkertaisen vuototilassa tapahtuvan signaalin kopioinnin, mutta signed E/I, kyllästyminen ja alkuperäiset kemiavaiheet tekevät järjestelmästä edelleen voimakkaasti epälineaarisen. 53.36 % pienempi clipping on mitattu hyöty, ei yleinen takuu.

B3:n lupaava discoveryn 4/6 ja historiallinen 5/6 eivät riitä kumoamaan riippumattoman 3/6 tulosta; lisäjuurten 6/11 ei muuta hyväksymisrajaa. Sallitun annoskontrollin closed-loop toteutuneet massat eivät täsmää, joten puuttuu täysi kausaalinen eristys viivästyksen ja muuttuneen rekurrenssin välillä. Hyväksyttyjä asetuksia ei löytynyt. Aiemmin havaittu fysiologinen jälki voi jo olla voimassa 100/100:lla ilman bufferia tai kontrastia. B muuttaa tähän asti havaitun jäljen toimintatapaa, eikä paranna luotettavasti sen natiivia käyttöä. A voi poistaa havaittavan funktionaalisen jäljen, vaikka sisäisiä tilamuuttujia jäisi eri arvoihin.

Oma tekninen näkemykseni: tutki tulevaisuudessa erillisesti *miksi samat kaksi päätösattractoria toistuvat kaikista neljästä symbolista*, eikä vain miksi saapuva signaali vaimenee. Säilytä signed E/I ja sama todellinen ulkoinen informaatio. Tämän tutkimuksen perusteella en hyväksy pysyvää puskuri-, vahvistus-, kynnys- tai oppimismuutosta. Erillistä NSP-R1-tutkimusta ei käynnistetty. STOP ja aiemmat P4–P6-rajoitukset muuttumattomat. Täydellinen havaintoaineisto on toimitettu arvioitavaksi ennen seuraavan mekanismin hyväksyntää.

## 8. Lopullinen aineisto ja eheys

Muistihaaran 13 886/13 886 SHA256 tiedostotarkistetta, 159 input/engine tarkistetta. Natiivi ulostulo 1 636/1 636, baseline 581/581, matrix236/236, ledger134/134, historical6 877/6 877, validation1 447/1 447. Kaikki valmiit. Koko alkuperäisen Ghost_Micro_Lab-puun 365 639/365 639 alkuperäistä tiedostoa täsmää SHA256:lla, ei yhtään virhettä. Koko alkuperäispuun tiedostojen lukumäärä sama. Uuden tutkimuskansion ulkopuolelle ei kirjoitettu mitään. 

Täydellinen paikallinen tutkimusarkisto: 
~/Ghost_Micro_Lab/NSB_R1/delivery/NSB_R1_TAYSI_RAAKADATA.zip 
Analysoitava pienempi ZIP = päätulosraportti, kaikki taulukot ja kuvaajat, lähdekoodit, edustava raw mask ja puskuri, 280 WAV. Täysi ZIP sisältää kaikki uudet raakajäljet, täydet core+EN+NSB tilat, lähdekoodit, keskeytyneet tai epäonnistuneet tekniset kokeet ja tarkistussummat. Manifesti SHA256 ja jokaisen ZIP-jäsenen CRC+SHA varmistettu ennen toimitusta; erillinen SHA256-tiedosto täysarkistolle. 

**Tutkimus valmis; ei tuotantokertoimien, kynnysten tai oppimismekanismien pysyvää muutosta. NSL, NSP, R4.2 ja R17 eivät käynnisty.**
