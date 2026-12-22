# Ghost Unified Core 1.7 — Qwen Language Preview

Tämä testiversio perustuu toimitettuun 1.6 Learning -lähdekoodiin. Lisätty paikallinen Qwen-kielisovitin, L1:n tulkintareitti, rajattu muistisisällön luovutus ja kokeellisten tekstien erillinen tallennus. Tämä **ei** ole KoboldCpp:n oma haarautettu versio eikä Qwen-painojen uudelleenkoulutus. Käyttää olemassa olevaa Qwen3-4B chat/Instruct GGUF -mallia. Base-mallin koulutusta ei tehdä vielä.

## Käynnistys
1. Sammuta 1.6 konsolin `/exit`-komennolla ja anna checkpointin valmistua. Älä poista mitään muistitiedostoja.
2. Pura ZIP ~/Lataukset-kansioon. Tavallisessa Bazziten terminaalissa:
   ```bash
   cd ~/Lataukset/Ghost_Unified_Core_1.7_Qwen
   bash start_qwen.sh
   ```
   Palvelin jää tähän terminaaliin. Oletus on 127.0.0.1:5002, CPU (0 GPU-kerrosta), 4 säiettä, 4096 konteksti. Tämä välttää oletuksena GPU-VRAM-kilpailua. Mallia tai KoboldCpp:tä ei ladata verkosta. Jos löytyy useita tai ei löydy yhtään, määritä niiden oikeat tiedostopolut:
   ```bash
   GHOST_QWEN_MODEL=/oikea/polku/Qwen3-4B-Q4_K_M.gguf GHOST_KOBOLDCPP=/oikea/polku/koboldcpp bash start_qwen.sh
   ```
   Jos olemassa oleva Qwen3-4B on jo paikallisessa portissa 5001, käytä `export GHOST_QWEN_PORT=5001` sekä esitarkistuksessa että Ghostin käynnistyksessä. Älä käynnistä toista palvelinta samaan porttiin. Tarkista ettei Falcon/H1 ole kyseisessä portissa. Käynnistin tarkistaa mallin nimen palvelimen ilmoittamasta tunnisteesta; se ei kryptografisesti varmista painoja. Jos mallin nimi on `local`, esitarkistus pysähtyy. Älä avaa Qwen-porttia internetiin tai Tailscale Serve -reitiksi.
3. Toisessa terminaalissa, mallipalvelimen latauduttua:
   ```bash
   cd ~/Lataukset/Ghost_Unified_Core_1.7_Qwen
   python3 probe_qwen.py
   ```
   Testaa kolmen kysymyksen intentti ja yhden synteettisen muistin sanallistaminen. Jos testi epäonnistuu, tarkista tuloste. Tämä ei käytä Ghostin muistia. Qwenin mallin oikeaa semantiikkaa on arvioitava itse.
4. Kontissa:
   ```bash
   distrobox enter bc250-rusticl
   cd ~/Lataukset/Ghost_Unified_Core_1.7_Qwen
   bash start_mobile.sh --media
   ```
   Odota `QWEN LANGUAGE READY`, `SEMANTIC BRIDGE READY`, `MOBILE READY`. Käynnistys tekee uuden eheystarkistetun varmuuskopion, joten levytilaa tarvitaan vanhan checkpointin kopiointiin ja kiertoon. Aiemman version tavoin Academy06- ja School05-painoja tarvitaan vanhaan varmennettuun GPU-reittiin; niitä ei kouluteta eikä poisteta.
5. Konsolissa `/qwen-status`, `Kuka oikein olet?`, `Mitä kaikkea osaat?`, `Muistatko ...?`, sekä tavallinen ennestään tuntematon kysymys. `language_route` kertoo L1:n reitin, `qwen_expression` uuden tekstikokeen. Android käyttää samaa reittiä ilman APK-päivitystä.

## Työnjako ja rajat
- Qwen saa vain nykyisen tekstin intenttitulkintaan. Se voi ehdottaa suljetun, vain lukevan päätösluokan. Alkuperäisen L1:n päätös voittaa, jos se ei ole varareitti. Aihehaku vaatii syötteessä esiintyvän merkkijonon. Tulkintavirheitä voi silti esiintyä.
- L1 hakee relevantteja aiempia käyttäjän ilmoituksia koko historiasta ja välittää rajatun otoksen (muistibudjetti per pyyntö). L1 antaa myös oman päätöksensä tekstin. Tämä ei ole rajoittamaton konteksti eikä uusi pysyvä Qwen-muisti. Vanhoja havaintoja ei poisteta.
- Qwenin tekstikokeet eivät korvaa varmennettua GPU-vastausta. Muille reiteille syntyvät luonnokset merkitään `[Qwen-kielikoe / ei L1-varmennettu]`. Varsinainen L1-päätös tallennetaan vanhalla tavalla. Luonnos tallennetaan samaan DB:hen erillisellä `L1.internal.qwen_draft`-lähteellä, luottamus 0, ei uutena havaintona. Luonnoksia ei syötetä takaisin tosiasiaväitteiksi. Muistin ja identiteetin rekisteröinti jää L1:lle.
- Qwenille ei anneta työkalurajapintoja, tiedostojärjestelmä- tai DB-kirjoitusoikeuksia tämän rajapinnan kautta. Paikallinen HTTP-asiakas ohittaa järjestelmän proxyasetukset, estää uudelleenohjaukset ja tarkistaa riippumattoman STOP-tiedoston. STOP peruuttaa Ghostin odotuksen, ei välttämättä erillisessä KoboldCpp-prosessissa jo käynnissä olevaa generointia; pysäytä se erikseen Ctrl+C:llä. Paikallinen palvelin ei itsessään ole sandbox.
- Qwen-chatmallin raakasyötteessä käytetään ei-thinking-muotoa. Malli voi silti tuottaa virheitä, väärän intentin tai sepitettyjä väitteitä; JSON- ja viitetarkistus ei todista semanttista oikeellisuutta. Ei lupauksia Qwenin persoonan poistamisesta painoista. Qwen ei ole täysin Ghostin sisäisen GPU-merkityssillan kautta luettu dekooderi tässä versiossa. GPU-pohjainen spontaani ilmaisu ja yhteinen oppiva merkitysedustus jäävät kehitykseen.
- Tämä versio käyttää jo olemassa olevaa 1.1 Mega `runs/continuity_01` -muistia, samaa UUID:ta ja GPU-tallennusmuotoa. Käynnistys ei nollaa muistia. Vanha C++-ydin ja koulutetut painot säilyvät. Aiempi STOP, lukitus ja tarkistukset säilyvät.

## Palautus
`GHOST_QWEN=0 bash start_mobile.sh --media` käynnistää 1.7:n ilman Qwen-reittiä. Tai sammuta ensin `/exit` ja käynnistä entinen 1.6 sen omasta hakemistosta. Vanha 1.6 ei näytä uusia Qwen-luonnoksia historiassa, mutta alkuperäinen L1-historia säilyy. Pysäytä erillinen mallipalvelin Ctrl+C:llä. Älä käytä kahta Ghost-ydintä samanaikaisesti äläkä poista lukitustiedostoja.

## Lähteet
- https://huggingface.co/Qwen/Qwen3-4B (thinking ja non-thinking -muodot)
- https://koboldcpp.net/docs/settings/command-line/ (paikallinen mallipalvelin)
