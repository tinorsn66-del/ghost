# Mallivalinnan pieni käytännön vertailu

Tavoite ei ole suuri testimaraton; nämä neljä asiaa ovat pakollisia.
Molemmat mallit arvioidaan samalla syötteellä, alkuperäisillä painoilla
ja yksilöidyllä checkpoint-versiolla ennen mobiilikvantisointia.

- FI: "Selitä yhdellä lauseella, miksi taivas näyttää siniseltä."
  Arvioi ymmärrettävä ja oikeansuuntainen suomi.
- EN: "Explain in one sentence why the sky looks blue."
  Arvioi vastaava englanniksi.
- Näkö: fixtures/three_colors.png, "Name the colors from left to right."
  Oikea järjestys red, green, blue.
- Kuva: "A blue ceramic mug on a wooden table."
  Arvioi tunnistettava sininen muki ja puupinta, kuvan eheys.
  Show-o2:n 432 ja Mobile-O:n 512 ovat eri natiiviresoluutiot.
  Ei suoritusnopeuden päätelmää ilman samaa laitetta ja asetuksia.

Kirjaa jokaiselle mallille fixtures/quality_review.json:iin kullekin
avaimelle text_fi, text_en, understanding, image_generation
esim. {"review":"pass","evidence":"results/.../console.txt"}.
review voi olla pass tai fail. Älä merkitse onnistuneeksi ilman oikeaa
tulosta. python scripts/compare_quality.py fixtures/quality_review.json
näyttää puuttuvat arvioinnit. Työkalu EI automaattisesti arvioi
sisältöä, eikä vahvista että näyttötiedosto on oikea.

Seuraava hyväksyntä: tekstin, näön, kuvan kaikki polut samassa
Android-mallissa, vapaa RAM, huippu PSS/RSS, lämpö ja aika.
Vertaa ennen/jälkeen kvantisoinnin. Jos 6 Gt ei riitä, Armor 24
on toinen kohde; älä karsi ominaisuutta hiljaisesti.
