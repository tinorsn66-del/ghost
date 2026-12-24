# Micro Ghost – Neural Repair R4: Functional Synaptic Credit Mapping

23.12.2026 • paikallinen Bazzite • erillinen tutkimushaara, ei tuotantoydin.

## Tekninen johtopäätös

Nykyinen plastisuus ei erottele riittävän hyvin **signaalin aikaisempaa tehtäväkohtaista vaikutusta, jatkuvan rekurrentin toiminnan ylläpitoa ja yleistä dopamiinivälitteistä vahvistusta**. Samalla arvioinnin aisti- ja päätösrajapinta sekä synapsien sähköinen kokonaiskuorma voivat vaikuttaa tuloksiin. Tämä on nyt enemmän kuin R3:n parametrikorrelaatio: sähköisen välityksen kontrolloitu poisto identtisistä tiloista paransi tehtäväsuorituksia, mutta laajat estot sammuttivat myös rekurrentin aktiivisuuden. Ei silti ole osoitettu, että jokainen estetty reitti olisi haitallinen tai että kyllästyminen olisi ainoa syy. Kyllästyminen ei ole spontaanin aktiivisuuden välttämätön ehto: R3:n 30 %/.985 yhdellä siemenellä aktiivisuus jatkui ilman yhtään kyllästynyttä paikkaa.

**Ei ehdotusta laajojen estojen käyttöönottoon eikä uutta oppimissääntöä tässä tutkimuksessa.** Vahvistuksen pelkkä pienentäminen ei R3:ssa ratkaissut tätä ongelmaa. R16:n paikallinen kontribuutiojälki puolestaan esti uusien nollapainoreittien muodostumisen; pelkkä kontribuution pakottaminen ei siis ratkaise sitä. R4:n löydökset pitävät nämä kaksi asiaa erillään.

## 0. Tutkimusasetelma ja tarkistus

- 100 neuronia, 9 900 suunnattua synapsipaikkaa, 8 dendriittihaaraa/neuron, 30 kemiallista aluetta, kaikki 20 kanavaa. R1:n hyväksytty korjauskandidaatti, FACIL_OFF, FP32/FTZ, v4 checkpoint ja R3:n parametrisivut. Ei fysiologian, oppimissäännön, oikeiden vastausten, päätössäännön tai hyväksymisrajan muutoksia.
- R3:n alkuperäiset siemenet 17001+709*k; kolme havaintokohorttia 100 %/.985, 30 %/.985, 30 %/.990. Täydellinen jatkuva 48 tehtävän harjoitteluhistoria, ei resetiä. Kausaaliset estot erillisissä koko tilan kopioissa oppiminen lukittuna. Sham, uudelleentallennus ja jatkotoisto, origo/novel task-seed erilliset. Estot vaikuttavat vain sähköiseen signaalinvälitykseen eivätkä muuta synapsipaikkojen painoja/kelpoisuuksia tai opittua alkuperää. Dopamiinilähdestot ovat erillisiä akuutteja kontrollikopioita, eivät uuden oppimissäännön kokeita.
- P4–P6 pidetään ennallaan. Historiallinen oppimisen lukittu vertailu 46/132, P4≥66/132 sekä perhe-, STOP- ja siemenehdot. R4:n estot ovat diagnostiikkaa, eivät tuotantoverkon tai autonomisen oppimisen hyväksyntätestejä. Ei P4–P6-läpäisyväitettä.
- Aiempaa GNCA:n rekurrenttien silmukoiden, R16:n kontribuutiojäljen, R2:n täyden DA-lähde-eston ja GNCA R4.1a:n painojen kausaalisen siirron varmennettua työtä ei tarpeettomasti toistettu. Nyt tutkittiin luonnollisesti opittuja reittejä, niiden vaihekohtaista luottoa ja sähköisen eston vaikutusta.

## 1. Koko harjoittelun synapsihistoria (kaikki 9 900 paikkaa)

18 jatkuvaa harjoitushistoriaa, 91 136 tikkiä, **902 246 400 synapsi-tikkiparia**. Havaintojen pohjalta kaikki e- ja w-päivitykset riippumattomasti FP32/FTZ-toistettu. Kaikki 864 tehtävän lopun w/e-hashit ja 178 200 lopputilan w/e-paria bittitarkasti; 1 728 koulutus/assessment-riviä vastaa arkistoituja R3/R1-viitteitä. Jokainen tikki talletettiin kompaktina raakatilana; itsenäinen replay rekonstruoi painot, ei erillistä koko fysiologian toistoa joka tikille. Rakenne kuvattu `branches/trace/REPORT.md` ja `src/trace_schema.h`.

| Mittari | 100/.985 | 30/.985 | 30/.990 |
|---|---:|---:|---:|
| Merkittävä painomuutos (≥1e-5, mittausraja) |112 779 130|94 247 229|102 624 670|
| Ei lähteen edellisen eikä kohteen nykyistä piikkiä |78,14 %|85,19 %|81,03 %|
| Molemmat piikit |1,68 %|0,90 %|1,42 %|
| Absoluuttinen toteutunut painoliike |80 143,58|13 800,46|36 064,71|
| Yritetty painoliike |298 454,96|20 477,96|61 816,59|
| Positiivisella DA-portilla tapahtunut painoliike |76,95 %|78,48 %|81,76 %|
| Päätösvaiheen painoliike |67 455,83|10 630,21|28 786,78|
| Palautteen aikainen painoliike |12 687,75|3 170,25|7 277,93|
| Uudet 0→ei0 tapahtumat, myös palaavat reitit |177 422|178 528|161 403|
| Vahvistuminen magnitudissa |90 980 195|92 936 102|96 347 706|
| Heikkeneminen magnitudissa |55 754 453|54 693 833|56 491 791|
| Lähtötilan nollista ainakin kerran aktivoituneet /45 726 |44 468|43 599|43 698|
| Näistä lopussa ei-nolla |36 773|33 023|34 723|
| Loppukyllästyminen abs(w)≥2.999 /59 400 |12 774|0|3 881|
| Max clip -tapahtumia |48 957 683|0|6 667 812|

