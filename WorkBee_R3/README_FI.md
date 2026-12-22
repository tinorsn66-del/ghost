# WorkBee R2 — tekoälyjen yhteiset kädet
Versio 2.0.0 • Bazzite Linux / AMD BC-250 • Python 3.10+
 
WorkBee ei sisällä kielimallia eikä käytä GPU:ta. Se toimii paikallisena
laboratorioteknikkona. ChatGPT (OpenAI API) suunnittelee, Gemini etsii vaihtoehtoja,
Grok arvioi loogisuutta. Valitut palvelut antavat rinnakkaiset ehdotukset,
pääarkkitehti palauttaa toimintalistan, WorkBee toteuttaa sen projektikopiossa
ja tarkastaja saa mitatut tulokset. Seuraava kierros saa edellisen tuloksen.
API-avaimet eivät kuulu pakettiin. R1 käyttää virallisia Chat Completions
-yhteensopivia REST-rajapintoja, ei verkkosivujen automaatiota tai tilien kierrätystä. R2:n selainpaneeli toimii lisäksi ilman API-avaimia käyttäjän hyväksymällä viestinvälityksellä.
 
## UUSI: paikallinen selainpaneeli (ei API-avaimia)

R2 asentuu erilleen R1:stä, eikä muuta R1:n tai Ghostin tiedostoja.
Käynnistä maksuton demotila asennuksen jälkeen:

```bash
~/.local/bin/workbee2 browser --demo
```

Selain avautuu automaattisesti osoitteeseen 127.0.0.1:8765 (vain oma kone).
Jos automaattiavaus ei onnistu, kopioi terminaalissa näkyvä koko osoite selaimeen.
Luo työ, syötä tavoite ja valitse tutkijat. Demotilassa paina ”Käytä simuloitua
vastausta” kullekin tutkijalle, sitten suunnitelmaan; hyväksy ja aja testi,
päivitä tila ja käytä simuloitua tarkastusvastausta. Näin koko selainpolku
testataan ilmaiseksi, ilman oikeita tekoälypalveluita tai Podmania.
Sulje palvelin Ctrl+C:llä terminaalissa. Poista STOP tarvittaessa käyttöliittymästä.

### Oikea selaintyö

1. Valmistele ensin Podman: ks. kohta 2. Tämä on ainoa oikeiden mallien
   tuottaman koodin suoritusympäristö. Ei isäntäajon varatietä.
2. Jos haluat käyttää olemassa olevia lähdetiedostoja, tuo erillinen kopio ennen
   selainpalvelimen avaamista:
   `~/.local/bin/workbee2 import ghost-koe ~/Lataukset/Ghost_koe_kopio`
3. Käynnistä `~/.local/bin/workbee2 browser`. Luo työ projektiin ghost-koe
   tai anna uusi nimi tyhjälle projektille.
4. Avaa palvelu kortin painikkeella. Kirjaudu itse tavalliseen selaimeesi.
5. Kopioi tehtävä WorkBeestä palvelun keskusteluun, lähetä itse, kopioi vastaus
   ja liitä se WorkBeen vastauskenttään. Kolmen tutkijan välilehdet voi avata
   rinnakkain; WorkBee kokoaa vastaukset automaattisesti suunnitelmaksi.
6. Kun pääarkkitehti on antanut JSON-suunnitelman, tarkasta se ja paina
   Hyväksy ja aja. Älä hyväksy tuntematonta tai epäilyttävää koodia.
7. Testitulokset siirtyvät tarkastajan valmiiseen viestiin. Kun viimeinen
   vastaus tallennetaan, seuraava kierros avautuu tai työ valmistuu.
8. Sulje selainpalvelin ennen CLI:n import-, restore- tai export-komentoja;
   palvelin pitää kirjoituslukon. Työjono ja vastaukset säilyvät
   browser-jobs-kansiossa. Avaa sama työ seuraavalla käynnistyskerralla.
   Tuotantotyöt ja demotyöt pitää avata alkuperäisessä käyttötilassaan.

