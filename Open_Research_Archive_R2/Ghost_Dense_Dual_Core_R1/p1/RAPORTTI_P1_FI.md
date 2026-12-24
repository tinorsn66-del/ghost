# GHOST DENSE DUAL CORE R1 – P1
**P1 12B häviötön vertailija läpäisee pienen kokeen. 8B FP16 HYLÄTTY. P0 resurssiportti edelleen hylätty. Ei P2:ta eikä verkon kasvattamista.**

## Menetelmä
Kaksi ennalta valittua EN-R1:n lukittua kokonaismekanismitilaa results/s0-locked-l0-all ja s1-locked-l0-all, state-100000.bin + .en sidecar, kopioina tässä P1-projektissa. Kaikki 20 kanavaa ja EN kaikki mekanismit; 100 neuronia, 9900 slottia, 800 dendriittihaaraa, 30 aluetta, .035/.985 natiivi oppiminen. Kopioidun EN-R1:n scale_kernel.c on muuttamaton. Wide16 ja olemassa oleva BN_PACKED compile-time 12B ajavat saman aritmetiikan ja saman EN hookin, alkuperäinen FP32/FTZ. Half-kopio käyttää FP32-aritmetiikkaa ja pyöristää kummankin paikan FP16:ksi jokaisen tikin lopussa sekä alussa. Jokaisessa vaiheessa 64-bittinen Pack8 todella enkoodataan ja dekoodataan; testiharjoite käyttää wide16 työskentelykopiota eikä ole tuotantokäyttöinen 8B suoraan laskeva kernele. Siksi RAM- tai suorituskykysäästöjä ei ole mitattu tästä harnessista. Reitti (17 target, 3 branch, 1 E/I, loput 11 nolla) validoitu kaikkiaan 1,6 miljoonalla kombinaatiolla. Kaikki 63488 äärellistä binary16-koodia exact roundtrip; 63486 puolivälin RNE/tie pariteettia, merkillinen nolla ja subnormaali, kuusi invalid-input-tapausta. F16C käytettiin BC-250:llä; ei automaattista FP16-flushia tietovaraston kautta.
 
r15_causal_driver.c laboratoriokopiossa kaksi instrumentointimuutosta: dispatch oikeaan tallennusvertailijaan ja toimintopäätösten kirjaus native action commit -kohdassa. Ei uusia oppimissääntöjä. harness.c kääntää wide ja packed12 helpperit, vertaa jokaisella tikillä loogisen tilan, scratch, täyden checkpoint-koodauksen ja EN-sidecarin. FP16 loop vertaa samanaikaisesti kun molemmat tehtävät jatkuvat, sekä lopullisen tehtävätilan; jos tehtävien kesto eroaa, loppuvertailu voi olla eri ajasta, mutta se ei vaikuta mitattuun toimintaeron todentamiseen. Ei yritetty pakottaa myöhempää ympäristöä samaksi, sillä task closed-loop itse on osa testiä.

4 peräkkäistä kurssia (2 juurta × lukittu/oppiva), jokaisessa 256 neutraalia tikkiä ja 8 alkuperäistä tehtäväindeksiä 0,1,6,7,8,9,11,12. Uudet tehtäväsiemenet490701/491410, ei tulosten mukaan valittu. Ei tilan nollausta tehtävien välillä. Käyttäytymisen STOP säilyy native päätöstoimintona, ei väitetä uuden skaalatun järjestelmän STOP:n varmennusta. 
   
## Tulokset
FP32 packed12 vs wide16:
- Kaikki 32 tehtävää ja 3596 task-tikkiä (1612 lukittu +1984 oppiva) sekä 1024 neutraalia tikkiä: täsmällinen looginen tila ja kaikki scratch-lanet sekä EN-state, täsmällinen natiivi toimintojono. Molemmilla sama tehtävä/STOP/tulos. Vertailu käyttää oikeaa 12B tallennusta, ei pelkkää tiedoston uudelleenpakkausta.
- 12 päätepisteen checkpointit (3 layout ×4 kurssia) tallennus/luku täsmäävät. Vanha v4 codec normalisoi 12B layoutin loogiseksi wide v4 -esitykseksi, ei uusi 12B tallennusschema. Kaikki 12 checkpointit ja EN-sidecarit tässä paketissa.
- 4 erillistä palautusjatkoa ×64 tikkiä (256 per vertailija): wide ja packed12 jatkavat täsmälleen samoina; 8B:n oma tallennettu kvantisoitu tila palautuu deterministisesti toiseen samoin kvantisoituun kopioon. Tämä ei ole FP16-ekvivalenssi FP32:een.
- Alkuperäisten 100k/500m resurssi-/oppimis-/tehtäväporttien läpäisyä ei tästä voi päätellä. Molemmat neutraalit kopioidut EN-juuret olivat hiljaisia, joten aktiivisen rekurrentin dynamiikan kattava testi puuttuu.

