# Micro Ghost – Neural Repair R5: Event-Driven Neurochemical Credit

23.12.2026 • paikallinen Bazzite • erilliset tutkimushaarat, ei tuotantoydin.

## Yhteenveto ja tekninen tuomio

**Dopamiinin tapahtumasignaalin numeerinen ongelma onnistuttiin eristämään ja korjaamaan kokeellisissa haaroissa:** negatiivinen kemiallinen lisäys voidaan tulkita negatiiviseksi oppimistapahtumaksi myös kohonneen tonisen DA:n aikana. Normaali vaimeneminen/diffuusio ei synnytä väärää negatiivista tapahtumaa. Viivästetyn kelpoisuuden konsolidointi ja nollapainoreittien rekrytointi ovat teknisesti mahdollisia myös rajatuilla säännöillä. Mutta yksikään korjausyhdistelmä ei täytä alkuperäistä oppimisen hyväksymistavoitetta tai osoita kuormasta riippumatonta stabiilia aktiivista oppijaa.

**Uusi, tärkeä erillinen löydös:** E1:n opitut painot sisältävät toiminnallisesti vaikuttavaa, 100 000 tikin ajan säilyvää tietoa. Kun siirsimme ainoastaan painot lukitusti harjoitellun vertailun koko muuhun fysiologiseen tilaan, uuden tehtäväaineiston kokonaistulos 100k:n jälkeen oli sama kuin opitussa verkossa kolmella kuormalla (64/62/64 ratkaisua vs lukittu54/53/52). Käänteinen siirto poisti hyödyn. Kyse on identtisen muun tilan vastakokeesta, ei luokittimesta tai synapsikohtaisesta oikean vastauksen oraakkelista. Kuuden siemenen epävarmuusvälit sisältävät nollan, vaikutus pääosin helppoihin tehtäviin, samat siemenet kolmella kuormalla; saman tehtäväperheen käyttämätön parametrijoukko ei ole täysin uusi tehtävätyyppi. Ei siis vielä näyttö yleisesti hyödyllisestä pitkäkestoisesta autonomisesta muistista.

Ajallisen vaikutuskrediitin kuormalla1.25 opitut painot siirrettyinä lukittuun fysiologiaan tuottivat 68/132 vs52/132 ja kolme kuudesta verkosta säilytti spontaanin aktiivisuuden (opittu 69/132, 3/6). Kyllästyminen jäi 3537 paikkaan. Sama yksipuolinen painosiirto voi siis siirtää rekurrenssin ja osittaisen tehtävähyödyn, mutta suureen painoliikkeeseen, kuormaan ja kuuden siemenen vaihteluun liittyvät sekoittavat tekijät säilyvät. Vain osan siementen käyttäytyminen parani. Myös ajallisen haaran sekoituskrediitti käytti huomattavasti suuremman toteutuneen budjetin. Ei varmaa kohdistushyötyä tai P4-läpäisyä.

**Päätös: säilytetään kaikki kokeet, ei ylennetä yhtäkään tuotantoon.** Seuraava tutkimus kannattaa kohdistaa rekurrentin aktiivisuuden ylläpidon ja synaptiseen muistiin kirjoittamisen erottamiseen sekä ajallisen krediitin täsmäbudjettiin. Ei enää pelkkää gainin pienentämistä tai synapsien massapoistoa. R4.2 ja R17 odottavat.

## 0. Tutkimusinvariantit ja hyväksyntä

- 100 neuronia, 9 900 suunnattua synapsipaikkaa, 8 dendriittihaaraa/neuron, 30 kemiallista aluetta; kaikki 20 neurokemiallista kanavaa, FACIL_OFF. R1:n hyväksytty korjaus ja R3:n natiivi FP32/FTZ-kernel, käytössä alkuperäinen gain- ja jälkikerroin .035/.985 lukuun ottamatta nimenomaisia gain-budjettikontrolleja. Ei biologisia lisämekanismeja. DA:n neuronivaikutuksen, reseptorien, ionikanavien, diffuusion, fysiologisen vapautumisen/vaimenemisen ja tehtävärajapinnan yhtälöt säilyvät. Lähde-estot ovat vain diagnostisia kopioita. Ei oikeita vastauksia learnerissa, valmisreittejä, ulkoisen tehtävävaiheen mukaan portitusta, tietoisia tiloja tai käytösmalleja.
- Alkuperäisten testien 6 siementä 17001+709*k, original task sama, riippumaton novel81001+709*k. Uudet verkot101701+709*k, train111701+709*k, novel121701+709*k; kuormat .75/1/1.25 aistisyötteeseen. Käyttämätön tehtävä-RNG, samat tehtäväperheet ja fysikaalinen reachability. Kaksi jatkuvaa harjoituskierrosta (48 tehtävää), ei resetointia. Arviointikopiot lukittu, alkuperäinen ja novel kumpikin jatkuva 24 tehtävän stream, eri viivehetket identtisistä tiloista erillisinä kontrollikopioina. Kuusi verkkoa per kuorma, samat siemenet eri kuormilla eivät ole 18 riippumatonta verkon alkutilaa. Toistettuja sham/reference-rivejä ei lasketa riippumattomaksi otokseksi.
- Kaikki P4–P6-ehdot historiallisesta `evaluate_r16.py`: alkuperäinen locked46/132, vähintään +15pp (≥66/132 tässä alkuperäisaineistossa), jokainen kuusi perhettä≥50%, impossible STOP≥60% ja vähintään15pp ero solvable STOP:iin, vähintään4/6 siementä+10pp. P5/P6 vain P4:n jälkeen; niiden hyväksyntää ei testattu, mutta pitkän viiveen diagnostinen muistivarmennus on suoritettu. Ei jälkikäteen asetettua hyväksymisrajaa.
- R5:n 8 tutkimusalipuuta sisältävät 113 472 kirjattua task.csv-riviä yhteensä (kalibroinnit, parity, uudelleenajot, ja kaikki risteytyskopiot mukana, ei riippumattomia tehtäviä). Yhdenmukainen kooste kattaa 392 täyttä koulutus- ja arviointiajoa /85 440 riviä (mukana toistuvat kontrollit); lisäksi 66 tuoretta muistihybridin lähtötilaa ×4 arms ×4 streamia ×24 tehtävää =25 344 riviä, 384 R3-smoke-riviä; kalibraatiot ja muut testit täydellisessä raakapuussa. Kunkin ydinajon tarkkuus tarkistettiin native vertailulla ja tallennus+uudelleenlatauksella; kuormia ei arviointituloksen perusteella valikoitu. Tarkka per-seed/family/STOP ja kaikki mittapisteet `shared/all_results.json` ja haararaportit.

