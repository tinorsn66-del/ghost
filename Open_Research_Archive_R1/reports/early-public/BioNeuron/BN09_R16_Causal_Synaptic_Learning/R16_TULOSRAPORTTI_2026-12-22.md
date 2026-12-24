# Micro Ghost R16 — Causal Synaptic Learning

22.12.2026, Bazzite, paikallinen kone. **Tutkimuskierros toteutettu, P4 ei läpäisty.** Hyväksytty suunnitelma: [PRIVATE REFERENCE REMOVED] ; research collaborator hyväksyi toteutuksen klo 23:05. Kaikki 100 neuronia, 9 900 paikkaa, 8 dendriittihaaraa, 6 porttitilaa, 30 kemiallista aluetta ja 20 neurokemiallista kanavaa säilytetty. Ei oikeiden vastausten koodaamista, ei uutta käyttäytymismallia, ei alkuperäisten tilojen korvaamista, ei verkon kasvatusta. GNCA R1 on eri projekti eikä vaikuttanut tähän tutkimusasetelmaan.

## Portit

| Portti | Tulos |
|---|---|
| P0 | Aiemmat tiedostot ja R15:n lähde- ja tilamanifestit tarkistettiin lähtövaiheessa, kunkin haaran yhteydessä sekä lopuksi. |
| P1 | 432 instrumentoidun C0-tehtävän alku- ja lopputiivisteet, tulos, piikit ja tikit vastasivat tarkasti alkuperäistä R14-aineistoa. Uusi checkpoint v3 säilyttää kontribuutiojäljen, satunnaissiementilan, parametrin ja kokeellisen säännön. Aktiivisen tilan lisätestissä 20 jatkotikkiä identtiset, vanhan version, ylipitkän, katkenneen ja yhteensopivaksi tarkistussummatun mutta NaN-jäljen sisältävän tiedoston hylkäys, ylikirjoitussuoja. Ydinkokeeseen 718 tilatalletetta, erillisten haarojen checkpointit lisäksi. |
| P2 | Sama CPU/FP32-fysiologia; C0 ja mittauksen on/off-täsmätestit läpäisty. Uuden oppimisen eri tilannekehitys on tarkoituksellinen eikä virhe numeerisessa viitereitissä. Ei GPU/RISC-V-vahvistusta. |
| P3 | Kattavuusraportti kaikista 9 900 paikasta, 100 neuronista, kuudella kalibrointi- ja kuudella vahvistussiemenellä; ryhmä- ja reittiestokokeet. Toiminnalliset luokitukset eivät ole globaalisti todistettuja. |
| P4 | FAIL jokaisessa uudessa oppimishaarassa, alkuperäinen vertailurata ja hyväksymisraja muuttumattomana. |
| P5/P6 | Virallisiin hyväksyntäkokeisiin ei edetty. Muisti- ja pulssidiagnostiikka suoritettiin erillisinä hyväksyttyinä hypoteesikokeina, ei P5/P6:n läpäisyväitettä. |

## 1. Oppimisen kontribuutiojälki ja erilliset säännöt

Ensimmäinen C1 mittaa paikallisen dendriittimarginaalin muuttumista ja kohdistaa kelpoisuusjälkeä toteutuneelle kontribuutiolle. Kuuden erillisen kalibrointisiemenen 24 tehtävän aineistosta laskettiin 8 484 992 ei-nollamarginaalin 90. prosenttipiste κ=0,566591144 ennen varsinaisten haarojen ajoa. Ydinkokeiden 111 746 lähdesilmukkajärjestyksessä laskettua vertailupoistoa eivät ylittäneet 1e-5 toleranssia (suurin absoluuttinen poikkeama 9,5367e-7), ei vastakkaisen etumerkin virhettä. Tämä on yhden paikallisen vaikutuksen approksimaation tarkistus, ei näyttö tehtävänratkaisun kausaalisuudesta.

| Haara | Onnistui / 132 | Ei-triviaali / 60 | P4 |
|---|---:|---:|---|
| R14/R15 lukittu + palaute | 46 | 4 | vertailu |
| R15 lukittu ilman palautetta | 50 | 7 | vertailu |
| C0 alkuperäinen | 25 | 6 | FAIL |
| C1 kontribuutiojälki | 48 | 6 | FAIL |
| C1R merkkiluokan sisäinen sekoitus | 49 | 5 | FAIL |
| C-Z nollapaikan herkkyys + C1 | 50 | 7 | FAIL |
| C1R-S sekoitus myös nolla/ei-nolla-erittelyllä | 51 | 6 | FAIL |
| C1 ilman ulkoista palautetta | 48 | 6 | FAIL |
| C-Z ilman ulkoista palautetta | 47 | 4 | FAIL |
| C-Time vain päätösjäljen kartunta | 23 | 7 | FAIL |
| C-TimeCtrl siirretty esto | 26 | 6 | FAIL |
| C-I vain inhiboivan vahvuuden oppiminen | 17 | 5 | FAIL |
| C-I-P inhiboiva sekoitettu jälki | 29 | 5 | FAIL |

