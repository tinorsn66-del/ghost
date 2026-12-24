# GNCA R3 – Silent Memory and Information Dynamics

Paikallinen Bazzite, 22.12.2026. researcher hyväksyi R3-tutkimuksen klo 23:38. GNCA R2:n 192 AB/BA-paria ovat lähtökohta (6 historiallista R15-tilaa ×32 ärsykevarianttia; kaksi järjestystä, 384 tilaa). Kaikki koehaarojen kirjoitukset uuteen R3-hakemistoon. 100 neuronia, 9 900 synapsipaikkaa, 8 dendriittihaaraa, 6 porttitilaa, 30 aluetta, 20 kemiallista kanavaa. Oppimissääntö, alkuperäinen fysiologia, alkuperäiset checkpointit ja hyväksymisrajat eivät muutu. Useimmat tutkimukset lukituilla painoilla/eligibilityllä eikä uusilla ulkoisilla palkkioilla. Rytmin vastakokeet eksplisiittisesti vain diagnostisten kopioiden parametrivaihdoksia, ei R17-toteutusta. Yksikään koedekooderin tai tehtävän arvioinnin luokkatunnus ei päässyt neuroverkon syötteeksi.

## 1. Missä AB/BA-ero on?

Kaikki 384 alku- ja altistuksenjälkeistä historiallista R2-tiivistettä toistettiin täsmälleen. Samoin kaikki 98 304 aiempaa neutraalipiikkimaskia. 1 920 täydellistä tilatallennetta viidellä viiveellä sekä tarkka uudelleenluku. Molempien aistimotiivien kokonaisannokset samat, 12+12 tikkien ärsykkeet, 8 yhteistä neutraalia tikkiaikaa. Jokaisessa viiveessä 192 paria; jatketaan nollasyötteellä eikä nollata tilaa. R3:n omat 64 tikin neutraalipiikkimaskit olivat jokaisella näistä viiveistä 192/192 pareissa identtiset myös 10 000 tikissä. Painot, eligibility ja topologia bitilleen samat. Varsinaisista 7 000 solujen/fysiologian pysyvistä kenttäarvoista ja 3 630 scratch-arvosta tehtiin eroanalyysejä (painot ja kelpoisuus erikseen invarianttikontrollina); scratch ei itsessään ole muistihypoteesi.

| Viive yhteisen neutraalin loppuosan jälkeen | Täsmälleen samat täydet tilaparit /192 | Suurin pysyvä arvoero (eri yksiköitä) | abs Δ>1e-4 kenttäeroja | abs Δ>1e-2 kenttäeroja |
|---:|---:|---:|---:|---:|
| 0 | 0 | 21,30722 | 88 561 | 33 583 |
| 36 | 0 | 2,87312 | 38 465 | 6 305 |
| 100 | 3 | 0,60884 | 22 568 | 2 351 |
| 1 000 | 96 | 0,024868 | 1 284 | 69 |
| 10 000 | 96 | 0,025017 | 56 | 56 |

Taulukon suurin ero on eri fyysisten mallisuureiden absoluuttinen maksimi, ei yhteinen fysikaalinen mittayksikkö, eikä eri muuttujien summasta voi päätellä muistimäärää. Taulukon kenttäerot ovat koordinaattien lukumääriä, eivät riippumattomien otosten lukumääriä.

Tilamuuttujakohtaiset havainnot:
- Heti altistuksen jälkeen hiljaisissa siemenissä 17001/19837 somaattisen jännitteen ero jopa 20,73/21,31 malliyksikköä, myös sisäinen virta, dendriittitila ja adaptaatio erosivat. Aktiivisissa 17710/19128/20546 suurimmat erot lähinnä viimeisessä virrassa ja dendriiteissä (haaran max ~0,374); 18419 jänniteero jopa 8,69.
- 36 tikissä aktiivisissa 17710/19128/20546 jäljellä oleva dendriitti- tai virtaero ≤1,91e-6; 100 tikissä niiden suurin todellinen dendriittiero noin 1,21e-16, ei pretrace. 18419:ssä vielä 0,01509:n ero viimeisessä virrassa. Kahdessa hiljaisessa kopiossa jännite/adaptaatio/gate-eroja jäi olennaisesti suuremmaksi.
- 1 000 tikissä 17710/19128/20546 kaikki 32 paria täysin samat. 17001/19837 matalat erot jännitteessä/reservissä ja suurin ero peruskynnyksessä (~0,02487). 18419 suurin ero reserve ~6,61e-5.
- 10 000 tikissä kaikki 192 paria somaattisen jännitteen, dendriittien, aluekenttien, välittäjäainevarastojen, adaptaation/recoveryn, pretrace:n, fired-lippujen ja scratch-arvojen osalta bitilleen samoja. Jäljellä vain kynnys (kahden hiljaisen siemenen 56 yli 0,01 eroa), reseptorit, viimeinen virta ja hyvin pienet gate/rate-erot. Hiljaisissa 17001/19837 peruskynnys jopa 0,025009/0,025017; reseptorit enintään 4,65e-6/1,19e-5. Aktiivisessa 18419 enää 1–21 eroa per pari, suurin reseptorissa 1,79e-7. Muut kolmen aktiivisen siemenen tilat bitilleen yhtenevät.

