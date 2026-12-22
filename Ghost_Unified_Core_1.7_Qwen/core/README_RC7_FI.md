# Ghost Alpha17 Red Core RC7 – kokeellinen kysymysten ja vaihtoehtojen arviointi

RC6:n rekurrentti verkko ja 10 % perustaso säilyvät. Uusi `inquiry.py` on osa L1:n samaa tilaa, ei erillinen tekoäly. Se käyttää L2:n SQLite-tietokantaa sekä GNB:n kautta saadun oman lähdekoodin staattisen tarkastuksen tuloksia. L1 valitsee kysymyksiä osittain neuronien aktivaation perusteella. Valmiit tutkimuskysymykset ja niiden tulokset ovat pysyviä. Qwen ei osallistu päättelyyn. RC7 ei avaa uusia verkkoyhteyksiä tai oikeuksia eikä kirjoita tai asenna omaa lähdekoodiaan.

## Käynnistys

Pura erilliseen kotihakemistoon. `./testaa.sh` (Python 3.11+ ja Linux). Käytä uutta testihakemistoa:

```sh
python3 -u red_demo.py --free --offline --minutes 5 --output runs/free5
# Toisessa terminaalissa:
python3 brain_monitor.py --output runs/free5 --port 8767
```

Avaa http://127.0.0.1:8767. Monitori on vain paikallinen lukurajapinta. STOP: Ctrl+C testiterminaalissa. Aikaraja on testin ulkoinen kesto. Vanha tuotantomuisti jätetään koskemattomaksi. `migrate_memory.py` kopioi tietokannan; käyttöohjeet `--help`.

## Uusi mekanismi ja rajat

- Olemassa olevista suunnatuista is_a-suhteista sekä staattisista import-suhteista muodostetaan epäsuoria reittejä koskevia kysymyksiä.
- Jokaisesta kysymyksestä tallennetaan vaihtoehtoiset hypoteesit ja lasketaan, säilyykö reitti poistettaessa yksittäinen kaari kuvitteellisesta verkosta. Tämä ei poista todellista tiedostoa eikä suorita koodia.
- Kysymykset ja arvioinnit ovat `reflection`-tietueita, joiden luottamusarvo on 0, eivät havaintoja tai koulutusnäytteitä. Lähdeviitteet osoittavat alkuperäiseen havaintoaineistoon. Staattinen import ei todista ajonaikaista riippuvuutta, eikä puuttuva reitti todista todellisen maailman välttämättömyyttä.
- Relevantin havaintoverkon muuttuessa vanha tulos merkitään vanhentuneeksi. Ristiriitaiset väitteet huomioidaan. Identtinen graafi tai irrallinen havainto ei luo uutta kysymystä.
- Kysymysten haku on tällä hetkellä äärellinen, kaavamainen graafialgoritmi. Laajan tietoverkon tapauksessa reittien ja kysymysten määrä voi kasvaa neliöllisesti. Aineiston luonnollisen kielen semanttinen tulkinta, yleinen mielikuvitus ja avoin generatiivinen kognitio eivät ole toteutuneet. Ei lupauksia tietoisuudesta.

## Varmennus

65 automaattista testiä läpäisty. 15,12 s puhdas toimintatesti: 23 kysymystä, 23 arviointia, 5 assosiaatiohypoteesia, 0 kirjattua toimintavirhettä, 13/30 aktiivista neuronia loppumittauksessa, 637 muistireaktivaatiota. Viimeinen kognitiotapahtuma 0,351 s, ei tapahtumia 5 s jälkeen. **Jatkuvan uuden ajattelun tavoite ei täyttynyt.** Muistireaktivaatio ei ole uusi ajatus. Vanhan paikallisesti luodun RC6-testitietokannan kopiointi ja päivitys varmennettu. Katso audit/RC7_*.

5 min, 45 min ja yli 10 h testit sekä BC-250-testaus tekemättä. Selainmonitorin JSON-rajapinta testattu, ei koko graafista selaintestausta. Täydellinen koko historiallisen koodin auditointi ei sisälly tähän päivitykseen.
