# Ghost BN09-R03 – Atomic BioCell / muistintarkkuuden tutkimus

21.12.2026

R03 on oma kokeellinen haara, joka pienentää R02:n neuronin tilamuistia.
Sama neuronin laskentajärjestys, 8 dendriittiä, 6 porttitilaa, 20 kemiallista
kanavaa, 20 reseptoria, 20 mahdollista tuotantovarantoa, homeostaasi,
synaptinen plastisuus ja alueiden diffuusio. Alkuperäinen R02 on mukana
muuttamattomana referenssinä. Ei käytä tai muokkaa varsinaista Ghostia,
Ghost network checkpointteja tai muita projektitiedostoja.

## Käynnistys Bazzitella

Pura paketti kansioon ~/Ghost_Micro_Lab/BioNeuron ja käytä ghost-micro-dev-konttia.

```bash
cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R03
bash run.sh
```

Skripti kääntää Zig CC:llä (GCC varalla), ei vaadi sudoa, verkkoa tai uusia
paketteja. Kääntäjän pitää tukea C99:ää, GCC/Clangin ctz-builtinia ja
`_Float16`-tietotyyppiä. Tekijän ympäristössä käytettiin GCC 14.2.0:aa;
Zig 0.16.0 -käännös ja nopeus BC-250:llä ovat vielä vahvistamatta.

Ohjelma kääntää neljä versiota, testaa kunkin, vertaa niitä pidemmässä
toimintakokeessa, sitten tekee 3 x 1 000 000 päivityksen nopeustestit
jokaiselle versiolle. Tuloksissa voi olla tarkoituksellisesti REJECT.
Se on kokeellinen hylkäystulos, ei asennusvirhe. Referenssin virhe
keskeyttää kokeen. Oletusarvoisesti käytetään CPU 2:ta, jos saatavilla.
Kaikki lokit tallentuvat uuteen aikaleimattuun hakemistoon.

Lyhyempi savutesti:
```bash
BN_SHORT=1 BN_TICKS=100000 bash run.sh
```

## Tallennusmuodot

| Versio | Nopeat tilat | Reseptorit ja varannot | Neuroni | Koko verkko |
|---|---|---|---:|---:|
| FP64 R02 | double | double | 488 B | 7616 B |
| FP32 | float | float | 248 B | 5216 B |
| FP32+FP16 | float | _Float16 | 168 B | 4416 B |
| FP32+Q16 | float | uint16_t (kiintopiste) | 168 B | 4416 B |

Mitattu sizeof 64-bittisessä ympäristössä, kohdistustäyte mukana. Ei sisällä
kutsupinoa, ohjelmakoodia, lokitusta tai vertailuohjelman snapshot-puskureita.
Yhden neuronin 488 -> 168 B säästö on noin 65,6%; koko 10 neuronin verkon
7616 -> 4416 B säästö noin 42,0%. Synapsit, oppimisjäljet, alueellinen kenttä
ja esisynaptiset jäljet pidetään vielä FP64:ssä, jotta tässä kokeessa voidaan
eristää neuronitallennuksen vaikutus.

Kaikissa uusissa versioissa laskentayhtälöt evaluoidaan FP64-tarkkuudella
ja tallennus kapeampaan tyyppiin pyöristää tilan jokaisella kirjoituksella.
Tämä on tarkoituksellinen **tallennustarkkuuden** koe, ei vielä natiivi
FP32-/INT16-laskentamoottori. Muunnokset voivat hidastaa laskentaa.
R02:n referenssi ei muutu.

Q16 käyttää neuronin kahdelle kemialliselle tilatyypille tarkasti rajattua
arvoaluetta:
- reseptori: x = 0.5 + code / 65535, code 0..65535
- varanto: x = code / 65535, code 0..65535
- kirjoitus: lähimmän koodin pyöristys ja rajaus.
- askel noin 0.000015259 (verrattuna FP16:n tyypilliseen 0.0009766 askeleeseen
  yhden yläpuolella; FP16 on suhteellinen ja sen askel vaihtelee).

Suora Q16 voi myös jäädyttää riittävän pieniä muutoksia: testin
altistamattoman Q16-kontrollisolun dopamiinireseptori ei muuttunut lainkaan
1 000 päivityksen aikana, vaikka FP64-kontrollissa tapahtui pieni muutos.
Tämä ei ole häviötön koodaus. Pienten muutosten akkumulaation tai
residuaalin säilyttäminen on seuraava tutkimuskohde.