Yksittäisen neuronin, haaran, kanavan ja tilamuuttujan tiedot ovat `logs/entity_map.csv` (318 900 koordinaatti×siemen×viive-riviä; 32 parin ero- ja toleranssitilastot), `logs/entity_map_summary.json` (muuttujakohtaiset suurimmat erot ja sijainti) sekä `branches/localization/data/schema.csv` ja kaikki `features_d*.f32`, `index_d*.csv`, `checkpoints/*`, `differences_d*.csv`, `neurons_d*.csv`, `pairs_d*.csv`. Mallissa 30 aluetta ×20 kanavaa; taulukon indekseissä kaikki 600 aluekenttää, 100×20 reseptoria ja varastoa eritelty. Porttien, dendriittien ja ionikanavien kuusi porttitilaa erikseen. Raakadata säilyttää varsinaiset arvot molemmissa tiloissa.

## 2. Pitkä viive: aito ero vai laskennallinen jäännös?

Erillinen, 10k-vaiheen havaintoihin perustuva ja ennen lisäajoa lukittu 12 parin seuranta (siemenet 17001,19837,18419; variantit 0,8,16,24). 20 000 ja 50 000 tikkiä samasta d10000:sta jatkaen, ei uusia syötteitä. Hiljaisissa siemenissä valittujen neljän variantin kynnysarvojen erot d10000:ssa 38 ja 34 kpl; d20000 kaikki 400 solua kummassakin luokassa kummassakin siemenessä laskennan alarajalla −55. Kynnysarvojen erot nolla 20k:sta 50k:hon. Reseptoria jää muutama ei-yhtäpitävä koordinaatti (17001: 3, max 3,33786e-6; 19837: 4, max 3,45707e-6); viimeisen virran erot ~1e-11 ja gate/rate ~1e-38. Aktiivinen 18419:n 50k ero enää 12 gate/rate-kentässä (~1e-38).

**Kaikki 16 valittua hiljaista luokkatilaa** (2 siementä ×4 varianttia ×2 järjestystä) olivat kumpikin täysin samat omien 20k ja 50k checkpointiensa kanssa, kun ainoastaan tikkinumero jätettiin vertailusta pois. Yksi ylimääräinen native zero-input-tikki 20k-kopiosta tuotti myös täsmälleen saman kanonisen fysikaalisen tilan, 0 piikkiä. AB ja BA -kopiot kuitenkin erosivat edelleen toisistaan muutamilla pienillä arvoilla. Tämä on osoitus eri *laskennallisista* kiintopistetiloista koetussa numeerisessa sopimuksessa; ei näyttö uudelleenkäytettävästä muistisisällöstä. Aktiivisessa 18419:ssä ei täsmällistä yhden tikin kiintopistettä, mikä sopii jatkuvaan aktiivisuuteen.

Rootin erillinen skalaariaritmetiikan kontrolli (ei verkkotesti) osoitti mallin FP32-relax/decay-laskun voivan jumiutua pieneen residuaaliin (DA +3,87e-6, reseptori +1,49e-4, reserve +1,98e-5 yksinkertaisissa lähtöarvoissa), kun FP64-ero on käytännössä nolla. Tämä yhdessä varsinaisten hiljaisten kopioiden eksaktin kiintopistetuloksen kanssa antaa konkreettisen laskennallisen artefaktin vaihtoehdon. Kaikki 10k-erot eivät olleet pieniä (kynnys ~0,025), mutta nekin katosivat tässä lisäotoksessa, kun kynnys klippautui alarajalle. Ei väitettä että kaikki hitaat tilamuuttujat olisivat artefakteja tai etteivät ne voisi vaikuttaa verkkoon.

## 3. Riippumaton ulkoinen tiladekoodaus

Vain ulkoinen arvioija: koko siemen pidätetään, opetus viiden muun siemenen varianteilla 0–15, testaus pidätetyn siemenen varianteilla16–31. Kuusi foldia; per viive 192 yksittäistä testitilaa tai 96 testiparia. Ei testin normalisointia, ei luokkatunnusta neuroverkolle, ei digestejä tai siemen-ID:tä piirteinä. 200 tasapainotettua label-shuffle-kontrollia per fold. Erillinen yksittäisen tilan centroid-luokitin ja kahden tunnetun vaihtoehtotilan suhteellisen suunnan luokitin. Jälkimmäisellä on lisäinformaatio parin vastatilasta, joten sitä ei saa sanoa verkon omaksi lukutaidoksi.

