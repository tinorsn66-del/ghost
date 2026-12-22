# Ghost Unified Core 1.3.2 – muistirajojen korjaus

Pohja 1.3.1. Sammuta nykyinen Ghost /exit-komennolla ennen käynnistystä. Pura uuteen kansioon, käynnistä bc250-rusticl-kontissa `bash start_mobile.sh --media` (media on valinnainen). Käyttää alkuperäistä continuity_01-tallennusta ja koulutuspainoja, luo uuden ennen 1.3.2 varmuuskopion. Ei GPU:n uudelleenalustusta tai mallipainojen muutoksia. Varaa varmuuskopiolle ja checkpoint-kierrolle levytilaa.

## Muutokset
- 80 viestin RAM-/näyttöraja ja 40 keskusteluparin palautusraja korvattu noin 2 MiB:n tavubudjetilla; pysyvän tietokannan viestejä ei poisteta.
- Varsinainen muistihaku käy kaikki aikaisemmat käyttäjähavainnot läpi eikä vain viimeisiä 2000. Kahden osuman ja 600 merkin katkaisu poistettu. Vastauksen tavubudjetti 12 000; lisäosumista ilmoitetaan. Ei semanttinen haku.
- Sanastotarkistuksen 64 sanan ja L1:n tekstivihjeiden 32 sanan rajat poistettu. Vanhan kontekstirajapinnan 80 viestin raja poistettu, tavubudjetti säilytetty.
- Valinnaisen testiajan 86400 sekunnin yläraja poistettu; normaali ajo oli jo jatkuva.

## Jäljellä
Tämä ei toteuta vapaata neuraalista keskustelua, semanttista muistia, persoonallisuuden oppimista eikä GPU:lle sisällöllistä muistiedustusta. Kiinteitä varavastauksia ei poisteta ennen kuin tilalle on luotettava kielitoiminto. Vanhoissa käyttämättömissä rajapinnoissa ja sisäisissä algoritmeissa on edelleen muita rajoja. Käyttöoikeudet, STOP, syötteen koon rajat, jonot, aikakatkaisut, levysuoja ja lukitukset säilyvät. Ei uusia ulkoisia toimivaltuuksia.

## Testit
Python: test_memory132 (4), test_unified12 (4), test_route131 (2), test_bridge (3), yhteensä 13 läpäisty. Python-syntaksitarkistus. Ei fyysistä BC-250-/Android-testiä. GPU-lähdekoodia ei muutettu, jotta nykyisen checkpointin tunniste säilyy.
