# Ghost Live Alpha 1 – RC8 + NC10 live-prototyyppi

## Mitä paketissa on

RC8:n PC-lähdekoodit (RC7:ään verrattuna sisältää aisti- ja mobiililaajennukset), NC10:n alkuperäinen lähdekoodi ja uusi jatkuva `neural/ghost_nn_live.cpp`. RC8:n `red_runtime.py`:hyn lisättiin neljä L1:n omistamaa live-operaatiota. Vanhat lähteet säilyvät käyttäjän vanhoissa hakemistoissa. RC8.3 Android-lähteet sisältyvät erilliseen hakemistoon `android_original`, mutta puhelimen käyttöliittymää ei kytketty Live-ajoon. Älä käynnistä vanhaa mobile_demo.py:tä samalle identiteetille yhtä aikaa.

NC10:n laskentakernel säilyy, 2 miljoonaa neuronia, 400 miljoonaa synapsia, 20 reseptorikanavaa, gain 2.45, 8× kemiallinen homeostaasi, alueellinen diffuusio. GLU/GABA:n automaattinen tuotanto on käytössä, muiden aineiden yhteistuotanto ei ole vielä käytössä. Plastisuus ja kokeellinen E/I pois GPU-verkosta. Alun kahdeksan numeerista referenssikierrosta ovat ärsykkeettömiä, sitten ei enää testisarjan tilanpalautuksia tai harjoituspulsseja. Tekstin hajautusarvo ohjaa enintään kahdeksan kierroksen 0.025 pulssin 8192 neuronin ryhmään; kyse ei ole semanttisesta syötekoodauksesta. GPU-verkko pyörii myös kun terminaali odottaa syötettä. Aktiivisuus- ja kemiakeskiarvot ovat mitattua mallidataa, eivät kokemustodisteita. Alkuperäinen RC8:n pieni plastinen verkko on edelleen käytössä L2:n ja L1:n muistireplayn yhteensopivuuden takia. Uusi GPU-verkko ei vielä korvaa sitä eikä tuota päätöksiä tai kieltä itsenäisesti. Ei uutta persoonallisuutta tai identiteettiä. GPU-tila alkaa deterministisesti siemenestä 250 joka käynnistyskerta; GPU-tilan checkpoint ei sisälly tähän versioon.

## Asennus Bazziteen

Pysäytä vanha Ghost omassa terminaalissaan Ctrl+C. Älä poista lukitustiedostoja. Tarkista olemassa olevat tietokannat (vain polut, ei sisältöä):

```bash
find "$HOME/Ghost_Alpha17_Red_Core_RC8" "$HOME/Ghost_Alpha17_Red_Core_RC7" "$HOME/Lataukset" -type f -name ghost_test.db 2>/dev/null
```

Valitse nykyisen identiteetin oikea tietokanta. Eri `runs/`-hakemistoissa voi olla testien luomia muita identiteettejä. Älä valitse pelkän aikaleiman perusteella. Tyypillinen RC8-mobiiliajon polku on `~/Ghost_Alpha17_Red_Core_RC8/runs/mobile_live/ghost_test.db`.

```bash
cd ~/Lataukset
unzip -n Ghost_Live_Alpha1.zip
distrobox enter bc250-rusticl
```

Kontissa:

```bash
cd ~/Lataukset/Ghost_Live_Alpha1
bash run_live.sh --source "$HOME/Ghost_Alpha17_Red_Core_RC8/runs/mobile_live/ghost_test.db"
```

Korvaa lähdepolku oikealla löydetyllä polulla. Skripti kääntää C++-ytimen samassa RustiCL-kontissa kuin NC10, ei asenna järjestelmään mitään. Ensimmäisellä käynnistyksellä se käyttää RC8:n SQLite-varmuuskopiointia (lähteen lukitus, quick_check ja UUID-tarkistus) ja luo `runs/live/ghost_test.db`. Vanha tietokanta säilyy muuttumattomana sisällöltään. Käynnistys estyy jos lähdettä ei ole tai UUID puuttuu. Olemassa olevaa Live-tietokantaa ei korvata. Seuraavalla kerralla:

