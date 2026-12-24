# Ghost Micro Lab – BN09 R12: palikkatesti 01

## Tavoite

Selvitetään, syntyykö samassa BN09-hermoverkossa kokemuksesta oppimista,
epäonnistumisen jälkeen uuden toimintavaihtoehdon valitsemista ja rohkaisun
hyödyntämistä. Neurokemia on keskeinen säädin. Ei erillistä päätöksentekijää,
kielimallia, valmista ongelmanratkaisijaa tai valmiiksi opetettuja painoja.
Pelkkä piikkitoiminta tai kemiallinen palaute ei osoita tietoisuutta, iloa
tai vapaata tahtoa.

## Ajo

Pura kansio omaan Ghost_Micro_Lab/BioNeuron-hakemistoon. Kehityskontissa:

    cd ~/Ghost_Micro_Lab/BioNeuron/BN09_R12
    bash run.sh

Tarvitaan Zig (zig cc) tai GCC, bash ja C-kirjasto. BN_CPU=3 bash run.sh
valitsee CPU:n, jos taskset on käytettävissä. BN_SHORT=1 bash run.sh ajaa
kahden siemenen teknisen pikatestin; se ei voi läpäistä päätestiä.

Jokainen ajo tekee uuden logs/R12-...-hakemiston. Valinnainen tarkistus
Python 3:lla ilman lisäpaketteja: python3 audit.py logs/R12-HAKEMISTO.
Valitse ajon lopussa tulostuva oikea hakemisto. Tee tavallinen ajo ensin.
Tämä paketti ei muuta Ghostin varsinaista verkkoa tai aiempia R01–R11-versioita.

## Ympäristö ja hermoverkko

100 BN09-neuronia, 9900 suunnattua uniikkia synapsipaikkaa, 8 dendriittihaaraa
ja 20 kemiallista kanavaa, 30 kemiallista aluetta. FP32/FTZ. Neuronin,
reseptorien, porttien, homeostaasin, vapauttamisen, diffuusion ja hajoamisen
yhtälöt säilyvät R11:stä. Rakennettu ainoastaan rajattu 2D-pikselitesti,
ei fyysinen 3D-simulaattori.

Kolme palikkaa ovat 3×3-ruudukon yhtä suuria muotoja:

    .#.   #.#   ###
    ###   .#.   .#.
    .#.   #.#   .#.

Ympäristö näyttää palikan ja kaikki kolme aukkoa neljänä erillisenä 3×3-näkymänä.
Neuronit 0–35 saavat pikselisyötteet. Neuronit 36–39 saavat yleisen
törmäyssignaalin epäonnistumisesta. 40–59 ovat välineuroneja. 60–99 ovat
neljä kymmenen neuronin toimintoryhmää (aukot 0/1/2 ja STOP).
Oikea aukko tarkistetaan ympäristössä pikselimaskien sopivuudesta, ei NN:ssä.
Neuronit eivät saa muodon nimeä, oikeaa aukkonumeroa tai sovituslippua.
Aistiryhmät on esipiirretty ja toimintoryhmien yhteydet alustetaan
satunnaisesti samantapaisilla jakaumilla ilman oikeiden parien tietoa.

Verkon valinta luetaan 36 tikin piikkimääristä. Eniten piikkejä antava ryhmä
voittaa, kun piikkejä on ainakin kaksi ja voittaja on yksikäsitteinen.
Tasapeli tai liian vähäinen aktiivisuus tarkoittaa odottamista. Neljäs ryhmä
voi lopettaa episodin. Epäonnistuminen ei kutsu uutta toimintoa suoraan:
sama tehtävä jatkuu, verkolla on mahdollisuus odottaa, lopettaa, yrittää uudelleen
tai vaihtaa aukkoa. Päätösikkunoiden välinen hermo- ja kemiatila säilyy.
Ympäristö päättää episodin onnistumisesta tai STOP-valinnasta,
viimeistään viiden päätösikkunan jälkeen. Ulkoiset rajat eivät ole oma tahto.
Satunnainen, tavoitetta tuntematon toimintoryhmien lisäsyöte on mukana myös
arvioinnissa; se voi tuottaa valintojen vaihtelua ilman oppimista.

## Neurokemia

