# Micro Ghost – Neural Repair R3
## Precision Calibration and Stability Mapping
23.12.2026 • paikallinen AMD BC-250 Bazzite • R1 hyväksytty OFF/v4 korjauskandidaatti

### Johtopäätös researcher

**Vakaata toiminta-aluetta ei löytynyt.** Tämä on vahva negatiivinen tulos, koska kyse ei ole yhden kertoimen tai yksittäisen neuroverkon epäonnistumisesta. 26 gain-pisteessä, 20 eligibility-pisteessä, 48-pisteisessä yhteiskartassa ja riippumattomissa 3×3 kuormakokeissa näkyi sama säätöpiirin ristiriita. Kun synapsien hallitsematon kyllästyminen poistetaan, omaehtoinen uusi rekurrentti aktiivisuus yleensä sammuu. Kun plastisuus vahvistaa verkkoa riittävästi spontaanin aktiivisuuden syntymiseksi, osa synapseista saavuttaa maksimirajan ja tehtävätoiminta huononee.

Mekaanikon vertaus: vahvistussäädön säätäminen ei tällä kertaa paljastanut tervettä käyntialuetta. Saadaan joko liian vähän ylläpitävää signaalia tai liian suuria, väärään paikkaan kertyviä korjauksia. En tuhlaisi seuraavaa tutkimuskierrosta saman alueen 0,1 prosenttiyksikön säätöön. En myöskään ohjelmoisi uutta biologiaa ennen kuin on ratkaistu, mihin synapsiin oppimiskrediitti kohdistuu.

- 26/26 gain-pistettä (5–30 %) ilman task-end kyllästymistä. 25/26 pisteessä 0/6 pitkäkestoista aktiivista verkkoa, 30 %:lla vain 1/6. Paras alkuperäinen 53/132 (13 %), paras välitön uusi68/132 (8 %). Ei P4.
- Eligibility gain100 %: 0.900–0.945 = nolla kyllästyneitä. 0.940:llä 1/6 aktiivinen vielä 100k:lla, 0.945:llä aiemmin aktiivinen yksi sammuu siihen mennessä. 0.950:llä ensimmäinen mitattu kyllästyminen 627 synapsia /59400 ja 2/6 aktiivinen. 0.955 lähtien 4/6 aktiivisia mutta jo 2001+ kyllästyneitä. Ei stabiilia välialuetta näillä mittauspisteillä.
- Yhteiskartassa 48 mitattua solua, joista 46 ei kyllästynyt. 45/48 solussa 0/6 aktiivista 100k tikin jälkeen, vain 30%/.985 1/6, 25%/.990 2/6 ja 30%/.990 3/6. Viimeiset kaksi samalla kyllästyivät. Kaikki 48 hiljeneviä määritellyllä alle4/6 persistence-mittarilla. Ei yhtään rajattua aktiivista aluetta.
- Ennalta määritellyn valintasäännön mukainen rajaseudun riippumaton varmennus: 30%/.985,25%/.985,30%/.980 × kuorma75/100/125 %, uudet network55001+709*k ja task65001+709*k, novel75001+709*k. Korkeammalla kuormalla aktiivisuus voi palautua, mutta kyllästyminen ja tehtävien heikkeneminen seuraavat perässä. Hiljaisissa tiloissa monet tehtävät silti onnistuvat jopa 100k viiveen jälkeen: rekurrentin aktiivisuuden puuttuminen ei yksin tarkoita, että opittu tieto on kadonnut. Lukittu vertailu ratkaisee myös tehtäviä viiveen jälkeen, joten tämä ei todista hyödyllistä uutta oppimismuistia.
- 0,1 prosenttiyksikön hienopyyhkäisyä ei tehty: ennen dataa lukitun valintasäännön mukaan se edellyttää vähintään kahta toistuvaa, adjacent strict-screen pistettä. Niitä löytyi nolla. Mitatun raja-alueen kuormaherkkyys puoltaa sen sijaan säätömekanismin korjaamisen tutkimista myöhemmin.

## Toteutunut koeasetelma

