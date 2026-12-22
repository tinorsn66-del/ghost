# Ghost Neural Academy 2.12 – Adaptive Forgetting / access decay

Ensimmäinen palautuvan unohtamisen koe. Jatkaa hyväksytystä 2.11.1:n candidate.npz-tiedostosta (96 muistia, 30 000 neuronia, 6 miljoonaa synapsia). Lähde luetaan vain; SHA-256 tarkistetaan ennen ja jälkeen. CPU/OpenMP, ei GPU:ta eikä PyOpenCL:ää. Ei uusia neuroneita eikä synapsipainojen päivityksiä.

## Käynnistys

```bash
cd ~/Lataukset
unzip -o Ghost_Neural_Academy_2.12.zip
cd Ghost_Neural_Academy_2.12
source ~/Ghost_2.0/qwen-env/bin/activate
OPENBLAS_NUM_THREADS=8 python -u forgetting.py "$HOME/Lataukset/Ghost_Neural_Academy_2.11.1/runs/1797442694358319682" --threads 8
```

Arvio: 10–60 s BC-250:llä, RAM 0,5–1,5 GiB, VRAM 0, vapaa levytila 30 MiB. Tarvitsee NumPyn ja g++/OpenMP:n kuten edellinen versio. Tulosteet PHASE, TICK ja lopuksi JSON. STOP-tiedosto ohjelmahakemistossa pysäyttää seuraavassa tarkastuksessa; Ctrl+C toimii. Poista STOP ennen uutta ajoa. Tulokset runs/<aikaleima>/summary.json ja access_state.npz.

## Menetelmä

2.11.1:n positiivinen neljännen potenssin projektiopainotus säilyy. Jokaiselle assosiaatiolle yksi kerroin g (alussa 1). Simuloidussa aikajaksossa g *= exp(-0.13). Tunnistetun havainnon jatkuva projektiovaste vahvistaa g:tä suhteessa jäljellä olevaan vahvistusvaraan (0.65 * vaste). Ei argmax-reititystä eikä täyttä muistosisältöä vahvistuksen syötteenä. Saatavuuskynnys 0.38, alkuperäinen raakapisteiden varmuusportti säilyy. Kaikki nämä ovat suunniteltuja sääntöjä, eivät opittuja parametreja.

Satunnaisesti valittu neljännes muistoista altistetaan säännöllisesti havaintovihjeille, muut jäävät käyttämättä 12 simuloiduksi jaksoksi. Myöhemmin osa jälkimmäisistä saa neljä uutta kohteeseen liittyvää havaintoaltistusta; kontrolli saa yhtä monta havaintoa toisesta kohteesta. Ryhmäkoot ovat testiasetelma, eivät tuotannon unohtamisprosentteja. Mittaus käyttää erillisiä kohinaisia testivihjeitä. Suora hermopalautus ohittaa saatavuuskertoimet ja osoittaa, onko sisältö edelleen saatavilla. Pysyvästi menetettyä muistia ei palauteta.

Portit: lähtötilan saatavuus kaikille, käytettyjen muistojen säilyminen (tunnistus >=95%, heikoin palautettu bittitarkkuus >=90%), käyttämättömien yhteyksien saatavuuden lasku, liittyvän altistuksen palautuminen (>=95% tunnistus, >=90% bittitarkkuus), kontrollin palautumattomuus, väärien tunnistusten puuttuminen ja tuntemattomien/monitulkintaisten hylkäys >=95%, suora palautus >=90%, lähteen muuttumattomuus ja gain-taulukon tallennus/lataus. Saatavuuden puuttuminen raportoidaan erikseen virheellisestä sisällöstä. Tarkkuusrajat ovat kokeellisia, eivät tuotantokelpoisuuden takuu.

## Varmennetut pienoistestit

Kaksi erillistä 2.11.1:n pienoistestilähtötilaa (3000 neuronia, 600 000 synapsia, 84 muistia). Molemmat PASS, 2.39 ja 2.60 s kahdella säikeellä kehitysympäristössä. Käytettyjen tunnistus 100 %, käyttämättömien saatavuus 0 % kokeen lopussa, relevantin ryhmän palautuminen 100 %, kontrollin 0 %. Suora heikoin bittitarkkuus 99.9583 % / 99.9585 %. Lokit ja JSON mukana.

Rajoitukset: palautuva, käsin säädetty assosiaatioiden saatavuusmalli, ei opittu unohtaminen, ei varsinaista synapsien rappeutumista, ei muistinkulutuksen vähentymistä. Testin ulkoiset prototyypit, vihjeet ja arviointikohteet ovat edelleen olemassa. Täysikokoinen BC-250-ajo ei ole tehty. 2.12 tallentaa vain uuden saatavuustilan, ei uutta candidate.npz-tiedostoa. Seuraava versio tarvitsee sekä alkuperäisen 2.11.1:n että 2.12:n access_state.npz:n, jos sitä hyödynnetään. Ei automaattista käyttöönottoa.