## 1. Dopamiinin hidas perustaso ja tapahtumasignaali

Kolme erillistä ennalta määriteltyä signaalikaavaa, ilman tehtäväphasea tai vastaustietoa. E1/E2:n slow concentration b=.001 lowpass ja actual accepted endogenous flux F=.002 lowpass. Tarkka odotettu DA edellisen tikin native post-diffuse/decay arvosta; E=actual−expected (tämänhetkinen hyväksytty signed lähdemuutos, clipping mukana). E1 signed innovation=E+edellisen tikin native accepted release R. E2=E+max(0,R−F), eli hidas endogeenisen vapautuksen tausta vähennetään, äkillinen negatiivinen ulkoinen muutos säilyy. Molemmissa Q=clip(.98 Q+innovation,−1,1), deadband±.045, receptor-gain native. Hidas pitoisuus b seurataan erillään, ei synnytä passiivista negatiivista tapahtumaa. E2:ssa hidas vapautumisflux aidosti kohdistaa porttia; tämä ei ole biologisesti kalibroitu prediction error, eikä E2 tulkitse vapautuksen vähenemistä negatiiviseksi oppimissignaaliksi. E1 voi vahvistaa jatkuvaa endogeenistä lähdettä, sen rajoite säilyy.

Efast itsenäinen vaihtoehto: ennusta paikallinen **vain passiivinen** DA (native FP32 diffusion+decay ilman uusia vapautuksia) edellisestä kemian tilasta. Seuraavan tikin actual−forecast sisältää parent emanation transport + uuden hyväksytyn ulkoisen lähdemuutoksen. q=clip(.5q+innovation,−1,1), ei deadbandia; b=.005 hidas baseline mittaus, ei passiiviseen muutokseen perustuvaa suoraa palkkiota. Lähteet voivat summautua/kumoutua samalla alueella. Gain/eligibility/muut kanavat native, ei phasea. Portilla eri muistijänne, ei muutettu fysiologista DA-vaikutusta.

### Varmennetut mekanistiset testit

- E1/E2: sama ±.1 DA-lähde tonic .1/.25/.6/.95; clipping .95+.1→todellinen+.05 (gate+.005); sign ei määräydy absoluuttisesta DA-tasosta. Lähekkäiset +.1/−.1 ja −.1/+.1 lähes kumoutuvat Q∓.002 deadbandiin. Tämä on filterin ominaisuus; ei väitetä jokaisen negatiivisen tapahtuman ylittävän portin välittömästi. 1000 passive mock -askelta jokaisesta baseline sekä 1000 native korkea .7 DA, painot0/e .5 ilman piikkiä: exact innovation/gate/weight change0. Endogenous .12 tulee porttiin vasta seuraavalla tikillä+.075. Jatkuva .01 release 10k: E1 edelleen positiivinen gate~.455, E2 hidas F~.01 portti0. Näin erotetaan kemiallinen tausta ja todellinen lähde. E1/E2 complete native v4 + version1 event-sidecar (976B; kaikki 30 alueen transientit ja mode), exact roundtrip ja seuraava tikki, tasot validit. Native 576 R1 +240 R3 parity rows, 4 checkpointit byte exact smoke. 
- Efast: 1000 nonuniform kohonneen DA:n passiivista tikkiä exact forecast, innovation=0, q=0. Positiivinen tai negatiivinen jo olemassa oleva tail vaimenee ilman sign changea. Tonic .6: +.02 innovation antaa q+.01999998; seuraava −.03 vaikka absolute DA edelleen .587 (baseline .25), q−.01999998. Siis vastakkaisen uuden lähdetapahtuman oikea etumerkki nopeassa variantissa. Todellinen eristetty native DA emitter vs saman tilan release-off: ekalla tikillä q0 molemmat, seuraavalla transported increment/q+.0331222 vs exact0. Forced V vain fixture-observability, ei oikeita vastauksia verkossa. V5 full learning checkpoint 361 logic byte extra, exact32-tick continuation; v4 projection (locked) exact core 48 tiedostossa. Native mode kaikki 4 checkpointit exact R3 seed0.

