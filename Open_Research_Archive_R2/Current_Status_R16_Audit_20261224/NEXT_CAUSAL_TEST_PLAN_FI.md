# GSI / Micro Ghost seuraavan kausaalisen tutkimuksen suunnitelma (ei toteutettu)

Valtiattaren ensimmäinen yhteinen tutkimuskysymys: **"Miten erotamme tehtävän ratkaisemiseen kausaalisesti osallistuvat neuronit ja synapsit sellaisista, jotka aktivoituvat vain ratkaisun seurauksena?"**

## 1. Operatiivinen ja falsifioitava erottelu

Korrelaatio, hetkellinen dendriittivirran marginaali, laukaisumäärä, suuri paino tai dopamiini eivät yksin osoita hyödyllistä osallistumista. Vaikutus on aina suhteessa määriteltyyn tilaan, tehtävään, reittiin, tapahtumaan ja aikaväliin. Tavoitteena ei ole merkitä pysyvästi neuroneita hyviksi/huonoiksi tai poistaa jälkimmäisiä. Sama reitti voi ylläpitää aktiivisuutta, edistää ratkaisua, estää väärää toimintoa ja osallistua palautteeseen eri konteksteissa.

Hypoteesit (kilpailevat, ei oleteta todeksi):
- H1 ennen päätöstä aktiivinen reitti aiheuttaa task outcome-/toimintamuutoksen, kun sen sähköinen vaikutus poistetaan.
- H2 reitti aktivoituu ratkaisun jälkeen; aikaisemman jo sitoutuneen päätöksen poistokokeessa ei ole vaikutusta, mutta kemialliseen palautteeseen, myöhempään muistiin tai seuraavaan tehtävään voi olla.
- H3 ennen päätöstä havaitsematon yhden reitin vaikutus piilee redundanssissa: ryhmä on välttämätön tai yksittäinen havaintoraja riittämätön.
- H4 tehtäväpisteiden heikkous johtuu pikemminkin päätös-/aistirajapinnasta, kyllästymisestä tai rekurrentin rytmin vaiheesta kuin valitun reitin krediitistä.

## 2. Koeyksiköt ja kopiointi

Ennalta lukittu protokolla. Ei uusia biologisia mekanismeja. Alkuperäisistä R15/R16/korjauskandidaatin yhteensopivista tiloista 100 neuronia, 9 900 paikkaa, 800 dendriittihaaraa, 20 kemiallista kanavaa, 30 aluetta, STOP. Valitse alkuperäisen tilaperheen aktiivisuus ja vaadittu codec, älä yhdistele eri versioita. Täysi verkko, aika, e/z, RNG, interventiotila ja tehtäväympäristö; samoista täsmällisistä lähtötiloista erilliset kontrollikopiot. Instrumentointi on/off parity ja save/restore exact ennen koetta, eivät vielä P4. Primäärin jatkuva kurssi ei resetoidu; kopiot ovat diagnostisia.

Kalibraatio ja holdout seed/task RNG:t erikseen. Edellisten kokeiden 42 tehtävän lattiaefekti (vain 7 sham onnistumista) huomioidaan: esivalitse riippumattomasta kalibraatiosta diagnostinen eri tehtävä, jossa kontrollilla on riittävästi sekä ratkaisuja että epäonnistumisia, määritä kelpoisuus ennen heldout-dataa ja raportoidaan myös nollatulokset. Tämä ei muuta alkuperäistä 132 tehtävän P4-hyväksyntäkoetta. Kohortit alkuperäiset aktiiviset/hiljaiset + uudet siemenet, eri kuormat, luonnollisen rekurrentin rytmin vaiheet. Ei esivalintaa heldout-tuloksista.

Talleta yhden täyden sham-jatkumon tapahtuma-ankkurit: ennen aistisyötettä (A), havaittu viimeinen ennen toimintovalintaa oleva valtio (B), päätöksen sitoutumisen tikki (C), ensimmäinen erillinen palaute-/kemiatapahtuma päätöksen jälkeen (D), ennen seuraavaa tehtävää (E). Vahvista aikajärjestys lokin potentiaalien ja actual signal deliveryn perusteella. Pre-action maskin aikataulua ei optimoida jälkikäteen sham-ratkaisun perusteella; päätösikkunat ja absolutetime/phase-matched interventio predeclared, tapahtumien varsinainen ajoitus voi poiketa intervention seurauksena ja se raportoidaan. Jälki-interventio käynnistyy vasta vertailun jo sitoutuneesta C/D-tilasta identtisen päätöksen jälkeen. Ei anneta tulevaa toimintoa tai oikeaa vastausta oppijalle.

## 3. Yksi muuttuja kerrallaan, kontrollit rinnakkain

| Haara | Tilapäinen interventio | Ensisijainen kysymys |
|---|---|---|
| Sham | Sama mittaus, varmistettu maski joka ei muuta signaalia, täsmällinen ajoitus | Kontrolli |
| PRE-synapse | Katkaise yhden synapsin sähkösignaali B:n määritellyssä ikkunassa | Vaikutus ennen päätöstä |
| PRE-neuron | Katkaise ulostulosignaali tai E/I-soveltuva erillinen paikallinen interventio, vältä sivuvaikutusten niputusta | Neuronikohtainen kausaalisuus |
| PRE-dendrite/group | Samalla haara-/reittiryhmällä yksittäin, yhdessä ja matched random | Yhteisvaikutus ja redundanssi |
| Phase-shift control | Sama maskin kesto ja niin pitkälle kuin mahdollista sama toimitetun signaalin määrä, eri vaihe; raportoitu actual dose | Vaihemerkin vai yleisen aktiivisuuden muutos |
| AFTER-C/D sähköinen | Sama valittu rata ja kesto, identtinen jo sitoutunut ratkaisu | Ei voi kausaalisesti muuttaa aiempaa päätöstä; voi muuttaa jälkitilaa |
| AFTER-C/D kemia | Erota aineen vapautus, reseptori ja plasticity gate, yksi muutos, sham reuna | Palautteen kausaalinen vaikutus |
| Combined necessity/rescue | Vain diagnostinen ryhmäesto + yhden tai useamman alkuperäisen reitin palautus | Ehdollinen riittävyys/redundanssi |

