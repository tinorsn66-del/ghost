# Android AI Engine R2 – MNN-pohja
19.12.2026 • Mi 9T Pro / Snapdragon 855 / Adreno 640 / 6 Gt RAM
VoltageOS 5.9 Android 16 • Ghostista erillinen projekti

R2:ssa käytetään olemassa olevaa MNN Chat -Android-sovellusta
laskentamoottorin ensimmäisenä käyttökelpoisena pohjana. Mobile-O:n
ja Show-o2:n lopullista mallivalintaa ei ole lukittu. R2 EI sisällä
valmista uutta AI-moottoria, APK:ta tai oikeita mallipainoja.
Valmis MNN Chat voi jo toimia puhelimella; omat multimodaaliset
painot vaativat porttausta.

## 1. Ensimmäiseksi suoraan puhelimeen
Virallinen MNN Chat:
- Google Play: https://play.google.com/store/apps/details?id=com.alibaba.mnnllm.android.release
- GitHub-README ja valmistajan APK-linkit:
  https://github.com/alibaba/MNN/blob/master/apps/Android/MnnLlmChat/README.md
- Tarkastettu upstream-README listasi APK 0.8.3:
  https://meta.alicdn.com/data/mnn/apks/mnn_chat_0_8_3.apk

Asenna normaalisti puhelimen kautta. Ei roottausta, ei flashausta.
Älä lataa epävirallisia APK-peilejä. Jos MNN Chat on jo asennettu,
älä poista sitä tai sen tietoja. Käytä sovelluksen omaa mallivalikoimaa.
Valitse pieni FastVLM-malli, jos saatavilla, ja sitten SANA erikseen
vain referenssitestiksi. Jos niitä ei löydy, käytä pientä saatavilla
olevaa mallia laskentatestinä tai jätä testi väliin. NE EIVÄT ole
lopullisen uuden AI:n erillisiä persoonia eikä niitä ole hyväksytty
lopulliseksi mallikokoonpanoksi. MNN:n valmis SANA ei ole Mobile-O:n
koulutettu diffusion head eikä se saa korvata sitä.

## 2. Bazzitessa – käytännön mittaukset
Pura ZIP erilleen R1:stä ja Ghostista:
```bash
cd ~/Lataukset
unzip -n Android_AI_Engine_R2.zip
cd Android_AI_Engine_R2
bash scripts/host_probe.sh
adb devices
bash scripts/phone_probe.sh
```
Aja MNN Chatissa yksi lyhyt tekstikysymys. Aja samalla:
```bash
bash scripts/sample_phone.sh 60
```
Se kerää 5 sekunnin välein muistia, MNN-prosessin PSS/RSS-tietoja,
akun lämpötilaa (ei SoC:n lämpötila) ja akkutasoa. Ei koko logcatia
eikä keskustelusisältöjä. ADB:n täytyy nähdä vain yksi laite
(tai ANDROID_SERIAL on asetettu). Voit myös ajaa R1:stä tutun
native/probe.cpp:n build_probe.sh- ja run_probe.sh-komentojen avulla,
kun ANDROID_NDK_HOME on asetettu.
Lähetä results/host.txt, phone_*.txt ja mnn_runtime_*.txt.

### Ensimmäinen ohjelmallinen yhteys samaan MNN-malliin
Avaa MNN Chatin oikean yläkulman asetukset, ota API-palvelu käyttöön
vain testin ajaksi, lue portti sekä avain sovelluksesta. Pidä puhelin
luotetussa verkossa; jos mahdollista, katkaise WiFi/mobiilidata
latausten jälkeen. Sovellus voi kuunnella myös LANissa.
R2 käyttää vain USB ADB:n localhost-forwardia, joka poistetaan ajon
lopussa. Älä julkista palvelinta internetiin.
```bash
read -rsp 'MNN API key: ' MNN_API_TOKEN; echo
export MNN_API_TOKEN
python3 scripts/phone_api.py --list
python3 scripts/phone_api.py --model 'TÄSMÄLLINEN_MALLIN_ID'
unset MNN_API_TOKEN
```
Jos --list ei toimi sovellusversiossa, syötä sovelluksessa näkyvä
API-mallitunniste suoraan. Portti on oletuksena 8080, vaihda
--port-valitsimella tarvittaessa. Työkalu tallentaa vastauksen ja
keston; ei väitä tok/s-mittausta ellei palvelin raportoi tokenmääriä.
Testin jälkeen kytke API-palvelu pois sovelluksesta.

## 3. MNN:n oma lähdekoodikäännös (valinnainen, ei asennusta)
```bash
bash scripts/prepare_sources.sh mnn
export ANDROID_NDK_HOME="$HOME/Android/Sdk/ndk/27.2.12479018"
bash scripts/build_mnn_app.sh
```
Korvaa NDK-polku oikealla polulla. Vaatii JDK/Gradle/Android SDK:n
(esim. API 35 upstream build.gradle), NDK 27.2.12479018, CMake,
make, git ja verkkolataukset. Upstreamin Gradle-wrapperia käytetään.
Native build -asetuksiin lisättiin Vulkan upstreamin OpenCL-pohjan
lisäksi. APK rakennetaan upstreamin assembleStandardDebug-kohteella
ja kopioidaan build/MNN_Chat_R2_upstream_debug.apk:ksi. Ei adb install
-komentoa. Tarkista allekirjoitus ennen mahdollista asennusta.
Käännöstä ei ole tehty tämän ZIP:n luontiympäristössä.

