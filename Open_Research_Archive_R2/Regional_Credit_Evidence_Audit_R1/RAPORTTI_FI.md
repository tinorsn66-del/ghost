# Micro Ghost – Regional Credit Evidence Audit R1

**Tila: olemassa olevan aineiston tarkastus valmis. Ei uutta simulaatiota, ei muutoksia verkkoon.** Rayn mittakaavakeskustelun ajaksi verkon kasvatus on odotustilassa. Tarkastus koskee 100 neuronin, 9 900 synapsipaikan, 800 dendriittihaaran, 20 kemiallisen kanavan ja 30 alueen kokeellisia historiallisia verkkoja. Ei Mega-, R17-, R4.2- tai R7-toteutusta. P4–P6-ehdot muuttumattomina; tuotantohyväksyntää ei ehdoteta.

## 1. Mitä oppimisportti tosiasiassa tekee

Lähde: Causal_Learning_R1/engine/chemical/scale_kernel.c:43, 75–79, 91–128, 132–151, 156–165; bn09.c:11,42–43; r15_causal_driver.c:249–258. R4:n route.c:14–38 tallentaa ja tarkistaa painon/kelpoisuuden laskennan jokaisen tikin jokaiselta synapsilta.

* Alue on vastaanottavalle neuronille floor(3*i/10): 30 aluetta, kussakin 3 tai 4 neuronia. Jokaisella vastaanottajalla on 99 sisään tulevaa synapsipaikkaa, joten alueen sama DA-portti ulottuu 297 tai 396 paikkaan. Tämä ei tarkoita jokaisen synapsin vahvistumista.
* Pitoisuus DA, perustaso 0,25 ja poikkeama d erotettava toisistaan. Portti on g=d−0,045 mikäli d>0,045; g=d+0,045 mikäli d<−0,045; muuten nolla. Rajat ovat laskennallisia eivätkä lääkeannoksia.
* Vastaanottajan reseptoriherkkyys ja plastisuusmodulaatio muodostavat erillisen kertoimen gain = receptor_DA*(1+0,25*plastic). Portti ei yksin ole reseptorivaikutus.
* Kelpoisuus e = clip(0,985*e_old + (post?0,15*pretrace:0) − (pre&&!post?0,012:0), −1,1). Se voi säilyä ilman saman tikin signaalia. Painon yritys 0,035*g*gain*e; todellinen muutos määräytyy FP32:n ja E/I-rajojen jälkeen. E:n paino 0…3, I:n −3…0. Negatiivinen allekirjoitettu muutos voi vahvistaa inhiboivaa yhteyttä. E:n ja I:n nettopainon muutos sekä L1-polkusumma eivät ole sama suure.
* Ulkoinen tehtäväpalaute ruiskutetaan nykyisessä ajurissa kaikkiin alueisiin. Endogeeninen vapautuminen on aluekohtaista, kemikaali diffundoituu lähialueille (0,025) ja vaimenee. Portissa käytetty poikkeama otetaan ennen saman tikin endogeenista vapautumista; jälkimmäinen vaikuttaa vasta myöhemmän tikin porttiin. Juuri tästä syystä jälkikäteen mitattua pitoisuutta ei saa kutsua sen tikin toteutuneeksi krediitiksi.
* Nykyinen oppimissääntö ei tarkista, että synapsi vaikutti tehtävän ratkaisuun, eikä edes vaadi välitettyä impulssia juuri muutoshetkellä. Tämä on ohjelmistomekanismin kuvaus, ei näyttö tietyn radan haitallisuudesta.

## 2. R4: todellinen alueellinen kattavuus ja signaalittomat muutokset

Raaka-aineisto: Neural_Repair_R4/branches/chemical/logs/run-20261223-111739/s*/c*-k*/a*/{chem,slots}.csv. 36 ankkuria × 4 lähdepoliittista haaraa × 16 tikkiä. Uudelleen laskettu 1 425 600 synapsi-ikkunaa, 69 120 DA-alue-tikkiä. Jokaisen paikan gate_abs_sum täsmäsi vastaanottaja-alueen raakaportin integraaliin, toleranssi 2e−6 CSV:n pyöristykselle. Tämä on riippumaton raakadatayhteenveto, ei toisto simulaatiosta.

Alkuperäinen natiivi haara a0: positiivinen/negatiivinen palaute k0/k1, päätösvaihe k2. Alla alue-tikit, joissa portti ei ollut nolla, ja portin kattamat synapsipaikka-tikit.