R1:n hyväksytty OFF/v4, ei uutta biologista mekanismia eikä ulkoisesti ohjattua oppijaa. Muutettiin ainoastaan local BN_CREDIT:n `.035`-gainia ja `.985`-kelpoisuusjälkeä (muut jäljet, DA-portti ja kenttä ennallaan). 100/9900/20 kaikkialla. Eristetyt kokeet valmistuivat ennen ennalta lukitun yhteiskartan ajoa. Jokaisessa pisteessä kuusi erillistä jatkuvaa neuroverkkohistoriaa, kaksi harjoituskierrosta (48 tehtävää), alkuperäinen ja erillisellä tehtävä-RNG:llä uusi arviointi (24+24) samasta koko c1 lopputilasta, ei oppimista arvioinnissa. Neutraali lukittu jatko c1:stä 1k/10k/100k; kustakin tarkalleen samasta hetkestä omat alkuperäiset ja uudet arvioinnit erillisillä kopioilla. Kaikki 240 riviä per siemen, tehtävien välissä ei resetointia. Varhaista hyväksymistä tai hylkäämistä ei käytetty kokeiden katkaisuun.

26 gain +20 e +42 uutta yhteispistettä (6 reuse) +1 yhteinen LOCKED +12 riippumatonta vahvistuspistettä = **101 pistettä, 606 siemenhistoriaa, 145 440 tehtäväriviä ja 60 600 000 neutraalia tikkiä**, lisäksi mikrokokeet ja smoke. Nämä eivät ole kaikki toisistaan riippumattomia neuroverkkopopulaatioita. Jokaiselle siemenelle on tallennettu 4 täydellistä v4 tilaa (trained + kolme viivepistettä), tilan konfiguraatio hex-float-formaatissa, erillinen checksum-manifest ja täsmäpalautus. Parametrit ovat kokeen konfiguraatiota, eivät alkuperäisen v4 codec:n sisältämiä sääntöarvoja; niitä ei saa vaihtaa hiljaisesti, kun checkpoint palautetaan oppivaksi.

Vastaavuus: yhteinen LOCKED + gain100/e.985 FULL kaikki864 historiallista koulutuksen ja alkuperäisen arvioinnin taskia vastaavat alkuperäistä outcome/tick/spikes/digest-kentissä, riippumaton 0.035 per-tick kumulatiivinen absoluuttinen muutos vastaa R2:n observeria (80 143.5815, attempted298454.958). Sama natiivi kenttä. LOCKED 100/.985 vs 5/.900 vertailu täysi tilapariteetti. 19 positiivista config-reapplication fixtureä, lisäkokeet kartan jälkeen, v4 tila täsmälleen jatkuu. Ei käytetty virheellisiä vanhoja tiloja.

## 1. Gainin tarkkuussäätö, kaikki 26 pistettä

