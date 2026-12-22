# Ghost Alpha17 Red Core RC8 – Perception Preview

RC7-pohjainen kokeellinen kehitysversio, Ghost Mobile RC8.3:n kanssa. Yksi L1 omistaa pysyvän tilan. L4:n mallit tulkitsevat aisteja, eivät päätä toiminnasta. L2 säilyttää kokemukset, L3:n alkuperäinen rajattu kehityslaboratorio säilyy.

## Muutokset

- L1:n vuorottelu neural/symbolic/inquiry/sensory inquiry -käsittelyjen välillä. Tuloksetonta kallista muistihakua jarrutetaan enintään 250 ms, uusien oppimisnäytteiden saapuessa jarrutus nollautuu. Tämä on suorituskykymuutos, ei kognitiivinen WAIT, aikaraja tai STOP. Alkuperäinen STOP ja laitteiston suojaukset säilyvät.
- Tutkimuslaajennus: mielivaltaiset havaittujen suhteiden graafit (ei automaattista transitiivisuutta), ominaisuuksien muutokset ja prequential-ennustetesti, eksplisiittiset ristiriidat, mallin ehdottamien käsitteiden toistuvuus, saman puhelinistunnon ajallisesti päällekkäiset kuva- ja äänitulkinnat. Lähde-ID:t säilyvät, avoimet kysymykset ja arvioinnit tallentuvat pysyvästi. Viimeaikaiset tutkimusikkunat ovat laskentaa rajaavia otoksia, eivät muistojen poistoa. Uusia kysymyksiä ei keksitä vain pitämään tapahtumamittaria aktiivisena. Ei yleistä avointa tutkimuskykyä tai tietoisuustestiä.
- RC8.3 Android: kamera ja mikrofoni erikseen tai rinnakkain; erilliset rajatut lähetysjonot, n. 1 JPEG/s ja n. 3 s PCM-jaksot (16 kHz, mono, s16le), laitteen tallennusaikaleimat. Käyttäjän erillinen lupa raakamedialle. Jonot korvaavat vanhan odottavan näytteen ruuhkassa; kyse ei ole vielä häviöttömästä videosta tai äänestä. Vanhat piirrehavainnot toimivat edelleen. Ei taustalla kuvaamista tai kuuntelua, etäohjausta, kaiutintoistoa tai kaksisuuntaista puhetta tässä julkaisussa.
- L4-kuvamalli Ollama, L4-ääni paikallinen AST AudioSet ja faster-whisper. Vaihtoehto vain puheelle: whisper.cpp. Tulkinnat ovat epävarmoja mallituotoksia, eivät varmistettuja väitteitä eikä niitä syötetä vanhan RC7-ennustemallin faktakoulutukseen. L1 tutkii niitä erillisessä, samassa L2-muistissa olevassa tutkimusmekanismissa. Raakakuva/-ääni ei mene SQLite-tietokantaan eikä tapahtumalokiin. Mallin teksti, tunnisteet ja litterointi jäävät muistiksi ja lokeihin. Viimeiset esikatselukuvat ovat paikallisessa käyttäjän suojatussa ajonaikaisessa hakemistossa, poistetaan normaalissa STOPissa ja vanhentuessaan. Kesken oleva mallipyyntö voi valmistua pysäytyksen jälkeen. Ei pilvipalveluja tunnistuksessa; asennus lataa mallit. Älä käytä pilvimallia.
- Monitori valitsee raportin ilmoittaman istunnon eikä epäonnistunutta uudempaa istuntoa. Uusi /senses-näkymä näyttää tuoreen ja viimeksi tulkitun kamerakuvan, RMS-aikajanan, mallin luokittelu- ja litterointiarviot, viiveet sekä L1:n tutkimustuloksen. Ei objektien tarkkoja rajauslaatikoita tai seurantaa.

## Asennus – säilytä RC7-muisti

Pura toimitettu ZIP kotihakemistoon. Paketti luo `~/Ghost_Alpha17_Red_Core_RC8` ja `~/GhostMobile_RC8.3`.

1. Suorita uuden Coren testit:
   ```bash
   cd ~/Ghost_Alpha17_Red_Core_RC8
   bash testaa.sh
   ```
2. Pysäytä vanha RC7 mobile_demo.py sen omassa terminaalissa Ctrl+C. Tarkista ettei portti 8788 ole enää käytössä: `ss -lntp | grep ':8788'`. Älä poista lukitustiedostoja. Kopioi halutessasi sama identiteetti ja muisti uuteen hakemistoon (ei ylikirjoita olemassa olevaa tietokantaa):
   ```bash
   cd ~/Ghost_Alpha17_Red_Core_RC8
   python3 migrate_memory.py "$HOME/Ghost_Alpha17_Red_Core_RC7/runs/mobile_live/ghost_test.db" runs/mobile_live/ghost_test.db
   ```
   Vanha RC7-kopio säilyy. Älä aja samaa identiteettiä kahdessa versiossa yhtä aikaa. Jos haluat uuden tyhjän testin, jätä kopiointivaihe väliin ja käytä eri output-hakemistoa.
3. Käännä Android-sovellus olemassa olevassa ghost-mobile-dev-kontissa:
   ```bash
   distrobox enter ghost-mobile-dev -- bash -c 'cd "$HOME/GhostMobile_RC8.3" && bash rakenna.sh'
   ```
   Tuottaa `~/Lataukset/GhostMobile_RC8.3_Personal.apk`. Skripti lukee yhteysavaimen paikallisesta `~/.ghost_mobile_token`-tiedostosta ja syöttää osoitteen, IP:n ja avaimen käännöksessä. Ei avainta lähdekoodipaketissa. APK:sta avain on purettavissa; älä jaa Personal-APK:ta julkisesti. `bash rakenna.sh --public` jättää henkilökohtaiset tiedot pois. Asennus vaatii saman allekirjoitusavaimen kuin edellinen APK tai vanhan sovelluksen poiston.