### Alkuperäinen screen (kaikki tulokset /132, uudet painopaikat pooled kuusi)

| Haara | O0/N0 | O100k/N100k | N ei-triv 0/100k | Kyllästyneet | Aktiivisia100k /6 | toteutunut L1 | 0→ei0 lopussa |
|---|---|---|---|---:|---:|---:|---:|
| Natiivi|25/40|19/33|2/1|12774|4|80143,58|36773|
| E1|46/61|48/56|3/3|0|0|9387,72|38980|
| E2|47/58|50/59|1/2|0|0|9174,95|40805|
| Efast|45/65|54/66|3/7|0|0|629,94|36653|

E1,E2 18 ja fresh E1 18 histories, 8640 riviä; Efast24+1 native smoke=6000 riviä. Molemmissa mekanistisesti tapahtuman erotus onnistuu, mutta aktiivisuus sammui. Kaikki R3:n ehdoilla P4 fail. Edellinen baseline false-positive DA:n pitkä kesto liittyi massiiviseen painoliikkeeseen; modernisoitu gate vähentää sitä mutta ei itsessään löydä toimivia reittejä. Efastin ~630 toteutunut L1 lähes kaksi kertaluokkaa natiivia pienempi; ei verrata nimellistä gainia kuin matched realized budget.

### Endogeenisen DA:n omaehtoinen vaikutus ilman ulkoista kemiallista palautetta

18 lisäajoa, kuusi seed/arm. Natiivi NEUTRAL, E1 NEUTRAL endog DA vapautus ON, E1 NEUTRAL native DA field contribution OFF. Ei ulkoista DA/END/OXT/NE-pulssia (r.pulse=0 luonnollisen NEUTRAL arm:n kautta), mutta task-maailman fyysinen contact-input säilyy. OFF maski kohdistuu ainoastaan DA:n hyväksyttyyn kenttävaikutukseen, muut19 kanavaa ja muu fysiologia alkuperäisiä. Oppimissääntö ei saa taskphasea; neutral source control ei ole tuotantoportitus. Kaikkien 4320 task-rivin ulkoinen DA actual0; native NEUTRAL 432 original logical rows exact R4.1a.

| Haara | O0/N0 | O100k/N100k | abs L1 | rekrytoitu | Endog DA hyväksytty | Pos gate integral |
|---|---|---|---:|---:|---:|---:|
| Native NEUTRAL |46/50|47/52|3531,76|22689|240,11|28333,85|
| E1 NEUTRAL |47/65|50/63|600,83|7200|246,95|4773,11|
| E1 NEUTRAL DA off |46/66|48/71|0|0|0|0|

Jokaisessa E1 ON seedissä hyväksytty endog release36,2–49,3 ja actual update67,3–124,7. **Verkko voi tuottaa omaa kemiallista oppimissignaalia ja rekrytoida yhteyksiä ilman ulkoista onnistumispalautetta**, mutta 0/6 spontaani ja DA-off (ei painomuutosta) yhtä hyvä tai parempi uudessa aineistossa. Siis autonomisen plastisuuden tekninen signaali, ei varmennettu autonominen oppimishyöty. Kyllästyminen0 kaikissa. Täydellinen parent+supplement manifest verified. 

## 2. Kelpoisuusjäljen konsolidointi (oma haara, natiivi DA)

Alkuperäinen sama e-kaava. B proportional consume: writebackin **todellinen** abs(w1−w0) vähennetään |e|:stä, etumerkki säilyy, floor0. C one-shot: sama e kulutetaan nollaan vasta todellisen ei-nollakirjoituksen jälkeen (clipattu nollakirjoitus ei kulu). D rajattu: per synapsi .035 cumulative actual abs budget kunkin yhtäjaksoisesti samanmerkkisen natiivin DA-gate eventin aikana; paikallinen gate siirtyminen zero/sign resetoi budjetin, ei tehtävän alku/loppu. E edelleen vaimenee ja kertyy; D ei pakota opittuja jälkiä nollaan. Näin tutkitaan saman tapahtuman toistokirjoitusta erikseen uuden event portin vaikutuksesta. Koko v4 tila ja versioned `.aux` (slot spent ja region sign), exact bundle/continuation, config sama; natiivi parity. D:n raja on kokeellinen mekanismi ei uusi hyväksymiskriteeri.

- Prolonged DA e±.5, alku w0 E/I: native abs .23237/.20626, D täsmälleen .035/.035, seuraava negatiivinen tapahtuma .02661/.02402. Actual pair delayed 100 ticks D E/I .002185/.001947 täysin native, B .001673/.001532, C .000047/.000042, viivästetty luotto ei ollut nolla. Native vs causal-empty-sham 2880 tikkiä exact state+sidecar. Uusia paikkoja muodostui, signit eivät vaihtuneet.

| Haara | O0/N0 | O100k/N100k | N ei-triv 0/100k | sat | akt100k /6 | actual L1 | rekrytointi |
|---|---|---|---|---:|---:|---:|---:|
| Native |25/40|19/33|2/1|12774|4|80144|36773|
| B proportional |26/36|19/28|1/2|9609|4|48160|36080|
| C one shot |47/70|48/67|5/3|0|0|1380|35630|
| D capped event |54/67|54/59|9/7|0|0|7412|38578|
| Locked |46/66|52/69|3/6|0|0|0|0|

