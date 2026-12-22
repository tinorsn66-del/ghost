# Recovery 4.2 – Memory Bridge

Kokeellinen korjaus Recovery 4.1:n pohjalta. GPU-neuroverkkoa, FinGPT Large -mallia, KoboldCpp:tä ja STOP-toimintoa ei muutettu.

## Palautus
Sammuta kaikki samalla UUID:llä toimivat Ghost-prosessit. FinGPT:n voi jättää päälle. Uuden paketin hakemistossa:

```bash
python3 restore_memory.py \
  "$HOME/Lataukset/Ghost_Recovery41_Identity_Bridge/runs/live/ghost_test.db" \
  runs/live/ghost_test.db --cutoff 12993 --name SILVENSE
```

Työkalu varmistaa, että tapahtuma on alkuperäinen historiallinen nimiehdotus. Alkuperäisestä SQLite-tietokannasta luetaan l2_experience-rivit tunnukseen 12993 saakka, tunnus mukaan lukien. UUID säilyy. Vanhaa tietokantaa ei muuteta; kohdetta ei ylikirjoiteta. Vanhoja johdettuja tauluja, verkon opittuja painoja, laskureita, tehtäviä tai identiteettirekisterin tilaa ei kopioida, vaan L1 käsittelee säilytetyn aineiston uudelleen käynnistyksen jälkeen. Tämä ei ole tarkka historiallinen tilannevedos. Aiemman nimen ehdotus säilytetään lähteineen, ei automaattisesti vahvistettuna nimenä. Palautus ei vaikuta FinGPT:n esikoulutukseen tai ulkoisiin tiedostoihin. Muistihaku voi aluksi olla puutteellinen verkon rakentuessa uudelleen.

```bash
bash run_live.sh --external-model --lang fi --trace-language
```

Käynnistä ilman `--source`, jotta palautettu tietokanta otetaan käyttöön. `/identity` näyttää palautetun ehdotuksen. Jos omistaja erikseen haluaa vahvistaa historiallisen nimiehdotuksen, olemassa oleva `/identity-confirm 12993 SILVENSE` on käytettävissä; se kirjaa vahvistajan, eikä todista itsenäistä valintaa.

## Muutokset
- Virheellinen UTF-8 / surrogateescape käsitellään tekstirajalla; irralliset virheelliset tavut korvataan U+FFFD:llä. Lokin JSON kirjoitetaan turvallisesti.
- Aikaisempi keskustelumuisti ei enää katoa vain siksi, että istunto vaihtuu. Muistimerkinnöistä valitaan sanahakuun ja rc4_evidence/rc4_link-assosiaatioihin perustuvia ehdokkaita. Assosiaatio on hakuvihje, ei väite.
- Nykyisen istunnon hyväksyttyjä vastauksia voidaan jälleen käyttää roolimerkittynä keskusteluhistoriana, ei faktatietona. Vanhan istunnon generoitua tekstiä ei palauteta yleiseen syötteeseen. Toisto- ja merkkisilmukoiden tarkistus säilyy.
- Rajallinen nimiristiriidan tunnistin hylkää eräitä ilmeisiä ristiriitoja. Se ei ole täydellinen merkityksen tarkistus ja voi hylätä myös hyväksyttäviä vastauksia. Uuden nimen automaattista vahvistusta ei tehty.
- Yleinen keskustelu säilyy FinGPT:n tuottamana; uusia valmiita kysymys-vastauspareja ei lisätty. Aiemmat rekisteripohjaiset identiteettikomennot säilyvät.

## Testit ja rajat
`python3 -m unittest -v test_memory_bridge test_identity_bridge test_semantic_bridge test_fingpt_native test_recovery`: 24/24 läpäisty. Testit käyttävät väliaikaisia SQLite-tietokantoja ja simuloitua mallia/GPU:ta. Varsinaista käyttäjän tietokantaa, GPU:ta ja FinGPT-ajoa ei ollut käytössä. Täyttä regressiosarjaa ei ajettu. Vanhoja testilokeja säilytetään historiallisina. L1:n symbolisen verkon hakuvihjeet eivät todista GPU-neuroverkon semanttista kytkentää. Diagnostiikkaloki voi sisältää yksityistä tekstiä; tarkista ennen jakamista.
