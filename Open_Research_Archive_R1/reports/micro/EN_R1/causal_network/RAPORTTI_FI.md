# EN-R1: todellisen verkon ainekohtainen kausaalinen laukaisukartoitus

## Asetelma
Paikallinen Bazzite, erillinen kopio EN-R1:n jo validoidusta integroidusta ytimestä ja kolmesta lähdemoduulista. Kaikki 360 yhden lisämekanismin tapausta: 15 uutta endogeenista lähdettä, kuusi siemenparia, native/locked lähtötila ja lukittu/oppiva jatko. 192 tapauksessa havaittiin lisäaineen ensimmäinen todellinen positiivinen hyväksytty kenttälisäys 10 000 neutraalin tikin aikana; 168 tapauksessa ei. Jokainen havaittu ensimmäinen tapahtuma toistettiin alkuperäisestä tilasta sen täsmälliseen absoluuttiseen tikkiin ja lähteeseen. Ei aiempaa hyväksyttyä annosta. Ennen tapahtumaa täydellinen native v4 + ENState tallennettu, kloonattu jokaiseen erilliseen yhden tikin estokokeeseen. Kaikissa 192 tapauksessa sham toisti arkistoidun pyydetyn ja hyväksytyn annoksen FP32-arvon bittitarkasti; havaintolaitteen poiskytkeminen tuotti saman täydellisen native+EN-tilan. 192 pre.en-tiedoston hash ja kanavamaski tarkistettu sekä native checkpointin lukeminen validoitu.

611 kausaalista vastinkoetta. Ei ulkoista syöttöä, kemiallista annosta, tehtäväpalkkiota tai vastausta. Ei suoraa pyydetyn annoksen nollausta: muutettiin vain valitun lähdemoduulin yksittäistä paikallista syötettä tai erikseen merkittyä sisäistä historiatilaa. Neuronin oma impulssi, 100 native solutilaa ja 9900 paino/kelpoisuusjälkeä säilyivät samassa tikissä täsmälleen shamin kanssa kaikissa 611 kokeessa; moduulin kenttälisäys ja ENState voivat muuttua. Eston vaikutus myöhempiin tikkeihin, koko verkon sähköiseen dynamiikkaan tai tehtäviin ei sisälly yhden tikin testiin. Varsinaisia EN-R1:n alkuperäisiä tuloksia tai lähteitä ei muutettu. Ensimmäinen käännös epäonnistui paikallisen symbolin nimiristiriidasta; korjattu ennen smoke-testiä, epäonnistunut loki säilytetty.

## Todetut laukaisuehdot
Luku n/24 = kuinka monessa koko lähtötilapaneelin tapauksessa näkyi luonnollinen positiivinen eritys. Estokoe tehtiin kaikille n tapaukselle. Syötteen poistaminen tarkoittaa moduulille välitetyn paikallisen arvon muuttamista, ei neuronin impulssin, reseptorin tai kentän poistamista.

| Aine | Havaittu n/24 | Kausaalinen tulos |
|---|---:|---|
| GLY |18|Moduulille menevä impulssi pois: 18/18 eritystä poistui; itse neuroni laukeaa edelleen.|
| ADO |24|Pelkkä impulssi pois: 0/24 vaikutusta. Na-portin energiantarve pois: 12/24 annosta poistui. Dendriittitarve pois: 12/24 annosta poistui; kaikki nykyiset energian tarvekomponentit pois: 24/24.|
| 5HT |16|Impulssi pois 16/16; oman kentän palautteen poistolla ei tässä ensimmäisessä tapahtumassa vaikutusta (kenttä ei vielä aktivoinut estävää termiä).|
| END |5|Impulssi tai Ca pois 5/5, myös historian erillinen poistaminen 5/5. Adaptaatiosyöte pois pienensi annosta 5/5.|
| AEA |2|Ca pois 2/2; dendriittisyöte pois pienensi molempien annosta muttei poistanut (Ca-muutoskomponentti säilyi). Kaikki Ca+dendriittisyöte pois 2/2.|
| ENK |9|Impulssi tai Ca pois 9/9. Historiatilan poisto pienensi 4/9, ei nollannut. Adaptaatio pois suurensi 9/9.|
| OXT |4|Impulssi tai Ca pois 4/4, historia pois 4/4. Nykyinen dendriittisyöte pois pienensi 4/4, varastoitunut priming mahdollisti annoksen.|
| AVP |9|Impulssi tai Ca pois 9/9. Rate pois poisti 4/9, pienensi yhteensä 5/9. Oma palautemodulaatio pois suurensi annosta 9/9; historiapoisto vaikutti osittain.|
| PRL |24|Alueellinen nykyaktiivisuus pois 24/24. DA-palautteen aistiminen pois **lisäsi** annosta 24/24 ilman DA-kentän muutosta. Aiemman drive-tilan poisto ei muuttanut ensimmäistä annosta.|
| SP |9|Impulssi, Ca tai nykyinen dendriittisyöte pois kukin 9/9; historiapoisto ei muuttanut annosta.|
| DYN |6|Impulssi tai Ca pois 6/6, historia pois 6/6; rate pois pienensi 6/6, poisti 2/6.|
| EPI |12|Impulssi pois 12/12. Ensiannokset vain 1–3 FP32-askelta; tuotanto on NE-varannosta muunnettu proxy.|
| CORT |24|Nykyinen alueellinen tarve pois poisti 22/24, kahdessa aiempi suodatin/pyöristys säilytti annoksen. Hitaan demand/drive-historian poisto 12/24; oman palautteen aistiminen pois suurensi 2/24. Ensiannokset noin yksittäinen FP32-askel.|
| ORX |6|Impulssi tai Ca pois 6/6, historia pois 6/6. Dendriitti pois pienensi 6/6, adaptaatio pois suurensi 6/6.|
| MEL |24|Sisäisen vaiheen asetus päivään tai erillinen recent_activity/mel_drive-historian poisto 24/24. Aistisyöte pois ei muuttanut mitään (neutraalissa syöte0); aktiivisuussyöte pois suurensi 12/24. Ensiannokset 1–2 FP32-askelta.|

