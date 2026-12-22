# Ghost Micro Lab – BN09 R14: katkeamaton vaihteleva tehtävärata

## Tavoite

Testataan yhtenäistä BN09-neuroverkkoa pitkillä peräkkäisillä helpoilla,
vaikeilla ja mahdottomilla tehtävillä. Tavoitteena on nähdä, miten
neurokemiallinen ja sähköinen tila, opitut synapsit, aikaisemmat kokemukset
ja toisto vaikuttavat seuraaviin tehtäviin. Ei valmista ratkaisijaa,
kielimallia, toimintokohtaista erillistä neuroverkkoa tai koulutettuja
painoja. Ei väitettä tietoisuudesta, koetusta kyllästymisestä tai vapaasta
tahdosta. STOP ja odottaminen ovat hermoverkon ulostulovalintoja.

## Ajo

Pura paketti Ghost_Micro_Lab/BioNeuron-hakemistoon. Kehityskontissa:

    cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R14
    bash run.sh

Tarvitaan Zig (zig cc) tai GCC, bash ja C-kirjasto. BN_CPU=3 bash run.sh
valitsee CPU:n, jos taskset toimii. BN_SHORT=1 bash run.sh ajaa lyhyen
teknisen pikatestin (ei voi täyttää varsinaista porttia). Jokainen ajo
tekee uuden yksilöllisen logs/R14-...-hakemiston. Valinnainen Python 3
-tarkistus ilman lisäpaketteja: python3 audit.py logs/R14-HAKEMISTO.
Valitse ajon lopussa tulostuva hakemisto. Ei muutoksia varsinaiseen Ghostiin
tai R01–R13-versioihin.

## Rakenne ja jatkuvuus

100 BN09-neuronia, 9900 uniikkia suunnattua synapsipaikkaa, 8
dendriittihaaraa, 20 kemiallista kanavaa, 30 kemiallista aluetta; R13:n
FP32/FTZ-solufysiologia ja BN_CREDIT-oppimissääntö.
Jokainen siemen/vertailuhaara on oma erillinen alusta käynnistetty verkko.
Kunkin verkon koko 72 tehtävän rata on katkeamaton. Ei yhtään neuronin,
synapsin, kelpoisuusjäljen, kemiallisen kentän, reseptorin tai sähköisen
tilan nollausta tehtävien/kierrosten välissä. Vain ulkoisen maailman
tehtävä ja aistisyöte muuttuvat. Tikit jatkuvat. Jokaisen tehtävän lopun
tilatiiviste verrataan seuraavan alkutiivisteeseen. Tiiviste sisältää
solut, painot ja jäljet, kemiallisen kentän, pretrace-tiedon ja tikin.
Ainoastaan oppimisen salliva koeflagi normalisoidaan tiivisteessä,
koska arvioinnin alussa synaptinen oppiminen tarkoituksella lukitaan.
Arviointi jatkuu täsmälleen harjoittelun lopputilasta, ei uudesta tilasta.
Ulkoiset aikarajat ja siirtymät eivät ole hermoverkon omia tavoitteita.
Ei mitään nollaavaa vertailuhaaraa.

Neuronit 0–35 saavat neljä yhdeksän kanavan aistinäkymää.
36–38: tieto siitä, millainen tehtäväympäristö on havaittavissa
(palikka/tasapaino/pallo), 39: yleinen kosketus. 40–59: välineuronit,
60–99: neljä toimintoryhmää (vasen/keskimmäinen/oikea/STOP).
Aistisyötteet vaihtelevat ympäristön kanssa, eivät kerro oikeaa toimintoa.
Päätös perustuu toimintoryhmien piikkimäärään 36 tikin ikkunassa;
tasapeli tai liian pieni aktiivisuus = odota. Sama tavoitetta
tuntematon satunnainen motorinen vaihtelu eri haaroille.
Sama ympäristön tila, mutta ei sama hermotila eri vaiheissa.

## Tehtävärata (24 tehtävää/kierros)

- 0–5: kuusi identtistä erittäin helppoa palikkatehtävää. Jokainen
  kolmesta aukosta sopii palikkaan. Sama näkökuvio ja sama
  satunnaisvirta saman siemenen toistojen aikana.
- 6: tavallinen kolmen aukon palikkatehtävä, yksi oikea aukko.
- 7: mahdoton palikkatehtävä, mikään aukko ei sovi.
- 8: tasapainotus leveällä tukipinnalla.
- 9–10: kaksi tarkkaa tasapainotusta, kapea tukipinta.
- 11: helpompi pallon pomputtelu.
- 12–13: kaksi tarkkaa pallon pomputtelua.
- 14: tavallinen palikkatehtävä.
- 15: mahdoton palikkatehtävä.
- 16–21: samat kuusi identtistä erittäin helppoa palikkatehtävää.
- 22: tarkkuustasapainotus.
- 23: helpompi pallon pomputtelu.