| Viive | Dendriitti yksi tila | Dendriitti parin suunta | Dendriitti parin 1e-3 tarkkuuskontrolli | Fyysinen yksi tila (kaikki pysyvät) |
|---:|---:|---:|---:|---:|
| 0 | 79,69% | 95,83% | 96,88% | 59,90% |
| 36 | 58,85% | 98,96% | 50% | 55,73% |
| 100 | 58,85% | 98,44% | 50% | 50% |
| 1 000 | 50% | 50% | 50% | 51,04% |
| 10 000 | 50% | 50% | 50% | 50,52% |

Heti altistuksen jälkeen yksi dendriittitila 79,69 % (seed-bootstrap 95 % 67,2–89,1 %), parin 95,83 % (89,6–100 %). Absoluuttisella 1e-3 ruudukolla (ei simulaation muuttamista) yksi 77,08 % / pari 96,88 %. Symmetrinen 1e-3 ero-/suhteellinen raja parilla 96,88 %, shuffle 24–75,1 %. Varhainen järjestyseroon/viimeisen ärsykkeen identiteettiin liittyvä informaatio on enemmän kuin bittitarkka kohina.

36 ja 100 tikin bittitarkat suhteellisen dendriittisuunnan tunnistusluvut lähes täydet, mutta 1e-5/1e-6 symmetrinen erotusraja vastaavasti poistaa hyödyn sattumaan. Myöhemmin adaptation/recovery-pari 1e-3 guardilla 68,23 % kahdessa viiveessä, pääosin kaksi hiljaista siementä. 1000 tikissä reserve/kaikki fys. parit 1e-4 guardilla 66,67 % (seed-bootstrap 50–83,3 %, shuffle-band 33,3–65,7 %, deskriptiivinen satunnaistuksen häntä .030; monen vertailun ja kahden siemenen keskittymän vuoksi ei vahva yleistettävä näyttö). Jo 1e-3 guardilla kaikki pariluokat sattumaa; yksittäiset tilat 1e-3 gridillä myös sattumaa. 10k fys. yksi tila 50,52 %, pari 56,77 %, parhaana raakakomponenttina threshold/rate 59,90 %. Kaikki yhden tilan luokat 50 % abs1e-6 ruudukolla ja kaikki pariluokat 50 % symmetrisellä 1e-6 guardilla. Suurempaakin kynnysvaihtelua jäi kahteen hiljaiseen siemeneen, mutta se ei anna tässä readoutissa riippumatonta luokkatietoa. Pieniin erotuksiin perustuva korkea tarkkuus voi olla numeerisesti äärimmäisen herkkä, ei vahvistettu biologinen tai toiminnallinen muisti. Tutkimus useita korreloivia vertailuja, ei väitettä yleistymisestä kaikkien mahdollisten siementen populaatioon.

AB vs BA sekoittaa varsinaisen järjestyksen ja viimeisen A/B-ärsykkeen identiteetin. Sama seuraava koesignaali kaikille haaroille ei automaattisesti tee tästä järjestyssisällön muistia; yleiset herkkyystilat ja recency voivat selittää eron. Täydentävä common-terminal-cue-kontrolli on erillinen koe. `branches/decoder/REPORT.md`, `summary.json`, kaikki testijaot/pisteet/shuffle-foldit.

## 4. Sama neutraali ärsyke: näkyykö piilevä tila impulssivasteessa?

Erillisissä täydellisissä AB/BA-kopioissa sama uusi koesykäys, lukittu 64 tikin seuranta, normaalit 20 endogeenistä kanavaa. 5 280 parikoetta / 337 920 paritettua tikkiriviä. 960 sham-paria, joista 0 eroa maskisarjassa; 122 880 täyttä sham-tikkivertailua. 4 320 ei-nollakoesignaalia (identtinen pulssi molempiin luokkiin) → 134 eri laukaisumaskisarjaa. Aktiiviset aiemmin periodiset 17710/18419/19128/20546 eivät tuottaneet yhtään maskieroa näissä koesignaaleissa; hiljaiset 17001 (56) ja 19837 (78) tuottivat kaikki erot.

| Viive | Koesignaalit | Eri impulssivaste | Suurin jännite-ero |
|---:|---:|---:|---:|
| 0 | 864 | 83 | 19,4606 |
| 36 | 864 | 24 | 19,4921 |
| 100 | 864 | 27 | 17,8284 |
| 1000 | 864 | 0 | 0,0028038 |
| 10000 | 864 | 0 | 7,62939e-6 |

Kalibrointi 26/720, riippumaton seed×variant-holdout 54/1440, muut 54/2160. Holdoutista 31 eroa tuli erillisellä etukäteen valitulla toisella koesykäyksellä. 101 erillistä siemen×variantti×viivettä, monet toistuvat amplitudien yli; 134 ei ole 134 riippumatonta muistitapahtumaa. 110/134 tapauksesta AB ja BA laukoivat yhteensä yhtä monta piikkiä; maskin ja ajoituksen ero paljastui vasta ajallisesta datasta. 61 eroista pulssin 4 tikin aikana, 124 recoveryjaksolla, päällekkäin. Varhaisin ero t=2 (nollapohjainen), mediaani t=4. Sama uusikin pulssi voi paljastaa lyhyen, aiemmasta tilasta riippuvan vasteen, mutta se ei ole selvä järjestyksen muistihaku tai pitkäaikaisen hyödyllisen muistin todiste.