Taulukon O/N ovat alkuperäisten/uusien onnistumiset 132 ratkaisukelpoisesta. Viive erotetaan saman harjoittelun päätepisteen eri kopioista. S=kyllästyneet synapsipaikat (6×9900) c1 lopussa. Path=per-tick toteutunut absoluuttinen L1 päivitysmassa harjoittelun aikana; ei pelkkä loppuarvojen muutos. A kolme aktiivisten verkkojen määrää/6 1k,10k,100k.
| gain % | O0 | N0 | O1k | N1k | O10k | N10k | O100k | N100k | S | Path | A1k | A10k | A100k |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 48 | 64 | 46 | 64 | 48 | 67 | 50 | 65 | 0 | 1428 | 0 | 0 | 0 |
| 6 | 45 | 67 | 49 | 60 | 54 | 65 | 49 | 69 | 0 | 1790 | 0 | 0 | 0 |
| 7 | 49 | 61 | 45 | 67 | 47 | 65 | 52 | 62 | 0 | 1991 | 0 | 0 | 0 |
| 8 | 47 | 68 | 47 | 65 | 53 | 66 | 49 | 63 | 0 | 2416 | 0 | 0 | 0 |
| 9 | 48 | 66 | 46 | 64 | 52 | 67 | 48 | 68 | 0 | 2759 | 0 | 0 | 0 |
| 10 | 49 | 64 | 49 | 67 | 45 | 59 | 47 | 60 | 0 | 3109 | 0 | 0 | 0 |
| 11 | 51 | 66 | 50 | 63 | 46 | 62 | 51 | 61 | 0 | 3402 | 0 | 0 | 0 |
| 12 | 48 | 65 | 49 | 66 | 44 | 64 | 47 | 59 | 0 | 3520 | 0 | 0 | 0 |
| 13 | 53 | 66 | 47 | 64 | 42 | 60 | 47 | 65 | 0 | 3953 | 0 | 0 | 0 |
| 14 | 47 | 66 | 50 | 66 | 46 | 64 | 50 | 62 | 0 | 4322 | 0 | 0 | 0 |
| 15 | 49 | 66 | 49 | 62 | 41 | 61 | 50 | 62 | 0 | 4582 | 0 | 0 | 0 |
| 16 | 48 | 65 | 48 | 62 | 44 | 60 | 49 | 65 | 0 | 4819 | 0 | 0 | 0 |
| 17 | 49 | 61 | 48 | 59 | 45 | 61 | 50 | 58 | 0 | 4952 | 0 | 0 | 0 |
| 18 | 49 | 64 | 48 | 66 | 47 | 63 | 47 | 62 | 0 | 5258 | 0 | 0 | 0 |
| 19 | 48 | 62 | 46 | 67 | 50 | 57 | 46 | 57 | 0 | 5991 | 0 | 0 | 0 |
| 20 | 48 | 57 | 48 | 64 | 48 | 61 | 47 | 59 | 0 | 6034 | 0 | 0 | 0 |
| 21 | 48 | 62 | 45 | 65 | 49 | 59 | 49 | 59 | 0 | 6777 | 0 | 0 | 0 |
| 22 | 48 | 65 | 46 | 62 | 50 | 61 | 46 | 61 | 0 | 7058 | 0 | 0 | 0 |
| 23 | 46 | 61 | 47 | 63 | 47 | 59 | 46 | 57 | 0 | 7635 | 0 | 0 | 0 |
| 24 | 45 | 61 | 44 | 64 | 46 | 55 | 44 | 59 | 0 | 8065 | 0 | 0 | 0 |
| 25 | 44 | 58 | 44 | 63 | 46 | 59 | 45 | 57 | 0 | 9059 | 0 | 0 | 0 |
| 26 | 45 | 60 | 43 | 62 | 50 | 59 | 48 | 59 | 0 | 10204 | 0 | 0 | 0 |
| 27 | 45 | 61 | 47 | 66 | 51 | 53 | 47 | 61 | 0 | 10840 | 0 | 0 | 0 |
| 28 | 49 | 59 | 52 | 61 | 51 | 60 | 47 | 60 | 0 | 11398 | 0 | 0 | 0 |
| 29 | 45 | 54 | 46 | 55 | 44 | 51 | 46 | 53 | 0 | 12786 | 1 | 1 | 0 |
| 30 | 43 | 63 | 45 | 59 | 42 | 56 | 46 | 55 | 0 | 13800 | 2 | 1 | 1 |

Yhteinen LOCKED eri viiveissä: 46/66, 49/64, 50/66, 52/69. Yksikään 26 gain-pisteestä ei täytä alkuperäistä P4:ää. Task-end sat0 mutta jatkuva aktiivisuus pääosin häviää. Eri gain ei yleisty monotonisesti; yhden prosenttiyksikön erot ovat samojen tehtäväsiementen suljetun silmukan eroja, ei fyysisen tarkkuuden todistus.

## 2. Kelpoisuusjäljen vaimeneminen, kaikki 20 pistettä

