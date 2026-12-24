# NCIS-R2 — lukittu tutkimusasetelma

Bazzite, erillinen tutkimushaara, ei EN-R1:n eikä NCIS-R1:n muokkausta. Ensisijainen vertailu alkaa samoista NCIS-R1:n alkuperäisistä R5 v4-tiloista. Uusi 15-kanavainen ENState alustetaan EN-R1:n omalla en_init-rutiinilla; tämä on uusi tilakomponentti, ei opittujen painojen nollaus. Alkuperäiset 5 lähdettä, 100/9900/800/20/30, STOP, native-oppimissääntö, FP32 ja P4–P6 pidetään. EN:n mallin mekanismit, ADO-katto, CORT-takaisinkytkentä ja lähde-ID-järjestys pidetään muuttumattomana.

## Erilliset koehaarat
- `single`: R1 kaikki 6 888 tapausta ja alkuperäiset pitkät/retention-otokset, 0/0.25/0.5/1/2/5/10×.
- `pairs`: R1 kaikki 190 samanaikaista +380 järjestyksellistä paria, L1/16, alkuperäinen 1×, kaikki 24 tila/mode-kontekstia, yhteinen 2L-altistusaika ja alkuperäiset pitkät otokset. Myöhäiset/varhaiset singleton-kontrollit. Muiden paritasojen laajennus ei kuulu R1:n alkuperäiseen koegridiin; mahdollinen lisäotos merkitään erikseen.
- `receptor`: alkuperäinen virtuaalinen DA/5HT-kohdevaikutuksen vaimennus ja erillinen lähde-esto, 0/10/25/50/75/100%, alkuperäiset aikataulut. Ei väitettä ihmisen lääkityksestä, reseptorialatyypeistä tai PK/PD:stä.
- `da_trace`: alkuperäinen 12 lähtötilaa ×2 oppimistilaa, neutraali ja tehtäväkontrolli, EN-ketjujen ja DA:n lähde-, dendriitti-, kynnys- ja reseptorijäljitys, samasta tilasta akuutit estot.
- `mechanism`: alkuperäinen paikallinen reseptori-/pari-/annosruudukko, eristetyn DA-neuronin annostelut, täyden verkon valikoidut mekanistiset varmennukset. Eristetyn solun analogia ei ole koko verkko.
- `recovery`: sama nimellisannos eri aikajakoihin; täsmäytetty C16, bolus, toistuva, pitkä ja lopetus. Todellista hyväksyttyä annosta ei oleteta samaksi. Pitkät valikoidut kokeet ja tilan palautumisen testit.

## Laadunvarmennus
Alkuperäisten 104676 tiedoston SHA256 ennen/jälkeen. Varmista alkuperäiseen runkoon nähden natiivi observer/sham-pariteetti; EN on eri hypoteesi eikä sen odoteta olevan natiivin kanssa bitilleen sama. ENState ja v4 core tallennetaan samalta tikiltä; bitintarkka palautus ja lukittujen painojen/kelpoisuuden säilyminen testataan. Merkitse kattavuus todellisina ajetun ruudukon solumäärinä, ei suunniteltuna määränä. Ei hyväksymisrajojen optimointia tulosten perusteella. Ei uusia mekanismeja. Epäonnistuneet ja kesken jääneet kokeet säilytetään.

## Tulkinta
Annokset ovat mallin dimensiottomia pitoisuuslisäyksiä, 1×=0.01/alue/annostelutikki. Ulkoisen annoksen nimellinen, hyväksytty, hylätty ja endogeenisen natiivin varantovähennys, kenttään hyväksytty sekä uusi EN pyydetty/hyväksytty erotellaan. Alueiden summa Δkenttä = hyväksytyt ulkoiset lisäykset + native hyväksytty + EN hyväksytty + diffuusio + perustasovaimennus (+ pyöristysjäännös). EN en_begin mittaa kentän ensimmäisen annoksen jälkeen: lähtökenttä on mitattava ennen annosta. EN native source_mass on varantovähennys, ei yksittäiselle lähteelle hyväksytty kenttämassa. Positiivinen palautekorrelaatio ei osoita kausaalista silmukkaa; kausaalimerkintä vain samasta täydestä tilasta tehdylle kontrolloidulle interventiolle, koeikkuna ja muuttuja ilmoittaen. Eri historiat eivät eristä pelkkää aktiivisuutta. Matriisi I = AB − A samalla ajoituksella − B samalla ajoituksella + sham. Ei ihmisen tunteiden tai biologisten molekyylimäärien tulkintaa. P4–P6 ennallaan, ei tuotantohyväksyntää.
