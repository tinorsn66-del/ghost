# Android AI Engine R24.3

Pura Lataukset-kansioon. Aja Android_AI_Engine_R2-kansiossa omassa virtuaaliympäristössä.

    python -u ../Android_AI_Engine_R24_3/auto.py
    python -u ../Android_AI_Engine_R24_3/auto.py --install-only

Odota ennen asennusta, että edellinen työ valmistuu. Tarvitset alkuperäisen build/r24/Android_AI_Engine_R24.apk:n, build/r20/debug.keystoren, SDK:n ja puhelimen R20-mallit. Säilytä sovelluksen tiedot. Paketti ei sisällä painoja. Asennus käyttää adb install -r -päivitystä.

## Kokeile
Valitse ⋯ → Ask where to hold. Valinta avaa 3D-näkymän ja pyytää paikallista mallia valitsemaan kosketuskohdan. Oma SANA-muotokuva pysyy erillisenä still-kuvana. Kuutiosta vaihdat näkymää.

Kutsu näkyy violettina renkaana eleen loputtua. Pidä yhtä sormea renkaan sisällä vähintään 350 ms. Turkoosi väri kertoo otteesta. Vapauta sormi renkaan sisällä, jolloin kohta ja kesto välitetään mallille kerran ja merkitään keskustelumuistiin. Poistuminen renkaasta tai toinen sormi peruuttaa otteen. Dismiss invitation poistaa kutsun. Tavalliset napautukset muualla toimivat edelleen. Kutsun ajaksi viestipaneeli piilotetaan, puhekuplasta sen saa takaisin.

Malli voi antaa erillisellä rivillä HOLD: LEFT HAND, RIGHT HAND, LEFT FOREARM, RIGHT FOREARM, HEAD tai NONE (yksi vaihtoehto HOLD-etuliitteellä). MOVE-rivin vaihtoehdot ovat WAVE, NOD, SHAKE, TILT, BOW, LEFT, RIGHT ja STILL. Vapaa teksti ei aina tuota komentoa. Eleitä pyydetään keskustelun ja kosketuksen yhteydessä. Ei itsenäistä tausta-ajoa tai fyysistä puristusvoiman mittausta.

preview.png on geometrian havainnekuva. Malli on tyylitelty ja nivelten liike rajallinen. Testaa laitteella erityisesti kosketus, zoomaus, näppäimistö ja paluu taustalta. Java-logiikkatestit löytyvät tests-kansiosta.
