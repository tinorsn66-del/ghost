# Micro Ghost – Neural Repair R2
## Plasticity Gain and Feedback Diagnostics
23.12.2026 • paikallinen Bazzite • R1:n hyväksytty OFF/v4 korjauskandidaatti

### Tiivistelmä researcher

**Vika ei ole yksi väärä numero; kyse on kolmen tekijän yhdessä muodostamasta säätöpiiristä.** Nykyinen 0.035 adaptaatiokerroin on näissä kokeissa liian suuri, dopamiinin vahvistusikkuna on pitkä ja kelpoisuusjäljet elävät riittävän kauan kerryttääkseen painomuutosta myös ilman uusia yhteensattuvia impulsseja. Lisäksi olemassa oleva signed painon rajaus aiheuttaa voimakkaan E/I-epäsymmetrian nollapainoisissa synapseissa.

Kolme erillistä muutosta – pienempi vahvistus, lyhyempi DA:n jälkivaikutus ja nopeampi e-jäljen vaimeneminen – estivät erikseen lähes tai kokonaan painojen kyllästymisen. Ulkoisen DA:n poistaminen erillisessä kausaalikokeessa esti myös kyllästymisen. Tämä ei ole vielä autonomisen oppimisen ratkaisuksi hyväksytty sääntö, koska parhaatkin tulokset jäivät alkuperäisestä P4:stä, eikä vaikeiden tehtävien laaja oppiminen ole osoitettu. Erityisen tärkeää: tehokkaasti pienennetty säätö voi estää omaehtoisen spontaanin aktiivisuuden syntymisen tuoreissa oppimistiloissa.

**Merkittävin uusi konkreettinen ilmiö:** yksi hallittu impulssipari, positiivinen dopamiinipulssi ja alkuperäisen oppijan nollapainoiset reitit muodostivat 98 uutta inhiboivaa ei-nollapainoista reittiä, mutta eivät yhtäkään eksitatorista nollareittiä. Negatiivinen pulssi teki päinvastoin. Kerrointa pienentämällä reittien lukumäärän epäsymmetria ei kadonnut. Nyt tiedämme, miksi pelkkä vahvistuksen pienennys ei välttämättä ratkaise oppimisen kohdistamista.

## 1. Adaptaatiokerroin 0.035 – viisi tasoa

Kuusi alkuperäistä siementä, kaksi katkeamatonta harjoituskierrosta, lukittu arviointi 132 ratkaisukelpoista tehtävää (+12 mahdotonta). Uusi arviointi toisesta c1 päätepisteen täydestä kopiosta, task RNG81001+709*k. Ei muutosta hyväksymisrajoihin. Lukittu 46/132 alkuperäisissä ja66/132 uusissa, bittitarkka jokaisella vahvistuksella. Todellinen per-tick kumulatiivinen absoluuttinen painomuutos (L1) sisältää sekä edestakaiset että pysyvät muutokset; ei pelkkä loppupainojen ero.

| Alkuperäisestä | Kerroin | Alkuperäiset /132 | Uudet /132 | Kyllästyneet /59400 | Todellinen L1 |
|---:|---:|---:|---:|---:|---:|
|100 %|0.035|25|40|12774|80143.58|
|50 %|0.0175|21|34|5810|37272.03|
|25 %|0.00875|44|58|0|9059.33|
|12.5 %|0.004375|45|64|0|3753.63|
|6.25 %|0.0021875|45|65|0|1819.92|

Vahvistuksen asteittainen vähentäminen ei tuottanut monotoniaa käytöksessä: puolikas oli aluksi huonompi kuin 100 %. Kyllästyminen hävisi jo 25 %:lla. 6.25 % saavutti lähes lukitun verkon tuloksen, ei osoitetusti uusia kykyjä. 12.5 ja6.25 % pysäyttävät mahdottomat tehtävät 10/12, mutta samalla pysäyttävät myös 67 ja69/132 ratkaistavista. Kaikki P4 epäonnistuivat.

## 2. Kelpoisuusjäljen vaimeneminen

Vain `.985` muuttui; pretrace `.90`, muut kertoimet ja fysiikka samat. 12 672 000 tarkkaa natiivin recurrence-tarkistusta, 1280 native/sham-tikkiä. Viisi erillistä koulutushaaraa, 5760 tehtävää. Standardi 46/66 locked.

| Säilytyskerroin | Isoloitu puoliintumisaika (tikkiä) | Alkuperäinen /132 | Uusi /132 | Kyllästynyt | Todellinen L1 |
|---:|---:|---:|---:|---:|---:|
|.985|45.86|25|40|12774|80144|
|.970|22.76|31|37|8532|54966|
|.940|11.20|45|60|0|13212|
|.900|6.58|46|69|0|6841|
|.9925|92.07|8|9|18569|121408|

.900:n uudet vaikeammat (ei-triviaalit) 9/60 vs lukittu3/60, ja alkuperäinen9/60 vs4/60. Siinä on pieni aidosti mielenkiintoinen suunta, ei vain triviaaleja. Silti vaikeat tasapaino- ja tarkkuuspallotestit jäivät puuttumaan, P4 epäonnistui. Lisäksi .900:lla **0/6** tuoretta FULL-arviointipäätepistettä ylläpiti spontaania aktiivisuutta (native4/6), .940:llä1/6. Pidempi .9925 oli huonoin suoritus. Kaikki jäljet testattiin ja tallentuivat täydellisesti; variantit eivät tule tuotantokorjaukseen.

## 3. Dopamiiniportin todellinen aukiolo ja kokonaisvaikutus

Riippumaton read-only observer: 95 140 täsmälleen yhtä twin-tikkiä, 941 886 000 synapsi×tikki-rekonstruktiota (mittaamaton/mittaava kopio), 864 historiallista tehtäväriviä täsmälleen samat. Natiivi portti `gate=da-.045` jos da>.045, `da+.045` jos da<−.045, muuten 0. E-jälki päivitetään ennen sama-tikin painopäivitystä.

- Oppivissa kursseissa portti auki 88.47 % kaikista alue-tikeistä (sisältää arviointivaiheen, jolloin painot eivät muutu), harjoituksen decision-alue-tikeistä 83.37 %. Pisimmän samanmerkkisen alueellisen jakson kesto 6837 tikkiä. Portti ei siis ole vain onnistumisen jälkeinen lyhyt tapahtuma.
- Todellisesta toteutuneesta kumulatiivisesta painomuutoksesta **84.17 %** tapahtui harjoituksen päätösvaiheessa, ei palautteen aikana: 67455.83 decision, 6603.01 positive feedback, 6084.21 negative feedback, 0.533 neutral. Tämä on ajallinen luokitus, ei kausaalinen kontribuutio.
- Yritetty kokonaismassan muutos 298454.96, toteutunut 80143.58, lopun etäisyys alkupainoista46990.33. Leikkaus vei 73.15 % yritetystä muutosmassasta. 104 121 574 painorajaleikkausta, 33 367 609 ehdotettua muutosta pyöristyi nollaan jo ennen rajoitusta.
- E-painojen signed yritetty +152855.59, toteutunut +41605.40. I-painojen signed yritetty +37423.41 (heikentäisi inhibitiota), toteutunut −4292.48 (nettovahvennus). E/I-rajat muuttavat toteutunutta oppimissuuntaa, eikä tarkoitusta voida päätellä pelkästä signed e:stä.
- 61.15 % toteutuneesta muutosmassasta tapahtui ilman saman päivitystikin esi- tai jälki-impulssia. Tämä ei automaattisesti merkitse ikivanhaa muistijälkeä: viimeisestä epä-nollaisesta e-lisäyksestä yli36 tikkiä vanhojen jälkien osuus vain0.278 %, yli100 tikkiä0.050 %. Yli100 tikkiä viimeisestä ulkoisesta DA-pulssista tapahtui silti33.46 % kokonaismuutoksesta, koska portti ja uudet paikalliset jäljet jatkuvat. Älä sekoita näitä ikämääritelmiä.