Kaikki 6 siementä / 72 tehtävää / haara, 2 harjoituskierrosta, 1 lukittu arviointi, ei tilaresettejä. C1R-S 51/132 on vain 1 onnistuminen enemmän kuin lukittu ilman ulkoista palautetta; vaikeiden tehtävien tulos 6/60. Yksikään uusi haara ei saavuttanut alkuperäisen lukitun vertailun +15 prosenttiyksikköä (66/132 tässä aineistossa), jokaisen tehtäväperheen 50 % eikä 4/6 siemenen +10 pp. C1, C1R, C-Z ja C1R-S palautteella täyttivät mahdottoman STOP:in 60 % ja vähintään 15 pp STOP-eron, mutta se ei riitä P4:ään. Täydellinen koneellisesti luettava arvio `logs/evaluation-R16.json`.

### Päivitysbudjetti on erillinen vaikutus

R16:n tikittäinen painoliike (ei tehtäväkohtaisen nettopainomuutoksen summa): C1 2 998,199; C1R 3 210,322 (+7,075 %), C-Z 2 965,201 (−1,10 %), C1R-S 2 528,449 (−15,67 %). Kaikkien aiemmin tehtyjen C1/C1R/C-Z-ajojen endpointit täsmäsivät myös instrumentoidussa uudelleenajossa. C1R ja C1R-S eivät siis ole suljetun silmukan 5 %:n toleranssin sisällä. Uuden kohdistuksen paremmuutta ei osoitettu. Nollan mukaan ositettu satunnaissekoitus ylläpitää C1:n nollapaikkojen pysähtynyttä tilaa, joten kontrolli on täsmällisempi kuin alkuperäinen sekoitus, mutta budjetin ero säilyy.

Kiinteä C1-impulssitoisto: 24 444 tikkiä, 241 995 600 synapsi-tikkiparia, jokaisessa paino, eligibility ja kontribuutiojälki rekonstruoitu bittitarkasti varsinaiseen C1-tilaan. Erillinen sekoitettu varjotaulukko käytti samoja piikkejä ja kemiaa, ja todellinen päivitysliike sovitettiin neljään merkkiluokkaan (eksitatorinen/inhiboiva × vahvistava/heikentävä). Suurin siemen-luokkakohtainen suhteellinen budjettiero 3,1364e-6 (~0,000314 %). Varjopainot eivät vaikuttaneet takaisin fysiologiaan; tämä osoittaa budjetin sovittamisen teknisesti mahdolliseksi, ei tehtävän ratkaisemisen hyötyä samalla budjetilla suljetussa silmukassa.

C-Time ja C-TimeCtrl kiinteässä toistossa 1 872 estettyä tikkiä kummassakin, mutta painojen todellinen liike erosi 25,59 %. Suljetussa silmukassa C-Time voitti siirretyn kontrollin yhdessä ja hävisi neljässä tehtävässä (127 samaa). Yksi tarkkuustasapaino onnistui verrattuna nollaan kontrollissa, ei riitä osoittamaan yleistä hyötyä. Tulos ei tue oletusta, että palautteen aikaisten uusien jälkien esto itsessään parantaisi tehtäväoppimista. C-I:n mahdottomien STOP nousi 10/12:een mutta ratkaistavien STOP 81/132:een. Inhiboivan shufflen päivitysbudjetti erosi 237,7 % ja koko budjetti 40,2 %. E/I-häiriötä tai hyötyä ei voi kohdistaa pelkästään siihen, mitkä synapsit valittiin.

## 2. research collaborator nollapainohypoteesi: vahva näyttö rakenteellisesta umpikujasta

Kuudessa alkuperäisessä verkossa oli yhteensä 45 726 alun perin nollapainoista paikkaa (59 400 paikkaa yhteensä). C1:n kontribuutiojälki ei nostanut **yhtäkään** nollapaikkaa nollasta. C1R-S, joka ei sekoita nollapainoisia ja toimivia keskenään, ei myöskään. Nollapaino ei tuota panosta, z=0 ei kirjoita kelpoisuutta, joten tyhjä paikka on absorboiva tila tässä säännössä. Tämä on mekanismin varsinainen heikkous, ei kaikkien kontribuutiopohjaisten menetelmien yleinen ominaisuus.