D original attempted45837, actual7412 (E5954/I1458), cap-limited raw29285,58,76M capped slot updates; 5024 signed-region-transitions. Täysi cap .035 fixture pass ja viivästetty e säilyi; rekurrentti aktiivisuus sammui kaikissa 6 tilassa. C sai hieman parempaa uuden aineiston kokonaispistemäärää kuin lukittu ennen viivettä (+4), mutta alempi 100k; B säilytti4/6 natiivin aktiivisuutta mutta kyllästyi voimakkaasti ja tehtävät heikkenivät. D on predeclared fallback representative uusille aineistoille, ei hyväksytty korjaus.

Gain-matched D diagnostic: disjoint 3-seed calibration valitsi gain20 % native, D total3871,10 native3889,03 +.46%; E-ero−5.82%, I+24.97%. Original six verify native20 actual6034 vs D7412 (−18.6%), E4675/5954 ja I1358/1458. Native20 O48/N57→47/59 D54/67→54/59, ei sat/akt kummassakaan. Vaikka D:n uuden aineiston ei-triviaalit ovat 9/7 vs 4/4, budjetti ei ole täsmällinen, joten ei vakuuttavaa mekanismikohtaista etua. Kaikki mukaan lukien epäonnistunut budjettitäsmäys raportoitu. Tehtävistä fresh native+locked duplicate 5184 comparison rows outcome/spikes/time/start/end täsmää riippumattomaan budget branch:iin. Ei uusi oppimismenetelmä.

## 3. Toiminnallinen synapsikrediitti, paikallinen vs pidempi

**Paikallinen signed q (FC):** exact source-order replay jättää yhden aktiivisen synapsin pois dendriittihaarasta. Marginaali m=phi(clip(.7*h+d))−phi(clip(.7*h+d_without)), phi=x/(1+.12|x|). Nollapaikan vaste ±.02 hypotettiseen panokseen, **ei oikeasti injektoitu impulssi**, vain herkkyys luoton muodostukselle. q=clip(m/.25). Native current eligibility injection ×signed q, vain todellisen pre-eventin kohdalla; e decay/gain/DA gate unchanged. I voi saada negatiivisen q eikä automaattista haitallista leimaa, mutta paikallinen hyperpolarisaatio ei ole tehtävähyödyllisyyden kriteeri. Shuffle samassa E/I×zero/nonzero×native injection sign bin ja deterministic PRNG, ei tehtäväluokitinta. R16:n nollapaikan absorboivaa tilaa vältettiin; **myöhempi toiminnallinen hyöty pitää vielä todistaa**. Fixture E.5→.500052, I−.5→−.500055, zero E+2.26e−6 ja I−2.13e−6; täysin clipped haaran current margin0 eikä writea; bin-q permutation multiset exact, fysiologia ennen weight update exact.

**Ajallinen vaikutuskrediitti (TC):** erillinen per-edge shadow dendrite recurrence .70*shadow + native drive − (pre?W:0); clip±12, actual phi−counterfactual phi sign-aligned E/I, scales injection .25 + .75 *min(1,aligned/.5). Lattia .25 säilyttää nollareitin mahdollisuuden, ei suoranaista signaalin positiivisen/negatiivisen hyödyllisyyden oraakkelia. Kyse on usean tikin **paikallisesta ehdollisesta vastakehityksestä**, ei koko verkon tarkan multifaktoriaalisen vastakokeen vaikutuksesta; FP32 subtraction ei täsmälleen source-order replayn mukainen. Fixture ±.4 pulse f=.822519→.656347/.537244/.452467/.392419/.350035 seuraavilla 5 ilman pre:tä. Native kotifysiologia ja DA gate unchanged. Shuffle faktorien exact multiset E/I×zero/nonzero binissä. Täysi v6 shadow39 600B + RNG/config/version, modeled state226034B, checkpoint221731B (v4 native182114B); exact next-state palautus. Native v4 locked diagnostics projection 54, ei täydellisiä oppimisen restart-tiloja.

| Mekanismi | O0/N0 | O100k/N100k | N ei-triv 0/100k | sat | akt100k /6 | actual L1 | 0→ei0 |
|---|---|---|---|---:|---:|---:|---:|
| FC current signed |51/70|53/72|6/6|1|0|2410,42|39134|
| FC shuffle|45/70|50/73|6/6|0|0|3330,34|24260|
| TC temporal|47/63|43/62|6/8|298|0|12289,87|33191|
| TC shuffle|44/57|48/52|2/1|0|0|13460,83|32843|

FC true nonzero E31544/I7590, mutta ≥.001 E3175/I724 vs native28915/5048, shuffle13639/3258. Useat uutena aktivoituneet paikat ovat **hyvin pieniä**. FC original native/reference 1440 task rows exact; kaikki36 histories×240=8640 rows, fresh representative FC on predefined independent data all loads. FC actual direction bins E+525,135 E−1406,833 I+131,850 I−346,600 vs FC shuffle1080,542/1589,831/264,821/395,150, +38,16% total shuffle mismatch. Ei väitetä hyötyä kohdistuksesta, sillä vahvistusluokat eroavat >100 %. TC original E7775,51/I4514,36 vs shuffleE10549,44/I2911,39, actual mismatch−8,7%. TC fresh .75 +34%, load1−33%, 1.25−27%; vahva relative shuffle-ero kuormilla1/1.25 mutta ei täsmäbudjetti. TC 54×240=12960 task rows sekä v6 täystilojen palautus ja v4 lukitut projektiovertailut. Kaikissa family min0, P4 fail. Ajallinen tulos on paras jatkotutkimuksen kohde, ei valmis korjaus.