4. Ensimmäinen yhteys- ja mediatesti ilman suuria malleja:
   ```bash
   cd ~/Ghost_Alpha17_Red_Core_RC8
   export GHOST_MOBILE_TOKEN="$(cat ~/.ghost_mobile_token)"
   python3 -u mobile_demo.py --free --output runs/mobile_live
   ```
   Toisessa terminaalissa:
   ```bash
   cd ~/Ghost_Alpha17_Red_Core_RC8
   python3 brain_monitor.py --output runs/mobile_live --port 8769
   ```
   http://localhost:8769/senses . Tailscale Serve ohjaa edelleen HTTPS-yhteyden porttiin 8788. RC8.3: avaa sovellus, valitse raakamedia, käynnistä molemmat aistit. Ilman malleja monitori näyttää kuvaa ja RMS-käyrää mutta ei semanttista tunnistusta.

## Paikallinen tunnistus – mallit eivät ole ZIPissä

**Näkö:** jos Ollama on asennettu, käynnistä se paikallisena toisessa terminaalissa (tai käytä jo käynnissä olevaa paikallista, pilvitoiminnot pois):
```bash
OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 ollama serve
```
Toisessa terminaalissa lataa paikallinen malli: `ollama pull qwen2.5vl:3b`. Tämä on noin 3.2 GB:n malli. Asennusohje https://docs.ollama.com/linux ; mallin tiedot https://ollama.com/library/qwen2.5vl:3b . BC-250:n GPU-yhteensopivuutta tai nopeutta ei ole testattu; CPU-ajo voi olla hidas. Älä aja useita isoja GPU-malleja, jos muistia ei riitä.

**Kuulo:** asenna Ubuntu 24.04:n ghost-mobile-dev-kontissa Python 3.12 -virtuaaliympäristö ja kaksi paikallista mallia. `python3-venv` on tarvittaessa asennettava konttiin (ei Bazziten isäntään). Asennus tarvitsee internetiä; ääntä ei lähetetä verkkoon. Mallien lataus ja riippuvuudet vievät levytilaa.
```bash
distrobox enter ghost-mobile-dev -- bash -c 'cd "$HOME/Ghost_Alpha17_Red_Core_RC8" && bash asenna_aanimallit.sh'
```
Käynnistä äänimallien paikallinen palvelin omassa terminaalissa:
```bash
distrobox enter ghost-mobile-dev -- bash -c 'cd "$HOME/Ghost_Alpha17_Red_Core_RC8" && "$HOME/GhostModels/audio-venv/bin/python" audio_backend.py --ast "$HOME/GhostModels/ast-audioset" --whisper "$HOME/GhostModels/whisper-base" --threads 3'
```
Palvelin käyttää vain paikallisia mallihakemistoja, kuuntelee porttia 8791 loopbackissa. AST-mallin lähde https://huggingface.co/MIT/ast-finetuned-audioset-10-10-0.4593 ; puhemalli https://huggingface.co/Systran/faster-whisper-base . Käynnistä tarvittaessa vain toinen malli jättämällä toisen argumentti pois. CPU-äänenluokitus voi olla raskasta ja 3 s puhejaksoilla sanat voivat katketa. Mallipisteet eivät ole kalibroituja varmuuksia. Luokittelun nimet voivat olla englanninkielisiä. Suomenkielinen litterointi on oletus.

**Käynnistä RC8 tunnistuksella** (pysäytä ensimmäinen media-ajokerta Ctrl+C, käytä samaa tietokantaa):
```bash
cd ~/Ghost_Alpha17_Red_Core_RC8
export GHOST_MOBILE_TOKEN="$(cat ~/.ghost_mobile_token)"
export GHOST_VISION_MODEL=qwen2.5vl:3b
export GHOST_AUDIO_BACKEND=local
python3 -u mobile_demo.py --free --output runs/mobile_live
```
Jos vain toinen malli on käytössä, jätä toisen ympäristömuuttuja asettamatta. Vaihtoehtoisesti aseta `GHOST_WHISPER_CLI` ja `GHOST_WHISPER_MODEL` absoluuttisiin, paikallisen whisper.cpp:n polkuihin puheentunnistusta varten ja jätä `GHOST_AUDIO_BACKEND` tyhjäksi. Ei automaattista malliasennusta tai pilvifallbackia.

## Varmennus ja rajoitukset

80 Python-testiä läpäisty kehitysympäristössä (72 vanhaa/mobiiligatewayn testiä + 8 uutta). Uudet testit käyttävät eksplisiittisiä synteettisiä JPEG/PCM-tiedonsiirtotestejä ja mock-tulkitsimia. Uudet tutkimukset, provenance, vanhan identiteetin säilyminen, rajattu media, STOP/preview ja istuntovalinta on testattu. Java-syntaksi tarkistettu JavacTask.parse-menetelmällä; JavaScript-syntaksi node --check; bash-syntaksi bash -n. Android SDK/Gradle ei ollut tässä ympäristössä käytettävissä; APK:ta ei ole käännetty. Oikeiden Ollama-, AST- ja Whisper-mallien asennusta tai tunnistustarkkuutta, selainrenderöintiä, Android-laitteen aistien samanaikaisuutta, 4G-latenssia tai BC-250:n kuormaa ei ole tässä testattu. Katso audit/RC8_TEST_RESULTS.txt. Vanhat audit-tiedostot ovat historiallisia, eivät RC8:n tuloksia. Tämä on kokeellinen kehityspaketti, ei valmis tuotantoversio.
