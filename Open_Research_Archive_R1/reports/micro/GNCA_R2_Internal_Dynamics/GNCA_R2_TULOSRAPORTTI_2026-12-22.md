# GNCA R2 — Internal Dynamics

Paikallinen Bazzite, 22.12.2026. researcher hyväksyi GNCA R2:n tutkimuksen klo 23:22. Kaikki kokeet erillisistä täydellisistä tilakopioista, alkuperäinen 100 neuronin ja 9 900 suunnatun synapsipaikan fysiologia sekä 20 kemiallista kanavaa säilytetty. R15/R16/GNCA R1:n lähteet ja tilat eivät muutu. Ei R17-toteutusta eikä oppimissääntöjen tai hyväksymisrajojen muutoksia.

## 1. Kuusi historiallista tilaa: rekurrentin toiminnan riippuvuus

Kuusi alkuperäistä Map-{0..5}-all start -checkpointia, painot ja kelpoisuusjäljet lukittuina, 10 000 tikkiä ilman ulkoista syötettä tai uutta palkkiopulssia. Jokainen 60 000 kontrollitikkiä tarkistettiin täyttä kanonista tilaa vasten; maskiton/sham vertailu täsmäsi. Alkuperäisestä tilasta erilliset 64 tikin kaikkien 9 900 reitin katkaisu ja 64 tikin palautus. Ei tilaresettiä reittejä palautettaessa.

| Siemen | Neutraali 10k piikit | Kontrolli 0–63 | Katkaisu 0–63 | Kontrolli 64–127 | Katkaisuhaarassa 64–127 |
|---|---:|---:|---:|---:|---:|
| 17001 | 6 | 6 | 5 | 0 | 0 |
| 17710 | 220 205 | 1 491 | 65 | 1 458 | 0 |
| 18419 | 149 500 | 957 | 32 | 957 | 0 |
| 19128 | 139 380 | 1152 | 39 | 1153 | 0 |
| 19837 | 9 | 9 | 6 | 0 | 0 |
| 20546 | 91 570 | 917 | 26 | 915 | 0 |

Neljä tilaa ylläpiti toimintaa 10 000 tikkiä; kaksi (17001, 19837) lakkasivat laukeamasta luonnollisesti 2./3. tikillä. Kaikkien reittien katkaisu sammutti neljän aktiivisen tilan jäljellä olevan toiminnan; palautus ei käynnistänyt sitä seuraavan 64 tikin aikana. Kahden luonnostaan sammuvan tilan hiljaisuus ei osoita katkaisun kausaalista vaikutusta. Nämä ovat aiemmin opittuja verkon tiloja ja historia voi sisältää aiempia ulkoisia palautepulsseja.

## 2. Sisäiset silmukat, periodi, entropia ja synkronisaatio

Viimeisten 4 096 tikin 100-bitin laukaisumaskit, tarkempi toistumisen alkamisen tarkistus koko 10 000 tikin ajossa:

| Siemen | Aktiivisia neuroneita | Piikkiä/tikki | Maskin vaihejakso | H(mask), bittiä | H(seuraava\|edellinen), bittiä | Keskimääräinen pari-φ |
|---|---:|---:|---:|---:|---:|---:|
| 17001 | 0 | 0 | hiljainen | 0 | 0 | ei määriteltävissä |
| 17710 | 88 | 22,000 | 4 tikkiä | 2,000 | 0 | +0,00488 |
| 18419 | 60 | 14,950 | 20 tikkiä | 2,722 | 0,649 | −0,00885 |
| 19128 | 54 | 13,500 | 4 tikkiä | 2,000 | 0 | −0,00256 |
| 19837 | 0 | 0 | hiljainen | 0 | 0 | ei määriteltävissä |
| 20546 | 43 | 8,598 | 5 tikkiä | 2,322 | 0 | +0,31205 |

