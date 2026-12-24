# Ghost NN Integrated 1.1 – NC10 Mega: oppiminen, muistijälki ja palautuminen

Itsenäinen testipaketti NC09:n pohjalta. Kaikki 17 NC09:n tiedostoa säilyvät ennallaan. Ei tuotantoasennusta, ajuri- tai laitteistomuutoksia. Käytä BC-250:n bc250-rusticl-konttia; älä aja rinnakkaisia GPU-testejä.

## Käynnistys
Pura ZIP Lataukset-kansioon. Kontissa:
```
cd ~/Lataukset
unzip -o Ghost_NN_Integrated_1.1_NC10_Mega.zip
cd Ghost_NN_Integrated_1.1_NC10_Mega
chmod +x run_nc10.sh
./run_nc10.sh
```
`./run_nc10.sh --plan` näyttää suunnitelman ilman GPU-ajoa. Ctrl+C tallentaa ja pakkaa jo syntyneet tulokset, `./run_nc10.sh --resume` jatkaa viimeisintä sarjaa samalla lähdekoodilla. Valmiiden ajojen lokit validoidaan uudelleen. Keskeytynyt koe aloitetaan alusta. Tulokset XDG Lataukset-kansioon (tai GHOST_RESULTS_DIR), `Ghost_NC10-Mega-..._tulokset.zip`. Lokit sisältävät `results.csv`, `paired_summary.json`, `status.json` ja yksittäiset testilokit. Vika pysäyttää sarjan; älä jatka sokkona. Aikaraja ei ole takuu ajuri-/OS-jumille, sähkökatkolle tai SIGKILLille. Jatkamisessa uusi ajoaikabudjetti.

## Koeasetelma
2 M neuronia, 400 M synapsia, 8x neurokemia, gain 2.45. 32 M muokattavissa olevaa synapsia. Ei NC08:n uusia E/I-, yhteistuotanto- eikä reseptorimuutoksia, jotta plastisuus eristetään. 4 siementä (250–253) x 6 mallia = 24 ajoa, 2400 kierrosta/ajo:
- Nollapalkkio (rate .02, ei painokirjoitusta).
- A +1 / B -1, rate .02, .10 tai .30.
- Molemmat +1, rate .10 tai .30.

Kierroksella 100 (nollapohjainen aikataulu) tallennetaan koko neuronitila, kemialliset kentät ja homeostaasin EMA. Samasta tilasta luodaan A/B-vertailuvasteet ja lumevaste (100/200/300), ilman painokirjoitusta. Harjoittelu 400/500/700/800, 16 kierrosta kerrallaan, kaksi pulssia per ärsykeryhmä. Painot säilyvät, tila ja kemia palautetaan ennen jokaista pulssia. Tämä ei ole levylle tallennettavan muistin testi. Harjoittelu ei tässä tarkoita itse syntynyttä motivaatiota tai tunnetta.

Uusintakokeet 1000–1337: kaksi identtistä lumeajoa, sitten 10 pisteytettävää 8 kierroksen pulssia. Jokainen alkaa samasta tallennetusta tilasta ja kemiallisesta kentästä. 5 olosuhdetta x A/B: 5 % täydestä pulssista, lähes yhtä vahva kilpaileva ärsyke (.015/.014), kilpaileva ärsyke (.025/.020), puolikas pulssi (.05), täysi (.10). Molemmat ärsykealueet (8192+8192) jätetään mittauksesta pois. Mittaus 1 983 616 neuronista. Vähennetään lumevaste ja verrataan suunnan kosinisamankaltaisuutta ennen harjoittelua muodostettuihin, samoihin vertailuvasteisiin. 1062 kierrosta ilman uusia ärsykkeitä viimeisen pulssin jälkeen. Palautumisen aktiivisuus, gainin alaraja ja painomuutokset raportoidaan. Tilan palautukset ovat koeasetelman interventioita, eivät Ghostin luonnollista toimintaa.

## Tulkinta
Ensisijainen tulos on vaikeiden kokeiden (6 kpl) keskimarginaalin muutos saman siemenen nollapalkkiokontrolliin. Toissijaisesti tarkkuus, kaikkien kokeiden marginaali, vasteiden hash-muutokset ja palautuminen. Positiivinen marginaali = oikean vertailuvektorin suurempi kosinisamankaltaisuus. Neljä siementä ei riitä yleisen oppimiskyvyn todistamiseen. Sama luokitin on ulkoinen mittari; ei itsenäinen L1-raportti. Muuttuneet painot tai vastehash eivät yksin osoita hyödyllistä oppimista. Jos etu näkyy useassa siemenessä, valitaan ehdokas erilliseen riippumattomaan uusintatestiin; ei automaattista tuotantovalintaa. Tavoiteaktiivisuutta .012 tai 8x kerrointa ei muuteta. Palkkio on tässä kokeellinen laskentasignaali, ei mielihyvä tai kipu.

## Kesto ja tarkistukset
57 600 kierrosta, 23.04 biljoonaa synapsien peruspäivitystä. NC09:n 4.8 mrd/s nopeudella laskenta noin 80 min ilman lisäkuluja; arvio 1 h 30 min – 1 h 45 min. 24 x 6 min + 3 min käännös/itsetestit + 5 min käsittelyvara = 2 h 32 min ajoaikabudjetti per suoritus, ZIP/siivous voi ylittää. Ei taattua aikarajaa GPU/OS-jumille.

Paikalliset tarkistukset: NC08/09/10 CPU-itsetestit, OpenCL-kernelin Clang-syntaksi, Python/Bash-syntaksi, 24 ajon suunnitelma ja synteettiset parivertailu-/parseritestit. Virhetilan ZIP-pakkaus testattu todellisella käännösvirheellä (tästä ympäristöstä puuttuu CL/cl.h). Varsinainen OpenCL C++-käännös/linkitys, GPU-ajo ja täydellisen testisarjan toiminta sekä jatkotoiminto jäävät BC-250:llä varmennettaviksi.