## 4. Toteutunut painoliike: todelliset tasabudjetit

Määritelmä: actual clipped FP32 weight Δ abs summa jokaisella tikillä, neljä luokkaa E/I×magnitudin strengthen/weaken. Ei endpoint Δw, ei nominal gain. 18 disjoint native calibration hist., frozen source seed102701+709*k/train112701+709*k/load .75,1,1.25, cap chosen min(50,.25*minimum native class mass) floor0.1. Native finite cap / satunnaisesti saman lähteen, sign sekä zero/nonzero binin sisällä sijoitettu todellinen proposed magnitude movement, **ei koko eligibility-shuffle**, mallit jatkuvat capped classin ehtymisen jälkeen ilman uusia sen suunnan writea; eligibility/kemia edelleen. Sama cap [50,31.9,33.8,14.2] per seed, max FP32 remainder3.61e-8 ja all36 testien budget match. 6 seeds each 3 loads+2arms. Actual pooled779.4, sat0, kaikki 0/6 aktiivisia. Fresh cap native O0/N0 .75=80/57,1=74/50,1.25=77/52; random82/53,72/54,78/53. Ei selkeää kohdistushyötyä; rajallinen budjetti ei ole jatkuva autonominen oppiminen. Unit per class .1 cap, seuraava tikki kaikki9900 weight exact same mutta9900 e muuttui; root hyväksyy diagnosticiksi ei solveriksi.

**Todellisen FC-korjauksen täsmäytetty vastakoe.** Disjoint 30 calibration native+FC+FC shuffle ennen valintaa, cap [5.9,17.1,1.2,4.6] per seed (max ≥0.1 class match chosen floor min). Exact native q formula, candidate and corresponding q-shuffle copied branch; stateless local margin / eligibility ennen painopäivitystä, no auxiliary actual-weight consumption, joten post-tick cap sallittu tässä diagnosticissa (digest korjattu ennen seuraavaa tehtävää). Sama neljä toteutunutta budjettia kaikilla 36 ajolla (original/fresh nominal), max residual6.05e-8 absolute. Kumulatiivinen 28,8/seed eli172,8/6. Koska cap ehtyy varhain, tämä on **tarkka kohdistuksen budjettitäsmäys vain rajatussa alkuoppimisen kokeessa**, ei väite jatkuvasta samabudjettisesta oppimisesta.

| Cohort | native cap O0/N0→O100k/N100k| FC cap | q-shuffle cap |
|---|---|---|---|
|Original|45/71→49/73|47/64→51/70|46/68→54/71|
|Fresh load1|76/55→78/51|74/53→75/50|71/53→74/47|

Sat0 ja akt 0/6 kaikissa. Fresh FC-shuffle O+2.27pp bootstrap[0,5.30], N0 pp [−3.79,3.03], after100k+.76/+2.27; old O+.76 [−1.52,3.03], N−3.03 [−8.33,2.27], after100k−2.27/−.76. Ei robusti localized credit advantage. Kokeissa 9216 task rows inc12×48 cal, standalone18 144 sis. calibration, yhteensä27 360. Natiivi ja lukittu fresh ja per-step bins, raw logs, exact manifests. Task-budget todelliset neljä luokkaa, ei muutettu R5:n P4-rajaa. Attempted mass, clipping ja eri toteutuneiden massojen ehdot näkyvissä; TC:n ja event-porttien budjetit eivät ole täsmätyt FC testin kanssa, joten ei väitetä niiden erojen olevan puhtaasti kreditiin kohdistuksen seuraus.

## 5. Uudet hermoverkkosiemenet, tehtävät ja kuormitukset (ennen yhdistämistä)

Tulokset: jokainen solu O0/N0→O100k/N100k, sat ja A=spontaania aktiivisuutta jatkavat seed /6. Uusi aineisto on uudella tehtäväsiemenellä. Kaikki 6 siementä jokaisessa 3 kuormassa. Mekanistiset haarat riippumattomia, nyt rinnakkaisvertailu yhteiseen natiiviin ja locked-vertailuun. Nominal gain unchanged; actual L1 eri, näkyy raakadatassa eikä pidetä yhtä suurena budjettina. Aktiviin luetaan kussakin viimeisestä neljästä 64 tikin ikkunasta vähintään yksi impulssi, ei väitetä jatkuvaa korkeaa, hyödyllistä aktiivisuutta. 100k neutrality lukittu kaikissa; ei väitetä että 100k olisi jatkuvan oppimisen testi ilman lukitusta.

| Haara | kuorma .75 | kuorma 1 | kuorma 1.25 |
|---|---|---|---|
| Native FULL |83/77→83/77; S6975 A6|14/17→13/16; S13800 A6|20/23→13/16; S16321 A6|
| LOCKED |84/53→78/54; S0 A0|73/54→78/53; S0 A0|75/50→75/52; S0 A0|
| E1 |80/59→82/64; S0 A0|78/60→78/62; S0 A0|77/65→69/64; S17 A0|
| Efast |81/55→79/53; S0 A0|76/53→74/50; S0 A0|77/51→76/51; S0 A0|
| D |79/52→78/51; S0 A0|77/53→73/55; S0 A0|78/52→69/50; S0 A0|
| FC current signed |75/58→67/51; S0 A0|75/50→77/54; S1 A0|69/54→75/52; S2 A0|
| TC temporal |79/58→79/58; S163 A0|83/66→84/61; S883 A1|71/72→67/69; S3537 A3|
| TC shuffled |78/54→75/57; S0 A0|55/57→56/57; S1262 A3|32/37→26/30; S6340 A5|

