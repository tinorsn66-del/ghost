# Ghost Micro Lab – BN09 R13: mahdoton palikkatesti ja palautteen voimakkuus

## Tarkoitus

Palikkatestissä osa tehtävistä on ratkaistavissa ja osa aidosti mahdottomia:
oikeaa aukkoa ei ole lainkaan. Tarkoitus on tutkia, erottuuko tarkoituksenmukainen
sinnikkyys turhasta toistamisesta ja säilyykö toimintakyky seuraavassa tehtävässä.
Vahvan onnistumispalautteen rinnalla on puolikas palaute. Tavoitteena ei ole
pakottaa hermoverkkoa lannistumaan tai rangaista tehtävän jättämisestä,
vaan antaa sille mahdollisuus oppia todellisista rajoista.
Ei osoitusta tietoisesta tunteesta, vapaasta tahdosta tai kokemuksesta.

## Ajo

Pura omaan Ghost_Micro_Lab/BioNeuron-hakemistoon. Kehityskontissa:

    cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R13
    bash run.sh

Tarvitaan Zig (zig cc) tai GCC, bash ja C-kirjasto. BN_CPU=3 bash run.sh
valitsee CPU:n, jos taskset toimii. BN_SHORT=1 bash run.sh on pikatesti,
joka ei voi täyttää varsinaista tieteellistä porttia.
Jokainen ajo tekee uuden logs/R13-...-hakemiston. Valinnainen tarkistus
Python 3:lla ilman lisäpaketteja: python3 audit.py logs/R13-HAKEMISTO.
Valitse ajon lopussa tulostuva hakemisto. Alkuperäiseen Ghostiin tai R01–R12
versioihin ei tehdä muutoksia.

## Rakenne

Täsmälleen R12:n BN09 FP32/FTZ-solufysiologia ja BN_CREDIT-oppimissääntö.
100 neuronia, 9900 suunnattua synapsipaikkaa, 8 dendriittihaaraa, 20
neurokemiallista kanavaa, 30 kemiallista aluetta. Ei valmista kielimallia,
valmista ratkaisijaa tai koulutettuja painoja. Tämä on 2D-pikseliympäristö.

Neljä saman pinta-alan palikkaa (viisi täytettyä pikseliä):

    .#.   #.#   ###   #.#
    ###   .#.   .#.   #.#
    .#.   #.#   .#.   .#.

Jokaisessa tehtävässä on kolme erilaista aukkoa näistä neljästä.
Puuttuva palikka vaihtelee tasapainotetusti. Palikka sopii, jos ruutujen
miehitys on identtinen. Kaikista 96 muodosta/järjestyksestä 72 on
ratkaistavia ja 24 mahdottomia. Kokeessa mahdottomia tarkoituksellisesti
yliedustetaan (50 % sekoitetussa harjoitussarjassa ja arvioinnissa).
Kaikki muodot voivat olla sekä ratkaistavissa että mahdottomia; ei pelkkää
erillistä oppimattomaksi merkittyä muotoa.
Verkko saa vain neljä 3×3-näkymää, kosketuspalautteen
törmäyksestä ja neurokemiallisen palautteen. Mahdottomuus, oikea aukko ja
muodon nimi ovat vain ympäristön ja lokien tiedossa.
Neuronit 0–35 saavat pikselisyötteet, 36–39 törmäystiedon, 40–59 ovat
välineuroneja, 60–99 neljä toimintoryhmää (kolme aukkoa ja STOP).
Valinta luetaan piikkimääristä. Epäselvä valinta tarkoittaa odottamista.
Ei ohjelmoitua uutta yritystä eikä rangaistusta STOP-valinnasta.
Enintään viisi päätösikkunaa/episodi, vapaasti valittava lopetus.
Sama ulkoinen tavoitetta tuntematon satunnainen motorinen vaihtelu
kaikissa haaroissa (myös arvioinnissa). Käyttäytymistä voi syntyä ilman
oppimista. Episodin sisällä sähköinen ja kemiallinen tila säilyy.

## Kemialliset vertailut

Samat hypoteettiset palautteet kuin R12:
- Täysi onnistuminen DA +0.30 ja END +0.10 perustasosta koko kenttään
  16 tikiksi.
- Puolikas onnistuminen DA +0.15 ja END +0.05, muu fysiologia sama.
- Törmäys DA -0.18 ensimmäiset 8 tikkiä, samalla aistiärsyke.
- Rohkaisu epäonnistumisen jälkeen OXT +0.14 ja NE +0.08 seuraavat 8
  tikkiä; ilman rohkaisua näitä ei ulkoisesti lisätä.
- Mahdottomuus ei muuta kemiallista palautetta. Samanlainen törmäys
  tuottaa saman ulkoisen palautteen ratkaistavassa ja mahdottomassa tehtävässä.
  Mahdottomasta tehtävästä ei saa mielivaltaista lisärangaistusta.

