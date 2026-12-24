# Ghost NN Integrated 0.5 – NC04

NC03 on säilytetty sellaisenaan. Lisätty NC03:n 11.12.2026 GPU-loki. NC04 käyttää samaa GPU-kerneliä, siementä, painoja, 2 miljoonaa neuronia, 400 miljoonaa synapsia, 2 000 aluetta, 20 ainetta ja WG256. Histamiini on edelleen laajennusvaraus. Plastisuus OFF. Ei Ghost L1 -asennusta.

## Ajo BC-250:llä

`chmod +x run_nc04.sh`
`./run_nc04.sh 600 2.45 screen`

Ajoja: off, neutral, mix-local (kaikki 20 ainetta paikallisesti ilman diffuusiota), diff (sama pulssi diffuusion kanssa), auto (sisäinen GLU/GABA-tuotanto), auto-diff (sisäinen tuotanto ja diffuusio). `probe` ajaa neutral-probe, auto-probe, auto-diff-probe (samat ulkoiset hermostoärsykkeet); `all` ajaa kaikki yhdeksän. Yksittäiset tapaukset myös tuettu. Kierrosten oltava jaollisia 300:lla. Lokit `logs/NC04-*/summary.txt` ja erilliset ajolokit. Ensin lyhyt 600 kierroksen koe; pitkä testi vasta tulosten perusteella.

## Uusi palautesäätely

GPU suorittaa muuttumattoman NC03-aktivaatio- ja reseptorikernelin. CPU lukee GPU:n neuronitilat joka kymmenennellä kierroksella, laskee kunkin 1000 neuronin alueen keskimääräisen |aktiivisuuden| ja päivittää kemiallisen kentän. Simulaatioaskel 0,1 s; kemian päivitys 1 simulaatiosekunnin välein. Ei seinäkelloajan synkronointia. EMA-kerroin 0,15, kokeellinen aktiivisuustavoite 0,012. Pienempi EMA lisää GLU:n tuotantoa, suurempi EMA GABA:n tuotantoa. Vapautus per päivitys = 0,08 * abs(rajattu suhteellinen virhe) * (1 - pitoisuus). Pitoisuuksien hajoaminen palauttaa perustasolle NC03:n puolittumisajoilla. Reseptorien yhteinen gain-muutos edelleen ±0,005. Ei erillistä päällekkäistä gain-säädintä. Kaikki 20 ainetta osallistuvat gain-summaan ja voivat diffundoitua, mutta vain GLU ja GABA tuotetaan endogeenisesti tässä kokeessa. Ei aineiden varsinaista keskinäistä kemiallista vuorovaikutusta, palkkiota, tunneprofiileja tai oppimista. Keinotekoinen homeostaasi on kokeellinen eikä sen vakautta ole osoitettu.

Diffuusio on synteettinen 2000 alueen lineaarinen ketju, ei anatominen tai synapsigraafista johdettu rakenne. Paino 0,08 per naapuri ja päivitys, heijastavat päädyt. Päivitys kaksoispuskuroitu, diffuusio ennen hajoamista ja tuotantoa. Mix-local ja diff -pulssit vapautetaan vain alueeseen 0, +0,25 kaikille 20 aineelle kierroksella cycles/3. Ei diffuusiota pulssin täsmällisellä vapautushetkellä, vaan seuraavasta päivityksestä.

## Mittaus ja hyväksyntä

CPU-itsetesti: 20 aineen diffuusio ja hajoamiskorjattu massan säilyminen pienessä ketjussa, neutraalius, palaute molempiin suuntiin, pitoisuusrajat, aluekeskiarvo. GPU:n 128 neuronin otantareferenssi alussa sekä kemian aktiivisissa päivityksissä 100 kierroksen välein (tai paikallispulssissa). Validaattori tarkastaa raporttien lukumäärän, pitoisuudet, paikallisen/diffundoituvan pulssin, sisäisen tuotannon, päivitysmäärän ja neutraalin vertailuhashin. Historiallinen NC03-hash on informatiivinen. Raportoi aktiivisuuden, saturaation, tuotetut määrät, alueiden pitoisuudet, levinneisyyden, GPU-nopeuden ja verrattavan tavoitepoikkeaman. Laskentatulos PASS ei merkitse dynamiikan tai homeostaasin hyväksymistä. Pitkän ajan vakaus, eri siemenet, todellinen alueverkko, reseptorien oppiminen ja plastisuus ovat jatkotöitä. STOP ja käyttöoikeudet eivät kuulu kemialliseen säätöön.

## Rakennustarkistukset
CPU-itsetesti läpäisty. OpenCL-kernelin Clang-syntaksi, Bash-syntaksi ja Python-validaattorin käännös läpäisty. Koko OpenCL-ohjelman C++-käännöstä ei voitu tehdä täällä, koska CL/cl.h puuttuu. GPU-ajo tehdään BC-250:llä. Gain, tavoite ja muut uudet kertoimet ovat kokeellisia valintoja.