**Natiivi on erittäin kuormaherkkä:** kuorma .75 antaa novel 77/132, mutta lähtöperheet triviaalit 100%, balance easy/hard ja hard bounce 0, novel easy bounce16,7%, block25%, mahdottomat STOP original0/12. Korkeammassa kuormassa pisteet romahtavat vaikka 6/6 aktiivisuus säilyy. Poikkeuksellinen korkea kokonaispistemäärä ei todista laaja-alaista oppimista. TC nominal O83/132 ja Novel66/132 äärimmäisen suuri suhteellinen parannus natiiviin, mutta locked O73/N54; vaikeampien tehtävien O11/60, N6/60. TC high-load O71/132, N72/132 vs locked75/50, N nontrivial9/60; after100k N69 vaikeista9/60. Molemmat sisältävät nollatuloksen tehtäväperheessä. Tc-shuffle actual budgets eriytyvät; TC high 35 493 vs shuffle48 689, nominal17 252 vs25 788, .75 TC12 328 vs9 191. Ei täyden P4:n yleistymistulkintaa. Täysimassallinen native on aktiivinen mutta kyllästynyt. Ajallinen krediitti on ainoa uusista edustajista, jossa 100k aktiivisuutta jäi vähintään 1 seed nominal /3 high, vaikka kyllästymistä jäi. Tämä tukee ajatusta, että pitkä paikallinen vaikutushistoria voi olla hyödyllinen tutkimuskohde, muttei todista sitä tasabudjetilla paremmaksi.

### Yhden yhdistelmän kontrolli vasta riippumattomien tulosten jälkeen

E1 (correct source sign/passive, ei akt) + B (proportional consumption, 4/6 akt mutta9609 sat) oli predeclared ainoa tutkittu yhteisvaikutus. Sama E1 event-port ja B:n exact post-clip e-consumption. Ei parametrien viritystä; native event_mode0 + B smoke **144 task rows exact** erilliseen B-alkuperäiseen kokeeseen incl digests/ticks/outcome. E1+B full native v4 + event-sidecar ja fixed executable/config mandatory for restart, e kuuluu native v4 -stateen. Oletettiin että sign correction ja B:n lievempi kulutus voisivat täydentää toisiaan, mutta ei käytetty yhdenkään testin tulosta maskivalintana. Original P4 fail; ei enää yhdistelmiä, koska tämä mekanismi ei näyttänyt lupausta aktiivisuuden säilyttämisestä.

| E1+B | O0/N0 | O100k/N100k | N ei-triv0/100k | Sat | A100k | abs L1 | Rekrytoidut |
|---|---|---|---|---:|---:|---:|---:|
| Alkuperäinen |45/65|44/54|6/4|0|0|6563|35637|
| fresh .75 |82/51|78/56|3/5|0|0|6314|33497|
| fresh 1 |76/52|76/53|4/3|0|0|7992|34811|
| fresh 1.25 |79/59|76/64|5/7|0|0|10373|35387|

Yhdistelmä pienensi E1:stä edelleen painoliikettä ja kyllästymistä, mutta **ei palauttanut rekurrenssia**, eikä tuottanut robustia hyötyä suhteessa lukittuun. High novel 100k64 vastaa E1 mutta nontrivial7 vs4; 0/6 spontaani. Ei hyväksytty. Kaikki 24×240=5760 + smoke240 kirjattu, source/sidecar. Jäljellä olevia mekanismeja ei yhdistetä sokkona tulosten perusteella.

## 6. Toiminnallinen muisti – kausaalinen painosiirto (ei pelkkä pitkäviiveinen pistetulos)

Valittiin E1, D, FC edustaja ennen fresh outcomes; TC kahdella kuormalla1/1.25 lisävertailuun, kun osassa itsenäisen haaran verkoista rekurrentti aktiivisuus säilyi. Kaikki kuusi siementä per kuorma, ei yksittäistä onnistunutta seed-valintaa. 66 trained state pair, 4 arms: L=opittu täysi v4 fysiologinen tila; F=lukittu kontrolli; Wl+F=opittu **vain painovektori** lukittuun koko muuhun fysiologiaan; Wf+L=käänteinen siirto. Topologia/target/branch ja E/I identity assertion kaikissa9900. Jäljet jäävät vastaanottajalta (oppiminen lukittu joten eivät muokkaa uutta testiä). Muut muuttujat ja kaikki20 kanavaa jäävät vastaanottajalta; neurofysiologia ei ole opittu label. Erotettujen task-historioiden tilojen hybridit voivat olla out-of-distribution, tästä ei tule tuotanto-oppimissääntöä. V4 state native kernel; TC v6:n native locked export exact core verification aiemmassa haarassa (physical projection, ei täydellinen restart). L ja F käytetään erikseen eri viivehetkien testistreamiin, 100000 neutraalia tikkiä per arm, W/E byte-stable, exact v4 roundtrip. Testin ensisijainen mittari independent novel task success after100k, ei classification internal state.

