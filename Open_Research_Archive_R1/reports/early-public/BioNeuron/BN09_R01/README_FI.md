# Ghost BN09-R01 – Atomic BioCell: FP64-vertailuverkko

Päiväys: 21.12.2026

**Erillinen tutkimusprojekti.** Ei lue, muokkaa, käynnistä tai korvaa Ghostin/Ghost network nykyistä neuroverkkoa, checkpointteja tai opittua tietoa. Ei ulkoisia tekoälymalleja tai neuroverkkokirjastoja. Ei pakollista GPU:ta, verkkoyhteyttä eikä ylläpitäjäoikeuksia.

## Käynnistys Bazzitella

Pura ZIP hakemistoon `~/Ghost_Micro_Lab/BioNeuron`. Käytä aiemmin luotua `ghost-micro-dev`-konttia.

```bash
cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R01
bash run.sh
```

Skripti käyttää ensisijaisesti Zig-kääntäjän C-etupäätä (`zig cc`), muuten GCC:tä. Se ei asenna ohjelmistoja. Ydin on tässä versiossa C99, koska vertailutoteutus oli mahdollista kääntää ja testata GCC:llä kehitysympäristössä. Zig 0.16.0 -käännöstä ei ole tarkistettu tekijän ympäristössä. Tavoitteena on natiivi Zig-toteutus seuraavissa optimointiversioissa, kun vertailumalli on hyväksytty.

Skripti kääntää kaksi ohjelmaa, ajaa 12 testiä, 3 000 päivityksen simulaation ja 100 000 päivityksen nopeustestin. Tulokset tallennetaan uuteen aikaleimattuun `logs/R01-...`-hakemistoon, joka tulostetaan lopuksi. Vanhoja lokihakemistoja ei ylikirjoiteta.

## Rakenne

- 10 neuronia, 90 suunnattua synapsipaikkaa (ei itseensä palaavia synapseja).
- 8 erillistä dendriittiosastoa ja 6 ajan mukana muuttuvaa ionikanavaa jäljittelevää tilaa.
- Kalvopotentiaali, laukaisukynnys, impulssi, refraktaariaika, sisäinen palautuminen ja aktiivisuusriippuvainen homeostaasi.
- 20 kemiallista kanavaa, 20 yksilöllisesti muuttuvaa reseptoriherkkyyttä ja 20 tuotanto-/varantotilaa neuronia kohti. Vain valittua välittäjäainetta tuottavat neuronityypit kuluttavat varantojaan ja vapauttavat kyseistä ainetta; malli ei oleta jokaisen neuronin erittävän kaikkia 20 ainetta.
- 6 erillistä kemiallista vaikutusreittiä: aktivoiva, estävä, oppimista säätelevä, kynnys, palautuminen ja vapautuminen.
- 3 alueellista kemiallista kenttää, joiden välillä aineiden pitoisuudet muuttuvat symmetrisen diffuusion kautta. Paikallinen vapautuminen, diffuusio ja palaaminen peruspitoisuuteen käsitellään erillisinä vaiheina.
- Synapseissa painot, oppimisjälki ja merkkirajoite. Oppimista ohjaavat edeltävä aktiivisuus, vastaanottavan neuronin aktiivisuus sekä paikallisen kemian oppimisvaikutus. Ei ulkoista palkkioarvoa demossa.
- Synkroninen päivitys, 1 ms simuloitua aikaa. Aikaväli on mallinnusvalinta, ei reaaliaikainen ajoitus.
- Ei dynaamista muistivarausta eikä käyttöjärjestelmäkutsuja varsinaisessa laskentaytimessä. CLI ja mittaus käyttävät C-standardikirjastoa ja POSIX-kelloa.

Neuronin 6 porttitilaa (Na-aktivaatio, Na-inaktivaatio, K, Ca, hidas K, HCN) ovat laskennallisia, fenomenologisia approksimaatioita. Ne eivät ole mitattuun soluun sovitettu Hodgkin–Huxley-malli. Kaikki kemialliset kertoimet, pitoisuudet, aikavakiot ja vaikutusreitit ovat R01:n kokeellisia oletuksia. 20 käyttämämme kemiallisen nimen joukossa on välittäjäaineita, neuromodulaattoreita ja hormoneja; ne eivät kaikki ole samanlaisia synaptisia välittäjäaineita.

### R01-tilamuisti (64-bittinen testikäännös)

