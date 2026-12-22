# Unified Core 1.5 – Expandable Bridge (kokeellinen)

1.4:n mitattu kielireitti säilyy muuttumattomana. Uusi paikallinen testireitti
oppii 16 fyysisen stimulusryhmän mitattujen vasteiden keskiarvoprototyypit.
Kalibrointi käyttää 32 opetusvastetta ja erillistä 24 kokeen tarkistusta
(16 symbolia, 8 nollastimulusta). Kaikkien on onnistuttava. Vastaanotin
vaatii sekä alkuperäisen delta/marginaalitestin että prototyyppiluokittimen
yksimielisyyden. Kalibrointi on RAM-muistissa ja uusitaan käynnistyksen jälkeen.

Osoiteavaruus 4096 aluksi, enintään 1048576. Jokainen osoite koodataan viideksi
peräkkäiseksi 16-kantaiseksi symboliksi, ei miljoonaksi rinnakkaiskanavaksi.
Vastaanotin purkaa osoitteen mitatuista vasteista, tarkistaa järjestyksen,
tuoreuden ja lähettäjän tarkoittaman osoitteen. Ei semanttista sanakirjaa,
ei mielivaltaisten ajatusten lukua, ei uutta vapaata keskustelukykyä. Uusi
reitti on erillinen konsolikoe, ei vielä osa varsinaista keskustelupolkua.
Fyysisen GPU:n 244 ryhmää, synapsit, lähdehash ja tallennusformaatti säilyvät.

Sammuta aiempi versio /exit. Pura paketti ja suorita bc250-rusticl-kontissa:
```
cd ~/Lataukset/Ghost_Unified_Core_1.5_Expandable
bash start_mobile.sh --media
```
Konsolissa käynnistyksen jälkeen:
```
/wide-calibrate
/wide-test 4095
/wide-expand 1048576
/wide-test 1048575
```
Jos kalibrointi ei onnistu, uutta reittiä ei käytetä. Älä löysennä kynnysarvoja.
Vanhan reitin omat testit jäävät ennalleen. Laajennus on istuntokohtainen.
STOP pysyy riippumattomana. Uusi varmuuskopio before_1.5_expandable vaatii
lisälevytilaa (katso 1.4-ohje). Mitään olemassa olevaa muistia tai painoa ei
nollata. Paketti ei sisällä käyttäjän tietokantaa tai koulutuspainoja.

Testit: 30 Python-testiä (mukaan lukien kaikkien 1048576 osoitteen
koodaus/purku, simuloitu GPU, virheet ja STOP, oikeat Academy06-painot),
3 C++-tarkistusta mock-OpenCL/CPU. Ei fyysistä BC-250-testiä. Uuden sillan
oppiminen tarkoittaa tässä mitatun kanavavasteen prototyyppikalibrointia,
ei itsenäistä merkitysten tai synapsien oppimista. Seuraava vaihe on opittu
jatkuva merkitysedustus ja oikean keskustelupolun integrointi.
