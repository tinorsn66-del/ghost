# Mega 500K -laajennus

Katso ensin MEGA500K_FI.md. Alla alkuperäiset koulutusvaiheet säilytettyinä.

# Ghost Academy 06 – Ylioppilas / vaihe A

Kokeellinen, offline-koulutuspaketti Ghostin nykyiseen 1.2-kehityslinjaan. Ei uutta persoonaa, ei ulkopuolista valmista kielimallia. Päivän 05 lähdekoodi on mukana yhteensopivuutta varten. Uudet sanasto-, näkö- ja kuulomallit alustetaan satunnaisesti; ne ovat erillisiä kokeellisia neuroalueita, eivät vielä osa aktiivista L1:tä. Korpusvaihe kopioi aiemmin koulutetun päivä 05 -dekooderin ja harjoittaa kopiota. Alkuperäisiä checkpointteja, GPU-painoja, SQLite-muistia tai identiteettiä ei avata kirjoitettavaksi. Mitään ei asenneta tuotantoon eikä julkaista automaattisesti.

## Käynnistys (Bazzite / bc250-rusticl)

```bash
cd ~/Lataukset
unzip -n Ghost_Academy_06_Ylioppilas.zip
cd Ghost_Academy_06_Ylioppilas
PY="$HOME/GhostAI/venvs/fingpt/bin/python"
D5=../Ghost_Koulupaiva_05/school_day_05
"$PY" -B testaa.py
```

Tarvitaan PyTorch CPU, NumPy ja Pillow. Tarkista `"$PY" -c 'import torch,numpy,PIL; print(torch.__version__)'`. Älä käynnistä yhtä aikaa GPU:n live-ajoa ja useita raskaita koulutuksia ilman RAM-mittausta. Käytä 4 CPU-säiettä ja batch 4 vanhan mallin koulutuksessa. STOP-tiedosto `~/.config/ghost-ai/STOP` keskeyttää harjoittelun; älä poista sitä automaattisesti. Tuloshakemistojen täytyy olla uusia. Osittain valmistunut hakemisto säilyy, sitä ei ylikirjoiteta. Automaattista optimointitilan palautusta ei vielä ole.

## 1. Korjaava 05.1 (valinnainen, suositeltu ensin)

```bash
"$PY" -B repair05.py --resume "$D5/latest.pt" --banks "$D5" --out runs/repair01 --epochs 3 --threads 4 --batch 4
```

Toistaa vanhaa harjoitusaineistoa ja painottaa lauseita. Vain ymmärtämisen parametrit päivittyvät. Hyväksymisraja 29/32 lauseiden tulkinnassa, ei taantumista muiden validointiryhmien tulkinnassa tai tuotantotuloksissa lähtötasoon verrattuna. Mahdollinen candidate.pt EI ole hyväksytty tuotantopäivitys. Uusi erillinen loppukoe vaaditaan. Tätä vaihetta ei testattu käyttäjän oikeilla painoilla eikä kokonaisella harjoitusaineistolla.

## 2. Laaja sanasto ja yleissivistävä tekstikorpus

```bash
bash lataa_kotus.sh
"$PY" -B tee_oppiaineisto.py --out matematiikka.txt --examples 10000
"$PY" -B corpus06.py --resume "$D5/latest.pt" --kotus aineistot/nykysuomensanalista2024.txt --text oppikirja.txt matematiikka.txt --epochs 12 --examples 10000 --threads 4 --batch 4 --out runs/korpus01
```

Kotus sisältää yli 100 000 hakusanaa, ei merkitysmääritelmiä. Lataus on erillinen, vapaaehtoinen verkkotoimi. Latausta ei ole voitu testata tässä ympäristössä. Tarkistetaan TSV-muoto ja rivimäärä, virheessä pysähdytään. Sanaluokka ja taivutustiedot ovat alkuperäisessä aineistossa, mutta tämä versio käyttää vain hakusanoja; koodi 100 pyritään suodattamaan pois. Ei väitettä 100 000 opitusta sanasta: mitataan aineiston koko ja erillisen tekstirivijoukon tavukohtainen häviö. 12 × 10 000 harjoitusta on raskas CPU-ajo, todellinen aika ja RAM mitataan koneella. Pienempi kokeilu: --epochs 1 --examples 1000 ja uusi tuloshakemisto.

