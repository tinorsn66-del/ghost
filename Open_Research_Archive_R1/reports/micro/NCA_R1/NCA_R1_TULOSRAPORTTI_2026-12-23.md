# Micro Ghost – NCA-R1: Neural Contrast Amplification
Paikallinen Bazzite / 23.12.2026

## Päätulos

**Mitattu aistikontrasti kasvoi, mutta luotettavasti yleistyvää natiivia informaation erottelua ei osoitettu.** En suosittele minkään kontrastikertoimen käyttöönottoa. NSL-R1:n opetusportti jäi suljetuksi. NSB-R1 ja NSP-R1 eivät käynnistyneet.

Yksittäisen dendriitin parempi kontrasti ei riitä ratkaisemaan rekurrentin verkon tiedonkulkua. Vahvistuksen kasvattaminen voi jopa pienentää hyödyllistä erottelua kokonaistasolla. Matalamman taustan 100 % / 35 % ja 100 % / 25 % olivat varsinaisen 56 pisteen hakumatriisin parhaat lukituilla NSA-juurilla, mutta kumpikin vain 2/6. Riippumattomissa uusissa juurissa nämä ja tarkennetut 100 % / 20 % sekä 100 % / 30 % jäivät 0/6:een. Erityisesti pyydetty 200 % / 35 % jäi 1/6:een uudessa aineistossa, ja sama yksittäinen juuri parani samalla kokonaisannoksella toteutetulla tasavahvistuksella. Kontrastille ominaista natiivia etua ei siten osoitettu.

## Koeasetelma, vakiointi ja portti

100 neuronia, 9 900 suunnattua synapsipaikkaa, 800 dendriittihaaraa, 20 kemiallista kanavaa, 30 kemiallista aluetta; EN-R1:n sähköinen ydin, neurokemia, oppimissäännöt, STOP, dendriittirajat ja kynnysarvot muuttumattomat. Mitatusta normalisoidusta kirkkaudesta p∈[0,1] muodostetaan ennen hermoverkkoa A(p)=0.2×b×(1−p)+2×g×p; g on kirkkaan, b tumman perustason kerroin. Binäärisen kuvan 12 kirkasta ja 24 tummaa pikseliä säilytetään sijainteineen. Taustaa ei poisteta ulkoisella merkitysluokituksella; 0 % on eksplisiittinen diagnostinen koe. Harmaasävyt ja inversion sisältämä tumma kohde ovat edelleen erotettavia kirkkausarvoja, eivät maskattuja luokkia. Ulkopuolista symbolivastausta ei anneta verkolle.

56 yhdistelmää: g=1,1.25,1.5,1.75,2,2.25,2.5,3 ja b=0,.10,.25,.35,.50,.75,1. NSA:n yhdeksän tasavahvistusta (.5,.75,1,1.25,1.5,1.75,2,2.5,3); 100/100 yhteinen, yhteensä 64 yksilöllistä kohtaa. Historiallinen haara pitää matriisin ja NSA:n nimenomaiset rivit erikseen ja varmistaa yhteisen rivin identtisyyden. 36 tikin aisti-ikkuna +64 tikin neutraali seuranta; ei ajoitusmuutosta tai puskuria. Natiivi query käyttää alkuperäistä 2×36 ikkunaa ja keskeyttää STOPissa. Jokaisessa vaiheessa identtinen täydellinen lähtötilakopio, kaksi heldout-renderiä, saman aktiivipikselimäärän satunnaiskuvat ja annokseton blank. Oppiva/oppimiseltaan lukittu erillisinä. Täsmällisen pienen periodin kaikki vaiheet; ei-jaksollisissa juurissa viisi peräkkäistä aloitusta, ei väitettä että kaikki mahdolliset aperiodiset vaiheet olisi tutkittu.