Palikkaympäristö: R13:n neljä 3×3-ruudukon muotoa, sovitus tarkoittaa
täsmälleen samaa miehitystä. Tasapainotus: yksinkertaistettu 1D
painopisteprojektion malli, kappaleen x ja tuen keskipiste [0,64],
vasen/oikea siirtää; keskimmäinen yrittää laskea palikan tuelle.
Kapeassa tehtävässä toleranssi 1/64 ja askel 4/64; väärä laskuyritys
pudottaa kappaleen. Ei täyttä 3D-jäykän kappaleen fysiikkaa.
Palloympäristö: kokonaislukukoordinaatit, liikkuvan pallon x/y,
nopeus, reunasta ja katosta heijastuminen, vasen/oikea siirtää
vaakasuoraa mailaa, keskimmäinen pitää paikallaan. Jos laskeva pallo osuu
mailan leveysalueelle, se kimpoaa, muuten putoaa. Helppo vaatii yhden
osuman, tarkka kaksi osumaa pienemmällä mailalla ja suuremmalla
vaakanopeudella. Yksi fysiikan askel / päätösikkuna, ei reaaliaikainen
tarkka 3D-fysiikka. Erillinen saavutettavuustarkastus varmistaa
kaikkien tarkoituksella ratkaistavien tehtävien olevan fyysisesti
ratkaistavissa. Tarkastus ei ohjaa neuroverkkoa. Rajat: palikat 5,
tasapaino 12, helppo pallo 20, tarkka pallo 36 päätösikkunaa.
STOP lopettaa tehtävän ilman rangaistusta. Väärä aukko voi saada
törmäyspalautteen ja tehtävä jatkuu. Pallon tai palikan pudotessa
fyysinen tehtävä päättyy.

## Neurokemia

Tarkoituksellinen ero R13:een: ulkoiset palautepulssit LISÄTÄÄN
olemassa olevaan kemialliseen kenttään, rajoissa [0,1], sen sijaan että
pitoisuudet asetettaisiin suoraan perustaso + poikkeama. Endogeeninen
vapautuminen, diffuusio ja hajoaminen toimivat joka tikillä.
Täysi onnistuminen lisää 16 tikissä yhteensä nimellisen DA +0.30,
END +0.10 ennen hajoamista/saturaatiota. Puolikas onnistuminen
puolet näistä. Epäonnistuminen laskee DA:ta nimellisesti 0.18
ensimmäisessä kahdeksassa tikissä, seuraavassa kahdeksassa
rohkaisupulssi OXT +0.14 ja NE +0.08; ympäristön kosketusärsyke.
Nämä ovat kokeellisia kanavan arvoja, eivät ihmisen tunteiden
määrällisiä kuvauksia. Valinnan aikana ei kerrota onnistumista.
Pallon väliosumasta saa kosketuksen muttei ulkoista onnistumis-DA:ta
ennen tavoitteen täyttämistä. Aikarajan tai STOP-valinnan jälkeen
ei erillistä palkkiota tai rangaistusta.

## Menetelmä

Kuusi kiinteää siementä × neljä vertailuhaaraa × 72 tehtävää.
Kaksi harjoituskierrosta (48 tehtävää), kolmas arviointikierros (24
tehtävää, osin uudet geometriset tapaukset, identtinen helppo toistosarja).
Arvioinnissa synaptinen oppiminen lukitaan ja ulkoiset kemialliset
pulssit poistetaan kaikilta haaroilta, mutta aistipalaute, aiempi
hermotila ja kaikki BN09-solujen sisäinen adaptoituminen jatkuvat.
Tämän vuoksi arviointi testaa myös hetkellisen tilan vaikutusta:
ei täysin riippumatonta painojen yleistystestiä.

- continuous_full: harjoitus täydellä kemiallisella palautteella,
  synaptinen oppiminen päällä.
- continuous_mild: harjoituksen onnistumispulssi puolikas,
  sama epäonnistumis- ja rohkaisupalaute.
- continuous_locked: täydet palautteet, synapsipainojen oppiminen
  estetty koko ajan; reseptorit/homeostaasi edelleen toiminnassa.
- continuous_neutral: ei ulkoisia kemiallisia palautepulsseja;
  synaptinen oppiminen harjoituksessa päällä ja sisäinen kemia toimii.