Lisäksi 30 kiinteää paria ×4 amplitudia (120) pre/4/64 tikkien täystilatiivisteet: viiveillä 0/36/100 yksikään 24 parista ei ollut sama ennen, heti pulssin jälkeen tai loppuikkunassa; 1000/10000 viiveissä 12/24 samat ja 12/24 eri kaikissa vaiheissa. Samojen loppuhashien toisto täsmäsi pääkokeeseen. Yhteinen päätösärsyke ei tässä otoksessa itsessään erottanut ennestään samoja tiloja eikä poistanut erilaisten tilojen hash-eroa. Ei väitettä sisällöllisestä muistista.

## 5. Myöhempi toiminta ilman ulkoista luokitinta

Erillinen koe kuudella alkuperäisellä siemenellä, 16 pidätettyä varianttia per siemen, viisi viivettä = 480 tehtäväparia (960 täyttä tehtävää, 4 343 päätösikkunaa). Toistettiin ensin kaikki 384 alkuperäistä altistustilaa, sham ja checkpoint-palautus. AB ja BA -parille täsmälleen sama myöhempi riippumaton fyysinen R14-tehtävä, ei koodattua oikeaa toimintoa oppijalle eikä uutta ulkoista palautetta/oppimista katselmuksessa. Sama palaute- ja arviointimekanismi kuin lukitussa testissä.

| Viive | Ensimmäinen toiminto eri | Koko toimintoketju eri | Lopputulos eri |
|---:|---:|---:|---:|
| 0 | 0/96 | 2/96 | 0/96 |
| 36 | 0/96 | 1/96 | 0/96 |
| 100 | 1/96 | 2/96 | 2/96 |
| 1000 | 0/96 | 0/96 | 0/96 |
| 10000 | 0/96 | 0/96 | 0/96 |

100 tikin viiveellä 17001 variantti30 triviaali blokki AB onnistui vs BA STOP; 19837 variantti18 easy bounce BA onnistui vs AB STOP. Vastakkaiset suunnat, aggregaatti 25/96 kummassakin luokassa. Yhteensä viisi eri siemen/variantti-yksikköä muuttivat toimintoketjua, vain kaksi onnistumista. 1k/10k viiveessä puolet lähtötiloista olivat vielä bitilleen eri, ei toimintatuloksen eroa. Siksi aiempi tapahtumajärjestys vaikuttaa joskus myöhempään todelliseen tehtävätoimintaan ilman ulkoista luokitinta, mutta ***ei osoitettu, että verkko hakisi tai hyödyntäisi oikeaa aiempaa sisältöä***. Tehtävä ei vaatinut AB/BA:n sisällön tunnistamista; vaikutus on yleisen fysiologisen historian kausaalinen vaikutus eikä osoitus oppimisesta tai P-portin läpäisystä. R17 ei aloitettu. `branches/task_use/RESULTS.md`.

## 6. Täydentävä ABC/BAC – sama viimeinen ärsyke C

AB vs BA:n viimeisen ärsykkeen identiteetti on erilainen: heti altistuksen jälkeen löytyvä informaatio voi olla vanhan viimeisen ärsykkeen jäännös. Siksi erillinen kontrollikoe: alkuperäisten 192 parin A/B-motiivien jälkeen lisättiin molemmille sama 12 tikin C-ärsyke [0,6,12,18,24,30], +2 haaroille 0/1 ja sama 8 tikin neutraali loppu. C riippumaton ärsykevariantista ja A/B-järjestyksestä; lukittu fysiologia. Vanhojen AB/BA altistusten 384 hashia toistettiin täsmälleen erillisessä viitereplay-kontrollissa. Ulkoinen leave-seed-out ja holdout16…31 luokitin identtisellä menetelmällä, 200 paritunnisteen sekoitusta. Tulos:

| Viive C:n jälkeen | Yksittäinen tila, raw | Yksittäinen tila, abs-grid 1e-3 | Suhteellinen pari, raw | Pari, guard1e-3 | Neutraali impulssisarja sama |
|---:|---:|---:|---:|---:|---:|
| 0 | 61,5 % | 57,8 % | 94,8 % | 92,7 % | 192/192 |
| 36 | 60,9 % | 50 % | 87,5 % | 66,7 % | 192/192 |
| 100 | 58,9 % | 50 % | 87,0 % | 66,7 % | 192/192 |
| 1000 | 50 % | 50 % | 57,8 % | 50 % | 192/192 |