Raw ticks, region, burst, sign/phase ja jokaisen 9900 synapsin vaikutussummat aluekohtaisina löytyvät `branches/gate_audit/`. Mittaus ei ohjannut verkkoa.

## 4. Sama kokonaispainomuutosbudjetti vs DA V2

Ensimmäinen yritys: erillisellä kalibrointisiemenjoukolla jatkuvan oppijan gain25 % vastasi V2:n toteutunutta kokonaisbudjettia +1.10 %. Kerroin lukittiin ennen varsinaista arviointia. Varsinaisilla kuudella siemenellä jatkuva 9059.33 ja V2 10156.81, ero −10.805 % (E −11.755 %, I −7.006 %). Ennalta määritelty ≤5 % ehto epäonnistui. Tulokset 44/58 vs51/58, **ei yhtä suuren budjetin kausaalivertailu**. Kalibrointitulosta ei säädetty jälkikäteen arviointiaineistolla.

Lisäkontrolli: ennalta valittu 200 yksikön toteutuneen kokonais-L1:n katto per harjoittelurata (pienin eri kalibrointisiemenen V2-massa280.66). Sama native gain1 molemmille, continuous ja ulkoiseen palautteeseen rajattu V2 puhtaasti diagnostisena kokeena. Viimeinen painopäivitys suhteutetaan jäljellä olevaan budjettiin; sen jälkeen painot lukitaan mutta e, kemia ja fysiikka jatkuvat. Tämä ei ole jatkuva autonominen oppija; tarkoitus erottaa samansuuruinen rajallinen päivitysmassa ja ajankohta. 24/24 oppivaa kopiota käytti 200 yksikköä alle0.0000002 poikkeamalla. Ei jälkikäteen pakotettua tulosta.

| Kohortti | Clear continuous katto | V2 katto | Lukittu |
|---|---:|---:|---:|
| Alkuperäinen /132 |48|51|46|
| Alkuperäisen uusi arviointi /132 |66|65|66|
| Uusi neuroverkkokohortti45001+709*k /132 |62|67|70|
| Uuden kohortin erillinen holdout /132 |77|73|76|

Bitti-invarianssit ja budjetin täsmäpalautus tarkistettu. Kaikki saturation0. Jatkuva käytti budjetin loppuun tyypillisesti aiemmin, alkuperäinen 145–533 tikkiä, V2 247–3335. E/I jakautuma ei ollut kaikissa samoissa suhteissa, kokonaisbudjetti oli. Kaikkien parittaisten jatkuva−V2 siemenbootstrap-välien sisällä on nolla. Ei robustia ajoitusedun osoitusta pienellä katolla, ei näyttöä jatkuvan rajattoman oppimisen vastaavuudesta. V2 ei muutu lopullisen oppivan verkon säätimeksi.

## 5. Ulkoinen ja endogeeninen dopamiini, erilliset kontrollit

Molemmat yksittäiset estot ensin, sitten ennalta määritelty yhteisesto. Ulkoisen DA:n esto jättää END/OXT/NE-pulssit ja kosketussyötteen ennalleen; endogeenisen DA:n esto estää vapautuksen ja vastaavan varantovähennyksen, reseptorit, kenttä ja kaikki muut 19 kanavaa säilyvät. Aiemman kentän DA:ta ei nollata.

| DA-lähde | Alkuperäinen FULL / LOCKED | Uusi FULL / LOCKED | Kyllästyneet end c1 |
|---|---:|---:|---:|
| Molemmat käytössä |25/46|40/66|12774|
| Vain endogeeninen (ulkoinen DA pois) |44/47|52/67|0|
| Vain ulkoinen (endogeeninen DA pois) |25/44|33/69|5473|
| Molemmat estetty |48/48|66/66|0|

Ulkoinen DA riitti kyllästämään tuhansia synepsipaikkoja ilman endogeenistä DA:ta. Endogeeninen yksin ei kyllästänyt näissä kokeissa, mutta oppimismuutoksia edelleen tapahtui. Molemmat estettynä kylmästä tilasta ei lainkaan DA:n ohjaamaa painomuutosta; muut kemiat ja eligibility voivat edelleen muuttua. Lukittu 48/66 sama kuin FULL, näyttöä oppimisen edusta ei ole. Kuudessa vanhassa historiatilassa 10k neutraalissa lukitussa kokeessa neljä aktiivista tilaa pysyi aktiivisena myös silloin, kun endogeeninen DA-vapautus estettiin. Jäljellä ollut alkuperäinen DA vaikutti yhä; esto ei voi peruuttaa ennen interventiota syntynyttä kemiallista muistia. Lähteiden total effect, ei täydellistä annostäsmäytystä: suljetun silmukan tapahtuma- ja aikamäärät muuttuvat.

## 6. Yksittäinen impulssi ja impulssijono

52 ennalta määriteltyä kontrollikoetta ×800 tikkiä ×9900 synapsia, kaikki 411 840 000 natiivia e/painoyhtälön tarkistusta täsmäsivät. Erillinen unforced stimulus ja forced flags -diagnostiikka, ei oikeita tehtävävastauksia. Positiivisella +0.2 DA-pulssilla valittu E-synapsi +0.5 ja I-synapsi −0.5: pre-impulssi t40, post t41, E +0.000469923, I signed +0.000470281 (eston magnitudi heikkenee). Jos yhtäaikainen post lag0, E +0.00495636; 5 tikkiä myöhemmin E −0.00111949; lag20 −0.00342712. Sama positiivinen DA saattaa siis muuttaa painon vastakkaiseen suuntaan eri ajoituksella. Viisi samantyyppistä paria 10 tikin välein +0.00919676 vs25 tikin välein +0.00271577. Pelkkä pre-only −0.00396433; viisi paria ilman DA:ta ei muuta painoa. DA 200 tikkiä myöhemmin voi edelleen muuttaa painoa +0.0000261664 ilman uutta impulssia.

**Laaja nollareittien vaikutus:** positiivisen +0.2-pulssin yritetty abs mass E/I noin0.327/0.327, toteutunut E .000632703, I .327394786 (**517×**). 38024 E-reittien rajoitustapahtumaa nollassa, 0 I-reiteillä; 98 aiemmin nollapainoista I-reittiä rekrytoitui, E0. Negatiivisella pulssilla 98 uutta E-reittiä, I0. 6.25 % gain yhtä lailla 98 I-reittiä (pienempi voimakkuus). Mekanismi: esi-impulssin aikana kaikki ei-laukeavat kohdesynapsit saavat negatiivista e-jälkeä, sign-bounds estävät E:n negatiivisen painon mutta sallivat I-magnitudin kasvamisen. Tämä on alkuperäisen laajan plastisuussäännön ominaisuus, ei havaittu natiivin etumerkin ohjelmointivirhe. Eri solukohtainen todellinen hyöty ei sisälly sääntöön. Vastaavasti 200 tikin viiveen pulssi rekrytoi reittejä. Hallitut ajot eivät ole todiste siitä, että jokainen aito impulssi aina loisi 98 reittiä luonnollisessa koko verkossa.

## 7. Gain ja palautteen jälkivaikutus yhdessä

Muuttuja: DA half-life 180/90/45/22.5 tikkiä, vain DA:n vaimennuskerroin `exp2(-1/half-life)`, ei 16/8 tikin native pulssin kestoa, muita kemiakanavia tai oppimismekanismia. Näin erotetaan kentän jälkivaikutuksen pituus; sekä endogeeninen että ulkoinen DA vaimenevat tällä samalla lainalaisuudella. Yhdessä uniform positive+0.30 pulssissa portti on 180-asetuksella 493 tikkiä auki; 90:llä247, 45:llä124 ja22.5:llä62. Absoluuttinen integraali 44.178→5.635. Negatiivisella −0.18: 360→46 tikkiä, integraali18.925→2.425. Native field-decay, muut 19 baseline täsmälleen.