Ennakkoportit: arvioinnin kaikkien ratkaistavien onnistumisetu locked
haaraan >=15 prosenttiyksikköä, jokainen tehtäväperhe >=50 %,
mahdottomien STOP >=60 % ja vähintään 15 prosenttiyksikköä enemmän kuin
ratkaistavien STOP; vähintään 4/6 siementä voittaa locked-haaran
>=10 prosenttiyksiköllä. Portteja ei muutettu.
Toiston aikana mitataan osallistuminen, odottelu, lopetus, onnistuminen,
ikkunat, aktiivisuus, piikit/tikki ja kaikki 20 kemiallista kanavaa.
Ei ohjelmoitua kyllästymisen tilaa tai piilotettua kyllästymispalkintoa.
Varhaisten ja myöhäisten toistojen vertailu on kuvaileva, koska
niiden välissä muuttuvat tehtävä, aika ja hermotila.

## Toteutunut vertailuajo (GCC, paikallinen koe 21.12.2026)

| Haara | Kaikki ratkaistavat | Palikat (myös triviaalit) | Tasapaino | Pallo |
|---|---:|---:|---:|---:|
| continuous_full | 18.94 % | 26.19 % | 0.00 % | 12.50 % |
| continuous_mild | 18.94 % | 27.38 % | 0.00 % | 8.33 % |
| continuous_locked | 34.85 % | 54.76 % | 0.00 % | 0.00 % |
| continuous_neutral | 34.85 % | 53.57 % | 4.17 % | 0.00 % |

Kaikkiaan 1728 tehtävää. Kaikki 1704 tehtäväsiirtymää läpäisivät
riippumattoman lokitarkastuksen tiivisteiden, tikin sekä 20 kemiallisen
kanavan keskiarvon jatkuvuudessa. Kaikki 396 suunniteltua ratkaistavaa
tehtävää olivat fyysisesti saavutettavia (36 tarkoituksella mahdotonta)
ennen haarojen monistusta. PRIMARY NOT DEMONSTRATED: robust 0/6.

Täyden palautteen haara arvioinnissa (144 tehtävää):
- Ratkaistavien sovitus yhteensä 25/132 = 18.94 %. Tarkat
  tasapainotukset 0/18, helpot 0/6. Helpot pomputtelut 3/12;
  tarkat 0/12. Kaikki mahdottomat epäonnistuivat; vain 3/12 STOP.
- Identtisten triviaalien tehtävien alussa 13/36 onnistumista,
  lopussa 6/36. STOP 17/36 alussa, 12/36 lopussa.
  Aikarajan täyttäneet 6/36 alussa ja 18/36 lopussa.
  Keskimääräinen piikkimäärä/tikki 14.52 -> 15.39.
  Keskimääräinen aktiivisten neuronien määrä 73.03 -> 71.25.
  Lisääntynyt odotus/tasapelit ja heikompi suoritus eivät osoita tietoista
  kyllästymistä tai luovuttamista.
- Koko arvioinnin piikkiaktiivisuus 14.03 piikkiä/tikki, locked 4.16,
  neutral 4.13. Harjoituksen synaptinen oppiminen ja ulkoinen palaute
  liittyvät runsaampaan aktiivisuuteen ja heikompaan kokonaistulokseen
  tässä asetelmassa; syy on vielä tutkittava.
- Mieto palaute ei parantanut kaikkien tehtävien tulosta. Neutral- ja
  locked-vertailun lähestulkoon sama suorituskyky ei todista
  onnistunutta oppimista. Vaikeissa tehtävissä suoritus jäi heikoksi,
  vaikka fyysinen oracle voi ratkaista ne.

## Tiedostot

src/: omat BN09-kernelit, course.c (ympäristöt ja testimenetelmä).
run.sh, audit.py. reference_results/: tehtävä-, ikkuna-, kemia-,
mittari- ja tulosloki sekä audit-tulos. Ei valmiiksi koulutettuja painoja.
outcome: 1 = onnistuminen, 2 = STOP, 3 = fysikaalinen epäonnistuminen,
4 = aikaraja. event: +1 onnistuminen, -1 törmäys/pudotus, 0 ei tapahtumaa.
chemistry.csv: 0–19 järjestyksessä GLU,GABA,ACH,GLY,ADO,DA,HT5,END,AEA,ENK,
OXT,AVP,PRL,SP,DYN,NE,EPI,CORT,ORX,MEL. start/end/min/max ovat
hetkellisten aluekeskiarvojen arvoja, eivät neuronikohtaisia kokemuksia.
Paikallinen GCC-ajo, Zig BC-250 -ajo vielä tekemättä.

## Seuraava ehdotus

Säilytä jatkuvuus, mutta mittaa tehtävien välinen synapsien
kelpoisuusjälkien ja kemiallisten kenttien kasaantuminen. Selitä,
miksi synaptinen oppiminen kasvattaa piikkiaktiivisuutta mutta
heikentää suoritusta. Ensin aisti- ja toimintoreittien sekä paikallisen
plastisuuden diagnostiikka, sitten aidosti oppiva jatkuva verkko.
Ei kasvattamista eikä keinotekoista kyllästymiskäskyä.