Vahvistuminen/heikkeneminen käyttää abs(w):n muutosta, ei inhiboivan painon etumerkkiä. Merkittävä = analyysin ennakolta määritetty ryhmittely, ei uusi oppimisen tai P4:n kynnys. Paljon muutoksia ilman samanaikaista piikkiä ei itsessään tarkoita haitallista oppimista: vanha kelpoisuusjälki voi olla relevantti. Päätösvaiheen painoliikkeeseen jää myös aikaisempi ulkoinen palaute. Alkuperäisen oppimisen tilaa ei saa luokitella synapsipaikkojen lukumäärän tai painoliikkeen perusteella.

## 2. Yhden tikin täsmällinen paikallinen vastakoe (kaikki paikat, ennalta valittu t%32==0)

Tämä on erillinen juurikoe: 12 täyttä alkuperäistä harjoitusajoa: 100/.985 ja 30/.985; **19 404 000 synapsi-näyteriviä**, 1 960 näytetikkiä. Ennen natiivia askelta kopioitiin neuroni, syöte, kaikkien 20 kanavan aluekentät sekä kaikki painot. Vastaavan kohdehaaran syötesumma laskettiin alkuperäisessä lähdejärjestyksessä, jättäen vain kyseisen sähköisen synapsin pois. Verrattiin todellinen vastaanottavan solun dendriitti, last_current, V ja fired yhden tikin vastakokeeseen. Kaikilla 100 solulla kaikissa näytteissä natiivi rekonstruktio vastasi alkuperäistä bittitarkasti; kaikkien 12 ajon täydellinen loppu-checkpoint vastaa R3:ta. Nollapaino tai ei lähettävää impulssia = välitön vaikutus nolla. Raakaprobi 52 B/rivi, schema `branches/local_credit/RAW_FORMAT.md`. Tämä **ei** ole tulevien tikkien tai tehtävän vaikutussimulaatio.

| Mittari |100/.985|30/.985|
|---|---:|---:|
| Synapsi-näytteet |11 375 100|8 028 900|
| Ei-nollapainon todella välittäneet |1 129 805|382 678|
| Muuttuneet painot näytteissä |4 591 390|4 612 404|
| Toteutunut näytepainoliike ilman synapsin välitystä samana tikkinä |75,21 %|87,82 %|
| Toteutunut näytepainoliike kun vastakokeessa ei eroa last_currentissa |81,36 %|88,50 %|
| Välittäneistä silti nollaero last_currentissa |25,65 %|2,85 %|
| Synapsi mahdollisti kohdepiikin (natiivi1, poistettu0) |1 827|1 116|
| Synapsi esti kohdepiikin (natiivi0, poistettu1) |592|154|
| Erillisiä seed×slot-pareja joissa laukaisuvaikutus nähty |2 031|1 214|
| Loppukyllästyneitä joilla laukaisuvaikutusta ei nähty näytteissä |11 791 /12 774|0|

Oleellista: dendriittien leikkaus ja epälineaarinen somaintegraatio tekevät hyvin vahvastakin sähköisestä reitistä redundantin yksittäisellä tikillä; osa välityksestä ei muuta edes virtaa. Toisaalta näyttö siitä, että synapsi muuttaa virtamuuttujaa, ei osoita tehtävässä hyödyllisyyttä. Nykyinen pitkässä historiassa syntyvä e ja alueellinen DA portittavat painomuutosta riippumatta siitä, pystyykö aktiivinen paino juuri sillä hetkellä vaikuttamaan. Sampled spike effect on alarajaa kuvaava tapahtumalaskuri, ei täydellinen kausaaliluokitus. Kuvassa `delivery/R4_sahkoinen_hermoratakartta.png` vasen on loppupainon kyllästyminen, oikea todellinen yhden tikin sähköinen laukaisuvaikutus.

## 3. Yksittäisten synapsien toiminnallinen kartoitus

204 sähköisesti estettyä paikkaa (96 ositettua ehdokasta, 96 paino/traffic/haara-täsmättyä todellista kontrollireittiä, 12 nollapainokontrollia). Kuusi g100-tilaa, 10 368 lukittua tehtäväarviointiriviä; original ja novel jatkuvana 24 tehtävän streamina. Sham ja alkuperäiset vertailut täsmäävät. Valintaperuste E/I × alkuperäinen nolla/ei-nolla × liikenne × painoluokka, sama dendriitti kaikissa 96 vertailuparissa, mediaani Δabs(w)=0,0037565, lähtöliikenteen mediaaniero 0. 60/192 ei-nollapaikkaa vailla lähdepiikkiä kummassakin testistreamissa, joten näille ei voi yleistää toimettomuutta.

45 ei-nollapaikan esto muutti vähintään yhtä tehtävän lopputulosta. Kolmen inhiboivan synapsin esto paransi molempien aineistojen nettotulosta, kaikki samassa siemenessä 19837. Ei yhtään estoa joka heikensi molempien aineistojen nettotuloksen. Kaksi E-paikkaa, 80→68 (17001, uusi) ja 29→49 (19837, vanha), vaihtoivat vaikutussuuntaa aineistojen välillä. 33 yhden streamin nettovaikutusta, 166 nollanettovaikutusta molemmissa streameissa (154 ei-nollaa ja 12 nollapainokontrollia; joillakin silti muuttuneita yksittäisiä lopputuloksia). **Yhden siemenen kahden streamin tulos ei ole tilastollinen universaalitodiste.** Ei havaittu kestävän tehtävä+aktiivisuusvaikutuksen samanaikaista yksittäistä reittiä tässä otoksessa. Mahdollisia hyödyllisiä reittejä yksittäisissä aineistoissa kyllä; niitä ei voi päätellä pelkästä impulssimäärästä.

