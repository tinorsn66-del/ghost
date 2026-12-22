# Ylioppilas Mega 500K – lisäosa

Kaikki alkuperäisen Ylioppilas-paketin ohjelmat säilyvät. README_FI.md sisältää korjaavan 05.1:n sekä näkö-, kuulo- ja käsitetreenin. Tämä lisäosa tuo levypohjaisen suuren korpuksen ja jatkettavan dekooderikoulutuksen. Se ei tuo valmiiksi 500 000 sanaa eikä uusia oikeita kuva- tai ääniaineistoja.

Tavoitteet: 500 000 erilaista suomen sanamuotoa (ei välttämättä perussanaa), 100 000 englannin sanamuotoa, 5 miljoonaa lausetta, 100 000 dialogiharjoitusta. Vain suomen 500K on tässä koodissa täyden korpusajon portti. Muut ovat raportoitavia tavoitteita, eivät valmistumisväitteitä. Sanamuodot lasketaan NFC-normalisoituina pienaakkosina, ei keksittyjä taivutuksia. Vieraskielisiä sanoja voi esiintyä suomeksi merkityssä aineistossa; laskuri ei ole kielentunnistin.

## Käynnistys

```bash
cd ~/Lataukset
unzip -n Ghost_Academy_06_Mega500K.zip
cd Ghost_Academy_06_Mega500K
PY="$HOME/GhostAI/venvs/fingpt/bin/python"
"$PY" -B testaa.py
bash lataa_kotus.sh
mkdir -p aineistot/fi aineistot/en
```

Lisää luvalliset suomenkieliset tekstit tiedostoon `aineistot/fi/lauseet.txt` (yksi lause per rivi, 2–240 UTF-8 tavua). Englanninkieliset vastaavasti `aineistot/en/lauseet.txt`. Sanamuotolistat ja dialogirivit voidaan antaa erillisillä --fi-words, --en-words, --fi-dialogue, --en-dialogue argumenteilla. Tiedostot eivät sisälly toimitukseen. Tarkista lähteiden lisenssit ja pidä henkilötiedot sekä Ghostin kokemusmuisti poissa aineistosta. Kotuksen lataus säilyy aiemmasta paketista. Lisäkorpuksia: Kielipankki ja OPUS (ks. README_FI.md). Pitkät rivit ohitetaan, joten pilko tekstit etukäteen.

```bash
"$PY" -B mega500k.py --out runs/aineisto01.db \
 --kotus aineistot/nykysuomensanalista2024.txt \
 --fi-text aineistot/fi/lauseet.txt --en-text aineistot/en/lauseet.txt
```

Jos lisäaineistoa ei vielä ole, jätä molemmat --text-argumentit pois. Ohjelma laskee vain harjoitusjaon yksilölliset sanamuodot ja poistaa identtiset rivit kunkin kielen ja aineistolajin sisällä. Testijako on deterministinen rivin perusteella; ei takaa semanttisesti riippumatonta koetta. Lisäaineistojen jälkeen rakenna uusi tietokanta uudella nimellä. Ei automaattista latausta muilta sivuilta.

```bash
"$PY" -B train500k.py --data runs/aineisto01.db \
 --resume ../Ghost_Koulupaiva_05/school_day_05/latest.pt \
 --out runs/mega01 --threads 4 --batch 4 --epochs 1
```

Jos 500K ei täyty, käytä `--pilot --limit 1000` kokeiluun ja uutta tuloshakemistoa. Täysi kierros käy kaikki harjoitusrivit läpi. Kesto voi olla päiviä tai viikkoja, mittaa ensin pilotti. Jatko: sama komento uudella --out-arvolla ja `--continue-from runs/mega01/latest.pt`. Käytä samaa aineistoa ja alkuperäistä checkpointia. Tallennus kierroksen lopussa; keskeytyksen jälkeen keskeneräinen kierros menetetään. STOP-tiedosto toimii kuten aiemmin. Ei automaattista tuotantoon kytkemistä. Vain dekooderin kopio harjoittuu, ei koko L1 eikä alkuperäinen päivä 05.

## Ylioppilaskokeen osat

1. Vanhan kielitaidon regressio: README:n repair05 ja alkuperäinen päivä 05 loppukoe.
2. Sanaston kattavuus: mega500k.py raportti. Tavuhäviö: train500k.py. Nämä eivät mittaa merkityksen ymmärtämistä.
3. Käsitteet, näkö, kuulo: README:n academy06-komennot ja niiden nykyiset kokeet.
4. Tulevat erilliset kokeet (ei toteutettu): sanojen määritelmät ja käyttö uusissa tilanteissa, laaja keskustelu, oikeat kamerakuvat, vapaan puheen WER/CER, todellisten L1-muistojen sanallistaminen. Ei hyväksyttyä ylioppilastutkintoa ennen näitä.

Ei muutoksia GPU-checkpointiin, identiteettiin, SQLite-kokemusmuistiin tai Android-sovellukseen. Uudet painot ovat kokeellisia eikä korpusdekooderi ole vielä live-yhteensopiva.
