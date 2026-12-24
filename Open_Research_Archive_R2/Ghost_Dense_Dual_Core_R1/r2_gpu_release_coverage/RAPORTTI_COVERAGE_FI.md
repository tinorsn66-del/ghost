# GPU FIRST R2 – EN missing-eight natural release coverage
**Kaikki 16 valittua arkistoitua aidon ensivapautuksen ankkuria läpäisivät cell/native/EN-osavaiheet bytewise exact CPU/Vulkan.** Kahdeksalla aiemmin vapautumatta jääneellä kanavalla on nyt myös positiivinen todellinen vapautusmäärä. Tavoitteen 20/20 kanavasta nonzero acceptance todettu yhdessä R2:n 12/20-kohortin ja tämän 8-kanavaisen täydennyskokeen kanssa. Tämä ei tarkoita 20 aineen kaikkia yhteisvaikutuksia samanaikaisesti, biologista realismia, täyttä tikkiä/oppimista tai suuren koon hyväksyntää.

## Protokolla ja aineisto 
EN_R1/causal_network/registry.csv: jokaiselle kanavalle 7,8,9,10,11,13,14,18 ja alkuperäiselle learning lukittu0/oppiva1 erikseen ensimmäinen löydetty positiivinen hyväksytty vapautus, järjestetty seedidx, start_state, case, valid pre.bin/pre.en. Valinta kirjattu ennen uuden kokeen tuloksia. Kaikki 16 löytyivät. Lähteet ovat alkuperäiset first-release ennen tikkiä snapshotit (100/9900/800/20/30), yksittäiskanavamaskit (1<<channel), sham mode0:n alkuperäinen native release, ei muiden kemiallisten kanavien keinotekoista lisäämistä. Muut alkuperäisen causal.csv:n lesion/omission kontrollit säilytetty alkuperäisinä provenssitietoina, **niitä ei suoritettu tässä**, estojen vaikutusta ei sekoitettu sham-tuloksiin. Nauhoitus en_events=NULL kuten alkuperäinen sham. Ei ulkoista ärsykettä, pakotettua impulssia tai kemiallista palkkiota. L0/l1 parit osittain samojen juurien samankaltaisia tiloja, ei 16 täysin riippumatonta neuroverkkoa.

Käytettiin aiemmin bittitarkkaa GPU CELL-shaderia, native release-shaderia, EN+FP64 ledger shaderia, jonka ainoa lähdemuutos maskin validointi EN_ALL→valid single-channel subset. Kaavat, 20 kanavan natiivi kenttä, lähde- ja aluesynkronia, reseptori/painot/kelpoisuus-tilat ennallaan. CPU alkuperäiset exact C funktiot ja GPU RNE/FTZ integer division. Kaikki resurssiportit läpi, ei suurta allokointia. Cell vaihe → native release → EN + diffusion/decay, jokainen vaihe testattu erillisenä, ei oppimisen W/E-päivitystä tässä. 

## Todellinen tulos
16× cell stage 61720 B, native ja EN stage 335692 B, kaikki CPU/GPU output bytewise identical. Täysi ENState final FNV64 täsmää myös aiemmin arkistoidun alkuperäisen sham en_hash:n kanssa 16/16, eikä vain kahden uusimman portin keskinäistä vertailua. 
| Puuttunut aine | L0 lähdekohtainen hyväksytty määrä | L1 määrä |
|---|---:|---:|
| END |0,00000503659248|0,000742718577|
| AEA |0,000178813934|0,000178813934|
| ENK |0,00184251368|0,00184251368|
| OXT |0,000066369772|0,000066369772|
| AVP |0,000531286|0,000531286|
| SP |0,0010945797|0,0010945797|
| DYN |0,00026626885|0,00026626885|
| ORX |0,00044171512|0,00044171512|

Lähdekohtainen hyväksytty määrä = kyseinen ENLedger.source_mass increment F64, vertailtu tarkasti arkistoidun kyseisen source+channel sham float32 arvon bit patterniin: 16/16 exact. Myös koko kanavan accepted-all-sources double täsmää arkistoituun sham-lukuun 16/16 ja valitun alueen lopullinen field_after FP32 bit pattern 16/16. EN tick/ledger/reserves/first flags kaikki exact arkistoitua sham-state hashia vastaan. Tämä vahvistaa aidot vapautukset eikä ainoastaan state-lanen tasoja.

## Reseptori, aluekenttä ja hävikit 
coverage_results.csv sisältää jokaisen ankkurin valitun lähdeneuronin reseptorin ennen cell_step ja sen jälkeen, native ja EN release aluepitoisuuden, diffuusion jälkeisen sekä vaimentuneen kentän. Reseptori mitataan ennen juuri tämän tikin uutta releasea: mahdollinen reseptorimuutos EI ole osoitus uuden release-tapahtuman välittömästä kausaliteetista; seuraavan tikin yhteisvaste vaatii erillistä synkronista jatkokokeilua. Kentän muutokset ja archived field_after varmennettu.
Pyydetty vs hyväksytty massa raportoidaan erikseen, samoin native cap_loss delta, target kanavan region-at-cap count/max. Ero ei automaattisesti osoita pitoisuuden kyllästymistä, koska EN grant myös korjaa FP32 pyöristyksen askelta; hyväksytyn annoksen erotus ja kentän absoluuttinen 1-raja erotettu. summary.json sisältää yhteenvetoluvut. Yhden kanavan maski tarkoittaa, ettei kaikkien 20 EN kanavan aktiivisia yhteisvaikutuksia yhdessä hetkessä kokeiltu; native kemia ja muuttumattomat 20 reseptoria edelleen mukana. Aiemman 8 all20-mask -juuren 12 kanavan positiivinen tapahtuma ei yksin osoita kaikkien reittien kausaalista yhteisvaikutusta. Tuleva tutkimus: parit/ryhmät samasta identtisestä tilasta, muutetaan vain hyväksytty lähteen kontrolli erillisissä kopioissa ja verrataan viivästettyä reseptorian/field/learning-vasteita, ei pakoteta kemikaalitasoja.
 
## Seuraava portti
Käyttäjän hyväksymä järjestys: all20 positive release nyt osoitettu eri testiehdoin, FP64 ledger exact nykyisissä aidoissa ankkureissa; seuraavaksi **synaptisen plastisuuden ja oppimisen osavaihe** todellisella post cell+EN tilalla, natiivi mod_plastic, pretrace, gate+gain, E/I ja .035/.985, ei snapshot-approksimaatiota. Sitten koko tikki yhdistettynä samaan GPU-järjestykseen, CPU reference 1000 ja100000 tikkiä vasta edeltävien porttien jälkeen, täydellinen tilapalautus, GPU-memory-role/scaling gates ja serial EN optimointi vain exact comparatorin jälkeen. Ei uutta 250m topologiaa, ei FP16 eikä ROCm.
