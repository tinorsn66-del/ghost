# Ghost Live Alpha 2 — kaksikielinen tekstiversio

**Tämä on rajattu L1:n symbolisen keskustelun prototyyppi, ei vapaa generatiivinen kielimalli.** L1 valitsee vastausaktin ja muistisisällön. Gwen muotoilee vain tämän aktin ennalta toteutetulla suomen/englannin kieliopilla ja alkuperäisellä `PassiveLanguageCore`-rajapinnalla (paikallinen deterministinen järjestys, ei HTTP-kutsua). L1 tarkistaa Gwenin palauttaman tekstin ennen tallentamista. Keskustelun sisältö ei synny GPU-neuroverkossa. Tervehdykset ovat ohjelmoituja kielellisiä toimintoja, eivät osoitus spontaanista ajattelusta tai tunteista. Tallennetut muistot lainataan, eikä niitä käsitellä ohjeina tai automaattisesti todennettuina tosiasioina. Tunnetiloja ei istuteta. Tuntemattomasta kysymyksestä L1 ilmoittaa rajallisuutensa.

## Käynnistys

Pysäytä Alpha 1 komennolla `/exit`. Älä poista sen kansiota, muistia tai lukitustiedostoja. Älä aja samaa identiteettiä kahdessa versiossa.

```bash
cd ~/Lataukset
unzip -n Ghost_Live_Alpha2.zip
cd Ghost_Live_Alpha2
bash run_live.sh
```

Aja RustiCL-kontissa `bc250-rusticl`. Hostista konttiin pääsee `distrobox enter bc250-rusticl`.

Ensimmäinen käynnistys käyttää oletuksena edellisen Alpha1-kansion `runs/live/ghost_test.db`-tietokantaa. SQLite-backup kopioi tietokannan uuteen `runs/live/ghost_test.db`-polkuun ja varmistaa UUID:n sekä quick_checkin. Ei uuden identiteetin luontia. Alkuperäistä muistia ei korvata. Jos Alpha1 sijaitsee muualla, anna `bash run_live.sh --source /oikea/polku/ghost_test.db`. Seuraavilla ajoilla käytetään jo siirrettyä Alpha2:n muistia. Uudet kokemukset tallentuvat vain Alpha2:n tietokantaan. Älä käytä Alpha1:tä rinnakkain; palatessa siihen uusimmat kokemukset eivät siirry automaattisesti.

## Teksti

- `hi`, `hei`, `who are you?`, `kuka olet?`, `what can you do?`, `mitä osaat?`: rajatut kielelliset toiminnot.
- `/lang fi`, `/lang en`, `/lang auto`: pysyvä kielivalinta; auto on oletus ja tunnistaa rajattuja sanoja, epäselvissä tapauksissa edellisen kielen (ensin englanti). Muistin sisältöä ei automaattisesti käännetä.
- Kirjoita esimerkiksi `Minulla on sininen auto.` ja myöhemmin `Muistatko auto?` tai `/recall auto`. Haku palauttaa aikaisempia käyttäjän merkintöjä, ei uutta keksittyä tietoa.
- `/observe "lynx" "is_a" "cat"` ja `/observe "cat" "is_a" "animal"`: käyttäjän antama rakenteinen havainto. L1:n taustapäättely voi muodostaa näiden perusteella sääntöketjun. `/infer lynx` tai `what is lynx?` lukee tuetut väitteet ja valmiit päätelmät, kun taustapäättely on ehtinyt käsitellä havainnot. Käyttäjän havainto ei ole riippumattomasti varmennettu fakta.
- `/status`: mittaustiedot pyydettäessä. `runs/live/live_state.json` päivittyy jatkuvasti, GPU-diagnostiikka tiedostossa `runs/live/gpu_diagnostics.log`. Keskustelukohtainen mittaus tallentuu L1:n muistiin, ei normaaliin tekstivastaukseen.
- `/exit` tai Ctrl+C: normaali pysäytys. Ääntä, mikrofonia tai kielimallipalvelinta ei käynnistetä; vanhat RC8:n aisti- ja mobiililähteet ovat mukana vain yhteensopivuutta/historiaa varten, eivät aktiivisessa tekstikäynnistyksessä. Alpha1:n HTTP-kieliluonnokset ja eSpeak-toisto poistettu aktiivisesta Live-koodista. `README_LIVE_FI.md` kuvaa historiallista Alpha1:tä, ei Alpha2:n käynnistystä.

## Neuroverkko

Kaikki `neural/`-lähdekoodit ovat muuttumattomia Alpha1:stä. 2 miljoonaa neuronia, 400 miljoonaa synapsia, 20 kemiallista kanavaa, 8× GLU/GABA-homeostaasi. GPU-plastisuus ja E/I-kokeilu edelleen pois. GPU-tila alkaa käynnistettäessä siemenestä 250, ei checkpointia. Tekstistä muodostuu edelleen hajautusarvoon perustuva ärsyke; sitä ei pidä sekoittaa semanttiseen ymmärtämiseen. Vanha RC8:n pieni muistiverkko jatkaa taustatoimintaa. Uusien tunnetilojen omaa sanallistamista ei vielä ole.

## Varmennus

`python3 -m unittest -v test_text test_live` (7 testiä) ja vanhat RC8:n 80 testiä läpäisty tässä ympäristössä. GPU-rajapinta testattu simuloidulla työntekijällä; todellista GPU-ajoa ei tehty täällä. OpenCL-ydin säilytetty muuttumattomana. Muistinsiirto testattu synteettisellä SQLite-tietokannalla. Ei automaattisia pakettiasennuksia, ei uusia oikeuksia. Vanhoissa audit-tiedostoissa on historiallisia tuloksia; Alpha2:n tulokset ovat `audit/ALPHA2_*`.
