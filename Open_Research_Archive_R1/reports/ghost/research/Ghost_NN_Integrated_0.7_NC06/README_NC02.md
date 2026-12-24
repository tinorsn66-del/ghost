# Ghost NN Integrated 0.3 – NC02

NC01:n varmennetun GPU-testin päälle rakennettu kokeellinen 8 aineen gain-seulonta. NC01-tiedostot säilytetty sellaisinaan, myös `run_nc.sh`. Uudet tiedostot päättyvät nc02-nimeen. NC01:n laitteistoloki on research_original-kansiossa.

## Ajo BC-250:n RustiCL-kontissa

```
chmod +x run_nc02.sh
./run_nc02.sh 300 2.45 screen
```

Screen: off, neutral ja kuusi uutta ainetta erikseen. `all` lisää GLU/GABA-vertailut ja samanaikaisen 8 aineen pulssin; `local` tekee paikallisuusseulonnan. Yhden aineen voi valita esim. `./run_nc02.sh 300 2.45 ne-local`. Jokaisen ajon lähtöverkko, siemen ja gain ovat samat. Plastisuus OFF. Aistiärsyke vain alkuperäisessä kahdeksan kierroksen referenssijaksossa. Pulssi vapautetaan vapaan ajon kolmanneksessa, 0,25 pitoisuusyksikköä. Yksi simulaatioaskel = 0,1 simulaatiosekuntia, ei seinäkelloa. 300 askelta ei riitä hitaiden aineiden täydellisen palautumisen todentamiseen.

## Kokeelliset gain-kertoimet

GLU +0,020; GABA -0,020; DA +0,008; 5HT -0,006; END -0,006; OXT +0,004; NE +0,012; CORT -0,010. Kokonaismuutos = clamp(sum(kerroin * (pitoisuus-perustaso) * reseptori), -0,005, +0,005). Aiemmat perustasot ja puoliintumisajat ennallaan. Nämä ovat tarkoituksellisesti pieniä, väliaikaisia laskennallisia testikertoimia, eivät biologisia tai mitattuja tunnetiloja. Dopamiinin plastisuus, aineiden keskinäinen säätely, endogeeninen tuotanto, diffuusio, homeostaasin yhteisvaikutus ja reseptorien oppiminen eivät ole tämän testin kohteina. `mix` on samanaikaisen additiivisen vaikutuksen testi, ei keskinäinen kemiallinen vuorovaikutus. Loput 12 ainetta varattu, histamiini säilyy laajennusvarauksena.

## Hyväksyntä

* CPU: neutraali, kahdeksan aineen puoliintumisajat, gain-suunta, rajat ja paikallinen vapautuminen.
* GPU: alkuperäinen otantareferenssi ja pulssin jälkeinen erillinen otantareferenssi (128 neuronia), off/neutral koko tilan hash 100 kierroksen välein. Skripti pysähtyy virheeseen.
* Pulssin kohdalla lokiin pitoisuudet ja laskennallinen efektiivinen gain-muutos (alue 0 vs muut alueet). Ei suoraan GPU:lta luettu gain. Paikallinen koe tarkistaa, ettei muilla alueilla ole suoraa kemiallista gain-muutosta; verkon synaptinen vaste voi levitä.
* Tarkkaile aktiivisuutta, saturaatioita, palautumista ja suorituskykyä. Aktiviteetin suunta ei ole automaattinen hyväksyntäkriteeri. Tuloksia verrataan off/neutral-ajoihin ennen seuraavaa versiota.
* CPU-itsetesti, bash-syntaksi ja OpenCL-kernelin clang-syntaksi tarkistettu. C++-OpenCL-käännöstä ei ajettu tässä ympäristössä (CL/cl.h puuttuu). GPU-toiminta testaamatta. Ei asenneta Ghost L1:een eikä muuteta käyttöoikeuksia.

Lokit: logs/NC02-*/summary.txt sekä yksittäiset ajot. Lähetä summary.txt tulosten arviointiin.