Tämä ei ole automaattinen selaimen ohjain: käyttäjä kopioi/liittää ja lähettää
viestit palveluihin itse. WorkBee ei lue niiden sivuja, salasanoja, evästeitä
tai istuntoja, eikä tee kirjautumisia tai ohita kiintiöitä.
Selaintyössä palveluiden omat tilaus- ja käyttörajat ovat edelleen voimassa.
R2:n selainpalvelin käyttää vain loopback-osoitetta ja satunnaista
istuntotunnusta, tarkistaa Host- ja Origin-otsakkeet, eikä käytä ulkoisia
JavaScript- tai CSS-palveluja. Älä julkaise paikallista URL-osoitetta tai
välitä porttia internetiin. Paikallinen työjono sisältää projektiaineistoa.

## 1. Asennus ja yksi maksuton hyväksyntätesti
Pura ZIP esimerkiksi Lataukset-kansioon ja avaa terminaali:
 
```bash
cd ~/Lataukset/WorkBee_R2
bash install.sh
~/.local/bin/workbee2 acceptance
```
 
Testi käyttää kolmea simuloitua palveluntarjoajaa, ajaa yksikkötestit ja yhden
kokonaisen kehityskierron. Demo ajaa vain sisäänrakennetun, kiinteän Python-kokeen,
ei ulkoisen mallin koodia. Ei API-kutsuja, ei Podmania, ei internetiä, ei pipiä.
Odota WORKBEE_OK ja "Hyväksyntätesti valmis". Käytä `workbee2` lyhyesti, jos
~/.local/bin on PATHissa. Käyttöliittymä: `~/.local/bin/workbee2 browser`.
 
Asennus ei vaadi sudoa, ei muuta Bazziten järjestelmätiedostoja, eikä ylikirjoita
aiempaa WorkBee-asennusta. Sovellus on ~/.local/opt/workbee-r2; data ja asetukset
ovat ~/.local/share/workbee-r2. Älä anna muiden ohjelmien muokata datahakemistoa
samanaikaisesti. Uninstall: sulje WorkBee ja poista sovelluskansio ja
~/.local/bin/workbee2 käsin; data jää talteen. Älä poista dataa, jos haluat säilyttää projektit.
 
## 2. Kontin käyttöönotto oikeille kokeille
Tarvitset paikallisen rootless Podmanin. Ei Docker-varatietä, sudoa tai
isäntäterminaalin suoraa suorittamista. Tarkista ja lataa käyttäjän hyväksymä
konttikuva erikseen (vaatii verkkoa):
 
```bash
podman --version
podman pull docker.io/library/python:3.12-slim
~/.local/bin/workbee2 acceptance --container
```
 
Tämä toinen hyväksyntätesti on tarpeen vain kerran ennen oikeaa käyttöä.
Se testaa myös oikean konttiajurin ja projektihakemiston kirjoitussuojauksen,
ei käytä API:ta. Jos Podmanin cgroups/SELinux/oikeudet estävät suorituksen, työ
ei siirry automaattisesti isäntäjärjestelmään. Tarkista virhe. Tarvittaessa käytä
Bazziten ohjeiden mukaista rootless Podmania. Oletuskuva sisältää Pythonin;
Zig, C, make ja muut työkalut vaativat itse valmistellun sopivan konttikuvan,
jonka nimeksi asetetaan container_image. Suositus tuotantoon: lukitse itse
luotettavan kuvan digest. Kuvaa ei ladata tai vaihdeta agentin pyynnöstä.
 
## 3. API-asetukset (vain oikeaa käyttöä varten)
 
```bash
nano ~/.local/share/workbee-r2/config.json
# Kirjoita avaimet piilotettuna niin ne eivät päädy shell-historiaan:
read -rsp 'OpenAI API key: ' OPENAI_API_KEY; export OPENAI_API_KEY; echo
read -rsp 'Gemini API key: ' GEMINI_API_KEY; export GEMINI_API_KEY; echo
read -rsp 'xAI API key: ' XAI_API_KEY; export XAI_API_KEY; echo
~/.local/bin/workbee2 doctor
```
 