Tarkoituksella kokeellinen hypoteesi, ei ihmisaivojen tai tunnekokemuksen
täydellinen malli. Kaikki 20 kanavaa ovat mukana BN09:n omissa
solu- ja kenttäyhtälöissä.
- Onnistuminen: ympäristön yhteinen DA +0.30 ja END +0.10 perustasosta
  16 tikin palautejaksolla.
- Törmäys: DA -0.18 ensimmäiset 8 tikkiä sekä sama kosketusärsyke.
- Rohkaisu: epäonnistumisen jälkimmäiset 8 tikkiä OXT +0.14 ja NE +0.08
  perustasosta, ei oikeaa suuntaa eikä onnistumisen DA-signaalin korvaamista.

R12:n kokeellinen oppimissääntö pidentää synapsin paikallista kelpoisuusjälkeä
(.94 -> .985; kertoimet myös muutettu) ja säätelee sen vahvistumista
dopamiinipoikkeamalla, DA-reseptorilla ja BN09:n kemiallisella
plastisuusmodulaatiolla. DA-poikkeamalle on ±0.045 kuollut alue.
Tämä on tarkoituksellinen uusi hypoteesi, ei matemaattisesti sama kuin R11.
Vaikka jälki on synapsikohtainen, DA-signaali levitetään koko kenttään;
testi ei vielä eristä juuri onnistumiseen johtanutta reittiä. Myös verkon oma DA
voi vaikuttaa painoihin. R11-sääntö on säilytetty viidenneksi vertailuksi.

## Testiasetelma

Kuusi kiinteää siementä, 108 harjoitusepisodia/siemen/haara;
36 arviointiepisodia/siemen. Harjoituksissa käytetään kolmea
aukkojen järjestystä ja arvioinnissa kolmea sellaista järjestystä,
joita harjoituksissa ei käytetty. Muotojen sijainnit ovat tasapainotettuja;
arviointiin lisätään pientä aisti-intensiteetin vaihtelua.
Sama lähtötila ja harjoitussarja saman siemenen haaroille.
Episodien välissä sähköinen hetkellinen tila ja kemiallinen kenttä
nollataan; harjoittelu säilyttää painot, reseptorit ja hitaat kynnykset.
Harjoittelun ulkopuolisessa arvioinnissa nämä opitut parametrit siirretään
aina alkuperäiseen hetkelliseen tilaan, ja synaptinen oppiminen lukitaan.
Arviointi ei saa palkintoa tai rohkaisua, mutta törmäyksen aistipalaute säilyy.
Lisäarvioinnissa siirretään ainoastaan painot.

Haarat:
1. cheer: R12-sääntö + oikea palaute + rohkaisu.
2. no_cheer: R12-sääntö + oikea palaute ilman rohkaisua.
3. sham: R12-sääntö + cheer-haaran toteutuneiden DA/rohkaisuprofiilien
   sekoitettu tapahtumajono. Jos haaran yritysmäärä poikkeaa, jonoa käytetään
   kiertäen tai osittain; siis palautteiden kokonaismäärä tai jakauma ei ole
   välttämättä tarkalleen sama. Vertailu on suuntaa antava.
4. locked: synaptinen oppiminen estetty, oikea palaute ja rohkaisu.
   Reseptoriadaptaatio ja homeostaasi jatkuvat. Painot pysyvät samoina.
5. r11_rule: alkuperäinen jatkuva R11-plastisuus, oikea palaute ja rohkaisu.

Päämittari: ensimmäinen varsinainen aukkoyritys sopii / kaikki episodit.
STOP, loputon odotus ja ensimmäinen väärä aukko ovat epäonnistumisia tässä
mittarissa. Toissijainen mittari: mikä tahansa sopiva yritys ennen episodin
päättymistä. Se voi parantua pelkällä kokeilemisella.
Ennalta määrätyt pääportit: ensiyritys >=65 %, lopullinen sovitus >=75 %,
ensiyrityksen ero lähtötilaan ja kumpaankin sham- ja locked-kontrolliin
>=15 prosenttiyksikköä, jokainen muoto >=50 %, vähintään 4/6 siementä
voittaa molemmat kontrollit >=10 prosenttiyksiköllä. Portteja ei muutettu
tulosten perusteella. Ne ovat kokeellisia hyväksymisrajoja, eivät
tilastollinen todistus yleisestä älykkyydestä.

