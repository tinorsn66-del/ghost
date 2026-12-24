# Ghost NN Integrated 0.8 – NC07 Mega

## Käyttö Bazzitessa

```
cd ~/Lataukset
unzip Ghost_NN_Integrated_0.8_NC07_Mega.zip
distrobox enter bc250-rusticl
cd ~/Lataukset/Ghost_NN_Integrated_0.8_NC07_Mega
chmod +x run_nc07.sh
./run_nc07.sh
```

`./run_nc07.sh --plan` näyttää ohjelman suorittamatta GPU-testiä.
`./run_nc07.sh --resume` jatkaa viimeisintä NC07-ajokansiota: valmistuneet kokeet säilyvät, keskeytynyt koe aloitetaan alusta. `--resume NC07-Mega-...` valitsee tietyn ajon. Uusi käynnistys ilman `--resume` aloittaa uuden sarjan. Älä aja rinnakkaisia GPU-testejä. Tuloksissa on `status.json`, `results.csv`, `summary.txt`, jokaisen kokeen raakaloki, käännös- ja CPU-itsetestilokit. Välitulokset tallennetaan jokaisen ajon jälkeen `logs/`-kansioon. Normaali lopetus, virhe ja Ctrl+C pakkaavat tulokset automaattisesti XDG Downloads -kansioon (suomalaisessa järjestelmässä yleensä `~/Lataukset`); `GHOST_RESULTS_DIR` voi ohittaa sen. Uusi jatko päivittää saman tulos-ZIPin. Tiedostot säilyvät myös paikallisessa ajokansiossa. Sähkökatkos, SIGKILL, levyvirhe tai käyttöjärjestelmän jumittuminen voi estää pakkauksen. Keskeytyneen kokeen osittainen loki säilytetään uudelleenajossa erillisenä tiedostona.

## Enimmäisohjelma 80 GPU-ajoa

| Vaihe | Kokeita | Kierroksia/koe |
|---|---:|---:|
| NC06 chem8 -vertailu | 1 | 6000 |
| Kahdenkymmenen aineparin vuorovaikutus | 20 | 1200 |
| Kahdenkymmenen aineen erillinen sisäinen tuotanto | 20 | 1200 |
| E/I-painomerkkien ja suhteen kokeilu | 6 | 1200 |
| Reseptorien herkkyyden mukautuminen | 8 | 1200 |
| Palkkio-ohjattu plastisuus (2 nollapalkkiokontrollia) | 8 | 1200 |
| Ärsykevaste ja lyhytaikainen jäännösvaste | 8 | 1200 |
| Kuusi synteettistä neurokemiallista yhdistelmäpulssia | 6 | 1200 |
| Eri koeperheiden kolme valittua ehdokasta | 3 | 6000 |

Kaikki kokeet aloittavat samasta 8×-pohjasta (paitsi kaksi eri satunnaissiementä ärsyketesteissä ja E/I-painorakenteen muutos). Ne eivät kumuloi toistensa muutoksia eikä mitään oteta käyttöön Ghost L1:ssä. Oletusarvo 2 000 000 neuronia, 400 000 000 synapsia, 20 kemiallista kanavaa, 2 000 aluetta, gain 2.45, kokonaisgain 2.430–2.458. Säilytetään NC06:n alkuperäinen koodi ja kaksi tulos-ZIPiä. Uusi versio on erillinen. Historiallisen NC06-vertailun kaikkien 60 tilahajautusten on täsmättävä ennen uusien kokeiden aloittamista. Jos GPU tai ohjelmistoversio muuttaa laskentatulosta, sarja pysähtyy tarkastusta varten. Numeerisesti virheellinen koe tai aikakatkaisu pysäyttää sarjan; dynaamisen suojarajan ylittänyt yksittäinen riippumaton koe hylätään. Valitaan vain numeerisesti läpäisseitä, alustavat aktiivisuus-, vaihtelu-, gain-raja- ja vaikutuskriteerit täyttäviä ehdokkaita kolme eri koeperhettä edustaen. Jos niitä ei ole riittävästi, osa pitkistä kokeista jää tekemättä. Valinta perustuu aktiivisuuden tavoitevirheeseen ja loppujakson trendiin, ei todistettuun älykkyyteen tai oppimiskykyyn.

## Toteutukset ja rajaukset