| Siemen, reitti (slot) | Alku→loppu w | Eston orig/novel nettopiste | Havainto | Harjoituksen abs Δw kumul. |
|---|---:|---:|---|---:|
| 19837 I42→65 (4222)|−.2703→−.2782|+3/+1|haitallinen näissä streameissa|.02394|
| 19837 I82→86 (8203)|−.1861→−.1873|+1/+1|haitallinen näissä streameissa|.06705|
| 19837 I22→89 (2266)|0→−.03917|+1/+1|uusi haitallinen näissä streameissa|.06009|
| 17001 E80→68 (7988)|0→.01938|+1/−2|tilanneriippuvainen|.07574|
| 19837 E29→49 (2919)|.3260→.3671|−1/+1|tilanneriippuvainen|.18381|
| 20546 E47→4 (4657)|0→3|0/0|aktiivisuus 100k lopun 256 tikissä 3328→2682 (−19,4 %)|3.12478|
| 18419 I12→48 (1235)|−.2746→−.9854|0/0|100k 3845→3849 piikkiä, pieni muutos|1.11037|

20546 E47→4:n palautus 64 tikiksi ei palauttanut heti alkuperäistä määrää (646 vs 832). Tämä osoittaa historian vaikutuksen diagnostiikan jälkeen, ei pysyvää vauriota. 5 seulonnassa eronneelle reitille 100k; muut 199 yksittäisen synapsin kokeet 1k, joten pidempää ei-vaihtumista ei todistettu. Yhtään tilaa ei alkuperäisessä verkossa muutettu. Liitä `delivery/R4_single_credit_join.csv` täydelliseen per-slot-historiaan ja kemiallisiin tapahtumiin. Huomaa, että kaikki kolme haitalliseksi näissä streameissa havaittua olivat **heikkoja tai keskivahvoja**, eivät kyllästyneitä. Hiljaisessa lähtötilassa 19837 ei vielä osoitettu aktiivisuus+suoritus-ongelman ratkaisemista. Kolmen reitin poistamisesta yhdessä ei ole näyttöä, eikä niitä pidä koodata kiinteäksi mustaksi listaksi.

## 4. Ryhmäestot ja tehtävä–spontaaniaktiivisuus-erottelu

84×100 000 neutraalia tikkiä, 12 jatkuvasta harjoittelusta peräisin olevaa lähtötilaa (g100 ja g30), 8 352 tehtäväriviä discovery mukaan lukien. Täsmätyt ryhmät valittiin ennen arviointia, sama lähde, E/I, kyllästymisluokka, per-edge abs(w) ero≤5%; täsmälliset ryhmäkoot, lähtölähdeliikenne, lähes täsmällinen kokonaismassa. Kohdeliikennettä ei täsmätty täydellisesti: g100 nonsat −11,88 %, g30 nonsat −14,19 %, sat −.46 %. Maskit ulkoinen sidecar, painot ja e lukittu ja identtiset. Uusien reittien ja kyllästyneiden laajat maskit ovat vertailuja, eivät massatäsmättyjä, ja suurelta osin päällekkäisiä (9 730/12 774 sat uutta, 27 043 uutta ei-sat, 3 044 sat vanhaa).

| g100 maski | Orig0 | Novel0 | Orig100k | Novel100k | Aktiivinen100k /6 | Estetty paikka /59 400 |
|---|---:|---:|---:|---:|---:|---:|
|Sham|25|40|19|33|4|0|
|Kaikki uudet|47|68|41|62|0|36 773|
|Kaikki kyllästyneet|53|72|53|75|0|12 774|
|Täsm. uudet ei-sat|26|37|20|29|4|2 964|
|Täsm. vanhat ei-sat|25|34|21|27|4|2 964|
|Täsm. uudet sat|25|40|19|33|4|3 039|
|Täsm. vanhat sat|32|48|26|46|4|3 039|

| g30 maski | Orig0 | Novel0 | Orig100k | Novel100k | Aktiivinen100k /6 |
|---|---:|---:|---:|---:|---:|
|Sham|43|63|46|55|1|
|Kaikki uudet|52|63|50|62|0|
|Kaikki sat (tyhjä)|43|63|46|55|1|
|Täsm. uudet ei-sat|45|59|47|55|0|
|Täsm. vanhat ei-sat|44|59|47|53|0|

Tehtävät ratkaistiin /132, lisäksi 12 mahdotonta. Täydellä gainilla mahdottomat STOP orig/novel: sham 3/5, kaikki uudet 5/6, kaikki sat 8/6, täsm. ei-sat 5/5, täsm. sat 3/5. Samalla ratkaistavien STOP orig sham38, kaikki uudet59, kaikki sat55: pelkkä onnistumisten kasvu ei siis osoita parempaa yleistä STOP-erottelua. Matched sat vanha-maskin +7/+8 verrattuna sham, 100k +7/+13 ja aktiivisuus 4/6 säilyi; silti siemen-bootstrap-epävarmuuden välit sisältävät nollan, vaikutus osin yhdestä siemenestä. Sat vertailun massapoikkeama alle .0001 %, ei-sat g100 −.187 %, g30 −.027 %. Täsmäys rajoittuu valikoituun osajoukkoon: 3 039/9 730 sat uutta, 3 039/3 044 sat vanhaa; 2 964/27 043 ei-sat uutta, g30 2 247/33 023 uutta. Ei näyttöä että alun perin nollainen reitti olisi luokkana haitallisempi vanhasta kuin saman massan/lähtöliikenteen vertailu. Tulokset tukevat yhteisen sähköisen kokonaiskuorman vaikutusta ja joissain tiloissa osittain erotettavaa vanhojen sat-reittien roolia. Tämä ei ole vielä varmennettu pysyvä toimiva oppimisratkaisu.