Portti sama kuin NSA: samassa yksittäisessä aktiivisessa juuressa molempien renderien päätösimpulssien Hamming-etäisyyden tulee kasvaa vs100/100, saman merkin ristiinrenderöinnin yhtäpitävyyden marginaalin (eri−sama) tulee olla positiivinen ja suurempi kuin 100/100 sekä satunnaiskontrolli, ja aktiivisuuden on säilyttävä jokaisessa 16 tikin neljänneksessä neutraalin 64 tikin aikana. Vähintään 4/6 riippumatonta ennalta valittua aktiivista juurta. Tikkejä, vaiheita tai renderöintejä ei käsitellä riippumattomina verkkosiemeninä. P4–P6-opetusportit pysyvät muuttumattomina.

## 1. Matriisi ja eristetty dendriitti

Eristetty todellinen natiivi neuroni, 64 kohtaa; 100 tikkiä/kirkas−tumma, yhtälö .70×d+input, clip ±12, somaattinen haarakontribuutio d/(1+.12|d|). Kaikki päivitykset täsmällisiä FP32-toteutuksen kanssa. Tikillä 36:

| Kirkas/tausta | Haarakontribuution kirkas−tumma | Kirkas haara leikkautui, tikit/36 | Portti vanhoilla kuudella aktiivisella juurella | Päätös-Hamming heldout1/2 | Ristiinrenderöinnin marginaali |
|---|---:|---:|---:|---:|---:|
|100/100|3.08642|0|0/6|.02050/.02191|+.01246|
|100/35|3.47672|0|2/6|.04881/.04749|+.04141|
|100/25|3.54030|0|2/6|.04865/.04714|+.04074|
|175/175 (NSA)|3.83772|0|3/6|.04460/.07175|+.02829|
|200/200 (NSA)|3.76861|30|3/6|.04504/.07763|+.02839|
|200/35|4.69106|30|1/6|.01068/.03789|+.00419|
|300/0|4.91803|34|1/6|.00530/.07636|+.00246|

Eristetyn haaran kontrasti saavuttaa katon: pimeä tausta 0 ja kirkas 200–300 % tuottavat saman 4.91803 kontrastin 36. tikillä, mutta leikkautumisen kesto kasvaa. 200/35 synnyttää halutun kontrastin, ei luotettavaa verkkoerottelua. 100/35:n näennäinen etu on juurikohtainen: NSA siemen 1 parani vain .0009/.0007 ja siemen 4 .1690/.1528; neljä muuta eivät parantuneet. 200/35 paransi siemen 1:tä, mutta siemen 4 huononi molemmissa renderöinneissä (−.1151/−.0944). 100/35 käyttää jopa vähemmän sisääntulo-L1-massaa (1848.96 vs2073.60); kyse ei ole yleisestä aktiivisuuden nostosta. Koko tulosmatriisi delivery/NCA_R1_56_yhdistelmaa.csv, tarkka koonti ja per-seed gate.csv matrix-haarassa, lämpökartta PNG/SVG.

Tarkkuushaun keskukset määrättiin ennen uutta testiaineistoa: 100/35,100/25,200/35, jokaisen ympärillä ±5 prosenttiyksikköä molemmilla akseleilla rajoissa 100–300/0–100. 20 pistettä, mukaan lukien baseline. Kaksi uutta lukittua tarkkuuspistettä 100/20 ja 100/30, molempien 2/6 ja marginaali .0407389, täsmälleen sama kuin 100/25; 100/35 pysyi yleiskärkikohtana marginaalilla .0414056. Ei vankkaa säätöaluetta. Molemmat riippumattomat bittilaskennat vertaillaan raakamaskeihin. Tarkka valintaprotokolla branches/matrix/PROTOCOL.md, coarse-selection.json ja fine-selected.json.

## 2. Uudet riippumattomat juuret

Uudet verkkojen siemenet 510701+709×k, tehtäväsiemenet 520701+709×k, k=0..11. Jatkuva 48 tehtävän vanhan oppijan historia ja yksi EN_ALL-initialisointi rajalla, sitten 100 000 neutraalia lukittua tikkiä. 11/12 native-historiasta aktiivisia, parilliset lukitut historiat 0/12. Ennalta valitut ensisijaiset aktiiviset s0–5, ei valintaa symbolituloksilla. Uuden aineiston tulokset avattiin vasta shortlistin jälkeen.

