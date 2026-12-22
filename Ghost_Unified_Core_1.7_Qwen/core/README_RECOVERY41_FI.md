# Recovery 4.1 – Identity Bridge

Kokeellinen korjaus Recovery 4:n pohjalta. Ei uutta Gwen-komponenttia, ei muutoksia GPU-neuroverkkoon tai neurokemiaan. FinGPT Large Q4_K_M ja KoboldCpp CPU:lla ennallaan.

## Käynnistys
Pysäytä Recovery 4 komennolla /exit. Jätä FinGPT Large käyntiin. Pura ZIP uuteen kansioon. RustiCL-kontissa:

```bash
cd ~/Lataukset/Ghost_Recovery41_Identity_Bridge
bash run_live.sh --external-model --lang fi --trace-language --source "$HOME/Lataukset/Ghost_Recovery4_Semantic_Bridge/runs/live/ghost_test.db"
```
Ensimmäinen käynnistys kopioi tietokannan, säilyttää UUID:n ja jättää lähteen ennalleen. Uusilla käynnistyksillä --source voidaan jättää pois. Ulkoinen STOP on ennallaan.

## Identiteetti
- /identity: UUID, järjestelmän nimi, vahvistettu henkilökohtainen nimi, käyttäjän itse ilmoittama nimi ja historialliset nimiehdotukset.
- Käyttäjän nimen voi palauttaa ainoastaan kokonaisesta, yksiselitteisestä aiemmasta käyttäjäviestistä, esimerkiksi `Minun nimeni on Ray.`. Tämä on itse ilmoitettu tieto, ei henkilöllisyyden varmistus.
- Historialliset mallin tuottamat nimiehdotukset eivät ole vahvistettuja eivätkä osoita autonomista valintaa. Hakutulos kattaa enintään noin sata ehdotusta ja tunnistaa vain rajatun joukon ilmaisuja. Mikäli alkuperäinen valinta tunnistetaan, omistaja voi nimenomaisesti vahvistaa kyseisen historiallisen ehdotuksen: `/identity-confirm EID NIMI`. Ilman vahvistusta nimeä ei aseteta.
- Tunnistetut identiteettikysymykset (esim. `Kuka olet?`, `Kuka minä olen?`) palauttavat L1:n rekisteristä deterministisesti muotoillun tekstin, eivät FinGPT:n tulkintaa. Tämä on rajattu tekninen faktareitti, ei uuden persoonan tai kielimallin luominen.
- Vanhat ja uudet generoidut vastaukset jäävät arkistoon. Niitä ei syötetä uuden rajapinnan raakatekstikehotteeseen, joten avoimen keskustelun jatkuvuus voi heiketä. Käyttäjän viestit ja lähteistetty muistiaineisto ovat edelleen mukana. Muiden henkilöiden tietoja ei automaattisesti kirjata oman identiteetin tiedoiksi.
- Tavallinen FinGPT:n vastaus voi edelleen sisältää virheellisiä henkilöllisyysväitteitä. Niitä ei hyväksytä identiteettirekisterin tiedoiksi. Korjaus ei ratkaise vapaamuotoista merkityksen ymmärtämistä eikä GPU-neuroverkon semanttista lukua. Ei automaattista nimenvalintaa tässä versiossa.

## Testit
`python3 -m unittest -v test_identity_bridge test_fingpt_native test_semantic_bridge test_text test_recovery`
25/25 läpäisty; mallit ja GPU simuloitu. Paikallinen testipalvelin tarkistaa Kobold API:n. Koko regressiosarjaa ei saatu loppuun aikarajassa. Testeissä esiintyi SQLite ResourceWarning -varoituksia; ei kohdennettujen testien epäonnistumisia. Katso TESTILOKI_RECOVERY41.txt. Todellinen laitteistoajo testaamatta.

`python3 trace_view.py --last 12` näyttää diagnostiikan. Loki voi sisältää yksityistä tietoa. Identiteettireitin lokissa ei ole mallikutsua.