### Heikkojen synapsien yhteisvaikutus

Ennalta määrätty suhteellinen pohjakvartiili johti yllättävästi neljällä kyllästyneellä siemenellä >~2.99 painoihin, joten niitä ei kutsuta absoluuttisesti heikoiksi. Erillinen korjaamaton rinnakkaisdiagnoosi valitsi abs(w)≤.10, neljä reittiä mieluiten samaan kohteeseen/haaraan; 5/6 kelpaavaa siementä, yhteen ei ollut ehdot täyttävää ryhmää. Yksittäiset ja neljän yhteisestot vs täsmätty kontrolli: **ei yhtään muutosta riippumattoman tehtävän valinnassa, onnistumisessa tai STOP:issa**. 4 896 tehtäväriviä sisältäen korjatun toiminto-observerin uudelleenajon, 37×100k neutral. Kaikki absoluuttisen heikon ryhmän 1k maskit samat; silti joidenkin tilojen digesteissä eroa. Kontrollin täsmäys 18419 heikko (massapoikkeama −26,1 %, painotettu lähdeliikenne −63,5 %). Yhdessä voimakkaassa 20546-tilassa neljän reitin ryhmän ei-additiivinen vaikutus aktiivisuuteen: 1k natiivi 15 377 piikkiä, joint15 255, yksittäiset 15 377/15 377/16 088/16 088, joint−sum-contrasti −1 544; täsmätty −709. Ei heikkojen reittien tehtäväratkaisun synergian näyttöä. R16:ssa nähty yksittäinen toiminnanvalinnan ei-additiivisuus säilyy aiempana havaintona; tämän otoksen negatiivinen tulos ei sulje ilmiötä pois.

## 5. Neurokemiallinen syy ja ajoitus

Koko harjoittelussa jokaisen 20 kanavan ennen ulkoista syötettä, fysiologian käyttämä, natiivin hyväksytty vapautus ja diffuusio/vaimennus jäljitettiin. Kaikille reiteille keskimääräinen kanavapoikkeama merkittävillä muutoksilla, dendriitin ja driven arvot, e/DA/kohteen muunnin, pretrace. Aineiston hyväksytty endogeeninen vapautuminen ei ole ehdotettu eikä täysin molekyylikohtaisesti lähteistettävä; kentässä sekoittuvat aiempi ulkoinen ja sisäinen. R3-tilan ja R2:n avulla tiedetään pitkä DA-portin aukioloaika ja nollapaikkojen epäbalanssi. Nyt 36 todellista samatila-ankkuria (positiivisen ja negatiivisen palautteen ja endogeenisen lähettäjän päätöstikin ensimmäinen kohta, kuusi siementä ×2 harjoituskierrosta), 4 arms ×16 tikkiä; 144 kontrolli-ikkunaa, 1 425 600 slot-window-riviä, 22 809 600 tarkkaa paino/e-päivitystestiä, 1 382 400 kemiariviä. Estetään vain kyseisen lähteen uusi DA, ei poisteta vanhaa kenttää, kaikki muut 19 kanavaa säilyvät. Täysin sama lähtötila; natiivin havainnoinnin ON/OFF parity ja kuuden alkuperäisen endpointin exact. Ei pakotettua piikkiä.

| 16 tikin ankkurioperaatio | Natiivi painoliike | Lähde estetty | Uusi 0→ei0 lopussa, natiivi→estetty |
|---|---:|---:|---:|
| Positiivinen ulkoinen palaute |276,14|64,07|10 939→959|
| Negatiivinen ulkoinen palaute |572,10|746,41|6 264→256|
| Endogeeninen DA päätöksen aikana |118,73|116,06|2 154→75|

**Odottamaton:** negatiivisen ulkoisen palautteen aikana natiivi kumulatiivinen positiivinen DA-portti 1 367,86, negatiivinen magnitude 56,68. Negatiivisen pulssin esto → positiivinen 1 994,22 eikä uutta negatiivista gatea näissä ikkunoissa. Negatiivinen palaute voi siis jäädä aiemman positiivisen tason alle eikä portti välttämättä muutu negatiiviseksi; palautteen nimilappu ei ole verkon kemiallinen merkki. Positiivisessa vaiheessa gate+ 893,01 →161,02 ulkoisen estolla, gate−14,61→77,32. Endogeenisen DA:n esto päätösikkunassa vähensi uusia paikkoja 96,5 %, vaikka kokonaisliike pieneni vain 2,25 %. Output→sensorryhmän muodostuma 580→5. Tämä osoittaa oman DA-lähteen kausaalisen vaikutuksen rekrytointiin *näissä todellisissa, lyhyissä ikkunissa*, ei uusi reittien autonomisen tehtäväoppimisen todiste. Samatilan molempien uusien lähteiden esto jätti 918,89/966,97 painoliikkeen, koska aiempi DA/eligibility säilyi. Muun kemian yhteydet ovat sekundaarisia ja havaintopohjaisia; yksittäisten muiden 19 kanavan itsenäisiä vaikutuksia ei tässä lähde-estossa eristetty. Kaikkien kanavien tarkat tilat ja assosiaatiot `branches/chemical/chemistry_associations.csv`.

### Miksi reitti saa krediittiä?