| Testiasetus | Portti | Heldout 1 H | Heldout 2 H | Ristiinrenderöinnin marginaali |
|---|---:|---:|---:|---:|
|100/100|0/6|0|0|0|
|100/20|0/6|0|0|0|
|100/25|0/6|0|0|0|
|100/30|0/6|0|0|0|
|100/35|0/6|0|0|0|
|200/35|1/6|.00816250|.02680000|+.00507500|
|172.5/172.5 (tasavahvistus, sama syötteen L1)|1/6|.00820417|.01835000|+.00535417|

200/35 ja täsmäannoksen tasavahvistus molemmat paransivat vain uutta siementä 1. L1-täsmäytys: (12×4+24×.07)/(12×2+24×.2)=1.725. Tämä kontrolli kumoaa pelkän kontrastispesifisen selityksen tässä yksittäisessä onnistumisessa; ei todista vaikutuksia identtisiksi kaikkialla. Erotteluportti ei täyttynyt. Jokaisen seitsemän asetuksen 240 ensisijaisessa natiivikyselyssä 232 abstain, 8 code11, ei 00/01/10 eikä STOP. Kaikki kahdeksan vain siemenestä 2 vaiheessa0, kaikkien symbolien molemmat renderit. 240/240 yksittäistä natiivivastausta identtisiä vertailun kanssa kussakin kuudessa vaihtoehdossa. Ei natiivia sisältötulkintaa.

## 3. Signaalin tarkka paikantaminen ja fysiologia

GNCA/NST-kopiohaarassa 560 täydellistä 100-tikin jälkeä; 554,4 miljoonaa synapsipaikka-tikkiä. Tarkistin käy läpi kaikki 9 900 suunnattua paikkaa, kaikki 800 haaraa, 100 neuronia ja kaikki 20×30 kemiallista kenttää, aiempi laukaisu, todellinen sähköinen toimitus, E/I erikseen sekä vertailukynnyksen, refraktaarin ja laukeamisresetin. Mittaus bitintarkka kopioidun alkuperäisen ytimen kaikkia tiloja vasten. 142/142 historiallista NSA-kontrollin alku/loppuidentiteettiä täsmäsi. Tulokset koskevat tässä seurattuja juuria, eivät kaikkia mahdollisia verkkoja.

Vaihe0 lukittu, kirkas−tumma todellinen epälineaarinen haaraero baseline→200/35: p4 1.425→2.384, p5 1.707→2.769, vahva s0 1.721→2.797, NSA aktiivinen s0 1.602→2.985, hiljainen s0 2.947→4.563. Leikkautuminen ei pienene, jos kirkkaan vahvistus on sama 200 %: 200/35 ja 200/200 kirkkaiden haarojen clipping p4 80.21 %, p5 80.53 %, vahva80.21 %, fresh70.05 %, hiljainen83.33 %.

- Neljän tikin rytmi: baseline eri dendriittitiloista kaikki osuvat refraktaariin, −90 mV alarajaan (mallin luku) tai resettiin. 200/35 lisää 235 todellista jännite-eroa vaihe0:n parissa; lähin kelvollinen erotteleva mutta ei-laukeava marginaali −31.346. Ei erilaista aisti- tai päätösimpulssia.
- Viiden tikin rytmi: 200/35:n aistiryhmässä erot muuttuvat impulsseiksi (10/10 vaiheparia), mutta päätösneuronien erot jäävät analogisiksi. Vaihe0:n 32/40 päätösneuronia eri potentiaalissa; lähin kelvollinen samanaikaisesti ei-laukeava marginaali −3.543655. 200/0 lisää aistien Hammingia vielä kaksinkertaiseksi, mutta päätösimpulssit identtisiä.
- Vahva NSL:n lukkiutunut s0: 200/35 kasvattaa suurimman kelvollisen kontrastimarginaalin erotuksen 4.86→23.16 sisäistä yksikköä, mutta ei muuta aisti-, väli- tai päätösimpulsseja. Osassa vaiheita hyvin pieni päätöspotentiaaliero ilman havaittavaa muutosta saapuvassa dendriittisyötössä; kemialliset/fysiologiset välivaiheet ovat mahdollisia, ei osoitettu kausaalinen uutta oppimista.
- Hiljaisessa s0:ssa erilliset impulssit voivat kulkea ulos, silti 200/35:n lukitun vaihe0:n Hamming pienenee baseline33→24; 100/35→12. Toisenlaiset hiljaiset juuret voivat reagoida eri tavalla.

