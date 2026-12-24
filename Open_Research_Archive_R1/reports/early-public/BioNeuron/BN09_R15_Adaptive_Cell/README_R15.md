# R15 Adaptive Cellular Core

Toteutus uusissa tiedostoissa. R14:n kopioitut src-tiedostot ovat vertailureferenssi. Älä muuta alkuperäistä Ghost_Micro_Lab-hakemistoa tämän projektin ulkopuolella.

## Portit
- P0: alkuperäisen Atomicin ja R14:n lähdekoodin sekä tulosten tarkistussummat: manifests/originals.sha256. Koko historiallisen Micro Labin tiedostot (myöhemmin laajennettu, ei alkuhetken vertailuarvo): manifests/original-lab-all.sha256.
- P1: run_p1.sh, 288 tehtävää, sama R14:n tallennettu lopputilatiiviste, toiminta ja tikki jokaisessa tehtävässä. 1 036 checkpointia, vioittuneiden tallenteiden hylkäys. CSV-virhe ensimmäisessä ajossa dokumentoitu, toinen ajo onnistunut. Testi käyttää yhtä siementä ja neljää jatkuvaa 72 tehtävän haaraa. Ei vielä monialustaista checkpoint-porttia.
- P3:n estomekanismi: run_map.sh SEED_INDEX smoke|all; täsmätesti ja lyhyt 36 tikin päätösikkuna identtisestä jatkuvan R14-polun tilasta. N1, N2, N3, S1, S2 ja reittiryhmän maskit. S1 estää siirron, ei plastisuutta; S2 jäädyttää vain painon, jälki jatkuu. N2 ei peruuta takautuvasti ennen mittausikkunaa laukaistua impulssia. Tämä on alustava seulonta, ei toiminnallinen luokitus eikä hyväksymisrajan läpäisy.

## Keskeneräiset
Kuuden siemenen vahvistukset, eri tehtävätyypit ja aikajaksot, kontrolloitu 20 kanavan kemian ajoitus, 2x2 oppimiskoe, BASE/EVENT/bitplane, oppimisen hyväksymisportit. Ei koon kasvattamista eikä oppimissääntöjen muutoksia ennen kontrollituloksia.

## Kääntäminen
Paikallisen ChatGPT-kontin GCC puuttuu; toolchain/gcc käyttää Bazziten isäntäjärjestelmän olemassa olevaa GCC:tä ja yhteensopivaa loaderia. Ei asennuksia. GCC:n alustavat epäonnistumiset kirjattu logs/P1-observations.md. Koodi ei edellytä uutta ulkoista mallia eikä verkkoyhteyttä.

## Seulonta ja vahvistus, 22.12.2026
- Kuusi 20 301 rivin seulontaa, 121 806 interventiota, kaikki SHA-256-tarkistetut. 23 S1:n ja 3 N3:n interventiota muuttivat päätöstä; 59 400 S2-interventiosta ei yksikään välitöntä päätöstä. Tämä ei ole näyttö reittien tarpeettomuudesta.
- R14:n muuttamattomassa jatkuvassa kontrollissa seitsemän muuta tehtävätyyppiä/siemen, 42 tehtävää; vain kolme onnistui. 3 899 suljettua silmukkaa ja 7 280 aistitoistoa; 63 lopputuloksen muutosta mutta ei onnistumisen muutosta. Ehdokkaiden toiminnallinen luokitus jää epävarmaksi; ei hyväksymisrajojen muuttamista.
- Ristisiemenvahvistus: run_cross_confirm.sh, ehdokkaat valitaan ainoastaan vastakkaisesta kolmesta siemenestä. Saman numerotunnisteen vastaavuus eri alustusverkoissa ei todista samaa toimintoa. Eri tehtäväpositiot, ei suoraa päätösikkunan toistoa ainoana näyttönä.
- R15:n kemia-ajoituskoe run_chem_timing.sh: 36 tikin neutraali esivaihe, 36 päätösaistitoisto, 16 jälkivaihe, 36 palautuminen; vakioannos jokaiseen 20 kanavaan erikseen ja kaikkiin kolmeen ajoitukseen, DA:lle 2×2 lukittu/oppiva × pulssi/ei pulssia; luonnollinen kemia säilyy. Ei tulevan vastauksen vuotoa eikä oikeaksi väitettyä päätöstä.
- run_factorial.sh: neljä jatkuvaa 72 tehtävän haaraa per siemen, natiivien palautepulssien päällä/pois -kontrolli, 100 neuronia, 9 900 paikkaa. Oppimisen arviointi viimeisellä kierroksella lukittu kaikille haaroille, alkuperäinen R14-käytäntö. Ei vielä uusi oppimissääntö.
