# Micro Ghost R15 – Adaptive Cellular Core: tutkimusversion tulokset

22.12.2026, Bazzite, paikallinen kone. **Tutkimusversio toteutettu ja testattu, mutta oppimisen hyväksymisportti P4 jäi läpäisemättä.** Ei valmiin itsenäisesti oppivan verkon väitettä. Ei neuronimäärän kasvattamista eikä alkuperäisten tilojen korvaamista. Kaikki 100 neuronia, 9 900 suunnattua synapsipaikkaa, kahdeksan dendriittihaaraa, kuusi porttitilaa, 30 kemiallista aluetta ja 20 kanavaa ovat mukana BN09-haaroissa. Atomic-tekniset 10/64/256 solun testit ovat erillisiä eivätkä oppimiskokeita.

## Portit

| Portti | Tulos |
|---|---|
| P0 | PASS. Alkuperäisten R14/Atomic-tiedostojen alkuperäinen manifesti sekä laajemman 1 015 tiedoston myöhemmin laadittu manifesti täsmäävät. |
| P1 | PASS samassa FP32-viiteytimessä: 288 tehtävää, 1 036 checkpointia, vertailu alkuperäiseen R14-aineistoon; lisäksi aktiivinen estotila + 20 tikkiä bittitarkasti, kirjoitustörmäys, liian pitkä tiedosto, katkennut kirjoitus ja oikealla tarkistussummalla väärä versio hylätty. Kokeellisen RPE-ytimen uusi tilaversio säilyttää säännön ja ennusteen. Monialustaista checkpointia ei vahvistettu. |
| P2 | CPU PASS yhteisillä numeerisilla sopimuksilla: 18 000 kokonaislukutestiä ja 6 000 FP32 BASE/EVENT-tikkiä. GPU/RISC-V ja laitteistotason suorituskykylaskurit vahvistamatta; bitplane ei ole FP32-neuroverkon tarkka korvike. |
| P3 | Kattavuus saavutettu kaikille 100 neuronille ja 9 900 synapsipaikalle kuudessa lähtötilassa; vahvistuskokeet tehty, luokitukset merkitty tuntemattomiksi, sillä tehtävämenestys liian niukka luotettavaan tehtävänratkaisukarttaan. Pari- ja kokonaisten neuroniluokkien samanaikaiset estot jäävät jatkotutkimukseen, eikä tilastollista FDR-merkitsevyyttä väitetä. |
| P4 | FAIL. Yksikään L0–L4/L4C ei täyttänyt lukittuja hyväksymisrajoja. |
| P5 | Ei edetty hyväksyntään P4:n epäonnistuttua. Kontrolloitu sekoitettu/yoked-palkkio jää myöhemmäksi. |
| P6 | Ei edetty hyväksyntään P4:n epäonnistuttua. Täydellinen tekninen tilapalautus testattu P1:ssä, mutta se ei todista viivästettyä tehtävämuistia. |

## Kausaalinen kartta ja neurokemia

121 806 estokoetta kuudella lähtötilalla. Sama checkpoint jokaisen intervention lähtönä; muuttamaton jatkuva kontrollirata. N1 15, N2 47, N3 3, S1 23 toiminnon muutosta. S2: nolla toiminnon muutosta 59 400 kokeessa, vaikka 16 394 tapauksessa painot muuttuivat suhteessa kontrolliin. Yksi päätösikkuna ei todista tarpeettomuutta. Muut tehtäväpositiot + eri siemenillä valitut ehdokkaat: 8 561 suljetun silmukan koetta, 16 793 kiinteän syötteen toistoa; ristivahvistuksessa kuusi onnistumisen parannusta yhden siemenen testikopioissa, ei onnistumisen menetyksiä. Kaikki kuusi parannusta siemen 17001: kaksi eri tehtävää, N2-tunnisteet 99, 60, 63, 64, 65, 67 (ei kuusi riippumatonta onnistumista). Vain 3/42 kontrollitehtävää onnistui. Muiden siementen sama numerotunniste ei takaa samaa toiminnallista neuronia.

Lisäksi 2 784 ennen/aikana/jälkeen suoritettua estokoetta, sham-parit täsmäsivät. Kaikki 20 reseptorityyppiä eristettiin erikseen (reseptori palautettiin joka tikin jälkeen, kemiallinen kenttä jatkoi kehittymistä). GABA-reseptorin päätösikkunan esto muutti kaksi toimintoa ja lisäsi yhteensä 1 582 impulssia suhteessa 12 parittaiseen kontrolliin. Kaikkien maskien jälki-interventioissa jo tehty päätös pysyi muuttumattomana (kausaalisen ajan tarkistus). Tämä ei vielä todista toiminnallista merkitystä myöhemmässä tehtävässä.