Kaikissa haaroissa mitataan yli ajan oikeasti välittynyt signaalimäärä erikseen E/I; ei vaihdeta etumerkkiä, ei pakoteta neuronia laukeamaan, ei poisteta painoja pysyvästi. Eksitatoristen ja inhibitoristen omat kontrollit, satunnaismaskit täsmäytettynä lukumäärään, toteutuneeseen massaan, aktivoitumisen määrään, kohdeneuroonityyppiin/haaraan ja aikaan niin lähelle kuin mahdollista. Jos täsmäkelpoista paria ei ole, merkitään se puuttuvaksi — ei jälkikäteistä valintaa vahvoille reiteille.

Ensimmäinen pass: lukittu oppiminen, puhdas sähköinen necessity. Toinen pass: alkuperäinen oppiminen käytössä erilliset kopiot, sähköinen vs plastisuus/kemiainterventio eroteltuina; ei muuteta oppimissääntöä. Seuraa saman tapahtuman neuropotentiaali, dendriittitila, piikki- ja maski, välittynyt signaali, toiminnon ajoitus, outcome, STOP, uudet painomuutokset ja neurokemia. Subthreshold ero mahdollinen ilman piikkiä. AFTER-tilan uusi muutos voi vaikuttaa E:n seuraavaan tehtävään — se on oikea myöhempi syy, vaikka on aiemman ratkaisun seuraus.

## 4. Välttämättömyys, ehdollinen riittävyys ja synergia

Yksittäinen maski joka johdonmukaisesti heikentää sham-ratkaisua riippumattomissa kopioissa on näyttö reitin ehdollisesta välttämättömyydestä. Jos maski parantaa tehtävää, reitti voi olla haitallinen tässä kontekstissa; matched elinvoima/aktiivisuus on tarkistettava. Nollavaikutus ei todista tarpeettomuutta; intervention voimakkuus, redundantit reitit, task-floor, subthreshold vaikutus ja viive kontrolloidaan.

Riittävyys tutkitaan ehdollisella **rescue**-kokeella: yhdistetyssä diagnostisessa maskiryhmässä tehtävä heikkenee, palautetaan yksi tai ennalta määritelty useampi alkuperäinen reitti täsmälleen alkuperäiseen välitykseen. Kontrollina palautetaan satunnainen yhtä voimakas massalta/EI/ajalta täsmäytetty reitti sekä sham. Ei ruiskuteta toimintokoodia, oikeaa signaalisekvenssiä tai valmista painoa. Alkuperäisen tehtäväreaktion palautuminen tukee ehdollista riittävyyttä tässä samassa ympäristössä, ei yksinään absoluuttista riittävyyttä. Testaa myös heikon 2/4 synapsin ryhmän kaikki yksittäiset ja suunniteltu yhdistelmä. Synergia on etukäteen määritelty ero: ryhmäintervention vaikutus − yksittäisten vaikutusten summa (sama vaste, sama tila, sama aikahorisontti); binaarisen onnistumisen ei-additiivisuus tulkitaan varoen, koska katto/lattia. Satunnaismatched neljän ryhmä täsmäkontrollina; etukäteen kalibroidut kohortit eikä kahta posthoc valittua neuronia.

## 5. Päätelmän rajat ja hyväksyntä

Luokitus vaihtoehtojen mukaan kontekstikohtaisesti:
- näyttö tehon/ratkaisun kausaalisesta osallistumisesta;
- näyttö haitallisesta osallistumisesta;
- näyttö vain aiemman sitoutuneen ratkaisun seurausaktiivisuudesta tässä ikkunassa;
- näyttö myöhemmästä kausaalisesta muistista/palautteesta;
- molemmat tai useat;
- epäselvä, ei näyttöä, ei automaattista tarpeettomuusväitettä.

Raportoi tarkat pareittaiset vaikutukset ja luottamusvälit siemen-/task-clusterilla, FDR tai ennalta rajattu ehdokasjoukko, riippumaton toisto, ei riippumattomaksi laskettuja saman tilan monia maskirivejä. Mitataan task outcome/action, STOP selektiivisyys, aika/fysiologia, ei ainoastaan piikkiero. Tyhjä tai vaikeissa tehtävissä lähes aina epäonnistuva kontrolli ei riitä ratkaisemisen välttämättömyyden testaamiseen. Ei siirretä yhtään mekanismia tuotantoon eikä muuteta lukittua P4–P6, P5/P6 vain P4:n jälkeen; kaikki alkuperäiset tiedostot ja opitut tilat säilytetään. Tämä on testisuunnitelma, ei suoritettu koe. Tarkkoja uusia siemen- ja aikaparametreja tai hyväksymisrajoja ei vielä lukittu; ne määrätään ennakkoprotokollassa ennen toteutusta Rayn erillisen päätöksen mukaisesti.