Täsmällinen jakso jatkui siemenessä 17710 t 331…10000 (9 670 tikkiä), 18419 t 1…10000, 19128 t 1705…10000 (8 296 tikkiä), 20546 t 1635…10000 (8 366 tikkiä). 17710:n yhden 4-tikkisen jakson piikkimäärät [17,30,21,20]; 19128 [9,17,13,15]; 20546 [0,1,18,23,1]; 18419 toistaa 20 tikkiä, mutta vain kahdeksaa erilaista maskia. H(seuraava|edellinen) on 18419:lla ei-nolla, koska sama maski esiintyy useassa eri jakson vaiheessa, ei todiste satunnaisuudesta. Siemen 20546:n voimakkaampi samankaltaisuus ja piikkimäärän varianssi 14,11× riippumattoman Bernoulli-vertailun varianssi osoittavat ryhmittyneisempää aktiivisuutta tällä mittarilla. Muut siemenet vuorottelevat tai ovat vähemmän keskimäärin synkronisia. 17710:n variaatiosuhde 1,424, 18419 0,477, 19128 0,864.

H on empiirinen Shannon-entropia, ei todistettu asymptoottinen entropianopeus. Pari-φ lasketaan vain ei-aina-samojen impulssisarjojen pareille. Hiljaisessa haarassa synkronisaatio ei ole nolla vaan mittaria ei määritetä. Täsmällisiä maskien ja 2/4/8/16 tikin sekvenssien toistoja löytyi; kaikki 60 000 tikitöntä fysiologiatiivistettä olivat omassa siemenessään erillisiä, mukaan lukien hiljaiset tilat. Paino-, topologia- ja eligibility-tiivisteet ennallaan lukittuina, solu- ja kemiatkenttien tiivisteet välillä 1000–10000 muuttuivat kaikilla. Näin erotetaan vakaa havaittu toistuva impulssikuvio täydellisestä fysiologisesta kiintopisteestä tai täsmällisestä tilakierrosta. Ei väitettä globaalin attraktorialtaan identiteetistä tasan 10 000 tikin jälkeen.

## 3. Pienimmän ylläpitävän ryhmän etsintä

Ylläpitokriteeri ennalta lukittu: vähintään yksi impulssi jokaisessa 64 tikin lohkossa 1024 tikin kokeen viimeisten 512 tikin aikana. Kaksi poistojärjestystä, source-only ja sisäiset reitit (induced), positiivisten painojen joukossa rajattu edge-haku; kaikki 100 solua, aluekemia ja solufysiologia edelleen olemassa. Ei yleistä minimointitodistusta: epämonotonisessa järjestelmässä yhden alkion poiston minimi ei tarkoita globaalisti pienintä kokonaisuutta.

Ensimmäinen haku 3 028 koetta, neljällä aktiivisella tilalla löytyi seuraavat 14 neuronin ryhmät:

| Siemen | Neuronit | Ensimmäinen ei-nollapainoisien reittien yläraja | Piikit viime512/10k |
|---|---|---:|---:|
| 17710 | 0,1,4,7,8,9,10,11,13,18,19,20,21,23 | 174 | 1433 |
| 18419 | 79,80,81,83,88,89,90,91,93,94,95,97,98,99 | 180 | 1436 |
| 19128 | 70,71,74,75,77,78,79,80,81,83,84,85,87,88 | 172 | 1434 |
| 20546 | 0,1,4,7,9,10,11,13,14,18,19,20,28,29 | 176 | 1435 |

56/56 yhden neuronin poistokoetta epäonnistui ylläpitokriteerillä. Yksikään 96 satunnaisesta samankokoisesta maskista ei läpäissyt testiä. Kaikki 14 solua todella laukaisivat 102–103 kertaa viimeisten 512 tikin aikana ja muu verkko ei laukaissut induced-kontrollissa; viisi täsmällistä maskia, lag-5 507/507 täsmäystä. Kaikissa neljässä valitussa ryhmässä ei ollut GABA-lähdeneuroneja; tästä ei seuraa, että inhibitiota tai neurokemiaa voisi poistaa todellisesta verkosta. Source-only-versiossa kohdeneuroneita voi tulittaa ryhmän ulkopuolellakin. Alkuperäisiä maskikuvioita ei saatu sellaisinaan takaisin (induced Jaccard noin .029–.046, ei yhtään täsmällistä maskia alkuperäiseen samassa ajassa; kaikkien reittien palautuksen 128 tikillä ei täsmällistä maskiosumaa). Uusi pienempi rekurrentti kuvio ylläpitää aktiivisuutta mutta ei ole sama toiminnallinen tila.

## 4. Katkaisun kesto ja uudelleenkäynnistyminen

