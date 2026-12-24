# Suomenkielinen tutkimushakemisto
Arkisto kattaa kolme teknistä aineistokokonaisuutta. Tarkka tiedostokartta on [PUBLISHED_CONTENTS.csv](PUBLISHED_CONTENTS.csv), ja [BUNDLE_INDEX.csv](BUNDLE_INDEX.csv) kertoo ZIP-osien tarkistussummat. Jokainen julkaistu lähde- tai tutkimustiedosto löytyy näillä poluilla purkamisen jälkeen.

| Kokonaisuus | Julkaistut tutkimus-/versioryhmät | Hakemisto |
|---|---:|---|
| Historiallinen Ghost AI / Mega | 62 valikoitua teknistä projektihakemistoa | [Historiallinen indeksi](reports/ghost/README.md) |
| Micro Ghost varhaiset versiot | Atomic01–05 + BN09 R01–09 ja R11–16 (20 ryhmää; R10 ei löytynyt) | [Varhainen indeksi](reports/early-public/README_EARLY_FI_EN.md) |
| Micro Ghost moderni tutkimus | 23 tutkimushakemistoa | [Moderni indeksi](reports/micro/INDEX_FI_EN.md) |

105 on tutkimus-/versioryhmien määrä näissä kolmessa eri julkaisulohkossa, ei 105 riippumatonta tieteellistä koetta tai hyväksyttyä tuotantoversiota. Vanha julkinen repo sisältää lisäksi aiempia valikoituja lähteitä, joista osa kuuluu samoihin sarjoihin.

## Modernit kokeet ja tila
| Tutkimus | Tila |
|---|---|
| GNCA R1 | Diagnostinen jäljitystyökalu |
| GNCA R2 | Rekurrentin dynamiikan mekanistiset kokeet |
| GNCA R3 | Piilevät tilaerot, ei osoitettua sisältömuistia |
| GNCA R4.0/R4.1 | FP32/64 ja fasilitaatio, kokeellinen |
| GNCA R4.1a | Kyllästymisen kausaalinen diagnostiikka |
| Full Neural Source Code Audit R1 | Varmistetut virheet ja korjauskandidaatit |
| Neural Repair R1 | Varmistetut korjaukset kandidaattiin, ei kokonaisvaltaista tuotantoporttia |
| Neural Repair R2 | Plastisuuden vahvistus ja palaute, P4 ei läpäisty |
| Neural Repair R3 | Säätökartta, ei vakaata hyväksyttyä oppimisaluetta |
| Neural Repair R4 | Synapsikrediitin kausaalikokeet, ei tuotantoporttia |
| Neural Repair R5 | Tapahtumakohtainen neurokemiallinen krediitti, kokeellinen |
| Neural Repair R6 | Paikallinen säätely ja muisti, ei hyväksyttyä oppimiskorjausta |
| NCIS-R1 | Neurokemiallinen vuorovaikutus, vertailudiagnostiikka |
| EN-R1 | 20 endogeenistä mekanismia kokeellisessa verkossa |
| NCIS-R2 | Historiaan sidottuja fysiologisia vaikutuksia |
| NPM-R1 | Pitkät fysiologiset jäljet, ei osoitettua yleistä sisältömuistia |
| NSL-R1 | Natiivi symbolimerkitys ei osoitettu; proxymerkit |
| NST-R1 | Kausaalinen signaalijäljitys, ei tuotantokorjausta |
| NSR-R1 | Hylätty riippumaton erotteluportti |
| NSA-R1 | Hylätty riippumaton erotteluportti |
| NCA-R1 | Hylätty riippumaton erotteluportti |
| NSB-R1 | Hylätty riippumaton portti, osittainen puskurointihyöty |
| NSP–NSI-R1 | Ennalta lukittu pääportti epäonnistui; P10 ohitettu |

## Varmennuksen luonne
Alkuperäisiä raportteja ei tulkita uudeksi riippumattomaksi replikaatioksi. Täsmällinen uudelleenlaskenta on dokumentoitu varhaisen aineiston verify_early.py:ssä, historiallisen aineiston verify_mega_readout.py:ssä sekä modernin NSP_NSI_R1/verified_raw_subset -kansiossa. Muut luvut ovat alkuperäisten raporttien raportoituja mittauksia tai tulkintoja, eivät tässä arkistointivaiheessa uudelleen laskettua näyttöä, ellei yksittäisessä varmennusraportissa toisin ilmoiteta. Hypoteesit, simuloitu neurokemia, tilojen erot ja ulkoiset dekooderit eivät yksin osoita biologista tai semanttista oppimista.