```bash
bash run_live.sh
```

Älä aja samaa identiteettiä kahdessa versiossa. RC8:n identiteettilukko säilyy. Palautuksessa pysäytä Live ja käynnistä vanha asennus; Live-versiossa syntyneet uudet muistot jäävät Live-tietokantaan eikä tietokantoja yhdistetä automaattisesti.

## Puhe ja keskustelu

- Teksti: kirjoita terminaaliin normaalisti.
- Kielimalli: paikallinen OpenAI-yhteensopiva `/v1/chat/completions` portissa 8080, kuten RC8:n language_core.py. Jos käytät KoboldCpp:tä portissa 5001, lisää `--llm-port 5001`. Käynnistä oma paikallinen malli ensin. Ei automaattista latausta tai pilvifallbackia. Ainoastaan valitulle loopback-palvelulle lähetetään rajattu muistihaku ja mittausdata. Paikallinen kielimalli on puheen sisällön luonnostelija, ei pelkkä sanojen järjestäjä. Sillä ei ole työkalurajapintoja, toimivaltuuksia tai suoraa DB-kirjoitusta. Tulos merkitään `local_language_model`; se ei ole näyttö neuroverkon omasta kielenmuodostuksesta tai kokemuksesta.
- `--measure-only`: ei kielimallipyyntöjä, puheena mitattu aktiivisuus. Jos kielimalli ei vastaa, sama mittauspohjainen fallback.
- Ääni: `espeak-ng` tai `espeak`, suomenkielinen synteettinen ääni; ei mukana binaaria tai äänimallia. Tarkista `command -v espeak-ng || command -v espeak`. Jos puuttuu, asenna kontin paketinhallinnalla. Debian/Ubuntu-kontissa `sudo apt install espeak-ng alsa-utils`; Fedora-kontissa `sudo dnf install espeak-ng alsa-utils`. Älä käytä väärän jakelun komentoa. `--no-speech` poistaa toiston. TTS-äänestä tai äänen toimivuudesta BC-250:llä ei ole vielä näyttöä.
- `/mic`: kolme sekuntia mikrofonista `arecord`-komennolla käyttäjän pyynnöstä. Vaatii RC8:n paikallisen `audio_backend.py`-palvelun ja Whisper-mallin porttiin 8791. Käynnistä tarvittaessa README_RC8_FI.md:n mukaan. Ei jatkuvaa taustakuuntelua. Raakaääni ei tallennu Live-tietokantaan, vain litterointi. Tämä ei käytä Androidin mikrofonia.
- `/status`: ajankohtainen GPU-mittaus. `runs/live/live_state.json` päivittyy noin 20 kierroksen välein (ei historian kasautumista). Näkymä ei ole vanhan brain_monitor.py:n kanssa vielä integroitu.
- `/exit` tai Ctrl+C: pysäyttää GPU-aliprosessin ja sulkee muistinomistajan. GPU-työntekijä lopettaa myös EOF:ssä. GPU:n mittausvirhe, puuttuva kuittaus tai vanhentunut mittaus estää keskusteluvastauksen. Havaittu saturaatio pysäyttää GPU-työntekijän; ajurijumia ei voida sitovasti aikarajata. Ei uusia laitteisto-oikeuksia.

## Testit

`python3 -m unittest -v test_live` (3 testiä: sama UUID ja lähteen säilyminen, uuden identiteetin estäminen, simuloitu GPU-protokolla, fallback ja saturaatio). RC8:n kaikki 80 vanhaa Python-testiä läpäisty. OpenCL-kernelin syntaksi tarkistettu clangilla. Täydellistä C++ OpenCL-käännöstä ei voitu tehdä täällä puuttuvien CL/cl.h-otsakkeiden vuoksi. Oikeaa GPU-ajoa, keskustelumallia, ääntä tai mikrofonia ei testattu tässä ympäristössä. Ensimmäinen Live-ajo on kokeellinen integraatiotesti, ei valmis tuotantoversio. Vanhat audit-tiedostot koskevat RC-versioita, eivät Liveä.
