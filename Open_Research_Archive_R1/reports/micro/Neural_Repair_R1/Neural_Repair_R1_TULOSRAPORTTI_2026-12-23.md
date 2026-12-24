# Micro Ghost – Neural Repair R1
**23.12.2026 • paikallinen Bazzite • erilliset korjaukset ja tutkimushaarat**

## Päätulos

Varmistetut ohjelmointivirheet korjattiin erillisessä kehityskopiossa. Korjaukset eivät muuttaneet normaalia laskentaa, vanhoja opittuja tiloja tai alkuperäisten tehtävien tuloksia. Muut korjausvaihtoehdot testattiin yksittäin. **Yksikään oppimista muuttava vaihtoehto ei läpäissyt P4:ää.** Ydintä ei hyväksytä tuotantoon eikä R4.2/R17 aloiteta.

Merkittävin uusi tutkimustulos on dopamiinin vahvistusajan rajaamisen vaikutus: 12 774 kyllästyneestä synapsista nollaan ja 25→51 onnistumiseen, mutta edelleen liian heikko itsenäinen oppiminen. Kyseessä on ulkoisesti ajoitettu kausaalinen kontrollikoe, ei ratkaisuksi hyväksytty uusi oppimisjärjestelmä. Tulokset tukevat näkemystä, että plastisuus vahvistaa vahvasti myös vanhaa aktiivisuutta silloin, kun kemiallinen vahvistussignaali jatkuu. Pelkkä palautteen aikaisen uuden jäljen estäminen ei auttanut.

## 1. Varmistetut korjaukset – hyväksytty korjauskandidaatti, ei tuotantolupa

| Kohde | Korjaus ja riippumaton näyttö |
|---|---|
| Oppinut/lukittu | R4.1a l=0 FULL, l=1 LOCKED. Korjattu `locked` otsikko/analysaattorit, alkuperäinen data rivikohtaisesti sama. Aiemman dominanssipäätelmän korjaus säilyy. |
| Kyllästymismittari | R15 `abs(w)>=2.999`, natiivi raja ±3. 396 alkuperäisen tilakokeen toisto: vanha summa 952068, uusi 129275 (summattuja havaintoja, ei uniikkeja synapseja). Kaikki muut mittarit, kemian ja impulssien raakadata täsmälleen samat. |
| Estetty synapsi | R16 reittimaskin q/oracle ei sisällä estettyä siirtoa. Uutta e/z-krediittiä ei muodosteta, painon konsolidointi estetty maskin aikana; vanhat jäljet vanhenevat ilman nollausta. 8 natiivia synapsiparitestiä: paino 0.5 pysyy, uusi jälki nolla; 2000 maskitonta 100 neuronin tikkiä kaikkien 4 säännön yli täsmälleen samat. Yhdessä uuden R16-tallentimen kanssa 1152 vanhan estotestin riviä ja reittilaskentaa täsmälleen samat. R15:n puhtaasti sähköinen S1-protokolla ei muutu. |
| Tilavalidointi | Natiivin checkpointin maailman, hermoston ja ohjaustilan semanttiset hyväksymisehdot tarkennettu. 144 suoraa tarkoituksellista epäkelvon arvon hylkäystestiä. 18 aiempaa tilaa palautuivat, 2084 jatkotikkiä vastasivat alkuperäistä tilaa tavu tavulta (vain skeema-/aikaleimaleveys muunnettu). |
| Interventioajastin | 64-bittinen takaraja, tarkistettu ajoitus ja tallennettu täsmälleen jatkuvan 64-bittisen tikin mukaisesti. 18 yli 2^32 kellotestin aktivointi/päättyminen ja 18 epäkelvon keston hylkäystä läpäisty. |

**Tallennusformaatit:** R4.1-korjaus kirjoittaa v4:n, lukee alkuperäisen R15 kausaalisen v1:n ja R4.1 v2:n. R16 v3 → erillinen v5 ja kaikki ylimääräiset kelpoisuus-/RNG-tilat säilyvät. R15 learning v2/header1 on eri tiedostomuoto, johon ei tehty automaattista muunnosta. Aiempi alkuperäinen lukija ja kaikki tallenteet säilytetään. Ei pakotettua näennäisyhteensopivuutta tai tietojen hävittämistä.

Yhdistetty Stage1 vain näistä korjauksista: 864 alkuperäistä kurssiriviä (6×2×72) täsmälleen identtiset historiallisten oikeiden tulosten kanssa, samat 25/132 oppineessa ja 46/132 lukitussa. Uusi 288 tehtävän arviointiaineisto identtisistä harjoittelun päätepisteistä 40/132 ja 66/132. R16-oppija ja R4.1-OFF pysyvät erillisinä moottoreina ja skeemoina. Raportointikomponentit erillisiä työkaluja, eivät vaikuta fysiikkaan.

## 2–3. Numeeriset ja säätöjärjestelmän korjausvaihtoehdot

Alla on **oppiva FULL / painolukittu LOCKED**, kumpikin 132 ratkaisukelpoista tehtävää. Uusi arviointi alkaa alkuperäisen harjoittelun c1 päätepisteen täydestä kopiosta ja käyttää eri tehtävä-RNG:tä 81001+709*k; oppimista ei jatketa arvioinnissa eikä verkkoa nollata. Historiallinen LOCKED 46/132 säilyy P4:n vertailuna; samaan mekanismiin lukittu vertailu lisäksi.

