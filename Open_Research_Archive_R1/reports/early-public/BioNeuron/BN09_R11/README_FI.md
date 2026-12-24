# Ghost Micro Lab – BN09 R11: oppimisen ensimmäinen kontrolloitu koe

## Tarkoitus

Ghost/Ghost network tavoite on yhtenäinen, biologista toimintaa jäljittelevä, kokemuksista oppiva hermoverkko. R11 ei lisää kielimallia, erillistä päätöksentekijää tai valmiiksi opetettuja painoja. Sillä testataan rajattu edellytys: muuttaako kokemuksesta saatu kemiallinen palaute verkon valintoja luotettavasti? Tämä ei osoita vapaata tahtoa, tietoisuutta tai itsenäisiä tavoitteita.

## Ajo Bazzitessa

Pura kansio Ghost_Micro_Lab/BioNeuron-hakemistoon. Siirry BN09_R11-kansioon ghost-micro-dev-kehityskontissa ja aja:

    bash run.sh

Tarvitaan Zig (zig cc) tai GCC, bash ja tavallinen C-standardikirjasto. Oletusarvoisesti yritetään käyttää CPU:ta 2 tasksetilla, jos käytettävissä. BN_CPU=3 bash run.sh vaihtaa suorittimen. BN_SHORT=1 bash run.sh tekee vain lyhyen teknisen kokeen kahdella siemenellä; se ei voi läpäistä tieteellistä pääkriteeriä.

Ajo kirjoittaa uuden yksilöllisen logs/R11-...-hakemiston. Se ei koske olemassa olevaan Ghostin verkkoon eikä vanhoihin BN09-versioihin. Onnistunut koeajo (exit 0) ja osoitettu oppiminen (PRIMARY PASS) ovat eri asioita.

## Rakenne

- 100 BN09-neuronia; 9900 uniikkia suunnattua synapsipaikkaa, ei itsesynapseja.
- R09:n wide FP32/FTZ-ydin, 8 paikallista dendriittihaaraa, 20 kemiallista kanavaa, reseptoriadaptaatio, homeostaasi ja plastisuus säilytetty.
- 30 kemiallista aluetta; alkuperäinen aluejako ja vapaa lähdekohtainen synapsimetatieto. Ei uutta rakenteellisen plastisuuden sääntöä tai automaattista uudelleenkytkentää.
- Neuronit 0–9 ja 10–19: kaksi ärsykeryhmää. 20–79: välineuronit. 80–89 ja 90–99: kaksi luettua toimintoryhmää. Kaikki ovat samaa verkkoa.
- Lähtöpainojen rakenne suosii aistien yhteyksiä kumpaankin toimintaryhmään symmetrisesti; pieniä siemenestä riippuvia satunnaiseroja sallitaan. Oikeaa toimintoa ei anneta alustukselle eikä hermoverkon ytimelle.

## Koemenetelmä

Kuusi kiinteää siementä; puolilla ympäristön tehtävä on 0→0 ja 1→1, puolilla päinvastoin. Kaikilla vertailuhaaroilla on sama lähtötila, harjoitusärsykkeet ja satunnaiset harjoittelun toimintaryhmän lisäsyötteet. Harjoittelussa 200 yritystä ja käänteisessä tehtävässä toiset 200. Yksi yritys: 36 tikkiä ärsykettä ja toimintaryhmien piikkien laskentaa, jonka jälkeen 16 tikkiä koko verkkoon annettavaa yhtäläistä positiivista tai negatiivista DA-poikkeamaa perustasosta. Lisäsyöte on ulkoisesti satunnaistettu eikä tavoitetieto. Ulkoinen ympäristö määrittelee onnistumisen; koodi ei korjaa painoja tavoiteluokan mukaan. Tasapeli on virhe.

Vertailut:
1. reward: todellinen valinnan jälkeinen kemiallinen palaute, synaptinen oppiminen päällä.
2. off: todellinen palaute, synaptinen oppiminen lukittu; reseptorit/homeostaasi voivat silti muuttua.
3. yoked: todellisen palautehaaran +/−-palautteet sekoitetaan; sama määrä positiivisia ja negatiivisia palautteita, mutta järjestys irti omista valinnoista.

Harjoituksen ulkopuolinen 80 yrityksen arviointijoukko per siemen: ärsykeamplitudin vaihtelua, kaksi pois jätettyä aistineuronia, ei toimintovihjettä, palautetta tai synaptista oppimista. Sama arviointijoukko ennen/jälkeen; ei käytetä painojen harjoittamiseen eikä portteja muuteta tulosten perusteella. Päämittaus siirtää *vain* harjoitellut painot alkuperäiseen hetkelliseen tilaan; lisämittaus siirtää myös reseptorit ja kynnykset. Jokainen harjoitusepisodi alkaa keinotekoisella hetkellisen tilan nollauksella; tämä ei ole jatkuvasti toimivan mielen malli. Painot, hitaat reseptorimuutokset ja kynnys säilyvät episodien välillä. Tallennus tarkistaa samojen opittujen parametrien paluun tiedostosta; se ei ole täydellinen aivotilan checkpoint. Hiljaisen jakson (2000 tikkiä) jälkeen painojen suoritusta arvioidaan uudelleen. Lopuksi harjoitellaan käännettyä ympäristötehtävää.