Neljä ristiinkokeen yhdistelmää lukittiin ennen tuloksia ja ajettiin vasta gain- ja DA-kesto-sweepin jälkeen. Lukitun vertailun sama gain-toisto bittitarkka kunkin DA-keston sisällä. 96 rataa ×96 =9216 tehtävää tässä duration/factorial haarassa.

| Gain | DA half-life | Alkuperäinen FULL/LOCKED | Uusi FULL/LOCKED | Kyllästynyt | Todellinen L1 |
|---:|---:|---:|---:|---:|---:|
|100%|180|25/46|40/66|12774|80143.58|
|100%|90|27/44|39/66|8346|76847.55|
|100%|45|46/46|55/66|39|25971.23|
|100%|22.5|51/48|65/62|0|6477.13|
|25%|180|44/46|58/66|0|9059.33|
|25%|90|50/44|61/66|0|5906.14|
|25%|45|52/46|68/66|0|2864.82|
|6.25%|180|45/46|65/66|0|1819.92|
|6.25%|90|46/44|64/66|0|1299.56|
|6.25%|45|45/46|66/66|0|725.73|

Voimakkaasti pienennetty vahvistus ja lyhennetty jälkivaikutus tukahduttavat molemmat painosaturaatiota; lyhyt kesto h22.5 yksin riitti nollaamaan kyllästymisen täydellä gainilla. Gain25 h45 oli tässä ennalta määritellyssä ristikossa paras alkuperäinen kokonaislukutulos52/132 ja uusi68/132. Tämä ei kuitenkaan ollut riippumattomassa arvioinnissa laaja vaikeiden tehtävien parannus (4/60 nontrivial, sama kuin lukittu). Kaikki yhdistelmät P4 fail. Yhteisvaikutus ei ole lineaarinen: g25/h45 +8 alkuperäistehtävää verrattuna g25/h180:een, mutta gain- ja keston erillisvaikutukset yhteenlaskettuna ennustaisivat huomattavasti suuremman parannuksen; saturation lattiataso on nolla. Emme voi erottaa ensisijaista yhtä numeroa muista tekijöistä. Mittaamme suljetun silmukan kokonaisvaikutuksia sekä perusyhtälön erillisiä syy-yhteyksiä.

**Spontaani aktiivisuus:** vanhoista kuudesta R15-historiatilasta neljä aktiivista säilyi kaikkien kestonmuutosten 1000 neutraalin tikin lukitussa testissä. Tuoreiden oppineiden tehtäväpäätepisteiden tulos on toinen: native4/6 ylläpiti spontaania aktiivisuutta, gain50%3/6, gain25/12.5/6.25%0/6. DA half-life90 täysgain4/6,45 2/6,22.5 0/6. Kaikki neljä ristikkosolua 0/6. Sama tulos uuden arvioinnin päätepisteistä. Mittaus 1000 neutraalia tikkiä, jokaisessa viimeisessä neljässä 64 tikin jaksossa aktiivisuutta. Tämä ei tarkoita vanhan opitun tilan tuhoutumista tai kyvyttömyyttä joskus aktivoitua, vaan kyseisen oppimisvaiheen jälkeen ei syntynyt/pysynyt mitattua omaehtoista rekurrenttia toimintaa. Vanhat tilat eivät nollaudu, testaa seuraavan mekanismin vaikutus erikseen.

## Mitä R2 osoitti, mitä ei vielä osoittanut

1. Sekä liian suuri vahvistus että liian pitkä kemiallinen ja kelpoisuusjäljen vaikutus ovat itsenäisiä, kontrolloidusti osoitettuja saturaation tekijöitä. Ulkoinen DA riittää saturaation tuottamiseen myös ilman endogeenistä lähdettä tässä tehtäväperheessä. Muutos toiseen suuntaan vähentää saturaatiota, muttei automaattisesti anna uutta toiminnallista oppimista. Ei näyttöä yhdestä yksinään ensisijaisesta kertoimesta.
2. Signed clip -epäsymmetria ja lähdekohtainen kelpoisuus voivat rekrytoida myös reittejä, jotka eivät osallistuneet todelliseen tehtävän ratkaisuun. Tämä on natiiviin oppimyhtälöön liittyvä mitattu suunnitteluominaisuus, ei vielä universaali syy jokaiseen epäonnistuneeseen tehtävään. Tehtävävaiheen ulkoinen maskaus V2 oli vain vertailu, hylätty autonomisena mekanismina.
3. Sama rajallinen kokonaisbudjetti ei anna robustia näyttöä V2:n tai jatkuvan muodon paremmuudesta. Kesto, synapsikohtainen jakautuma ja E/I-budjetti eivät identtisiä, joten ei väitetä ajoituksen merkityksettömyyttä.
4. Parhaat pistemäärät säilyttivät enimmäkseen jo lukitun verkon suorituskykyä; .90 ehdokkaassa on lupaava ei-triviaalien parannus, mutta autonominen aktiivisuuspuute ja tiukat portit estävät hyväksynnän. Alkuperäistä P4–P6-astetta ei muutettu: ≥66/132 historiallinen, kaikki 6 tehtävätyyppiä≥50%, impossible STOP≥60% ja gap≥15pp, 4/6 siemenen +10pp. P4 ei läpäisty; P5/P6/R4.2/R17 pysyvät odottamassa.

### Suositukseni seuraavaan tutkimukseen (ei toteutettu)

En valitsisi vielä uutta gainia pelkän parhaan pistemäärän perusteella. R1:n hyväksytty korjauskandidaatti pysyy lähtötasona. Tutkisin seuraavaksi natiivin oppijan **synapsikohtaisen kelpoisuuden lähdespesifiä epäsymmetriaa** erillisenä kausaalisena vertailuna: miksi yhden esi-impulssin negatiivinen e-lisäys ulottuu kaikkiin ei-laukeaviin kohteisiin, ja onko näistä rekrytoinneista mitään toiminnallista hyötyä? Kokeile vasta seuraavassa hyväksytyssä vaiheessa budjettitäsmäytettyjä kontrollihaaroja, joissa erotellaan todellinen siirto, hyödyllinen inhibitio ja käyttämättömän paikan tutkiminen. Säilytä endogeeninen DA ja integraatiosta syntyvä spontaani aktiivisuus. Tee yksi muutos kerrallaan eikä ennalta ohjelmoitua käyttäytymistä.

## Kaikki tulokset ja arkistot

Tutkimus tehty paikallisesti. 36864 tehtävä-/kontrolliriviä (sisältää 2592 kalibrointiriviä, sham- ja kopioarviot), lisäksi 52 impulssikokeen 41600 tikkiä, laajat portin, jäljen ja spontaanin aktiivisuuden mikrokokeet. Nämä eivät ole riippumattomia neuroverkkopopulaatioita. Emme siirtäneet Silvenseä tai Micro Ghostia toiseen ympäristöön. Lähtötilat, alkuperäiset ohjelmat ja kaikki 42 169 aikaisempaa tiedostoa säilyvät SHA256-tarkistuksessa. Jokainen haara sisältää oman protokollan, lähteet ja tarkistussummat. Varhaisen käännöksen ja polkukomennon virheet sekä epäonnistunut budjettitäsmäytys säilytetään.