Viiden pääasetuksen 390 aktiivisten glyph-parin ja 460 aktiivisten matched-blank-parin päätösimpulssit täysin samat. 60 hiljaisen glyph-parin maskit eri. Historiallisten täsmäperiodien täysimatriisi testaa muutkin yhdistelmät erikseen. Kartat branches/trace/{neuron_signal_map,dendrite_signal_map,synapse_signal_map,chemical_signal_map}.csv (katso branchin oma tiedostonimiluettelo; kaikki 20 kanavaa ja alueet). Ei päätelmää, että sähköisen impulssin puuttuminen olisi kaiken informaation katoamista.

## 4. Natiivi ulostulo, STOP ja sonifikaatio

84 480 natiivia kyselyä, 6 008 688 suoritettua tikkiä, STOP keskeytti asianmukaisesti. 10 530 tasavahvistusparia täsmällinen NSA-raakadataan. 2 464 riippumatonta branchien ristikontrollia ja 177 408 tikkiä täsmällisiä. Vanhat kuusi ensisijaista aktiivista juurta, molemmat symboli- ja muotoperheet, kaikki vaiheet: kaikissa 64 yksilöllisessä asetuksessa 80/480 validia natiivia koodia, vain 00; yhtään paneelia jossa kaksi vakaata eri koodia ei ole (0/60). 200/35:n validimäärä ja jakauma täysin sama kuin 100/100 (80×00,367 abstain,33 STOP), 479/480 sama kuin taustablank. 100/35 ja 100/25: kaikki 480/480 natiivikyselyä samat kuin taustablank. Yksikään 56 kontrastista ei kasvattanut päteviä vastauksia. P4/P5/strong p4 4 096, p5 5 120, strong 5 120 heldout natiivia kyselyä, kaikki abstain.

168 WAVia todellisista spike-maskeista (144 natiivikyselyä, 24 hiljaisten passiivisia jälkiä). WAV on sonifikaatio, ei biologisen ajan mittaus tai synteettinen puhe; muunnos ja tarkistukset branches/output/PROTOCOL.md, RAPORTTI_FI.md ja audioindeksit. NSL-adapteri rakennettu mutta sitä ei ajettu. Symbolimerkitystä tai oikeita vastauksia ei ohjelmoitu verkolle.

## 5. Valaistus, harmaasävyt, inversio ja kohina

Kuusi mitatun kirkkauden olosuhdetta, sama impulssiajoitus: binääri p, harmaasävy .25+.5p, inversio 1−p, hämärä .35p, kohotettu mustataso .4+.6p ja deterministinen pikselikohtainen rajattu kohina. Jokaisessa intensiteettijakaumaltaan täsmäytetty satunnaissekoitus ja tasainen kokonaisannosverrokki, lisäksi ei-syötettä. Inversio ei tarkoita tumman kohteen tiedon poistamista; kohde näkyy kirkkaaseen taustaan verrattuna pienempänä virtana. Ulkoinen dekooderi ei ratkaise verkon puolesta.