| Ankkurityyppi | Portti auki alue-tikeillä /5760 | Portti ainakin kerran alue-ikkunoissa /360 | Auki synapsipaikka-tikkiä /1 900 800 | L1 toteutunut painoliike |
|---|---:|---:|---:|---:|
| Positiivinen palaute | 5349 | 360 | 1764576 | 276,140 |
| Negatiivinen palaute | 5020 | 360 | 1657458 | 572,098 |
| Päätösvaihe | 2229 | 164 | 728541 | 118,730 |

Kattavuus kohdistuu siis lähes koko verkkoon ulkoisen palautteen aikana. Negatiivisen palautteen aikana portti oli positiivinen 4053 ja negatiivinen 967 alue-tikillä. Negatiivisen annoksen poistaminen nosti toteutunutta painoliikettä 572,098 → 746,412; tällöin aukinaista negatiivista porttia ei ollut yhdessäkään mitatussa alue-tikissä. Annostelun merkki ei määrää portin merkkiä.

| Natiivi ankkuri | Muuttuneet paikka-tikit | Ei samantikkistä synaptista välitystä | Ei havaittua välitöntä paikallista dendriittivaikutusta |
|---|---:|---:|---:|
| Positiivinen | 854572 | 820955 (96,07 %) | 824308 (96,46 %) |
| Negatiivinen | 794276 | 749781 (94,40 %) | 753756 (94,90 %) |
| Päätös | 359142 | 308436 (85,88 %) | 316548 (88,14 %) |

Tiukemmalla kokonaisen 16 tikin ikkunan määritelmällä, jossa synapsi ei välittänyt yhtään nollasta poikkeavaa signaalia, a0 E-paikkojen 199043 ikkunasta 69551 muutti painoa, L1=129,295. I-paikkojen 55457 ikkunasta 17809 muutti painoa, L1=26,357. Välittäneiden E-ikkunoiden 86077 joukosta 46125 muutti painoa (L1=696,954); I-ikkunoiden 15823 joukosta 11605 (L1=114,361). Ikkunapaikat toistuvat eri tiloissa, eivät ole yksilöllisten anatomisten synapsien lukumääriä. Pienet painot voivat muuttua ilman välitystä ulkoisen palautteen tai vanhan kelpoisuuden vuoksi, ja historiallisen välityksen hyödyllisyyttä ei voi ratkaista tämän perusteella. R4:n marginaali on laskettu paikallisesti samasta tikistä ilman kyseisen painon osuutta; se ei ole pitkäkestoinen vastemekanismi eikä tehtäväkausaliteetin testi.

A1 ulkoinen lähde estetty, a2 endogeeninen lähde estetty, a3 molemmat estetty. A3 painoliike yhteensä 918,888 (a0 966,968): jäljellä oleva pitoisuus/kelpoisuus eivät katoa lähde-estossa. Tämä EI tarkoita, että nämä kaikki muutokset syntyivät ilman DA:ta. A3-haarassa ei poisteta reseptorivaikutusta eikä varastoitua kenttää.

## 3. Phase1: kentän leviäminen ja lähteen erottelu

A–E-ajastus oli lukittu; 2 vanhaa TC-juurta, ulkoinen ja sisäinen lähde estetty erikseen. B ennen tehtävää, C päätöksessä, D juuri päätöksen jälkeen, E ennen seuraavaa tehtävää. A on muuttamaton. Kunkin ikkunan kesto 8 tikkiä, 30 aluetta, kaikki 20 kanavaa havaittu. DA-poiminta (kanava 5) suhteessa kunkin juuren omaan A-haaraan:

* D ulkoisen lähteen esto muutti loppukenttää 240/240 alue-tikissä kummassakin juuressa; kaikki 30 aluetta. Estetty nimellismäärä 4,50000018 kummassakin. B, C ja E ulkoiset estot olivat annoksettomia ja 0/240 muutosta. Ne ovat negatiivisia teknisiä kontrolleja eivätkä aktiivisen annoksen ajoitusvertailu.
* Endogeeninen lähde-esto muutti B/C/D/E-ikkunoissa 23–27/30 aluetta ja 111–171/240 alue-tikkiä. Kenttämuutosten suunnat olivat kaikki alaspäin tässä kohortissa. Ulkoinen palaute D:ssä säilyi sisäisessä estossa. Lähteen poisto ei kenttä- tai reseptoriklamppi. Pitoisuusmuutos havaittiin laajasti, mutta **vaikutusta tietyn synapsin kelpoisuuteen ei mitattu tässä kokeessa**, koska W/E olivat lukittuja. P1_DA_field_coverage.csv:n affected_target_slot_ticks tarkoittaa ainoastaan muuttuneen kenttäalueen kaikkia anatomisia sisääntuloslotteja, ei aktivoituneita reseptoreita tai painomuutosta.
* Vaihe1:n kenttä ennen/ jälkeen -lukema ei ole aina sama kuin portin käyttämä pre_delta, koska ulkoinen annos voidaan antaa niiden välissä. Siksi aidot porttikattavuusluvut tulevat R4:stä, eivät tästä pitoisuusvertailusta.

