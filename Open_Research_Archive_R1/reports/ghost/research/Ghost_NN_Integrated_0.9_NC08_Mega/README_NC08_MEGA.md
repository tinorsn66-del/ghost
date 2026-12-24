# Ghost NN Integrated 0.9 – NC08 Mega

## Käynnistys
Bazzite:
```
cd ~/Lataukset
unzip Ghost_NN_Integrated_0.9_NC08_Mega.zip
distrobox enter bc250-rusticl
cd ~/Lataukset/Ghost_NN_Integrated_0.9_NC08_Mega
chmod +x run_nc08.sh
./run_nc08.sh
```
`--plan` näyttää 85 koetta ilman GPU-ajoa. Ctrl+C keskeyttää ja pakkaa tulokset. `./run_nc08.sh --resume` jatkaa viimeisintä NC08-ajokansiota; keskeytynyt koe alkaa alusta. `--resume NC08-Mega-...` valitsee tietyn ajon. Uusi ajo ilman resumea luo uuden kansion. Älä aja muita GPU-testejä rinnakkain. Tulokset XDG Lataukset-kansioon `Ghost_NC08-Mega-..._tulokset.zip`; GHOST_RESULTS_DIR voi vaihtaa kohteen. Raakalokit, status.json ja results.csv tallennetaan jokaisen kokeen jälkeen. Sähkökatko, SIGKILL tai järjestelmäjumitus voi estää pakkauksen. Jatko aloittaa uuden aikabudjetin. Virheelliset numeeriset tarkistukset ja aikakatkaisut pysäyttävät sarjan; yksittäinen suojarajan ylitys hylätään ja sarja jatkuu.

## Ohjelma (enintään 85 GPU-ajoa)
- 1 pitkä NC06 chem8 -vertailu (6000 kierrosta, kaikkien 60 historiallisen hajautuksen täsmättävä).
- 20 E/I: 10,15,20,25,30 % negatiivisia lähteitä, neljä versiota kullekin: signed state L2 1.0/1.005; rectified state L2 1.0/1.4. Saapuvien yhteyksien positiivinen/negatiivinen summamagnitudi tasataan per neuroni ja alkuperäinen L2 normi säilytetään kertoimella. Normalisoinnin FP16-virhe ja degeneroituneet rivit tarkistetaan kaikilta riveiltä. Ei spektrisäteen suoraa mittausta eikä biologinen Dale-malli signed-tilassa. Alkuperäisen NC07:n yhteysmuutos ja rectification olivat sekoittuneet; syy on hypoteesi, ei varma diagnoosi. Jos normalisointi tai aktiivisuus ylittää suojarajan, koe hylätään. Muut haarat käyttävät alkuperäistä verkkoa.
- 10 yhteistuotantoa: viisi saman siemenen paria, 0 vs viisi voimakkuutta (0.00005–0.0008); kaikki 20 lisäkanavaa käytössä aktiivisuus-/kuormitus-/muutossignaalien mukaan. GLU/GABA:n alkuperäinen 8x-säätely säilyy, myös nollakontrolleissa.
- 10 yhteiskytkentää: viisi neljän lähdeaineen pulssiryhmää, kunkin pulssi kontrolli vs kaikki 20 aiempaa suunnattua kytkentää samanaikaisesti, vahvuudet .0005–.008. Samanaikaiset päivitykset snapshotista, ei järjestysriippuvaista ketjua. Ei kaikkia 380 mahdollista paria.
- 10 reseptorikoetta: viisi neljän aineen ryhmää, identtinen paikallinen pulssi, jäädytetyt reseptorit vs 0.03 herkkyysmuutos. Kumulatiivinen 2000 neuronin otoksesta laskettu kemiallisen gain-lisän muutos (ennen kokonaisgainin leikkausta), reseptorimuutos ja parin tilahajautusten ero. Ei vielä osoita adaption hyödyllisyyttä.
- 20 plastisuuskoetta: 5 siementä × 4 palkkiotapaa (0, +/+, -/-, +/-), siemenkohtainen .002 tai .005 oppimisnopeus. 16/200 saapuvaa yhteyttä voi muuttua kuten NC07. A/B-harjoitusärsykkeet, sitten kaksi palkkiotonta uusintaärsykettä; 1024 suoraan stimuloimattoman neuronin tilasta nearest-centroid-luokitus, opetusaikaiset A/B-tilat toimivat kiinteinä vertailuvektoreina. Raportoidaan kahden kokeen marginaalit, tarkkuus ja ero saman siemenen nollapalkkiokontrolliin. Ei kattava muistitehtävä, ei itsenäisen oppimisen tai pysyvän muistin näyttö. Eri siementen nopeudet eivät ole eristetty oppimisnopeusvertailu.
- 10 yhdistelmäkoetta: viisi neljän aineen pulssiryhmää ja A/B-koe; parissa pulssi-only vs pulssi + yhteistuotanto (.0002) + 20 kytkentää (.001). Ei yhdistettyä E/I:tä, reseptoriadaptaatiota tai plastisuutta vielä. Ei tunneväitteitä.
- 4 valittua pitkää koetta (6000 kierrosta) eri koeperheistä. Valinta perustuu NC07:n alustaviin aktiivisuus-, gain-, vaihtelu-, ärsyke- ja numeerisiin kriteereihin. Parillisissa haaroissa vaaditaan lyhyessä ajossa vertailu ja tilahajautuksen muutos; plastisuuden ehdokkaalta myös suurempi keskimääräinen uusintamarginaali kuin kontrollissa. Nollakontrollit ovat vertailuja, eivät ehdokkaita. Pitkillä ehdokkailla ei ole erillisiä pitkiä parikontrolleja; ei siis kausaalista pitkän aikavälin oppimisvertailua. Jos ehdokkaita ei riitä, osa jätetään ajamatta. Kaikki kokeet itsenäisiä, ei käyttöönottoa L1:ssä.