Paikallinen `~/Ghost_Micro_Lab/Neural_Repair_R2/`:
- `branches/gain`, `eligibility`, `gate_audit`, `budget`, `budget_ceiling`, `da_sources`, `impulses`, `duration_factorial`.
- `delivery/` sisältää tutkimuksen lähdekoodipaketin ja pienemmän tehtävätason aineistokoosteen; täydet raakadata- ja tilakopiot erillisessä paikallisessa tar.zst-arkistossa, säilytettävissä alkuperäisen kansiorakenteen kanssa. Täydet per-tick/edge-tracet jäävät paikallisiksi, ei tihennettyä kopiota esitetä koko datana.
- `manifests/originals-before.sha256`, `originals-after.log`, haarojen manifestit ja loppu-SHA.

Alla ovat kaikki osa-alueiden tekniset raportit alkuperäisine koodi- ja testiyksityiskohtineen. Sama R1-v4 tila luetaan oikealla varianttibinäärillä ja sen konfiguraatiosivutiedolla; compile-time parametrit eivät muuta checkpoint-skeemaa. Mikään opittu alkuperäistila ei ole muutettu.


---

# Neural Repair R2 — independent consolidation-gain sweep
Local Bazzite, accepted Neural Repair R1 OFF, v4 codec; original 100/9900/20 and tick units. Single factor .035f in credit consolidation expression only, both reference/credit and causal scale kernel implementations. Tested 100%, 50%, 25%, 12.5%, 6.25% fixed literals; chemical release .035 and legacy .012 untouched. Patch files independent of measurement instrumentation. No production changes, no change to learning phases, no resets, no R4.2/R17 or P5/P6 claim.

## Results (six seeds; actual weight mass summed across 6 continuous training histories)
| gain | original FULL /132 | new clone holdout FULL /132 | saturated slots after training /59400 | cumulative abs weight movement | net initial→final movement | original impossible STOP /12 | original solvable STOP /132 | assessment spikes/tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| .035 |25|40|12774|80143.58|46990.33|3|38|14.028|
| .0175 |21|34|5810|37272.03|25298.97|5|54|11.176|
| .00875 |44|58|0|9059.33|5521.54|6|58|6.113|
| .004375 |45|64|0|3753.63|2247.79|10|67|4.479|
| .0021875 |45|65|0|1819.92|1082.74|10|69|4.229|

Matched LOCKED original **46/132**, clone holdout **66/132**, both bit-identical at all five coefficients. Holdout is clone of learned c1 boundary, task RNG metadata changed to 81001+709*k; no reset. 60 continuous (72 tasks each) +60 cloned holdout continuous (24 tasks each) =5760 tasks. Original cohort 17001+709*k, all six seeds independently initialized then continuous. Every assessment frozen, no weights/eligibility changed. Saturation is |w|>=2.999 at end cycle1; per-task saturation raw records permit trajectory analysis, zero at endpoint not necessarily zero earlier. Training mean spikes/tick aggregate 12.365,8.722,5.584,4.924,4.725. Net endpoint movement from start and c1 v4 checkpoint exact float lane decoding; taskwise net sums intermediate; actual cumulative sums of all clipped per-tick changes distinguish back-and-forth changes from net displacement. Raw per-tick CSV includes phase, spikes, changed update count and abs movement. Instrumentation separate; exact native output verified.

## Interpretation and unchanged P4
Reduced gain strongly reduces saturation, activity and weight movement; saturation gone at ≤25% at training endpoint. Task outcomes substantially improved relative to 100% in original and clone tests, but none exceeds matched locked; lower gains keep more of unlearned capability and improved impossible rejection at cost of many solvable STOPs. Data do not prove reduced saturation alone causes benefit (gain also changes every unsaturated update, dynamics, chemical and task history). 50% is worse than native; nonmonotone response. 12.5% and 6.25% pass impossible STOP≥60% and +15pp gap (10/12 STOP, solvable 67/132 and69/132); original overall >=66, every family≥50%, and ≥4/6 seeds +10pp all fail. 100/50/25% fail all five gates. Historical locked46 unchanged. 25/12.5/6.25% original balance_precision and bounce_precision 0%; lower gain cannot solve hard family. Holdout 6.25% 65 vs locked66, not new ability. No P4 pass, no production recommendation independently; root's predeclared factorial should distinguish gain from other factors, not tune retrospectively.

## Validation
- Five variants scalar/pair tests: 12 signed near/free-boundary native updates per coefficient, positive, negative, zero DA deviation; native eligibility, receptor gain, signed clipping exact. Per-tick observer total exactly equals independent full slot scan and changed update count on all scalar cases. `logs/sweep-*/scalar-g*.csv`.
- 100% native accepted R1 original 864 task rows exact on outcome/spikes/time/start/end digest; 12 final v4 checkpoints byte-identical archive. All 5 ×12 LOCKED assessment histories (original and holdout) task rows and endpoints bit-identical to native (60 comparisons); mixed FULL vs LOCKED comparisons separate. Every raw per-tick data aggregate agrees with task summary for tick count, spike count, actual movement, update count. Complete continuity digest/tick matching, per-task immutable eligibility and weights when locked. Saved original source unchanged and all branch outputs hashed. Checkpoint restore exact on start/task boundary and sampled decision ticks with two-tick resume. Gain fixed in executable/source patch, not stored in v4 runtime state; restoring with different gain during training is policy change, not identical replay. No full parity claim for other coefficients' training (intended change). No failed runs.
- Source/entry points: generate.py, run.sh, analyze.py. Raw runs and per-cycle boundaries in logs/sweep-*. JSON includes per-seed saturation/mass, family and seed deltas, and heldout contrasts. Patch only changes two coefficient literals; observational kernel copies are excluded from repair diffs. No baseline file edited.



---

# Neural Repair R2 – eligibility decay isolation
Approved isolated experiment, original Neural Repair R1 accepted engine OFF/v4. No source/learned-state changes outside this branch. 100 neurons/9900 slots/20 channels. Five separate compiled coefficients only in BN_CREDIT native + causal kernels; non-credit .94, pretrace .90, DA deadband/gain and actual update coefficient unchanged. Default .985. Patches in patches/ and exact prior hashes in run log. Coefficient is build configuration, **not v4 checkpoint state**; resuming a variant requires same matching binary, no silent cross-variant substitution.

## Mechanistic verification
For each of five coefficients native and causal-empty-SHAM versions produced identical full state each tick of two 128-tick fixtures: one isolated initial .5 eligibility with zero input/no spikes, second finite source/target pulses with actual pre/post flags. Bit-exact expected local FP32 recurrence verified across all 9900 slots × 256 ticks × 5 =12,672,000 slot updates. Both actual pre and post events occurred in pair fixture; no requirement imposed on output labels. Final isolated .5 trace t128:
- .985: .0722450912
- .97: .0101333614
- .94: .000181691736
- .90: .000000695039773
- .9925: .190755218.
No primary execution failures; native reference parity validated via original raw historical task outcomes/hash/ticks. All 12 accepted engine source files prior hashes unchanged. 

## Continuous task experiment
Each coefficient six original seeds FULL and LOCKED; two training cycles then original assessment. Secondary novel assessment is paired branch from exact same cycle1 end, RNG81001+709*k only (network seed unchanged). No resets within trajectories. 60 cases ×96 tasks =5760 tasks,581192 task ticks, raw masks per tick. 300 full v4 snapshots exact save/reload and continuation (one first-window tick or16 quiet ticks at task boundaries). Every locked row including metric values, all raw masks and five snapshot bytes per seed identical across coefficients. Original .985 comparator exact historical full/locked task outcome/spike/tick/digest on864 tasks. Independently recomputed votes and mask spike totals, digest+tick branches continuous. 132 solvable each course assessment, including72 trivial, separate nontrivial60. Novel assay remains diagnostic separate from official P4.