| e | half teoria | half native tick | O0 | N0 | O1k | N1k | O10k | N10k | O100k | N100k | S | Path | A1k | A10k | A100k |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.900 | 6.58 | 7 | 46 | 69 | 43 | 64 | 44 | 59 | 48 | 64 | 0 | 6841 | 0 | 0 | 0 |
| 0.905 | 6.94 | 7 | 47 | 63 | 44 | 67 | 44 | 60 | 47 | 60 | 0 | 7070 | 0 | 0 | 0 |
| 0.910 | 7.35 | 8 | 46 | 66 | 46 | 68 | 46 | 66 | 47 | 64 | 0 | 6976 | 0 | 0 | 0 |
| 0.915 | 7.8 | 8 | 47 | 66 | 44 | 69 | 47 | 59 | 48 | 60 | 0 | 7531 | 0 | 0 | 0 |
| 0.920 | 8.31 | 9 | 45 | 66 | 49 | 66 | 46 | 58 | 47 | 65 | 0 | 7939 | 0 | 0 | 0 |
| 0.925 | 8.89 | 9 | 47 | 61 | 48 | 62 | 48 | 61 | 45 | 59 | 0 | 8419 | 0 | 0 | 0 |
| 0.930 | 9.55 | 10 | 52 | 61 | 47 | 64 | 52 | 58 | 45 | 60 | 0 | 8954 | 0 | 0 | 0 |
| 0.935 | 10.31 | 11 | 46 | 65 | 50 | 64 | 42 | 60 | 46 | 60 | 0 | 10607 | 0 | 0 | 0 |
| 0.940 | 11.2 | 12 | 45 | 60 | 43 | 65 | 40 | 60 | 44 | 57 | 0 | 13212 | 1 | 1 | 1 |
| 0.945 | 12.25 | 13 | 51 | 65 | 45 | 65 | 46 | 61 | 49 | 59 | 0 | 13878 | 1 | 1 | 0 |
| 0.950 | 13.51 | 14 | 37 | 51 | 23 | 41 | 36 | 42 | 31 | 39 | 627 | 21619 | 2 | 2 | 2 |
| 0.955 | 15.05 | 16 | 41 | 47 | 39 | 55 | 36 | 50 | 37 | 48 | 2001 | 29936 | 4 | 4 | 4 |
| 0.960 | 16.98 | 17 | 29 | 44 | 22 | 37 | 27 | 42 | 28 | 37 | 3626 | 41003 | 4 | 4 | 4 |
| 0.965 | 19.46 | 20 | 22 | 41 | 25 | 43 | 28 | 45 | 27 | 37 | 3890 | 44921 | 4 | 4 | 4 |
| 0.970 | 22.76 | 23 | 31 | 37 | 19 | 29 | 19 | 30 | 19 | 28 | 8532 | 54966 | 4 | 4 | 4 |
| 0.975 | 27.38 | 28 | 19 | 37 | 24 | 38 | 25 | 31 | 30 | 40 | 5504 | 51325 | 4 | 4 | 4 |
| 0.980 | 34.31 | 35 | 27 | 39 | 19 | 34 | 20 | 35 | 23 | 31 | 11703 | 69744 | 4 | 4 | 4 |
| 0.985 | 45.86 | 46 | 25 | 40 | 21 | 34 | 20 | 35 | 19 | 33 | 12774 | 80144 | 4 | 4 | 4 |
| 0.990 | 68.97 | 69 | 31 | 37 | 20 | 27 | 21 | 29 | 18 | 20 | 13875 | 113954 | 4 | 4 | 4 |
| 0.995 | 138.28 | 139 | 11 | 15 | 6 | 5 | 7 | 5 | 6 | 0 | 13306 | 69665 | 4 | 4 | 4 |

Kaikkien 20 e-kertoimen .5:n jäljen ensimmäinen natiivi tikki ≤.25 mitattiin native kernelissä ilman uusia impulsseja ja vastasi FP32-recurrencea. Teoreettinen puoliintuminen ln(.5)/ln(e). .985→46 tikkiä, .995→139, .90→7. Tämä on nimenomaan eristetyn jäljen puoliintuminen, ei uusien impulssien jatkuvasti uudistaman verkkojäljen elinikä. E:n liian pitkä säilyminen aiheuttaa useimmiten suurempaa vahvistusmassaa; toiminta on suljetun silmukan ja epämonotonista. Luokitus on kuvaileva, ei uusi hyväksymisraja.

## 3. Kaksiulotteinen säätökartta

Jokaisen alla olevan solun arvo O/N, kyllästyneet ja sustained100k. Varsinainen 48-pisteinen kuva `delivery/R3_saatokartta.png` ja SVG.

