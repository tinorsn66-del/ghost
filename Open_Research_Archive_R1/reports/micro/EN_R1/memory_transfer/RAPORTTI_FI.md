# EN-R1: fysiologisen ja synapsipainoihin tallentuneen vaikutuksen erottelu

## Mitä testattiin
Kuusi siemenparia, aktiivinen ja hiljainen R5-lähtötila sekä aikaisemman 100 000 tikin native/EN-jakson oppiva ja lukittu muoto: 24 tarkasti paritettua tilaparia. Käytettiin EN-R1:n native- ja all-yhdistelmän valmista 100 000 tikin fysiologista checkpointia. EN:n uusia vapautusmekanismeja ei käytetty tässä arvioinnissa ollenkaan (natiiviydin, EN-kutsulle virhevartio); alkuperäinen native-vapautus säilyi. Painot ja eligibility lukittu, alkuperäinen tehtävänrajapinta sama, ei ulkoista onnistumispalautetta. Kaikki 100 neuronia, 9 900 paikkaa ja 20 kanavaa.

Ensin erillinen natiivi palautuminen ilman syötettä 0/1 000/10 000 tikkiä, jonka jälkeen neljä käyttötilaa:
- NN: native-fysiologia, native-painot.
- EE: EN-fysiologia, EN-painot.
- NE: native-fysiologia, EN-painot.
- EN: EN-fysiologia, native-painot.

Painosiirrossa vaihdettiin vain synapsien painoarvot vastaaviin paikkoihin. Eligibilityä, reseptoreja, kemiaa, dendriittejä tai muita tiloja ei siirretty; palautuskopio osoitti täyden tilan yhdenvertaisuuden painojen palautuksen jälkeen. Lisäksi vastavuoroiset painosiirrot tehtiin jo ennen palautumista erillisenä kontrollina, sekä alkuperäinen R5-lähtötila arvioitiin vertailuna. Kussakin tilassa sama jatkuva 24 tehtävän alkuperäinen ja riippumaton 261701+709*k tehtäväsarja; ei nollausta tehtävien välillä.

21 888 tehtävää, 456 täydellistä tilacheckpointia ja seuraavan tikin tarkistusta. Kaikki 576 raakatiedoston SHA-256-tarkistussummaa täsmäsivät. Kaikki 60 alkuperäistä tilahashia ennen/jälkeen täsmäsivät. Lukitun oppimishistorian painosiirrot no-op-tarkistus, sama alkuperäinen lähtötila kahdessa aikaisemman oppimistilan haarassa täsmälleen sama tulos. Ei P4–P6-väitettä tai alkuperästen muutoksia.

## Tärkein tulos: vaikutus ei siirtynyt painojen mukana
Kaikkien 4 kontekstin, 3 palautumisajan ja 2 tehtäväsiemenjoukon yhteisessä vertailussa:
- EN-painot native-fysiologiaan (NE verrattuna NN): **0/3 456 tehtävän lopputulos muuttui**.
- Native-painot EN-fysiologiaan (EN verrattuna EE): vain **3/3 456**.
- Suora EN- ja native-tilan ero (EE verrattuna NN): **289/3 456** lopputulosta muuttui.
- Painosiirto ennen palautumista verrattuna palautumisen jälkeiseen siirtoon: NE 0/2 304, EN 3/2 304.

Tämä ei tarkoita etteivät painot voisi milloinkaan sisältää muistia. Näiden 100 000 tikin EN- ja native-tilojen väliset erot eivät kuitenkaan siirtyneet tämän painosiirron mukana. Mitattu käyttäytymisero seuraa pääasiassa muuta fysiologista tilaa.