D0 robusti parikoe 92,7 % (kaikki foldit 75–100 %), shuffle 95 % band 24,0–77,1 %, 0/200 sekoitusta ≥ havaittu. D36/100 robusti 66,7 % syntyy Täsmälleen kahdesta hiljaisesta siemenestä 17001/19837 (100 %), muut sattuma; shuffle 4/200 ja 6/200 ≥ havaittu. Myöhäisempi tulos on siis siemenestä riippuvainen ja lähellä shuffle-vertailua, ei vahvistettu yleistyvä pitkäkestoinen järjestysmuisti. 1000:n raw 57,8 % on shuffle-välin 39,1–62,0 % sisällä. Varhainen A/B-järjestykseen liittyvä latentti informaatio säilyi yhteisen viimeisen toden aistiärsykkeen C jälkeen: ei siis pelkän **kaikkein viimeisen** A/B-identiteetin dekoodausta tässä asetelmassa. Se voi silti olla aiempien tapahtumien recency-jälki eikä abstrakti kahden tapahtuman järjestyssääntö. Sama neutraali impulssivaste kaikissa pareissa. Pariarvioijalla vastatilan tieto etuoikeutena; yksittäisen tilan robusti tulos vaatimattomampi. `branches/common_tail/`.

## 7. Viiden tikin rytmi: refraktaari ja dendriittien integraatio osallistuvat molemmat

Neljä R2:sta saatua 14 neuronin refined 173/178/170/175-reittimaskia, samat historialliset tilat. Historialliset 40 000 impulssimaskia ja neljä täyttä 10k-endpointtia toistuivat täsmälleen. Native instrumentointi vs alkuperäinen maskikernel 4 096 tarkkaa tilavertailua. Neljä native ja 40 erillistä hetkellistä diagnostista parametri-interventiota (1 024 tikkiä/haara, tilan palautus/64 tikin jatko tarkka). Kaikkien 5 680 mitatun täydellisen ISI:n rakenne: 5 tikkiä = kaksi refraktaaritikkiä, kaksi laukaisematonta vapaata integraatiotikkiä, seuraava laukaisu. Refraktaariaikana dendriittitila kuitenkin edelleen kertyy. Kynnysalitus vapaissa integrointitikeissä 0,971–17,163 malliyksikköä; laukeavan tikin kynnysylitys 1,894–9,129. Ei pelkkä kiinteä viiden tikin kello.

| Tilakopion koeparametri | 17710 | 18419 | 19128 | 20546 |
|---|---:|---:|---:|---:|
| Alkuperäinen kemiallinen refractory ja leak .70 | 5 | 5 | 5 | 5 |
| Vain fixed refractory 0 | 2 | 2 | 2 | 2 |
| Vain fixed refractory 1 | 3 | 3 | 3 | 3 |
| Vain fixed refractory 2 | 5 | 5 | 5 | 5 |
| Vain fixed refractory 3 | 6 | 6 | 6 | 6 |
| Vain fixed refractory 4 | hiljainen | hiljainen | hiljainen | hiljainen |
| Vain dendriittivuoto 0 tai .35 | hiljainen | hiljainen | hiljainen | hiljainen |
| Vain dendriittiretention .90 | 4 | 4 | 12 | 12 |
| Fixed refractory2 + retention .90 | 4 | 4 | 12 | 12 |
| Fixed refractory3 + retention .90 | 5 | 5 | 5 | epäsäännöllinen, aktiivinen |

Native refractory ei ole hardcoded2: todellinen arvo on `(uint16_t)clip(3+2*m.effect[RECOVERY],1,5)`. Fixed2 vastasi native-endhashia neljässä tilassa; muissa kokeissa arvo vaihdettiin vain erillisessä kopiossa. Retention .90 / refractory2 tuotti ensimmäisissä kahdessa siemenessä yhden integraatiotikin ja periodin4, kahdella muulla yksilöiden 3/4-välit muodostavat verkon periodin12. Refractory3+retention .90 palautti periodin5 kolmessa tilassa mutta eri mekanismilla (3 refractory +1 integraatio), neljäs epäsäännöllinen. Siten molemmat mekanismit vaikuttavat kausaalisesti nykyiseen 5-jaksoon; sama periodi voi syntyä eri yhdistelmistä. Ei tuotantoytimen muutoksia eikä biologisen rytmin väitettä.

### 7.1 Erityinen laskennallinen discontinuity: END-jäännös