- Vuorovaikutukset: 20 erillistä suunnattua, etumerkillistä ja rajattua aineparihypoteesia (ei kaikkia 380 mahdollista suunnattua paria). Lähdeaineen pieni pulssi 20 alueelle; lähteen poikkeama perustasosta vaikuttaa kohteeseen. Pulssilla ei ole erillistä parikohtaista kontrollia, joten tulokset eivät yksin erota pulssin ja kytkennän kausaalivaikutuksia. Alkuperäinen GLU/GABA-palautesäätely säilyy.
- Sisäinen tuotanto: yksi lisäkanava kerrallaan, aktiivisuuden alitus/ylitys, muutos ja kuormitus kokeellisina signaaleina. Ei vielä kaikkien 20 aineen yhteistuotantoa. GLU ja GABA saavat omassa kokeessaan lisätuotantoa.
- E/I: yhteyden etumerkki määräytyy lähdeneuronin perusteella; 10/20/30 % inhiboivia lähteitä, kaksi inhibitiovoimakkuutta. Positiivinen presynaptinen aktiivisuus. Uusi dynamiikka on kokeellinen ja voi sammua tai ylittää rajan.
- Reseptorit: neljä viiden reseptorin ryhmää, kaksi mukautumisnopeutta; päivitys 100 kierroksen välein, herkkyys rajattu 0,5–1,5. Alustava desensitisaatiomalli.
- Plastisuus: ensimmäiset 16/200 saapuvaa yhteyttä per neuroni (32 milj. mahdollista painoa), samanaikainen signed Hebb -päivitys vain synteettisen palkkioikkunan aikana. Kaksi oppimisnopeutta, kolme palkkion etumerkkitapaa ja kaksi nollapalkkiokontrollia. Painot rajattu [-0,5,0,5]; FP16 stokastinen pyöristys. Ei vielä viivästettyä palkkiota, eligibility tracea eikä pysyvää muistia. Vain näytevarmennus, ei koko painojoukon tarkastus. Oppimisen vaikutus tehtäväsuoriutumiseen ei ole osoitettu.
- Ärsykkeet: neljä amplitudia, kaksi satunnaissiementä, A/B-vaste ja jäännösvaste. Jäännösvaste ei osoita muistia eikä ärsykkeen ymmärtämistä.
- Toimintatilat: kuusi synteettistä neljän aineen paikallista pulssiprofiilia. Ei tunne- tai tietoisuusväitteitä.

Pitkäkestoisen ehdokkaan alustavat vaatimukset: numeerinen referenssi, ei havaittua saturaatiota, viimeinen aktiivisuus 0,006–0,020, viimeisen neljänneksen keskimääräinen tavoitevirhe enintään 0,002, drift enintään 0,001 (itseisarvo), vaihteluväli enintään 0,002, RMS-tilamuutos vähintään 1e-6 ja gain-rajojen lähellä lopussa enintään 10 % neuroneista. Ärsyketesteillä lisäksi vastekontrasti >0,01 kummassakin ryhmässä. Rajat ovat suunnittelijan kokeellisia kriteerejä, eivät tutkimuksessa varmennettuja biologisia raja-arvoja. Myös NC06:n guard 0,05 ja havaittu saturaatio tarkistetaan 100 kierroksen välein, ei jokaisella kierroksella. Käyttäjän Ctrl+C keskeyttää. Ohjelma ei muuta koneen kellotaajuuksia, laitteistoa tai Ghostin oikeuksia.

## Kesto

NC06: 1200 kierrosta noin 112,1 s; 6000 kierrosta noin 520,5 s. 76*112,1 + 4*520,5 = noin 2 h 57 min ennen lisäkuormaa. NC07:n arvio 3–4 h, ei mitattu.

- 76 lyhyttä ajoa, aikaraja 4 min/ajo = 5 h 4 min.
- 4 pitkää ajoa, aikaraja 15 min/ajo = 1 h.
- Käännös ja CPU-itsetestit yhteensä enintään 3 min.
- Koko ajokerran budjetti 6 h 15 min, johon sisältyy varaa käynnistyksille ja prosessien lopetuksille. Aikakatkaisussa pysähdytään, joten 80 ajoa ei ole taattu. Lopullinen tulosten kirjoitus, ZIP-pakkaus ja jumittuneen käyttöjärjestelmän/GPU-ajurin palautuminen voivat ylittää budjetin. `--resume` käynnistää uuden 6 h 15 min budjetin jäljellä oleville ajoille.

## Paikallinen varmennus

NC04–NC07 CPU-itsetestit, OpenCL-kernelin Clang-syntaksitarkistus, C++-syntaksitarkistus väliaikaisilla OpenCL-tyyppijulistuksilla, Python-syntaksi ja alkuperäisten ZIP-tiedostojen sisällön tarkistus. Oikeaa OpenCL SDK:n otsaketta ei ollut tässä ympäristössä, joten täydellinen käännös, linkitys ja BC-250:n GPU-ajo ovat vielä varmentamatta. Testiohjelman simulaatiot eivät ole GPU-testidataa. Käytössä ovat vain suunnitteluhypoteesit; tarkista tulokset ennen jatkokehitystä.
