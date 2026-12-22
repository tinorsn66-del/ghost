# WorkBee R3 — selainavusteinen ja paikallinen automaattinen tila

R3 säilyttää R2.1:n korjatun selaimen ja projektihistorian. R3 ei sisällä
kielimallia, eikä asenna sellaisia automaattisesti. R2 jää erillisenä ohjelmana
koneelle. R3 käyttää samaa ~/.local/share/workbee-r2 -datahakemistoa ja
kirjoituslukkoa, jotta historia jatkuu. Älä aja R2:ta ja R3:a samanaikaisesti
tai avaa R3:n paikallismallitöitä vanhassa R2:ssa.

## Asennus Bazzite
Sulje ensin WorkBee R2 (Ctrl+C). Pura ZIP ja suorita:
```bash
cd ~/Lataukset/WorkBee_R3
bash install.sh
~/.local/bin/workbee3 clear-stop
~/.local/bin/workbee3 browser --demo --no-open
```
Kopioi uusi koko URL olemassa olevaan Firefoxiin. Luo yksi työ ja paina
"Aja koko demo automaattisesti". Kaikki simuloidut vaiheet suoritetaan,
mukaan lukien kiinteä Python-koe ja palautus. Sivun tila päivittyy.
Ei oikeita tekoälypalveluita, ei API-kuluja, ei Ghost-tiedostoja.

## Oikean eristyksen varmistus
Sulje selainpalvelin ennen CLI-komentoja. Käytössä täytyy olla rootless Podman.
```bash
podman pull docker.io/library/python:3.12-slim
~/.local/bin/workbee3 acceptance --container
```
Tämä ajaa testit sekä todellisen konttismoken. Ei pilvi-API-kutsuja.
Jos testi epäonnistuu, korjaa Podmanin ympäristö. Ei sudoa, ei Firefoxin
hiekkalaatikon poistamista, ei automatisoitua host-ajon varatietä.
Jos haluat kääntää Zig/C-koodia, valmistele oma erillinen luotettava
konttikuva työkalujen kanssa ja aseta container_image config.jsoniin.

## Vaihtoehto A — ChatGPT, Gemini ja Grok tavallisissa selaimissa
```bash
~/.local/bin/workbee3 browser --no-open
```
Luo työ; jätä Paikallinen automaattinen malli tyhjäksi.
Kopioi ja avaa -painike kopioi tehtävän ja avaa palvelun erilliseen välilehteen.
Liitä viesti ja lähetä se itse palveluun. Kopioi vastaus palvelun normaalilla
kopiointitoiminnolla, palaa WorkBeehen, paina Liitä leikepöydältä ja tarkista
vastaus ennen tallennusta. Jos selaimen leikepöytälupa estää lukemisen, käytä
Ctrl+C/Ctrl+V. WorkBee kokoaa ehdotukset ja luo suunnitelman automaattisesti.
Hyväksy suunnitelma ennen eristettyä ajoa. Tulokset näkyvät automaattisesti.

R3 ei automatisoi ulkoisten sivujen lukemista, lähettämistä, kirjautumista
tai käyttökiintiöiden kiertämistä. Selainten ja palveluiden omat käyttösäännöt
sekä käyttökiintiöt ovat edelleen voimassa; tämä on avustettu työnkulku.

## Vaihtoehto B — täysin automaattinen viestinvälitys paikallisen mallin kautta
WorkBee itse ei edelleenkään sisällä kielimallia. Käytä jo asennettua
Ollama- tai llama.cpp-yhteensopivaa mallipalvelinta samassa koneessa.
Paikallinen rajapinta /v1/chat/completions, vain 127.0.0.1, ei API-avainta,
ei ulkoisia HTTP-pyyntöjä WorkBeen paikalliselta adapterilta.
Ollaman esimerkkiportti 11434, llama.cpp-palvelimen portti valitaan itse.
Valitse paikallinen asennettu malli; älä aseta pilvimallia tai reititä
paikallisen palvelimen kautta pilveen, jos haluat pysyä täysin paikallisessa.
Tämä jakaa BC-250:n laskentaresurssit paikallisen mallin ja kokeiden kesken.
R3 tekee yhden mallikutsun kerrallaan RAM-kuorman vähentämiseksi.
Mallin laatu, nopeus ja muistin tarve eivät ole taattuja.

```bash
~/.local/bin/workbee3 browser --no-open
```
Luo työ, avaa Paikallinen automaattinen malli ja täytä mallin tarkka nimi
sekä portti. Valitse tarvittavat tutkijaroolit. Paina Jatka automaattisesti:
WorkBee pyytää ehdotukset, kokoaa suunnitelman ja pysähtyy hyväksyntään.
Hyväksy ja aja: WorkBee suorittaa testit ja lähettää tulokset automaattisesti
paikalliselle tarkastajalle. Seuraava kierros pysähtyy uudelleen hyväksyntään.
Samaa mallia käytetään oletuksena eri rooleissa; nämä eivät ole oikeita
ChatGPT-, Gemini- tai Grok-malleja. Jos haluat eri paikallisen mallin per rooli,
lisää asetustiedostoon (vanhassa configissa kenttä ei ole pakollinen):
```json
"local_role_models": {
  "chatgpt": "arkkitehdin-paikallinen-malli",
  "gemini": "tutkijan-paikallinen-malli",
  "grok": "tarkastajan-paikallinen-malli"
}
```
Käytä oikeita omalla palvelimellasi olevia mallitunnisteita. Paikallinen
kutsulaskuri on työkohtainen; kierrosten vaatiman kutsumäärän lisäksi kolme
ylimääräistä yritystä. Virhe tauottaa, ei automaattista uusintaa.
STOP estää uudet kutsut; käynnissä oleva HTTP-pyyntö voi odottaa aikakatkaisua.
Oikea paikallinen mallipalvelin / BC-250 täytyy testata käyttäjän koneella.
Potentiaalisesti mallin koodi on epäluotettavaa; kontti ei ole täydellinen
suoja. Pidä ihmisen hyväksyntä ja projektikopiot käytössä.

## Projektit ja data
Tuo Ghostista vain erillinen lähdekoodi-/koekopio, EI alkuperäistä tilaa:
```bash
~/.local/bin/workbee3 import ghost-koe ~/Lataukset/Ghost_koe_kopio
```
Valitse selaimessa sama projektinimi. Sulje selainpalvelin ennen import/export.
Vienti uuteen hakemistoon:
```bash
~/.local/bin/workbee3 export ghost-koe ~/Lataukset/Ghost_koe_tulos
```
Vanha README_FI.md sisältää R2:n yhteisiä teknisiä rajauksia. R3-komento on
workbee3, selainpalvelin portissa 8765. API-tila on edelleen mukana, mutta
sitä ei tarvitse käyttää. Käyttöliittymä on paikallinen ja salaisella
istuntotunnuksella suojattu. Älä jaa URL:ia, äläkä avaa porttia ulkoverkkoon.
