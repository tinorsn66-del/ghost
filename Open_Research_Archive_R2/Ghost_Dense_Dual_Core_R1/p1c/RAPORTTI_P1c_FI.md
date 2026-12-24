# GHOST DENSE DUAL CORE R1 – P1c, 11B häviötön laskentaydin
**Pienen 100 neuronin layout-pariteetti läpäisty; ei tuotanto- tai 100k-hyväksyntää.** Rayn tarkennuksen mukaisesti FP32 w/e ja nykyisten fysiologisten/EN/oppimissääntöjen laskenta säilytetty. Ei FP16, ei topology-muutosta, ei P2-toteutusta. 

## Toteutus
Erillisissä lähdekopioissa P11Synapse on fyysinen 11-tavuinen taulukko, 4B FP32 paino,4B FP32 kelpoisuus,3B reitti (17-bit kohde,3-bit haara,1-bit E/I,3 varabittiä nolla). Vain layout-lukijat/kirjoittajat, allokointi/validointi ja tallennusvertailun dispatch muuttuivat; soluyhtälöt, 20 kemiallista kanavaa, 15 EN-lisämekanismia, reseptorit, dendriitit, homeostaasi, refraktaarit ja .035/.985 oppiminen ennallaan. FP32-laneille byte-copy, ei kohdistamatonta osoitincastia; reittikoodaus little-endian, bit-exact BC-250:llä. Native kernelin alkuperäisessä järjestyksessä kernele lukee yhden 11B paikan yhdeksi paikalliseksi PSynapse-arvoksi ja kirjoittaa aritmetiikan jälkeen vain 8B w/e-lanet turvallisella memcpy:llä, reittikenttää ei kirjoiteta oppimisessa. Ei wide-työskentelykopiota synapsitaulukolle. Vertailu käyttää legacy checkpoint-koodausta varten tilapäistä 100 neuronin loogista wide-näkymää, ei tuotannon toteutus. 

Lähdediffit kernel.patch, common.patch, layout.patch. P1c käyttää samoja R1-korjauskandidaatin EN_R1/engine/src -lähtölähteitä kuin P1. Alkuperäisestä EN-paketista, P0:n alkuperäislähteistä ja kaikista P1c:n neljästä tilasta + sidecarista + historiallisesta lokista SHA256 ennen/jälkeen. Ei kirjoitusta niihin.

## Kokeet
4 alkuperäistä tilakopiota EN_R1:n results/s0,s1-native-l0-all (aktiiviset) sekä s0,s1-locked-l0-all (hiljaiset). Kaikki 20 kanavaa ja EN kaikki mekanismit; aktiivisten lähtötilojen historiallisessa viime256 kirjauksessa 3584 ja 2778 impulssia. Kahdeksan jatkuvaa koetta: kullekin lukittu ja natiivi oppiva; 512 neutraalia tikkiä, 8 ennalta määriteltyä tehtävää, tehtäväsiemenet590701/591410. Ei nollausta tehtävien välillä. Käyttäytymisen STOP mukana, järjestelmän mittakaava-STOP ei ole testattu.
- 64 tehtävää, 10284 task-tikkiä/layout, 4096 neutraalia tikkiä/layout (14380 kokonaisvertailutikkia/layout).
- Jokaisella tikillä looginen koko fysiologinen ja synaptinen tila, scratch-taulukot (drive,input,plastic,prev,delta,base,release,mask), ENState bytewise, täydellinen legacy checkpoint-koodaus ja tehtäväohjaimen tila exact wide16/packed12/packed11. 275 toimintoa/layout, joka ikinen toimintojono identtinen, kaikki tehtävien tulokset ja STOP identtisiä. Ei muutoksia hyväksymisrajoihin.
- Aktiiviset juuret: viime256 tikin impulssit root0 lukittu/oppiva 3584/3584, root1 2800/2796. Hiljaiset juuret 0/0. Täsmälleen samat kaikissa kolmessa layoutissa. Aktiivisuus ei syntynyt mittausmenetelmästä.
- 24 päätepistettä .bin + .en, lisäksi 8×12B ja 8×11B senhetkistä aitoa fyysistä slot-dataa (.slots) tallella. Tarkistettu täydellisen loogisen tilan palautus ja samasta tallenteesta fyysisen slot-datan palautus validoinnilla/tiivisteellä; 8×64 tikin jatko/layout alkuperäisestä ja palautetusta testitilasta identtinen. Erillinen derive.py lukee kaikki 24 loogista checkpointtia bytewise, tarkistaa EN sidecarit ja vertaa 79200 jokaista 12B paikkaa ja 79200 jokaista 11B paikkaa wide v4 -esitykseen (FP32 bitit ja route/haara/EI, varabitit); kaikki exact. Tämä ei ole uusi suuri streaming checkpoint-vNext.
- Fanaut ja N pysyivät 99/100. Ei uutta topologiaa. P0:n esittämät 100k RAM/swap-rajat edelleen hylättyjä.

## Suorituskyky
N100/9900, fyysinen slot-taulukko wide158400 B / packed12 118800 B / packed11 108900 B. 11B säästää 8,33 % vs 12B, 31,25 % vs 16B. 72×512 ajastettua tikkiä, yhteensä 36864, rotaatiojärjestys 3 toistoa; jokaisen timed ajon jälkeen exact lopputilat. Monotonic wall clock kernelin ympäri; ei parity-hasheja mittausikkunassa. Suorituskyky ei ole 500m/100k ennuste. Prosessin max RSS 5224 KiB: kaikkien kolmen 100-neuronin layoutin ja testikehyksen yhteinen huippu, ei layout-kohtainen RAM-mittaus. Kääntäjän RSS ei osa tätä lukua. Tulos perf.csv:n spikes-sarake on viimeisen tikin impulssimäärä, ei koko 512-tikin summa.

| Ryhmä | 16B µs/tikki | 12B µs/tikki | 11B µs/tikki |
|---|---:|---:|---:|
| Aktiivinen, lukittu |54,809|54,832|57,288|
| Aktiivinen, oppiva |109,240|109,582|120,432|
| Hiljainen, lukittu |48,118|48,144|47,931|
| Hiljainen, oppiva |98,118|98,289|108,232|

11B oppiva on ≈10 % hitaampi kuin 12B nykyisessä pienessä CPU-vertailussa. Tämän koon mittaus painottuu cacheen ja EN-mekanismien kustannukseen; 500m:n muistibandwidth-vaikutus täysin auki. Valinta 11B vs12B isossa verkossa riippuu RAM:n riittävyydestä ja mitatusta suorituskyvystä, ei pelkästä tavumäärästä. 500m-slotin raakadata 5,5 GB vs6 GB vs8 GB, P0 runtime minimi R30000 n.5,621/6,121/8,121 GB, vielä työskentelykopiot ja varmuusmarginaalit. Vapaana oleva RAM n.2,8–2,9 GiB testin alussa; swap noin3,8 GiB käytössä. Ei suuria allokointeja.

## Johtopäätös 
Rayn vaatimus FP32:n säilymisestä on perusteltu P1:n FP16-opetushäviön vuoksi. Havaittu 11B on teknisesti toimiva häviötön tallennus ja integroitu minikernel; sitä ei siirretä tuotantoon eikä skaalausportteja ohiteta. P2 suunnitelma NEXT_P2_DESIGN_ONLY_FI.md käsittelee 90/10 kahden puoliskon topologiaa, F10/F20/F40 pienvertailuja ja erillisiä fixed-N/fanout-grid-kontrolleja, mutta mitään niistä ei ajettu. 