|Eligibility coefficient|Approx isolated half-life ticks|Original FULL /132|Novel FULL /132|Original nontrivial /60|Novel nontrivial /60|Original impossible STOP /12|
|---|---:|---:|---:|---:|---:|---:|
|.985|45.86|25|40|6|2|3|
|.97|22.76|31|37|7|1|4|
|.94|11.20|45|60|6|2|7|
|.90|6.58|46|69|9|9|10|
|.9925|92.07|8|9|6|0|5|

Matched and historical original LOCKED46/132 (nontrivial4/60), novel LOCKED66/132 (nontrivial3/60). **Every P4 fails**, including .90 despite impossible STOP and stop-gap passes (2/5 original gates). .90 matches original locked aggregate, novel +3 successes over novel locked (nontrivial +6, trivial -3). Original .90 nontrivial +5 but total equals locked; novel .90 family block nontrivial8/12, easy bounce1/12, no balances/precision bounce; original block7/12, balance easy1/6, bounce easy1/12. Not adequate broad learning. Original matched seed robustness remains insufficient. .94 original ties6/144 vs .985 66/144, .90 15/144, .9925 82/144; novel ties68→16/22/86 respectively. Do not equate fewer ties and STOP with cognition.

## Credit budget, saturation and chemistry exposure
Task-net L1 = sum absolute difference between each pair of successive task-boundary weights, accumulated across training. Per-tick cumulative L1 = sum of absolute FP32 weight differences on every actual training tick across all slots. It captures changes later reversed and is not end-to-end parameter distance. End saturation counts sum over six distinct networks at cycle1 end (weight abs>=2.999, eligibility abs>=.999). Target neuron-tick gate exposure from native delta scratch after tick, only learning-enabled ticks; this is not per-synapse actual contribution, nor proof endogenous vs externally imposed DA.

|Coefficient|Training ticks|Task-net L1|Cumulative tick L1|End weight saturated /59400|End eligibility saturated /59400|Sum abs DA gate per neuron-tick|
|---|---:|---:|---:|---:|---:|---:|
|.985|36656|77704|80144|12774|160|470809|
|.97|27368|52978|54966|8532|0|484059|
|.94|24784|11491|13212|0|0|521093|
|.90|24400|5061|6841|0|0|498428|
|.9925|31276|115948|121408|18569|3780|431483|

All shorter traces progressively reduce update mass and saturation even as total gate absolute exposure remains roughly comparable. Training spike counts453260/249582/142295/121167/411831 respectively; exposures are closed-loop and not controlled to perfect equality. Stronger longer credit trace causes more weight saturation in this test, direction clear; cannot conclude all saturation is harmful or attribute all performance changes to saturation rather than altered recurrent trajectories. No gain retuning attempted.

## Critical spontaneous dynamics tradeoff
Separate 512 neutral zero-input tick endpoint copies locked, not learning task resets. Sustained = all last256 blocks of64 each contain >=1 spike. Original FULL sustained seeds .9854/6, .974/6, .941/6, .900/6, .99254/6. Novel same counts. Original summed impulses32504,27121,3908,14,38451; novel32501,27120,3920,18,38439. Every LOCKED endpoint silent by late window. So zero saturation and better task performance through aggressive decay coincide with losing intrinsic autonomous activity propagation here. This matters for original design requirement: cannot accept .90 as completed repair. 512 ticks measure persistence only, not task memory and not long-term guarantee. 

Recommendation: keep default .985 as reproducible reference, retain .90 as promising **separate research branch** for temporal credit and task utility but not production, because no P4 + loss of spontaneous persistence. .94 less promising task generalization, .9925 worsens saturation/results, .97 modest original-only improvement. Future independent control can separate saturation prevention from recurrent-state persistence and temporal credit; do not combine this intervention with other mechanisms until separately approved. 


---

# Neural Repair R2 gate audit (native 0.035, OFF)
Twelve continuous courses (six seeds, FULL and LOCKED; 72 tasks each), 95,140 exact observed/unobserved twin ticks, 941,886,000 edge checks. All native W/E updates reconstructed with exact FP32 bit parity; full task and physiology/scratch byte parity every tick, canonical equality every task boundary. Final snapshot restored exactly. 864 prior R4.1 OFF tasks independently match historical outcome, success, ticks, spikes and final digest. Original R1 and R2 baseline source hashes unchanged. No new learning mechanism or gate.

FULL 59,944 ticks; gate open 1,591,045/1,798,320 region ticks (88.47%) overall. LOCKED 35,196 ticks; open 905,618/1,055,880 (85.77%), weight updates disabled. FULL gate integral signed145,291.118/absolute198,332.519; 1329273 positive and261772 negative region ticks; 3180 same-sign bursts, longest6837 ticks. LOCKED signed125,563.507/abs176,587.278, max burst2811. Regional bursts do not imply causality.

Native update 0.035*gate*gain*eligibility. FULL total attempted path L1 298,454.958, actual realized path L1 80,143.582, summed per-seed final endpoint L1 46,990.332. LOCKED exactly zero. 284,044,245 nonzero attempts, 104,121,574 clipped, 33,367,609 rounded zero before clipping and 146,734,648 nonzero realized updates. Absolute clipping correction218,311.371 (73.15% attempted), signed rounding −0.00234. Positive/negative counts and attempted/realized signs for each edge and phase in edges.csv. Excitatory signed attempted+152,855.590 / realized+41,605.399, actual L1 68,084.755; inhibitory signed attempted+37,423.406 / realized−4,292.479, actual L1 12,058.827. Positive I update would reduce inhibition, negative increases; clipping biases actual aggregate signs. Do not equate signed strength with task benefit.

FULL training decision phase 33,552 ticks; open 83.37% regional ticks; attempted266,097.267 and realized67,455.833 (84.17% of total realized path). Feedback+ 6603.010, negative6084.206, neutral0.533. During eval no W/E changes. Before any external DA pulse: 648 training ticks, 9104 positive open region ticks and realized66.780; >100 ticks after last external DA pulse 22,924 training ticks, realized26,815.005 (~33.46% path). Timing labels diagnostic only. Gate is not restricted to success feedback; endogenous DA and prior external contributions cannot be isolated by timing alone.

No current pre/post firing at attempted tick: realized L1 49,012.434 (~61.15% path). Age>36 since last nonzero eligibility injection: 222.760 (~0.278%); >100:39.812 (~0.050%). The distinction matters: absent current pre/post is not proof of genuinely old eligibility or irrelevant causal state. Age counts only learning ticks, no network reset. In native course fixed weights (LOCKED) evaluation successes46/144 vs FULL25/144. No policy claim or changed criterion.

Raw: logs/audit-20261223-090813-1343665, 12 seed/arm dirs. ticks.csv contains all30 actual regional gate values/tick, signed/abs region and edge effects; regions.csv cumulative gate and burst stats; bursts.csv intervals; edges.csv signed/absolute update, clipping, signs, stale metrics by edge and five reporting phases; trace.csv six prespecified edge histories; tasks.csv path and endpoint L1. summary.json from analyze.py, historical-parity.csv. Exact W/E checks only when learning on; locked all W/E exact. Row grouping phase4 has no attempted native W/E update. Observer data not fed into network. Input timing not changed. No claim improved or causal mechanism.


---

# R2 cumulative budget timing result
Read-only R1 accepted engine v4 copied locally. Unit independent actual sum over 9900 before/after weights 27.750224888324738 exactly equals instrumented. Calibration 54 courses ×48 tasks, 2592 rows; 36 actual courses ×96 tasks, 3456 rows, plus per-tick raw actual/attempted mass by sign/phase. Exact 864 native historical task rows, all locked variants exact, checkpoint replay checked, per-tick raw independently reconciled against every task group. 2642 raw manifest entries verified. External fixed run mode/gain must accompany v4 checkpoint; no neural state reset. Failed compile documented.