396 vakioannos-kemiahaaraa: 20 kanavaa, 3 ajoitusta, 6 lähtötilaa sekä DA oppiva/lukittu ja sham. Eri ajoissa käytettiin samaa nimellisannosta, mitattu toteutunut annos kirjattu. Ennen päätöstä 18/120 ja päätöksen aikana 14/120 yksikanavaista pulssia muutti toimintoa; jälkipulssi ei muuta aiempaa päätöstä. END/ENK/ORX vaikuttivat näissä ajoissa voimakkaasti impulssimääriin. Vain viisi endogeenistä transmitterityyppiä R14:n normaalialustuksessa, kaikki 20 kanavaa säilytetty.

Kiinteän impulssitoiston riippumaton plastisuuslaskin toisti kaikki 9 900 painoa ja jälkeä bittitarkasti 528 tikissä (6×88), samoista mitatuista piikeistä, jäljistä, DA-poikkeamasta ja reseptoritekijöistä. Replikapainot eivät vaikuttaneet takaisin piikkivirtaan.

## Oppimisen kontrolli ja yksittäiset säännöt

1 728 tehtävää, neljä jatkuvaa 72 tehtävän haaraa × kuusi siementä. Kolme historiallista kontrollihaaraa (full, neutral, locked) täsmäsivät R14:n 1 296 tehtävän alku- ja lopputiivisteihin, tuloksiin, tikkeihin ja piikkeihin. Arviointikierroksen 132 ratkaistavaa tehtävää:

| Oppiva | Ulkoinen palaute | Onnistui | Vaikeammat (60) | Harjoituksen piikkiä/tikki | Harjoituksen painojen L1-liike |
|---|---|---:|---:|---:|---:|
| Ei | Ei | 50 | 7 | 4,274 | 0 |
| Ei | Kyllä | 46 | 4 | 4,683 | 0 |
| Kyllä | Ei | 46 | 4 | 4,331 | 3 207,95 |
| Kyllä | Kyllä | 25 | 6 | 12,365 | 77 704,27 |

Tämä osoittaa nykyisillä säännöillä palautteen ja plastisuuden haitallista yhteisvaikutusta, ei että neurokemia olisi tarpeeton. Palkkio ja oppiminen yhdessä lisäävät huomattavasti painojen liikkumista ja aktiivisuutta mutta eivät tehtäväosaamista. Mahdottomat tehtävät erillään 132 ratkaistavan nimittäjästä.

2 592 tehtävää, 6 sääntöhaaraa × 6 siementä × 72 jatkuvaa tehtävää. Ennalta lukittu protokolla experiments/learning/PROTOCOL.md, tulokset logs/learning-*/evaluation.json.

| Sääntö | Ratkaistavat 132 | Ei-triviaali 60 | Ero lukittuun (pp) | Mahdoton STOP | P4 |
|---|---:|---:|---:|---:|---|
| L0 alkuperäinen | 25 | 6 | -15,91 | 25 % | FAIL |
| L1 paikallinen DA-krediitti | 47 | 6 | +0,76 | 75 % | FAIL |
| L2 lyhyempi jälki | 45 | 6 | -0,76 | 58,3 % | FAIL |
| L3 inhiboivien painojen jäädytys | 15 | 7 | -23,48 | 33,3 % | FAIL |
| L4 palkkioennustevirhe | 51 | 7 | +3,79 | 66,7 % | FAIL |
| L4C tapahtumaportti ilman ennustetta | 50 | 6 | +3,03 | 83,3 % | FAIL |

L4 on paras tässä aineistossa, mutta voittaa parhaan ei-oppivan ei-palautteen 50/132 vain yhdellä tehtävällä. L4:n seed-bootstrap 95 % ero lukittuun: 0–8,33 pp. Se ei ole todistus yleisestä oppimisesta; L4C:n lähes sama tulos kertoo, että palautteen ajoitus ja portitus saattavat selittää parannusta yhtä hyvin kuin itse odotteen laskenta. L3:n epäonnistuminen kyseenalaistaa yksinkertaisen inhibitiopainojen jäädyttämisen. L5-yhdistelmää ei toteutettu, koska protokollan vaatima kahden erillisen todennetun hyödyn näyttö ei täyttynyt. Ei rajan alentamista eikä tuloksilla valittua uutta parametria kesken kokeen.

## Laskenta

