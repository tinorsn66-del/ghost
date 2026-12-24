# Mega 0.12.1 – synapsien muutoskoe

Pohjana Ghost 2.0 Neural Core 0.10.2 Mega. Tämä on erillinen tutkimusajo BC-250:lle. Ei Qwenia, palvelinta, ulkoista lukijamallia eikä Ghostin automaattista päivitystä.

## Jatkaminen Mega 0.12:n keskeytyksen jälkeen

Pura Mega0121 vanhan Mega012-kansion rinnalle. Suorita bc250-rusticl-kontissa uudessa kansiossa `bash run.sh --resume`. Ohjelma valitsee viimeksi päivitetyn keskeytyneen 0.12-ajon, jossa on input.ckpt, base.ckpt, partial.json ja molemmat lokit. Se tarkistaa lähtökopion SHA-256:n, vertailun lokin, mittarit, sidoksen, painot ja linkit. Vanhaa base.ckpt-tiedostoa ei ladata GPU:lle eikä kopioida tuloskansioon. Alkuperäisen 0.12-ajon lähtökopiosta luodaan oma kopio. Oppiva haara aloittaa sen alusta. Vanha kansio säilyy muuttumattomana. Tässä tilassa source_unchanged viittaa 0.12-ajon input.ckpt-tiedostoon.

Ajuri menetti GPU-kontekstin 0.12:n oppivan ajon alussa. Tarkka syy jäi avoimeksi. Nyt yksi learn07-kutsu käyttää 250 000 kohdeneuronia ja neljää yhteyttä neuronia kohti. Jokaisen erän valmistumista odotetaan ja lohkojen välissä pidetään lyhyt tauko. Ensimmäisen päivityksen lokissa näkyvät BATCH_BEGIN ja BLOCK_UPDATED. UPDATE_BEGIN 32/512 kertoo 32. palkkiollisen päivityksen alkaneen. Muutos voi hidastaa ajoa. Jos sama virhe toistuu, älä käynnistä silmukassa uudelleen. Tarkista plastic.log ja Bazziten isäntäpäätteen `journalctl -k -b --since "-10 min" | grep -Ei 'amdgpu|timeout|fault|reset'`. Älä muuta ajurin aikakatkaisusuojauksia.

Testattu CPU:lla myös `python3 tests/resume.py`. Varsinaista GPU-ajoa ei ole varmennettu.

## Ajo alusta

Pysäytä samaan lähtötiedostoon kirjoittavat ajot. Avaa bc250-rusticl-kontissa tämä kansio ja suorita `bash run.sh`. Valitse tarvittaessa numero 3M base -tallenteiden luettelosta. Voit myös käyttää komentoa `bash run.sh /absoluuttinen/polku/gpu.ckpt`. Tarvitset vähintään 12 GiB vapaata levytilaa, g++:n (_Float16), OpenCL-kehitystiedostot, toimivan Rusticl-ajurin FP16-tuella ja Python 3.11+:n. Ctrl+C keskeyttää työn. Keskeneräisiä tiedostoja ei pidä käyttää palautukseen.

Haku käy läpi tavalliset Ghost-, Lataukset-, Downloads- ja kk-kansiot. Lähtötilan täytyy olla aidosti 3 000 000 × 200, GHOST11-v1, seed 250, base, 0.000000. Vanhempi 2M-varmuuskopio ei käy. Ensimmäinen otsikkotarkastus ei takaa tiedoston eheyttä. Työkopio tarkistetaan SHA-256:lla, graafin linkit auditoidaan ja työntekijä tarkistaa FNV-tarkistussumman ennen tilan käyttämistä. Tarkistukset voivat kestää. Ohjelma ei asenna mitään.

## Mitä muuttuu

Kumpikin haara lataa saman lähtötilan. Vertailu käyttää kiinteitä painoja. Plastic-haarassa learn07 käy läpi kaikki 200 tulevaa synapsia jokaista neuronia kohti aiemman 16 sijaan. Silmukassa on 12 lohkoa. Palkkio on +1 vain parin jälkimmäisen ärsykkeen kahdeksalla askeleella. Päivitys on 0,0001 × palkkio × edellinen lähdeaktivaatio × uusi kohdeaktivaatio. Painot rajataan väliin [−0,5, 0,5] ja pyöristetään stokastisesti FP16-muotoon. Nollapalkkiolla päivitystä ei tehdä. Kaikki painot voivat muuttua, mutta kaikki eivät välttämättä muutu. Terveysrajat ja kemiallinen säätely säilyvät.

Aluksi 16 vihjekoetta, sitten 64 opetuskertaa ja 64 lepoaskelta. Vasen ryhmä 0 tai 1 saa vihjeen, sen jälkeen oikea ryhmä 128 tai 129 saa vastaavan kohdeärsykkeen. Molempia pareja opetetaan 32 kertaa. Tila jatkuu tehtävien välillä. Kunkin haaran tallenne kirjoitetaan omaan tiedostoon ja ladataan uudestaan ennen 16 loppukoetta. Mittauksissa annetaan vain heikompi ja lyhyempi vihje, ilman kohdeärsykettä ja palkkiota. Kohderyhmät ovat kiinteät. Raakadata näkyy PROBE-riveillä.

## Tulkinta

Katso trial-*/result.json. weights.changed laskee todelliset numeeriset muutokset. left ja right jaottelevat ne kohdeneuronin puoliskon mukaan. outside_first16 kertoo, muuttuivatko myös vanhan rajan ulkopuoliset painot. Vertailun painojen ja kummankin haaran linkkien on pysyttävä samoina. source_unchanged tarkistaa alkuperäisen tiedoston uudelleen.

margin on oikean ja väärän kohderyhmän keskiaktivaatioiden erotus, josta vähennetään ennen vihjettä vallinnut erotus. correct laskee positiiviset erot 16 kokeesta. margin_advantage on oppivan haaran muutos ennen–jälkeen vähennettynä vertailuhaaran vastaavalla muutoksella. Positiivinen arvo on alustava havainto. Yksi ajo, samat kaksi paria ja peräkkäiset havainnot eivät riitä näyttämään yleistämistä tai erottamaan kaikkia tiladynamiikan vaikutuksia. Seuraava kontrolli olisi satunnaistettu paritus useilla lähtötiloilla.

base.ckpt ja plastic.ckpt jäävät kokeen omaan kansioon. Plastic-tallenteessa on eri tilatunniste. Älä korvaa alkuperäistä sillä. Tätä käynnistintä käytetään vain base-lähtötilan kanssa. Jos koe epäonnistuu, trial-kansioon voi jäädä input.ckpt ja osittaisia tuloksia. Jaa tulkintaa varten pelkkä result.json tai virheilmoitus.

## Tarkistukset

`python3 tests/check.py` tarkistaa C++-syntaksin OpenCL-testirajapinnalla, palautuksen ja rikkoutuneen tallenteen torjunnan, 600 miljoonan painon vertailun harvoilla testitiedostoilla, mittarin ja learn07-indeksoinnin CPU-sovituksella. CPU-sovitus käyttää tavallista pyöristystä. Testit eivät suorita OpenCL-koodia laitteella. GPU-ajo ja hyöty arvioidaan paikallisella 3M-tallenteella.