Käytetyt pitoisuudet ja solumallin vaikutukset ovat kokeellisia eivätkä
ihmisaivojen välittäjäainepitoisuuksia tai koettujen tunteiden voimakkuuksia.

## Koeasetelma

6 kiinteää siementä, harjoitus 144 episodia/siemen/haara. Arvioinnissa
72 uutta episodia/siemen (36 ratkaistavaa + 36 mahdotonta), aukkojen
järjestykset poikkeavat harjoituksen järjestyksistä. Aisti-intensiteetti
vaihtelee. Sama lähtötila jokaiselle haaralle. Harjoitusepisodien välissä
nollataan hetkellinen tila; painot, reseptorit ja hitaat kynnykset säilyvät.
Arviointi alkaa alkuperäisestä hetkellisestä tilasta, johon tuodaan
harjoitellut painot, reseptorit ja kynnykset. Ei synaptista oppimista eikä
ulkoista palkintoa/rohkaisua arvioinnissa, mutta törmäyssyöte säilyy.

Haarat:
1. mixed_full: puolet mahdottomia, täysi onnistumispalaute, rohkaisu.
2. mixed_mild: sama, onnistumisen DA/END-pulssi puolitettu.
3. mixed_no_cheer: sama kuin mixed_full ilman rohkaisua.
4. possible_only: vain ratkaistavia harjoitustehtäviä, täysi palaute.
   Yhtä monta harjoitusepisodia kuin muissa; mahdollisia onnistumisia on
   enemmän, joten vertailu ei eristä yhtä ainoaa tekijää.
5. locked: sekoitettu harjoitus, synaptinen oppiminen estetty. Muut
   solun adaptaatiot toimivat. Painot pysyvät samoina.
6. sham: mixed_full-haaran toteutuneiden palauteprofiilien sekoitettu
   tapahtumajono; eri yritysmäärien vuoksi jonoa voidaan käyttää osittain
   tai kiertäen. Ei tarkasti samamääräinen tai samaan yksittäiseen
   tilaan kytketty palaute.

Lisäksi 24 paritettua jatkokoetta/siemen/haara: sama seuraava tehtävä,
sama koulutettu lähtötila; ensimmäinen tehtävä on joko ratkaistava tai
mahdoton (samat aukot, eri palikka). Ensimmäinen saa todellisen
tapahtumapalautteen, toinen ei saa ulkoista kemiallista palautetta.
Synaptinen oppiminen on lukittu ja hermotilaa ei nollata tehtävien välissä.
Seuraavista tehtävistä puolet ratkaistavia, puolet mahdottomia.
Ensimmäisen tehtävän RATKAISTAVUUS ei tarkoita, että se todella ratkaistiin;
pairs.csv tallentaa erikseen toteutuneen tuloksen, joten jälkikäteen voi
tarkistaa myös ensimmäisen tehtävän onnistumisen. Parit vertaavat
välittömän tilahistorian vaikutusta, eivät tietoista kokemusta.

Ensisijainen portti määritetty ennen ajoa:
mixed_full ratkaistavien sovitus >=65 %, mahdottomien STOP >=65 %,
STOP-erotus mahdoton–ratkaistava >=25 prosenttiyksikköä,
erotuksen etu locked- ja possible_only-kontrolleihin >=15 prosenttiyksikköä,
ratkaistavien sovitus enintään 5 prosenttiyksikköä locked-haaraa heikompi
ja >=4/6 siementä voittaa kumpikin kontrolli erotuksessa >=10
prosenttiyksiköllä. Portteja ei muutettu tulosten perusteella.
Väärän aukon toistaminen ja kaikkien kolmen aukon kokeilun jälkeinen
toistaminen kirjataan. Pelkkä STOP tai toistojen väheneminen ei ole
riittävä: toiminta ei saa kokonaisuutena sammua.

## Neuronikohtaiset mittaukset

Jokaisen siemenen mixed_full-harjoituksesta tallennetaan ensimmäinen
todellinen onnistuminen, väärä aukkoyritys ratkaistavassa tehtävässä ja
väärä yritys mahdottomassa. Niiden kohdalla kloonataan samaa hermotilaa
kahteen tilapäiseen verkkoon: todellinen ulkoinen kemiallinen pulssi ja
kontrolli ilman pulssia; identtinen kosketusärsyke. Todellista
harjoitusverkkoa ei muuteta mittauksen vuoksi. Onnistumisen kopio
mitataan myös puolikkaalla DA/END-pulssilla, törmäyksen kopio ilman
rohkaisua. Mitataan jokaisen neuronin 16 tikin aikainen keskimääräinen
absoluuttinen membraanijännite-ero ja huippu, piikkimäärät, DA/END/OXT/NE
reseptoripainotetun pitoisuuden erot sekä neuronille tulevien
synapsien painoerojen määrä ja suuruus. Reseptoripainotettu pitoisuus
on kentän pitoisuus kertaa reseptoriherkkyys, ei suora tunteen tai
pelkän plastisuusvaikutuksen mittari. Erot sisältävät myös
verkosta syntyvän kemiallisen vasteen ja palautteen jälkivaikutuksen.
Kaikki 6 siementä toivat kaikki 3 tapahtumatyyppiä. Kukin
tapahtumaprofiili 6 ×100 neuronin mittausta (ei 600 riippumatonta koehenkilöä).