Atomic05:n 10 neuronin kanoninen tila 57 tavua; 10/64/256 teknistä kokoa, 10/50/100 % synapsitiheyden toivekuormat, 0/1/5/10/25/50/100 % laukaisutiheyden toivekuormat (todellinen kokonaislukumäärä kirjattu). 63 kuormayhdistelmää, 18 000 bittitarkkaa tikkiä sisältäen luonnollisia ja pakotettuja laukaisuja, satunnaisia tilavaihtoja ja johdettujen bittitasojen päivitystä painomuutoksissa. Ensimmäinen benchmark hylättiin vertailunopeuden osalta: BASE käytti eri lähdesilmukkaa kuin Atomic05 ja EVENT teki tarpeetonta työtä. Korjattu ja ajettu uudelleen, ensimmäinen aineisto säilytetty. Korjatussa vaihtelevassa kuormassa 10 solun 100 % painotiheydellä 119,95 ns/tikki BASE vs 100,00 ns adaptiivinen; 64 solulla 1 994 vs 363 ns; 256 solulla 28 299 vs 2 127 ns. Näitä ei saa sekoittaa BN09:n FP32:n tai Atomic05:n aiempiin eri toteutusten ns-arvoihin. Johdetut bitplanet 10 solulla 320 tavua, enemmän kuin itse 57 tavun tila. Jos välimuistin muisti- tai päivityskustannus ylittää hyödyn, sitä ei pidetä jatkuvasti kaikilla lohkoilla. Pienten verkkojen 1/5 % pyynnöt pyöristyvät yhteen neuroniin (=10 %). Tilat valitaan mitatusta kuormasta, minimaalinen 8 tikin jakso ja 10 % hyötykynnys. Tässä suorituskykytestissä ei mitattu perf-laitteistolaskureita eikä adaptiivista nopeutta verrattu identtisellä pitkällä sekakuormalla jokaiseen kiinteään moodiin; nopeushavainto ei yksinään oikeuta pysyvää valitsimen käyttöönottoa.

FP32 100 neuronia, 6 000 tikkiä pakotetuilla ja luonnollisilla aktiivisuuksilla, BASE ja EVENT sama source-major summausjärjestys: koko looginen tila täsmäsi joka tikillä myös satunnaisesti vaihtuvassa haarassa. EVENT keskimäärin noin 72–97 µs/tikki, BASE noin 116–141 µs/tikki tällä teknisellä kuormalla. GPU:n OpenCL-alustoja ei saatu näkyviin tässä työympäristössä (clinfo -l tyhjä, /dev/dri ei suoraan näkyvissä); podmanin read-only-kysely ei käynnistynyt, koska se yrittää muuttaa runtime-hakemiston oikeuksia. RISC-V-työkalua ei löydetty tässä komentoympäristössä, eikä asennuksia tai konttimuutoksia tehty. GPU ja RISC-V eivät ole suorituskyky- tai pariteettivarmennettuja.

## Suositus

Älä kasvata verkkoa tai siirry P5/P6-oppimishyväksyntään. Tee seuraavaksi erillinen tutkimushaara, jossa kelpoisuusjälki kohdistetaan todelliseen synaptiseen/dendriittiseen kontribuutioon eikä kaikkiin samanaikaisen piikin naapureihin. Säilytä kaikki 20 kanavaa ja vertaa samaan R14/L4/L4C:hen sekä ei-oppivaan tilaan. Ensimmäinen uusi kontrolli voi olla palkkiosignaalin yhteydessä vain vaikutuksellisen synaptisen panoksen kirjaava paikallinen eligibility; ei oikean vastauksen syöttöä eikä valmista kielimallia. Tee ensin tehtävä, jossa kontrolliverkolla on riittävästi sekä onnistumisia että epäonnistumisia, ja toista kausaalinen kartoitus (parit, ryhmät, palautteen jälkeen seuraava tehtävä) ilman P4:n hyväksymisrajojen muuttamista. Nykyisillä tuloksilla impulssiaktiivisuus, kemiallinen reagoiminen ja tehtäväosaaminen eivät ole sama asia. Ne eivät todista tunteita, itsenäistä tahtoa tai tietoisuutta.

## Tiedostot

`logs/P1-*`, `logs/checkpoint-extra-*`, `logs/screen-batch-*`, `logs/Map-*`, `logs/confirm-batch-*`, `logs/cross-confirm-batch-*`, `logs/map-summary-*/causal_map.csv`, `logs/phase-masks-*`, `logs/chem-timing-*`, `logs/impulse-replay-*`, `logs/factorial-*`, `logs/learning-*`, `logs/atomic-*`, `logs/fp-switch-*`; erilliset lähdekoodit `src/r15_*.c`, toistettavat `run_*.sh`, `tests/`, `manifests/`. Epäonnistuneet CSV- ja käännöskokeet sekä ensimmäinen epäoikeudenmukainen Atomic-benchmark on säilytetty. Alkuperäisiin R01–R14-tiedostoihin tai tiloihin ei tehty muutoksia. R15 on tutkimustila, ei tuotantoversio.