66×4×100000 = **26 400 000 neutraalia tikkiä**, 25 344 task-riviä; 12 672 L/F native-arm toistoriviä varmennettu vasten erillisiä source- ja locked-haaroja. TC L v6 ja v4 eri header/state digest, mutta success/STOP/outcome/ticks/spikes exact kaikissa1152 TC-L task-rivissä. Muiden native-v4 parity myös digest exact. Ensimmäinen smoke (seed17001 R3 native+locked) L/F 192 rows exact. Koosteessa ensimmäinen glob hakemistopolku valitsi tekstilokin; korjattiin hakemaan vain dir. Ensimmäinen TC-hash-assert hylkäsi v6 vs v4 eri skeemojen tiivisteet odotetusti; tallennettu erillinen loki ja tarkistettu käyttäytymispariteetti sekä native physiological export, ei väitetä v6 ja v4 koko-state parityä. Kaikki 66 ajoa PASS.

| Haara/kuorma | Novel0 (L/F/Wl+F/Wf+L) | Novel100k | Novel100k ei-triviaalit /60 | Akt100k /6 |
|---|---|---|---|---|
| E1 .75 |59/53/61/54|64/54/64/52|5/4/5/4|0/0/0/0|
| E1 1 |60/54/64/60|62/53/62/53|6/6/6/6|0/0/0/0|
| E1 1.25 |65/50/67/51|64/52/64/52|4/5/4/5|0/0/0/0|
| D .75 |52/53/54/53|51/54/51/54|3/4/3/4|0/0/0/0|
| D 1 |53/54/55/55|55/53/55/53|5/6/5/6|0/0/0/0|
| D 1.25 |52/50/52/53|50/52/53/52|4/5/5/5|0/0/0/0|
| FC .75 |58/53/57/53|51/54/51/54|4/4/4/4|0/0/0/0|
| FC 1 |50/54/56/57|54/53/54/53|7/6/7/6|0/0/0/0|
| FC 1.25 |54/50/51/51|52/52/52/52|6/5/6/5|0/0/0/0|
| TC 1 |66/54/67/62|61/53/62/53|6/6/6/6|1/0/1/0|
| TC 1.25 |72/50/72/64|69/52/68/52|9/5/9/5|3/0/3/0|

**Tulkinta:** R3:ssa viivepisteen tehtäväsuoritus oli vain locked retention diagnostic, ja R16:ssa weight transfer ei löytänyt varmennettua tehtävämenestystä. Nyt E1:n opittu painovektori riitti siirtämään saman uuden aineiston kokonaispistemäärän toiseen, lukitun verkon fysiologiseen tilaan kolmella kuormalla. Vain painojen vaihtaminen käänteisesti lähes poisti lisäpisteet; ulkoista luokitinta ei käytetty. TC high load painovektori yksin riitti 3/6 rekurrenttiin aktiivisuuteen + suuren piste-eron; kertymän alun fysiologinen konteksti ei tässä tarvittu näiden aktiivisuustilojen säilyttämiseen. Ei kuitenkaan välttämättä tarkalleen sama impulssikuvio tai sama subjektiivinen muisti. E1:n viiveen +10/+9/+12 hyöty kuudella samankaltaisella seedillä on pääosin helppoja; ei-triviaalien piste-ero +1/0/−1. E1 novel100k painosiirron 6 per-seed delta: .75 [0,−2,10,1,1,0]; 1 [0,−1,11,1,3,−5]; 1.25 [0,3,11,0,0,−2]. Näin erityisesti yksi siemen vaikuttaa toistuvaan eroon. Siemenbootstrap descriptive95% pp: .75 [−3.03,23.48], 1 [−9.09,25.76], 1.25 [−3.03,27.27]. TC 1 weight-transfer +9/132 [0,15.91pp], per-seed [0,6,0,0,3,0]; 1.25 +16/132 [−16.67,39.39pp], per-seed [1,12,12,−1,3,−11]. Korkealla kuormalla nontriv+4/60 opitut painot. Edeltävä täysi opittu TC vs locked69/52; 68/52 hybrid. Ei riippumatonta tilastollista varmuutta kaikista siemenistä ja korkealla kuormalla suuri vaihtelu. Tämän mallin tarkat kopioidut weight vectors olivat kuitenkin kausaalisesti vastuussa havaitusta suuresta osasta eroa näissä oloissa. E1 ei varastoidusta painotiedosta huolimatta ylläpidä spontaania aktiivisuutta, mikä osoittaa, ettei toiminnallinen painomuisti automaattisesti vaadi jatkuvaa piikkitoimintaa. Ei todista mielentoimintaa eikä perheiden yli oppimista.

## 7. Mitä seuraavaksi – ilman uutta toteutusta tässä tutkimuksessa

R4:n kohdealue-täsmätty laaja sähköinen kontrolli paransi pisteitä säilyttäen 6/6 rekurrenssin. R5:n tarkoituksena oli päästä eroon ulkoisen diagnostiikkamaskin tarpeesta. Se ei vielä onnistunut: pelkkä kemiallinen signaalin hyvä etumerkki ei määritä, **mille** synapseille luotto kohdistuu ja miten rekurrentin toiminnan sähköinen perusta säilytetään. R5:n osoittama painomuistin osittainen siirrettävyys on perustelu säilyttää E1 analyysiehdokkaana, ei hyväksyä sitä autonomiseksi oppijaksi. Ajallinen TC säilyttää osan rekurrenssista mutta kyllästyy jälleen; se on lupaava tutkittava krediitin historia, ei hyväksytty mekanismi, koska realized budget ei täsmää shuffleen.