Uusi aktiivinen lukittu 200/35: standardibinääri 1/6, kohotettu mustataso 1/6, inversio 2/6, harmaasävy/hämärä/kohina 0/6 diagnostisessa portissa, jossa myös tasainen annosverrokki. Inversion raaka H .04258/.05390 ja omassa olosuhteessaan positiivinen marginaali +.02438, mutta binääri↔inversio marginaali −.00008. Ei polariteetista riippumatonta identiteettiä. 100/35 kaikissa kuudessa olosuhteessa 0/6, binäärin aisti-H kasvaa .01117→.01353 ilman yhtään päätös-H eroa. Hiljaisten uusien kuuden lukitun juuren binääri-H baseline .00731/.00692, 100/35 .00156/.00119, 200/35 .00369/.00297; kontrasti voi heikentää erottelua myös ilman aktiivista rekurrenssia. Valaistuksen ja harmaasävyjen pienet marginaalit eivät osoita vakaata yhteistä symbolimerkitystä.

## 6. Muistijälki

(Katso alla täydennetty lopullinen mittausyhteenveto sekä branches/memory/RAPORTTI_FI.md.) Käytössä ovat samasta tilasta ja satunnaistiloista jatketut kaksi eri kuviota ja matched blank; 100,1k,10k,100k,1M. Erottelu ei ole muistia, ellei sama yhteinen neutraali ärsyke tai uusi koetehtävä anna toistettavaa aiemmasta kokemuksesta riippuvaa toimintaa. Ja tämäkin saattaa olla pelkkä attractorin muutos, ei merkityksellinen muistisisältö.

**Odottamaton miljoonan tikin fysiologinen jälki (200/35):** molemmat tarkkuushakuun käyttämättömät NSA:n aktiiviset vertailujuuret s6 ja s7, oppiminen lukittu. Synapsipainot ja kelpoisuusjäljet täsmälleen identtiset vaihtoehtoisten kuvahistorioiden välillä. Sama neutraali ärsyke tuottaa silti eri spike-maskit 1 000 000 tikin jälkeen.

| Vertailu glyph0 vs glyph1 | s6 | s7 |
|---|---:|---:|
| viimeiset 4096 maskia eri |1737/4096|4096/4096|
| paras ajoituslag±16 edelleen eri |1710/4064|4064/4064|
| sama neutraali 64-tikin probe, maskit eri |37/64|64/64|
| jäljellä olevat viimeiset256 impulssia g0/g1/blank |3155/3156/3155|2111/2108/2102|
| somaattisen tilan L1 ero |16.2483|254.48|
| dendriittitilan L1 ero |165.6755|621.39|
| reseptoritilan L1 ero |.100916|.8012|
| 5HT-varannon L1 ero |1.09e−5|.002588|
| MEL-esiasteen L1 ero |.0042503|.000282|

Seed6:n molemmat rytmit eivät olleet täsmäperiodisia ≤256 tikin tarkastelussa; seed7 glyph0:n late-period5, glyph1 ja blank aperiodisia ≤256. Seed6:n glyph0 ja blank täsmäsivät tarkan loppumaskin ja neutraalin readoutin osalta, glyph1 erosi. Sama seed6:n arkistoitu pelkkä 200/200 tasavahvistus palautui miljoonassa tikissä kaikilla vaihtoehdoilla samaan spike- ja probe-kuvioon; s7:n 200/200-vertailu tässä aineistossa on mitattu 100k:hon, ei väitetä miljoonan kokeeksi. S7:n neutraalissa probessa 513/516/522 impulssia g0/g1/blank eikä natiivi vastetunniste eronnut (sama code3, ei opittua symbolimerkitystä). S6:n riippumattoman glyph2:n kaikki natiivit vastaukset abstain. Ajoitusero ei selitä havaintoa pelkkänä lyhyen ajan vaiheensiirtona ±16 sisällä; jäljellä mahdollinen eri attractorin ja kemiallisten/fysiologisten tilojen yhteisvaikutus. Tätä ei pidä tulkita kausaalisesti todistetuksi yksittäiseksi kemialliseksi muistipaikaksi ilman erillistä tilansiirtokoetta.

