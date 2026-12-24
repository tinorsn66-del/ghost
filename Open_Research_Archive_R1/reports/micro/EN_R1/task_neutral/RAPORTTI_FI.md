# EN-R1: tehtäväaltistus ilman ulkopuolista kemiallista palautetta

Bazzite, erillinen tutkimushaara, alkuperäinen tila/lähde vain luettu. Sama 100 neuronia, 9 900 paikkaa ja kaikki 20 kanavaa. R5 native/locked nimelliskuorman kuusi parittaista historiaa (12 tilaa). 'Native-historia' on aiemmin oppinut, voimakkaasti saturoitunut; 'locked-historia' on saman siemenen aiemmin lukittu vertailu. Nykyinen l0/l1 erottaa uuden kokeen lukitun/oppivan tilan. Tämä ei ole kylmästä aloituksesta tehty koulutus.

### Menettely
72 päähaaraa = 12 historiaa × 2 oppimistilaa × (native, all, AEA-only), jokaisessa 48 jatkuvaa alkuperäistä tehtävää; 360 leave-one-out (LOO) haaraa = 12 × 2 × 15, jokaisessa ensimmäiset 24 alkuperäistä tehtävää. AEA ainoa yksittäismoduuli; kaikki muut olivat mukana all-haarassa. NEUTRAL-käski ei anna ulkoista onnistumis-/epäonnistumiskemikaalia: jokaisen tickin ympärillä assert pulse==0; learning asetetaan eksplisiittisesti begin_task jälkeen. Normaali aisti-, konteksti-, kontaktisyöte ja päätöspoolin kohina säilytetty. Ei väitettä että tämä olisi aistiärsykkeetöntä spontaania toimintaa. Jokaisen tehtävän digest ja tick ketjutettu; EN-tick sama kuin verkon ajantasainen tick-ero. Loppuarvioit erillisillä klooneilla lukittuina, pre/post novel sama kullekin siemenelle (261701+709*k); assessment ei muuta alkuperäistä etenemistä. LOO verrattu all-haaran ensimmäiseen 24 tehtävään, ei koko 48:n tulokseen. 
24 mask0-verrokkia, 163 508 tickiä, täysi native/observer-tilabittien ja tehtäväprosessin yhtäläisyys joka tickillä. Kaikki 432 varsinaista ajoa läpäisivät checkpoint/EN-parin tallennus-, tiiviste- ja yhden seuraavan tickin jatkoverifioinnin. Lukitussa oppimisessa painot ja eligibility-identtiset, toteutunut L1 nolla. Chem ledger jokaiselle kanavalle kenttävirhe <1e-5. Kokeellinen ENState on oma sivutiedosto, ei väitetä olevansa yksi kannettava hyväksytty uusi codec.

### Tulokset
| aiempi historia | uusi learning | haara | train /288 | novel pre /144 | novel post /144 | novel 1k /144 | novel 10k /144 | L1 toteutunut | saturoituneet slots |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| native | 0 | native | 38 | 17 |16|16|16|0|13800|
| native | 0 | all |102|42|49|52|58|0|13800|
| native | 0 | AEA |38|17|16|16|16|0|13800|
| native | 1 | native |38|17|16|16|16|2487.51|17008|
| native | 1 | all |111|42|50|55|58|1489.67|16308|
| native | 1 | AEA |38|17|16|16|16|2487.51|17008|
| locked | 0 | native |148|42|48|48|46|0|0|
| locked | 0 | all |160|56|51|54|57|0|0|
| locked | 0 | AEA |151|42|46|47|47|0|0|
| locked | 1 | native |157|42|56|48|47|4234.28|0|
| locked | 1 | all |160|56|65|61|58|2774.35|0|
| locked | 1 | AEA |160|42|55|52|48|4241.85|0|

144 arviointitehtävästä 12 mahdottomia, joten suorat menestysnimittäjät sisältävät tämän nollamenestyksen (normaalien P-porttien nimittäjä ei muuttunut). Aiemmin saturoituneella all-haara train, learning0: 72 yksittäistä uutta onnistumista ja 8 menetettyä, netto+64; learning1: 79 ja6, +73. Lukitun oppimisen onnistuminen osoittaa akuuttia dynamiikkaeroa, ei oppimisen todistetta. Pre-arviossa jo +25 novel aiemmin saturoituneella, joten ennen-jälkeen vertailu ei eristä oppimista. Lisäksi useimmat novel-menestykset triviaaleja: native-historia l1 all44/72 trivial vs native12; block5 vs0, bounce easy1 vs4, balance ja precision nolla; impossible STOP2/12 vs0. Locked-historia l1 all novel65 vs56, trivial54 vs46, balance nolla, impossible STOP5/12 vs8/12. Ei P4–P6 läpäisyväitettä, ei hyväksymisrajan muutosta. Yhteismoduuli voi parantaa vaurioituneen tilan käytöstä ilman että korjaa saturoituneita painoja.