## Toiminnallinen vertailu

1. R01:n 12 toimintatestiä erikseen kullekin tallennusmuodolle.
2. Yksittäisen dopamiinireseptorin altistus- ja kontrollikoe.
3. 3 000 päivityksen alkuperäinen demo.
4. 1 000 000 päivityksen vaihtuva ärsyke (lyhyellä ajolla 100 000).
5. 100 000 päivitystä synaptinen oppiminen pois käytöstä.
6. 10 000 päivitystä ilman ulkoista ärsykettä.

Kukin vertailu käyttää referenssin kanssa samaa syötettä. Spike F1 lasketaan
täsmälleen saman neuronin ja saman päivityksen impulssitapahtumista; 1.0 =
täydellinen ajoituksen vastaavuus testissä. V MAE on kaikkien neuronien
kalvopotentiaalin keskimääräinen absoluuttinen virhe mV-yksikössä. Reseptori-,
varanto-, portti- ja painovirheitä tarkastellaan joka 100. päivityksellä
sekä viimeisellä; muut ilmoitetut aikasarjavertailut jokaisella kierroksella.
Hyväksymisrajat asetettiin ennen vertailua: V MAE <= 1 mV, kemian suurin
virhe <= 0.05, reseptorin otostettu maksimivirhe <= 0.035, painon viimeinen
maksimivirhe <= 0.15, neuronikohtainen impulssimäärä poikkeaa korkeintaan
max(2, 5 prosenttia), impulssien F1 >= 0.90. Yksisolun altistuksen pitää
aiheuttaa vähintään 0.01 ero kontrolliin. Kaikkien protokollien sekä
toimintatestien on läpäistävä. Nämä ovat alustavia teknisiä arviointirajoja,
eivät neurobiologisia vastaavuus- tai kognitiokriteereitä. Mallin
biologista tarkkuutta ei ole vahvistettu.

### Tekijän GCC-tulokset: miljoonan päivityksen koe

| Versio | Impulssit | F1 | max loppupainoero | Tulos |
|---|---:|---:|---:|---|
| FP64 | 30 921 | 1 | 0 | Referenssi |
| FP32 | 30 921 | 1 | 0.000004591 | PASS |
| FP32+FP16 | 31 021 | 0.961609 | 0.8850349 | REJECT |
| FP32+Q16 | 30 934 | 0.996201 | 0.04141665 | PASS |

FP32:n impulssien ajoitus oli identtinen referenssiin kaikissa kokeessa
verratuissa protokollissa, mutta numeerinen tila ei ole bittitarkasti sama.
Q16 läpäisi sovitut seulontarajat, mutta sen reseptori- ja painoero on
merkittävästi suurempi. Suora FP16 jumitti reseptorin mukautumisen
altistuskokeessa: altistettu ja kontrolli pysyivät molemmat 1.020507812:ssa.
Huomaa, ettei 10 neuronin hyväksyntä takaa toimivuutta suurella verkolla,
eikä Q16:n hyväksyntä tarkoita, että kaikki pienet muutokset säilyivät.

## Suorituskyky ja seuraavat testit

Tekijän 100 000 päivityksen savutestin mediaanit:
FP64 1389.12 ns/päivitys, FP32 1593.78, FP16 7427.09, Q16 2265.54.
**Nämä ovat GCC:n tuloksia eri laitteistosta; eivät BC-250:n tuloksia.**
Pienempi tallennus ei tässä toteutuksessa nopeuttanut laskentaa.
Seuraavaksi kannattaa mitata käyttäjän Zig/BC-250-tulokset ja testata
natiivia, suoraan tallennusmuodossa tapahtuvaa laskentaa sekä
tapahtumapohjaisuutta; tuloksia ei voi luvata etukäteen.

Yhteinen energia-/prosessorivertailu mahdollinen:
```bash
for mode in ref fp32 q16; do
  perf stat -r 3 \
    -e task-clock,cycles,instructions,branches,branch-misses \
    taskset -c 2 "./build/bn09_$mode" --bench 1000000 \
    2>&1 | tee "logs/R03_perf_${mode}.txt"
done
```
Tämä ei mittaa suoraan energiankulutusta; siihen tarvitaan erillinen
tehomittaus. Säilytä R02 vertailuna. R03 ei muuta olemassa olevaa Ghostia
eikä ratkaise omaehtoista perusaktiivisuutta: lepokokeessa ei ole impulsseja.