13 ennakkoon valittua katkaisukestoa ×6 =78 koetta, 1024 tikin jälkiseuranta. 12 288 tikin luonnollinen vertailu. Täydentävä erillinen 7 tikin koe siemenelle 18419. Lyhimmät näillä kokeilla havaitut katkaisut, jotka jättivät aktiivisen tilan hiljaiseksi palautuksen jälkeen: 17710 6, 18419 7, 19128 6, 20546 4 tikkiä. Ei oletusta, että katkaisun vaikutus olisi aina monotoninen. Katkaisun jälkeen aktiiviseksi jäävissä 19 tapauksessa ei täsmälleen samaa vaiheesta riippumatonta syklistä maskisarjaa kuin luonnollisessa kontrollissa, vaikka neuronikohtainen laukaisutaajuuden samankaltaisuus saattoi olla lähes yksi. Kahden luonnollisesti hiljenevän siemenen katkaisu ei ole kausaalinen sammumistulos.

Ensimmäinen restart-koe: 8 hiljaista kopiolähtöä (6 katkaistua, 2 luonnollista), jokainen 100 yksittäisen neuronin pakotettua laukaisulippua, pieni yksittäinen aistipulssi ja sham. 816 koetta (800 yksittäistä ID:tä). Yksikään pakotettu yksipiikkinen startti ei aiheuttanut seuraavaa itsenäistä piikkiä, eikä ensimmäinen yhden tikin pieni aistipulssi käynnistänyt aktiivisuutta. Koemanipulaation piikki on ulkoisesti asetettu lähtöehto, ei laskettu uusi piikki.

Täydentävä ennalta nimetty 3×4 ärsykegrid ensimmäisille 9 aistineuronille, kaksi dendriittihaaraa 0/1, amplitudit .95/1.9/3.8 ja kestot 1/2/4/8 tikkiä, neljä aktiivista-sitten-sammutettua tilaa. 24/48 ärsykettä johti jatkuvaan toimintaan; kaikki neljä onnistuivat täsmälleen samoilla kuudella yhdistelmällä .95×8, 1.9×4 tai8, 3.8×2/4/8. Sham ei käynnistänyt yhtäkään. Pienin testattu riittävä nimellinen amplitudi×kestotulo oli 7,6 per syötetty haara joka siemenellä, mutta väliarvoja ei testattu, eikä se ole yleispätevä fyysinen kynnys. Useimmat epäonnistuneet pienet syötteet tuottivat vain muutaman transienttipiikin. Palautuneiden neuronikohtaisten taajuusvektorien kosini 0,999817–1, mutta ajallisesti sovitettu Jaccard .173–.261 eikä tarkka syklinen maskisekvenssi ollut vanha. **Aktiivisuuden määrän palautuminen ei tarkoita aikaisemman impulssikuvion palautumista.**

## 5. Hybriditilakokeet: mistä jatkuva aktiivisuus riippuu?

216 erillistä keinotekoista saman siemenen komponenttiswappia, 10 240 tikkiä/haara, 2 211 840 maskia, 648 tilatallennetta ja jatkotarkistus. Sama topologia, painot lukittuina, ei ulkoista syötettä. Historiallinen opittu ja saman siemenen alustettu tila. Vaihdettiin yksitellen painot, kemian aluekenttä, reseptorit, varastot, dendriittitila, adaptaatio, peruskynnys/aktiivisuusaste, kalvojännite, ionikanavaportit, recovery/refraktaari/fired; erilliset nollaus- tai ryhmäkontrollit vain diagnostiikassa.

- Historiallinen sham aktiivinen 4/6, yhteensä 614 842 piikkiä 10 240 tikissä.
- Vain opittujen painojen korvaus saman siemenen alustetuilla painoilla: 0/6 ylläpitävä, 179 transienttipiikkiä, viimeinen ≤6 tikkiä. Kaikkien painojen nollaus 0/6 ja 173 piikkiä. Opitut painot ovat tässä kontrolloidussa lähtötilassa tärkeä ylläpidon ehto.
- Dendriittitilan korvaus tai nollaus: 3/6 ylläpitävää, siemen 20546 sammuu kokonaan. Kentän korvaus ja basalisaatio säilyttivät neljä aktiivista mutta muuttivat määrää. Yksittäiset reseptori-, varasto-, adaptaatio-, kynnys/aste-, jännite-, portti- sekä homeostaasikontrollit säilyttivät 4/6, vaikka taso/kuvio saattoi muuttua. Tämä ei todista näiden komponenttien merkityksettömyyttä.
- Vastavuoroisessa hiljaisessa alustetussa tilassa opittujen painojen yksittäinen siirto tuotti 0 piikkiä kaikilla. Pelkkä historiallinen dendriittitila tuotti 534 transienttipiikkiä, mutta 0/6 ylläpitävää. Kaikki muut yksittäiset siirrot jäivät myös ilman pitkäkestoista aktiivisuutta.