## Riippumattoman tehtäväsarjan onnistumiset /132
| lähtötila, aiempi jatko | palautuminen | lähde SS | NN | EE | NE | EN |
|---|---:|---:|---:|---:|---:|---:|
| aktiivinen, lukittu |0|17|16|16|16|16|
| |1000|16|16|30|16|30|
| |10000|16|16|16|16|16|
| aktiivinen, oppiva |0|17|16|18|16|17|
| |1000|16|16|42|16|43|
| |10000|16|16|29|16|29|
| hiljainen, lukittu |0|42|52|50|52|50|
| |1000|37|52|50|52|50|
| |10000|48|52|50|52|50|
| hiljainen, oppiva |0|42|50|49|50|49|
| |1000|37|50|49|50|49|
| |10000|48|50|49|50|49|

Aktiivisen oppivan haaran 1 000 tikin EE−NN +19.70 prosenttiyksikköä riippumattomissa tehtävissä, kuuden siemenen bootstrap95% [0,40.91]; pääosin kahdesta siemenestä. Alkuperäisissä tehtävissä 40 vs13, +20.45 pp [0.76,41.67]. 10 000 tikin riippumattomassa arvioinnissa 29 vs16, +9.85pp [0,28.03], pääosin yhdestä siemenestä. EN:n tilasta siirretyt painot nativeen eivät parantaneet tulosta lainkaan, vaikka painoero L1 oli aktiivisissa oppivissa siemenissä 0,115.0565,.002465,0,395.7599,123.3695. Native-painoilla EN-fysiologiassa tulos säilyi. 1 000 tikin itsenäisissä tehtävissä vaikeampia ei-triviaaleja onnistumisia vain6/60 vs4/60, mahdottomien STOP 0/12 molemmissa. Ei osoitusta laajasta oppimisesta; yksinkertaisten tehtävien bias ja siemenriippuvuus huomioitava. Lukitussa aktiivisessa haarassa painot olivat identtiset, mutta fysiologinen transientti toi 1 000 tikissä 30 vs16 ja hävisi10k.

Hiljaisessa haarassa käyttäytymisen erot säilyivät kaikissa palautumisajoissa, mutta kokonaisonnistuminen ei parantunut. Lukittu 50 vs52 (19 eri tehtäväpäätöstä), oppiva 49 vs50 (20). Ero fysiologiassa oli hyvin pieni ja täsmälleen samansuuruinen 0/1k/10k: maksimi aluekeskiarvokemia 5.37e−6, reseptorikeskiarvo1.106e−4, kalvopotentiaali1.22e−4 malliyksikköä; kynnys/aktiivisuus/adaptaatio ei eroa mitatuissa riveissä. FP32:n pienen jäännöksen tai numeerisen kiintopisteen mahdollisuus on tutkittava erillisellä tarkkuustestillä; ei väitteitä pitkäkestoisesta toiminnallisesta muistista. Hiljaisessa oppivassa haarassa painoero vain .000229–.001537 per siemen, ei painosiirron tehtävävaikutusta.

Aktiivisen tilan kaikki 6/6 säilyivät spontaanisti aktiivisina natiivissa palautumisessa, EN:n myöhäinen impulssimäärä yleensä alempi (kuten tehtäväaktiivisuus); 10k aktiivisen oppivan EN/native fysiologiassa aluekemian keskiarvon ero maksimissaan .00739, reseptorikeskiarvo .00921, kynnys7.42 malliyksikköä. Nämä ovat kontekstiin jääneitä fysiologisia eroja, ei vielä yhden mekanismin yksilöinti. Lisätutkimuksessa kannattaa erikseen siirtää kemia/reseptorit ja sähköinen solutila identtisillä painoilla sekä testata FP32/FP64 jäännös.

Raaka: logs/run-20261223-145702-1616152; kaikki checkpointit, task/chem/neuron/state CSV:t. aggregate.json sisältää per-siementen tulokset, vastavuoroiset erot ja bootstrapit. memory_transfer.svg visualisoi riippumattoman tehtäväsarjan tulokset. Alkuperäiseen EN/NCIS-projektiin ei tehty muutoksia.