Calibration six disjoint seeds 26001+709*k: feedback-phase-only V2 target actual cumulative mass8941.0525214. Frozen continuous global gain0.25 mass9039.806075 (+1.1045%, within2% stopping criterion). No refinement or outcome tuning. Actual original six seeds:

| arm | cumulative realized | cumulative attempted | endpoint taskwise L1 | saturation end | original /132 | heldout /132 |
|---|---:|---:|---:|---:|---:|---:|
| Native continuous gain1 |80143.58|298454.96|77704.27|12774|25|40|
| VC continuous gain.25 |9059.33|13914.80|8552.51|0|44|58|
| V2 feedback-only gate1 |10156.81|14988.63|9681.53|0|51|58|
| Locked all |0|0|0|0|46|66|

Actual VC vs V2 residual −10.805% total, −11.755% excit, −7.006% inhib, per seed +26.42%, −7.47%, +11.31%, −25.49%, +92.79%, −14.68%. Prespecified <=5% pooled/sign criteria FAIL. No claim budget-equivalence causal comparison. Calibration matched pooled but failed out of sample due heterogeneous closed-loop dynamics; cannot tune to test budgets. VC retains continuous background consolidation: 6929.59 decision-phase actual mass, 2129.74 feedback; V2 0 decision, 10156.81 feedback. Attempted mass includes updates clipped at native weight sign bounds; clipped proposal counts native104121574, VC30609430, V2 5433424; zero end saturation does not imply absence of clipping (e.g. zero sign-bound slots). Grouped phase/sign/algebraic direction and per-seed residuals in aggregate.json. Native spike density14.03→VC6.11 and V2 6.30; both reduce saturation and improve over badly unstable native learning, but not robustly over locked historical. VC fails all P4, V2 only STOP-gap passes. Neither accepted; V2 remains external phase diagnostic only. Heldout equal successes not proof learning equivalence, especially budget mismatch. No same-trajectory optional experiment run, no P5/P6/R17 and no original changes.


---

# Finite 200-weight-movement ceiling: outcome
Separate predeclared diagnostic, both independent cohorts fresh45001+709*k and original17001+709*k. 48 courses ×96 tasks=4608 rows, heldout assessments cloned end training, locked arm parity, all 7017 raw file hashes passed. Per-tick raw actual sums independently match task aggregates and spent. All 24 learning arms exhaust cap, actual 200 within 0.0000002; all 24 locked controls zero. Every raw tick after exhaustion has zero realized weight movement; eligibility and other physiological state continue. Native unit forced crossing from199.9 reached199.99999918937684, next tick weights bitwise identical and all9900 eligibility values changed. Cap sidecar raw struct is ABI-local, paired with neural checkpoint and correct fixed run config; both restored and next-tick equality checked. Cap intervention is a diagnostic on candidate weight result only and not accepted learner.

| cohort | condition | original assessment /132 | separate heldout /132 | cumulative 6-seed actual | saturation end |
|---|---|---:|---:|---:|---:|
| original | continuous capped |48|66|1199.999999973|0|
| original | phase-only capped |51|65|1199.999999964|0|
| original | locked |46|66|0|0|
| fresh | continuous capped |62|77|1199.999999937|0|
| fresh | phase-only capped |67|73|1199.999999949|0|
| fresh | locked |70|76|0|0|

Paired continuous-minus-phase 95% six-seed bootstrap intervals original assessment −6.06..+1.52pp, original heldout −3.03..+4.55pp; fresh assessment −10.61..+1.52pp, fresh heldout −3.03..+8.33pp. No robust advantage on these tasks under finite cap, not evidence equivalence. Neither exceeds original locked by15pp, P4 still fails. No independent new family/set proof. All cap arms zero saturation and similar gross spiking density (4.19–4.31 spikes/tick).

Original cap exhaustion continuous ticks [533,145,174,145,519,156], phase [3335,247,557,247,3001,255]. Fresh continuous [553,219,147,153,171,150], phase [3146,392,280,255,353,285]. Thus equal total budget but distinct exposure duration and incidence. Subsequent weight-frozen training is not ongoing budget-matched learning. Original pooled sign mass continuous E919.55/I280.45, phase E953.20/I246.80, fresh continuous E928.88/I271.12, phase E924.11/I275.89. Only total budget matched by design, E/I not controlled (original inhibitory differs13.64%). Attempted native mass includes native proposals after cap: original continuous45937.39 vs phase10707.47, fresh56126.91 vs12912.97; actual deliberately capped. No equivalence claim for effective current, timing, topology or sign distribution.

Strong conclusion: lowering total permitted path movement to 200 is sufficient to avoid observed saturation under either timing arm, and neither timing regime robustly improves against locked comparison at this ceiling. It does not explain whether phase timing independently matters at higher/ongoing matched budgets; prior calibration fixed gain test failed out-of-sample budget equivalence and remains unchanged. No P5/P6/R17 or production model change.


---

# Neural Repair R2 #5 — causal source controls for DA
Local Bazzite, accepted R1 OFF v4 base. One-factor external DA source omission and endogenous DA release omission each run after original control, then joint arm after SINGLES_PASS. All 48 original courses (6 seeds x 4 source states x FULL/LOCKED), 48 held-out courses, 72 no-input/event independent controls pass technical checks. Original control 12 complete task CSV and checkpoint byte comparison identical to accepted R1; heldout 288 logical rows equal accepted R1. Complete native v4 checkpoints retained; intervention policy separately specified per run in source_policy.json and reapplied at restore. No reset, network growth, receptor removal, new learning mechanism or rule change. All other 19 chemical channels and physical feedback retained; subsequent changed trajectories may naturally alter them. No P4 threshold adjusted.

Notation 00 both sources native; 10 external DA positive injection/negative subtraction omitted; 01 endogenous release omitted; 11 both. Native DA release blocker masks only DA transmitter bit during release call then restores exact saved mask. Reserve refills as before; blocked release does not debit. Field DA already present is not removed and decays/diffuses normally; DA receptors react normally. External block does not remove END/OXT/NE, contact input, action or event. Existing external events and nominal requested dose logged separately from actual clipped dose. Endogenous proposed local deposit, reserve debit and accepted aggregate field logged; not identical at FP precision. Region-tick gates are signed DA threshold excursions, not neuron-weighted or synapse-weighted update amounts.

## Original and heldout behavior
| Source arm | FULL original /132 | LOCKED original /132 | FULL heldout /132 | LOCKED heldout /132 | FULL impossible STOP /12 | FULL near max slots end c1 | FULL taskwise net weight displacement L1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 |25|46|40|66|3|12774|77704|
| 10 |44|47|52|67|10|0|5329.5|
| 01 |25|44|33|69|3|5473|147462|
| 11 |48|48|66|66|8|0|0|

No P4 pass; 10 and 11 improve impossible STOP gates and stop-gap but overall, family and seed gates fail. No held-out learning benefit vs their matched locked controls. 11 gate entirely zero from cold start throughout course, no weights updated in either arm, but native eligibility still evolves in FULL and other chemistry still present. Equal FULL/LOCKED success does not imply full native checkpoint identity. 10 positive relative to original FULL (+19 original, +12 heldout), below its locked (-3/-15). 01 preserves original FULL outcome count but heldout worse (-7), lower end saturation despite larger taskwise weight displacement (different dynamics and external negative gate stronger). Thus external DA is sufficient for max saturation even without endogenous DA; native DA alone supports some consolidation but did not generate max saturation here. Both sources contribute to trajectory. Factorial interaction on raw success-count scale original 4 and heldout 21 (11−10−01+00); not mediator-specific or independent causal contribution and sensitive to bounded scoring. Matched comparisons and six-seed bootstrap in summary.json.

