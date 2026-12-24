# Ghost Micro Lab – BN09-R07

BC-250:n R06-mittauksessa guard oli alkuperäisellä kuormalla 916.56
ns/tick, R04 ref 1120.63. Kaikkien 20 transmitterityypin kuormalla
guard puolestaan hidastui 1153.46 vs ref 1129.32 ns/tick.
R07 tutkii, miten hyödynnetään harva kemiallinen aktiivisuus
ilman että runsas aktiivisuus kärsii.

Erillinen kokeilu; ei Ghost/Ghost network-tiedostojen tai opitun tilan
muutoksia. C99, Zig cc tai GCC, x86-64 SSE; adaptive käyttää
POPCNT-käskyä (BC-250:n ilmoitettujen CPU-flagsien mukaan käytössä).

## Ajo

Pura paketti ~/Ghost_Micro_Lab/BioNeuron-kansioon ja aja:

    cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R07
    bash run.sh

Oletuksena miljoonan tickin benchmark alkuperäisellä kuormalla ja
250 000 tickiä kummallakin lisäkuormalla, kolme toistoa.
BN_SHORT=1 BN_TICKS=100000 bash run.sh antaa savutestin.
BN_DENSE_TICKS määrittää lisäkuormien pituuden, BN_CPU affiniteetin.

## Neljä versiota

- ref: alkuperäinen R04 FP32 FTZ/DAZ, -O2.
- guard: R06:n bitintarkistukset ilman uutta rinnakkaisvalmistelua.
- vector: R06 guard, mutta kemiallisen deltan, reseptorin perustermin
  ja aktiivisuusmaskin muodostaminen neljän FP32-luvun SSE-vektoreina.
  _mm_movemask_ps poimii kanavien tarkat nolla/ei-nolla-vertailut.
- adaptive: sama SSE-valmistelu, mutta alue valitsee guard-reitin
  enintään kahdeksalla ei-nollalla deltalla ja alkuperäisen tiheän
  laskentareitin yhdeksällä tai useammalla. Kahdeksan on
  kokeellinen reitinvalintaraja, ei kemian aktiivisuuskynnys.
  -mpopcnt käännöslippu laskentaa varten.

Kaikki kolme modulaatioreittiä (sähköinen tila, plastisuus ja
vapautus) käyttävät samaa aluekohtaista valintaa. Jokainen
nonzero-delta osallistuu laskentaan, vaikka se olisi vain 1 ULP.
Kaikkia 200 reseptoria päivitetään. Mikään kemiallinen
kanava, neuroni tai synapsi ei poistu. Maski ja reitinvalintabitti
elävät vain tickin välituloksissa. Pysyvä tila edelleen 3856 B,
neuroni 248 B, synapsi 12 B. Ei fast-mathia eikä FMA-kontraktiota.

## Kuormat

- original: R04:n alkuperäinen 5 ilmaistun transmitterityypin kuorma
  (GLU, GABA, DA, ACh, NE).
- medium: kymmenen tyyppiä, yksi per solu, lähtöpitoisuudet 0.05
  perustason yläpuolelle näille kymmenelle tyypille.
- dense: 20 tyyppiä, kaksi per solu, kaikkien lähtöpitoisuudet 0.05
  perustason yläpuolelle.

Lisäkuormat ovat synteettisiä kokeita. Ilmaistujen transmitterityyppien
määrä ei tarkoita, että yhtä monta kanavaa olisi jokaisella tickillä
poikkeamassa perustasosta jokaisella alueella.

## Täsmätestit

12 toimintatestiä per versio. Koko 3856 tavun tila verrataan joka
tickillä R04:n tilaan:
3000 demo; 1 000 000 kiertävä ärsyke; 100 000 oppiminen pois;
10 000 lepo; 100 000 dense; 100 000 medium;
100 satunnaista lähtötilaa x 1000 tickiä (pitoisuuksissa myös
perustaso ja yhden ULP:n poikkeamat, sekoitettu synapsijärjestys,
oppiminen vaihtuu kesken simulaation).
Yhteensä 1 413 000 tickiä jokaiselle kolmelle ehdokkaalle.
Benchmarkien tiivisteet täsmäytetään kuormakohtaisesti.

Näyttö koskee näitä testejä ja R04:n FTZ/DAZ-mallia, ei biologista
tarkkuutta tai kaikkien mahdollisten tilojen todistusta. Aika ei
mittaa energiaa eikä pysyvän tilan koko tarkoita prosessin RSS:ää.
GCC:n paikallinen nopeus ei ennusta Zig cc:n tai BC-250:n nopeutta.

## Perf

    for mode in ref guard vector adaptive; do
      perf stat -r 3 -e task-clock,cycles,instructions,branches,branch-misses \
        taskset -c 2 ./build/bn09_$mode --bench 1000000 \
        2>&1 | tee logs/R07_perf_$mode.txt
    done

