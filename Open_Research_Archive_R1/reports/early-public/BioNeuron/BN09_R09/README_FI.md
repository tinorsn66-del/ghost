# Ghost Micro Lab – BN09-R09 / Fanout ja 12 tavun synapsi

R08:n BC-250-mittauksessa Event-versio oli 10 000 neuronin ja
90 000 paikan alkuperäiskuormassa 116.444 ns/neuronitick vs
ref 142.600 ns/neuronitick (1.225x suorituskyky). Dense-kuormassa
ref oli 143.541 ja Event 145.724 ns/neuronitick.
Kaikki tilat täsmäsivät.

R09 kasvattaa synapsipaikkojen määrän samalle tasolle kuin Ghostin
aiemmin ilmoitettu keskimääräinen n. 200 synapsia/neuron.
Se ei ole vielä vanhan Ghostin koodin rinnakkaisvertailu:
Ghostin tilarakenteet ja benchmark tarvitaan siihen erikseen.
Tämä paketti ei lue eikä muuta Ghostin käytössä olevaa verkkoa.

## Ajo

Pura ~/Ghost_Micro_Lab/BioNeuron-kansioon ja aja:

    cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R09
    bash run.sh

Oletus: 1000 ja 10000 neuronia, 9/25/50/100/200 synapsipaikkaa
per neuroni, 5 ja 20 transmitterityypin kuormat, wide/packed,
3 toistoa per yhdistelmä. Kaikki testit tarkistetaan ensin.
Benchmark kuluttaa 1 miljoona neuronitickiä per toisto (1000
tickiä N=1000 ja 100 tickiä N=10000). Koko ajo voi kestää
muutaman minuutin. BN_SHORT=1 bash run.sh lyhentää benchmarkin
200 000 neuronitickiin ja yhteen toistoon (täsmätestit säilyvät).
BN_NEURON_TICKS=... muuttaa budjettia, BN_CPU affiniteettia.

Yksittäinen ajo valmiiksi käännetyllä ohjelmalla:

    ./build/scale_wide --neurons 10000 --fanout 200 --bench 1000
    ./build/scale_packed --neurons 10000 --fanout 200 --bench 1000

Lisävalinta --dense (20 tyyppiä) tai --no-learning.
Testattujen varianttien yhteenveto logs/R09-.../summary.tsv.

## Uusi synapsirakenne

Wide (16 B) säilyttää R08:n fyysisen rakenteen:
kaksi FP32-lukua, uint32 target, uint8 branch, uint8 inhibitory,
2 tavua kohdistustäytettä.

Packed (12 B):
- 4 tavua synapsipaino FP32 (muuttumaton tarkkuus).
- 4 tavua eligibility FP32 (muuttumaton tarkkuus).
- 4 tavua reitti: bitit 0–27 kohde, 28–30 dendriitin haara, 31 etumerkkisääntö.
  Lähdeindeksi on edelleen implisiittinen f paikan lähderivistä.

Tämä ei ole painojen kvantisointi. Ainoastaan metatiedot yhdistetään.
Testiohjelman rajaus 100000 soluun on selvästi alle reitin kentän kapasiteetin.
Sekä wide että packed käyttävät samaa Guard + tapahtumavälitystä.
Molempiin toteutettu lähderivikohtainen plastisuussilmukka
välttää ajonaikaisen per-synapsi lähdeindeksin jakolaskun; se ei
muuta laskujärjestystä tai pudota yhtäkään synapsipäivitystä.
Vertailun ref-kerneli käyttää samaa lähderivikohtaista silmukkaa,
mutta R04:n tiheää kemiaa ja wide-tallennusta.

## Topologia

Kun fanout=9, kaikki reitit, alkutila ja fysiikka vastaavat R08:aa.
Lisäpaikat valitaan tasaisin välein rengasindekseistä, alkuperäiset
9 offsettia säilyttäen; duplikaatit ohitetaan ja puuttuvat paikat
täytetään vapailta offseteilta. Kaikki kohteet lajitellaan
lähteen mukaan kasvavaan kohdejärjestykseen.
Sama rengasreitti ja sama R08:n deterministinen painon
alustussääntö (2.7 rengas, 1.05 osa muista, 0 muut).
Nollapainoisetkin paikat ovat opittavissa.

Kytkentämäärän kasvattaminen muuttaa mallin dynamiikkaa;
eri fanout-arvojen tilatiivisteiden ei kuulu olla samoja.
Nämä ovat synteettisiä topologioita, eivät Ghostin oikea topologia.

## Muisti

Pysyvä taulukkodata per neuroni:
248 B solu + 4 B pretrace + keskimäärin 24 B kenttä + fanout*synapsin koko.
Scratch edelleen 142.2 B/neuroni, descriptor erikseen. Ei RSS.

| Fanout | Wide / 10000 neuronia | Packed / 10000 neuronia |
|---:|---:|---:|
| 9 | 4.20 MB | 3.84 MB |
| 25 | 6.76 MB | 5.76 MB |
| 50 | 10.76 MB | 8.76 MB |
| 100 | 18.76 MB | 14.76 MB |
| 200 | 34.76 MB | 26.76 MB |

3 miljoonaa neuronia x 200 paikkaa: laskennallisesti 10.428 GB -> 8.028 GB
pysyvä taulukkodata, lisäksi noin 0.4266 GB scratch, descriptor, koodi,
allokaattori ja käyttöjärjestelmä. Ei ole ajettu tällä koolla.
Tätä ei pidä yrittää ajaa käyttäjän BC-250:llä ennen muistitarkistusta.

## Täsmätestit

- Reittikentän rajat.
- 10 neuronia / 9 synapsia, 10 000 tickiä molemmilla kuormilla.
- Kaikki 5 fanoutia: 1000 neuronilla 200 tickiä, 10000
  neuronilla 30 tickiä kummallakin kuormalla.
- Jokainen tick: ref/wide/packed solut, pretrace, kenttä,
  tick, learning sekä kaikkien synapsien loogiset kentät ja
  FP32-painon ja eligibilityn raakabitit täsmäävät. Oppimisen
  kytkentä muuttuu testin aikana. Eri fyysisiä rakenteita
  ei verrata pelkällä memcmp:llä.
- Legacy R08: 10 000 neuronia, 9 paikkaa, 500 tickiä ja
  molemmat kuormat, sama kanoninen tiiviste kuin R08:n
  käyttäjän mittauksessa b9e3c3aeefed75c2 / fbbfe1ff7310a66a.
- Benchmarkin kaikki wide/packed/toistot tuottavat samat kanoniset
  digestit kunkin topologian ja kuorman sisällä.

FP32 FTZ/DAZ, -O2, ei fast-mathia eikä FMA-kontraktiota. GCC:n
paikallinen testaus ei ennusta Zig/BC-250:n nopeutta.
Testit eivät osoita pitkän aikavälin vakautta suurella fanoutilla,
tehtäväoppimista tai biologista toiminnallisuutta. Aika ei
mittaa jouleja, eikä uusi verkko ole verrattavissa Ghostin oikeaan
suorituskykyyn ilman samanarvoista Ghost-mittausta.

## Lisämittaus

    for mode in wide packed; do
      perf stat -r 3 -e task-clock,cycles,instructions,branches,branch-misses \
        taskset -c 2 ./build/scale_$mode --neurons 10000 --fanout 200 --bench 1000 \
        2>&1 | tee logs/R09_perf_$mode.txt
    done