### 20 kanavaa
Kaikissa 6/6 aiemmin locked-historiassa all-haarassa jokainen 20 aineesta vapautui hyväksytyn ledger-tapahtuman mielessä, sekä l0 että l1. Native-saturoituneissa AEA yksin 0/6 molemmilla, sama kaikki hermotilan digestit kuin mask0; all-haarassa 1/6 AEA, peptidejä 3–4/6, MEL5–6/6, muut kanavat 6/6. AEA vapautuminen on siis tila- ja ärsykeriippuvaista, ei pakotettu. Locked-historia l1 all AEA 105925 tapahtumaa /8.69713 hyväksyttyä kenttämassaa; native l1 all223 /0.00524499. ADO native l1 all 2 237 179 tapahtumaa /3871.77, locked l1 all 2 180 965 /1892.08. Eri syntymekanismien tapahtumamäärät eivät ole vertailukelpoisia biologisia molekyylimääriä.
Jokaisen lähteen tapahtumat 130×20 riveillä `sources-training.csv` (0..99 neuroni, 100..129 paikallinen neuroendokriininen alue), täysi ledger hash-varmennettu train checkpointista; `first_events.csv` lähde/kanava/tick/fired/rate/Ca/dendriitti/adaptaatio/pitoisuus/annos. Native debit paikallisesti ja hyväksytty kenttäsumma erikseen, ei samastettu clippingin vuoksi. `chem.csv` kaikki20 kenttä, reseptori, reserve, precursor, tuotanto, diffuusio, hävikki, tapahtumat. Ensimmäisen tickin suhteelliset ajat koko kuuden siemenen minimi: AEA aiemmin locked 0, native all1184; MEL2049 molemmissa. Nämä ovat simulaation tickejä eivät biologisesti kalibroituja aikoja.

### Leave-one-out (24 tehtävää, /144 per 6 siementä)
Native-historiassa all ilman ADO: netto−20 (l0),−26(l1); ilman CORT−7,−11. Kaikki ilman PRL: +28,+16; ilman GLY +11,+6; ilman HT5 +11,+6. AEA poisto 0,0. Aiemmin lukituilla kaikki 15 yksittäisiä puuttuvia mekanismeja netto välillä −4…+3. Eroja ei voi tulkita yleishyödyllisyysluetteloksi: yhteisvaikutus, historia ja toiminnan muuttama kemia, ei massa- tai aktiivisuusmatch, useita vertailuja, ei erillistä holdout-siementen testiä. PRL/ADO/CORT ovat jatkohypoteeseja, ei syytä muuttaa nyt.

### Tiedostot
`summary.json` 432 haaran aggregaatit, kaikki 20 kanavaa, 432 lähdeledgerit, train-vertailut ja per-haara mittarit; `aggregate-full.log` taulukot. `results/` raw tehtävä, lähde, synapsi, neuroni, dendriitti, kemia ja checkpointit; `parity/` 24 kontrollilokia. `engine/` erillinen kopio integroidusta koodista ja harness, `run.sh`, `run_loo.sh`, `analyze.py`. 100k post-training lukittu jatko native/all päähaaroista erikseen `retention/`.

### 100 000 tickin jatko
Kaikki 48 native/all päähaaraa jatkettu 10k checkpointista vielä 90k tickiä, lukittu paino ja eligibility täsmälleen muuttumaton, EN-tiiviste ja parity palautuksessa tarkistettu.

| History/learning/arm | novel success /144 | STOP | mahdottomat STOP /12 | active last256 /6 |
|---|---:|---:|---:|---:|
|locked-l0-all|46|67|6|0|
|locked-l0-native|51|68|6|0|
|locked-l1-all|62|54|4|0|
|locked-l1-native|55|65|6|0|
|native-l0-all|59|9|0|6|
|native-l0-native|16|0|0|6|
|native-l1-all|72|12|2|6|
|native-l1-native|16|0|0|6|

Retentiota arvioidaan samassa jatkuvassa fysiologisessa tilassa ilman painomuutos- ja ulkopuolisia kemiapalautteita. Tämä ei erottele opittua muistisisältöä kemiallisesta/dynaamisesta tilasta.