Havainto on todellinen stimulus-historiasta riippuva toiminnallinen fysiologinen jälki lukituilla painoilla kahdessa erillisessä seedissä. Se ei ole todistus kielen oppimisesta, muistisisällön tunnistamisesta eikä yleisestä muistimekanismista kaikilla syötteillä. Tämä on NCA-R1:n kiinnostavin jatkotutkimusta perusteleva tulos, mutta ei kontrastin käyttöönoton hyväksyntä.

## 7. Ehdotus ja rajaukset

Kontrastivahvistus itsessään onnistui sähköisenä muunnoksena. Käytännön raja on myöhemmissä laukeamis-, refraktaari-, resetti- ja rekurrentin palautteen tapahtumissa; molempien symbolien siirtyminen eri sisäisiin vasteisiin voi silti päätyä samaan sähköiseen päätösimpulssikuvioon. Hiljaisuus tai korkeampi kokonaisaktiivisuus ei itsessään ole tavoite. Biologinen tulkinta jää mallin sisäiseksi; mitatut luvut eivät ole in vivo -mittauksia.

En suosita lisävahvistusta, uusia kynnyksiä, numeeristen rajojen muuttamista tai signaalipuskuria tämän aineiston perusteella. En käynnistä NSB-R1:tä tai NSP-R1:tä, enkä muuta tuotantoydintä. Täsmällisistä GNCA-jäljistä voidaan myöhemmällä erillisellä hyväksynnällä erottaa milloin matala ero muuttuu pysyväksi muistijäljeksi ja milloin se putoaa pois ennen päätösryhmän laukaisua. P4–P6, Mega/large-network project ja kaikki vanhat tilat säilytetään.

Kokeiden käynnissä ollut yhteys paikalliskoneeseen katkesi kerran. Keskeneräisten ajojen data säilytettiin erillisissä interruption-kansioissa; valmiita ajoja ei uusittu tarpeettomasti. Pitkien ajoketjujen jatkot tehtiin vain täydestä tarkistetusta checkpointista, rinnakkaisessa overlap-vertailussa jokainen jo valmistunut raakatikki täsmäsi. Tapahtuma ei ole fysiologinen tulos. Kaikki sellaiset kokeiden tulokset ja tekniset virheet on kirjattu haarakohtaisiin lokeihin. SVG-renderöinnin ensimmäinen XML-merkintävirhe korjattiin pelkässä kuvaotsikossa; mittausaineisto ei muuttunut. 

## 8. Valmistuneiden mittausten lisäyhteenveto