| Haara | Alun perin nollia, jotka ovat ei-nollia harjoituksen jälkeen | abs(w) ≥ 0,001 | abs(w) ≥ 0,01 |
|---|---:|---:|---:|
| C1, ulkoinen palaute | 0 | 0 | 0 |
| C1R, ulkoinen palaute | 34 303 | ei tässä mitattu | ei tässä mitattu |
| C-Z, ulkoinen palaute | 36 848 | 2 577 | 289 |
| C-Z, ei ulkoista palautetta | 24 682 | 0 | 0 |

C-Z:n erillinen satunnaistettu potentiaalisen herkkyyden mitta käyttää ±0,02 kuvitteellista panosta todennäköisyydellä 1/32 aktiivisista nollasynapseista. Se ei ruiskuta kyseistä impulssia todelliseen verkkoon tai kerro tehtävän oikeaa vastausta. Näin reitti voi saada jälkeä ja oppia myöhemmin todellista painoa. Toisaalta tämä on tarkoituksellinen uusi rekrytointimekanismi eikä väite, että reitit syntyivät ilman ohjelmoitua plastisuussääntöä.

C-Z:n harjoitellut verkot arvioitiin yhteisistä tiloista 1 152 kopiokoetta: 288 yksilöllistä assessment-tehtävää (6 siementä × 24 kahdella palautehaaralla) × neljä estoa (sham, kaikki uudet, abs≥.001, abs≥.01). Uudet reitit todella välittivät impulssipainoja: ilman palautetta 2 412 175 välitystä ja palautteella 3 598 466 sham-kontrollien assessment-ajoissa. Ilman palautetta kaikkien uusien painojen kokonaisabsoluuttinen massa oli vain 0,671 (kuusi verkkoa); takaisin kytkentä voi siis olla erittäin heikko. Kaikkien uusien reittien estäminen ei muuttanut yhtään onnistunutta tehtävää epäonnistumiseksi eikä toisin päin kummassakaan haarassa. Palautteellisessa haarassa kokonais- tai ≥.001-maskilla muuttui yhden tehtävän lopputulos, ei onnistuminen. Tämä on erillinen osoitus siitä, ettei 36 848 ei-nollapainoa tarkoita 36 848 hyödyllistä uutta reittiä.

C-I:n 9 119 alun perin nollapainoista inhiboivaa paikkaa: C0 rekrytoi 5 740, C-I 0, C-I-P sekoitus 8 489. Myös inhiboiva katkoton panokseen perustuva sääntö voi synnyttää absorboivan nollatilan. C-I:n painojen nollan ylittäneiden tikimäärien lukeminen rekrytoinniksi olisi väärin: osa on alun perin toimivien painojen nollaan palaamista ja uudelleen aktivointia. Tämä erotettiin alkutopologian perusteella.

## 3. Yksittäin heikot synapsit yhdessä ja voimakkaiden reittien haitta

6 riippumatonta kalibrointi/holdout-paria, 42 ainutkertaista testitehtävää, 33 haaraa/tehtävä: 1 386 kiinteän syötteen koetta ja 1 386 suljetun silmukan koetta. Sham täsmäsi joka tikillä, aktiivisen ryhmäeston checkpoint palautui tarkasti. Pakotetussa kahden reitin kontrollissa estettiin täsmälleen +0,75 yhtä haaraa kohti; yhden reitin ryhmämaski vastasi S1:tä.

Siemen 29837, precision bounce tehtävä 12: neljä samaan dendriittihaaraan päätyvää heikkoa synapsia yhdessä estettäessä muutti toimintovalinnan 2 → WAIT. Jokainen yksittäinen esto säilytti toiminnon 2. Yhteinen muutos neljä lisäimpulssia, yksilöllisten estojen summa nolla; ratkaisemattoman tehtävän lopputulos ei silti muuttunut. Samalla tehtävällä matched satunnainen neljän heikon ryhmä muutti myös 2→WAIT. Siksi on näyttö ei-additiivisesta paikallisesta toiminnasta ja valinnan yhteisvaikutuksesta, mutta ei siitä, että juuri saman haaran ryhmä olisi ratkaiseva oppimiselle. Vain 7/42 kontrollia onnistui. Neljän yhtenäisen ryhmän impulssiepäadditiivisuus 7/42 vs satunnainen 2/42. Ryhmäkokeessa 168 vahvaa eksitatorista ja 168 voimakasta inhiboivaa synapsia, sekä yhtä suuret satunnaiskontrollit: ei yhtään onnistumisen parannusta tai menetystä; yksi vahvan positiivisen reitin esto muutti ensimmäistä valintaa. Voimakas paikallinen kontribuutio ei osoita hyödyllisyyttä, mutta tehtävähaittaa ei saatu tässä aineistossa vahvistettua.