### Erillinen W×D 2×2 riittävyyskoe

Saman siemenen hiljainen alkuperäinen alustus, kello sovitettu, painot ja dendriitit 2×2 sekä identtinen sham. 60 haaraa × 10 240 tikkiä, 614 400 maskia, 12 täsmällistä sham-paria ja 18 täyttä tilaa täsmäsi aiempiin yhden komponentin ajoihin. Toinen kohortti sai saman lyhyen, neljän tikin neuronin 0 syötteen (haarat 0=6,7=5); kohortit analysoitiin erikseen.

| Keinotekoinen nollasyötealkutila | Pitkäkestoinen aktiivisuus |
|---|---:|
| Alustetut painot + alustetut dendriitit | 0/6 |
| Opitut painot yksin | 0/6, 0 piikkiä |
| Opitut dendriittitilat yksin | 0/6, ohimenevä |
| Opitut painot + opitut dendriittitilat yhdessä | **4/6** |

W+D-kohortissa 627 237 piikkiä 10 240 tikissä, nimenomaan samat aktiiviset siemenet 17710,18419,19128,20546. Kaksi muuta jäivät transientiksi (23 ja 22 piikkiä). Puhtaassa nollasyötteessä siis kaksi yhdessä siirrettyä tilalajia riittivät käynnistämään tietyn aktiivisen dynamiikan näissä keinotekoisissa alkuperäisen saman topologian alustustiloissa. Neljän tikin pieni yhteinen kick ei yksin pelkillä opituilla painoilla käynnistänyt mitään (yksi piikki/siemen), W+D pysyi 4/6. Tämä ei todista luonnollisen aktiivisuuden alkuperää tai riittävyyttä kaikille geneerisille verkoille, eikä tarkoituksellista tunnetilaa. Dendriittitila on hetkellinen fysiologinen jälki, ei sinällään todettu hyödyllinen muisti.

## 6. Riippumaton aikaisemman ärsykkeen tunnistaminen

Kuusi lähtötilaa, 32 tasapainotettua A→B/B→A ärsykevarianttiparia/siemen, sama per-solun syöteannos ja kesto, yhteinen 8 tikin neutraali loppu. Ulkoinen tilastollinen centroid-luokitin, jonka koulutus käyttää viittä siementä ja variantteja 0–15, testaus pidätetyn siemenen variantit 16–31; ei tunnisteluokkaa verkolle. Kaikki painot lukittu, 20 kemiallista kanavaa luonnollisessa tilassa. 1 536 piirrejoukkoa, 98 304 raakaa neutraalia maskia, viiveet 0/36/100/1000 ja 64 tikin mittausikkuna. Normalisoidut neuroniaktiivisuudet, raakapiikkimäärät ja count-only vertailu sekä 200 sekoitettua koulutusluokkakontrollia.

Kaikilla neljällä viiveellä jokaisen siemenen riippumaton tunnistustarkkuus 50 %, jokainen shufflekontrolli 50 %. Kaikkien 192 AB/BA-parin täydet 64 tikin impulssimaskisarjat täsmälleen samat: jokaisessa siemenessä ja viiveessä vain yksi ainutkertainen sarja kaikkien 64 variantin/järjestyksen joukossa. Silti kaikkien 192 parin täydet tilatiivisteet erosivat heti altistuksen jälkeen. Se tarkoittaa havaittavaa sisäistä tilamuutosta, josta ei näillä impulssikuvioilla voi lukea ärsykehistorian järjestystä. Ei näytetty, että koko fysiologia olisi identtinen tai kaikki muistimahdollisuudet puuttuisivat. Ero voi liittyä hitaisiin, kynnyksen alle jääviin muuttujiiin tai muuhun käyttämättömään tilatietoon. Tätä ei pidä tulkita yleispäteväksi muistittomuudeksi.