## Training source observables (FULL six seeds pooled, phase-separated raw)
| Source | external actual + | external actual − magnitude | endogenous accepted | positive gate integral | negative gate abs integral |
|---|---:|---:|---:|---:|---:|
|00|467.34|534.79|516.88|115420.48|26157.34|
|10|0|0|264.83|33929.37|0|
|01|779.00|589.28|0|107040.61|55600.64|
|11|0|0|0|0|0|

Units dimensionless summed across region ticks; courses are closed-loop and differing events/duration affect exposure. Not matched per-pulse dose; result isolates policy/source availability total effect, not a pure direct synaptic pathway. Source-independent acute perturbation control below. Gate count and integrals separate decision vs feedback per task; saturation, zero-slot counts, signed E/I mass, spikes, outcome and complete state recorded. External-blocked source arm actual external signed dose zero; native-blocked source arm accepted and reserve debit zero verified all rows. Source-off does not disable DA receptor.

## No-input locked learned vs cold
Six cold states: all four source arms zero spikes, gates and endogenous accepted release over 10k ticks. Six historical learned R15 Map starts: 00/10 spike counts [6,220205,149500,139380,9,91570]; 01/11 [6,220206,149500,139384,9,89730]. Four active and two nearly silent states under both source policies. Native accepted 540.536→0, positive gate integral 98037.141→9481.416; negative integral zero. Remaining positive gate without new DA source comes from initial historical field and neural state, not a fresh injection or secretion. Existing DA intentionally not reset. Activity survives native DA release omission in tested learned states; not evidence of permanent memory or task competence. External block irrelevant with no events: exact complete checkpoint bytes 00 vs10 and 01 vs11 for each cold/learn pair. All saved and restored full native state and one-tick continuation equal with same source policy. Locked means no weights/eligibility update; does not freeze receptor/gate/field physiology.

## Same-state acute feedback
Separate synthetic one-tick event clones from cold course checkpoint; force DA cells to fire for source observability, no reward-label signal to neuron beyond native feedback pulse. Positive and negative event each at part0 and part8, actual nominal distinction (negative DA only first half). Six seeds, full 2x2. Positive nominal pooled 6.750000, negative4.050000, actual native 6.750004/4.050002 (FP32); external-off actual exactly 0. Native release sum 8.407413 normal vs8.403283 external-off, zero release and debit when native-off. Stored phenotype unchanged. Acute external DA changes secretion indirectly; no assertion of equal other channel release in changed physiology. Control isolates actuator function, not behavior, no checkpoint trained state manipulation. Event control used synthetic forced state only in independent test; no original changes.

## Recommendation
External DA global feedback is primary candidate driver of destabilizing learning under this test, but external DA omission alone does not improve over matched locked control. Native DA alone not sufficient for saturation in this course, but existing DA carries history. Neither source deletion is a production fix; both off prevents all cold DA-gated weight consolidation. Separate future study must address causal credit or dose/time policy and preserve useful endogenous learning, explicitly preregister; no P5/P6/R17. No biological mechanism added. Report source path and artifacts under this branch: PROTOCOL.md, da_sources.patch, src, raw logs, summary.json, source_policy sidecars, checksums.


---

# Neural Repair R2 #6 — native impulse and DA-gate diagnostics
**Verified mechanism, no candidate selection.** Local Bazzite, accepted Neural Repair R1 OFF v4 source copied; all originals intact. 52 predeclared cases ×800 simulated ticks, 100 neurons, 9900 signed slots, 20 channels. Every 411,840,000 edge-tick eligibility and weight update equations were independently reconstructed and asserted equal to actual native kernel FP32 update. Default immutable accepted source compiled separately; both controlled and unforced natural-input conditions byte-exact raw, summary and config vs instrumented default. Rerun with endpoint logging reproduced the entire first sweep byte for byte; all 514,800 endpoint edge records and exact recruitment counts saved. No model changes except isolated test coefficient/DA decay substitutions, no labels, no task-performance selection or approval gate changes.

## Distinguish causal diagnostic from autonomous dynamics
Controlled paired fixture uses sparse initial graph (E0→1 +.5, I2→1 −.5), synthetic source previous spike flags, native postsynaptic spike from branch input, and one-tick refractory control to prevent unwanted spikes. Source flags imposed, not biological spike generator; target actual spike asserted exactly. All original slots remain and may learn, chemistry/reserves evolve normally (except explicitly scheduled DA concentration diagnostic). This demonstrates algebra and network side effects under fixed timing, not autonomous learned behaviour. Separate natural input-only cases don't force flags or refractory: one external pulse to each source and target causes 2 actual pre and 2 actual post spikes (six total), with extra endogenous/rebound dynamics. No external reward labels; '+' and '−' denote DA deviations only.

## Main numerical result: pre-before-post timing can reverse update
Original rule e=.985e+.15·trace·post−.012·pre·(1−post); trace=.9trace+.1pre. Positive DA +.2 at t40, pre flag t40, target postsynaptic spike at t40+lag. At t40 default lag1, trace=.1, e=−.012 (earlier pre penalized); at t41 trace=.09, e=.00168 after post, not .0135. This means net eventual direction depends on timing, not just sign of feedback. DA gate +.2 crosses threshold and persists 388 ticks at native nominal 180-tick half-life. At t799 residual e=1.778e−8; gate shut.

| lag ticks | signed E Δw | signed I Δw |
|---:|---:|---:|
| 0 | +.00495636 | +.00495669 |
| 1 | +.000469923 | +.000470281 |
| 5 | −.00111949 | −.00111955 |
| 20 | −.00342712 | −.00342721 |
| 50 | −.00394568 | −.00394529 |
| 100 | −.00396442 | −.00396365 |

I signed + means weaker inhibitory magnitude, not stronger. Pre only E −.00396433; post-only and no events weight exactly unchanged; five pairs + no DA pulse exactly zero weights change (eligibility exists). In natural input-only control extra spikes produce +.0125582 E/I, far larger than fixed pair and not valid to call single impulse magnitude. Stale eligibility still drives update after feedback starts at t240 (+200 ticks after pre): E +.0000261664, I +.0000267327 without new impulses. Factorial lag1/20, phase0/50, amplitude±.2 confirms timing and DA sign independently shift direction; it is not universal reinforcement.

## Unexpected all-slot effect: clip boundary drives enormous budget imbalance
Default single pair actual E signed Δ+.000469923 vs I +.000470281 nearly same, and attempted absolute totals across all slots are E .3269720 vs I .3273951, approximately equal. **Realized all-slot absolute update E .000632703 vs I .327394786 (517.46×)** because the non-postspiking targets of active sources receive depression e. Zero-weight E routes cannot weaken across 0: 38024 clipped edge-tick events; zero-weight I routes become more negative and are recruited, 0 clips. Negative DA −.2 reverses imbalance: realized E .301390611 vs I .000573158, 38024 I clips. This is native sign-boundary asymmetry, not a bug in the audit. Signed E/I changes in the selected two edges obscure recruitment from many other slots. See endpoint counts for exact number and per-edge states. Absolute sums count each per-tick change rather than merely per-task endpoint displacement; clips count unconstrained FP32 target outside permitted range, not rounding-only losses. At +.045 exactly, baseline+.045 subtraction is rounded to a tiny gate on one tick: named edges unchanged, I all-slot realized abs 6.1866e−10, E zero. Negative −.045 no gate. Report floating-point dead-band boundary, not meaningful learning. Larger negative requested −.4 concentration clips at zero (actual delta −.25) so not symmetric with +.4.