## Ennalta määritetyt hyväksymisehdot

Päämittauksen oikeiden valintojen osuus >=70 %, parannus lähtötasoon >=15 prosenttiyksikköä, ero kumpaankin kontrolliin >=15 prosenttiyksikköä, molemmat aistiärsykkeet >=60 %, vähintään 4/6 siementä voittaa kumpikin kontrolli >=10 prosenttiyksiköllä. Säilymisessä lasku enintään 10 prosenttiyksikköä JA päätestin läpäisy. Käännöstehtävässä >=65 % JA päätestin läpäisy. Nämä ovat projektin testikriteerejä, eivät tilastollinen todistus yleisestä oppimisesta.

## Toteutunut vertailuajo (GCC, paikallinen testiympäristö, 21.12.2026)

| Ehto | Lähtö | Painot | + reseptorit ja kynnykset | Hiljaisen jakson jälkeen | Käännös |
|---|---:|---:|---:|---:|---:|
| reward | 31.25 % | 56.04 % | 50.63 % | 56.04 % | 47.29 % |
| off | 31.25 % | 31.25 % | 16.04 % | 31.25 % | 20.62 % |
| yoked | 31.25 % | 48.12 % | 42.08 % | 48.12 % | 48.75 % |

- Mekanismikoe: identtisen ärsykkeen jälkeinen vastakkainen DA-palaute johti 2970 erilaisen synapsipainon tulokseen 9900 paikasta.
- PRIMARY NOT DEMONSTRATED: ero satunnaistettuun palautteeseen 7.92 prosenttiyksikköä, vain 3/6 siementä ylitti siemenkohtaisen portin; ärsykekohtaisesti 58.75/53.33 %.
- RETENTION ja REVERSAL eivät läpäisseet (päätestiä ei osoitettu); painoilla saatu tulos säilyi hiljaisen jakson aikana.
- Tallennus/palautus ja tilan validointi läpäisivät. Lukitussa haarassa ei muuttunut yksikään synapsipaino.
- Tasapelit: aluksi 231/480, reward-haarassa 50/480 ja yoked-haarassa 33/480. Vain valinnan antaneiden yritysten osumatarkkuus oli aluksi 150/249 = 60.24 %, reward-haarassa 269/430 = 62.56 % ja yoked-haarassa 231/447 = 51.68 %. Suuri osa raakamittarin parannuksesta syntyi tasapelien vähenemisestä. Tämä tarkentava laskelma on jälkikäteen tehty diagnoosi, ei uusi läpäisyportti.
- Yhdessäkään haarassa ei syntynyt piikkejä 2000 tikin hiljaisen jakson aikana keinotekoisen episodinollauksen jälkeen. Tämä ei kerro, olisiko toisella topologialla tai jatkuvalla tilalla spontaania aktiivisuutta.
- Ei osoitettua luotettavaa tehtäväoppimista. Receptorien/kynnysten lisääminen ei parantanut tulosta tässä asetelmassa. Ei syytä kasvattaa verkkoa miljooniin neuroneihin ennen mekanismin diagnosointia.

Seuraava ehdotus (R12): erottele valintaan johtaneen reitin kelpoisuusjäljet laajasta plastisuudesta, mittaa oikean ja väärän toimintoreitin muutokset ja takaisinkytkennän ajoitus. Mittaa samalla toimintojen erotus, tasapelit ja reseptorimuutokset. Vertaile ennakkoon päätetyillä kriteereillä ennen kuin kasvatetaan kokoa; säilytä R11 vertailuna.

## Tiedostot

src/: omat aiemmat BN09-ydintiedostot ja R11:n task.c-koe.
run.sh: käännös ja ajo.
reference_results/: oikeasti ajetun täyden paikallisen kokeen tekstit ja CSV-tulokset; ei valmiiksi koulutettuja painoja. Omassa ajossasi syntyvät learned_* -tiedostot sisältävät parametrit mutta eivät koko jatkuvan verkon tilaa. CSV:n desired on ympäristön oikea vaihtoehto, chosen on piikkilaskennan valinta (−1 = tasapeli).

BC-250:llä Zig-käännöstä ei ole tässä testattu; paikallinen vertailu tehtiin GCC:llä. Koneen ja kääntäjän erot voivat vaikuttaa liukulukutuloksiin.