Phase1:n erillisen sähköisen holdout-kokeen 69 maskihaarasta 27 sai todellisen välityseston, 42 ei altistunut. Kummassakaan ryhmässä ei ensitoiminnon, tehtävätuloksen, STOPin tai seuraavan tehtävän onnistumisen eroa. Nollavaikutus ei luokittele niitä tehtävän kannalta hyödyttömiksi: annostäsmäys toteutui vain yhdessä parissa, ja tehtäväkatto/lattia rajoittaa erottelukykyä. Erilliset DA-ikkunat eivät ole sama tilanne, johon nämä maskit kohdistuivat; rivejä ei yhdistetä kuvitteellisiksi krediittikausaliteeteiksi.

## 4. R6 ja tehtävämuisti

R6:n kausaalisissa raakariveissä 200/200 yksittäisen synapsin poistokokeesta syntyi mitattu dendriittimuutos, 112/200 kalvojännitemuutos, 0/200 laukaisun/maskin muutos kyseisellä tikillä. Tämä tukee sitä, ettei välitön sähköinen muutos vielä tarkoita tehtävähyötyä. Historiallinen TC-kohortti, kuusi seed:iä, 100000 neutraalia tikkiä, oma DA-tuotanto sallittu vs estetty:

| Suure | Sallittu | Estetty |
|---|---:|---:|
| Todellinen painoliike L1 | 4518,888 | 151,588 |
| E L1 | 4016,044 | 103,135 |
| I L1 | 502,843 | 48,453 |
| E vahvistumisliike | 2556,864 | 88,423 |
| E heikkenemisliike | 1459,181 | 14,712 |
| I vahvistumisliike | 495,694 | 41,928 |
| I heikkenemisliike | 7,149 | 6,526 |
| Hyväksytty uusi DA | 3116,341 | 0 |
| Viimeisen 256 tikin jatkuva aktiivisuus | 3/6 | 3/6 |

R6-tuloksen aineisto on mekanismikonteksti TC, **ei identtinen natiivin R4-sääntöön** eikä yleispätevä tuotantokorjaus. Aiemman R6-raportin mukaan uuden DA:n estossa säilyi tehtäväsuoritus paremmin tässä kohortissa. Control-lähde muuttaa koko neurologista kehityskulkua, joten tulos ei paikanna yksittäistä haitallista radaa. R6:n raakatiedostoissa ei ole yhdenmukaisesti samanaikaisen per-slot receptor/gate/actual-exposure/kausaalisen tehtävävaikutuksen liittymäavainta.

Phase1:n A→B→C→A-opetuskokeessa kahden tuoreen natiivin juuren painoliike A/B/C 167,502 (yhteensä), lukitulla 0. Kaikki 16 tehtävää epäonnistuivat, kaikki ensimmäiset ja viimeiset A:t STOP. Viimeisessä A:ssa ei uutta opetusta eikä W/E-muutosta. Siksi alkuperäistä oppimista, muistinsäilyvyyttä tai unohtamista ei voi mitata; ei näyttöä sisältömuistista.

## 5. Mitä tiedetään ja mitä EI

**Todennettu:** laaja alueportti; E/I-painopäivityksiä välittömän sähköisen välityksen puuttuessa; vanhan kentän ja kelpoisuuden aiheuttama jälkivaikutus; lähde-estossa erilainen kemiallinen kenttä; muutosten väheneminen R6:ssa ilman jatkuvan aktiivisuuden katoamista historiallisissa juurissa. **Ei todennettu:** että mikään tietty laajasti vahvistuva, nyt signaaliton rata ei koskaan osallistu tehtävään; mikä osa DA-krediitistä osuu todennettuun ratkaisurataan ja mikä vain ratkaisun seurauksiin; alueellinen reseptorikylläisyys; yksittäisen synapsin task-utility. Tietomatriisit eivät sisällä yhteisestä tilasta mitattua, riittävästi altistunutta ja task-kausaalisesti varmennettua ratapopulaatiota, joten tällaista prosenttiosuutta ei voi jälkikäteen laskea.