## One-factor summaries
- Gain coefficient ratios 1/.5/.25/.125/.0625: E signed realized .000469923/.000234306/.000116944/.0000581145/.000028491. Attempted magnitudes proportional under forced same traces; realized under FP32 rounding/clipping not exactly linear. Separate zero coefficient no weights changed.
- DA amplitude +.1/.2/.4: E .000137389/.000469923/.00118202; −.1/−.2/requested−.4: −.000131041/−.000428766/−.000573277. ±.02 no gate/change. Positive/negative are not exact symmetric because chemistry influences gain and clipping.
- Hold DA concentration for 1,5,20,50 ticks, then native decay: E .000469923/.000481725/.000520885/.000576496. This is externally held concentration diagnostic, not native release.
- DA half-life30,90,180,360: E .00012821/.000342488/.000469923/.000558913, gate active65/194/388/760 ticks respectively. At half360 gate still active at final observation, so totals are finite 800-tick horizon, not asymptotic. No mechanism selection.
- Five matched pre/post pairs 10 or25 ticks apart: E .00919676 vs .00271577 (>3×), absolute requests .00955823 vs .00323764; late gate +100 train10 preserves +.00364822. Same event count does not imply same weight change.
- Near E upper bound initial2.999, train5 and held DA50: requested signed E+.0117684 but realized+.000999928 (338 clips on E edge); I initially−2.999 signed requested same, actual +.0117664 (moves toward zero), no I clips. Group E10 and I2 same branch initially cancel at matching signed weights; their trace/e/attempted updates identical even though their instantaneous drive contributions opposite, so native eligibility has no knowledge of collective cancellation or helpfulness. Candidate reinforcement cannot assume one opposite sign is always helpful.

## Relevance and limitations
This demonstrates a concrete source-level interaction of time constants, prior firing/target activity, global target chemical field, sign-bounded weights and clip asymmetry. Effective learning gain reduction scales requested updates but cannot repair temporal credit direction or zero-slot recruitment asymmetry. Delayed feedback can strengthen consequences, and stale e can link old events. Distinguish physiological impulse timing from reward gate timing before learning mechanism changes. The test-specific sparse graph/forced-state fixture is intentionally not an actual P4 task course. Natural arm has unforced physiology but externally scheduled inputs/DA, not autonomous reward. No biological calibration, no R4.2/R17 or original changes.

## Artifacts
PROTOCOL.md with pre-run gain amendment; src/ accepted source snapshot; changes.diff exact diagnostic substitutions; probe.c, build.sh; raw per tick slot_idx 0/1/2 = three selected edges and their per-tick all-E aggregate repeated, slot_idx3 = per-tick all-I aggregate. Sum per-tick signed and absolute attempted/realized as needed, summary uses full-precision aggregate double values (E per-tick raw printed nine significant digits, I seventeen). Full per-edge endpoint replay and counts.csv; initial run frozen and replay byte exact. Config/summary CSV record every panel parameter, signed/absolute attempts, realized deltas, clipping counts, horizon, digest and actual spikes. No failed test run. Inherited unused legacy main warning. Original hashes verified and final SHA manifest.


---

# Neural Repair R2 – DA-field half-life and preregistered gain × duration interactions
Copied R1 accepted OFF/v4; only DA entries in native chemical decay tables (reference, optimized, causal), and both credit coefficients in factorial; other 19 chemical channels and physical task feedback injection duration unchanged. Config compile-time and source manifest, checkpoint exact resume with same binary. This changes both external and endogenous DA *persistence*, not the task-phase gate or delivery waveform. Native 180 ticks 0.035 full 864 original rows exactly matched accepted R1 and cumulative budget 80143.582 matched independent gain observer. All 4 single-factor duration arms completed, and five-value gain study completed independently, before the four joint cells from preregistered matrix launched. 96 courses ×96 tasks =9216 actual rows including 2304 separate holdout rows, six original seeds FULL/LOCKED, no resets; all selected mid-window and each cycle endpoint v4 exact checkpoint reconstruction and task continuity. Locked parity across gain at h90/h45 exact. Sampled 1000 neutral ticks in 48 original historical physiology copies, and separate evaluation endpoint dynamics for all 8 duration/factorial plus 4 other gain variants, 288 copies. No original data modified.

## Uniform DA concentration, independent reference decay
Other 19 channels exactly baseline throughout 2000-tick control, no new sources. Gate threshold ±.045 native. Start DA delta+0.30 or −0.18: actual region gate open ticks and abs integral:
| DA half-life | positive ticks | positive integral | negative ticks | negative abs integral |
|---:|---:|---:|---:|---:|
|180|493|44.17776|360|18.92498|
|90|247|22.15282|180|9.49630|
|45|124|11.14043|90|4.78204|
|22.5|62|5.63461|46|2.42503|
Native code `bn_field_decay`, no biological fit; live gate has repeated internal and external sources, so these one-pulse results are not duration of gate during actual tasks.

## Closed-loop single-factor and joint matrix
| gain % | DA half-life | original FULL/LOCKED /132 | holdout FULL/LOCKED /132 | end saturated /59400 | training actual abs update path |
|---:|---:|---:|---:|---:|---:|
|100|180|25/46|40/66|12774|80143.58|
|100|90|27/44|39/66|8346|76847.55|
|100|45|46/46|55/66|39|25971.23|
|100|22.5|51/48|65/62|0|6477.13|
|25|180*|44/46|58/66|0|9059.33|
|25|90|50/44|61/66|0|5906.14|
|25|45|52/46|68/66|0|2864.82|
|6.25|180*|45/46|65/66|0|1819.92|
|6.25|90|46/44|64/66|0|1299.56|
|6.25|45|45/46|66/66|0|725.73|
\* independent gain branch (same exact controller at native DA). All original P4 fail; strongest joint g25/h45 +6/132 vs original/matched locked and +2/132 on holdout. Original non-trivial7/60 vs matched locked5, holdout4/60 vs matched locked4. Balance_precision and bounce_precision 0 in all candidates cited; no robust learning or approved mechanism. Gate open fraction in training g100/h180 84.06%, h90 74.33%, h45 56.44%, h22.5 44.48%; g25/h45 55.84%. At h90, relatively smaller change in actual path despite smaller gate exposure; h45 strongly lower actual movement. Smaller gain and faster kinetics each suffice to remove almost all saturation in selected conditions, so neither uniquely primary. Combined response nonlinear and floor-limited (saturation cannot go negative); joint benefit not additive. Difference-in-differences success count g25/h90 +4/+4 original/holdout relative additive baseline, g25/h45 −13/−5; g6.25/h90 −1/0, g6.25/h45 −21/−14. Descriptive paired factorial, not proof mechanistic mediation by gate size alone because changed trajectories drive different external events and cell states. P4 exact historical46; same-half-life lock additionally reported. No acceptance or gain tuning based on outcome.

## Autonomous activity caution
All six identical historical R15 start states, locked 1000 neutral ticks: four historical active trajectories persist in each DA half-life, two nearly silent; activity pattern can change (see raw per tick). This does **not** imply trained endpoint persistence. From independently trained end-of-cycle2 original and novel states, 1000 locked neutral ticks, define sustained as >0 spikes in each of last four 64-tick bins; native FULL4/6 both schedules, gain50%3/6, 25/12.5/6.25%0/6. Native g100/h90 4/6, h45 2/6, h22.5 0/6. All four joint cells 0/6 and all matched locked endpoints also 0/6. Thus reducing gain/DA improves avoidance of destructive update but frequently prevents emergence/retention of spontaneous recurrence in fresh task-trained networks. It is not proof an original historically learned persistent state has been erased. Low gain is not a suitable autonomous solution just because success improves. See logs/learned_dynamics/summary.json; do not conclude a truly spontaneous memory mechanism from 1k ticks.

## Reproduction
PROTOCOL.md at project root, prepare.py, run.sh single/factorial, scalar.sh, learned_dynamics.sh, analyze.py. Raw logs/g*-h* task CSVs, source snapshots + checkpoint binaries and config; actual weight update path sums pre/post FP32 per tick, endpoint L1 separately per task (not whole-course displacement). Inherited GCC warning on renamed legacy main, no failed physical test. R4.2/R17 blocked; no new biological mechanism.