`oppikirja.txt` sisältää 75 itse laadittua lyhyttä tietotekstiä (FI/EN); `tee_oppiaineisto.py` tuottaa laskuesimerkkejä. Ei itsenäistä matematiikan päättelykoetta eikä lukion kattavaa oppimäärää. Voit lisätä lisenssiltään sallittuja UTF-8 tekstitiedostoja `--text`-argumenttiin (yksi lause/rivi, enintään 240 UTF-8 tavua). Älä käytä yksityisiä keskusteluja tai kokemustietokantaa yleiskoulutukseen. Lisäaineistot: https://opus.nlpl.eu/datasets/Tatoeba/v2 ja https://www.kielipankki.fi/corpora/opus/; tarkista aineistokohtaiset lisenssit. Englannin 25 000 sanan tavoite vaatii englanninkielistä lisäaineistoa. Korpusdekooderi harjoittelee seuraavaa tavua, ei identiteetin sanallistamista; ei yhteensopiva suoraan nykyisen runtime-rajapinnan kanssa. Ei automaattista yhdistämistä tai vanhan dekooderin korvaamista.

## 3. Käsitteellinen sanasto

```bash
"$PY" -B academy06.py lexical --epochs 40 --batch 16 --threads 4 --out runs/sanasto01
```

183 kaksikielistä sana-/käsiteparia, 13 luokkaa. Neuraalinen käsitetunnistus, luokittelu ja tavutasoinen sanan tuottaminen. Testaa uusia kehysilmauksia tunnettujen sanojen ympärillä; ei uusien sanojen merkitysten ymmärtämistä. Lisää omat FI/EN-parit erilliseen TSV-tiedostoon (`fi`, `en`, `category`), `--lexicon oma.tsv`. Uudet sanastokoot alustavat tämän kokeellisen haaran uudelleen, eivät muuta päivän 05 painoja. Tämä sanastovaihe on kaksikielinen, ei pakotettua 70/30-jakaumaa.

## 4. Näkö

```bash
"$PY" -B academy06.py vision --epochs 20 --examples 2000 --test 240 --batch 16 --threads 4 --out runs/nako01
```

40 000 generoituja 64×64 RGB harjoituskuvia, 6 väriä, 4 muotoa, satunnaisia paikkoja, kokoja ja taustoja. Eri satunnaissiemen testissä; testit ovat silti samasta synteettisestä jakaumasta. Ei todellista esineiden, kasvojen, liikkeen, kameran tai ympäristön ymmärtämistä. Seuraava vaihe on erillinen oikeiden kamerakuvien aineisto ja hylkäysmekanismi tuntemattomille kohteille. Ei kameran automaattista tallennusta.

## 5. Kuulo

Tee `recordings_example.tsv`-mallin mukainen oma `recordings.tsv`, tallenna jokaisesta sanasta useita suostumuksella äänitettyjä näytteitä usealta puhujalta. 16 kHz, mono, signed PCM16 WAV, 0.1–2 s. Erota testipuhujat koulutuspuhujista. Sama tiedosto tai sama äänisisältö ei saa olla molemmissa. Lisää myös erillinen taustaääni-/hiljaisuusluokka, jos haluat sen testattavaksi. Ei automaattista mikrofonin tallennusta.

```bash
"$PY" -B academy06.py audio --recordings recordings.tsv --epochs 30 --batch 16 --threads 4 --out runs/kuulo01
```

Tämä luokittelee yksittäisiä opetettuja sanoja, ei vapaata puhetta eikä lausetta. Testissä tulee olla oikeita puhujia; mukana ei ole puheaineistoa. Testaa myöhemmin todellinen puheentunnistus erillisellä sana- ja merkkivirhesuhteella (WER/CER).

## Seuraavat vaiheet (ei toteutettu tässä paketissa)

- Identiteetti- ja muistimerkitysten neuraalinen sanallistaminen; vain L1:n todennettujen tietojen pohjalta.
- Kattava lauseiden merkitysverkko ja taivutus; englannin laaja korpus, yleissivistävät oppiaineet ja erilliset päättelykokeet.
- Todelliset kuva- ja puheaineistot, havainnon epävarmuus, synkronoitu ääni ja kuva.
- L1:n yhteinen semanttinen rajapinta, vanhan kielitaidon regressiotesti, Android 1.2 -kytkentä. Ei julkaisua ennen hyväksyntää.

## Aineistolähteet

Nykysuomen sanalista 2024, Kotimaisten kielten keskus, CC BY 4.0, päivitetty 11.4.2025. https://kotus.fi/sanakirjat/kielitoimiston-sanakirja/nykysuomen-sana-aineistot/nykysuomen-sanalista/ ; https://kaino.kotus.fi/lataa/nykysuomensanalista2024.txt ; https://creativecommons.org/licenses/by/4.0/ . Paketti ei sisällä Kotuksen tiedostoa, vain lataus- ja hakusanojen poimintakoodin. Muunnos jättää muut kentät pois.

TEST_SMOKE.txt kertoo teknisistä minitesteistä satunnaispainoilla ja synteettisellä aineistolla. Ei BC-250-testiä, todellista puhetestiä, käyttäjän painoja eikä live-sovelluksen testausta. Korjaava 05.1 on lähdekoodin perusteella rakennettu ja syntaksitarkistettu, ei kokonaisuudessaan ajettu.