## 6. Ehdotettu falsifioitava seuraava koe, EI vielä toteutettu

1. Lukitaan protokolla ja samat P4–P6, verkon koko sekä riippumattomat siemenet/tehtävät ennen uusia tuloksia. Ensin natiivista vs näennäisinterventiosta täsmällinen tila- ja tikki-pariteetti; kalibroinnissa vaaditaan sekä onnistumisia että epäonnistumisia ei-triviaaleissa tehtävissä. Muuten pysähdytään ilman krediittivertailua.
2. Ennen toimintaa, päätöksen jälkeen ja seuraavan tehtävän siirtymässä täsmälliset samasta tilasta palautetut kopiot, RNG ja maailma sama. Diagnostinen väliaikainen ulosmenevän signaalin esto + palautus/rescue; yksittäinen E/I, dendriittiryhmä ja satunnaisryhmä erikseen. Dokumentoi todellinen suunta ja määrä. Kalibroinnissa etsitään rataehdokkaita, heldout-tehtävissä kausaalinen vaikutus näytettävä uudelleen; nollavaikutus/altistumaton ovat erillisiä luokkia.
3. Täsmäytä kontrollit todelliseen poistettuun välitykseen erikseen E ja I (ennalta määritelty ≤5 % toleranssi, molempien ei-nollainen annos jos tutkittava luokka sitä edellyttää), alueeseen, dendriittihaaraan, lähtöpainoon ja rytmin vaiheeseen. Jos maski ei tuota määrättyä altistusta, merkitään se sellaiseksi; ei valita jälkikäteen hyötyä näyttäviä pareja. Täsmäytys ilman oikean vastauksen tietoa. Määrittele etukäteen riippumattomien juurten ja nontrivial-tehtävien otos sekä tilastollinen epävarmuus; ei valinta tulosten mukaan.
4. Sama ankkuri, erikseen lukitut ja natiivit oppivat kopiot; ulkoinen vs sisäinen DA-lähde-estokokeet omissa haaroissaan, ei portti-/reseptori-interventioita samanaikaisesti. Jätä residual DA ja e ennalleen. Tallenna aluekenttä ennen/annoksen jälkeen/portin laskennassa, reseptori, gain, signed gate ja e_old/e_new, signaalimäärä, paikallinen marginaali, yrityspainomuutos ja toteutunut E/I-vahvistus/heikkeneminen jokaiselta paikalta ja tikiltä. Täsmäytä myös painoliikebudjetti E/I neliluokkaisesti; muuten altistusero ei identifioi riippumatonta vaikutusta. Ei automaattista oppimissäännön vaihtoa. 
5. Testattava väite: tehtävän ratkaisun kannalta osoitettavasti hyödylliset radat saavat natiivissa suhteessa liikaa tai liian vähän painokrediittiä verrattuna saman alueen vastaaviin ei-todennetun tehtävävaikutuksen ratoihin, kun E/I, annos, kelpoisuus ja vaihe ovat täsmäytettyjä. Samalla tutkitaan jälkipalautteen aikana aktivoituneet radat, jotka eivät olleet ratkaisun edeltäviä välittäjiä. Väite hylätään, jos eroa ei varmenneta riippumattomissa juurissa tai se katoaa annostäsmäyksessä; jos riittävää altistusta tai tehtävähyötyä ei ole, tulos jää tunnistamattomaksi. Ei uusia biologisia mekanismeja eikä opetusoraakkelia. 
6. Jos project owner valitsee mittakaavamuutoksen, tämä suunnitelma jää odottamaan erillistä hyväksyttyä tutkimusasetelmaa. Nykyinen laskennallinen havainto koskee nimenomaan 100 neuronin ja 30 alueen topologiaa. Suurempaa verkkoa koskevaa päätelmää ei tehdä.

## 7. Toistettavuus ja alkuperäiset aineistot

Uudelleenlaskentakomento omassa audit-hakemistossa: python3 derive.py. Käyttää vain Pythonin standardikirjastoa ja alkuperäisiä CSV-lokeja. SOURCE_SHA256SUMS on lähdetiedostoista; varmennus lab-juuresta: sha256sum -c Regional_Credit_Evidence_Audit_R1/SOURCE_SHA256SUMS. Johdetut tulokset erillisissä CSV:issä. Aineiston tiivis ZIP ei sisällä toisia kopioita alkuperäisestä raakadatasta; alkuperäiset lokeineen säilyvät Bazzitella. Ei koodikäännöstä, ulkoista liikennettä, uusia verkkotiloja tai testiajoja. 