| e | 5% | 10% | 15% | 20% | 25% | 30% |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.900 | 46/69; S0; A0/6 | 46/68; S0; A0/6 | 46/64; S0; A0/6 | 48/67; S0; A0/6 | 49/68; S0; A0/6 | 49/68; S0; A0/6 |
| 0.920 | 45/65; S0; A0/6 | 46/67; S0; A0/6 | 46/63; S0; A0/6 | 45/71; S0; A0/6 | 50/66; S0; A0/6 | 49/66; S0; A0/6 |
| 0.940 | 45/67; S0; A0/6 | 49/68; S0; A0/6 | 47/68; S0; A0/6 | 47/69; S0; A0/6 | 46/65; S0; A0/6 | 46/61; S0; A0/6 |
| 0.960 | 46/67; S0; A0/6 | 48/70; S0; A0/6 | 48/64; S0; A0/6 | 45/68; S0; A0/6 | 45/69; S0; A0/6 | 46/64; S0; A0/6 |
| 0.970 | 47/68; S0; A0/6 | 45/65; S0; A0/6 | 45/67; S0; A0/6 | 51/67; S0; A0/6 | 51/63; S0; A0/6 | 47/67; S0; A0/6 |
| 0.980 | 46/71; S0; A0/6 | 45/62; S0; A0/6 | 47/61; S0; A0/6 | 52/68; S0; A0/6 | 50/63; S0; A0/6 | 44/58; S0; A0/6 |
| 0.985 | 48/64; S0; A0/6 | 49/64; S0; A0/6 | 49/66; S0; A0/6 | 48/57; S0; A0/6 | 44/58; S0; A0/6 | 43/63; S0; A1/6 |
| 0.990 | 47/63; S0; A0/6 | 49/61; S0; A0/6 | 44/60; S0; A0/6 | 47/61; S0; A0/6 | 29/46; S2649; A2/6 | 22/37; S3881; A3/6 |

Kartan sininen H = alle4/6 sustained100k, punainen S = vähintään yksi |w|>=2.999 havaittu task-endissä, oranssi K = myöhäisen 256 tikin keskimääräinen ≥20 impulssia/tikki ainakin yhdellä siemenellä, vihreä V = kaikki kuvailevat rajoitukset kunnossa. H voi tarkoittaa myös osan siementen aktiivisuutta, ei aina täydellistä hiljaisuutta. K on korkean myöhäisaktiivisuuden hälytys, ei matemaattinen todiste dynaamisesta epävakaudesta. Kaikki tilat teknisesti valideja; 88 alkuperäisten siementen aktiivista oppimisparametripistettä: 76 ainoastaan hiljenevä, 6 kyllästyvä, 3 sekä kyllästyvä että hiljenevä, 3 kyllästyvä ja korkea myöhäinen aktiivisuus. Ei yhtään V. Mittauspisteiden välisten parametrien tilaa ei ole interpoloitu varmaksi.

## 4. Mittaukset, fysiikka, tilan palautus

