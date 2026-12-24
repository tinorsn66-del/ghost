# Ghost Micro Lab – BN09-R08 / Skaalaus

BC-250:n R07-mittauksessa guard oli alkuperäisellä kuormalla nopein
912.95 ns/tick (R04 ref 1095.85), medium-kuormalla 982.53
(ref 1097.43), mutta dense-kuormalla R04 ref 1107.17 voitti
guardin 1158.60 ns/tick. R08 siirtyy mikrokokeesta oikeasti
kytkettyyn muuttuvasuuruiseen verkkoon.

Erillinen laboratorio, ei muutoksia Ghostiin/Ghost network tai
sen opittuun tilaan. C99, Zig cc/GCC, x86-64 SSE. Sama FTZ/DAZ,
sama FP32-laskujärjestys; ei fast-mathia eikä FMA-kontraktiota.

## Ajo BC-250:llä

Pura paketti ~/Ghost_Micro_Lab/BioNeuron-kansioon ja aja:

    cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R08
    bash run.sh

Oletus: 10, 100, 1000, 10000 neuronia; kaksi kuormaa; kolme
versiota ja kolme toistoa; 5 000 000 neuronitickiä per toisto.
Esim. koolla 10000 tehdään 500 verkon tickiä. Aikaan sisältyy
ulkoisen ärsykkeen valmistelu, verkon päivitys ja impulssien laskenta,
ei alkutilan luontia, tarkistuksia eikä tiedostojen kirjoittamista.
Lopputila validoidaan ajoajan ulkopuolella.

Nopeampi koe: BN_SHORT=1 bash run.sh (500000 neuronitickiä).
BN_NEURON_TICKS=10000000 bash run.sh (pidempi).
BN_CPU muuttaa CPU-affiniteettia (oletus 2 jos taskset sallii).
Kaikki tulokset logs/R08-.../summary.tsv ja tarkat ajolokit.

Yksittäinen ajo valmiiksi käännetyllä ohjelmalla:

    ./build/scale_event --neurons 10000 --bench 1000
    ./build/scale_ref --neurons 10000 --bench 1000 --dense

Ohjelma sallii lisäksi kokeellisesti koot 100..100000 (10:n
monikerrat), mutta tämän paketin normaali testi ei validoi
yli 10000 neuronin kokoja.

## Topologia

Sama FP32 BNCell (248 B): 8 dendriittihaaraa, 6 porttitilaa,
20 reseptoria, 20 transmitterivarastoa, palautuminen, homeostaasi,
synapsien paino ja eligibility sekä kemialliset vaikutusreitit.
3 kemiallista aluetta kymmentä neuronia kohti (R=N*3/10).

Jokaisella neuronilla on 9 suunnattua synapsipaikkaa, mukana
initialisesti nollapainoisia, joita oppiminen voi muuttaa.
N=10 tapauksessa kaikki muut neuronit ovat kohteita, kuten ennen.
N>=100 tapauksessa lähteestä i kohteet (i+offset)%N, jossa
offsetit ovat 1,2,3,4,5,N/10,N/5,N/3,N/2 (kokonaislukujako).
Rengas 1-offsetin alkuperäisillä ei-nollapainoilla yhdistää
kaikki neuronit. Lisäksi pitkän kantaman synapsit yhdistävät
eri 10 solun ryhmiä. Kemiallinen diffuusio kulkee alueiden
välillä viivana naapurialueisiin, alkuperäisen mallin tavoin.
Kaikki synapsipaikat on järjestetty lähteen mukaan, jokaisen
lähteen yhdeksän paikkaa kohdeindeksin kasvavassa järjestyksessä.

Tämä on tarkoituksellinen uusi synteettinen topologia suuremmille
verkoille, ei nykyisen Ghostin topologia eikä biologinen aivokartta.
10 neuronia voidaan tarkistaa vanhaa vastaan, suurempien
verkkojen vertailu tehdään saman uuden topologian eri laskentatavoilla.

## Koko ja muisti

| Neuronit | Synapsipaikat | Alueet | Tila (taulukoiden hyötydata) |
|---:|---:|---:|---:|
| 10 | 90 | 3 | 4200 B |
| 100 | 900 | 30 | 42000 B |
| 1000 | 9000 | 300 | 420000 B |
| 10000 | 90000 | 3000 | 4200000 B |