## 4. Spontaani aktiivisuus, muisti ja tilan historia

M1/M2: kuuden siemenen pulssittomien aistialtistusten jälkeen 10 000 neutraalin tikin yli säilyi familiar ON -haarassa keskimäärin 13,856 painojen L1-muutosta ja 277 alun perin nollapainoista ei-nollaksi muuttunutta paikkaa. Shuffled ON: 14,274 ja 261,5. Lukittu: ei painomuutosta. Familiar-tulos 0/6 kaikissa mittauksissa; novel 1/6 viiveellä 1000 molemmilla lukitsemisilla. Painojen vaihto yhteensopivien diagnostisten tilojen välillä muutti vastauspiikkien jakaumia hieman, ei varmennettua tehtävämenestystä. 198 kanonista tilatallennetta + jatkotarkistus. Painomuutos ilman ulkoista onnistumista on mahdollista, mutta pysyvää toiminnallisesti hyödyllistä muistia ei vielä ole osoitettu.

M1b: alusta alkaen ärsykkeetön verkko 0 piikkiä 11 080 tikissä/siemen. Pulssittoman aistialtistuksen jälkeinen lukittu prime hiljeni 0–3 tikissä. Neljä aiemmin opitun R15-kurssin tilaa (17710,18419,19128,20546) jatkoi tulittamista ajanhetkeen 9999/10000 myös painot lukittuina ilman uutta aistisyötettä tai palautepulssia. Viimeisen 9 000 tikin aikana yhteensä 531 325 piikkiä lukittuina ja 531 640 oppivina. Oppivassa aiemmin opitussa haarassa keskimääräinen painoliike lähtötilasta 369,430; lukitussa nolla. Varsinainen tehtäväprobe 1/6 familiar ja 0/6 novel molemmilla. Aiempaan historiaan sisältyi mahdollisesti ulkoista palautetta, joten tämä ei todista täysin palautteettoman aktiivisen tilan alkuperää.

Yllättävä kontrolli: siemen 19837 ei muodostanut yhtään uutta piikkiä startin jälkeen, mutta sen painot liikkuivat silti L1 14,526. Kelpoisuusjälki ja jäännöskemia voivat siis edelleen kirjoittaa historiaa myös hiljaisessa tilassa. Aktiivisissa tiloissa DA:n aluekeskiarvo neutral-10k oli 0,324–0,407 vs baseline 0,25. Pitkän aikavälin omaehtoisen aktiivisuuden tutkimuksessa on tärkeää eristää aiempi ulkoinen palaute, toistuva sisäinen aktiviteetti, homeostaasi, kemia ja todellinen oppiminen. Ei päätelmää tunteista, tahdosta tai tietoisuudesta.

## 5. Kemiallisen palautteen vaikutus seuraavaan tehtävään

1 320 koetta samat A-checkpointit, B:n ensimmäisen ikkunan toistot täsmäsivät. Positiivinen A-pulssi vs sham muutti B:n ensimmäistä valintaa 13/48, tehtäväonnistumiset +3/−5; siirretty positiivinen pulssi +2/−6, 8/36 valintamuutosta. Lukitussa painotilassa 1000 neutraalin tikin jälkeen pulssi muutti ensimmäistä toimintoa 2/6 ja yhden aiemman onnistumisen epäonnistumiseksi; jäljellä oleva kemia on vaikutusehdokas. Oppivien painojen L1-muutos 1000 tikissä positiivisella pulssilla 40,55 vs sham 1,53; samaa pulssia siirrettäessä 1,53 (nimellinen ja mitattu annos kirjattu). Ajallinen vaikutus, ei oikea/mieluinen tunnekoodi.