Natiivi `e <- clip(.985*e + (post?.15*pretrace:0) - (pre&&!post?.012:0), -1,1)`; `gate=deltaDA` yli ±.045 kuolleen alueen; `w <- clip(w + alpha*gate*receptorDA*(1+.25*plastic)*e, sign-bound)`. Lähteen piikki historiasta voi kerryttää e:tä, myös nollapaikassa; nykyinen signaalin todellinen dendriittimarginaali tai reitin hyöty tehtävässä ei sisälly yhtälöön. Kun aktiivisuus lisää paikallista endogeenistä DA:ta ja positiivinen gate pysyy auki, aikaisempi ja uudelleen kertyvä e voi vahvistaa laajaa verkkoa; suuri määrä vahvoja reittejä on sähköinen perusta sekä toistuvalle aktiivisuudelle että kyllästyvälle, tehtävän signaaleja peittävälle toiminnalle. Tämä on mallin sisäinen mekanistinen selitys, jota ryhmä- ja lähde-estot tukevat. Vastakkaisten signaalien yhteisvaikutus, dendriittisaturaatio, homeostaasi ja päätöspoolin dynamiikka voivat olla rinnakkaisia mekanismeja. Puuttuu vielä pitkän aikavälin oppimisen kausaalinen vastakoe uudella säätömekanismilla.

Yhdistetyssä taulukossa kolme haitallista I-reittiä sai harjoituksen aikana 530/1 563/1 192 merkittävää päivitystä, joista 478/1 352/1 014 ilman samaan tikkiin osuvaa pre- tai post-piikkiä. Kyllästynyt spontaaniaktiivisuuden E47→4 sai 2 584 merkittävää päivitystä, 2 316 positiivisella DA-portilla, 1 926 ilman pre/post-piikkiä; e:n keskiarvo .0709 ja DA-delta .3242 merkitsevien tapahtumien kohdalla. 32-tikin paikallisnäytteissä ei nähty tämän reitin yksittäistä laukaisuerotusta, mutta 100k-tikin täysi estokoe osoitti toiminnallisen vaikutuksen. Tämä on vahva havainnollinen syy olla sekoittamatta **välitöntä paikallista vaikutusta, pitkän ajan rekurrenttia vaikutusta ja tehtäväkohtaista hyötyä**.

## 6. Riippumaton varmennus uusilla siemenillä ja kolmella kuormalla

Kuusi uutta alkuperäistä verkkoa 93001+709*k, koulutussiemenet 103001+709*k, käyttämättömät tehtäväsiemenet 113001+709*k. 0.75/1/1.25 aistisyötteen kuorma, 100 % ja 30 % gain/.985, 36 jatkuvaa 48 tehtävän uutta harjoitushistoriaa. Uudet tehtävät samojen perheiden eri parametreillä, eivät uusia tehtävätyyppejä. Ei task resettiä. Sama lähde/sign, 5% per-edge painomassa; ennalta valittu 10 suurimman abs(eligibility) perusteella täsmättävää uutta E ja 10 uutta I (20 paria/siemen, ei arviointituloksia valinnassa). 720 paria, yhteismassaero ≤1 %, lähteen alkuperäinen liikenne täsmätty, todellinen myöhempi liikenne saa erota. Sham ja native exact täydet tilat/koko impulssisequenssi. 8 640 tehtävää, 15 749 948 raakaa maskitikkiä, 100k neutrality ja 1k eston poiston jälkeen, välitön ja 100k:n jälkeinen erillinen 24 tehtävän stream. Seuraava taulu antaa 132 ratkaistavan tehtävän onnistumiset (sham/uusi-mask/vanha-mask), aktiiviset 100k /6.

| Gain/kuorma | Välitön | 100k:n jälkeen | Aktiivisuus |
|---|---|---|---|
|100/.75|78/78/78|78/78/78|6/6/6|
|100/1|31/32/31|29/33/33|6/6/6|
|100/1.25|9/9/9|1/1/6|6/6/6|
|30/.75|62/63/58|64/62/62|0/0/0|
|30/1|68/67/68|67/67/67|2/2/2|
|30/1.25|44/46/42|47/49/51|5/5/5|

Pieni korkean jäljen ryhmä ei tuota toistettavaa rekrytointiluokan spesifiä suoritushyötyä. Kuorman vaihtuminen vaikuttaa erittäin voimakkaasti alkuperäiseen spontaanitoimintaan ja tehtävään. Kaikki 20 kemiaa, maskit sidecarina ja alku/lopputilat raakadatassa. Seed+kuorma ei tarkoita 36 eri riippumatonta neuroverkkosiementä.

### Vahvistetun sat-ryhmäehdokkaan erillinen prospektiivinen testi

Samat valmiiksi uudet g100-tilat. Aiempien ryhmäkokeiden perusteella määriteltiin ennen uusien maskiarmien arviointia mahdollisimman suuri lähde/sign/abs-massatäsmätty sat-rekrytoitu vs sat-vanha ryhmä, ei arviointituloksiin perustuvaa reittivalintaa. 18 uutta opittua lähtötilaa (6 siementä ×3 kuormaa), 4 320 tehtävää, 9 797 900 raakaa maskitikkiä, 9 946 maksimaalista matched paria. Lisäksi kaikki sat, ei täsmätty laajamittainen kontrolli. Välitön ja 100k:n jälkeinen tulos järjestyksessä sham/uudet sat/vanhat sat/kaikki sat:

| Kuorma | Välitön /132 | 100k:n jälkeen /132 | Aktiivinen 100k /6 | matched parit / kaikki sat |
|---|---|---|---|---|
|.75|78/80/78/58|78/78/78/71|6/6/6/0|2 604/10 707|
|1|31/33/49/68|29/32/44/67|6/6/6/1|3 787/16 151|
|1.25|9/8/17/59|1/3/19/52|6/6/6/1|3 555/15 273|

