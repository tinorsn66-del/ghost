# Ghost Recovery 3 – FinGPT Native (kokeellinen)

Pohja: Ghost_Recovery2_NoGwen.zip. Gwen ei ole aktiivisessa koodissa. KoboldCpp:n Qwen-oletus ja OpenAI-chat-pyyntö on vaihdettu FinGPT XL:n raakatekstirajapintaan `/api/v1/generate`. Mallin ilmoittaman nimen täytyy vastata FinGPT-XL-Q8_0 (mahdollinen koboldcpp/-etuliite ja .gguf-pääte hyväksytään). Ei automaattista paluuta Qweniin. Tämä on nimitarkistus, ei painojen kryptografinen todistus. Mallipainot eivät sisälly pakettiin; käytetään jo muunnettua tiedostoa.

L1:n käyttäjävuorot, rajattu muistiaineisto ja sisäiset tapahtumat serialisoidaan tekstiksi. Ei keskustelun esimerkkivastauksia eikä uutta persoonakerrosta. Malli tuottaa edelleen itse vastaustekstin; NC10:n numeerisesta tilasta ei ole opittua semanttista dekooderia, eikä merkityksen säilymistä voi vielä taata. Tästä syystä tämä on integraatiokoe, ei valmis puhdas ajatusten kääntäjä. Sisäisissä tapahtumissa [SILENCE] voi jättää viestin lähettämättä. Yksittäisessä API-pyynnössä 2048 kontekstia ja 256 uutta tokenia, tekninen asetus eikä pysyvä kommunikaatiopolitiikka. Ei työkaluoikeuksia kielimallille. Englanti on kokeellinen.

L1:n, L2:n ja L3:n alkuperäiset ohjelmistot ja neuroverkon lähdekoodi säilyvät. Alkuperäinen tietokanta kopioidaan SQLite-backupilla; UUID tarkistetaan, lähdetiedosto säilyy. Vanhoja Qwenin tuottamia viestejä ei pyyhitä muistista, ja ne voivat vaikuttaa historiaan. Ulkoinen ~/.config/ghost-ai/STOP tarkistetaan live-käynnistyksessä ja ajosilmukassa (NoGwenin käynnistimestä tarkistus puuttui). Itse käynnistetty KoboldCpp-prosessiryhmä sammutetaan poistuttaessa; ulkoista palvelinta ei sammuteta. Käytännön prosessiryhmän sammutus todellisella KoboldCpp:llä vielä testattava. Historialliset README:t ja reference-arkisto eivät ole aktiivista koodia. Mobile/web/Firefox eivät ole tämän Recovery 2 -pohjaisen CLI-kokeen aktiivisia integraatioita.

## 1. Kokeile ensin oikeaa FinGPT:tä ilman GPU:ta ja muistimuutoksia
Jätä nykyinen FinGPT KoboldCpp käyntiin porttiin 5001. Tavallisessa Bazziten terminaalissa:

```bash
cd ~/Lataukset && unzip -n Ghost_Recovery3_FinGPT_Native.zip && cd Ghost_Recovery3_FinGPT_Native
python3 fingpt_smoke.py | tee fingpt_smoke.log
free -h
```

Viisi keinotekoista kielikoetta (tervehdys, muistihaku, kysymys, englanti, keskusteluhistoria). Tulostus sisältää vastaukset ja ajat; merkityksen arviointi tehdään käsin. Ei oikean muistin lukemista eikä kirjoittamista. Jos mallin nimi ei täsmää, tarkista `curl -sS http://127.0.0.1:5001/api/v1/model`. Jos STOP on aktiivinen, testi pysähtyy. Älä poista STOP-tiedostoa vahingossa.

## 2. Kokonaisjärjestelmän koe
Pysäytä vanha Ghost normaalisti. Varmista käytettävissä oleva RAM; viimeksi vain 826 MiB, joten vapauta turhia ohjelmia ennen GPU:n käynnistystä. Älä tyhjennä swapia väkisin. Tarkista lähdetietokannan polku. Käytä viimeisimmän haluamasi Recovery 2 -muistin polkua (alla alkuperäinen Recovery 2).

```bash
distrobox enter bc250-rusticl
cd ~/Lataukset/Ghost_Recovery3_FinGPT_Native
bash run_live.sh --external-model --source "$HOME/Lataukset/Ghost_Live_Recovery2/runs/live/ghost_test.db"
```

`--external-model` käyttää jo käynnissä olevaa FinGPT:tä, ei lataa toista mallia. Ensimmäinen käynnistys kopioi tietokannan uuden paketin runs/live/ghost_test.db -polkuun. Seuraavat käynnistykset käyttävät samaa kopiota. Testaa /lang fi, hei, yksi uusi fakta, kysy faktasta, /status, /exit. Anna sisäisen toiminnan jatkua myös ilman syötettä. Tarkista ettei vanha identiteetti ole vaihtunut, ettei keskustelu keksi muistoja ja että GPU pysyy toiminnassa. Ulkoinen FinGPT jää tarkoituksella päälle /exit-komennon jälkeen. CLI-kokeen tulokset eivät automaattisesti osoita autonomista semanttista ajattelua.

## 3. Ohjelmistotestit
`bash testaa.sh` ajaa koko testisarjan. Tässä rakennusympäristössä vanhat 96 testiä ja 5 uutta testiä läpäisty erillisissä ajoissa. GPU ja malliteksti simuloitu; uusissa testeissä oikea paikallinen HTTP-palvelin, mutta simuloitu KoboldCpp-vastaus. Vanhoissa testeissä ResourceWarning-tulosteita (SQLite-yhteyksiä). Oikeaa FinGPT:tä ja GPU:ta ei ole ajettu täällä. Testilokit mukana.