ADO:n tulos on erityisen tärkeä: sähköinen impulssi ei ole välttämätön nykyisen energiankulutukseen sidotun ADO-tuotannon ehto. Muissa lähteissä erotetaan varaston valmistus, laukaisijan havaitseminen ja jo tuotetun aineen vapautuminen. Peptidien ensimmäisissä tapahtumissa tuotanto voi olla nolla mutta hyväksytty eritys positiivinen jo olemassa olevasta varannosta; tästä ei päätellä puuttuvaa tuotantoa. PRL:n ensimmäinen annos vapautuu varatusta tuotteesta eikä edellytä uutta synteesiä samalla tikillä. CORT/MEL:n ensiannosten aritmeettinen nollautuminen tulkitaan varovasti: voi olla kentän ulp-tason pyöristymistä. Kokeet vahvistavat ohjelmoidun porttifunktion todellisen paikallisen syöteriippuvuuden tässä tilassa, eivät biologista kausaalimekanismia ihmisessä tai käyttäytymisen merkitystä.

## Havaittu lähdekartta (kaikki 20)
Lähdekartta source_map_all20.csv yhdistää 15 lisäkanavan alkuperäisen 10k yhden mekanismin source_events-aineiston ja viiden alkuperäisen aineen native-sham 100k aineiston ilman saman native lähteen 15-kertaista laskentaa. Lähteen ID 0–99 = neuroni; 100–129 = alueellinen endokriininen analogia, ei uusi neuroni. Todistetusti havaittujen lähde-ID:iden määrä: GLU47, GABA19, ACh8, DA9, NE8; GLY19, ADO100, 5HT10, END6, AEA2, ENK8, OXT7, AVP9, PRL30 aluetta, SP7, DYN12, EPI8, CORT30 aluetta, ORX7, MEL30 aluetta. Nämä ovat toteutuneita lähteitä, eivät kaikkia hypoteettisesti ilmentäviä soluja; vähäiset AEA-havainnot ja puuttuvat ensimmäiset tapahtumat säilytetään näkyvinä. Natiivien ja lisälähteiden tapahtumamääriä tai massoja ei saa verrata suoraan eri horisonttien ja massamääritelmien vuoksi. Alkuperäisten viiden source_mass on paikallinen varantovähennys; lisäaineille kentän hyväksytty määrä. 
Kaikille 20 kanavalle siis löytyi vähintään yksi todellinen endogeeninen lähde tässä yhdistetyssä aineistossa, mutta ei kaikissa yksittäisissä neuroverkkotiloissa. Tämä ei tarkoita 20 toimivan samanaikaisesti jokaisessa tilassa tai biologisen mallin oikeaksi todistamista.

## Johtopäätös
Integroitu lisälähdemalli ei pelkästään ilmoita olemassa olevaa kanavaa: sen ensimmäiset vapautumiset ovat aidosti riippuvaisia määritellyistä paikallisista impulsseista, kalsiumista, energiantarpeesta, dendriittitilasta tai alueellisesta historiasta. Lähdeportin kausaalinen osoitus ei kuitenkaan vielä kerro, parantaako kyseinen aine toimintaa, oppimista, muistia tai koettua tilaa. Ei P4–P6 tai tuotantohyväksyntä. Lähteiden jatkuva hiljainen/fysiologinen vaikutus ja kentän massatase tutkittava erillisissä ajosarjoissa.

Raw: registry.csv (kaikki360 ja no-event), jobs.tsv (192 replay), logs/case/pre.bin+pre.en/causal.csv/replayed-first-before.csv, summary.json, source_map_all20.csv ja EN_kausaalikartta.svg. Tarkat syöteohjaukset engine/en_model.c+probe.h, copied modules, build/run/summarize/visual/verify_sidecars. Ei ulkoista kemiallista annosta yhdessäkään koeajossa.
