# Ghost Micro Lab – BN09-R04

Tämä on erillinen 10 neuronin kokeilu. Ghostin olemassa olevia tiedostoja, muistia,
synapseja tai checkpointteja ei käsitellä. C99, Zig cc tai GCC, ei Python-,
ML- tai ulkoisia mallikirjastoja. R04:n FTZ/DAZ-koe edellyttää x86-64/SSE:tä.
Koko ajo voi kestää joitakin minuutteja.

## Ajo Bazzitessa

Pura paketti kansioon ~/Ghost_Micro_Lab/BioNeuron, siirry BN09_R04-kansioon
ghost-micro-dev-kontissa ja aja:

    bash run.sh

Oletuksena miljoonan tickin käyttäytymisvertailu ja 3 x 1 000 000 tickin
nopeustesti jokaiselle versiolle. Tulokset uuteen logs/R04-...-kansioon.
CPU 2, jos taskset sallii sen. BN_CPU vaihtaa ytimen.
Nopea savutesti: BN_SHORT=1 BN_TICKS=100000 bash run.sh.

## Koeasetelma

| Versio | Neuroni | Synapsi | Kemiallinen kenttä | Koko tila |
|---|---:|---:|---:|---:|
| FP64 R02 (alkuperäinen vertailutaso) | 488 B | 24 B | 480 B | 7616 B |
| FP32 native | 248 B | 12 B | 240 B | 3856 B |
| FP32 + Q16 reseptorit ja varastot | 168 B | 12 B | 240 B | 3056 B |
| FP32 + Q24 reseptorit ja varastot | 208 B | 12 B | 240 B | 3456 B |
| FP32 FTZ/DAZ | 248 B | 12 B | 240 B | 3856 B |

Koot ovat tämän alustan sizeof-arvoja, eivät prosessin kokonaismuistia.
R03 käytti edelleen FP64-laskentaa; R04:n ehdokkaissa solun, synapsin,
kentän ja esijäljen tallennus sekä ydinyhtälöt käyttävät float-tyyppiä.
Ytimet käännetään myös -Wdouble-promotion -Werror -tarkistuksella.
Q16 ja Q24 tallentavat reseptorit välille 0.5–1.5 ja varastot välille
0–1 (Q24 käsin pakattuna kolmeen tavuun, ilman kohdistamattomia lukuja).
Q24:n dekoodaus ja tallennus ovat edelleen FP32-laskentaa, eivät kokonaan
kiintopisteisiä hermoverkkoja. Yhtälöiden järjestys, 20 kemiallista kanavaa,
6 vaikutusreittiä, 8 haaraa, 6 porttitilaa, 3 aluetta ja 90 synapsipaikkaa
ovat R02:n mallin mukaiset; ei muutoksia mallin opetustavoitteisiin.

FTZ/DAZ on erillinen x86-64-koe: MXCSR:n bitit 15 ja 6 nollaavat
subnormaalit tulokset/syötteet. FP32:n normaaliluvun minimi on noin
1.17549e-38. Asetusta ei muuteta järjestelmän laajuisesti. Vertailuohjelmassa
tila palautetaan jokaisen FTZ-ytimen päivityksen jälkeen; nopeusajossa
asetus on päällä kyseisen prosessin ajan. Tämä on numeerinen approksimaatio,
ei bitintarkka optimointi. Normaalit pienet reseptorimuutokset eivät ole
subnormaaleja.

## Testit

12 toimintatestiä per versio. FP64:n diffuusion massasäilytyksen toleranssi
on 1e-12; FP32-versioilla 1e-6 pyöristysvirheiden vuoksi.
Samat R03-käyttäytymisrajat: jännitteen MAE <= 1 mV, kemian max-virhe
<= 0.05, reseptorin otostettu max-virhe <= 0.035, lopullisen synapsipainon
max-virhe <= 0.15, impulssimäärä per neuroni max(2, 5 %) ja täsmälleen
samalla tickillä/neuronilla osuvien impulssien F1 >= 0.90.
Uusi tiukempi reseptoritesti: altistuksen ja kontrollin ero > 0.01 ja
kontrollin hidas sopeutuminen vähintään 0.002. Raja päätetty ennen R04:n
ajoa R03:ssa havaitun Q16-kontrollin jumiutumisen perusteella.
Vertaillaan myös oppiminen pois päältä ja ärsykkeetön tila.
Koko tilan tiivisteen tulee olla toistuva saman variantin sisällä;
eri tarkkuuksien tiivisteiden ei kuulu olla samoja.

Mikään näistä testeistä ei vielä todista biologista tarkkuutta,
yleiskäyttöistä oppimista, tietoisuutta tai energiansäästöä.
Laskennan aika ei yksinään mittaa jouleja, eikä 10 solun nopeutta voi
sellaisenaan ekstrapoloida miljoonan solun verkkoon.

## Lisämittaus BC-250:llä

    for mode in ref fp32 q16 q24 ftz; do
      perf stat -r 3 -e task-clock,cycles,instructions,branches,branch-misses \
        taskset -c 2 ./build/bn09_$mode --bench 1000000 \
        2>&1 | tee logs/R04_perf_$mode.txt
    done

Paikallinen GCC-tarkistus ja mahdollinen nopeusmittaus ovat kansiossa
reference_results. Käyttäjän Zig/BC-250-mittaukset ratkaisevat jatkovalinnan.