## 4. Mobile-O:n varsinainen porttaus (tutkimuskäyttö)
Mobile-O:n lähdekoodin ja painojen lisenssi upstreamin mukaan
CC BY-NC-SA 4.0, mallikortissa voi olla eri CC BY-NC -merkintä.
Kaupallinen käyttö/jakelu edellyttää lisenssin selvitystä ja
tarvittaessa kirjallista lupaa. Show-o2 pysyy mukana vaihtoehtona.
```bash
bash scripts/prepare_sources.sh mobileo
# Erillisessä Python 3.12 -ympäristössä:
python -m pip install huggingface_hub
python scripts/mobileo_fetch.py
python scripts/mobileo_fetch.py --download
```
Ensimmäinen komento hakee virallisen lähdekoodin, ei asenna
riippuvuuksia. Manifesti sisältää revision ja koon. Lataa ainoastaan
Amshaker/Mobile-O-0.5B/final_merged_model_23620.
Varaa vapaata levytilaa myös konversiolle ja välimuisteille.

Upstreamin requirements.txt sisältää FlashAttention 2.6.2:n ja
Diffusers 0.35.2:n. Älä asenna CUDA/ROCm-ajureita tai muuta
Ghostin ympäristöä tätä varten. Viralliset Python-demot
käyttävät cuda:0:aa suoraan; BC-250:n ROCm-yhteensopivuutta
ei ole todettu. Yhteensopivassa erillisessä PyTorch-ympäristössä:
```bash
python scripts/mobileo_reference.py understand "Name the colors from left to right." --image fixtures/three_colors.png --offline
python scripts/mobileo_reference.py generate "A blue ceramic mug on a wooden table." --offline
```
Jos offline-lataus pysähtyy puuttuviin upstreamin riippuvuuspainoihin,
selvitä ne lokista ennen verkkoyhteyden sallimista.

### Oikean checkpointin komponenttien vienti
Mobile-O-App/export.py:n iOS-malliluokassa on jo ulostuloja
connectorille, DiT:lle, VAE:lle, vision encoderille ja LLM:lle.
R2 käyttää samaa virallista malliluokkaa ilman CoreML:ää.
Kokeellinen ONNX-vienti:
```bash
# Omassa, yhteensopivassa export-venvissä tarvitaan PyTorch,
# virallisen malliluokan riippuvuudet, onnx, onnxruntime, numpy.
python scripts/export_mobileo.py connector
MNNConvert -f ONNX --modelFile build/connector_77/graph.onnx --MNNModel build/connector_77/graph.mnn --bizCode R2
python scripts/mnn_parity.py build/connector_77/graph.mnn build/connector_77/fixture.npz
```
MNNConvert ja Python MNN täytyy hankkia keskenään
yhteensopivasta virallisesta versiosta.
Vienti käyttää OIKEAA Mobile-O:n projektoria ja tallentaa
PyTorch/ONNX-vertailun, mutta syötetensorit ovat synteettisiä.
Ei korvaa VLM:n todellisia välikerrosten tiloja lopputuotteessa.
Vastaavilla komennoilla voi yrittää dit-, vae- ja vision-vientejä
yksi kerrallaan. Nämä eivät ole vielä yhdessä toimiva generointiputki.
MNN-pariteetti on CPU-kokeilu, ei Android GPU -todennus.
Export ja MNN-pariteetti testaamatta tässä ympäristössä.

## 5. Ei laadun heikennystä hiljaa
Vertaa R1:n virallista Show-o2-referenssiä ja Mobile-O:n referenssiä
samalla kuva- ja tekstisisällöllä. Käytä docs/QUALITY.md:n pientä
tehtäväjoukkoa. Kirjaa omat havainnot fixtures/quality_review.json:iin.
Vasta kun teksti (FI/EN), kuvan ymmärtäminen ja kuvan generointi
toimivat hyväksyttävästi, testataan Androidissa koko putki.
Ei tekoälymallin vaihtoa kesken ajon; ei itsenäistä kuva-AI-persoonaa.
Itseohjautuvuus, muisti, 3D-keho, puhelut ja ROM-integraatio
ovat myöhempiä vaiheita. TaoAvatar on valmis tutkittava puhe/ilme-
laajennus, ei korvaa vapaasti muokattavaa Godot-kehoa.

## Toteutustila
Hostin neljä automaattista testiä: syntaksi, HTTP API -sopimus
mock-palvelimella, arviointiportti ja C++ CPU -pistetulo.
Oikea puhelin, Android APK, MNN, mallipainot ja ONNX eivät olleet
saatavilla paketin valmistusympäristössä. Ei mallin suoritusarvioita
Mi 9T Prolle eikä valmista integroitua moottoria.