| Eristetty vaihtoehto | Alkuperäinen FULL / LOCKED | Uusi FULL / LOCKED | Päätös |
|---|---:|---:|---|
| Native OFF / Stage1 |25 / 46|40 / 66|Varmistettu pariteetti, ei P4|
| Refraktaarin numeerinen neutral-deadband |26 / 46|38 / 66|Ei yhdistetä|
| FP32 jäämän nollaus vain pysähtyneessä vaimenemisessa |25 / 46|40 / 66|Ei yhdistetä|
| Homeostaattinen FP32 kertymän kompensaatio |24 / 47|38 / 65|Ei yhdistetä|
| DA V1: uusi e-jälki estetty palautteen aikana |23 / 46|33 / 66|Hylätty|
| DA V2: konsolidointi vain palautteen aikana |51 / 46|58 / 66|Kiinnostava kausaalinen kontrolli, ei yhdistetä|
| I-painon etumerkin/magnitudin käännös |27 / 46|51 / 66|Ei yhdistetä|
| Reseptorin säätösuunnan eriyttäminen |31 / 44|40 / 68|Ei yhdistetä|
| Hävikin kirjaus (observer) |25 / 46|40 / 66|Valinnainen mittaus, bittitarkka|
| Osuussuhteinen varantovähennys |25 / 46|40 / 66|Kontrolloitu vaihtoehto, ei osoitettua tarvetta normaaleissa kokeissa|
| Päätöspoolin satunnaisosa ×0.5 |44 / 56|50 / 68|Ei yhdistetä|
| Satunnaisosa ×0.25 |42 / 53|44 / 61|Ei yhdistetä|
| Satunnaisosa ×0 |18 / 53|14 / 55|Hylätty|

**P4**: kaikki kokeelliset FULL-haarat epäonnistuivat. V2 ainoastaan STOP-erotusehto läpäisi, ei kokonaisparannus +15pp (vaatisi vähintään66/132), perhekohtainen50%, tarpeeksi STOP mahdottomissa tai vähintään4/6 siemenen +10pp parannus. Numeerisen lisäkohortin 27001+709*k tulokset myös raportoitu, kaikki epäonnistumiset säilyvät. Emme valinneet kombinatorisesti mekanismeja tulosten mukaan. P5/P6 eivät ole läpäisty, eikä tutkimus etene niihin.

### Mitkä ilmiöt olivat yllättävimpiä?

- **Painojen kyllästyminen 12774→0 DA V2:lla.** Painomuutosbudjetti 77704→9682, alkuperäinen piikkiaktiivisuus 14.03→6.30/askel, WAIT398→24, aikakatkaisut56→14. Silti uusi aineisto 58/132, lukittu 66/132. Ero voi liittyä aikarajauksen lisäksi vähentyneeseen kokonaispäivitysbudjettiin; tarkka syy ei vielä erotu. V1:n pelkkä uuden e-jäljen tukahdutus palautteen aikana päinvastoin lisäsi kyllästymistä 13853:een. Erityisen tärkeää: 1000 neutraalin tikin aikana kahdessa täysin impulssittomassa tilassa painot muuttuivat L1 15.932/32.201, vanhan jäljen ja kemian portti oli edelleen auki. Tämä ei edellytä uusia piikkejä. Ulkoisen palautteen ja endogeenisen DA:n osuudet eivät ole varmistuneet.
- **FP32:n korjaus toimi aritmeettisesti, ei oppimisen ratkaisuna.** Kaikki 40 kanavan ±.05 jäämät hävisivät tasan nollaan 100k tikissä. Neljän pienimmän rekurrentin ryhmän rytmi 5→6 muuttui sekä refraktaari- että decay-korjauksella; varsinaisen verkon kuudessa historiatilassa käytännön rytmit ennallaan. Home-kompensaatio säilytti 100 pienen kynnysmuutoksen kertymän, mutta lisäsi tila-arvon ja uuden kokeellisen checkpoint-formaatin. Pienet numeeriset artefaktit todellisia, eivät yksin selitä P4-ongelmaa.
- **Inhiboivan magnitudin kääntö on matemaattisesti johdonmukainen, mutta ei yleinen korjaus.** Sama e/gate, sama jännite ja E-päivitys yksikkötestissä, vain I-päivityksen suunta muuttuu. Oppivassa verkossa alkuperäiset ei-triviaalit −2 onnistumista; STOP-solvable 38→62/132. Tämä ei osoita korjauksen hyödyllisyyttä yleisesti.
- **Kemian varantovähennys:** neljän yhtäaikaisen solun tarkoituksellisessa ylivuodossa .03999996→.00999999, kenttään päätyy .00999999, 20/20 kanavaa tarkistus. Mutta normaalin OFF-kurssin kaikkien 864 tehtävän aikana ei todettu yhtään pre-clamp ylivuotoa. Observer ja suhteutettu variantti olivat tehtävissä, heldoutissa ja kuuden 10k spontaanin kokeen tiloissa täsmälleen samat. Varantovirhe ei siis selitä aiempaa huonoa oppimista tässä aineistossa. Reseptorivasteen säätösuunta paikallisesti kääntyi odotetusti, mutta alkuperäinen pieni suoritusparannus ei toistunut uudessa aineistossa. Valinnainen hävikkimittaus hyödyllinen, fysiikan muutos ei hyväksytty.
- **Satunnaissyötteen poistaminen lisäsi spontaanisti aktiiviseksi jääneiden tilojen määrän 4/6→5/6 (uudessa aineistossa6/6), mutta tehtävät romahtivat.** Puolikas satunnaisosa vähentää tie-tilanteita 66→6 ja lisää triviaaleja onnistumisia; vaikeampien tehtävien alkuperäinen pistemäärä pysyy 6/60. Uudessa aineistossa vaikeiden tehtävien tulos 2→1. Ilmiö ei ole näyttö tahdosta tai itsenäisestä oppimisesta. Spontaani hermostoaktiivisuus ei automaattisesti vastaa toiminnallista informaatiota.

## 4. Testauksen kattavuus

