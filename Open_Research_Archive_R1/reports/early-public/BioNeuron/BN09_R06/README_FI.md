# Ghost Micro Lab – BN09-R06

BC-250:n R05-ajo osoitti, että R04 FP32 FTZ/DAZ (1091.43 ns/tick)
oli nopeampi kuin R05:n skalaari (1141.76) ja SSE (1149.00).
Molemmat R05-ehdokkaat olivat bitintarkkoja, mutta eivät nopeuttaneet
käyttäjän tietokoneella. R06 palaa R04:n muuttumattomaan ytimeen.

Kokeilu ei muuta Ghostin/Ghost network tiedostoja tai oppimismuistia.
Tarvitaan x86-64 SSE sekä Zig cc tai GCC. Tuned-koe käyttää
-march=znver2 -lippua, tarkoitettu BC-250:n Zen 2 -luokan kohteelle.

## Ajo

Pura paketti ~/Ghost_Micro_Lab/BioNeuron-kansioon ja aja:

    cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R06
    bash run.sh

Oletuksena miljoonan tickin benchmark alkuperäisellä kuormalla ja
250 000 tickin benchmark kaikkien 20 transmitterityypin kuormalla,
3 toistoa per versio. BN_SHORT=1 BN_TICKS=100000 bash run.sh
antaa nopean savutestin. BN_DENSE_TICKS muuttaa jälkimmäistä
pituutta normaalissa ajossa. BN_CPU vaihtaa CPU-affiniteetin.

## Neljä versiota

- ref: R04 FP32 FTZ, -O2.
- guard: R04:n kemialliset vaikutusreitit ovat samat, mutta
  alueelle muodostetaan 20 bitin maski, jossa bitti on 1 vain,
  jos pitoisuus ei ole täsmälleen kanavan perustasolla.
  Kiinteät bitintarkistukset estävät nollapoikkeaman kertolaskut
  solun sähköisessä modulaatiossa sekä oppimisen ja vapautuksen
  modulaatiossa.
- mask: sama maski, mutta käydään läpi vain asetetut reittikohtaiset bitit
  ctz/switch-rakenteella, kasvavassa kanavajärjestyksessä.
- tuned: alkuperäinen R04:n lähdekoodi, mutta -O3 -march=znver2.
  Ei fast-mathia, ei FMA-kontraktiota.

Maski ei tarkoita reseptorien sulkemista, synapsien poistamista tai
kynnyksen käyttöä. Yksikin liukulukuyksikön poikkeama (ULP) on mukana.
Kaikkia 200 reseptoria päivitetään edelleen jokaisella tickillä. Kaikki
20 kanavaa, 6 vaikutusreittiä, 8 haaraa, 6 porttitilaa, 3 aluetta,
90 synapsipaikkaa ja FP32 FTZ/DAZ säilyvät. Maskit ovat laskennan
aikaisia välituloksia, eivät pysyvää tilaa. Pysyvä tila edelleen
3856 tavua, solun sizeof 248 tavua, synapsi 12 tavua.

Kelvollisessa BN09-tilassa delta==0 tarkoittaa aidosti nollavaikutusta;
reseptorit ja kemialliset pitoisuudet ovat mallin rajoissa. Summien
järjestystä ei muuteta. Kaikki nollapoikkeaman ohitukset tarkistetaan
bitintarkasti vertailuytimeen.

## Toinen työkuorma

Alkuperäinen benchmark käyttää viittä transmitterityyppiä (GLU, GABA,
DA, ACh, NE). Dense-testissä kaikki 20 aloittavat 0.05 perustason
yläpuolelta ja kullakin solulla on kaksi omaa transmitterityyppiä,
jotka kattavat kaikki 20. Tämä on testikuorma, ei ehdotus muuttaa
neuronien biologista tyyppiä. Synapsit ja niiden etumerkit säilyvät.
Yksittäisen kanavan poikkeama voi palautua perustasolle myös dense-ajossa.

## Tarkastus

12 toimintatestiä jokaiselle versiolle. Kaikki 3856 tavua verrataan
jokaisen tickin jälkeen R04:n tilaan:

- 3000 alkuperäinen demo
- 1 000 000 kiertävä ärsyke ja oppiminen
- 100 000 oppiminen pois
- 10 000 lepo
- 100 000 dense-testi
- 100 satunnaista lähtötilaa x 1000 tickiä; pitoisuuksina satunnaiset
  arvot, perustaso, sekä täsmälleen yksi ULP perustason ylä- tai
  alapuolella. Sekoitettu synapsijärjestys, vaihteleva oppiminen.

Yhteensä 1 313 000 tickiä per ehdokas. Jos yhtäkään tilatavua ei voida
täsmäyttää, ajo epäonnistuu ennen benchmarkia. Benchmarkin tiivisteet
tarkistetaan erikseen kummallekin kuormalle. Näin erotetaan laskentanopeus
käyttäytymisen muutoksista.

Tämä ei ole todistus biologisesta tarkkuudesta tai yleisestä
oppimiskyvystä. Muistimäärä on mallin tilarakenne, ei koko prosessi.
Aikamittaus ei ole energiamittaus. Paikallinen tulos GCC:llä ei ennusta
varmasti Zig cc:n tai BC-250:n tulosta.

## Lisämittaus

    for mode in ref guard mask tuned; do
      perf stat -r 3 -e task-clock,cycles,instructions,branches,branch-misses \
        taskset -c 2 ./build/bn09_$mode --bench 1000000 \
        2>&1 | tee logs/R06_perf_$mode.txt
    done