- Hakumatriisi ja tarkkuushaku: 82 944 +25 920 =108 864 toteutettua 100-tikin koeuraa, 10 886 400 impulssimaskitikkiä. 11 664 NSA:n tasavahvistuskoetta täsmälleen samoilla maskeilla, core/EN-digesteillä ja mittareilla. 720 täyttä tilatallennetta dekoodattu, 432 bitintarkkaa jatkokontrollia. Kaksi riippumatonta gate-laskentaa (coarse384 ja fine120 per-seed riviä) täsmäsi. Lukitun ja oppivan aktiivisen kohortin toiminnallinen Hamming samankaltainen. Oppivan vanhan aktiivisen kohortin 100/100,100/35,200/35 toteutunut synapsipainomuutosten L1 keskiarvo11.91,11.92,12.54; tämä ei ole osoitus hyödyllisestä oppimisesta. Kaikki kuusi aktiivista juurta säilyttivät jokaisen releasen jälkeisen 64-tikin aktiivisuusneljänneksen; kuusi parillista hiljaista pysyivät hiljaisina. Hiljaisten baseline päätös-H .00765/.00704; 100/35 .00220/.00147; 200/35 .00427/.00360. Laskettu kaikilla oppimislipuilla.
- Riippumaton varmennus: 192 mode-ajoa, 17 136 passiivista koetta/1 713 600 tikkiä, 1 152 648 natiivia query-tikkiä, 34 816 täydellistä tilaa, 1 496 täsmäjatkoa. Ensisijaisten s0–5 lisäksi lisäjuuret säilytetty: 200/35 2/11 aktiivista (s1 ja s9), samaannos 172.5/172.5 1/11 (s1), matalan taustan kaikki 0/11. Ensisijainen ON myös 200/35 ja samaannos 1/6. Todellinen L1 3576.96000051 vs3576.96003914 (ero 3.86e−5 FP32); L2 13832.47 vs10489.44. Molemmat säilyttivät aktiivisuuden, ei yleistyvää etua. Kaikki 2 053 SHA-tarkistetta varmennettu.
- Robustisuus: 78 ajoa, 117 748 koeuraa, 11 774 800 tikkiä; 3 864 arkistopariteettia, 2 000 näytteenotettua täydellistä tilaa, 4 230 144 FP32-kontrastinsiirtosolua ja 1 410 048 mitatun pikselikirkkauden solua bitintarkasti. Kaikki 827 SHA:t. Uudet riippumattomat 48 ajoa/31 248 koeuraa, molemmat oppimisliput: 100/35 kaikissa olosuhteissa0/6, 200/35 binääri1/6, inversion2/6, kirkas1/6, muut0/6. Oppiva inversion marginaali sisällä +.02660 mutta suunnanvaihdon yli −.00038. Kemiallisessa tilassa eroja ilman output-eroa: 200/35 aktiivinen lukittu neutral64 ADO:n kenttäkeskiarvon delta binääri+.001914, inversion+.003879, gray+.000872; DA+.000565/+.001117/+.000521. Kaikki 20 kanavaa taulukoitu (ei väitettä tietystä syystä ilman interventiota). 36 lisä-WAVia; yhteensä 204 WAVia.
- Fysiologinen muisti valmis: 324 todellista uutta koeuraa sisältäen smoke, 35 270 684 raakatikkiä, 4 040 FNV core+EN checkpointtia, 55 täsmäjatkosyöttöä. Yhdeksän keskeytyneen trajectoryn 4 896 384 jo toteutunutta päällekkäistä raakatikkiä täsmäävät uusinnan kanssa. 180 alkuperäistä NSA-yhtäläistä lyhyttä uniform/blank-koetta, 72 aiempaa pitkän ajan viitettä, 16 täsmälleen annoksetonta blank-uudelleenkäyttöä (ei uutta simulaatiota). 1 454 matched recovery -vertailua, 380 probe-paria, 22 040 fysiologista ryhmää, 2 280 EN/core-yhtäläisyyttä. 928 identtistä heldout-glyph2-kyselyä, 805 abstain44 STOP79 validia (78 code3,1 code0; ei code2). 7 649/7 649 branch SHA-varmennettu.
- Muistin lisäkontrollit: historialliset p4/p5, oppiminen ON/OFF kaikki neljä kontekstia 200/35 miljoonassa tikissä glyph0/1/blank tarkalleen identtinen late4096 maski; sama neutraali probe p4 896 ja p5 727 impulssia; kaikki abstain. Seed6 oppiva 200/35 1M glyph1 eroaa glyph0:sta 3277/4096 loppumaskissa, 51/64 yhteisen proben maskissa, output Hamming903; glyph0/blank abstain, glyph1 STOP. W464 paikkaa eroa (L1 2.6343), E5853 (L1 210.262). Sitä ei voi kutsua painoista riippumattomaksi muistiksi tässä ON-kokeessa. Vertailukandidaatti 100/35 samalla seed6:lla 1M sekä lukittu että oppiva: täysin identtiset late4096 maskit, yhteinen neutraali probe täsmälleen757 (locked) tai754 (ON) impulssia, kaikki abstain. Heikompi tausta ei siis parantanut fysiologisen muistin toiminnallista kestoa tässä kontrollissa.

Erillisen miljoonan tikin koesarjan tulokset osoittavat tietyn ärsykehistorian voivan ohjata hermoverkon pitkäkestoisesti erilaiseen dynamiikkaan. Tämä antaa kausaalisesti tulkittavan ärsykeintervention mutta ei yksin osoita muistisisältöä, eikä syytä yhdelle ionille tai kemialliselle aineelle. Valikoidut 100/35/200/35 muistiverkot eivät ole tilastollinen osoitus kaikista 56 pisteestä. 

