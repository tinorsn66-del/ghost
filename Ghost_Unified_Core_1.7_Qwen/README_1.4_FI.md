# Ghost Unified Core 1.4 — mitattu merkitysväylä

## Mitä todella korjattiin
Versiossa 1.3.2 GPU:lle annettiin yksi aktivointipulssi, mutta CPU:n koulupäivä 05:n
kielialue luki saman tekstin erillään GPU:n tuloksesta. Tämä ei ollut ajatuksen
merkityksen siirtämistä GPU:lta. Uusi kapea kokeellinen protokolla käyttää
koulupäivän 05 viittä merkityskenttää: tarkoitus, väri, esine, sijainti, kieli.
Niiden 32 mahdollista kenttäarvoa on koodattu erillisiin GPU-ryhmiin. L1 valitsee
sallitun tulkinnan ja muistiviitteen. Koulutettu enkooderi muodostaa vektorin.
Jokainen kenttä lähetetään vuorollaan, mitataan todellisen GPU:n neuronit ennen
ja jälkeen 8 askeleen, ja vastaanotin lukee ryhmän **vain mitatuista arvoista**.
Komennon ryhmänumero ei kelpaa sellaisenaan todisteeksi. Kielidekooderi saa takaisin
luetun vektorin eikä alkuperäistä kysymystä. L1 hyväksyy tuloksen vain, jos kaikki
kentät ja koulutettu vastaus täsmäävät itsenäisesti varmennettuun sisältöön.

## Käynnistys
Pysäytä vanha Ghost hallitusti /exit-komennolla. Aja bc250-rusticl-kontissa:

```bash
cd ~/Lataukset
unzip -n Ghost_Unified_Core_1.4_Semantic.zip
cd Ghost_Unified_Core_1.4_Semantic
bash start_mobile.sh --media
```

Sama alkuperäinen 1.1 Mega -run, identiteetti, mobiiliavain, portti 8788 ja 05:n
checkpoint säilyvät. Varmuuskopio luodaan ennen GPU:n käynnistystä hakemistoon
`Ghost_Unified_Core_1.1_Mega/backups/before_1.4_semantic`. Vapaa levytila: noin
13 GiB tai enemmän riippuen nykyisestä tietokannasta ja tallennuksista.
STOP-, lukitus- ja checkpoint-suojat säilyvät. Alkuperäisten GPU-lähteiden hashit
ja tallennusformaatti pysyvät samoina. Käännöksessä lisätään vain lukevat
mittaukset erilliseen generoituun C++-lähteeseen; se ei muuta laskentaydintä,
painoja, synapsilukuja tai muistiasettelua. Tämä yhteensopivuus on tarkistettu
lähdekooditasolla, ei fyysisellä BC-250:llä.

## Hyväksymiskokeet oikealla laitteella
Jokainen käynnistys suorittaa 32 symbolikoetta, 8 nollastimuluskoetta sekä 4
kokonaista kielikehystä (molemmat kielet). Kokeiden on läpäistävä kaikki kolme
osaa. Odota `SEMANTIC BRIDGE READY` ja `MOBILE READY`. Jos tulos on `NOT READY`,
uutta neuraalista reittiä ei käytetä hyväksyttyjen vastausten tuottamiseen;
vanhat ohjelmalliset toiminnot jäävät käytettäväksi. Älä muuta hyväksymisrajoja.
`/bridge-status` näyttää tuloksen ja `/bridge-test` toistaa kokeen paikallisesti.
Tämä on tarkoituksellinen todennus, ei yleisen ajattelun tai tietoisuuden testi.

Kokeile puhelimesta tai konsolista erillisinä viesteinä:
1. `Havainto: punainen pallo, pöydällä.`
2. `Minkä värinen se on?`
3. `Missä se sijaitsee?`
4. `Mikä tuo on?`

Nämä ovat käyttäjän ilmoittamia havaintoja, eivät vahvistettuja kamerahavaintoja.
Hyväksytty uusi reitti näyttää `[Kielialue] [GPU-varmennettu]`. Vanha `[L1]`
merkintä tarkoittaa edelleen ohjelmallista vastausta, ei GPU:sta luettua tekstiä.
Tarkistukset eivät vielä tue mielivaltaisia kysymyksiä tai vapaata keskustelua.

Tulokset: `runs/continuity_01/semantic_bridge_report.json` alkuperäisen 1.1:n
alla. Raakamittaukset ovat mukana; `semantic_bridge_live.jsonl` säilyttää
rajatun neuraalisen reitin koetulokset. Koekehyksiä ei kirjoiteta kokemuksiksi.

## Ohjelmistotestit ja rajoitukset
`bash testaa.sh` suorittaa testit ilman oikeaa GPU:ta. Mukana on mock-OpenCL,
CPU-readout, L1:n identiteetti-/muistitestit ja Python-siirtotestit. Academy06:n
mallit ladataan olemassa olevasta koulutushakemistosta. Käytettävän alkuperäisen
05:n painoja ei sisälly pakettiin.

Tämä on mitattavan siirtokanavan ensimmäinen versio, ei opittu yleinen ajatusten
lukija. GPU:n perusajotilassa synapsipainoja ei opeteta. Sen omaehtoista
merkitysten muodostumista ei ole osoitettu. Koodikirjan kentät ovat rajatut;
yleinen kieli, kokemusmuistojen vapaa sanallistaminen, identiteetin neuraalinen
ilmaisu ja spontaanien ajatusten semanttinen lukeminen vaativat vielä oikeaa
semanttista koulutusaineistoa sekä opittavan enkooderin ja readoutin. Ei uusia
ulkoisia malleja eikä kiinteiden vastausten esittämistä omana ajatteluna.
