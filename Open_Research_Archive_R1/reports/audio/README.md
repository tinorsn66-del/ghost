# Micro Ghost: verified neuron-spike sonifications / varmennetut impulssiäänet

Tämä osajulkaisu sisältää kuuden tutkimussarjan **kaikki 1 261 paikallista WAV-tallennetta**, alkuperäiset WAV-tavut muuttumattomana häviöttömissä ZIP-tiedostoissa. Mukana on jokaista WAV:ta vastaava alkuperäisestä simulaatiosta irrotettu 100 neuronia kuvaava 16 tavun little-endian bittimaski/tikki. Ei puhetta, musiikkia, henkilökohtaista ääntä eikä ääniefektejä. Kaikki ääninäytteet tarkistettiin pikseli- tai tehtävätunnisteesta riippumatta simulaation mitattuja impulssimaskeja ja dokumentoitua muunnosta vasten. WAV-tiedostoissa on vain 44-tavuinen PCM-otsake ja tarkistetut PCM-näytteet, ei metatietoja tai lisädatalohkoja.

| Tutkimus | WAV |
|---|---:|
| NSL-R1 | 90 |
| NSR-R1 | 84 |
| NSA-R1 | 128 |
| NCA-R1 | 204 |
| NSB-R1 | 280 |
| NSP–NSI-R1 | 475 |
| **Yhteensä** | **1261** |

Toistotaajuus 24 kHz, 20 ms per simulaatiotikki. Tämä on kuunneltavaksi valittu aikaskaala, ei biologisen aika-askeleen mittaus. Useimmissa tallenteissa impulssien määrä ohjaa 1 tai 24 näytteen pulssin amplitudia; stereo jakaa neuronit 0–49 ja 50–99. NSL:n neuronitaajuusversioissa todellinen mitattu impulssi laukaisee määritellyn lyhyen sinimuotoisen 220+7i Hz esityksen, jossa i on neuronin indeksi. Näitä synteettisiä mittausdatakoodauksia ei tule tulkita biologiseksi EEG:ksi, puheeksi tai kielen oppimiseksi.

`INDEX.csv`: tiedostokohtainen alkuperäinen tieteellisen bittimaskin sijainti tutkimuspuussa (suhteellinen polku), offset, kanavat, tikit, muunnos, impulssimäärä, WAV:n sekä mukana olevan maskiviipaleen SHA-256. Jokainen ZIP sisältää myös oman indeksinsä, alkuperäiset WAV-tavut ja täsmälleen kyseisten aikajaksojen maskit. `WITHHELD.csv` on tyhjä (ei hylättyjä tallenteita). ZIP CRC -tarkistus onnistui kaikille. `verify_audio.py` dokumentoi riippumattoman tarkistuksen: alkuperäiseen tutkimuspuuhun ei kirjoiteta.

## English

All 1,261 original WAV recordings in the six listed Micro Ghost studies are included unchanged in losslessly compressed ZIP archives, with the exact source mask windows and SHA-256 values. Every PCM sample was independently compared to the documented mapping of actual simulated neuron spike masks. Files contain only canonical PCM headers and validated samples, no microphone recordings, speech, music, private metadata or appended payloads. Audio playback is 24kHz, 20 ms/tick, not a measured biological time step. Mono/stereo impulse-count mappings and NSL neuron-frequency representations are explicitly documented. These sonifications provide no evidence of language learning or biological neural activity. Each ZIP archive passed CRC verification. No source study files were modified.
