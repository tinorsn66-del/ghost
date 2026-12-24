# Ghost NN Integrated 0.2 – NC01 (11.12.2026)

**Kehityspaketti, ei tuotantoon asennettava Ghost.** Alkuperäisen 0.1:n tiedostot on säilytetty sisällöltään samoina, eikä ohjelma muuta L1:tä, L3:a, Gweniä, ajureita, käyttöoikeuksia tai STOP-järjestelmää. Siirtopaketin kaikki neljä kaaviota, kaikki 20 ainetta, kuusi mielihyväprofiilia ja kahdeksan yhdistelmää ovat mukana muuttamattomassa `NEUROKEMIA_ALKUPERAINEN.md`-tiedostossa. CSV ja tekstipoiminta ovat tutkimusdataa, eivät automaattisia tunnereaktioita. Histamiini on aiemmasta 12 aineen listasta säilytetty laajennusvaraus (ei aktiivinen 21. kanava).

## Varmistettu lähtötilanne
- Testi 09 WG256: 2,33151 Gsyn/s, 2304,08 MiB, 2 miljoonaa neuronia ja 400 miljoonaa synapsia, FP16-painot, stokastinen pyöristys.
- Testi 14: 1800,83 s, 10449 kierrosta, 29 otantareferenssiä, nollavirheet, 2,32093 Gsyn/s. Keskimääräinen otospainojen itseisarvo pieneni 0,251071 → 0,226159.
- Testi 15: numeerinen PASS, mutta homeostaasi ei toiminut: lopussa 2 miljoonaa saturoitunutta neuronia ja otospainojen itseisarvo 1.
- Testi 16 gain 2,6: 1 969 927 aktiivista, 0,411644 keskimääräinen itseisarvoaktiivisuus, 113777 saturoitunutta. Ei hyödyllisen oppimisen näyttöä.
- Testi 18: 6000 vapaata kierrosta per gain, kiinteät painot. Gain 2,45: 0,0144685 ja 0 saturoitunutta. Gain 2,46: 0,284063 ja 10074 saturoitunutta. Gain 2,48: 0,31781 ja 24764 saturoitunutta. Numeerinen PASS ei todista dynaamista vakautta.
- Todellinen nykyinen toteutus: C++/OpenCL/RustiCL (ei Vulkan). Testi 19–23:n tuloksia ei ole toimitettu. 0.1 sisältää tanh-, homeo-, flow-, E/I- ja reward-gated learning -prototyypit, mutta niiden toimivuus on vahvistamatta. Säilytetty sellaisinaan.

## Mitä 0.2 lisää
- 20 kanavan rekisteri, 2000 aluetta (1000 neuronia/alue täysikokoisessa verkossa), 40 000 FP32-pitoisuutta. 8 aineelle siirtopaketin perustaso ja puoliintumisaika. Muiden 12 parametrit määrittelemättä: nolla ja ei dynamiikkaa, kunnes kalibroidaan. Ei biologisia oletusarvoja.
- 40 miljoonaa FP16-reseptoripaikkaa, joista GLU/GABA:n herkkyydet alustetaan deterministisesti eri neuroneille (0,75–1,25); muut nolla. Alustuksen ei väitetä kuvaavan biologista jakautumaa.
- Pitoisuuksien hajoaminen kohti perustasoa: base + (C-base)*exp(-ln(2)*dt/half_life)+release. Rajaus [0,1]. Testipulssi on 0,25 pitoisuusyksikköä, ei oikea kokemussignaali. Testin dt=0,1 **simulaatiosekuntia**/kierros, riippumaton laitteiston nopeudesta; ajoaika mitataan erikseen. Todellisen reaaliajan kytkentä tehdään vasta myöhemmin.
- Ensimmäinen GPU-vaikutus: pehmeän neuronimallin gainiin lisätään clamp(0,02*((GLU-0,35)*rGLU-(GABA-0,40)*rGABA), -0,005, +0,005). Tämä on kokeellinen rajattu herkkyyssäätö, ei biologinen inhibitiomalli. Neutraalit pitoisuudet antavat täsmälleen nollamuutoksen. Rajat valittiin Testi 18:n erittäin kapean siirtymäalueen takia; eivät takaa vakautta.
- NC-tilassa vain `soft` ja kiinteät painot. Homeostaasia tai E/I-inhibitiota ei lisätä toiseen kertaan. Alkuperäiset 0.1-ajot säilyvät `run.sh`:ssa.
- Alueet ovat peräkkäisiä indeksiryhmiä, eivät opittuja toiminnallisia alueita. Diffuusio, aineiden keskinäiset vaikutukset, endogeeninen tuotanto, mukautuvat reseptorit, kemiallisesti ohjattu plastisuus ja L1-integraatio ovat vasta suunnitelmia. Testipulssi ei kirjoita synapsipainoja eikä anna järjestelmälle ulkoisia toimintaoikeuksia.