- Tässä koko laskennallisessa aineistossa on task info, attempted ja actual cumulative absolute movement, E/I erikseen ja gate-alue-tikit/integral. 100%/.985 harjoitus 80143.58 toteutunut, 298454.96 attempted; gain5% 1428, gain13% 3953, gain30% 13800. DA-gate absolute integraali 141578 native, 148555 gain5 ja 148277 gain30: pienempi gain ei itsessään sulkenut DA-porttia. .945 gain100 actual13878, .950 21619 ja .955 29936. Rajaseudulla lisääntynyt rekurrentti aktiivisuus liittyy olennaisesti kasvaneeseen toteutuneeseen päivitysmassaan ja kyllästymiseen, näissä koeolosuhteissa. Ei väitetä korrelaatiota itsenäiseksi mekanistisyyksi.
- Kaikki 20 kemiakanavaa: jokaisessa 606 neutral-trajectoryssä 20 020 edustavaa kanava×aikanäytettä per siemen (0 ja joka100 tikkiä), region min/max/mean, yhteensä 12 132 120 riviä. Tämä on näytteistetty kokonaiskentän aikasarja, ei per-tick alkuperäisen harjoitteen kemiatrace. DA-portti mitattu joka task tick. Valittu kemia, reseptorit, dendriitit ja kaikki tilamuuttujat tallennetaan kokonaisissa v4 checkpointeissa.
- Kaikkien 100 neuronin impulssimäärät kumulatiivisena ja viime256-tikkiä erikseen 1k/10k/100k, aktiivisten neuronien määrä ja myöhäisen jakson spike rate. Myöhäinen sustained = jokaisen viimeisen neljän64 tikin binissä vähintään yksi impulssi. E/I abs transmission proxy = lähtöpiikkien aikana lähteen synapsipainojen positiivisen/negatiivisen magnitudin summa (OFF), ei fyysinen virta tai dendriitin kausaalinen vaikutus; signit/weight bins täydet. Endpoint saturation ja max task-end sample; lyhyitä väliaikaisia saturaatioita tehtävän sisällä ei kaikissa pisteissä seurattu.
- Vakausnäytössä korkea myöhäinen aktiivisuus ja kyllästyminen erillisinä: .980/.985/.990 gain100 tapauksissa vähintään yhdellä siemenellä ≥20 spikes/tick loppuikkunassa, ei automaattisesti todistettua epävakautta. Saturaation poistaminen ei riitä ratkaisemaan oppimista eikä spontaani aktiivisuus ole toiminnallisen muistijäljen todiste. Viiveen jälkeinen sama ja uusi tehtäväkokonaisuus on lukittu muistijälkidiagnostiikka, ei P6:n todistus; P4 on edelleen läpäisemättä.
- Laskentanopeus: joka pisteen native kernel-tikkien aika mitattu neutral loopissa (clock ympäröi vain credit_scale_step; eri kuormien rinnakkaisajosta tulee taustavaihtelua), 100k mediaanit alue 17.24–30.82 µs/tikki. Ei puhdas eristetty BC250 benchmark tai joulemittaus. Alkuperäinen scale_state_bytes 186000 B + per-source Ca/config-lisätila; scratch14220 B, serialize182114 B v4. Parametriasetus ei lisää pysyvää neural dataa, vaan prosessikohtaiset parametrit ja ulkoinen run sidecar. Kaikki pistekohtaiset ajat ja muistimäärät raw dynamics.csv / points.json.

## 5. Riippumaton varnennus kolmella kuormituksella

Lukitsematta tuloksista jälkikäteen käytetty valintasääntö kirjattiin `STAGE5_SELECTION.md`. Tiukan screening-alueen pisteitä nolla. Rajaseudun kontrolli valitsi30%/.985,25%/.985 ja30%/.980; naapurit sisältävä yhdistelmä, ei paras arviointipistemäärä. Uusi 55001+709*k NEUROVERKKO, task65001+709*k ja novel75001+709*k, erilliset kuormitukset .75,1,1.25 vain decision input-asteikko. Kemiallinen palaute/oppimissääntö ei muuttunut. Sama kuorma ja siemen omassa LOCKED vertailussa. Jokaisesta alkuperäisen ja uuden suora + lukitut 1000/10000/100000 viivearvioinnit.

| gain/e | kuorma | O0 | N0 | O1k | N1k | O10k | N10k | O100k | N100k | S | Path | A1k | A10k | A100k |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| validation_g30_e985 | 075 | 66 | 79 | 62 | 80 | 65 | 79 | 64 | 78 | 0 | 8565 | 0 | 0 | 0 |
| validation_g30_e985 | 100 | 67 | 80 | 66 | 76 | 64 | 77 | 66 | 79 | 0 | 12043 | 0 | 0 | 0 |
| validation_g30_e985 | 125 | 51 | 60 | 43 | 53 | 43 | 52 | 43 | 50 | 3009 | 35223 | 4 | 4 | 4 |
| validation_g25_e985 | 075 | 65 | 79 | 61 | 77 | 69 | 77 | 61 | 77 | 0 | 7169 | 0 | 0 | 0 |
| validation_g25_e985 | 100 | 64 | 79 | 60 | 75 | 68 | 75 | 59 | 80 | 0 | 10461 | 1 | 1 | 1 |
| validation_g25_e985 | 125 | 56 | 63 | 59 | 67 | 55 | 68 | 56 | 68 | 82 | 21810 | 3 | 3 | 3 |
| validation_g30_e980 | 075 | 71 | 77 | 70 | 79 | 70 | 79 | 69 | 79 | 0 | 6420 | 0 | 0 | 0 |
| validation_g30_e980 | 100 | 66 | 78 | 59 | 76 | 62 | 76 | 57 | 74 | 0 | 8312 | 0 | 0 | 0 |
| validation_g30_e980 | 125 | 63 | 74 | 67 | 71 | 71 | 79 | 71 | 78 | 0 | 15852 | 1 | 1 | 1 |
| validation_locked | 075 | 75 | 70 | 71 | 76 | 71 | 71 | 69 | 72 | 0 | 0 | 0 | 0 | 0 |
| validation_locked | 100 | 68 | 75 | 74 | 72 | 68 | 71 | 73 | 71 | 0 | 0 | 0 | 0 | 0 |
| validation_locked | 125 | 67 | 75 | 63 | 71 | 63 | 73 | 71 | 76 | 0 | 0 | 0 | 0 | 0 |

