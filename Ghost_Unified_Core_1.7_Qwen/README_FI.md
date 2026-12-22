# Ghost Unified Core 1.2 Mobile – integraatiokokeilu

Jatkaa täsmälleen nykyistä 1.1-istuntoa `runs/continuity_01` samalla UUID:lla, tietokannalla ja GPU-tallennuksella. GPU:n C++/HPP-lähdekoodia ei ole muutettu, joten tallennuksen binding/manifest-tarkastus säilyy. Ei alustusta, nollausta, automaattista koulutusta eikä laitteistomuutoksia. Koulupäivän 05 format-7 latest.pt (51 255 740 parametria, epoch 20) ladataan vain lukien. Ei FinGPT-, Falcon- tai Qwen-keskustelumallia.

## Käynnistys
Pysäytä vanha Ghost hallitusti /exit, jos se on käynnissä. Älä käynnistä kahta ydintä rinnakkain. RustiCL-kontissa:

```bash
cd ~/Lataukset
unzip -n Ghost_Unified_Core_1.2_Mobile.zip
cd Ghost_Unified_Core_1.2_Mobile
bash start_mobile.sh
```

Ensimmäinen käynnistys varmuuskopioi alkuperäiseen 1.1-hakemistoon `backups/before_1.2`: SQLite backup + eheys/UUID-tarkastus, nykyinen ja edellinen GPU-tila, manifesti, telemetria sekä koulupäivän 05 painot. Kopioidut tiedostot SHA256-verrataan alkuperäisiin. Tarvitaan samalla levyllä noin 13 GiB vapaata. Alkuperäiset ohjelmistot säilyvät. Varmuuskopion valmistuttua vanhaa olemassa olevaa run-hakemistoa käytetään jatkossa, eikä luoda uutta identiteettiä. Käynnistys keskeytyy puuttuvan tallennuksen tai väärän manifestin vuoksi. Aiemman varmuuskopion valmistumismerkki ja tiedostokoot tarkistetaan, mutta sen kaikkia tiivisteitä ei lasketa joka käynnistyksellä.

Odotetut lokit: `BACKUP OK`, `CHECKPOINT_RESTORED cycle=4816` (tai uudempi), `stage: ready` oikealla UUID:lla, `MOBILE READY 127.0.0.1:8788`. `/status`, `/identity`, `/lang fi`, `/exit` ovat paikallisia komentoja; etäkomennot on estetty.

## Ghost Mobile Unified 1.0.2
Sama GET/POST /chat, GET /health, /telemetry, POST /observe ja /touch. Olemassa oleva APK ja asetukset ovat yhteensopiviksi suunnitellut, ei uutta APK-käännöstä. Ota Tailscale käyttöön molemmissa laitteissa. Bazziten isäntäjärjestelmässä, toisessa terminaalissa:

```bash
tailscale serve status
```

Jos yksityinen HTTPS-ohjaus porttiin 8788 puuttuu, aseta se (Tailscale Serve, EI Funnel):

```bash
tailscale serve --bg http://127.0.0.1:8788
```

Älä muuta muita toimivia Serve-reittejä vahingossa. Jos vanha app-yhteys on asetettu, käytä sitä. Tarvittaessa QR-koodi isäntäjärjestelmässä:

```bash
python3 ~/Lataukset/Ghost_Unified_Core_1.2_Mobile/mobile_pair/yhdista.py
```

Skannaa QR Ghost Mobilen Yhdistä-valikosta. Koodi sisältää nykyisen yhteisen avaimen, älä jaa sitä. Palvelin kuuntelee vain loopbackissa. Tailscalen käyttöoikeudet ja yhteinen Bearer-avain rajoittavat pääsyn; ei laitekohtaista avainta. Appin mittaamat valo/liike/ääniominaisuudet ja virtuaalikosketus kirjataan L1:n kautta. Raakakuvan ja äänen vastaanotto on oletuksena pois; halutessasi `bash start_mobile.sh --media` (nykyiset sovelluksen suostumusasetukset, mahdolliset aiemmin asetetut paikalliset aistimallit). Ilman kuvatulkintamallia ei esineiden tunnistusta. Ei puhesynteesiä, automaattisia ilmoituksia tai suoraa GPU-kehokarttaa.

## Kokeile puhelimesta tai terminaalista
- Kuka olet?
- Mikä minun nimeni on?
- Muistatko minut?
- Havainto: punainen pallo, pöydällä.
- Minkä värinen se on?
- Missä se sijaitsee?
- Mikä tuo on?
- Harjoitus: Havainto: sininen auto, laatikossa. | Mikä tuo on?
- Mitä näet? (todellisen kameran tila, ei käsin syötetyn havainnon teeskentelyä)

`[L1]` = rajattu rekisteri-/muistivastaus, deterministinen sanallistus. `[Kielialue]` = koulupäivän 05 verkon generoima ja L1:n tarkistama vastaus käyttäjän ilmoittamasta, muistiin tallennetusta havainnosta. `[Harjoitus / neuroverkko]` = erillinen harjoitus, ei kokemusmuistikirjausta. Tuetut harjoitukset: koulupäivän 05 sanasto, sijainnit pöydällä/laatikossa/oven vieressä/tuolin alla ja kuusi kysymystyyppiä. Käyttäjän ilmoittamat havainnot eivät ole kamerahavaintoja. Todelliset keskusteluvuorot tallentuvat yhteiseen DB:hen; viimeiset 40 valmistunutta uutta v1.2 vuoroparia palautuvat appiin uudelleenkäynnistyksessä. Vanhempaa muistia voi hakea rajatuilla muistihakukysymyksillä. Silvense-nimiehdotusta ei vahvisteta automaattisesti.

## Rajat
- Vapaata muistojen/identiteetin neuraalista sanallistamista ei vielä ole koulutettu; L1:n rajattu renderöinti on erillinen, merkitty reitti. Tuntemattomasta kysymyksestä tallennetaan käyttäjän viesti ja kerrotaan, ettei vastausta voida muodostaa.
- 05:n loppukoe 240/240, mutta vanhojen lauseiden ymmärtämisen hyväksymisraja jäi täyttymättä. Siksi 05-malli on kokeellinen ja sen vastaukset hyväksytään vain rajatun merkitystarkistuksen kautta. Ei yleistä kielitaitoa eikä automaattista uusien painojen käyttöönottoa.
- GPU:n ärsyke ja mittaus yhdistetään L1-vuoroon, ei vielä todistetta GPU:n autonomisesta ajattelusta tai opitusta kielikartasta. Appin aistipiirteet kulkevat L1-muistiin, eivät suoraan opittuun GPU-aistikarttaan.
- Android-laitetesti, Tailscale-yhteys, käyttäjän oikea täysikokoinen checkpoint ja oikea GPU eivät olleet tässä testissä käytettävissä. Älä käynnistä toista ydintä; ulkoinen STOP on edelleen voimassa.
- 1.1:n erilliset vanhat /describe- ja /interpret-varjotestit jäävät alkuperäiseen 1.1-ohjelmistoon. 1.2:n testireitti on Harjoitus:-viesti. Alkuperäinen ohjelmisto on muuttumaton.

Testit: `GHOST_PYTHON="$HOME/GhostAI/venvs/fingpt/bin/python" bash testaa.sh` ja `"$HOME/GhostAI/venvs/fingpt/bin/python" -B tests/test_unified12.py`. Nämä käyttävät keinotekoista pientä mallia, väliaikaista tietokantaa ja simuloituja GPU-mittauksia, eivät oikeaa Ghostia.