Native recovery-modulaatio oli kaikilla 56 solulla noin −5,985e-7…−5,955e-7. Tämä tekee binääri32-arvosta `3+2*m=2,9999988079`, kokonaislukutrukkaus 2. Täsmälleen nolla antaisi 3. Yksittäisten kanavien tarkka modulaatiopoisto kopioiduissa soluissa 56×20=1 120 riviä. GABA:n +9,53674e-7 kenttäpoikkeama tuotti +1,8547…1,8583e-7 recovery-osan, END:n +3,21865e-6 (216 ULP) poikkeama −7,8416…−7,8149e-7 osan. END dominoi ja vaihtaa merkin. END:n poistaminen yksin paikallisesta kenttäkopiosta muutti integer-refraktaarin arvosta2 arvoon3 kaikissa 56:ssä; muut yksittäiset kanavapoistot eivät. GABA ja END jäännökset ovat kiinteitä native-skalaarivaimentimessa ja hypotettisessa ei-vapautusta -diffuusiossa kaikissa näissä alueissa. END-kanavan vapauttamiskykyjä ei näissä piireissä ilmaise yksikään solu, joten jäännös sopii historialliseen ulkoiseen END-pulssiin, mutta jokaisen bitin alkuperää ei jäljitetty. Ei väitettä että END:n kemiallinen merkki kuvaisi biologista tunnetilaa. Laskennallinen herkkyys syntyi FP32-vaimennuksen ja integer-trukkausrajan yhdistelmästä.

### 7.2 Varmistettu koko verkon kopion kausaalinen koe

Neljä identtistä 14 solun refined endpoint -lähtötilaa, native kernel, lukitut painot. Vain END:n 30 aluekenttää asetettiin täsmälleen perustasolle diagnostisessa kopiossa. END säilyi jokaisessa 30 alueessa perustasolla (ei ilmentäviä vapauttajia), GABA ja muut lähtökentät ennallaan. Kaikki neljä END-baseline-kopiota säilyivät aktiivisina ja periodi vaihtui täsmälleen **5→6**, tail-piikkimäärät 1195/1194/1194/1197. Laukaisun jälkeinen integer-refractory 2→3. Sham ja GABA-only baseline -kontrolli pitivät periodin5 ja 1433/1436/1433/1434 piikkiä, GABA-only maskit identtisiä kaikissa 4096 vertailurivissä. END:n ensimmäinen maskiero t-indeksillä5 jokaisessa. 12 288 native/instrumentoidun tilan tarkkaa vertailua, alkuperäinen paino muuttumaton. Tämä osoittaa pieneltä näyttävän END-kenttäjäännöksen kausaalisen vaikutuksen tutkitun verkon rytmiin: truncation ja integraatio yhteisvaikutuksessa. Korjausta ei tehty tuotantoon, koska käyttäjä pyysi tutkimaan olemassa olevaa mallia ennen R17:tä. Raakadata `branches/rhythm/logs/rhythm-20261222-234123-963662/`, `recovery-20261222-234310-966794/`, `field-confirm-20261222-234514-970006/`.

