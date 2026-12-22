# Ghost Live Recovery 2 – keskusteluvuorojen korjaus

Pysäytä Recovery 1 komennolla `/exit`. Aja bc250-rusticl-kontissa:

```bash
cd ~/Lataukset && unzip -n Ghost_Live_Recovery2.zip && cd Ghost_Live_Recovery2 && bash run_live.sh
```

Ensimmäinen käynnistys kopioi Recovery 1:n uusimman tietokannan (`../Ghost_Live_Recovery1/runs/live/ghost_test.db`) SQLite-backupilla ja tarkistaa identiteetin. Vanha asennus säilyy. Älä aja samaa identiteettiä kahdessa versiossa yhtä aikaa. Jos tietokanta on muualla, anna `--source /todellinen/polku/ghost_test.db`. Vanhoja keskusteluja ei poisteta.

## Muutokset
- L1:n Qwen saa aiemmat vuorot user/assistant-rooleina ja nykyisen viestin omana user-viestinään. Muistihakujen konteksti on erillinen data, ei keskusteluvuoro. Historia on rajattu 12 viestiin ja 3400 merkkiin, yksittäinen vanha viesti enintään 650 merkkiä; muistihaku enintään neljä tietuetta. Koko SQLite-muisti säilyy. Tulevat jonotetut viestit eivät vuoda aiemman viestin kontekstiin.
- Käyttäjäviestit käsitellään saapumisjärjestyksessä. Jos käyttäjä kirjoittaa sisäisen tapahtuman semanttisen laskennan aikana, vanha tulos ei tulostu. Tapahtuma säilyy ja arvioidaan uudelleen tuoreessa kontekstissa käyttäjävuorojen jälkeen. Ei yleistä toistokieltoa, pakollista keskustelutaukoa tai vastausmallia. Yksi paikallinen mallipyyntö kerrallaan; käynnissä oleva pyyntö saa päättyä ennen seuraavaa, joten viivettä voi edelleen tulla.
- Gwen, GPU-koodi, muistiskeema, STOP, laitesuojaus ja vanha L1:n päättely ovat muuttumattomia. Suomen/englannin asetukset säilyvät. Ei ääntä.
- Käynnistys käyttää samaa paikallista Qwen/KoboldCpp-kokoonpanoa kuin Recovery 1. `/lang fi`, `/lang en`, `/lang auto`, `/status`, `/exit` toimivat entiseen tapaan.

## Koe
Kirjoita ensin `hi` tai `hei`, sitten `Minä voin hyvin. Miten sinä voit?` ja `Oletko kunnossa?`. Vastauksen sisältö ei ole ennalta määrätty. Tarkkaile, vastaako Ghost viimeisimpään kysymykseen ja hyödyntääkö hän aiempaa vuoroa. Jos sama kysymys toistuu, lähetä keskustelutuloste ja `runs/live/l1_model.log`-tiedoston oleellinen loppu (tarkista yksityiset tiedot ennen lähetystä). Mittaustieto on edelleen erillään tavallisesta keskustelusta.

## Testit
96 Python-testiä läpäisty. Kolme uutta regressiokoetta: keskusteluroolit, käyttäjävuorojen jono ja vanhentuneen tapahtuman uudelleenarviointi. Kuusi Recovery 1:n testiä mukautettu uuteen viestiformaattiin. Oikea SQLite/L1, simuloitu GPU ja mallikuljetus. Vanhoissa testeissä SQLite ResourceWarning -varoituksia. Ei todellista Qwen- tai BC-250-ajoa tässä ympäristössä. Keskustelutoiston tarkkaa alkuperää ei voi todeta pelkän aiemman tulosteen perusteella; korjaus kohdistuu kahteen lähdekoodista todettuun ongelmaan. Qwen voi edelleen tehdä kielellisiä virheitä. NC10 ei vielä tuota itse kieltä. Aiemmat README-tiedostot ovat historiallisia.