Ehdotettu seuraava **erillinen** tutkimus (ei käynnistetty): 1) TC:n todellisen painoliikkeen neliluokkainen budget täsmäys TC vs TC shuffled + native; mielellään jatkuvassa oppimisessa erikseen kalibroiduilla budjeteilla, ei cap-only varhaisessa vaiheessa; 2) tiedetään R4:n mukaan synapsiryhmä ja kohdealue ratkaisevat; selvitä dendriittikohtainen jakautuma ja varsinainen impulssin/counterfactualin pitkän aikavälin vaikutus, erottele recurrent support ja task response ilman ulkoista answer oraclea; 3) testaa yksi paikallinen rajattu oppimisbudjetti/normalisointi per vastaanottava solu tai dendriitti erillään DA-event portista (ei fysiologian lisäystä, eikä pakotettuja reittejä) sekä vastaava saman budjetin sekoitettu koe. Tarkoitus ylläpitää toimivaa rekurrenttia perustaa ilman laajan kyllästyvän toiminnan muuttumista jatkuvaksi vahvistuslähteeksi; ei pakoteta spurttifiringiä eikä koodata valmiita hyödyllisiä neuroniryhmiä. 4) Vaikeiden tehtävien ja STOP-selektiivisyyden tulee muuttua, ei vain triviaali onnistumisprosentti. 5) Toista painosiirrot ja endog-only oppiminen, pitkät neutral lukittu ja lisäksi erilliset oppiva-neutral history kontrollit, 20 kanavaa, seed+load. Käytä alkuperäistä P4–P6 eikä valitse gainia vasten jälkikäteisiä scoreja. Jos researcher hyväksyy erillisen vaihtoehdon, voidaan tutkia tätä ennen R4.2/R17.

**Korjattavissa, ei tuotantoon:** DA-tapahtumasignaalin mekanistinen sign/passive-korjaus ja rajattu konsolidointi täyttävät unit-testin, E1 ja TC opitut painot välittävät osittaista toiminnallista vaikutusta 100k jälkeen. **Ei korjattu:** stabiili aktiivinen omaehtoinen oppiminen, yleinen vaikeiden tehtävien oppiminen, P4 STOP+perhe+robustness yhtä aikaa, riippumaton sama budjetti TC:lle. Ei tehty R4.2 tai R17 eikä uusia biologisia mekanismeja tai koko muutoksia. Kaikki vanhat opitut tilat koskemattomia.

## 8. Raakadata / tarkistukset / epäonnistumiset

Kaikki 68 312 ennen R5:tä ollutta tiedostoa ja tiedostomäärä tarkistettiin ennen ja jälkeen. Uuden projektin `~/Ghost_Micro_Lab/Neural_Repair_R5` sisältää kaikki alkuperäiset uudet harjoitus/history/full state-, task-, dynamics-, route-, chemistry-, probe- ja masking raw logs sekä analyysit. `manifests/r5-files.sha256` koko uuden puun verifiointi. Jokainen haara sisältää oman lähdekoodin, protokollan, per-tick/per-slot raw tai exact aggregates ja mahdollisen uuden sidecarin, lähde- ja tulosmanifestit. `shared/all_results.json` 392 täyttä ajoa (ei täysi data), `branches/memory_transfer/summary.json` ja `seed_bootstrap.json`, kaikki task/sat/active/family/STOP. `delivery/R5_korjausten_vertailu.png`, `R5_riippumaton_kuormavarmennus.png`, `R5_muistisiirto.png`. Toimitettavat ZIP:t sisältävät lähteitä ja ositetut raw CSV/JSON; täydet binääriset tilat ja raa'at mask/chem/tick-tallenteet paikallisesti (matkapuhelimen liiterajoituksen vuoksi). Älä tulkitse fysiologia-only checkpointia täydelliseksi R5 learning codeciksi. Event `.event`, consolidation `.aux`, Efast v5 ja temporal v6 tallennettu erikseen; loader vaatii samaa policy/configiä kuten R3/R4. Version-specific checkpoint + sidecar yhdessä vastuullisesti säilytetty.

Virheet/negatiiviset kokeet: branch compilation feature macro/prototype virheet ja korjaukset ennen vertailukokeita; budget branch shell-variable collision ja FP64-summausjärjestyksen ero max1.92e-8, analysoinnin 1e-7 toleranssi reporting only, ei hyväksymisrajan muutos; kaikki budgets vahvistettu 6.05e-8 max. Konsolidoinnin gain-matched D todellinen budjetti epäonnistui etukäteen calibratusta valinnasta huolimatta. FC ja TC uncapped shuffled budget eivät toteudu tasaisina. Muistianalyysi hakemistovalinta ja v6/v4 digest-skeema korjattu, ei raakadataa eikä fysiologiaa muutettu. R5 kaikki kokeelliset korjaukset epäonnistuivat P4:ssä sekä täydellisessä aktiivisuus+saturaatio+generalization tavoitteessa. Säilytetään tulokset myös näiltä osin.