- 1–3 solun yksikkö- ja ryhmätestit (tarvittaessa suuremman testiverkon muut reitit hiljennetty) jokaisen fysikaalisen/oppimiseen vaikuttavan vaihtoehdon mekanismikohtaisissa kokeissa. Synapsin maski, E/I, kunnon kemiallisen ylivuodon, kompensaation ja kynnysten testit. Yksittäiset raportointi- ja tallennuskorjaukset eivät muuta neuroniyhtälöitä; niille kohdennetut tarkistus- ja pariteettitestit.
- 100 neuronia, 9900 synapsipaikkaa, 20 kanavaa kaikissa varsinaisissa kurssikokeissa. Aiempi R01–R4 verkkojen tutkimus ei menetetty. Stage3 kokeet ja numeeriset koehaarojen raakadata laskee yhteensä 21888 tehtäväsuoritusta (sisältää identtiset sham/kontrollit ja riippumattoman lisäkohortin). Yhdistetyssä Stage1 1152 kokonaista tehtävää (kurssi+uusi), lisäksi 1152 R16 reittikoeriviä. Erillinen säilyvyyskoe 1728 tehtävää, kaksi oppimistilaa ×6 siementä ×3 viivettä ×2 aineistoa ×24 tehtävää. Tulokset eivät ole 25920 riippumatonta neuroverkkopopulaatiota; kontrollit ja kopiot toistuvat tarkoituksella.
- **Pitkän tilan säilyvyys**: 6 historiallista tilaa, 10k neutraalia tikkiä, 1000 jatkotikkiä lähtötilan/kirjatun checkpointin täsmällisessä vertailussa kummallakin vertailu- ja Stage1-korjatulla moottorilla. Kaikki 600 välinäytettä fyysisestä digestistä ja kaikista 20 kentästä identtiset. Neljä aktiivista siementä säilyivät, kaksi hiljaisempaa tuottivat vain6/9 impulssia; W/E muuttumaton lukossa. Tämä on tilajatkuvuuden, ei muistisisällön, näyttöä.
- **Muistijäljen toiminnallinen säilyvyysdiagnostiikka**: sama oppinut harjoituskierroksen päätepiste kolmessa jatkuvassa kopiossa. Neutraali 0,1000,10000 tikkiä, oppiminen lukittu; sitten sama arviointi tai uusi tehtäväaineisto. Ei nollausta. Painot ja eligibility identtiset koko lukitun kokeen, testitallenteet täsmäpalautuvat.

| Viive | FULL alkuperäinen | FULL uusi | LOCKED alkuperäinen | LOCKED uusi |
|---:|---:|---:|---:|---:|
| 0 |25 |40 |46 |66 |
| 1000 |21 |34 |49 |64 |
| 10000 |20 |35 |50 |66 |

Pitkän viiveen jälkeen oppineen verkon kokonaisnäyttö heikkenee, ei toiminnallisen jatkuvan muistin paranemista. Ei-triviaalit FULL alkuperäiset pysyvät 6/60, uudet 2→1→2/60. Tämä on erillinen säilyvyysdiagnostiikka, **ei P6-hyväksyntä**, koska P4 puuttuu. Tätä ei voi tulkita yhdeksi yksittäiseksi muistisynapsin kausaaliseksi vaikutukseksi.

### Laskentanopeus, muisti (vain Stage1 hyväksytty yhdistelmä vs alkuperäinen OFF)

| BC-250 paikallinen, 6×3×5000 | Native | Stage1 korjattu |
|---|---:|---:|
| Lukittu, mediaani µs/tikki |20.751|20.878|
| Oppiva, mediaani µs/tikki |70.639|73.565|
| Fysiologinen `scale_state_bytes` |186000 B|186000 B|
| Scratch |14220 B|14220 B|
| Täydellinen checkpoint |182110 B|182114 B|

Ei uutta laskennan raskasta mekanismia: ero 0.61%/4.14%, yksittäisen erillisen ajanoton taustakuorma ja lämpötila voivat selittää eroa; fysiologinen ja oppimiskoodi bit-identtinen Stage1:n OFF-moottorissa. Ainoastaan 4 tavun skeemaero. Refraktaari/decay/E/I/DA/varanto/noise ovat erillisiä kokeita; niiden per-variantti suorituskykymediaaneja ei mitattu tässä yhteisessä benchmarkissa eikä väitetä vastaaviksi. Home-kompensaatio lisää 4 tavua/neuroni loogista residual-tilaa; fyysinen struct-kohdistus riippuu kääntäjästä.

## Suositukseni seuraavaan vaiheeseen

En vaihtaisi solun fysiikkaa vielä. Tehdään seuraavaksi **sisäisesti ajoitettu, annoskontrolloitu plastisuuden tutkimus**, jossa ulkoista tehtävän vaihetta ei käytetä päättämään, saako synapsi oppia. Näin erotamme vanhan jäljen konsolidoinnin, impulssin aikana muodostuvan uuden jäljen, DA:n annoksen ja vaikutuksen myöhempiin tehtäviin. Verrataan saman kokonaispainomuutosbudjetin kontrolleja ja erillistä spontaanin oppimisen kontrollia. Tarkistetaan, eikö hyödyllinen synapsiryhmä häviä marginaaliin ja eikö I/E-tasapaino mene rajoittimelle. Ei nyt uutta mekanismia tai oppimissääntöä automaattisesti.

**Varmennetut korjaukset säilytetään omassa korjauskandidaatissa, kokeelliset vaihtoehdot omissa haaroissaan.** Alkuperäinen verkko koskematon. R4.2 ja R17 odottavat käyttäjän arviointia.

## Toimitus

Paikallinen `~/Ghost_Micro_Lab/Neural_Repair_R1/` sisältää seuraavat:
- `accepted/` hyväksyttyjen ohjelmointikorjausten koodi ja rakentamis-/ajamisohjeet; `branches/` erilliset tutkimusvariantit ja tarkat diff-tiedostot, testiajurit, raakadata, checkpointit ja epäonnistuneet välivaiheet.
- `delivery/Neural_Repair_R1_source.zip`: lähdekoodipaketti, testit, variantit, muutosluettelo ja raportit.
- `delivery/Neural_Repair_R1_task_data.zip`: tehtävätason CSV-raakatulokset, yhteenvedot ja olennaiset testilokit; mobiilissa avattava pienempi osa täydestä raaka-aineistosta.
- `delivery/Neural_Repair_R1_full_raw_local.tar.zst`: paikallinen täysikokoinen koe- ja tiladata-arkisto, mukaan lukien impulssimaskit, tarkat tilakopiot, välivaiheet ja lähdekohtaiset manifestit. Vanhat alkuperäiset tiedostot eivät ole uusia siirrettäviä koetiloja; muutama historiallisia tiedostoja osoittava symlink säilytetään linkkinä ja alkuperäiset ovat edelleen omalla koneella.
- `manifests/`: ennen/jälkeen tarkistussummat. **33 944 alkuperäistä tiedostoa, jokainen SHA256 OK, tiedostomäärä täsmää.** Ei uusia asennuksia, ei pilvitietokoneen simulaatiota. Aiemmin auditissa puuttuvat ASan-runtime-kirjastot eivät asentuneet tässäkään tutkimuksessa. Uuden korjauksen testit kohdennettuja; ei kattavaa muistiturvallisuustodistusta.