Maksimaalisen sat-ryhmän vanhojen reittien esto parantaa kokonaisonnistumisia keskikuormassa +18/+15 ja korkeassa +8/+18 ennen/jälkeen 100k, ilman yhdenkään kuuden aktiivisen tilan sammumista. Pieni kuorma ei vahvistanut samaa hyötyä (laajan sat-eston tehtävätulos jopa heikkenee). Laaja sat-esto sammuu lähes kaikkialla; 1k unmask-jatkon aikana uusia sammuneita tiloja ei käynnistynyt. Tämä on varsinainen riippumaton replikaatio alkuperäisen tilan laajemman vanhan sat-ryhmän mahdollisesta toiminnallisesta vaikutuksesta, ei vielä onnistunut oppimismenetelmä.

**Merkittävä varaus:** nimelliskuormassa ei-triviaali alkuperäisillä uusilla tehtävillä sham/uudet/vanhat/kaikki 6/6/5/6 (60 vaikeampaa), 100k jälkeen5/4/4/7. Korkealla kuormalla 2/2/2/7, 100k jälkeen1/2/3/8. Nimelliskuorman vanha-sat hyöty on triviaaleissa tehtävissä, korkeallakin suurin osa. Ratkaistavien STOP tapaukset vanha-sat maskilla kasvavat 12→25 (kuorma1) sekä17→51 (1.25), 100k jälkeen0→18 ja21→47. Tämä ei ole yleinen kognitiivinen parannus eikä täytä P4-porttia. Todellinen lähtösähköinen lähdeliikenne täsmää, mutta jatkossa reittien käyttäytyminen voi muuttua. Samojen lähtölähteiden ja E/I/massan täsmääminen ei kontrolloi kohdejakaumaa: target-decile count L1 3294/5054/4440 vs parit 2604/3787/3555. Vanhojen ja uusien reittien kohdetyyppi voi osittain selittää eron, joten ei väitetä vanhenemista itsessään kausaaliseksi.

### Ratkaiseva lisäkontrolli: samankaltainen kohdealue

Aiempi epävarmuus kohdejakaumasta johti erilliseen ennen tämän uuden maskin tuloksia lukittuun täsmäprotokollaan samoilla riippumattomilla, jo harjoitelluilla 12 tilalla (kuorma1 ja1.25). Sama lähde, E/I ja sat-massa, **sama kohteen kymmenen neuronin ryhmä**, prefer same dendriitti. Asetelma muuttaa maskien osajoukkoa (ei yksittäisen tekijän puhdas vaihtokoe): maksimaaliset 3 232 ja 3 025 paria, ~85 % edellisestä; 338 ja330 sama haara. Kohteiden painotetun alkuperäisen aktiivisuuden erot vain noin0,51 ja0,36 %. Yksittäistä kohdeneuronia ei pakotettu samaksi (sama lähde+kohde olisi sama slot), eikä haarajakauma täydellinen. Native/empty sham toistettu exact. Ei uutta harjoittelua, ei uutta sattumasiementä tähän kontrolliin.

| Kuorma | Sham / uudet sat / vanhat sat välitön | 100k jälkeen | Aktiivinen 100k /6 | Täsm. abs massa uusi/vanha |
|---|---|---|---|---:|
|1|31/**69**/43|29/**73**/50|6/6/6|9695,9157/9695,9411|
|1.25|9/**57**/21|1/**59**/29|6/6/6|9074,9434/9074,9542|

**Aikaisempi luokkatulkinta kääntyi:** kohdealueen täsmäyksen myötä uusien sat-reittien rajoitettu sähköinen esto auttoi enemmän kuin vanhojen estäminen, vaikka massa ja lähde täsmäsivät. Sama kuusi aktiivitilaa jatkoi vielä 100 000 tikin ajan. Välitön nimelliskuorman keskimääräinen ero sham→uusi +38/132 (+28,8 pp), 100k +44/132 (+33,3 pp). Korkea kuorma +48/+58. Nimelliskuormassa per-siementen välitön sham/uusi/vanha: (8,10,10),(2,3,1),(0,13,11),(14,14,14),(7,15,7),(0,14,0); 100k (13,13,13),(2,4,10),(0,13,13),(14,14,14),(0,15,0),(0,14,0). Korkea välitön: (0,12,0),(4,5,5),(5,3,12),(0,10,4),(0,15,0),(0,12,0), 100k (0,11,0),(1,5,13),(0,8,12),(0,6,4),(0,14,0),(0,15,0). Ei tulokseen perustuvaa reittivalintaa. Uusien sat-reittien *tässä valitussa osajoukossa* havaittiin vahva toiminnallinen haittavaikutus, jonka esto ei tappanut spontaanin aktiivisuuden mittaria. Luokkatulkinta ei kestänyt osajoukon/kohdetyypin muuttumista. Tämä ei yksin todista topologiaa ainoaksi syyksi, mutta kumoaa yleisen säännön että vanhat tai uudet reitit olisivat iän mukaan aina haitallisia.