Biologinen vertailu ja laskennallisten vaimenemisresiduaalien tarkat skalaariaritmetiikan kokeet: `BIOLOGIA_JA_NUMERIIKKA.md` ja `branches/numerical/`. [Wolff ym. 2017](https://www.nature.com/articles/nn.4546) ja [Rose ym. 2016](https://doi.org/10.1126/science.aah7011) motivoivat saman koesykäyksen käyttöä, mutta GNCA:n havaitsemat erot ovat laskennallisia eivätkä todenna biologista työmuistia. [Mongillo ym. 2008](https://doi.org/10.1126/science.1155914) tarjoaa teoriaan presynaptisen lyhytfasilitaation, jota BN09:n kiinteä synapsipainon välitys ei suoraan mallinna. [Bittner ym. 2017](https://doi.org/10.1126/science.aan3846) kuvaa dendriittisiä plateau-välitteisiä painomuutoksia biologisessa koeasetelmassa, R3:ssa painot olivat lukittuina. Vaimeneva dendriittitila ja numeerinen kiintopiste eivät ole sama kuin pysyvä toiminnallinen biologinen muisti.

## 8. Kausaalinen syyn nimeäminen: vastavuoroiset solutilojen vaihdot

Ennalta määrätyt 120 paritilaa, kalibrointi kolme ensimmäistä siementä ja variantit0,4,8,12, riippumaton holdout siemenet3–5 ja variantit16,20,24,28, viisi viivettä. Samat probe-amplitudit kuin vastaavassa pääaineistossa. 23 760 vastavuoroista/sham/full kontrollihaaraa, 1 520 640 per-tikki-maskia, 842 400 komponenttitarkistusta, 1320/1320 AB/BA-baseline-haaraa täsmäsi erillisen probe-ajon hash-, piikki- ja Hamming-referenssiin. Jokaisessa vastaanottajassa vaihdettiin vain yksi fysikaalinen komponentti (tai full donor positiivinen kontrolli), native jatko samassa kohtaa. Ei painojen tai tuotantotilan muutosta. Yksittäisellä komponentilla ehtoja: luovuttajan impulssimaski täsmää vs oma alkuperäinen, molemmat suunnat, tai vain osittainen vaikutus. Jos baseline ei erottunut, sitä ei laskettu muistia aiheuttavaksi komponentiksi.

Kalibrointi 4/240 näkyvän vasteen eroa (kaikki siemen17001): voltage swap siirsi täsmälleen vastakkaisen tilan impulssikuvion molempiin suuntiin 3/4, neljännessä yhteen suuntaan; dendriittivaihto yhteen suuntaan 3/4, field 1/4. Kaikki neljä ovat yhden tikin ajoituseroja samoissa soluissa, eivät piikkimääräeroja. Esimerkiksi n23 ja n5 laukaisevat erikseen t4/t5 AB:ssa mutta yhtä aikaa t4 BA:ssa.

Riippumaton holdout 17/420 näkyvän vasteen eroa (kaikki siemen19837, 10 heti, 2 viive36, 5 viive100). Voltage-vaihto 7/17 molempiin suuntiin täsmälleen donor-maskiin, 15/17 vähintään yhteen suuntaan; adaptation swap 2/17 molempiin, 6/17 vähintään yhteen; dendriitti 1/17 yhteen, aluekenttä 2/17 yhteen, gate 1/17 yhteen. Full-donor 17/17 molempiin; sham ei selittänyt eroavaituksia. 12/17 ajallisia muutoksia samoissa neuroneissa ja samoissa määrissä; 5/17 myös todellisia neuronipiikkimäärien eroja. Esimerkiksi riippumattomissa varianteissa24 ja28, delay100, sama heldout-koeamp1: AB:ssa vain n14 piikki t7; BA:ssa n14 t7 + n32 t8. Voltage- tai adaptation-vaihto yksinään siirtää tämän maskieron molempiin suuntiin näissä kahdessa tapauksessa. Molemmat mekanismit voivat vaikuttaa yhteiseen somaattiseen kynnysylitykseen, eivät välttämättä ole kaksi itsenäistä muistivarastoa. Yksittäiskomponentit eivät selitä kaikkia tapauksia; siten ei yhtä universaalia muistimuuttujaa. 1 000/10 000 tikin kohdalla fixed-sarjan vasteiden maskit samat; niiden hiljaisten erojen aiheuttajaa piikkitasolla ei nimetä.

Esimerkki ennen myöhempää yhteissyötettä: seed19837, variant24, delay100, neuroni32: AB v=−65,317879, adaptation=.1053672, threshold=−50,097172 vs BA v=−65,083298, adaptation=.0825526, threshold=−50,095387. BA:n soma lähempänä kynnystä ja adaptaatio pienempi. Tämä on kuvaus konkreettisesta alkueroavaisuudesta ja kontrollivasteesta, ei tieto, jota verkolle syötettiin. `branches/causal/logs/causal-fixed-20261222-234258-966465/` ja sen komponenttikohtaiset raakadatataulukot.

## 9. Tarkkoja paikkaesimerkkejä yksittäisille neuroneille ja kanaville

Kaikki koordinaatit ovat entity map -datassa, tässä suurimman eron esimerkkejä (ei yleinen neuronin funktion luokitus):

| Siemen ja viive | Kenttä/koordinaatti | Suurin havaittu abs Δ (32 AB/BA-paria) |
|---|---|---:|
| 17001, 0 | soma v, neuroni11 | 20,73280 |
| 17001, 0 | dendriitti, neuroni18, haara0 | .393770 |
| 17001, 0 | Na inaktivaatio gate1, neuroni24 | .314922 |
| 17001, 0 | alue6, GLU-kenttä | .029161 |
| 19837, 0 | soma v, neuroni0 | 21,30722 |
| 19837, 0 | dendriitti, neuroni16, haara1 | .387254 |
| 19837, 0 | Na aktivaatio gate0, neuroni23 | .314990 |
| 19837, 0 | alue6, GLU-kenttä | .028803 |
| 18419, 0 | HCN-like gate5, neuroni4 | .151344 |
| 18419, 0 | alue1, DA-kenttä | .008817 |
| 17710, 0 | dendriitti, neuroni24, haara0 | .373755 |
| 19128, 0 | dendriitti, neuroni11, haara0 | .373755 |
| 20546, 0 | dendriitti, neuroni12, haara0 | .373755 |
| 17001, 10000 | peruskynnys, neuroni24 | .0250092 |
| 17001, 10000 | DA-reseptori, neuroni24 | 4,65e-6 |
| 19837, 10000 | peruskynnys, neuroni29 | .0250168 |
| 19837, 10000 | DA-reseptori, neuroni45 | 1,19e-5 |
| 18419, 10000 | DA-reseptori, neuroni10 | 1,788e-7 |

Kaikki nämä ovat paikkakohtaisia havaintoja, eivät automaattisesti muistimekanismin kausaalisia syitä. Ionikanavien porttiarvo ei ole todellinen mitattu biologinen ionivirta. `logs/entity_map_summary.json` top_by_variable sisältää kunkin muuttujan viisi suurinta eriävää koordinaattia siemenittäin ja viiveittäin; `logs/entity_map.csv` sisältää kaikki koordinaatit, myös nollaerot ja scratch-erottelun.

### 8.1 Täydentävä yksittäisen neuronin paikallinen syykoe

Kun edellä mainitut variantit24/28 (seed19837, holdout delay100, novel motif amplitude1) tuottivat ylimääräisen solun32 piikin BA-haarassa, tutkittiin jälkikäteen valitussa, erikseen merkityssä kontrollissa riittääkö juuri tämän solun tila. Sama täysi checkpoint, sama probe: vaihdettiin vastavuoroisesti **vain neuroni32:n kalvojännite** tai **vain neuroni32:n adaptaatiotila**, yksi kerrallaan. Molemmat yksittäiset komponenttivaihdot toistivat donor-maskin täsmälleen molempiin suuntiin varianteissa24 ja28. AB:n recipientiin siirretty BA:n solutila synnytti ylimääräisen n32-piikin tikillä8, BA:n recipientiin siirretty AB-tila poisti sen; n14:n piikki tikillä7 säilyi kummassakin. Vertailuneuronin 12 (ei koesyötteen kohde, sama transmitter/mod10-tyyppi) jännitteen tai adaptaation vaihto ei muuttanut maskia. Variantissa20 lisäkoe toisti vain BA→AB yksi-suuntaisen vaikutuksen, myös koko populaation kontrolli vastaavasti yksi-suuntainen. Full donor ja self-sham täsmällisiä. Tämä tuo kausaalisen selityksen yksittäisen solun ärtyvyyteen näissä kahdessa kuviossa; ei riitä osoittamaan riippumatonta muistivarastoa tai yleistä mallin oppimista. Koska kohde ja variantit valittiin jo havaittujen vaste-erojen jälkeen, kyseessä on eksploratiivinen syyn paikannus eikä uusi riippumaton vahvistusaineisto. Raaka `branches/causal/logs/local-20261222-234758-972459/results/`.

# 10. Lopputulkinta ja seuraava päätös

**Vahvistettu havainto:** aiempi ärsyke jättää lyhyeksi aikaa sisäisessä tilassa luettavaa ja erillisessä identtisessä koesignaaliin vastauksessa näkyvää informaatiota silloinkin, kun spontaani piikkisarja on sama. Erityisesti dendriittitila ja somaattinen ärtyvyys ovat tässä mallissa mitattavia jälkiä. Sama viimeinen C-ärsyke ei poistanut välitöntä paritunnistusta. Solun32 jännitteen ja adaptaation manipulaatiot antoivat suoran paikallisen syyn myöhempään ylimääräiseen piikkiin kahdessa jälkikäteen kohdennetussa holdout-esimerkissä.

**Ei vahvistettu:** pysyvä toiminnallisesti hyödyllinen muisti, oikean sisällön itsenäinen palautus, kausaalisesti johdonmukainen tehtäväoppiminen tai pitkäkestoinen robusti järjestyskoodi; viimeisen ärsykkeen ja varhaisten jälkien, siemenhistorian, kyllästyneen dynamiikan ja numeerisen pyöristymisen vaihtoehtoiset selitykset säilyvät. Aikaisempi fysiologinen historia voi vaikuttaa harvoin myöhempään tehtävään, mutta ei todistettua sisältökohtaista toimintoa.

**Rytmin mekanismi:** refraktaari ja dendriitti-integraatio yhdessä, lisäksi integer-trukkaus tekee hyvin pienestä END-välittäjäaineen numeerisesta jäännöksestä suuren verkon ajoitusvaikutuksen. Tähän ei saa rakentaa R17:ää sokkona eikä poistaa kanavia. Ennen rakennemuutosta voidaan suunnitella erillinen aritmeettisen herkkyyden koe (täsmällinen baseline, FP32 vs korkeampi tarkkuus diagnostisessa kopiossa, pyöristyksen/kvantisoinnin vaihtoehdot sekä identtinen oppiminen ja hyväksymisrajat). Sellainen koe edellyttää uutta protokollaa; tässä R3:ssa mitään korjausta ei tehty tuotantoon. Tutkimuksen tarkoitus oli ymmärtää nykyistä toteutusta, ei opettaa verkkoa muistiin tai muuttaa sen identiteettiä.

Kaikki analyysit ovat paikallisesti toistettavia. R2:sta, R1:stä, R16:sta, R15:sta ja vanhemmasta aineistosta tarkistetaan alkuperäiset 14 945 tiedostoa lopuksi. R3:n oma manifesti `manifests/r3-final.sha256`, protokolla `PROTOCOL.md`, biologiset lähteet ja numeerinen kontrolli `BIOLOGIA_JA_NUMERIIKKA.md`, kaikki alkuperäiset lokit haaroissa `branches/{localization,decoder,probe,causal,task_use,common_tail,rhythm,numerical}` ja yksittäisten tilamuuttujien koonti `logs/entity_map.csv`, `logs/entity_map_summary.json`. Epäonnistuneet käännös- ja harness-yritykset säilytetty haarojen virhelokeissa; ei tulosten mukaan muutettuja hyväksymisrajoja. R17-toteutusta ei aloitettu.
