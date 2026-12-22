# Ghost Unified Core 1.6 – Neural Learning & Expression (kokeellinen)

Päivitys 1.5:stä. Käyttää alkuperäistä continuity_01-hakemistoa, identiteettiä,
GPU-tallennusta ja School05/Academy06-painoja. Paketti sisältää ohjelmiston,
ei käyttäjän muistia tai painoja. Ennen käynnistystä varmistetaan tiedostot
ja tehdään uusi varmuuskopio before_1.6_learning (tarvitsee levytilaa).
Älä käynnistä kahta versiota samaan muistihakemistoon. STOP säilyy.

## Käynnistys
Sammuta nykyinen versio /exit ja odota CHECKPOINT_SAVED sekä STOPPED.
Pura ZIP ~/Lataukset-hakemistoon. Käytä bc250-rusticl-konttia:
```
cd ~/Lataukset/Ghost_Unified_Core_1.6_Learning
bash start_mobile.sh --media
```
NEURAL LEARNING READY kertoo oppimiskerroksen alustuksesta, ei onnistuneesta
ajatusten tulkinnasta. /learning-status näyttää mitatut näytteet, ennustevirheen
ja vertailuvirheen, opetus- ja validointiparit sekä association_ready-kentän.
Oppiminen käynnistyy auto-tilassa. Ennusteoppiminen käsittelee 244 ryhmän
rauhallisia tilanäytteitä myös ilman käyttäjäviestiä. Ennuste arvioidaan ennen
päivitystä verrattuna edellisen tilan toistamiseen; pienempi MSE on parempi.

## Merkitysoppiminen
Vain GPU-varmennetut käyttäjän ilmoittamat havainnot kelpaavat opetuspariksi.
Esimerkiksi `Havainto: punainen pallo, pöydällä. | Mitä näet?` ilman
Harjoitus:-etuliitettä. Harjoitus-reitti ei opeta kokemusmuistia. Käytä eri
havaintoja ja anna rauhallisen näytteen saapua ennen seuraavaa viestiä.
Lokissa quiet_learning_pair kertoo hyväksynnästä tai hylkäyksestä.
/learning-mode train tai auto opettaa; /learning-mode validate on erilliselle
käynnistyskerralle, jossa ei ole opetettu merkityksiä. Validointiin tarvitaan
uudet, aiemmin käyttämättömät havaintokontekstit vähintään kahdesta opitusta
merkitysluokasta. /learning-status näyttää luokkakohtaiset vaatimukset.
Uusi opetusrevisio edellyttää uutta validointia. Älä löysennä kynnysarvoja.
Hyväksytty, riittävän vakaa rauhallinen vaste voi käynnistää kokeellisen
assosiaation sanallistamisen ilman uutta käyttäjän viestiä. Tuloste merkitään
kokeelliseksi, ei varmennetuksi ajatukseksi tai uudeksi havainnoksi.
/learning-feedback ID correct|wrong kirjaa arvion kokeellisen ilmaisun eid:lle.

## Rajat
Kyseessä on oppiva lisälukija ja tilan ennustin, ei koko GPU:n synapsien eikä
kielimallin jatkuva uudelleenkoulutus. Vanha keskustelureitti on ennallaan:
stored_only ja sen varavastaus voivat edelleen esiintyä. Käsitteistö on rajattu
School05:n tukemiin havaintoihin. Miljoonan osoitteen silta on edelleen
konsolikokeilu. Ei vapaata ajattelua, puheoppimista tai yleistä keskustelukykyä
koskevaa näyttöä. Uusi GPU-lukija tarvitsee fyysisen BC-250-testin.

## Testit
39 Python-testiä (9 uutta oppimistestiä), 3 C++-tarkistusta mock-OpenCL/CPU.
Academy06-testit ajoivat oikeilla koulutuspainoilla. TEST_REPORT_1.6.txt
sisältää todellisen ajon tulosteen. Ei fyysistä BC-250- tai Android-testiä.
