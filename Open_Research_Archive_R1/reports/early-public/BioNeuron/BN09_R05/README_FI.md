# Ghost Micro Lab – BN09-R05

R04:n BC-250-mittauksessa FP32 FTZ/DAZ oli ensimmäinen
tiivistetty malli, joka päihitti FP64 R02:n ajassa:
1169.09 ns/tick -> 1089.87 ns/tick. Koko tila 7616 -> 3856 tavua.
R05:n vertailukohta on juuri sama R04 FP32 FTZ/DAZ -ydin, ei FP64.
Säilytetään R04:n numeerinen käyttäytyminen bitintarkasti.

Tämä on erillinen kokeilu eikä muuta Ghostin/Ghost network tiedostoja tai
oppimismuistia. Tarvitaan x86-64 SSE sekä Zig cc tai GCC.

## Käynnistys

Pura paketti ~/Ghost_Micro_Lab/BioNeuron-kansioon ja aja:

    cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R05
    bash run.sh

Oletuksena 1 000 000 tickin pitkä testi, 100 satunnaistetun verkon
testisarja ja 3 x 1 000 000 tickin vertailu per versio.
Nopea savutesti: BN_SHORT=1 BN_TICKS=100000 bash run.sh.
CPU 2, jos taskset sallii; BN_CPU=... vaihtaa.

## Versiot

- ref: alkuperäinen R04:n FP32-ydin, FTZ/DAZ päällä.
- opt: R05-skalaarinen. Plastisuuden 0.012-kertoimen tulo lasketaan
  kerran kohdeneuronia kohti, ei jokaiselle synapsille. Kun kelvollisen
  synapsin uusi eligibility on nolla eikä paino ole nolla, painon
  päivitys ei muuta tulosta ja jätetään tekemättä. Nollapainoille
  alkuperäinen päivitys säilyttää myös etumerkilliset nollat.
  Kentän diffuusio ja hajoaminen toteutetaan samassa silmukassa
  alkuperäisessä laskujärjestyksessä, vanhan tilan perusteella.
- simd: edelliset optimoinnit + 20 reseptorin päivitys neljän
  FP32-luvun SSE-vektoreina. Jokaisen reseptorin oma tila ja
  yksittäiset pyöristykset pysyvät samoina. Ei FMA:ta eikä fast-mathia.

Kaikki käyttävät samaa 248 tavun solua, 12 tavun synapsia, 240 tavun
kemiallista kenttää, 3856 tavun verkon tilaa. 10 solua, 90 suunnattua
synapsipaikkaa, 8 haaraa, 6 porttitilaa, 20 kemiallista kanavaa, 3 aluetta.
Ei karsittuja synapseja tai kemiallisia toimintoja. Synapsien slotit
saavat olla eri järjestyksessä. Optimoinnit olettavat kelvollisen
rajatun BN09-tilan.

## Tarkistus

12 alkuperäistä toimintatestiä per versio.

Koko 3856 tavun tilan memcmp jokaisen päivityksen jälkeen,
molemmille ehdokkaille erikseen R04:n vertailua vasten:

- 3000 tickiä alkuperäisellä ärsykkeellä
- 1 000 000 tickiä kiertävällä ärsykkeellä
- 100 000 tickiä opetus pois päältä
- 10 000 tickiä ilman ärsykettä
- 100 satunnaistettua alkutilaa x 1000 tickiä, vaihtuvat syötteet,
  synapsijärjestys sekoitettu ja oppiminen kytketty päälle/pois.

Yhteensä 1 213 000 tickin täsmävertailu per ehdokas. Jos yksikin
tavu poikkeaa, testi epäonnistuu ja benchmark-paketti pysähtyy.
Myös benchmarkien tilatiivisteiden on täsmättävä kaikissa ajoissa.
Tämä tarkoittaa täsmätestattua yhtäpitävyyttä R04:ään, ei biologista
validointia eikä todistusta kaikista mahdollisista lähtötiloista.

FTZ/DAZ on edelleen sama R04:n numeerinen approksimaatio. R05
ei laajenna sitä. Asetus koskee tämän prosessin säiettä, ei käyttöjärjestelmää.
Muistimäärä on mallin tilarakenne, ei prosessin kokonaismuisti.
Aikaa, käskyjä ja CPU-syklejä voi mitata; energiasäästö tarvitsee
erillisen energiamittauksen. 10 neuronin suorituskyky ei sellaisenaan
ennusta miljoonan neuronin verkon nopeutta.

## Perf BC-250:llä

    for mode in ref opt simd; do
      perf stat -r 3 -e task-clock,cycles,instructions,branches,branch-misses \
        taskset -c 2 ./build/bn09_$mode --bench 1000000 \
        2>&1 | tee logs/R05_perf_$mode.txt
    done

Paikallinen GCC 14.2.0 -testaus mukana reference_results-kansiossa.
BC-250:n oma Zig-mittaus ratkaisee, mikä versio kannattaa ottaa jatkoon.