Sinnikkyyden mittari: seuraava aukkoyritys ennen episodin päättymistä,
kun väärän yrityksen jälkeen jäi ainakin yksi päätösikkuna. Toisen aukon
valitseminen erotellaan saman virheen toistamisesta. Nämä määrät ovat
kuvailevia; eri haarojen epäonnistumisten määrä/jakauma eroaa, eikä mittari
yksin erota sisäistä motivaatiota sattumasta.

## Todellinen tulos (GCC, paikallinen vertailuajo, 21.12.2026)

| Haara | Ensiyritys | Mikä tahansa sovitus | STOP / 216 |
|---|---:|---:|---:|
| lähtötila | 51/216 (23.61 %) | 104/216 (48.15 %) | 102 |
| cheer | 55/216 (25.46 %) | 87/216 (40.28 %) | 114 |
| no_cheer | 53/216 (24.54 %) | 88/216 (40.74 %) | 115 |
| sham | 56/216 (25.93 %) | 97/216 (44.91 %) | 108 |
| locked | 58/216 (26.85 %) | 106/216 (49.07 %) | 102 |
| r11_rule | 16/216 (7.41 %) | 19/216 (8.80 %) | 121 |

PRIMARY NOT DEMONSTRATED: 0/6 siementä läpäisi kontrollieron. Uusi sääntö
vältti R11-säännön voimakkaan suorituskyvyn laskun tässä testissä, mutta
ei osoittanut kontrollit voittavaa oppimista. Vastakkaisilla DA-signaaleilla
identtisen aistihistorian jälkeen 7524/9900 painon arvoista erosi.
Rohkaisuhaaran 9034–9846 painoa muuttui per siemen, joten laaja plastisuus
on edelleen ongelma. Lukitussa haarassa painot pysyivät muuttumattomina.

Harjoituksen väärää yritystä seurannut uusi eri aukon yritys:
rohkaisu 270/477 = 56.60 %, ilman rohkaisua 279/497 = 56.14 %.
Arvioinnissa ilman palkintoa/rohkaisua eri aukkovalinta 69/154 = 44.81 %
ja 69/143 = 48.25 %. Ei selkeää osoitusta rohkaisun hyödystä.
STOP-valintaa esiintyi jo lähtöverkossa; se ei mittaa tietoista luovuttamista.
Muotojen sekoittaminen, ulkoinen motorinen vaihtelu ja liian laaja
painomuutos ovat keskeisiä seuraavan kokeen tutkimuskohteita.

Tekniset testit ja riippumaton CSV-tarkistus läpäistiin (5616 episodia).
Ei päätehtävän tieteellistä läpäisyä. Ajo palauttaa exit 0 myös silloin,
kun oppimista ei osoiteta; tekniikan virheet palauttavat virhekoodin.

## Seuraava ehdotus

Älä kasvata verkkoa ennen kuin mittaamme, miten kukin aistiärsyke
erottuu neuroneissa ja kuinka yksittäisten toimintoreittien jäljet syntyvät.
Tarkista, miksi STOP ja odottaminen voittavat. Selvitä paikallisen
kelpoisuusjäljen kohdistus ja kemiallisen signaalin ajoitus esimerkiksi
pienessä lähtöverkossa, säilyttäen kaikkien kanavien solufysiologia.
Uuteen kokeeseen erillinen kontrolli ilman satunnaista ulkoista
motorista lisäsyötettä. Ei muutoksia nykyiseen Ghostiin.

## Tiedostot

src/: omat BN09-ydintiedostot, kokeellinen BN_CREDIT-vaihtoehto ja blocks.c.
run.sh: käännös ja ajo. audit.py: valinnainen tapahtumalokin tarkistus.
reference_results/: toteutuneen paikallisen kokeen CSV ja teksti, ei koulutettuja
painoja. CSV action=-1 tarkoittaa odotusta, 0–2 aukkoa ja 3 STOP.
physical=+1 sopiva, -1 törmäys, 0 ei aukkoyritystä. chemical kertoo
ulkoisen palauteprofiilin, ei tarkkaa hetkellistä kemiallista pitoisuutta.
Zig/BC-250-ajo on vielä käyttäjän tehtävä; GCC-vertailu on tehty.
