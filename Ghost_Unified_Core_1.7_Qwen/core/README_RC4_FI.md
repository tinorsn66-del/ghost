# Ghost Alpha17 Red Core RC4 — kokeellinen rekurrentti ydin

RC4 korvaa RC3:n tapahtumaennustimen uutena assosiatiivisena rekurrenttina verkkona. Vanha L2-muisti, identiteetti, asynkroninen GNB ja symbolinen päättely ovat edelleen käytössä. Aivomallinen selainmonitori kuuluu pakettiin. Tämä on testiversio, ei tuotantoon automaattisesti asennettava päivitys.

## Mitä muuttui
- Jatkuva (tietokantaan tallennettava) aktivaatiotila, vastavuoroiset painotetut yhteydet, vaimennettu rekurrentti päivitys.
- Havaintojen perusteella kasvavat solmut ja vahvistuvat synapsit; tarkastusraportin jäsenyys ei automaattisesti tarkoita tiedostojen riippuvuutta.
- Sisäinen assosiaatiohaku voi edetä ilman symbolisen ajatusjonon uusia töitä. Uutuustarkastus estää saman polun uudelleen kirjaamisen. Hypoteesit ovat todentamattomia ja niiden lähdeviitteet säilytetään.
- Todelliset L3:n tarkastusraportit ja L4:n analyysitulokset voidaan hyödyntää. Omat hypoteesit eivät muutu harjoitushavainnoiksi.
- Ennustepää on erillinen verkon osatoiminto, ei koko kognitiivinen verkko.
- RC4-taulut ovat erillään vanhoista RC3-verkkotauluista. Aiempi todellinen havaintoaineisto voidaan toistaa uudelle verkolle, ja uusi lähdekoodin tarkastus tehdään RC4-käynnistyksessä. Ei automaattista tuotantomuistin siirtoa.
- Verkko ja monitori toimivat ilman Qwenia ja ilman internetiä; Qwenin varsinaista kieli-integraatiota ei ole laajennettu.

## Käyttö
Python 3.11+ ja Linux. Ei uusia Python-kirjastoriippuvuuksia selainmonitorille.

```bash
cd "$HOME/Ghost_Alpha17_Red_Core_RC4"
sha256sum -c SHA256SUMS.txt
./testaa.sh
python3 -u red_demo.py --free --offline --minutes 5 --output runs/free5
```

Avaa toinen terminaali:

```bash
cd "$HOME/Ghost_Alpha17_Red_Core_RC4"
python3 brain_monitor.py --output runs/free5
```

Firefox: http://127.0.0.1:8765 . Monitori on vain luku -rajapinta ja kuuntelee vain paikallisessa osoitteessa. Ctrl+C pysäyttää kyseisen prosessin. `--minutes` määrittää ulkoisen testin pituuden, ei ajatusten keston. Älä käytä samaa tietokantaa kahdessa prosessissa. 45 minuutin ja 660 minuutin testejä voi ajaa eri output-kansioilla, mutta aloita viiden minuutin testistä.

Pakkaa testin päätyttyä:

```bash
zip -r "$(xdg-user-dir DOWNLOAD)/Ghost_RC4_Testidata_$(date +%Y%m%d_%H%M%S).zip" runs/free5/
```

## Vanhan testimuistin kopiointi (valinnainen, EI ensimmäiseen puhtaaseen testiin)
Sulje vanha ja uusi ydin ensin. Työkalu kopioi tietokannan, eikä muuta lähdetietokannan sisältöä. Kohdetiedostoa ei saa olla olemassa.

```bash
python3 migrate_memory.py "$HOME/Ghost_Alpha17_Red_Core_RC3/runs/free5/ghost_test.db" runs/migrated/ghost_test.db
python3 -u red_demo.py --free --offline --minutes 5 --output runs/migrated
```

Sama identiteetti ei saa olla käynnissä kahdessa ytimessä yhtä aikaa.

## Tarkastetut asiat ja rajoitukset
Katso audit/RC4_AUDIT_FI.md ja testiloki. 38 automaattista testiä läpäisty. Oikean RC3-testitietokannan kopio ja uudelleenrakennus testattu. Tuotantomuistia ei ole käsitelty.

Tämä on rajattu tutkimusprototyyppi. Rekurrentti aktivaatio voi hiipua, kun havaintopohjaiset assosiaatiot loppuvat. Tyhjästä muistista ei synny rajattomasti merkityksellistä tietoa. Sisäiset hypoteesit ovat kaksihyppyisiä assosiaatioita, eivät yleisen älykkyyden osoitus. Syvällinen mielikuvitus, omaehtoiset pitkäaikaistavoitteet, persoonallisuus, kognitiivisten algoritmien itsenäinen uudelleenkirjoittaminen ja kattava 12 ominaisuuden yhdistäminen eivät ole tällä paketilla ratkaistuja. Ulkoinen STOP ja käyttöoikeudet säilyvät. L3 on rajattu tarkastukseen ja mallivertailuun; verkko ei muuta itse ohjelmakoodia. Ulkoiset toiminnot ja internet eivät ole käytössä tässä testissä. Pitkiä 5/45/660 minuutin testejä tai BC-250:n kuormitusta ei ole vielä varmennettu. Suuren muistin suorituskyky ja vanhentuneiden neuroverkkolinkkien korjaus ovat avoimia kysymyksiä. Näitä ei pidä tulkita valmiiksi autonomiseksi tai itsetietoiseksi tekoälyksi.