## Muutosluettelo

1. Corrected checkpoint/timer code: accepted/engine/src/r15_causal_driver.c, accepted/r16/src/r16_driver.c; diff branches/confirmed/patches. Kaikki lähde- ja tilaversioerot eksplisiittisiä.
2. Mask credits: accepted/r16/src/route_kernel.c, diff branches/mask_credit/repair.patch, unit/replay. Normaali R16-kernel ei muuttunut.
3. Reporting: accepted/reporting r15_chem_timing.c, dominance.c ja analysointiskriptit, diff accepted/reporting/*.diff. Vain mittareiden etiketit ja rajamääritelmä.
4. Experimental patch sets: branches/numerics/patches; branches/da_timing/{kernel.patch,driver.patch}; branches/inhibition/changes.diff; branches/chemistry/{receptor.patch,release_and_observer.patch,course_observer.patch}; branches/interface/patches/{driver-noise.diff,course-noise.diff}. Näitä ei otettu accepted-ytimeen.
5. Integraatiotestit: integration/{run_courses.sh,run_heldout.sh,run_continuity.sh,run_r16.sh,run_retention.sh,compare.py}; kaikki tulosdata `integration/logs/`. Numeriikan, DA- ja juuren testiajureiden ensimmäisten virheiden lokit jätetty näkyviin.

## Tekniset osa-aluekohtaiset liitteet


---

# Stage1 confirmed repair: semantic checkpoint validation and 64-bit timer
Only native task driver serialization methods and intervention wrapper changed; no neural kernel, chemistry, learning rule, task parameters or acceptance thresholds. R4.1 baseline source all other files exact. Native R16 separate driver retains all R16 extra state.
- Schema compatibility: original R15 causal/header1 payload1 and native R4.1/header2 payload2 migrate to R4.1 repair/header4 payload4. Old uint32 deadline expanded to uint64 zero-extended. Original R15 learning has header1 payload2, separate schema not accepted by R4.1 reader; no silent loss. R16 historical header1 payload3 migrates only to R16 header2 payload5, including rule/prediction/RPE/kappa/RNG/zero-probes/9900 trace fields. Cross-schema conversions deliberately not supported. New formats append four timer high bytes at original timer position; old formats remain read-only.
- valid15 calls semantic validation only on save/load. Validates bounded task/world coordinates/velocities, kind-specific positive step/goal, contact/outcome flags, bounded scenery/noise/gain, trace/score bookkeeping, known transmitter and chemistry masks, boolean previous firing, finite scratch, valid control type/source/slot. Existing topology/chemistry/cell/calcium validations unchanged. Checked scheduler guards duration addition; active test uses native uint64 clock. Expired old deadlines remain expired. Timing behavior unchanged for previously valid values. The repair does not infer a lost historical wrapped deadline.
- Final run: all six historical causal R15 v1 starts, six R4.1 v2 dynamic states with nonzero calcium, six R16 v3 states. Original and patched native reference compiled separately. Each migrated full snapshot reloaded exactly, and actual task continuation full encoded states compared directly (legacy projection removes four timer high bytes and restores old schema lane only). All 18 comparisons passed at every continuation tick including scratch, task state and native R16 extras. 18 positive large-clock timer save/load and before/at-expiry check passed; 18 non-representable duration rejected without mutation. 8 direct benign invalid-semantic assignments per state rejected. Original input hashes unchanged. No malformed-file security/stress tests run.
- Source paths src/r15_causal_driver.c and src_r16/r16_driver.c. Exact patches patches/r41-codec-timer.patch, patches/r16-codec-timer.patch. Native R16 other copied historical drivers not repaired, use only native r16_driver.c for v3→v5. Reproducible ./run.sh compiles native baseline and repaired engines and produces new dated log dir. Earlier run before final tightening preserved; final logs/codec-20261223-085502-1330218.


---

# Stage1 R16 masked route repair
Audit mask marginal two-line repair extended to enforce the user's explicit no-new-credit rule. Original R16 route_kernel.c copied to route_kernel_original.c. Fixed route_kernel.c excludes blocked edges both from candidate contribution and exact oracle. In the plasticity loop blocked edges skip new eligibility and consolidation; previous e decays .985 (legacy .94) and C1/C1R/C-Z z decays .90, no reset, locked learning remains locked. R15's separate pure electrical S1 is untouched. No unchecked new network size. Eight direct native controlled pair tests rules0–3 with zero and nonzero prior e/z pass, blocked weight .5 always, new e/z0, existing traces decay. 4×500 ticks of 100/9900 unmasked original/fixed exact states and full R16 extras. `run.sh`, `test.c`, logs/test.log, repair.patch. Repaired kernel plus repaired native R16 checkpoint driver integrated in accepted/r16; 12 original learned boundary states, 1152 historical route probe lines and counts exactly match all original CSVs in locked assessment. No new behavior claim.


---

# Neural Repair R1 — independent numerical repairs: diagnostic only
Local Bazzite. Three separate source patches relative to R4.1 engine in patches/{refractory,decay,home}.diff; no combinations. OFF primary original native baseline, 100 cells, 9900 signed slots, 20 chemicals, original tick/time units, no task rules or learning edits. Group mask condition added only to separately built test kernel, excluded from patches. No original files changed. Protocol and independent holdout protocol fixed before results.
 
## Mechanistic verification
- REFRACTORY: symmetric |net RECOVERY|≤1e-6 assign3 (outside unchanged native truncation). Direct current native one-neuron threshold tests (20 chemical channels ×9 small signed deviations) verify assigned vs native. Net small can represent genuine chemistry cancellation; not a generally justified neutral tolerance. Rhythm5→6 all four refined groups, sustained. Full historical periods4/20/4/5 and two silent preserved; one original full-network mask divergence observed seed19128 tick1428; no other full net mask differences.
- DECAY: when a native decay step produces exactly same FP32 concentration, while prior value != baseline, set exact baseline. Applied identically in all scalar/reference/optimized/causal field decay implementations **after diffusion**. This changes a finite-precision fixed point, not mathematical exponential decay; also acts when true but tiny physical residue could exist. From ±0.05 of baseline, all 40/40 channel/sign cases exactly baseline after100k ticks; native 0/40 exact. END + residual3.21865e−6 removed. All six full-network spike masks identical throughout10k vs native, but four refined groups change period5→6 (first divergent mask tick7) and sustain; independent confirmation of residue sensitivity.
- HOME: add float threshold_error to each cell, double intermediate for exact sum of last rounded threshold plus error and native FP32 increment; rounded threshold still used for firing, error retained, zero at clamp. Version3 checkpoint includes error; old v1/v2 imports zero, full compatibility only forward import, not export to older format. Independent byte parser removes exactly 100 new residual lanes and verifies imported historical initial payload matches native v2 (10/10). Native repeated rate error +1e−5 => nominal threshold increment +2.5001e−7 lost even after100 ticks; repaired threshold −49.9999733 residual −1.7015e−6, combined effective movement ≈+2.5e−5. All 10 autonomous impulse trajectories exactly identical throughout tests; no evidence of improved tasks. Added 4 bytes/cell logical residual, physical struct alignment depends compiler.
- Single-neuron tests actual source, all valid. Native and renamed copied kernels compile without FMA; network/driver tests use BN_FTZ; standalone single probe does not set FTZ explicitly (all tested deltas and residual magnitudes far above subnormal range). Raw scalar data logs/run-*/single-*.csv. Field and mask dynamics CSV and checkpoints retained.
 