## 7. Käyttöliittymä: GNCA R1 ja R2

researcher pyysi erikseen R1:n todellista selaimen visuaalista testiä sekä kuvakaappauksia. Paikallinen työpöytä ja tavallinen selain eivät ole ohjattavana; käytettävissä olevan selaimen file://-avaus on estetty. Aitoa renderöintiä tai kuvakaappauksia ei saatu. Turvallisuusrajoitusta ei kierretty headless-selaimella, eikä synteettistä näyttöä esitetä kuvakaappauksena. R1:n valintalogiikan aiemmat JS-/DOM-testit sekä uusi staattinen tarkistus kattoivat 100 neuronia, 9 900 synapsia, tikinvalinnan ja 20 kanavaa. R1 on offline-lukijapaneeli: se näyttää GNCA:n paikallisen kontrollikomennon, ei suorita mielivaltaisia komentoja selaimesta. R1:n alkuperäisellä binäärillä testattiin käynnistettävät N2 neuroni99, S1 synapsi9899, incoming group99, kemiallinen MEL19 – 16 kontrolleja, kahdeksan sham-paria täsmäsi. Testitulokset `branches/r1_ui_review/`, R1:n HTML, binääri ja checkpoint tarkistettu muuttumattomiksi. Ei todettua käyttöliittymävirhettä joka voitaisiin luotettavasti korjata ilman renderöintiä. Varsinainen visuaalinen käyttöliittymätesti jää käyttäjän paikallisessa selaimessa vahvistettavaksi.

R2:ssa erillinen paikallinen viewer, joka näyttää kuuden tilan aineiston, aikajanan, neuronit, impulssirasterin, jaksollisuuden ja kausaalisten kontrollien tuloksia. Mittarit generoitu todellisista edellä kuvatuista raakadatoista. Ei julkaisua tai verkon muuttamista.

## 8. Päätelmä ennen mitään R17-muutosta

Vahva tekninen havainto on, että opitun painorakenteen ja sen hetkellisen dendriittisen tilan yhdistelmä voi muodostaa pienestä osaverkosta uudelleen käynnistyvän, toistuvan syklin. Pelkkä painojen olemassaolo ei riitä laukaisemiseen tässä kokeessa. Ryhmän pienennys voi tuottaa kokonaan uuden periodin. Täydellinen fysiologinen tila silti jatkaa hidasta muuttumista. Siten aktiivisuuden ylläpito, rytmin toisto, säilyvä tilamuutos, ärsykehistorian tunnistettavuus ja hyödyllinen tehtäväoppiminen eivät ole sama asia. Seuraava tieteellinen kysymys on säilyykö opitusta historiasta sellainen kausaalinen informaatio, joka muuttaa tulevaa toimintaa ja on käytettävissä kontrolloidussa riippumattomassa tehtävässä. Ei uutta oppimissääntöä tai R17-rakennetta ilman researcher erillistä päätöstä. Tulokset eivät osoita tietoisuutta, tunteita tai tahtoa.

## Raakadata

`branches/recurrent/logs/recurrent-20261222-232453-945871/`, `logs/dynamics_metrics.json`, `logs/dynamics_onset.json`, `branches/minimal/`, `branches/restart/`, `branches/hybrid/`, `branches/recognition/`, `branches/viewer/`, `branches/r1_ui_review/`. Täydelliset kontrollit, checkpointit ja kokeiden konfiguraatiot ja SHA-256 manifestit kunkin haaran hakemistossa. Virheet säilytetty: käännöksen nimikollision korjaus minimal-/hybrid- ja supplemental-haarassa, metrics-komennon keskeytynyt hyväksyntä uuden viestin jälkeen (ei toteutunut), jälkianalyysin polkuvalitsimen korjaus. Ei alkuperäiseen verkkoon tai tilaan tehtyjä muutoksia.

## Täydennys A: synapsikohtainen tarkennus ja viiden tikin rytmi

Erillinen rajattu refinement ensimmäisistä 14 neuronin ryhmistä. 1 398 yhden synapsireitin poistokoetta; lopullisten ratkaisujen jokainen yksittäinen reitin poisto testattiin uudelleen. 696/696 yksittäisestä poistosta ei täyttänyt 1024 tikin ylläpitokriteeriä. Neljä tarkennettua ratkaisua kaikki 1000/10000 pitkäkontrollissa ylläpitäviä, kaikki 14 kohdesolua laukeavat, muut hiljaisia, 0/32 samankokoista satunnaisreittikontrollia ylläpitäviä.

