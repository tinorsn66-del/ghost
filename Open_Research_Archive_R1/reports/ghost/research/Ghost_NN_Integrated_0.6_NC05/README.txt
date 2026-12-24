GHOST NN INTEGRATED 0.1 – kokeellinen kehityspaketti
==================================================
Pohja: käyttäjän lähettämä neural_test_16(2).cpp. Alkuperäinen on mukana
nimellä reference_test16.cpp. Ei muuta Ghostin asennusta, ajureita, CU:ita,
käyttöoikeuksia tai muistia. Ei asenneta L1:een automaattisesti.

Käyttö Bazziten bc250-rusticl-kontissa:
  ./run.sh 19 600 2.45 free
Kääntää C++17/OpenCL-koodin ja ajaa kaksi vertailua samalla satunnaissiemenellä.
Lokit löytyvät paketin logs/ -kansiosta. Lähetä molemmat lokit.

Vaiheet (ajetaan erikseen ja hyväksytään vasta analyysin perusteella):
  19: clamp vs soft; tanh koko tilapäivitykselle, samat painot.
  20: homeo; tanh + neuronikohtainen hidas gain-säätely.
  21: flow; homeo + paikallisen takaisinkytkentäenergian kokeellinen säätely.
      Ei alkuperäisen Flow Control -julkaisun täsmällinen toisinto.
  22: ei; homeo + 80/20 aktivoiva/estävä ryhmä, ei-negatiiviset
      presynaptiset signaalit. Painojen merkit määräytyvät lähtöneuronista.
      Tämä muuttaa dynamiikkaa, joten gain 2.45 ei välttämättä ole sopiva.
      Käyttää homeo-ohjainta, ei flow-tilaa; flow ei ole vielä hyväksytty.
  23: learn; ei + FP16-eligibility trace per synapsi + synteettinen
      positiivinen/negatiivinen palkkiosignaali, stokastinen FP16-pyöristys.
      Reward=0: painoja ei muuteta; trace päivittyy silti. Tämä ei ole
      valmis neurokemia, vaan kolmen tekijän oppimisen ensimmäinen prototyyppi.
      Palkkiosignaalit tulevat kokeen ajastuksesta, eivät Ghostin arvioinnista.

Esimerkkejä vasta kun edellinen vaihe on analysoitu:
  ./run.sh 20 1200 2.45 free
  ./run.sh 21 1200 2.45 free
  ./run.sh 22 1200 2.45 free
  ./run.sh 23 600 2.45 probe
Voit myös ajaa yksittäisen tilan: clamp, soft, homeo, flow, ei tai learn.
free = 8 alkuärsykkeen jälkeen ei ulkoista syötettä eikä palkkiota.
probe = kaksi 8 kierroksen pulssia eri 128 neuronin ryhmiin, ja learn-tilassa
niitä seuraavat 16 kierroksen palkkioikkunat. Probe ei mittaa hyödyllistä
oppimista eikä yleistämistä; tarvitaan erillinen opittu tehtävä ja kontrollit.
600 kierrosta on seulonta, ei vakaustodiste (vrt. Testi 18).
Pidemmän vertailun saa esim. ./run.sh soft 6000 2.45 free.

Perusta: 2 000 000 neuronia, 200 tulosynapsia/neuron, 400 000 000 synapsia,
8 lohkoa, WG256, FP32 tilat ja FP16 painot, siemen 250.
Laskentapuskurit ilman traceja: 2 440 000 000 tavua (~2.27 GiB).
Learn-tilassa 800 000 000 tavua lisää (~3.02 GiB yhteensä).
Nämä eivät ole koko laitteen VRAM-käytön mittauksia; ajuri ja host lisäävät
muistitarvetta. Learn-tilassa suorituskyky ei ole vielä tiedossa.

Mittarit: mean abs activity, aktiivisia (|x|>0.01), saturaatio (|x|>=0.999),
RMS per-step change, gain-jakauman min/max/keskiarvo, syöteryhmien vaste,
otospainojen muutos, laskentanopeus. CPU-otantavertailu 8 kierrosta, 128
neuronia ja 25 600 synapsia; ei koko verkon laskennan täydellinen verifiointi.
SAMPLE PASS kertoo vain numeerisesta tarkastuksesta, ei vakaudesta eikä
oppimisesta. Gainin tavoite, rajat ja muut parametrit ovat alustavia.
Kontrolleri voi myös epäonnistua tai aiheuttaa värähtelyä. Tämä ei ole
biologinen hermosto eikä osoitus tietoisuudesta.

Tarkistus tässä ympäristössä: OpenCL-kernelien syntaksi clangilla ja
run.sh:n syntaksi bashilla. BC-250/OpenCL-ajolla ei ole vielä testattu.