## Complete task assessments
| cohort / policy | native FULL/LOCKED | refractory | decay | home |
|---|---:|---:|---:|---:|
| original seeds 17001+709*k | 25/46 | 26/46 | 25/46 | 24/47 |
| independent fresh cohort 27001+709*k, full continuous train + assessment | 45/57 | 44/57 | 44/57 | 45/57 |
| cloned original cycle1 boundary, assessment RNG81001+709*k | 40/66 | 38/66 | 40/66 | 38/65 |
Numbers are successes out of132 solvable tasks per FULL or LOCKED history. All assessment cycles themselves locked. 96 continuous 72-task courses (6912 tasks), 48 cloned 24-task holdouts (1152 tasks), total8064. No reset inside any course. Clone changes seed metadata only at preserved posttraining cycle1 boundary; no restarting neuronal state. 24 per course comprises22 solvable,2 impossible. Original P4 historical locked46/132 and threshold≥66 unchanged; every original FULL variant fails all 5 criteria including families, impossible STOP, gap, seed robustness. Original impossible STOP native/ref/decay/home 3/5/3/5 of12; solvable STOP38/39/38/40 of132. Holdout comparison uses descriptive relative contrast to same heldout native LOCKED cohort and retains historical fixed count threshold for transparency; no reapproval/new acceptance gates. Holdout FULL also fails; locked66 is not learned-arm pass. Complete family rates and paired matched contrasts in summary.json.
 
## Verification and limitations
Native original course 864 task rows exactly match R14 archive for outcome, spikes, start/end ticks/digests. Ten native historical autonomous endpoint payloads exactly match prior R2/R3's v1 (after v2 facilitation append removal). Every dynamics checkpoint at start/mid/end with16-tick restore/replay, no weight/eligibility change; all task-course selected decision/feedback and boundary restore checks pass; locked weights unchanged. Clone start/mid/end exact, weights and eligibility unchanged, no resets. Header v3 initial restore failed because v3 payload was written with header2; preserved failed checkpoint and first-run.failed.log, fixed generator/reader/writer version tags, reran home only; independent payload import and all subsequent restores pass. No tests or acceptance changed. 
**Recommendation:** no numerical repair promoted into combined production candidate. Each addresses a specific numerical behavior on isolated tests, but no reproducible improvement on original and heldout tasks; refractory and decay change autonomous refined rhythms, home introduces new checkpoint state. Keep as inspectable diagnostic alternatives; do not conclude current poor learning originates primarily in these issues. No R4.2/R17 or other mechanism attempted.
 
Reproduce generate.py, bash run.sh (full batch), bash holdout.sh (base folder in script points to recorded run; change only path to rerun), python3 analyze.py, verify_import.py. Raw runs, exact scripted patch diffs, source files, SHA256SUMS.


---

# Neural Repair R1 dopamine timing: no acceptance
See PROTOCOL.md, kernel.patch, driver.patch, failed run retained in FAILURES.md. Native pair/group and chemical-phase controls pass. 36 model courses ×96 tasks =3456, including two locked assessments cloned from same continuous end-training state. V0 exact historical 864 task rows; all variant locked rows incl holdout exact V0. Full checkpoint restoration and next tick parity at sampled decision/feedback states. Entire 2379-file raw manifest verified. Checkpoints retain v2 format, immutable executable choice stored via binary SHA sidecar; restoration requires correct variant executable (not a universal self-describing variant format).

| learning arm | original 132 | heldout 132 | end-training saturated >=2.999 | training L1 | original spikes/tick |
|---|---:|---:|---:|---:|---:|
| native |25|40|12774|77704|14.03|
| V1 suppress feedback eligibility increments |23|33|13853|69535|14.30|
| V2 consolidate only feedback phase |51|58|0|9682|6.30|
| locked all variants |46|66|0|0|4.16|

