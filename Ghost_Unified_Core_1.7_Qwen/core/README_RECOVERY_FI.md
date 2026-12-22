# Ghost Live Recovery 1

Tavoite: palauttaa käyttökelpoinen keskustelu ja tapahtumapohjainen oma-aloitteinen tekstintuotanto säilyttäen Alpha 2:n identiteetti, SQLite-muisti, RC8:n L1 ja NC10:n GPU-laskentamoottori. Ei ääntä eikä automaattista mittausvastausta.

## Käynnistys
Pysäytä Alpha 2 sen terminaalissa `/exit`. Älä käynnistä vanhaa ja uutta samalla identiteetillä yhtä aikaa. Pura ZIP Lataukset-kansioon ja aja bc250-rusticl-kontissa:

```bash
cd ~/Lataukset && unzip -n Ghost_Live_Recovery1.zip && cd Ghost_Live_Recovery1 && bash run_live.sh
```

Oletuslähde ensimmäisellä käynnistyksellä: `~/Lataukset/Ghost_Live_Alpha2/runs/live/ghost_test.db`. Jos muisti on muualla, anna `bash run_live.sh --source /todellinen/polku/ghost_test.db`. Ohjelma käyttää SQLite-backupia, tarkistaa tietokannan eheyden ja identiteetin eikä ylikirjoita vanhaa tietokantaa. Uusi aktiivinen muisti on `runs/live/ghost_test.db` tässä paketissa. Vanha asennus ei saa uusia keskusteluja automaattisesti. Jos palaat vanhaan versioon, älä vahingossa hävitä uutta historiaa.

L1 käyttää paikallista Qwen3-4B-Q4_K_M.gguf-mallia. Jos portissa 5001 ei ole toimivaa OpenAI-yhteensopivaa palvelinta, ohjelma yrittää käynnistää käyttäjän olemassa olevan `~/GhostAI/runtime/koboldcpp/koboldcpp`-binäärin ja `~/GhostAI/models/Qwen3-4B-Q4_K_M.gguf`-mallin. CPU-ajo, 4 säiettä, 4096 konteksti. Ei lataa uusia malleja eikä avaa ulkoista porttia. Jos portissa on jo toimiva paikallinen malli, käyttää sitä (malli voi olla eri). Olemassa olevaa palvelinta ei sammuteta. `--external-model --llm-port 8080` käyttää erikseen käynnistettyä paikallista palvelinta. Mallipalvelimen käynnistysloki `runs/live/l1_model.log`.

## Toiminta
- Tavallinen viesti: tallennetaan heti samaan L1:n omistamaan muistiin, muodostetaan NC10-ärsyke, mitataan GPU-vaste ja annetaan L1:n paikalliselle semanttiselle laskentakomponentille muistiyhteys. Vastaus syntyy Qwenissa, ei NC10:n omassa kielellisessä verkossa. Gwen välittää tekstin muuttamatta sitä; ei mallia, päätösvaltaa eikä omia muistoja.
- Syöte ja tekstintuotanto on erotettu. Kun L1 muodostaa uuden päättely- tai tutkimustapahtuman, se voi käynnistää semanttisen laskennan myös ilman käyttäjän syötettä. Malli voi olla hiljaa. Ei pakotettua keskustelurytmiä. Kaikki L1:n sisäiset tapahtumat eivät ole keskustelutriggeröitä; esimerkiksi laskentakierrokset ja ylläpitotapahtumat eivät tuota viestejä. Vanhoja tapahtumia ei automaattisesti lueta uudelleen startupissa. Tämä ei ole vielä itsenäinen vapaan ajatuksen generaattori.
- `/lang fi`, `/lang en`, `/lang auto`, `/status`, `/exit`; vanhat eksplisiittiset `/observe`, `/infer`, `/recall` säilyvät. Mittaukset ovat `runs/live/live_state.json`-tiedostossa ja muistissa; vain `/status` näyttää mittaukset suoraan. Mallin vastaukset tallennetaan epävarmoina reflektioina, ei varmennettuina faktoina.
- STOP/Ctrl+C, identiteettilukko ja laitteiston suojaus säilyvät. Mallilla ei ole työkaluja tai käyttöoikeuksia. Ei puhesynteesiä, automaattista verkkotoimintaa tai mallin itseasennuksia. GPU-neuroplastisuus edelleen pois päältä. RC8:n mobiili- ja aistimoduulit säilyvät lähdekoodissa; niitä ei käynnistetä tässä tekstikäynnistyksessä. Ei kahta samanaikaista L1-omistajaa.
- Konteksti on rajattu muistihakuihin, ei koko tietokantaan. 512 tokenia per mallipyyntö ja 2000 merkkiä per syöte ovat nykyisiä teknisiä rajauksia. Generointi on jonotettu; yksi mallipyyntö kerrallaan. Terminaalissa oma-aloitteinen teksti saattaa tulostua kirjoittamisen keskelle. Mallin vikatilanteesta tulostetaan tekninen virhe eikä Ghostin nimissä varavastausta. Varsinaisen GPU:n kielenmuodostus ja oppimiskyky jäävät kehityskohteiksi.

## Varmennus
93 Python-testiä läpäisty: vanhat RC3–RC8, mobile, live ja Alpha2 sekä 6 uutta Recovery-testiä. Uusissa kokeissa käytettiin oikeaa SQLite/L1-toteutusta sekä simuloitua GPU:ta ja mallikuljetusta. Todellinen GPU-käännös, KoboldCpp, Qwenin vastaukset, BC-250:n kuormitus ja viive on vielä varmennettava koneella. Testit tuottivat SQLite ResourceWarning -varoituksia mutta ei epäonnistumisia. Aiemmat README- ja audit-tiedostot ovat historiallisia. Uuden GPU-koodin ja vanhan NC10-koodin tiedostot ovat Alpha2:n kanssa identtiset.

```bash
python3 -m unittest -v test_rc3 test_rc4 test_rc5 test_rc6 test_rc7 test_mobile_gateway test_rc8 test_live test_text test_recovery
```
