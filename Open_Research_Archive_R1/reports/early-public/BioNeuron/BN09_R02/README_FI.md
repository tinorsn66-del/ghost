# Ghost BN09-R02 – Atomic BioCell / FP64 Exact Optimization

21.12.2026

R02 on erillinen tutkimushaara, joka vähentää R01:n laskentatyötä muuttamatta
sen neuronin yhtälöitä, tarkkuutta, aikaskaalaa, kytkentöjä, reseptoreita,
oppimissääntöä tai kemiallista kenttää. Sisältää alkuperäisen, tavutasolla
muuttamattoman R01-laskentaytimen erillistä vertailukäännöstä varten.
Ei lue tai muuta Ghostin/Ghost network tiedostoja, checkpointteja tai oppimistilaa.

## Käynnistys

Pura paketti kansioon ~/Ghost_Micro_Lab/BioNeuron ja käytä ghost-micro-dev-konttia.

```bash
cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R02
bash run.sh
```

Skripti kääntää Zig CC:llä (GCC varalla), ei vaadi sudoa, verkkoa tai uusia
paketteja. Molemmat moottorit käännetään samoilla -O2 ja -ffp-contract=off
-asetuksilla; ei fast-mathia. Se suorittaa toimintatestit, täyden tilan
pariteettitestin ja 3 x 1 000 000 päivitystä kummallakin moottorilla
vuorotellen. Oletusarvoisesti käytetään CPU 2:ta, jos se on saatavilla.
BN_CPU ja BN_TICKS -ympäristömuuttujilla voi muuttaa mittausasetuksia.
Uusi lokihakemisto tulostetaan lopuksi. R01:n erilliseen hakemistoon ei kosketa.

## Muutettu laskenta

1. Neurokemiallinen vaikutusmatriisi on harva. Alkuperäisen 20 x 6
   kertoimen tiheässä summassa 42 kerrointa 120:stä on nolla.
   R02 jättää ne laskematta. Saman vaikutusreitin termien järjestys säilyy.
2. Aktivaatiolaskennassa tarvitaan neljä vaikutusreittiä (EXC, INH, THRESH,
   RECOVERY), oppiminen tarvitsee PLASTIC-reitin ja välittäjäaineen
   vapauttaminen RELEASE-reitin. Vain kunkin vaiheen tarvitsemat reitit
   lasketaan, samalla FP64-tarkkuudella ja vanhassa laskentajärjestyksessä.
   Alkuperäisen 120 termin sijaan aktivaation reiteillä on 45 ei-nollatermiä,
   oppimisella 18 ja vapautumisella 15. Kaikki 20 kemiallista kanavaa säilyvät.
3. Alueellisen pitoisuuden ja perustason erotus sekä reseptorin tavoitearvon
   yhteinen termi lasketaan kerran alueelle (3 aluetta), ei uudelleen jokaiselle
   neuronille (10 neuronia).
4. Välittäjäaineen vapautukseen liittyvät väliaikaiset kemialliset kopiot
   tehdään vain lauenneille neuroneille. Vapautus perustuu edelleen edelliseen
   kemialliseen kenttään, ei aikaisempien neuronien saman kierroksen vapautukseen.
5. Varantojen palautuminen lasketaan ainoastaan neuronin ilmaisemille
   välittäjäaineille. Bittimaskin set-bit-iterointi käyttää GCC/Clangin ctz-builtinia.
6. Täysin nollatilaiselle dendriittihaaralle ei tehdä nollan jakolaskua.
   Kaikki dendriitti- ja ionikanavatilat silti päivittyvät kuten R01:ssä.
7. Kun yksikään lähdeneuroni ei laukennut edellisellä kierroksella, synapsien
   signaalinsiirron skannaus voidaan ohittaa. Oppimisen päivitys ei silti katoa.

R02 ei ohita muuttuvia ionikanavatiloja, reseptoreita, homeostaasia tai
oppimisjälkiä. Lähtötason 488 B / neuroni ja 7616 B / koko verkko ovat ennallaan.
Kemialliset kertoimet ovat samat kokeelliset oletukset kuin R01:ssä.
R01 ei ole validoitu biologinen malli eikä omaehtoisesti aktiivinen hermosto.

## Testit

- Alkuperäiset 12 toimintatestiä.
- 10 000 satunnaista kuuden kemiallisen vaikutusreitin vertailua.
- 100 eri lähtömaailmaa x 1 000 päivitystä = 100 000 täyttä kokonaistilan
  tavutason vertailua. Satunnaistettu kemia, reseptorit, dendriitit, kanavat,
  painot, oppimisjäljet, kytkentöjen tallennusjärjestys, ilmaisumaskit ja
  oppimisen päällä/pois-vaihtelu. Vertailu erikseen käännettyä R01:tä vastaan.
- Kuusi 1 000 000 päivityksen ajoa; kaikki tarkistussummat samat:
  68c3ca248c0ab58b. Tämä on myös research collaborator 21.12.2026 BC-250:n R01-mittauksen summa.
- GCC:n AddressSanitizer ja UndefinedBehaviorSanitizer -pariteettitesti
  läpäisty; LeakSanitizer pois käytöstä testialustan rajoituksen vuoksi.
- Erillisessä 100 000 päivityksen learning-off-ajossa molemmat antoivat
  saman digestin 2e648d0377031492 ja 0 muuttunutta synapsipainoa.

R01:n lähdekoodin SHA-256: f3118fb8d3ae29c8be1c13d9cfeb0636c610534c527fb700b0d3794f3bea6711
(kopio vastaa aikaisemman paketin alkuperäistä ydintä).
Pariteetti osoitettu testatuilla tiloilla ja GCC-käännöksellä; Zig CC
0.16.0 -vertailu tehdään BC-250:llä. Raakatavujen tarkistussumma ei ole
yleinen kääntäjä- tai arkkitehtuuririippumattomuuden todistus.

## Laitteistomittarit molemmille

```bash
for mode in ref opt; do
  perf stat -r 3 \
    -e task-clock,cycles,instructions,branches,branch-misses \
    taskset -c 2 "./build/bn09_$mode" --bench 1000000 \
    2>&1 | tee "logs/R02_perf_${mode}.txt"
done
```

Vertaa saman työn laskenta-aikoja, syklejä ja käskyjä. Todellinen energian
kulutus pitää mitata myöhemmin erikseen (joulea samasta työstä); nopeus tai
käskymäärä ei yksin todista energiatehokkuutta. Toiminnallisesti suppeampaa
Atomic Core 05 -mallia ei voi suoraan verrata R02:n suorituskykyyn.
Muistitiivistys, kiintopistetarkkuus ja natiivi Zig-ydin ovat seuraavia
vaiheita. Tässä vaiheessa tarkoituksena on häviötön työn vähennys.