## Ajot bc250-rusticl-kontissa
1. `./run.sh 19 600 2.45 free` — alkuperäinen clamp/soft-vertailu; 600 kierrosta on seulonta. Jos tulos on huono, analysoidaan ennen kemiaa.
2. `./run_nc.sh 600 2.45 free screen` — neljä saman siemenen ajoa: off, neutral, glutamaattipulssi, GABA-pulssi. Off ja neutral vertaavat koko tilan hashia 100 kierroksen välein; ero pysäyttää sarjan ennen pulssitestejä. Pulssin kohdalla myös 128 neuronin CPU-otantavertailu (toleranssi 1e-4).
3. Vasta edellisten analyysin jälkeen `./run_nc.sh 600 2.45 free local` (alue 0 vs muut) tai `./run_nc.sh 600 2.45 probe screen` (aistiärsykkeet); probe ei ole oppimistesti. Pidempää testiä tarvitaan ennen vakausväitettä.

Lokit `logs/`. Raportit: aktiivisuus, saturaatio, RMS-muutos, syöteryhmä, alue 0, pitoisuudet alueella 0 ja viimeisessä alueessa, otospainojen muutos, nopeus, puskurit. Alueiden korrelaatiot, jakaumahistogrammit ja oppimistehtävät lisätään jatkotesteihin. Pitoisuuksia lasketaan CPU:lla ja pulssiajoissa siirretään synkronisesti GPU:lle; suorituskykymittaus sisältää tämän ylimääräisen työn. Ei tuotantonopeusmittari.

## Hyväksyntä
- CPU-itsetesti PASS; GPU:n otantareferenssi ja neutraali vertailu PASS; ei NaN/Inf-arvoja, ei odottamattomia otospainomuutoksia.
- Pitoisuudet palaavat perustasolle mallin aikavakion mukaisesti. Verrataan pulssivasteita off-ajoon, ei oleteta automaattisesti että kokonaisaktiivisuus kasvaa/vähenee.
- Seulonta ei osoita pitkän aikavälin vakautta. Vertaa Testi 18:n tuloksiin ja varmista palautuminen sekä kyky erottaa syötteitä ennen oppimisen käyttöönottoa.
- STOP, resurssirajat ja käyttöoikeudet ovat neurokemian ulkopuolella; testit eivät sisällä L1:n toimintaoikeuksia. Ei automaattista asennusta tai mallin muutoksia.

## Muisti
NC-testissä 0.1:n ilman traceja 2 440 000 000 B + 80 000 000 B reseptorit + 160 000 B pitoisuudet = 2 520 160 000 B (2,347 GiB). Tuleva yhdistelmä oppimisjälkineen: +800 000 000 B = 3 320 160 000 B (3,092 GiB), ennen muita lisäpuskureita. Todellista VRAM-käyttöä tai nopeutta ei ole mitattu. Off-vertailu varaa samat NC-puskurit kuin neutral.

## Jatkosuunnitelma (siirtopaketin NC-01–10)
| Vaihe | Tila |
|---|---|
| NC-01 20 aineen rakenne | CPU-testattu, GPU vahvistamatta |
| NC-02 tuotanto, hajoaminen ja perustasot | 8 parametrisoitua, ulkoinen testipulssi, CPU-testattu; endogeeninen tuotanto puuttuu |
| NC-03 reseptorit | 20 paikkaa, 2 vaikutusta, GPU testaamatta |
| NC-04 alueellisuus | aluejako ja paikallinen pulssi, diffuusio ja todellinen alueverkko puuttuvat |
| NC-05 aineiden vuorovaikutus | suunniteltu |
| NC-06 endogeeninen tuotanto | suunniteltu: L1:n arviointi, ei itseään palkitseva silmukka |
| NC-07 mukautuvat reseptorit | suunniteltu |
| NC-08 plastisuus ja muisti | alkuperäinen 0.1-prototyyppi säilytetty; NC-kytkentä vielä puuttuu |
| NC-09 monimutkaiset tilat | kaaviot ja profiilit mukana tutkimusesimerkkeinä |
| NC-10 vakaus | testattava vasta edellisten jälkeen |

## Tässä ympäristössä tehdyt tarkistukset
CPU-itsetesti g++:lla onnistui. OpenCL-kernelin syntaksi clang CL1.2:lla ja ajoskriptin bash-syntaksi tarkistettu. Täydellistä C++/OpenCL-käännöstä ei ole tehty, koska ympäristöstä puuttuu CL/cl.h-kehitysotsake. Ei BC-250-laitteistotestiä. Ei näyttöä tietoisuudesta tai subjektiivisista tunteista.