Vaikeat tehtävät (60) nimelliskuorma sham/uusi/vanha välitön 6/9/5, viive 5/9/4; korkea 2/7/4 ja 1/6/2. Mahdottomat STOP /12 nimelliskuorma2/4/4 ja0/2/2; ratkaistavat STOP /132 12/28/31 ja0/18/12. Korkean kuorman mahdottomat STOP2/5/5 ja2/5/2, ratkaistavat STOP17/48/42 ja21/50/34. **Ei P4-portin läpäisyä** vaikka 69 ja73 ovat numeerisesti yli historiallisen 66 onnistumisen rajan: testiverkko jo oppinut ja lukittu ulkoisella diagnostiikkamaskilla, uusi taskaineisto sekä perhe/STOP-ehdot eivät täyty. Tämä osoittaa osittaista tehtävä–spontaaniaktiivisuus-erottelua, ei lopullista autonomista oppimista. Ei yhtään maskia tuotantoverkkoon. Kontrolli: 2 304 tehtäväriviä, 5 254 036 raakaa maskitikkiä, 6 257 maksimaalista paria. Osajoukon jäsenyys on ratkaiseva: kohdetäsmätyistä uusista reiteistä vain 931/3232 (kuorma1) ja 1025/3025 (1.25) sisältyi aikaisempaan laajempaan uuteen maskiin; vanhoista vastaavasti 3231/3232 ja3022/3025. Siksi tulosta ei voi pitää vain kohdealueen riippumattomana kausaalifaktorina. Todelliset neutral-masked lähtötilan jälkeiset lähdetapahtumat 74,10 vs75,77 M (1) ja68,26 vs69,10 M (1.25).

## 7. Perusteltu ehdotus oppimismekanismin seuraavaksi korjaustutkimukseksi (ei toteutettu)

**Päätavoite on erottaa kemian jatkuva vireyden/rekurrenssin säätö siitä, kuinka synapsin muistiin kirjoitetaan yhden tapahtuman krediitti.** Se, että sama DA-alue ja pitkä e toistuvasti kirjoittavat vahvistusta, ei tarkoita jokaisen toistuvan päivityksen olevan hyödyllinen. Todellinen vaikutus voi olla pieni paikallisesti, myöhäinen, yhteisvaikutteinen tai inhiboiva. Nykyisen R16:n pelkän marginaalin käyttö ei riittänyt: C1 rekrytoi nolla uutta reittiä ja shuffle-budjetti ei ollut suljetun silmukan täsmällinen. R4:n lähde- ja kohdetäsmä osoittavat, ettei edes painon, E/I:n, lähdeaktiivisuuden tai reitin syntyajan perusteella saa valita valmiiksi hyödyllisiä/haitallisia reittejä.

Ehdotan yksittäisiä kontrollihaaroja seuraavassa järjestyksessä, kun researcher hyväksyy:

1. **DA-portin tapahtumalähtöinen kokeellinen muoto.** Erotetaan natiivin 20-kanavaisen kentän hidas toninen taso ja paikallinen positiivinen/negatiivinen muutos vain oppimisportissa (vastaanottajan reseptorilla ja alueen omalla hitaalla lähtötasolla). Ei muutosta neuronin neurokemiallisiin vaikutuksiin, vapautumiseen tai elinkaaren vaiheohjausta. Mitataan erityisesti negatiivinen pulssi kohonneen tonisen DA:n aikana: signaalin lasku ei saa vahingossa jatkaa samaa positiivista krediittiä vain koska taso on vielä yli .045. Vertaa alkuperäiseen ja saman kokonaispainomuutosbudjetin kontrolliin; erillinen nousu- ja laskutapahtuma, endogeeninen ja ulkoinen mukaan luonnollisesti. Ei valmis palkintosääntö ulkoisella tehtävävaiheella. Tapahtumalähtöinen muoto voi puolestaan reagoida kohinaan tai kemia-adaptaatioon, mikä pitää falsifioida ennen hyväksyntää.
2. **Kelpoisuuden kertakäyttöinen tai rajattu konsolidointi** erillisenä kokeena, ei samanaikaisesti ensimmäisen kanssa. Paikallinen e ei saisi vahvistaa samaa tapahtumaa uudelleen tuhansia tikkejä pelkän jatkuvan DA-portin takia. Vertaa natiivin, kuluttavan jäljen ja yhtä suuren toteutuneen E/I ja vahvistus/heikennys-budjetin sham/sekoituksen välillä; varmista, ettei viivästetty hyödyllinen oppiminen tai spontaanin aktiivisuuden ylläpito katoa. Ei automaattista jäljen nollausta tehtävien välillä.
3. **Paikallinen todellisen synapsivaikutuksen ja toiminnallisen kontekstin erottelu.** R16:n marginaalijälkeä ei toisteta sellaisenaan. Katso signeerattua dendriitin marginal contribution -arvoa ja kohteen hitaampaa toimintaa myös silloin, kun piikkiä ei muutu heti. Erottele eksitatorinen/inhiboiva vaikutus; I ei ole automaattisesti haitta. Vertaa yhtä suurta lähipainobudjettia satunnaistettuun kohdistukseen. Älä käytä GNCA:n ulkoista onnistumisluokitusta oppimisen oraakkelina. Hyödynnä analysoitavia piilomuistimuuttujia ja kovien tehtävien riippumatonta arviointia. Vasta testin jälkeen voi päättää, tarvitaanko yhteiskrediittiä heikosta synapsiryhmästä. Tyhjää reittiä ei saa lukita pysyvästi nollaan: erillinen, hyvin pieni kontrolloitu paikallinen tutkimiskrediitti, mahdollinen R16 C-Z -vertailu erillisessä haarassa, ei valmiita hermoratoja. Rekrytointia ei tule edistää ilman reitin omaa myöhempää vaikutusta; eikä poisteta kaikkia uusia reittejä. Tämä on ehdotus vasta testattavaksi, ei uusi biologinen komponentti tässä työssä.
4. **Toiminnallinen tasapaino** vasta edellisten riippumattomien tulosten jälkeen: rajoitettu paikallinen oppimisbudjetti per dendriitti tai vastaanottava solu, kontrollina saman kokonaisbudjetin tasainen jakautuminen. Tarkista ettei vain kaikkia yhteyksiä pienennetä takaisin R3:n hiljaiseen alueeseen. Erota spontaaniaktiivisuuden +100k jatkuminen, aktiivisten neuronien määrä/synkronia, kemia ja tehtävän ei-triviaalit perheet sekä STOP. Uusien ja vanhojen reittien kontrollin tulee sovittaa myös kohdealue ja mahdollisuuksien mukaan haastavat alkuperäisen liikenteen tunnusluvut.