Aseta kullekin käytössä olevalle providers-osiolle oma tililläsi saatavilla oleva
mallinimi (model). Valitse Chat Completions -yhteensopiva tekstimalli. Mallinimet
jätetty tarkoituksella tyhjiksi: ei oleteta käyttöoikeuksia tai hintoja.
Jos jätät palvelun pois, aseta enabled: false ja jätä avain antamatta.
Vähintään yksi palvelu on käytössä; ChatGPT on oletusjohtaja ja Grok tarkastaja,
muuten käytetään ensimmäistä käytössä olevaa mallia. Avaimet annetaan aina
samaan terminaaliin; ne eivät tallennu WorkBeen configiin tai lokeihin.
Älä jaa avaimia malleille, projektitiedostoihin tai keskusteluleikkeisiin.
 
Viralliset dokumentit:
- OpenAI: https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create
- Gemini: https://ai.google.dev/gemini-api/docs/openai
- xAI: https://api.x.ai/docs/
- Podman: https://docs.podman.io/en/latest/markdown/podman-run.1.html
 
ChatGPT-tilaus ei ole sama asia kuin API-saldo. Palvelut saattavat laskuttaa
erikseen. Aseta palvelukohtaiset budjetit myös palveluntarjoajien hallintapaneeleissa.
WorkBee laskee jokaisen kutsuyrityksen, myös virheelliset; max_calls on
työkohtainen, EI euro- eikä päiväbudjetti. Palveluiden ilmoittama token usage
tallennetaan, jos palautetaan. Automaattisia uusintakutsuja ei ole.
Oletus: enintään 2 kierrosta, 12 kutsuyritystä, 4096 vastaustokenia/kutsu;
kolmella palvelulla yksi kierros tarvitsee 5 kutsua. Yhdellä palvelulla 3.
 
## 4. Käytännön tutkimus
 
```bash
# Tee ensin itse erillinen, tarkastettu pieni aineistokansio.
workbee2 import ghost-koe ~/Lataukset/Ghost_koe_kopio
workbee2 run ghost-koe "Tutki ja testaa funktion nopeutta muuttamatta tuloksia." --live --confirm-share --rounds 1 --max-calls 5
workbee2 status
workbee2 report TYON_TUNNISTE
workbee2 versions ghost-koe
workbee2 export ghost-koe ~/Lataukset/Ghost_koe_tulos
```
 
Import tekee vain kopion, ei muokkaa lähdettä. Tuonti luo uuden version ja
vaihtaa projektin aktiivisen version. Vie tulokset aina uuteen kansioon.
Älä tuo Ghostin ainoaa opittua tilaa tai tuotantohakemistoa; R2 on
pienen lähdekoodi- ja testiaineiston työkalu, ei satojen miljoonien synapsien
muistidatan kopiointiin. Tuonti hylkää piilotiedostot (myös .git), epäilyttävät
salaisuusnimet, linkit ja erikoistiedostot. Rajat: 8 MiB/tiedosto, 64 MiB/versio,
2000 tiedostoa/kansiota. Tee kuratoitu kansio ilman salaisuuksia.
 
--confirm-share on nimenomainen lupa lähettää projektin valikoitua tekstiä,
tavoite, mallien ehdotukset ja testituloksia käyttöön otetuille ulkoisille API:lle.
Pieniä UTF-8-tiedostoja lähetetään kontekstibudjetin rajoissa. Malli voi pyytää
READ-toiminnon ja sen tulos päätyy palautesilmukkaan. Tiedostonimiin perustuva
salaisuussuodatus ei tunnista kaikkia henkilötietoja tai avaimia tiedoston
sisällöstä. Älä tuo luottamuksellista dataa, jota et saa lähettää kaikille
valituille palveluntarjoajille. Lokit sisältävät mallien vastauksia ja testituloksia.
 
## 5. Tauko, palautus ja projektimuisti
 
```bash
# Toisessa terminaalissa:
workbee2 stop
# kun ajo on pysähtynyt:
workbee2 status
workbee2 clear-stop
workbee2 resume TYON_TUNNISTE --confirm-share
# Tarvittaessa nosta työkohtaista kumulatiivista budjettia tietoisesti:
workbee2 resume TYON_TUNNISTE --confirm-share --max-calls 15
workbee2 versions ghost-koe
workbee2 restore ghost-koe VANHA_VERSION_TUNNISTE
```
 
