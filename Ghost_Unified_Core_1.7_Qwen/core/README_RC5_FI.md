# Ghost Alpha17 Red Core RC5 – 15 % perusaktivaatio

Kokeellinen paikallinen tutkimusversio. RC4:n havaintoverkko ja yhteinen SQLite-muisti säilyvät. L1 toimii edelleen ilman Qwenia. L3:n työkalut ovat luku- ja mallivertailutyökaluja. Internet, laitteiston muokkaus ja itsenäinen lähdekoodin asennus eivät ole käytössä. Ulkoinen STOP säilyy.

## Muutokset
- Kaikkien opittujen neuronien lähtö- ja tasapainoarvo on 0,15. Uudet neuronit syntyvät tähän arvoon. RC4-tietokannan sammuneet solmut alustetaan samaan arvoon kerran; vanhat havainnot, painot ja identiteetti säilyvät.
- Rekurrentti dynamiikka käyttää poikkeamaa perustasosta. 0,15 ei ole minimi eikä maksimi: aktivaatio voi laskea sen alle tai nousta sen yli. Paikallinen, aktivaatiohistoriaan perustuva vaimennus säätää vahvistusta. Perustason automaattista oppimista ei ole vielä toteutettu.
- Muistivihjeitä tarkastetaan uudelleen ilman kertakäyttölukkoa. Vihjeiden tarkastus ja rekurrentit askeleet eivät ole uusia ajatuksia. Uutta havaintoa ei keksitä keinotekoisesti.
- Assosiaatiohaku käsittelee myös pidempiä lyhyimpiä polkuja; jokaisella hypyllä on todellinen lähde. Hypoteesit eivät ole tosiasioita. Ristiriitaiset väitteet suodatetaan uusista hypoteeseista. Havaitut vastakkaiset relaatiot voivat muodostaa estäviä yhteyksiä. Tämä ei ole yleinen semanttinen inhibitiomalli.
- Monitori erottaa perustason, siitä poikkeavat solmut, muistihakukerrat, estävät linkit ja todelliset tapahtumat. Raportti sisältää ensimmäisen ja viimeisen kognitiivisen tapahtuman ajankohdan sekä ensimmäisen viiden sekunnin jälkeen syntyneiden tapahtumien määrän. Viiden sekunnin raja on vain ulkoinen mittari.

## Käyttö (Python 3.11+, Linux)

```bash
cd "$HOME/Ghost_Alpha17_Red_Core_RC5"
sha256sum -c SHA256SUMS.txt
./testaa.sh
python3 -u red_demo.py --free --offline --minutes 5 --output runs/free5
```

Toisessa terminaalissa:

```bash
cd "$HOME/Ghost_Alpha17_Red_Core_RC5"
python3 brain_monitor.py --output runs/free5
```

Firefox: http://127.0.0.1:8765 . Jos RC4-monitori käyttää porttia, sulje se tai lisää `--port 8766`. Monitori on vain luku ja paikallinen. Ctrl+C pysäyttää kyseisen prosessin. `--minutes` on ulkoinen testin kesto, ei ajatusten keston raja. Älä käytä samaa identiteettiä samanaikaisesti kahdessa prosessissa.

Pakkaa testin päätyttyä:

```bash
zip -r "$(xdg-user-dir DOWNLOAD)/Ghost_RC5_Testidata_$(date +%Y%m%d_%H%M%S).zip" runs/free5/
```

Valinnainen RC4-testimuistin kopio, EI ensimmäiseen puhtaaseen testiin:

```bash
python3 migrate_memory.py "$HOME/Ghost_Alpha17_Red_Core_RC4/runs/free5/ghost_test.db" runs/migrated/ghost_test.db
python3 -u red_demo.py --free --offline --minutes 5 --output runs/migrated
```

## Varmennetut tulokset ja rajoitukset
49 automaattista testiä läpäisty. Lyhyt puhdas testi 9,44 s: 26 solmua, 100 assosiaatiolinkkiä, 366 rekurrenttia askelta, 363 muistivihjeen tarkastusta, 4 hypoteesia, 0 kirjattua toimintavirhettä. Kaikki 26 solmua asettuivat perustasolle. Viimeinen kognitiivinen tapahtuma 0,260 s käynnistyksestä; 0 kognitiivista tapahtumaa ensimmäisen 5 s jälkeen. RC4-testimuistin kopio 6,37 s: identiteetti ja tietokannan eheys säilyivät, viimeinen kognitiivinen tapahtuma 0,337 s, 0 tapahtumaa ensimmäisen 5 s jälkeen.

Jatkuva merkityksellinen omasyntyinen ajattelu EI ole ratkaistu. Positiivinen tasapainotila ei osoita kognitiota, eikä jatkuva laskenta osoita tietoisuutta. Syvällinen mielikuvitus, pitkäaikaiset omaehtoiset tavoitteet, persoonallisuuden muodostuminen ja yleiskäyttöinen päättely ovat edelleen keskeneräisiä. 5/45/660 minuutin RC5-testejä ei ole tehty; suuren aineiston suorituskyky ja BC-250:n kuormitus ovat testaamatta. Vanhoja hypoteeseja ei automaattisesti poisteta arkistosta, vaikka uusia ristiriitaisia polkuja suodatetaan. L1:n 12 ominaisuutta eivät vielä kaikki toimi yhtenäisenä oppivana verkostona. Nykyinen toteutus ei ole tuotantopäivitys.