## Aika ja resurssit
80 × 1200 + 5 × 6000 = 126000 kierrosta eli 50,4 biljoonaa synapsien peruspäivitystä. NC07:n mitattu koko sarja 10659 s; NC06:n 112 s/1200 ja 520 s/6000 antavat NC08:lle noin 3 h 13 min ennen lisäkuormaa. Arvio 3,5–4,5 h, ei mitattu. Lyhyen ajon aikaraja 240 s, pitkän 900 s, käännös + CPU-testit 180 s. 80×4 min + 5×15 min + 11 min = 6 h 46 min ajoaikabudjetti. Lopullinen pakkaus ja mahdollinen ajurijumi voivat ylittää budjetin. Kokonaisgain 2.430–2.458, 8x neurokemia, 2M neuronia, 400M synapsia, 20 kanavaa, 2000 aluetta. Guard tarkistaa saturaation ja aktiivisuuden >0.05 joka 100 kierros. Ei laitteistomuutoksia.

## Varmennus ja rajoitukset
Kaikki NC07-tiedostot säilytetty sellaisinaan; lisätty NC07:n todellinen tulos-ZIP tutkimushistoriaan. NC04–NC08 CPU-itsetestit, OpenCL-kernelin Clang-syntaksi, C++-syntaksi väliaikaisilla OpenCL-tyyppijulistuksilla, Python/Bash-syntaksi, testisuunnitelman laskenta sekä NC07:n todellisen vertailulokin pohjalta tehty parserifixture (lisätty uuden lokikentän nolla) tarkistettu. Todellista OpenCL SDK -käännöstä, linkitystä ja GPU-ajoa ei voitu tehdä täällä. NC08:n uusien haarojen numeerinen toiminta ja vakaus sekä automaattinen valinta on varmistettava BC-250:llä. Kaikki uudet kertoimet kokeellisia. Ei väitettä tietoisuudesta tai tunteista.