STOP on pysyvä paikallinen lippu. Se keskeyttää aktiivisen testiprosessin ja
estää uudet API-kutsut/toiminnot. Jo lähtenyt HTTPS-kutsu voi valmistua tai
odottaa verkkoyhteyden aikakatkaisua; sitä ei välttämättä voi peruuttaa palvelussa.
Käynnissä olevan työn rinnalla toinen kirjoittava WorkBee estetään tiedostolukolla.
API-virhe, kutsuraja ja vääränmuotoinen suunnitelma tauottavat työn. Jatkaminen
aloittaa kesken jääneen kierroksen uudestaan, mutta säilyttää kutsulaskurin
ja aiemmat lokit. Malliasetukset on jäädytetty työhön; jos vaihdat
palveluita tai mallinimiä, aloita uusi työ. Avaimen voit korjata ja jatkaa.
 
Version julkaisu tarkoittaa uutta paikallista kopiota, ei tuotantoon vientiä.
Kaikki toiminnon muutokset tapahtuvat tilapäisessä kopiossa. Versio hyväksytään
vain, jos vähintään yksi EXEC onnistui ja kaikki ajetut EXEC-testit päättyivät
virheettömästi; epäonnistunut koe jätetään historiaan. Läpäisy ei osoita koodin
oikeellisuutta; mallin luoma testi voi olla heikko. Tarkasta ennen käyttöä.
Prosessin kaatuminen juuri version vaihdon ja työn tilan tallennuksen välissä
voi jättää uuden version aktiiviseksi vaikka kierros ei ole merkitty valmiiksi;
tarkista versions ennen resumea. Äkillinen SIGKILL voi jättää stage-kansion tai
kontin, tarkista podman ps -a ja poista vain nimeltään workbee-... oma kontti.
 
Projektiversiot ja työraportit säilyvät paikallisesti, joten työt eivät riipu
keskusteluiden pituudesta. Ei ulkoista Git-integraatiota R2:ssa.
Versioiden määrän mukana levytila kasvaa; pidä silmällä levytilaa.
 
## 6. Rajaukset, turva ja protokolla
 
WorkBee suorittaa mallin ehdottamia toimintoja vain omassa projektikopiossa.
WRITE, READ, COPY, EXTRACT (ZIP/TAR), EXEC (argv-lista, ei host-shelliä).
Enintään 12 toimintoa/kierros. Rootless-kontti: verkkoton, read-only projektimount,
read-only juuritiedostojärjestelmä, rajattu CPU/RAM/PID/ajoaika/lokikoko,
ei API-avaimia eikä kotikansiota. Kontissa kirjoita väliaikaiset käännöstulokset
/tmp-kansioon; jokainen EXEC on erillinen kontti, joten yhdistä käännös ja
testaus samaan komentoajoon tarvittaessa. Testin tuottamia binäärejä ei
automaattisesti kopioida pois kontista. Koodin kirjoitus pysyy WorkBeen
tiedostotoiminnoissa. Kontit eivät ole täydellinen suoja haitalliselta koodilta;
pidä Podman ja isäntä ajan tasalla, käytä luotettavaa konttikuvaa.
 
R2 ei tarjoa työpöydän tai GPU:n käyttämistä, pääsyä Ghostin elävään tilaan,
automaattista Git-pushausta, verkkoselaamista tai API-käyttörajojen kiertämistä.
Käyttöliittymä on paikallinen selainpaneeli, terminaalivalikko ja komennot. Rinnakkaisuus koskee mallien
ehdotuksia; tiedostomuunnokset ja testit ovat järjestyksessä, jotta versio
ei rikkoudu. “Muisti” on tiedostoihin tallennettu historia, ei oppiva verkko.
 
## 7. Testaustilanne toimitettaessa
 
Toimitusympäristössä suoritetaan yksikkötestit ja simuloitu kehityskierto.
Tarkka testiloki: TEST_RESULTS.txt. Oikeiden palvelujen autentikointia,
mallien vastausten laatua, laskutusta, rootless Podmanin todellista eristystä
tai juuri BC-250/Bazzite-yhdistelmää ei voida vahvistaa tässä ympäristössä.
Siksi ennen oikeaa käyttöä acceptance --container sekä ensimmäinen yhden
kierroksen oikea työ. Älä käytä tuotantodataa ensimmäisessä kokeessa.