V1 all five P4 fail; V2 all except STOP gap fail. V2 original +3.79pp vs locked, 95% seed bootstrap [0,7.58]; heldout −6.06pp, [−17.42,3.03]. No task-family robustness, balance precision and hard bounce zero. V2 clearly prevents saturation in this schedule, and reduces WAIT398→24, timeouts56→14, but not robust learning. V1 suppression alone does not address excessive consolidation. Effective total update budget differs, no causal proof for phase specificity vs gain reduction. V2 is an experimental control, not an acceptable autonomous mechanism: it disables all consolidation outside the environment's feedback phase, including endogenous chemical signals.

36 separate 1000-tick no input/no external pulse tests from identical historical OFF fully-trained epoch1 checkpoints. V0/V1 exact all values including digest; V2 locked also exact. Native/V1 two silent seeds 17001/19837 produced zero new spikes but weight L1 drift15.932/32.201, gate active6944/10361 region-ticks. Four active seeds weight L1 drift318.666/350.933/36.275/36.327. V2 all six no weight changes, with trace activity preserved in active copies. Residual DA may include previous task feedback, cannot infer purely endogenous DA causality; silent drift confirms old eligibility + remaining chemical gate can modify weights without contemporaneous firing. V2 blocks this by phase, not selective biologically local memory management. Clean spontaneous scale_reset trials all silent across variants, no change; don't claim active spontaneous memory from those tests.

The isolated result supports further testing of chemical consolidation temporal/dose control while preserving autonomous learning, not combining with other candidate fixes now. No P4 changes, P5/P6 blocked, no originals changed.


---

# Neural Repair R1 phase3 – inhibitory sign-only magnitude reinforcement

## Decision: technically verified, do not accept as general learning correction
Compared native CREDIT signed-weight update to candidate magnitude update for inhibitory edges only. Native w'=clip(w+Δ,−3,0) vs candidate u=-w, w'=-clip(u+Δ,0,3), Δ=.035·gate·gain·e. Excitatory rule unchanged exactly, presynaptic/post synaptic trace unchanged, inhibitory eligibility remains the native signed temporal activity trace (not inhibitory contribution or task causal credit). Both kernels CREDIT and causal CREDIT patched; R4.1 engine facilitation OFF. Negative gate reverses update. At mathematical zero, the explicit negative-of-magnitude expression may persist IEEE negative zero rather than positive zero; numeric values and valid sign are identical, but a digest can distinguish signs. No claims of identical candidate learning trajectories. Do not mix checkpoint binaries across arms; immutable provenance source.sha256 and final manifest.

### Controls and raw validation
- Local Bazzite, 100 neurons, 9900 signed slots, 20 channels, native FP32/FTZ; all original files unchanged, baseline source manifest verifies. No changes to threshold, neuron count, feedback, eligibility, spontaneous activity, or structural scheme.
- Unit six combinations of positive/negative/zero DA and positive/negative prior eligibility, two E/I test edges each. Exact E weight, E/I eligibility, full cell/field/drive digest, current, and spike flags on the same initial state. I deltas mirrored to float rounding. At positive gate/+elig, I w goes more negative in candidate, toward zero native; at negative gate opposite. Both boundaries 0/−3 verified clipping and movement away in allowed direction. Raw unit/controls logs.
- Physical inhibitory counterfactual: native two connected cells + same-branch excitatory control source. Input sweep 0..12 by .25 across receiver branches. At one tested threshold point, inhibitory source prevents spike, simultaneous equal excitation restores it; every other physical group row identical in native/candidate with learning locked. Thus suppression intrinsically may help or harm depending required downstream output; no objective/task label sent to neuron. This does not establish that reinforcing the inhibitory edge is globally helpful.
- Six historical Map states x1000 neutral ticks locked; all 6006 digest/spike rows exactly equal, original spontaneous dynamics preserved. Causal SHAM vs native dispatch exact one-step from 12 representative learning/locked decision states per rule.
- 24 runs × 96 tasks = 2304 task copies. Original six seeds, each with native trained, candidate trained, native locked, candidate locked. All 864 native original course task rows match original R14 outcomes/ticks/spikes and start/end digests; 576 pairs of locked task rows (original+holdout) identical excluding rule label. All continual task start/end hashes/ticks exact, weights and eligibility invariant across locked assessment. Intermediate checkpoints before decisions and each cycle boundary reload exactly, independent next-tick continuation exact. No network resets between tasks. Separate heldout cycle2 clone from cycle1 boundary uses RNG81001+709*k; original cycle2 unaffected. Raw holdout.csv seed column denotes *network* seed, not RNG seed; actual RNG seed verified against loaded v2 checkpoint metadata and regenerated task, separate holdout-labelled.csv displays both. All original and holdout tasks retain same difficulty schedule, independent random task realization only.
- Initial build failed because harness unit() conflicted with legacy RNG function; rejected log retained, renamed harness method without modifying engine. Compiler legacy main warning inherited. No failed run discarded; all 24 completed.

## Fixed P4 outcome
| Assessment | native learning | magnitude learning | matched locked |
|---|---:|---:|---:|
| Original solvable successes | 25/132 | 27/132 | 46/132 |
| Original nontrivial successes | 6/60 | 4/60 | separately available raw |
| Holdout solvable successes | 40/132 | 51/132 | 66/132 |
| Holdout nontrivial successes | 2/60 | 3/60 | separately available raw |
| Original impossible STOP | 3/12 | 6/12 | see raw |
| Original solvable STOP | 38/132 | 62/132 | see raw |
| Holdout impossible STOP | 5/12 | 7/12 | see raw |
| Holdout solvable STOP | 25/132 | 39/132 | see raw |

