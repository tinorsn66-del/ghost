# Ghost Unified Core 1.3 – kokeellinen kieli- ja aisti-integraatio

Pura omaan hakemistoon, älä korvaa 1.2-versiota. Pysäytä vanha Ghost hallitusti /exit-komennolla ennen käynnistystä. Älä käytä --initialize-gpu. Sama alkuperäinen run-hakemisto, UUID, GPU-tallennus, keskustelumuisti ja puhelimen yhteysavain säilyvät. Uusi erillinen varmuuskopio tehdään ennen ajon avaamista, lukon alla. Vapaata levytilaa tarvitaan noin 13 GiB tai enemmän. Uudet koulutuspainot ladataan alkuperäisestä paikallisesta Academy 06 -tuloshakemistosta; ZIP ei sisällä painoja. Jos polku poikkeaa, aseta GHOST_ACADEMY_06. Python-ympäristössä tarvitaan torch, Pillow ja numpy. GPU:n koodi on muuttamaton 1.2:sta, myös manifestin lähdekoodihajautus säilyy.

## Käynnistys
```
distrobox enter bc250-rusticl
cd ~/Lataukset/Ghost_Unified_Core_1.3
PY="$HOME/GhostAI/venvs/fingpt/bin/python"
"$PY" -c 'import torch, PIL, numpy; print("OK")'
bash start_mobile.sh --media
```
Ilman --media kuva/äänivastaanotto ei käynnisty. Vanhat Tailscale-osoite, portti 8788 ja sovelluksen avain säilyvät. Ei uusia ulkoisia mallipalveluita. Jos Pillow puuttuu, asenna se kyseiseen ympäristöön `"$PY" -m pip install Pillow`.

## Testit
```
GHOST_ACADEMY_06="$HOME/Lataukset/Ghost_Academy_06_Mega500K/runs/ylioppilas_20261213_195745" "$PY" -B tests/test_academy06.py
```
Puhelimesta tai terminaalista: `Käännä: omena`, `Käännä: apple`, `Tekstikoe: Suomi`, `Kuka olet?`, `Muistatko minut?`, `Mitä näet?`. Tekstikoe on rajoitettu byte-dekooderin jatke, ei kysymykseen vastaamista eikä muistiväite; sitä ei tallenneta pysyvään kokemushistoriaan. Käännös hyväksytään vain tunnetulle yksiselitteiselle sanalle, jos mallin luokka ja tuottama sana vastaavat koulutussanastoa. Kameran tulkinta on synteettisillä kuvilla opetetun luokittimen kokeellinen arvio, ei esineen tunnistus; tasavärinen kuva hylätään muodon osalta, muutkin oikeat kuvat voivat tuottaa virheellisiä arvioita. Havainnot tallentuvat nykyisen L4/L1-polun kautta epävarmoina mallihavaintoina. Äänen mitatut piirteet säilyvät, puheentunnistusta ei lisätty. Korjaavan kielimallin painoja ei aktivoida, koska hyväksymisraja jäi täyttymättä. Ei vapaata keskustelua, yleistä matematiikkakykyä, neuraalista identiteetin sanallistamista tai uutta itseoppimista. L1:n aiemmat muisti- ja identiteettivastaukset jäävät ohjelmallisiksi. Ei muutoksia STOP-tiedostoon tai käyttöoikeuksiin.

## Paluu
Pysäytä 1.3 hallitusti /exit. Käynnistä 1.2 normaalilla start_mobile.sh-komennolla. Sama run-hakemisto säilyttää uudet keskustelut. Ennen 1.3:a otettu varmuuskopio on alkuperäisen 1.1-kansion backups/before_1.3 -hakemistossa; älä palauta sitä automaattisesti, koska silloin uudemmat muistot menetetään.

## Testauksen rajat
11 Python-ohjelmistotestiä läpäisty: seitsemän aikaisempaa testiä ja neljä uusilla todellisilla Academy 06 -painoilla. Testattu Linux CPU -ympäristössä ja väliaikaisella SQLite-tietokannalla, simuloidulla GPU-mittauksella. Ei todellista BC-250/OpenCL- eikä Android-laitetestiä. Testit eivät osoita yleistä kielen tai todellisten kamerakuvien ymmärtämistä.