8B FP16 vs wide16:
| Metrinen suure | 16 lukittua tehtävää | 16 oppivaa tehtävää |
|---|---:|---:|
| eri toimintojono |0|7|
| eri onnistuminen |0|1|
| eri STOP |0|3|
| eri tulos |0|4|
| eri kesto |0|5|
| suurin absoluuttinen painovirhe |0,00012207|0,57080805|
| suurin absoluuttinen kelpoisuusvirhe |0|0,23724422|
| suurin kemiallinen aluekentän virhe |0,00000435|0,40208597|
| suora painon kvantisointi nonzero→0 |0|66773|
| kelpoisuuden vastakkaiset merkit referenciaan verrattuna |0|648066|

Nämä ovat slot-tick-tapahtumien summia eivätkä yksilöllisten anatomisten yhteyksien lukumääriä. Suora half-muunnos ei vaihtanut ei-nollaisen kelluvan arvon merkkiä kummassakaan suunnassa (0), mutta kehityskulku voi vaihtaa kelpoisuusarvon merkkiä verrattuna FP32:n eri kehityskulkuun. 8B haarassa e saturointirajat eivät yksin paljasta menetystä. 3282564 painon kvantisointitapahtumaa, joissa yritys muutti FP32 väliarvoa ja tallennettu arvo jäi entiseen FP16-arvoon; 809364 vastaavaa eligibility-tapahtumaa. Vertailukohdan muutos on todellista numeriikan vaikutusta oppimiseen. Relative max (ref abs>=.01) w≈12,797 ja e≈14,614, eli paljon yli 1 % protokollan. Sekä .001 absoluuttinen että kemiallinen raja rikkoutuvat. 16 lukitun tehtävän vastauspariteetti ei poista oppimisen riskiä.

### Yllättävä staattinen numeerinen mekanismi
Erillinen skalaariyhtälö (8 haarassa 1024 askelta, .035/.985, e:n päivitys FP32, w:n päivitys samasta uudesta e:stä, molemmat tämän jälkeen half-varastoon).
Esimerkki e0=.2, g=.01, w0=1: FP32 w=1.00459492, half w=1 (kertyvä pieni muutos katoaa). FP32 e=3.79959495e-8, half e=1.96695328e-6 (pyöristys muodostaa pysyvän jäämän, .985 ei enää pienennä tallennettavaa arvoa). G=.1 puolestaan FP32 w=1.04596412, half1.02246094. Näin ongelmana ei ole vain pieni absoluuttinen virhe per muunnos; se voi estää kokonaisen oppimisprosessin tai muodostaa valepysyvän muistin. Ei uutta korjausmekanismia tai hyväksymisrajan löysennystä.

## Vaihtoehto
Erillinen P1b (lossless 11B) testattiin: kaksi FP32 ja 3B reitti. Reitin provenanssi, varabitit ja byte offset 64 bitit tutkittu ilman FP16:ta. Rakenteen testit läpäisevät, mutta 11B ydin/tehtäväpariteetti ja suorituskyky vielä varmentamatta; 5,5 GB pelkät slotit eivät mahdu nyt turvallisesti.

Mahdollinen erillinen tuleva route-implicit ehdotus: 8B puhdas FP32 w/e ilman metadataa, vain jos uusi kiinteä, versionoitu topologia todella voidaan generoida deterministisesti lähde/slot/seed-kombinaatiosta ja kohteen lajittelu, branch sekä E/I toistuvat bittitarkasti. Ei sovellu mihin tahansa historiallisesti opittuun tai muuttuvaan graafiin eikä saa hävittää olemassa olevia reittejä; reittien hash checkpointissa, laskentakustannus ja mahdolliset työtaulukot mukaan. Topologia on erillinen tutkimusmuuttuja, ei valmiita hermoratoja tai vastauksia. Tämä 8B ehdotuskin BC250 nykyisessä muistitilassa ylittää resurssiportin. Mixed-precision w FP16/e FP32 ei automaattisesti korjaa painon pienten muutosten stagnointia; w FP32/e FP16 ei korjaa jäljen kuollutta aluetta. Mahdollisia erillisiä tutkimushaaroja vasta myöhemmin, ei toteutettu.

## Toistettavuus
Aja erillisessä P1-kopiossa bash build.sh, sitten host loader (ks. run.sh); alkuperäiset lähteet ja tilat eivät muutu. Tuloslokeihin ei kirjoiteta alkuperäisissä hakemistoissa. Kaksi käännösvirhettä (name collision/puuttuva clip, POSIX feature macro) dokumentoitu, molemmat korjattu ainoastaan harnessissa ennen laskentaa, myös hallittu FP16 skalaarin päivitysjärjestys. Raw CSV ja checkpointit säilytetty. Kaikki lähde- ja tilatarkistukset mukana. **P1 ei täytä FP16 porttia. Ei P2:tä eikä tuotantoa.**