Original magnitude -14.39 percentage points vs locked; holdout -11.36 pp. Original success gains 8/losses6 paired; 37 outcome changes including impossible. Holdout gained17/lost6, 55 outcome changes. Native->candidate original trivial success19→23, block3→3, bounce_easy3→1, all other families zero. Holdout trivial38→48, block2→3, every other family zero. Thus gain concentrated trivial tasks. Original **all P4 gates failed**, holdout only stop-gap passes (impossible 7/12=58.33% narrowly below unchanged60%). No P5/P6 claim.

Training duration and spike activity changed: native 36,656 ticks /453,260 spikes (12.36/tick), candidate 30,288 /347,172 (11.46/tick). Per-task endpoint L1 sum excitatory 66188.22→77805.98, inhibitory 11516.05→18834.71; these are net per-task absolute changes, not actual cumulative per-tick update budgets. Counts of edge-task changes toward stronger inhibition 196242→249757; weaker 130956→122383. No matched-budget claim: same instantaneous update magnitude at equal state, but changed closed-loop learning causes different drive, spikes, chemistry and future eligibility. Mean absolute field deviation at training task endpoints .05080→.05622, max .79908 both. Increased inhibitory magnitude changes did not produce reliable problem solving. No basis to select magnitude rule from task score alone.

## Recommendation
Keep sign correction as isolated experimental branch, not a universal biological correction. Positive reward alone does not distinguish necessary inhibition from collateral or counterproductive suppression, and current eligibility is temporal correlation. Next work should separately examine inhibitory contribution localization with relief/disinhibition, local activity homeostasis, and causal co-operation under matched learning budgets, retaining native/control. No automatic merging of this branch into accepted repair.

## Artifacts
PROTOCOL.md includes approved pre-run holdout amendment; changes.diff is exact source change relative to immutable OFF baseline. driver.c, controls.c, verify.c, build.sh, run.sh and evaluate.py are reproducible harnesses; logs/batch-*/ contains every raw task row and checkpoint, evaluation JSON, labelled holdout table. Source and final hashes verify. No R4.2/R17 or original edits.


---

# Neural Repair R1 phase 3 chemistry — independent variants
Completed on Bazzite. Three arms: observer-only, receptor activity sign variant, and proportional reserve debit on actual native field overflow. No combined variants. All OFF only. Original 100 neurons, 9900 synapse slots, 20 channels, six seeds, same continuous 48 training tasks then 24 locked assessment tasks per seed; no network resets. Held-out separate clone after cycle1 boundary, task seed81001+709*k only; no learning on heldout or original assessment. Original five P4 acceptance criteria retained. Full source and patches relative frozen baseline, raw data, checkpoints. No historical original modification.

## Controls
36/36 original course runs, 36/36 heldout, 18 spontaneous runs 10k locked ticks, and three all-20 native single-neuron and four-cell control panels pass technical checks. Observer only exact full CSV and every checkpoint byte vs R4.1 original OFF FULL/LOCKED 12 cases. Release variant exact CSV and every original/heldout checkpoint byte vs observer all 12 cases; spontaneous final checkpoints also byte identical 6/6. Reference and optimized bitwise modulation, receiver and isolated release matched in all 40 +/- channel cases each variant. Course check saves and restores complete states and tests continuation equality. Spontaneous checkpoints saved, restored and one-tick continuation verified. Actual holdout boundary physiology hash unchanged by seed switch; test state not reused by original run. Build emitted inherited warnings and unused diagnostic helper; no compile or simulation failure.

## Results (unchanged course and separate holdout)
| Arm | FULL original /132 | LOCKED original /132 | FULL holdout /132 | LOCKED holdout /132 |
|---|---:|---:|---:|---:|
| Observer |25|46|40|66|
| Receptor |31|44|40|68|
| Reserve debit |25|46|40|66|

All five locked P4 gates fail in all FULL arms. Original receptor slight improvement over baseline FULL +6 tasks (4.55pp), but -15 vs historical locked, -13 vs matched locked. No heldout gain over FULL observer; heldout deficit vs matched locked 28 tasks. Impossible STOP original FULL observer 3/12, receptor4/12, reserve3/12; locked observer10/12, receptor8/12, reserve10/12. Summary.json contains family, individual seed, bootstrap, gate and matched comparisons. No P5/P6/R17 pass. Not evidence of better learning.

## Release accounting
Original course total native proposed debit FULL 8253.618820, accepted field 8253.619034, LOCKED 3362.204557 and accepted 3362.204550. Actual native pre-clamp field >1 events = 0 across all 20 channels, six FULL+LOCKED seeds in all arms. Small summed discrepancy is floating-point, not overflow. External pulse clipping separate, unchanged. Thus reserve loss on aggregated overflow does not explain observed OFF saturation/collapse under this course. In synthetic test forcing four cells in one region firing with each channel in turn at old field .99 and unit reserve, observer native debit .0399999619 vs accepted .00999999046, missing .0299999714. Release variant debit .00999999046 exactly equal accepted for DA example; every channel balance verified tolerance1e-6. Correction only if raw accumulated field >1: proposal and accepted aggregate computed in double, scale actual native each-cell debit by accepted/proposed, write proportional reserve; field and ordering unchanged. Post-clamp rounding can retain tiny residual. Observer tracks original proposed, accepted, actual debit, overflow and event count, no state writes. Ratios do not modify unsaturated release; no silent normalization. Limit solver explicitly to <=100 cells/30 regions. Standalone legacy BNNetwork bn_step release aggregation not patched; repair is in both actual scalable native credit/reference and causal kernel dispatch. For eventual general deployment expand scratch storage and test broader scales/packed or alternate precision explicitly. Do not equate dimensionless reserve with physical mass without specifying units. Recommend retain independent diagnostic/accounting repair only if intended conservation; not a learning fix.

