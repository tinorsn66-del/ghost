# NST-R1 – riippumaton sähköisen aistisignaalin siirtokoe

42 täydellistä lähtötilakontekstia: NCIS-R2 stage1 kuusi native-aktiivista ja kuusi locked-historiallisesti hiljaista × learning0/1, sekä NPM seed0 4 ja 5 tikin rytmittäiset tilat kaikista neljästä/viidestä vaiheesta × learning0/1. Kummassakin 2 aistikuvan varianttia (train,hold1), 4 symbolia. 36 input-tikkiä 2/.2, sitten12 neutraalia. 336 alkuperäistä (untouched EN) ajoa, 336 sham-itsereplayta, 1008 vastavuoroista siirtohaaraa, yhteensä80 640 todellista maski+fysiologiatikkiä. 1722 täyttä core+EN tilaparia dekoodattu; kopioiden yksi riippumaton seuraava askel täsmäsi. Kaikki 336 sham-ajoa bitintarkasti identtiset natiivin fysiologian ja koko EN-tilan kanssa (myös jokainen Snap byte).

Diagnostinen interventio vain sensory0–35 lähtevän signaalin 36–99 kohteisiin: toisen symbolin alkuperäisen edellisen tikin source-fired bitit, ei suoraa pakotusta muille neuronitiloille. Oma aistisyöte/intrasensory, todellinen vapautus, kemiallinen fysiologia ja oppimissääntö säilyvät. Toinen symboli on riippumattoman todellisen ajon donori, ei oikea vastaus. Syyn tunnistus: jos vastaanottajan downstream V lähestyy donorin V:tä, sähköinen aistilähtö on kausaalinen subthreshold-kanava. Se ei ole pysyvä korjaus eikä natiivia symbolin lukemista.

## Tulos (per ON tai OFF)
| Tila | Kuvaparit | Aisti spike-ero | Väli spike-ero | Päätös spike-ero | Päätös V-ero |
|---|---:|---:|---:|---:|---:|
| hiljainen historiallinen |72|72|58|0|72|
| aktiivinen historiallinen|72|30|12|0|30|
| period4 kaikista vaiheista|48|0|0|0|0|
| period5 kaikista vaiheista|60|40|0|0|40|

Ero mikä tahansa 48 tikin aikajanalla; V/dend/drive erot L1>1e-6. Hiljaisissa päätösalueen kaikissa 72 kuvaparissa tuli V ja dendriittiero ilman spike-eroa, aktiivisissa 30/72. Period4 sensory dendriitit 48/48 eroavat mutta V/impulssit identtiset, alueen ulkopuolelle ei eroa. Period5 sensory 40/60 eroa laukaisussa, downstream 40/60 eroa drive/dend/V:ssä, mutta ei yhtään downstream maskieroa. 

**Vastavuoroinen kausaalinen tarkistus:** period5 120 hybridiä per learning-tila; 80 joissa lähtöparin päätösjännite erosi. Kaikki 80/80 sekä ON että OFF siirsivät koko 48-tikkisen päätösjänniteaikajanan donorille täsmälleen (L1≤1e-6), mutta yksikään ei muuttanut päätöspiikkisarjaa. Period4 ei sähköistä aistimaskieroa tai siirrettävää downstream eroa. Aktiivinen historiallinen per mode 60/144 hybridissä päätös V muuttui; OFF60/60 donor-trajectory täsmäsi, ON31/60 (muut fysiologiset/oppimisreitit voivat eriytyä). Hiljaisessa144/144 muuttui,94/144 donorin V täsmäsi. Sähköinen signaali siis todella kuljettaa symbolieroa muun verkon analogisiin tiloihin. Yhteinen sähköinen maski ei ole todistus identtisestä sisäisestä tilasta.

## Mihin kuvan erot jäävät period4?
Lukitun natiivin 21 kontekstin (12 historiallista ja yhdeksän periodivaihetta) kaikkien 4 symbolin ×2 variantin ×48 tikin 100×8 sähköinen drive rekonstruoitu alkuperäisestä W-taulukosta source-major järjestyksessä **bitintarkasti**. 16 800 solukoosteessa eksitatorinen ja inhibitorinen allekirjoitettu massa.
Seed0 period4 56 jatkuvasti piikkaavaa solua vastaanotti vain positiivista E:tä, 44 täysin hiljaista vain negatiivista I:tä tarkastetussa luonnollisessa ajossa (myös primary stage1 native s0). Kolmella kuudesta aktiivisesta alkuhistoriallisesta siemenestä sama täysi erottuminen: s0=56/44, s2=47/53, s3=58/42; jäljellä s1/s4/s5 on molempia merkkejä saavia soluja. Tämä on toimitetun signaalin, ei anatomisesti puuttuvien synapsien, mittaus. 
- Period4 sensory aktiiviset solut [0,2,4,6,8,9,11,13,14,15,17,18,20,22,24,26,27,28,29,31,33,34,35]: mean E33.13, I0 per tikki (kaikki haarat yhteensä); keskimäärin36/48 refractory, 12 spike reset, candidate noin−37.83..−36.09 keskimääräiset min/max. 
- Hiljaiset sensory [1,3,5,7,10,12,16,19,21,23,25,30,32]: E0, I8.25, avg current−9.791; kaikki48 tikkiä alemmalla −90 rajalla, candidate keskimäärin−102.105..−98.599. Malliyksiköitä, ei biologisia annoksia.
- Kuvapari×solu×tikki (t1..47, dend L1>1e-6), kahdessa kuvavariantissa kullakin learning-tilalla 28 348 tapausta: 12 408 molemmat alarajaleike−90; 11 912 molemmat refractory−67; 4 028 molemmat laukeavat ja reset−67. Ei muita kategorioita. Fysiologinen eriytyminen ei siis näy edes potentiaalin lopputilassa: näissä tapauksissa ohjelman natiiviraja tai reset peittää sen.
- Period5 päätösalue 57 600 dendriittiero-tapausta per learning-tila: 35 168 refractory, 11 088 reset, 11 344 erilaista V:tä mutta ei kumpikaan laukea. Näiden efektien tarkka kynnysmarginaali erikseen GNCA trace-haarassa. 
- Tämä analyysi paikantaa mekanismin mutta ei oikeuta ref/rajojen muuttamista. Erilliset reitti-/kemia-/refraktaarikontrollit testattiin toisissa haaroissa.

Raw ABI 10400 B/Snap: fired100 u8, previous100 u8, drive800/dend800/v100/threshold100/current100/fields600 fp32 little-endian, refractory100 u16. 2 varianttia × (4 natiivia+16 replayta a,b source-järjestyksessä) ×48 tikkiä. comparisons.csv, native-pair-stage.csv, hybrid-stage.csv, stage-summary.csv, charge.csv, reset-reasons.csv. Jokainen arm state core+sidecar ja alkuankkuri. Ainoat kernelkopion muutokset ovat valinnaisen cross-boundary source-maskin tarkasti rajattu väylä; native etenee alkuperäisellä EN-kernelillä. Kaikki muutokset erillisessä kansiossa.
