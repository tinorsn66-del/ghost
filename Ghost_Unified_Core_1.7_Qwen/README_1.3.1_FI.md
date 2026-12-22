# Ghost Unified Core 1.3.1 – rajattu kielireitityksen korjaus

Pura uutena sisarhakemistona Lataukset-kansioon. Sulje 1.3 hallitusti /exit, odota STOPPED-ilmoitusta ja käynnistä 1.3.1 bc250-rusticl-kontissa: `bash start_mobile.sh --media`.

Sama alkuperäinen continuity_01, UUID, GPU-tallennus, kielipainot ja Android-avain. Olemassa oleva before_1.3-varmuuskopio säilyy; tämä päivitys ei tee uutta erillistä varmuuskopiota. Ei alustusta, koulutusta tai tietokantamigraatiota. GPU-lähdekoodia ei ole muutettu.

Tavallisten PC- ja Android-viestien yhteinen reititys tarkistaa tunnetun sanaston jäsenyyden. Tämä ei ole lauseiden merkityksen ymmärtämistä. Käännösmalli toimii myös kysymyksillä 'Mikä on omena englanniksi?', 'Miten omena sanotaan englanniksi?' ja 'What is apple in Finnish?'. Tuntemattomasta sanasta ei muodosteta keksittyä käännöstä. L1 hyväksyy edelleen rajatut vastaukset, muutoin epävarmuusvastaus. `language_route`-lokimerkintä näyttää kokemuksen tunnisteen, reitin ja sanastovihjeiden määrän (ei viestin sisältöä). `meaning_verified:false` tarkoittaa, ettei yleistä merkityksen ymmärtämistä ole osoitettu. Käännösvastaus on edelleen ohjelmallinen kehys neuroverkon tarkistaman sanan ympärillä.

Laaja korpusdekooderi edelleen kokeellinen Tekstikoe-toiminto, ei vapaa keskustelumalli. Kuulo/puhe ei muutu. Ei uutta koulutusta. Vanha versio toimii palautusvaihtoehtona, kun uusi on suljettu. Älä käynnistä kahta versiota samaan muistiin.

Testit: 2 uutta reititystestiä (testisanasto), 4 unified12, 3 bridge, 4 Academy06 (käyttäjän oikeat koulutuspainot). Yhteensä 13 testiä läpäisty. Ei oikeaa BC-250/OpenCL- tai fyysistä Android-testiä.