| Osa | Tavua |
|---|---:|
| Yksi neuroni | 488 |
| 10 neuronia | 4 880 |
| 90 synapsia, 24 B/synapsi | 2 160 |
| 3 × 20 FP64-pitoisuutta | 480 |
| 10 esisynaptista jälkeä, kierros, lippu ja kohdistus | 96 |
| Koko verkon pysyvä muisti | 7 616 |

`sizeof` sisältää kohdistustäytteen. Ei sisällä kutsupinon väliaikaisia taulukoita, ohjelmakoodia tai komentoriviohjelman I/O-puskureita. FP64-malli on nimenomaan korkean tarkkuuden referenssi; **68 tavua on tulevan optimoidun neuronin tavoite, ei tämän version tilamuisti.** Muistimäärää ei verrata suoraan Atomic Core 05:n 57 tavuun, koska BN09:n toiminnallisuus on laajempi.

## Tulosten tulkinta

`tests.txt`: toimintatestit. Kaikki testit on läpäistävä ennen seuraavaa versiota.

`simulation.txt`: impulssit, muuttuneet reseptorit, synapsipainot, tilamuisti ja tarkistussumma.

`trace.csv`: jokaisen neuronin potentiaali, kynnys, aktiivisuushistoria ja impulssi sekä kaikkien 60 alueellisen kemiallisen pitoisuuden aikasarjat. Ensimmäiset 100 päivitystä lepovaihetta, päivitykset 100–899 ulkoista testisyötettä (neuroneihin 0, 1 ja 4); loput palautumista.

`benchmark.txt`: erillinen 100 000 päivityksen vertailu ilman CSV:tä ja jatkuvia validointitarkistuksia. Testikuormana määräajoin vaihteleva paikallinen ärsyke. Mittaus sisältää ärsykkeen käsittelyn ja impulssien laskennan, ei lämmittelyä eikä alkutilan luomista. Digest on ajokohtainen tarkistussumma raakatavuista; sitä ei pidä olettaa kääntäjä- tai arkkitehtuuririippumattomaksi.

## Valinnainen tarkempi mittaus BC-250:llä

```bash
cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R01
taskset -c 2 ./build/bn09 --bench 1000000
perf stat -r 3 -e task-clock,cycles,instructions,branches,branch-misses \
  taskset -c 2 ./build/bn09 --bench 1000000
```

Halutessasi erillinen oppimisen poiskytkentä:
```bash
./build/bn09 --no-learning --csv logs/learning_off.csv
```
Tämä estää synaptisen plastisuuden ja sen oppimisjälkien päivityksen, mutta ei reseptorien mukautumista eikä homeostaasia.

## Verkon tämänhetkiset rajat

- Verkon testit osoittavat numeerisen toiminnan, eivät biologista vastaavuutta tai kognitiota.
- Kytkentätopologia on kiinteä. R01 ei kasvata uusia synapsipaikkoja, eikä muuta nykyistä Ghostia. Nollapainoinen olemassa oleva synapsipaikka voi muuttua oppimissäännön kautta.
- R01-demossa viisi välittäjäainetyyppiä on ilmaistu (GLU, GABA, DA, ACh ja NE); kaikkien 20 erillinen vaste ja vapautuminen testataan yksisolukokeissa. Alueiden järjestys on keinotekoinen kolmen alueen ketju.
- Diffuusio itsessään säilyttää pitoisuuksien summan, koska alueet oletetaan yhtä suuriksi laskennallisiksi tilavuuksiksi. Vapautumisen kyllästys, hajoaminen ja paluu perustasoon eivät säilytä samaa summaa.
- Referenssiverkko reagoi ärsykkeisiin, mutta ei ylläpidä impulssitoimintaa itsestään lepovaiheen aikana. Se ei ole vielä itsenäisesti aktiivinen Ghostin korvaaja.
- Ei vielä tapahtumapohjaista ohitusta, bittipakkausta, varsinaista GPU-toteutusta, checkpoint-muotoa tai energiamittausta.
- Varsinainen A4-optimointi alkaa vasta, kun toiminnallinen referenssi on todennettu käyttäjän raudalla. Seuraavassa vaiheessa vertaillaan kiintopistetarkkuutta, tilarakennetta, laskennan aikaskaaloja ja muistiliikennettä. Hyväksymiskriteerit yksittäisille vasteille määritellään ennen optimointia, eikä muistisäästöä hyväksytä ainoana kriteerinä.
