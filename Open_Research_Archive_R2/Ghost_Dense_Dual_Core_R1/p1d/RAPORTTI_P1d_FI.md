# GHOST DENSE DUAL CORE R1 – P1d: SoA ja lähderivikohtainen häviötön reittitallennus
**Viiden layoutin 100-neuronin bittitarkka vertailu läpäisty. Ei suuren verkon resurssi- tai tuotantohyväksyntää.** Rayn vaatimuksen mukaisesti FP32 w/e, kaikki dendriitit, kanavat, neurokemia, reseptorit, vapautuminen, diffuusio/vaimennus, plastisuus, homeostaasi, kynnykset, vakiot ja järjestys säilyvät. Ei FP16.
 
## Uudet muodot
SoA21: erilliset kohdistetut FP32 paino- ja kelpoisuusarrayt sekä tiheä 21-bittinen reittivirta (17 kohde,3 haara,1 E/I), lähde implisiittinen alkuperäisen lähderivin mukaan. SoArow: tarkka per-source alue, 16B SoARow = 64-bit bit offset, 32-bit min target, width, flag ja kaksi nollattua varatavua. Kullekin slotille tallennetaan target-base (bitwidth=max-min), 3-bit haara, sekä E/I-bitti JOS rivillä sekalaiset E/I:t. Vakio-E/I merkitty 0/1 headeriin vain kaikkien kyseisen rivin oikeiden lippujen tarkistamisen jälkeen, muussa tapauksessa flag=2 ja E/I-jokaiselle. Ei reitin hävittämistä eikä oletusta valmiiksi ohjelmoidusta graafista. Rivit/slotit säilyvät alkuperäisessä järjestyksessä; per-source range ei oleta kohteiden olevan peräkkäisiä. 3 nollapad-tavua kummassakin reittivirrassa turvalliseen 4-byte little-endian bit-lukuun, sisällytetty kustannukseen. Alkuperäisten FP32-lanejen merkkibitit myös säilyvät. Muuttumaton topology tässä tutkimuksessa. Ei seed-regenerointia eikä valmista vastausrataa.

Käännetty viisi erillistä layoutia ja käytetty alkuperäistä EN-R1:n identtistä laskentajärjestystä suorassa slot-välityksessä ja oppimisessa. Laskentayhtälöt eivät muuttuneet (katso scale_kernel.c.patch); vain luku ja kirjoitus. Data-only codec fixture: 100/9 toy graph metadata, ei yhtään hermoverkon simulaatiotikkiä; signed zero, FP32 subnormaalibitit, mixed/uniform EI ja target gap läpäisevät, pad/reserved invalid hylätään. Varsinaiset 100/9900 tilakopiot olivat EN-R1:n kaksi aktiivista (s0/s1-native-l0-all) ja kaksi hiljaista (s0/s1-locked-l0-all) 100000 tikin tilaa. Samat P1c-protokollan juuret ja seed:t, lukittu/oppiva, 20 kanavaa ja EN kaikki mekanismit; 100 neuronia, 800 dendriittihaaraa, 30 aluetta, 9900 slottia.

## Tulokset ja palautus
- 64 tehtävää, 10284 task-tikkiä + 4096 neutraalia tikkiä/layout, jokainen viidestä layoutista exact fysiologia, synapsit, scratch, täysi ENState ja looginen checkpoint sekä task/STOP. 275 toimintoa/layout identtiset. Aktiivinen viime256 s0:3584/3584 lukittu/oppiva, s1:2800/2796, kaksi hiljaista0/0. Täsmälleen sama kaikissa layouteissa.
- 40 päätepisteen canonical v4 + EN sidecar tallennus/palautus, ja 32 physical slot sidecar (8 each packed12,packed11,SoA21,SoArow), erillinen 8×64 tikin jatko/layout (512/layout), exact myös palautetulle vs alkuperäiselle kopioille. Vanha canonical v4 ei ole uusi streaming tai portable large checkpoint.
- derive.py riippumaton raw decode (ei laskentaa): 79 200 slottia / kukin 4 häviötöntä pakattua muotoa, kaikki exact FP32 bitit/reittikohde/haara/EI, offset/base/width/flag ja varabitit/pad. Kaikki 40 canonical bin/en bytewise identtiset kunkin kokeen sisällä. 800 row headeria: width7 kaikissa nykyisissä N100 riveissä; flag 640 E/160 I, ei mixed juuri näissä historiallisissa graafeissa. Mixed fallback testattu edellisessä data-only fixture.
- 120×512 timed ticks (61440 yhteensä). Jokaisen mittausikkunan jälkeen täysi pariteetti. Prosessin aggregate peak RSS5956 KiB, ei eri layoutien erillinen RSS eikä kääntäjä-RSS. Ei suurta allokointia.