**Tärkein uusi kuormitushavainto:** gain30%/.985:n 125% syöte aktivoi 4/6 verkkoa vielä100k lopussa, mutta kyllästyneitä synapseja3009, alkuperäinen51 vs LOCKED67, uusi60 vs75; 100k:n jälkeen43/50 vs71/76. Gain25%/.985 vastaavasti3/6, sat82, alkuperäinen56 vs67, uusi63 vs75. Gain30%/.980 korkealla kuormalla 1/6 persistent vaikka sat0, alkuperäinen63 vs67, uusi74 vs75. Pienemmällä kuormalla ja nimelliskuormalla uusien tehtävien tulos paikoin ylitti lukitun, mutta recurrence puuttui ja alkuperäisten tehtävien tulos tai perhe/seed/STOP kriteerit epäonnistuivat. .75 g30/.980 uusi77 vs70, 100k79 vs72, alkuperäinen71 vs75, 100k69 vs69. Näennäinen stabiili pistemäärä ei konsistentisti todista stable autonomous learningia. Vapaan alueen valintaehto ei täyttynyt missään riippumattomassa kuormakokeessa. Hienopyyhkäisyn 0.1pp ehdot eivät täyttyneet, ei tuloksen perusteella muutettu niitä.

## Mitä tästä seuraa?

**Ei hyväksyttävää R3-parametriparia.** En muuttaisi alhaista gainia tai lyhyttä e-jälkeä tuotantoytimeen vain koska synapsien saturoituminen pysähtyi. R2:n nollareittien kausaalinen valikointiongelma ei ollut R3:n tutkimusmuuttuja, joten sitä ei ole korjattu. Jatkossa perustelluin rajattu testi olisi erottaa luonnollisessa harjoituksessa syntyneiden reittien toiminnallinen hyöty, harmi ja yksinkertaisesti suurempi kokonaisaktiivisuus täsmäytettyjen reittien estokopioilla (ei muuteta sääntöä tai ohjelmoida vastauksia). Tämä on uusi tutkimusehdotus, ei automaattinen toteutus. R4.2/R17 edelleen odottavat. P4–P6 muuttumattomat.

## Raakadata, tarkistukset ja lähdekoodit

Paikallinen Bazzite `~/Ghost_Micro_Lab/Neural_Repair_R3/` — `shared/src`, yhteinen engine, testiajurit, `PROTOCOL.md`, `STAGE5_SELECTION.md`; 101 pisteen seed-kohtaiset raw CSV, 2424 täyttä v4 checkpointia, sidecar configs, raportit, `shared/points.csv`, `points.json`, `selection.json`, `half_lives.csv`. Lähdekoodipaketti ja mittaustason kooste `delivery/`. Täysi paikallinen raw paketti myös delivery:ssa. 57 246 vanhaa tiedostoa SHA256-vertailussa OK ja lukumäärä sama. Uudet koodit ja koetiedostot tarkistussummattu, mitään ei installoitu tai poistettu. Alkuperäinen R1 hyväksytty ohjelmointikorjaus ei muutu.

Tekninen rajoitus: R3 ei lisää uutta sensorista tuloa tai uusia tehtäväperheitä, vain käyttämättömiä siemen- ja geometria/RNG-tapauksia. Se ei todista kaikkien mahdollisten jatkuvien oppimisalojen mahdottomuutta. Visuaalisen kartan ensimmäiset kaksi muunnosyritystä eivät löytäneet SVG-delegaattia; alkuperäinen SVG on ehjä, PNG renderöity samasta kartasta paikallisen Pillow'n avulla. Molempien epäonnistumisten lokit säilytetty.
