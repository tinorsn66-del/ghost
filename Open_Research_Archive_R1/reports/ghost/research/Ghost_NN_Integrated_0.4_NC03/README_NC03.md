# Ghost NN Integrated 0.4 – NC03

NC02:n päälle rakennettu 20 aineen kokeellinen gain-seulonta. Kaikki vanhat tiedostot säilytetty. Histamiini pysyy laajennusvarauksena. Ei Ghost L1 -asennusta.

## Ajo
`chmod +x run_nc03.sh`
`./run_nc03.sh 300 2.45 screen`

Screen: off, neutral ja 12 uutta ainetta erikseen (14 ajoa). `all`: off, neutral, kaikki 20 erikseen sekä samanaikainen pulssi (23 ajoa). `local`: off, neutral, ACh/GLY/ADO ja mix paikallisina pulsseina (6 ajoa). Yksittäinen esimerkki `./run_nc03.sh 300 2.45 ach-local`.

Pulssi +0,25 pitoisuusyksikköä vapaan ajon kolmanneksessa, dt=0,1 simulaatiosekuntia. Gainin kokonaismuutos rajattu ±0,005. Vanhat kahdeksan kanavaa säilyttävät järjestyksensä, kertoimensa, perustasonsa ja reseptorinsa; uudet lisätään summan loppuun. Uudet parametrit ovat suunnittelijan valitsemia kokeellisia arvoja, eivät biologisia tai kalibroituja. Plastisuus OFF, ei diffuusiota, homeostaasia tai endogeenista tuotantoa tässä kokeessa. Mix on additiivinen testi, ei keskinäinen kemiallinen vuorovaikutus.

| Kanava | Perustaso | Puoliintumisaika (sim s) | Gain-kerroin |
|---|---:|---:|---:|
| ACh | 0.2 | 10 | +0.008 |
| GLY | 0.3 | 5 | -0.012 |
| ADO | 0.15 | 180 | -0.008 |
| AEA | 0.15 | 60 | -0.006 |
| ENK | 0.15 | 90 | -0.005 |
| AVP | 0.15 | 1200 | +0.004 |
| PRL | 0.1 | 300 | -0.006 |
| SP | 0.1 | 30 | +0.008 |
| DYN | 0.1 | 120 | -0.008 |
| EPI | 0.1 | 5 | +0.012 |
| ORX | 0.2 | 120 | +0.008 |
| MEL | 0.1 | 900 | -0.008 |

## Hyväksyntä
CPU-itsetesti: kaikkien aineiden puoliintumisaika, neutraalius, suunta, paikallisuus ja molemmat gain-rajat. GPU: 128 neuronin otantareferenssi alussa ja pulssin kohdalla, off/neutral hash-vertailu sekä historiallinen NC02 hash-vertailu informatiivisena. Pulssin gain-arvot lasketaan CPU:lla samoista pitoisuuksista/reseptoreista; eivät ole GPU:lta mitattuja. 300 kierrosta ei todista hitaiden aineiden täydellistä palautumista. GPU-puskurien odotusarvo 2403,41 MiB, suorituskyky mitataan. Lokit logs/NC03-*/summary.txt.

Rakennusympäristössä CPU-itsetesti, OpenCL-kernelin Clang-syntaksi ja Bash-syntaksi läpäisty. C++-OpenCL-ohjelman kokonaiskäännöstä ei voitu tehdä (CL/cl.h puuttuu). BC-250:n GPU-ajo on vielä tekemättä.