## Todelliset synapsitaulukon byte-kustannukset ja nopeus
| Layout | N100/S9900 B | B/slot | Lisäreitti/header |
|---|---:|---:|---|
| wide16 |158400|16|sis. metadata ja padding|
| packed12 |118800|12|sis. reitti|
| packed11 |108900|11|sis. reitti|
| SoA21 |105191|10,62535|25991 route incl3 pad|
| SoArow |93178|9,41192|12378 route incl3 pad +1600 header|

SoArow säästö vs11B (108900−93178)/108900≈14,44%, vs12B≈21,57%, vs16B≈41,18%. SoA21 vs11≈3,41%, vs12≈11,46%. Luvut ovat oikeasti varattujen synapsiarrayjen payload; allokaattori/OS/dendr/EN muut tilat erikseen. SoArow:n N100-etu hyödyntää kohdealueen width7 eikä pysy sellaisenaan N100000. 

| Median µs/tikki | wide16 | packed12 | packed11 | SoA21 | SoArow |
|---|---:|---:|---:|---:|---:|
| aktiivinen locked |55,281|54,629|55,594|55,843|56,161|
| aktiivinen learning |109,561|109,319|118,046|122,205|133,578|
| hiljainen locked |48,371|48,107|48,063|47,988|48,039|
| hiljainen learning |98,210|98,068|108,145|102,556|111,739|

SoArow CPU-laskentakustannus ~22 % hitaampi native oppivassa vs packed12; SoA21 ~12 % hitaampi aktiivisessa oppivassa, ~5 % hiljaisessa. Aktiivinen lukittu ero pienempi. Mitattu pienessä cache- ja EN-värittyneessä ympäristössä, ei 100k ennuste; suurempi muisti-liikenne voi muuttaa järjestystä. perf.csv:n spikes tilanne viimeisellä tikillä, ei summa.

## 500m-mallin RAM-laskelma, ei suoritettu
- SoA21: 4,000 GB FP32 w/e +1,312500003 GB route =5,312500003 GB raw. P0 muut min.≈0,121 GB (R30000) ->~5,434 GB.
- SoArow, oletettu täysi 17-bit range: uniform E/I riveillä 20b/slot, 1,25 GB route +1,6 MB header +4 GB =5,251600003 GB raw; jos mixed riveillä 21b worst, 5,314100003 GB raw. Jos joidenkin rivien target span pienempi, kompressio voi parantua mutta sitä ei oleteta. P0 muu runtime +0,121 GB =>~5,373/5,435 GB. Kokonainen 100000-verkko ei ole allokoitu. E/I yhden bitin säästö ei ole ulkoisen oppimissäännön muutos.
- Täysin häviötön 8B w/e-only olisi teoreettisesti mahdollista vain todennetusti muuttumattomalle, täsmällisesti seed/version/source+slot generoitavalle topologialle ja säilytetylle route SHA:lle. Ei sovellu mihin tahansa olemassa olevaan opittuun kuvaajaan. Ei toteutettu/vertailtu tässä kokeessa. Käyttäjä ei ole hyväksynyt korvaavaa topologiaa. 
- Nykyinen 2,8–3,0 GiB saatavilla, swap ~3,8 GiB käytössä; yksikin full-size SoA minimi edelleen yli. P0 resurssiportti FAIL. Ei VRAM/RAM kaksoislaskentaa, ei suurta allokointia, ei vaihtotiedosto-/muut järjestelmämuutoksia.

## Seuraava vaihe
P2_DRAFT_NOT_EXECUTED sisältää luonnoksen source-specific siementopologiageneraattorista, 90/10 route/row validaattorista, yhtenäisen vaihetikken wrapperista ja streaming checkout -schemaohjeesta. Luonnoksia EI käännetty eikä ajettu. P2:ssa ensimmäinen mahdollinen N100/F10(9+1) vertailu vaatii erillisen EN-dimension/IO-tarkastuksen ja resurssivarmennuksen; ei karsita aiempia opittuja F99-tiloja. Nykyisen FP32 laskennan ja EN kaikkien 20 mekanismin säilyminen on sitova vaatimus. Ei P2:ta, ei verkon kasvatusta eikä tuotantohyväksyntää. 