| Siemen | Neuroneja | Aiempia reittejä | Tarkennettu reitti-ID-maski |
|---|---:|---:|---:|
| 17710 | 14 | 174 | 173 |
| 18419 | 14 | 180 | 178 |
| 19128 | 14 | 172 | **170** |
| 20546 | 14 | 176 | 175 |

Pienin havaitussa haussa ylläpitävä maski 14 neuronia ja 170 ei-nollapainoista synapsireittiä, siemen 19128. Tämä on yhden neuronin ja yhden reitin poiston suhteen minimaalinen löydetty ratkaisu määrätyllä kriteerillä, ei todiste kaikkien mahdollisten pienempien yhdistelmien epäonnistumisesta. Alkuperäisestä verkosta ei poistettu solua eikä synapsipaikkaa, vain signaalinsiirto valituissa täydellisissä testikopioissa maskattiin. Erillinen refraktaaritilan mittaus 25 tikkiä ×14 solua ×4 alkuperäistä induced-ryhmää: kaikki 224 mitattua peräkkäistä laukaisuväliä olivat 5 tikkiä; 280 laukaisua resetoi refraktaarin 0→2. Jokaisessa mitatussa toistossa laukaisun jälkeen kaksi refraktaaritikkiä (2→1→0) ja kaksi uutta laukaisematonta vapaata integraatiotikkiä (0→0,0→0), sitten uusi laukaisu. Rytmi ei siis ole vain jatkuva refraktaari vaan myös seuraavan kynnysylityksen ajoitus.

Raaka: `branches/minimal/refinement/RESULTS.md`, `logs/refine-20261222-232925-953664/aggregate.json`, `logs/refractory-20261222-232945-954038/summary.json` refinement-kansion alla; kaikki tarkistetut maskit ja ajot tallessa.

## Täydennys B: W+D käynnistää, mutta ei palauta aiempaa kuviota

Hybridin W+D-mittauksessa neljän aktiivisen siemenen viime512 keskimääräiset piikit/tikki vs varsinainen historiallinen tila olivat 22/22, 15/14,949, 13,5/13,5 ja 10,75/8,613. W+D-hybrideissä havaittu täsmäperiodi 4,4,4,4, historiassa 4,20,4,5. Paras ±64 tikin vaiheistus jätti 31,47 %, 21,34 %, 18,98 % ja 15,01 % Hamming-erot. Vaikka W+D riittää aktiivisen dynamiikan käynnistymiseen kyseisissä kaapaistuissa tiloissa, se ei ole sama asia kuin aiemman tarkan tilan tai toimintakuvion palautuminen. Historiallinen täydellinen tilanne sisältää muitakin vaikuttavia muuttujia. `branches/hybrid/FACTORIAL_RESULT.md`, `FACTORIAL_VS_HISTORICAL.csv`.

Lopullinen itsenäinen selainraportti `~/Ghost_Micro_Lab/GNCA_R2_Internal_Dynamics/GNCA_R2.html` (3 167 147 tavua). Sisältää 60 000 lähtötilan piikkiriviä, 768 katkaisukontrolliriviä, kuuden siemenen valinnan, 100 neuronin ja 9900 synapsin tunnisteet, 16 valittua ryhmämaskia (alkuperäiset ja tarkennetut, 32 raakaa 1k/10k maskitiedostoa tarkistettu), 41+ täydentävää tulostaulukkoa, periodi-/entropia-/synkronia- ja onset-tiedot, restart- ja hybridifaktoriaalikokeet sekä reittien tarkennuksen/refraktaarit. Todellisen upotetun datan eheyden, JS-syntaksin ja valintalogiikan testit läpäisty; ei väitettä oikean selaimen visuaalisen renderöinnin tai GUI-käynnistyksen varmistamisesta. Käyttäjä voi avata tiedoston omalla Bazziten selaimellaan; kuvakaappauksia ei korvattu synteettisillä kuvilla. R1:n käyttöliittymään ei tehty havaintojen perusteella tarpeetonta muutosta.