Synapsirakenne 16 B (vanha 12 B): uint32-kohdeindeksi, kaksi
FP32-tilaa, haara ja etumerkki. Lähdeindeksi on implisiittinen
lähteen yhdeksän paikan rivistä. Tilan 420 B/neuron:
248 B solu + 9*16 B synapsit + 4 B pretrace + keskimäärin
24 B kemiallinen kenttä. Väliaikaiset taulukot ja ärsykesyöte
142.2 B/neuron (esim. 1 422 000 B kymmenellä tuhannella neuronilla).
Verkon osoittimet, tick, learning ja muut metatiedot raportoidaan
erikseen (120 B tällä alustalla). Ei sisällä allokaattorin,
ohjelmakoodin, kirjastojen, pinon tai OS:n RSS-kuluja.
Ohjelma ei allokoi muistia tickin sisällä.

## Laskentatavat

- ref: R04:n sähköinen ja kemiallinen laskenta + kaikkien
  synapsipaikkojen läpikäynti kun ainakin yksi lähde on aktiivinen.
- guard: R06/R07 Guard, kemian täsmälleen nollaerot ohitetaan.
- event: Guard + vain aiemmin aktivoituneiden lähteiden 9 synapsin
  rivit käydään läpi signaalinvälityksessä, alkuperäisessä järjestyksessä.
  Plastisuus, eligibility ja muut tilat päivitetään yhä joka tick.

Kuormat:
- original: 5 transmitterityyppiä alkuperäisen solutyyppijakauman mukaan.
- dense: 20 transmitterityyppiä, kaksi kullekin solulle,
  kaikki 20 lähtöpitoisuutta 0.05 perustasoa ylempänä.
  Synapsien etumerkit ennallaan. Testikuorma, ei biologinen väite.

Kiertävä ärsyke jokaista 10 neuronin ryhmää kohti, ryhmät 17 tickin
vaihesiirroin. Tämä säilyttää ärsykkeiden osuuden likimäärin verkon
kasvaessa; suuremman verkon käyttäytyminen ei silti ole identtinen
pienemmän kanssa.

## Todennus

- N=10: vertaa joka tick vanhan R04:n kaikki solut, kenttä,
  pretrace, tick, learning ja synapsien loogiset kentät uuteen
  skaalautuvaan versioon; 100000 tickiä kummallakin kuormalla.
  Raakabittitiiviste voi erota vanhasta muuttuneen tilarakenteen vuoksi.
- N=100,1000,10000: samasta alkutilasta ref/guard/event,
  vastaavasti 5000,1000,200 tickiä kummallakin kuormalla.
  Jokaisella tickillä kaikki pysyvät taulukot ja tick/learning
  tarkistetaan byte-identtisiksi. Oppiminen on vuoroin päällä/pois.
- Varmista ristiryhmäinen kausaalinen vaikutus: solun 9 aikaisempi
  impulssi muuttaa suoraan solun 10 dendriittiä. Ilman impulssia
  sama dendriitti ei muutu vastaavasti.
- Benchmarkin jokaisen toiston tilatiivisteen on täsmättävä
  kaikkien kolmen version ja toistojen kesken (koko/kuorma erikseen).
- Lopputilan rajat ja topologia tarkistetaan. Tulokset sisältävät
  impulssit, muuttuneet reseptorit ja synapsipainot, ryhmien
  väliset ei-nollapainot sekä suorituskyvyn per neuronitick.

Tämä on numeerinen ja suorituskykytesti. Se ei vielä osoita
tehtäväoppimista, biologista tarkkuutta, itseymmärrystä tai
pitkäaikaista vakautta suuremmalla verkolla. Energiansäästö
vaatii energiamittauksen. Sama kaavamainen 9 synapsipaikkaa/neuroni
ei vastaa Ghostin aiempaa noin 200 kytkentää/neuroni.

## Perf, esimerkki

    for mode in ref guard event; do
      perf stat -r 3 -e task-clock,cycles,instructions,branches,branch-misses \
        taskset -c 2 ./build/scale_$mode --neurons 10000 --bench 1000 \
        2>&1 | tee logs/R08_perf_$mode.txt
    done