## Receptor
Only activity offset changed. Negative sign for channels with negative nominal positive-deviation direct firing-margin coefficient 3*(EXC−INH)−6*THRESH; positive remain native. No concentration-dependent receptor-base change, thresholds, weights, recovery, release rule or emitter change. For high GABA above baseline, cloned rate-low/high receptor deltas native −2.247095e−5/−3.445148e−5; repaired −2.551079e−5/−1.353025e−5. Relative direction now lowers inhibitory receptor for low activity while threshold unchanged. Positive-deviation coefficient not true instantaneous functional derivative; negative ligand deviation, nonlinear clipping, recovery/refractory and indirect feedback may reverse interpretation. No universal receptor sign claim. Four historically active plus two nearly silent seeds retained; spontaneous spike totals observer [6,220205,149500,139380,9,91570]; receptor [6,220205,149500,139382,9,91566]. Minor change in two active seeds; physiological digests differ. Reject as general learning correction: early original gain not replicated heldout, no acceptance gates pass. Further sign-specific mechanism needs experimentally motivated and separately predeclared test, no combining with other repairs to find favorable outcome.

## Files
PROTOCOL.md, receptor.patch, release_and_observer.patch, course_observer.patch, source patch.py and src; build.sh/run.sh/unit.sh/holdout.sh; raw logs/ unit panels/course task+chemistry CSV, exact full checkpoints and heldout outputs; summary.json, results.sha256. Observer and repair guarded by compile macros, isolated from preserved baseline. No P4 threshold changed, no code written to original sources.


---

# Neural Repair R1 interface branch
Stage1 reporting-only fixes kept separate from Stage3 noise diagnostic. Local Bazzite, original R4.1 engine OFF baseline copied in ../.. baseline. Primary log name in directory listing, exact SHA manifest. No original files edited. No new learned answer, no R17.

## Stage1 corrected reporting
- R15 r15_chem_timing.c saturation count changed from abs(weight)>=.999f to >=2.999f (weights clipped ±3). Patch `patches/chem-report.diff`. Executed both versions against original seed0 Map initial (all 66 arms identical except allowed metric, both zero); then corrected executable replayed **all six original task_14_start checkpoints** for 396 historical arms. Old summed counts952068, corrected129275 (summed across arms, not unique slots). Per-seed old/new: 0/0,421170/58804,213032/34381,184325/5815,0/0,133541/30275. Every other metrics field incl final physical hashes and all raw chemical/impulse CSV bytes match historical originals. All input hashes verified. Pure reporting correction; no rewrites to existing experiments.
- Dominance original l flag is locked, 0 FULL and1 LOCKED. Source, analyzer and pool-analysis patches rename field/variable `learned` to `locked` in corrected copies (see patches), and corrected source compiled with exact shared engine. Both prior neutral/evoked results reheadered into separate CSV files: all original data rows byte-identical; corrected analyzers fully rerun, exact sham scores/raw masks/checkpoint comparisons passed. Raw masks and checkpoint files read through local symlinks to originals; manifests hash dereferenced contents. Existing prior report corrections explained in Full_Neural_Source_Code_Audit_R1/branches/interface/REPORT.md. No behavioral modification.

## Stage3: reduce only the random component of decision drive
Four independent variants of copied R4.1 OFF engine. Macro MOTOR_NOISE_SCALE default1.0; .5, .25, 0.0 alternatives. Fixed .35 motor drive remains; same random draws consumed, sensory geometry, context IDs, score/feedback/learning and cardinality (100/9900/20) unchanged. Patches driver-noise.diff and course-noise.diff. SIX original seeds × FULL/LOCKED continuous course per variant; exact two-cycle training followed by locked cycle2 primary. Secondary fork same cycle1 complete state and novel task RNG 81001+709*k only, retaining initial neural seed and no resets. Historical assessment includes repeated trivia; novel geometry may retain some trivial identity, no independent generalization claim.

|Noise scale|Original FULL /132|Original LOCKED /132|Novel FULL /132|Novel LOCKED /132|Nontrivial FULL original /60|Nontrivial FULL novel /60|
|---|---:|---:|---:|---:|---:|---:|
|1.00|25|46|40|66|6|2|
|0.50|44|56|50|68|6|1|
|0.25|42|53|44|61|5|2|
|0.00|18|53|14|55|6|2|

Every variant **fails original locked P4**, none beats matched same-mode locked. No family gains enough; 0.5 noise raises total performance primarily repeated trivials; novel nontrivial falls 2→1. Lower ties do not mean learning. Original FULL first-window ties 66/144→6/144 half→28 quarter→98 zero; zero below two votes97/144 (96 novel). Zero removes many actions despite retained .35 drive. Relative to exact same original states, separate fixed single-window diagnostic (same seven task indices as audit, six seeds) first-winner changed 14/42 half,15/42 quarter,31/42 zero; WAIT7 baseline→12/11/30; total spikes9434→8403/7702/6925. Identical initial native physical hashes across all 42×4; this supplemental test was executed after course results but subset fixed from prior audit, not a new approval gate.

Spontaneous 512 zero-input ticks after final copied endpoints, all learning locked, per64-bin presence in last256. FULL original sustained 4/6 for 1,.5,.25 and5/6 at zero; FULL novel sustained4/6 for 1,.5,.25,6/6 zero. All LOCKED endpoints 0/6 across all. Total FULL spontaneous spikes baseline original32504, half17389, quarter16480, zero17944 (novel32501/17365/16492/18485). Notable zero can increase number of persistent states while collapsing actions; spontaneous activity neither task success nor meaningful memory. No conclusion of long-term stability from only512 ticks.

Verification: 4608 total continuous tasks,519816 task ticks, raw masks per tick, independent vote replay and exact physiological chain; all 864 native historical tasks compared exactly to prior outcome, spikes, start/end tick & physical digest.48 initial+4 endpoint checkpoints per case =240 checkpoints, each exact decode and continuation16 ticks at task boundaries/1 tick at initial; novel fork chain exact and all locked weight changes zero. Separate spontaneous diagnostic copies only. No original code/state mutation. 
Recommendation: do not integrate a lower noise scale as a successful learning repair yet; 0.5 is a defensible separate candidate for reducing artificial drive while testing further, but nontrivial and matched-locked failure remains. Keep default1.0 for parity. Stage1 reporting-only corrections are supported and safe to integrate separately.
