# Ghost NN Integrated 1.0 – NC09 Learning

Ei megatestiä. Neljä erillistä 1200 kierroksen ajoa (2 siementä x kontrolli/harjoittelu). Alkuperäinen 8x neurokemia, 2M neuronia, 400M synapsia, gain 2.45; NC08:n kokeellista E/I-mallia, reseptoriadaptaatiota tai kaikkien aineiden yhteistuotantoa ei vielä oteta käyttöön. NC08 säilyy erillisenä ZIPinä. Uusi lähde perustuu NC08:aan.

## Käynnistys
Pura ZIP Lataukset-kansioon. Distroboxissa bc250-rusticl:
```
cd ~/Lataukset/Ghost_NN_Integrated_1.0_NC09_Learning
chmod +x run_nc09.sh
./run_nc09.sh
```
`--plan` näyttää ajot. Ctrl+C keskeyttää ja pakkaa jo syntyneet lokit. Uusi ajo alkaa alusta. Tulokset automaattisesti XDG Lataukset-kansioon (tai GHOST_RESULTS_DIR), Ghost_NC09-Learning-..._tulokset.zip. Älä aja muita GPU-testejä rinnalla. Sähkökatko, SIGKILL tai ajurijumi voi estää pakkauksen. Ei asennusta tuotantoon eikä laitteistomuutoksia.

## Tutkimus
NC08:n ärsykeryhmä oli 128 neuronia, mittaus 1024 muuta neuronia. NC09:ssa kumpikin ryhmä on 8192 neuronia; mitataan kaikkien 1 983 616 suoraan stimuloimattoman neuronin tilamuutos ennen ja jälkeen 8 kierroksen pulssin. Kaksi opetuspulssia (A ja B), kuusi palkkiotonta uusintapulssia (A B B A A B). Nearest-centroid vertailee vastevektoreita opetusvasteisiin. Palkkio +1 A:lle, -1 B:lle tai 0 molemmille kontrollissa. Oppimisnopeus .02 (kokeellinen); 16/200 saapuvaa synapsia muokattavissa, kuten NC08. Sama siemen, ärsykkeet, ajoitus ja nopeus kummassakin parissa. Sisäisen tilan muutoksia mitataan, ei anneta emotionaalisia nimiä tai väitetä kokemuksia.

Positiivinen marginaali = lähempänä oikeaa opetusvastetta. Tarkkuuden ja keskimarginaalin erot saman siemenen nollapalkkiokontrolliin ovat varsinaiset tulokset. Painojen muuttuminen yksin ei osoita oppimista. Toistot eivät ole riippumattomia, käytetään kahta siementä; ei tilastollista oppimisvarmennusta eikä pysyvän muistin näyttöä. Luokitin on ulkoinen mittari, ei Ghostin itsenäinen raportti. NC08:aan verrattuna sekä ärsykealue, mittaus että oppimisnopeus muuttuvat, joten historiavertailu ei eristä yksittäisen muutoksen vaikutusta. Nollapalkkioparit eristävät palkkiovälitteisen muutoksen uudessa asetelmassa. NC08:n parserin eligible-kenttä on vanha seulontamittari, ei NC09:n oppimiskriteeri. Tulkitse parierot erikseen.

## Kesto ja tarkistukset
Arvio 8–10 min, neljä ajoa x 4 min + 3 min käännös/CPU-itsetestit = 19 min ajoaikabudjetti; lisäksi mahdollinen prosessin lopetus ja ZIP-pakkaus. Ei sitovaa aikarajaa GPU/OS-jumille. 1,92 biljoonaa synapsien peruspäivitystä. CPU-itsetestit ja OpenCL-kernelin Clang-syntaksi tarkistettu; Python/Bash-syntaksi, suunnitelma ja parserin fixture tarkistettu. Todellista OpenCL C++-käännöstä/linkitystä/GPU-ajoa ei tehty paikallisesti, koska OpenCL SDK -otsakkeet ja BC-250 puuttuvat. GPU-käännös ja numeeriset näytetarkistukset ajetaan käyttäjän koneella.
