# Ghost Alpha17 Red Core RC6 – 10 % ja havaintopohjainen rekurrentti muistireaktivaatio

Kokeellinen paikallinen tutkimusversio, ei tuotantopäivitys. RC5:n 15 %:n lepotaso ei ollut tiedonkulkua. RC6:n lepotaso on valittu 10 %:iin; tämä on kokeellinen suunnitteluarvo, ei biologisesti varmennettu optimi. Sama L2-tietokanta, UUID, GNB ja ulkoinen STOP. Qwen ei osallistu päätöksentekoon. Internet, automaattinen koodin asennus ja laitteiston muutokset eivät ole käytössä.

## Muutokset

- Vanhan verkon tila keskitetään kertaluonteisesti uuteen perustasoon: säilytetään vanhat painot, oppimisnäytteet ja suhteellinen aktivaatiopoikkeama (paitsi mahdollinen rajaus alueeseen [-1,1]).
- L1 hakee muistivihjeen oikeasta opitusta yhteysverkosta ja palauttaa sitä tukevan muistijäljen osaksi rekurrentin verkon syötettä. Ei satunnaisia ärsykkeitä. Valinta painottaa vielä tarkastamattomia vihjeitä, käyntimääriä ja aktivaatiota suhteessa väsymykseen. Tämä on ohjelmoitu muistihakumenetelmä, ei itsenäisesti opittu ajattelupolitiikka.
- Vain näyttöön perustuvat yhteydet ohjaavat muistireaktivaatiota. Vastakkaisten väitteiden tukemattomia yhteyksiä ei käytetä siinä. Estävät yhteydet ja paikallinen väsymys säilyvät.
- Uudet havainnot voivat kumota aikaisemmat assosiaatiohypoteesit; peruutus kirjataan L2:een, eikä sitä lasketa oppimisnäytteeksi. Aiempi tapahtumahistoria säilyy.
- Muistireaktivaation laskuri, viimeinen vihje, perutut hypoteesit ja viimeisen uuden kognitiotapahtuman ikä näkyvät monitorissa erikseen. Muistihakua ei kirjata uutena ajatuksena.
- Vanhat RC5-testit päivitetty uuteen perustasoon; kahdeksan uutta regressiotestiä. Vanhemmat README- ja auditointitiedostot ovat historiallisia.

## Asennus ja testi (Linux, Python 3.11+)

```bash
cd "$(xdg-user-dir DOWNLOAD)"
unzip Ghost_Alpha17_Red_Core_RC6.zip -d "$HOME"
cd "$HOME/Ghost_Alpha17_Red_Core_RC6"
chmod +x testaa.sh
sha256sum -c SHA256SUMS.txt
./testaa.sh
python3 -u red_demo.py --free --offline --minutes 5 --output runs/free5
```

Toisessa terminaalissa:

```bash
cd "$HOME/Ghost_Alpha17_Red_Core_RC6"
python3 brain_monitor.py --output runs/free5 --port 8766
```

Firefox: http://127.0.0.1:8766 . Portti 8766 välttää vanhan monitorin oletusportin 8765. Monitori on vain luku ja paikallinen. Ctrl+C pysäyttää kyseisen prosessin. `--minutes` on ulkoinen testin kesto, ei ajatusten keston raja. Älä käynnistä samaa identiteettiä samanaikaisesti kahdessa prosessissa.

Pakkaa testin päätyttyä:

```bash
zip -r "$(xdg-user-dir DOWNLOAD)/Ghost_RC6_Testidata_$(date +%Y%m%d_%H%M%S).zip" runs/free5/
```

Valinnainen RC5-testimuistin kopio, EI ensimmäiseen puhtaaseen testiin:

```bash
python3 migrate_memory.py "$HOME/Ghost_Alpha17_Red_Core_RC5/runs/free5/ghost_test.db" runs/migrated/ghost_test.db
python3 -u red_demo.py --free --offline --minutes 5 --output runs/migrated
```

## Testit ja rajoitukset

57 automaattista testiä läpäisty. Puhdas 15,22 sekunnin testi: 27 neuronia, 23 perustasosta poikkeavaa, 106 assosiaatiolinkkiä, 624 muistireaktivaatiota, 4 hypoteesia, 0 kirjattua toimintavirhettä. Viimeinen uusi kognitiotapahtuma 0,169 sekuntia käynnistyksestä; 0 uutta kognitiotapahtumaa viiden sekunnin jälkeen. RC4-testimuistin kopio 15,17 s: identiteetti ja tietokannan eheys säilyivät, 26/28 perustasosta poikkeavaa neuronia, 601 muistireaktivaatiota, 0 kirjattua toimintavirhettä. Viimeinen uusi kognitiotapahtuma 0,145 s; 0 viiden sekunnin jälkeen.

**Jatkuva merkityksellinen uusi ajattelu ei ole ratkaistu.** Muistireaktivaatio korjaa mitatun toiminnallisen nollatilan silloin, kun verkolla on opittuja yhteyksiä, mutta rajallinen havaintoaineisto voi edelleen ehtyä uusien hypoteesien lähteenä. Toistuva muistireaktivaatio voi olla turhaa työtä; järjestelmä ei vielä opi valitsemaan parempaa tutkimusstrategiaa tai tuottamaan itsenäisesti uusia merkityksellisiä kysymyksiä. 10 % ei ole itsenäisesti opittu arvo. Verkko ilman näyttöön perustuvia yhteyksiä voi rauhoittua; tätä ei peitetä tekaistuilla tapahtumilla. 5/45/660 minuutin RC6-testejä ei ole tehty; suuren aineiston suorituskyky ja BC-250:n kuormitus ovat testaamatta. Kaikki 12 kognitiivista ominaisuutta eivät vielä toimi yhtenäisenä oppivana verkostona. Tietoisuutta ei ole osoitettu. Täydellistä lähdekoodin auditointia ei ole tehty.