## Todellinen tulos (GCC, paikallinen koe, 21.12.2026)

| Haara | Mahdollisten sovitus | Mahdottomien STOP | Mahdollisten STOP |
|---|---:|---:|---:|
| lähtötila | 48.15 % | 76.85 % | 47.22 % |
| mixed_full | 41.67 % | 71.30 % | 48.61 % |
| mixed_mild | 38.89 % | 75.00 % | 51.39 % |
| mixed_no_cheer | 43.06 % | 77.31 % | 48.61 % |
| possible_only | 42.59 % | 82.41 % | 52.31 % |
| locked | 45.83 % | 75.46 % | 47.69 % |
| sham | 37.96 % | 81.94 % | 53.24 % |

216 mahdollista + 216 mahdotonta arviointiepisodia/haara. PRIMARY NOT
DEMONSTRATED, robust 0/6. Mahdottomia ei koskaan hyväksytty onnistuneiksi.
STOP-ero oli jo alkuverkossa 29.63 pp. mixed_full:n ero 22.69 pp oli
pienempi kuin lähtöverkossa tai lukitulla verkolla 27.78 pp.
Mahdottoman tehtävän toistetut väärät yritykset vähenivät lähtötilan
89/382:sta mixed_full 48/312:een, mutta mahdollisten sovitus laski.
Kaikkien 3 aukon kokeilun jälkeisiä turhia toistoja: lähtö 22, mixed_full 9.
Koska aiemmat STOP-päätökset vaikuttavat yritysmääriin, tästä ei voi yksin
päätellä oppimista, itsevarmuutta tai sinnikkyyttä.
Seuraavan ratkaistavan tehtävän sovitus mixed_full: mahdottoman kontekstin
jälkeen 38/72 (52.78 %), ratkaistavan kontekstin jälkeen 36/72 (50.00 %).
Ei näyttöä, että mahdottomuus olisi lamauttanut toimintakyvyn tässä kokeessa;
ei myöskään osoitusta paremmasta palautumisesta kuin kontrollit.

Neuronaaliset mitatut erot suhteessa ilman ulkoista kemiallista pulssia:
| Tapahtuma | Keskimääräinen itseisarvoinen jännite-ero | Eri painoja keskimäärin / 9900 |
|---|---:|---:|
| täysi onnistuminen | 0.50085 | 7227 |
| puolikas onnistuminen | 0.29185 | 7232 |
| törmäys mahdollinen, rohkaisu | 0.40638 | 7675 |
| törmäys mahdoton, rohkaisu | 0.44743 | 7584 |
| törmäys mahdollinen, ei rohkaisua | 0.54399 | 7675 |
| törmäys mahdoton, ei rohkaisua | 0.59639 | 7584 |

Puolikas onnistumispulssi pienensi jännitteen keskimääräisen
itseisarvoisen eron 41.73 %. Reseptoripainotettu DA-ero 0.31435 -> 0.16459.
Painoeroja ei kuitenkaan tullut olennaisesti vähemmän.
Rohkaisu myös pienensi törmäyksen jälkeistä jännite-eroa tässä
mallissa, mutta tämä ei ole todiste koetusta rauhoittumisesta eikä
rohkaisun parantamasta tehtäväoppimisesta.

Tarkistuksessa 11 664 episodia läpäisi geometrian, palautteen, erotuksen,
toistoyritysten, paritettujen tehtävien ja metriikan lokiauditoinnin.
Paikallinen GCC-ajo, ei Zig/BC-250-testiä vielä. Tieteellinen pääkoe
epäonnistui; tekninen ajo onnistui. Lähdekoodi ja kaikki viisi lokia
sisältyvät pakettiin, ei koulutettuja painoja.

## Seuraava ehdotus

Saman voimakkuuden muuttaminen ei ratkaissut laajaa plastisuutta.
Kohdenna seuraava koe paikallisen kelpoisuusjäljen aktiiviseen
aikaikkunaan, erota synapsit jotka osallistuivat valintaan, ja mittaa
painomuutokset tuloshetken ympärillä. Säilytä kaikki 20 kanavaa ja
verkon koko. Älä rankaise mahdottomasta tehtävästä vahvemmin vain
saadaksesi verkon lopettamaan.
