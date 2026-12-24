# Ghost NN Integrated 0.7 – NC06

## Käynnistä Bazzitessa

```bash
cd ~/Lataukset
unzip Ghost_NN_Integrated_0.7_NC06.zip
distrobox enter bc250-rusticl
```

Kontissa:

```bash
cd ~/Lataukset/Ghost_NN_Integrated_0.7_NC06
chmod +x run_nc06.sh
./run_nc06.sh 1200 2.45 screen
```

Tulokset kirjoitetaan automaattisesti ja atomisesti ZIP-pakettiin järjestelmän XDG-latauskansiossa (yleensä `~/Lataukset`). Jos XDG-kansio ei selviä, käytetään olemassa olevaa `~/Lataukset` tai `~/Downloads`, tai luodaan `~/Lataukset`. `GHOST_RESULTS_DIR=/polku ./run_nc06.sh ...` valitsee toisen kansion. Tulospaketin yksilöllinen nimi näkyy lopussa `TULOSPAKETTI: ...`. Lähetä vain tämä ZIP. Sisältää `summary.txt`, jokaisen aloitetun ajon oman lokin, `results.csv`, `status.json` ja valmistuneessa sarjassa `validation_summary.txt`. Pakkaus tehdään myös käännösvirheen, GPU-virheen, vakaussuojan ja Ctrl+C/SIGTERM/SIGHUP-keskeytyksen jälkeen. Vakaussuojan jälkeen sarja ei automaattisesti jatka voimakkaampiin kokeisiin. SIGKILL, sähkökatkos tai levyvika voivat estää pakkauksen. Jos ZIP-kirjoitus epäonnistuu, alkuperäinen lokikansio `logs/NC06-*` säilytetään ja sen polku tulostetaan. Vanhoja tuloksia ei poisteta.

## Koeasetelma

NC05:n 1200 kierroksen testissä chem4 tuotti 729 614 aktiivista neuronia ja aktiivisuuden 0,00881164, neutraali 579 555 / 0,00753949. Tavoite 0,012 jäi saavuttamatta. NC06 vertaa:

- `chem4`: muuttumaton NC05-vertailu
- `chem6`: 6x kemiallinen vaikutus
- `chem8`: 8x kemiallinen vaikutus
- `dual4`: 4x kemia ja NC05:n alueellinen AGC
- `dual6`: 6x kemia ja NC05:n alueellinen AGC
- `adaptive`: 1–8x mukautuva globaali vahvistus ja alueellinen AGC

`screen` = kuusi edellä olevaa ajoa, `probe` = kuusi vastaavaa ärsykeajoa, `regression` = off ja neutral, `all` = 14 ajoa (regression, screen, probe). Kaikki yksittäiset tapaukset, kuten `chem4`, `dual6`, `adaptive` ja `adaptive-probe`, ovat myös valittavissa. Kierrosmäärä 300–99900, jaollinen 300:lla. Ensimmäinen 1200 kierroksen screen vastaa 2,88 biljoonaa synapsikäsittelyä; noin 10–14 minuuttia aikaisemmalla nopeudella. 6000 kierroksen yksittäinen ajo noin 8–11 minuuttia. Pitkäajo esimerkiksi `./run_nc06.sh 6000 2.45 chem4`, mutta valitaan vasta lyhyen testin perusteella.

## Muutokset ja rajat

20 kanavaa, 2 miljoonaa neuronia, 400 miljoonaa synapsia, 2000 aluetta, 40 miljoonaa FP16-reseptoria, WG256 ja painot ennallaan. Plastisuus OFF. Sisäinen tuotanto edelleen vain GLU/GABA. NC05:n AGC:n päivitys/rajat ennallaan. Uusi vahvistus skaalaa kaikkien 20 aineen gain-vaikutusta ja kemiallista delta-rajaa, ei itse tuotantomäärää. Mukautuva vahvistus on globaali, paikallinen kemia ja aluekohtainen AGC säilyvät. Vahvistuksen tavoite = clamp(1 + 7 * max(0, abs(0.012 - alueiden EMA-keskiarvo) - 0.0003) / 0.0045, 1, 8). Päivitetään 10 kierroksen välein: 15 % tavoitevirheestä, enintään 0,25 per päivitys. Lähtö 1x. Molemmat virheen suunnat lisäävät säätövaraa; paikallinen GLU/GABA määrää suunnan. Kokeellinen malli, ei biologinen tai paperista suoraan kopioitu algoritmi.

Kokonaisgain [2,430,2,458] kokeellisissa ajoissa. Suoja pysäyttää, jos 100 kierroksen raportointipisteessä havaitaan yksikin saturoitunut neuroni tai keskiaktiivisuus ylittää 0,05. Ei jokaisen kierroksen vakaustakuu. Uudet mittarit: lopun vahvistuskerroin, gain-rajan lähellä (1e-6) olevat neuronit, rajatut neuronit, viimeisen puoliskon aktiivisuusmuutos ja tavoitevirhe. Perusgain-kenttä STEP-rivillä ei kuvaa efektiivistä gainia; käytä NC EFFECTIVE GAIN -riviä. Tulokset ovat numeerisia kokeita, eivät todistus oppimisesta, tietoisuudesta tai pitkäaikaisesta vakaudesta. Ei asennusta Ghost L1:een eikä muutoksia käyttöoikeuksiin.

## Varmennus

NC04, NC05 ja NC06 CPU-itsetestit, OpenCL-kernelin Clang-syntaksi, Bash-syntaksi ja Python-käännös läpäisty. Tulospaketointi testattu simuloidulla onnistumisella (NC05-lokista tehty testisyöte), käännösvirheellä, suojapysäytyksellä ja SIGINT-keskeytyksellä. Nämä eivät ole NC06 GPU-tuloksia. Koko OpenCL-hostin C++ käännös ei ole varmennettu täällä puuttuvan CL/cl.h-otsakkeen vuoksi. Säilytetty alkuperäinen NC05-paketti ja viimeisin käyttäjän toimittama NC05-loki (loki alkaa kesken ensimmäisen ajon, loppuyhteenveto mukana). Tutkimusperusta dokumentoitu README_NC05.md:ssä.