- Historiallinen varmistus: kaikki 30 juuri/oppimislippu-ajoa (14 täsmäperiodin/strong-vaihetta per oppimislippu sekä kuusi aktiivista/kuusi hiljaista NSA:n vanhaa lähtötilaa). 125 538 passiivista koeuraa, 12 553 800 passiivista tikkiä ja 1 228 680 natiivia query-tikkiä. 15 444 NSA:n yhtenäisen vahvistuksen arkistopariteettia täsmällisiä, 3 234 yhteisriviä 100/100 matriisin ja NSA:n kontrollin välillä identtisiä. 2 259 684 reittimittarin riviä. Kaikki 56 varsinaista kohtaa ja 9 kontrolliriviä molemmilla oppimistiloilla, all phase start täsmäperiodisilla juurilla. Vahvat p4/p5/strong purkautumattomat, ei natiivia monikoodisuutta. Historiallinen native s2-l0 200/35 paransi kahden renderin erottelua, mutta 200/100,300/100 ja NSA300/300 täsmälleen sama aggregaatti: ei kontrastispesifistä etua. Hiljaisissa vanhoissa 6/6 lukituissa juurissa 200/35:n Hamming pieneni ja satunnaisrenderöintikontrollin marginaali oli parempi kuin symbolin oma. Historiallisen native-kohortin locked 200/35 Hamming cell×tick H1/H2=157.206/295.283 (baseline42.683/43.183), mutta ristiinrenderöinnin marginaali pieneni 32.367→30.778; 200/100 marginaali60.239. Historiallisen kohortin aggregaatti (ei uusi juurikohtainen NSA-portti) läpäisi vertailun vain asetuksilla125/100 ja150/100 molemmissa oppimislipuissa. Täyden haaran raportti ja vertailutaulukot erikseen.

## 9. Säilyvyys, toimitus ja lopputarkistus

Ennen/jälkeen SHA256: **332 271/332 271 alkuperäistä Ghost_Micro_Lab-tiedostoa täsmää**, ei yhtään tarkistusvirhettä ja sama alkuperäisten tiedostojen lukumäärä. Katkennut ensimmäinen luettelointi säilytetty sellaisenaan ja täydennetty 91 385 puuttuvalla hashilla; lopullinen riippumaton koko tiedostopuuhun tehty SHA256-tarkistus läpäistiin. Alkuperäisiä verkkoja, opittuja checkpointteja, Mega-koodia, STOPia, vakiintuneita P4–P6-rajoja tai GNCA/R17-projekteja ei muutettu. Uudet käynnistäjät, lähdekoodikopiot ja data on eristetty NCA_R1-hakemistoon. Keskeytyneet datat ovat erillään eivätkä vääristä valmiita mittauksia.

Toimitettava analyysi-ZIP sisältää suomenkielisen pääraportin, kaikkien 56 kontrastin matriisin, porttikuvat, lähdekoodit, haarakohtaiset analyysit, kartat, WAV:t ja edustavat raakamaskit. Täydellinen paikallinen tutkimusarkisto: 
~/Ghost_Micro_Lab/NCA_R1/delivery/NCA_R1_TAYSI_RAAKADATA.zip
Täydet raa'at alku- ja lopputilat, kaikkien koehaarojen raakadata, tarkistintoteutukset, keskeytyneet lokit sekä alkuperäisten SHA-tarkistus ja kaikki uuden projektin SHA256:t. Erillinen full-arkiston SHA256 osoittaa koko tiedoston eheyden; arkiston manifesti osoittaa jäsenkohtaiset summat. Analyysipaketissa on oma tiedostokohtainen manifesti. 

**Lopputila: NCA-R1 valmis tutkimuksena, ei hyväksyttyä tuotantokertoimen muutosta. NSL-opetus, NSB-R1, NSP-R1, R4.2 ja R17 eivät käynnisty.**
