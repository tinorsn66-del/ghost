# Recovery 2 – NoGwen, erillinen kokeellinen versio

Tämä on Recovery 2:n rajattu muutos, ei FinGPT-integraatio. GwenRelay, GwenText, vanha PassiveLanguageCore ja vanha ghost_text.py -käynnistin on poistettu. Tavallinen keskustelu käyttää suoraan nykyistä L1:n semanttisen komponentin palauttamaa tekstiä. /observe, /infer ja /recall tulostavat rakenteisen JSON-paketin, eivät valmiiksi kirjoitettua keskusteluvastausta. Teknisen tuloksen eheystarkistus säilyy. Vanhoja L1:n sääntöjä, GPU-koodia, muistiskeemaa, STOP-toimintoa tai mallin käynnistystä ei muutettu; l1_semantic.py:n ohjeesta poistettiin Gwen-viittaus. Qwen on tässä väliversiossa edelleen oletuskielimalli, ei vielä FinGPT XL. Gwenin poistaminen ei ratkaise Qwenin identiteettivirhettä.

## Käyttö
Pysäytä Recovery 2 hallitusti /exit-komennolla ennen uuden kopion käynnistämistä. Pura uuteen kansioon. Käytä nimenomaisesti Recovery 2:n tietokantaa lähteenä. Ensimmäinen käynnistys kopioi tietokannan SQLite-backupilla ja tarkistaa UUID:n. Älä aja molempia samanaikaisesti. Uusi kansio käyttää omaa tietokantakopiota; se ei kirjoita takaisin vanhaan.

```bash
cd ~/Lataukset && unzip -n Ghost_Recovery2_NoGwen.zip && cd Ghost_Recovery2_NoGwen
bash run_live.sh --source "$HOME/Lataukset/Ghost_Live_Recovery2/runs/live/ghost_test.db"
```

Edellinen komento käynnistää edelleen Qwenin. Jos haluat odottaa FinGPT-integraatiota, älä käynnistä tätä versiota vielä. Testit voi ajaa ilman todellista mallia tai GPU:ta: `python3 -m unittest discover -v`.

## Varmennukset
96 Python-testiä läpäisty; testiloki mukana. Oikea SQLite ja L1-ohjelmiston testit, GPU ja mallivasteet simuloitu keskustelutesteissä. Vanhoja SQLite ResourceWarning -varoituksia esiintyy. Todellista BC-250/KoboldCpp-ajoa ei tehty. Historialliset README-tiedostot ja RC2-lähdekoodin arkisto eivät ole aktiivista koodia. Uuden mallin suomen kielen taitoa, muistinkulutusta tai yhteensopivuutta ei ole tässä testattu.