20 yksikanavaista kontrollia 960 haaraa. Esimerkit: GABA 4 onnistumisen parannusta, 0 menetystä 48 parissa, −578 piikkiä; ORX 2 parannusta, 6 menetystä ja +1961 piikkiä. Nämä ovat eksploratiivisia, korreloivia toistoja, eivät vahvistettu universaali vaikutus. Alkuperäisen positiivisen kohortin kaikki donor-pulssit olivat positiivisia, joten F3 toisti F1:n (dokumentoitava kokeen rajoite). Täydentävä erillinen negatiivisten A-tapahtumien koe: negatiivinen normaali pulssi 3/48 valintavaihdosta ja yksi parannus; siirretty negatiivinen 3/36 ja ei onnistumisen muutosta. Positiivinen luovuttaja F3 muutti toimintoa 13/48 ja paransi yhtä. Positiivisen ja negatiivisen pulssin nimellinen absoluuttinen annos sama, mutta kanavajakauma ja toteutunut leikkautunut annos erilainen; ei dose-matched P5-yoked-väitettä.

## 6. Mitä tehdä seuraavaksi — ei uutta toteutusta näiden P4-tulosten perusteella

Erottaisin jatkossa uuden reitin syntymisen, reitin tosiasiallisen käytön ja sen toiminnallisen valikoitumisen. C1:n nollalukko pitää purkaa mutta C-Z osoittaa, että suhteellisen massiivinen uusien tilapaikkojen synty ei automaattisesti tuota hyötyä. Pienimmät uudet painot eivät yleensä vaikuta tehtävämenestykseen. Testaa erikseen ajallisen kreditin ja rekrytoinnin jälkeen paikallisen kontribuution pysyvyyttä ja sitä, mitkä reitit auttavat vai estävät todellisen toimintovalinnan. Tarvitaan myös diagnostiikka, jonka lukittu vertailu onnistuu riittävän monessa tehtävässä; alkuperäistä P4-rataa ei muuteta. Varsinaisen samabudjettisen suljetun silmukan kokeen tekninen kontrolli on vielä kehityskohde. Spontaanin aktiivisuuden stabiliteetti ja muistin hyödyllisyys mitataan erikseen, ei pelkkää piikkimäärää tai ei-nollapainoja palkita.

## Tiedostot ja toistaminen

`run_core.sh`, `run_restore_extra.sh`, `tests/evaluate_r16.py`, `src/r16_*`, `experiments/PROTOCOL.md`, `logs/core-*`, `logs/evaluation-R16.json`, `branches/new_routes`, `branches/budget`, `branches/live_budget`, `branches/group`, `branches/coverage`, `branches/inhibition`, `branches/timing`, `branches/memory`, `branches/feedback`. Jokaisen haaran protokolla, source SHA, raakadata, tilat, ajot ja verifierit on erillään. Käännösten varoitukset, timing/inhibition CSV-otsikkovirhe ja korjaus, muistiharan suhteellisen polun tarkistusvirhe ja korjaus, palautehaaran donor-rajallisuus, arviointiskriptin here-doc-virhe säilytetty/dokumentoitu. R16:n hyväksymisrajoja ei korjattu tulosten perusteella.

## Täydennys: kaikkien paikkojen kontribuutio- ja vaihetilasto

`branches/coverage/logs/coverage-20261222-231240-935845/`: 12 riippumatonta kalibrointi-/holdout-referenssirataa, 864 jatkuvaa tehtävää. Mittaus päällä ja pois päältä 113 244 täsmällistä tikkiä, myös scratch-tila; 105 989 lähdejärjestyksessä laskettua poistovertailua, suurin virhe 9,54×10⁻⁷, ei etumerkin virheitä toleranssin yli. 475 200 raakaa synapsi×vaihe-riviä, 4 800 neuroniriviä ja 960 kemiariviä. Kaikki 118 800 siemen–synapsipaikkaa kartoitettiin: 116 127 havaittavasti lauenneen lähteen paikkaa, 115 119 ainakin kerran ei-nollana välittynyttä, 114 622 ainakin kerran paikallisen abs(m)>1e-5 vaikutustoleranssin ylittänyttä paikkaa; 4 178:lle ei havaittu kynnysarvon ylittävää paikallisvaikutusta, mikä ei todista tarpeettomuutta. Alkuperäisen kontrollioppijan 91 772 alun perin nollapaikasta 89 667 oli joskus ei-nolla, 88 199 ylitti joskus paikallisvaikutusrajan ja 69 763 oli edelleen ei-nolla lopussa. Tämä ei ole näyttö reittien käyttäytymishyödystä. Päätös- ja palautevaiheiden per-slot/siemen-ero kirjattu; pidempi vaihe lisää mahdollisuuksia havaita vaikutus, joten vaiheiden erot eivät suoraan luokittele tehtäväreittejä. Raakadatan otsikon m_effective_gt_1e5 kirjoitusvirhe on dokumentoitu, lähdekoodin kynnys 1e-5 pysyy muuttumattomana.