**Varmennus:** samat alkuperäiset 100/9900/20 ja hyväksymisrajat, yksittäisten muuttujien testit ennen yhdistämistä, toteutuneen painomuutosbudjetin täsmäys (myös merkkiluokat) prospektiivisesti, sham bit-exact, uusi verkko- ja taskseed sekä ainakin kuormat .75/1/1.25. P4:n alkuperäinen testi ja kuusi perhettä + STOP-selektiivisyys; vasta läpäisystä P5/P6. Ei mitoita oppimista 69/132 diagnostisen maskituloksen mukaan eikä viritä rajoja jälkikäteen. P4–P6, pysyvä muisti, 100 000 tikin spontaani aktiivisuus ja riippumaton tehtävävaikutus kaikki pidetään erillisinä. Yksittäisen näytteen virtaero, piikki, tilatiiviste tai uusi synapsi ei itsessään ole toiminnallinen muistijälki.

### Vahvistettu, ei vahvistettu, hypoteesi

- Vahvistettu: tarkasti toistettava alkuperäinen oppimisaritmetiikka; pitkä DA/e-merkityksen heikko paikkatarkkuus; akuutti ulkoisen ja endogeenisen DA:n vaikutus reittien muodostumiseen; laajojen reittiryhmien kausaalinen vaikutus aktiivisuuteen ja tehtäväpisteisiin; vastaava riippumaton, rajattu ryhmäesto voi parantaa kokonaisonnistumisia säilyttäen rekurrenssin; maskivalinnan ja kohdetyypin merkitys tulkinnalle. Yksi reitti voi ylläpitää aktiivisuutta ilman havaittua tehtävävaikutusta, kolme heikkoa I-reittiä heikensi tehtäväsuoriutumista yhdessä siemenessä kahdella aineistolla.
- Ei vahvistettu: että kaikki kyllästyminen olisi haitallista tai välttämätöntä rekurrenssille; että kaikki vanhat/uudet/suuret synapsit ovat haitallisia; kaikkien synapsien tehtäväkohtaiset roolit; absoluuttisesti heikkojen reittien synergia tässä otoksessa; uusi autonomisesti oppiva mekanismi, yleinen vaikeiden tehtävien hyöty tai pitkäkestoinen hyödyllinen muistijälki.
- Hypoteesi: tapahtumakohtaisempi ja paikallisesti rajattu synaptinen luotto voi jättää toimivan rekurrentin perustan mutta vähentää yleistä toistovahvistusta. Eri vaikutuspaikat eivät ole biologisen tarkoituksen automaattinen tulkinta. Testattava riippumattomasti.

## 8. Reprodusoitavuus, epäonnistumiset ja aineisto

Kaikki 64 327 R4:ää edeltänyttä tiedostoa SHA256-varmennettu ennen ja jälkeen; tiedostomäärä ennallaan. Uusi tutkimus sijaitsee `~/Ghost_Micro_Lab/Neural_Repair_R4`. Yhteensä 40 608 kirjattua tehtävä- ja kontrolliriviä (sisältää toistot, sham ja discovery; ei riippumattomia otoksia), lisäksi 576 paikallisprobin uudelleenajettua harjoittelutehtävää ja 144 akuuttia kemiaikkunaa. Raakadata säilyy kokonaisena paikallisessa `branches/`-puussa, mukaan lukien epäonnistuneet build- ja polkuvirheet. Lähdepaketti sisältää haaralähteet, protokollat ja ajoskriptit, pienet data-arkistot koosteet ja valitut raakatulos-CSV:t. Täysi per-tick binary ja checkpoint-raakadata jää paikalliselle koneelle matkapuhelimen liitetiedostojen kokorajan vuoksi. Käytä `manifests/r4-files.sha256` kaikkien tiedostojen varmentamiseen. `branches/trace` täysi 91 136 tikin analoginen trace (41 640 B/tikki) ja replay; `branches/local_credit` häviöttömästi pakatut 52 B/slot-sample, `branches/single` valitut reitit, `branches/group` ryhmät ja kontrollit, `branches/weak_groups` korjattu suhteellinen/absoluuttinen koe, `branches/chemical` kaikki akuutit ankkurit ja 20 kanavaa, `branches/validation` kolme riippumatonta kontrolleja sisältävää asetelmaa. V4:n ulkoiset mask/parametrisidecarit eivät ole itsessään native-checkpointin sisällä, ne on säilytettävä yhdessä.

Epäonnistumiset: paikallisprobin ensimmäisessä ajossa väärä suhteellinen referenssipolku (epäonnistunut data säilytetty, uusi vertailu läpäisi exact); ensimmäiset observer-wrapper/prototype build-virheet dokumentoitu haaroissa, korjattiin ennen onnistuneita testejä ilman fysiologian muutosta; koosteessa all-zero sat-laskuri johti KeyErroriin (korjattu); suhteellisen heikon ryhmän kvartiili sisälsi kyllästyneitä, joten absoluuttinen cap lisättiin erillisenä protokollana; toiminto-observerin väärään päivityshetkeen osuva lukema korjattiin ja koko toimintosarja vertailtiin uudelleen; epäonnistunut luokkavaikutuksen yleistys säilytetty ensin lähdemätsättynä ja sitten kohdealue-mätsättynä koesarjana. Yksikään alkuperäinen tiedosto tai opittu tila ei muuttunut. R4.2 (GNCA biologiset mekanismit) ja R17 odottavat. Ei toteutettu uutta oppimismekanismia.
