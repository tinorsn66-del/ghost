# Recovery 5.1 – Sensory Bridge

Rajattu korjaus Recovery 5:n päälle. L1:n suorat näköhavaintokysymykset käyttävät nykyisen mobiiligatewayn tuoretta havaintoa ja sen alkuperää, eivät FinGPT:n arvauksia. Tuore tulkinta merkitään arvioksi, vanhentunut tai pysäytetty kamera ei anna vanhaa kuvaa nykyisenä. Ilman tulkitsinta ilmoitetaan sen puute, ja mahdolliset tuoreet kirkkaus-/muutosmittaukset näytetään erikseen. Kuvia ei lisätä keskustelulokiin. Tämä on rajattu havaintojen raportointireitti, ei yleinen visuaalinen päättely eikä GPU-neuroverkon semanttinen oppiminen. Muu vapaa keskustelu kulkee entiseen tapaan FinGPT:n kautta; ylimääräiset keskusteluroolit katkaistaan, mutta sisällöllisiä harhoja voi yhä esiintyä. Mobiili, STOP, tunnistautuminen, 16000 tokenin tavoite, muisti ja GPU-tiedostot säilyvät.

## Käynnistys
Pysäytä vanha ydin /exit tai Ctrl+C. Jätä KoboldCpp käyntiin. Pura uuteen kansioon ja käynnistä bc250-rusticl-kontissa:

```bash
cd ~/Lataukset/Ghost_Recovery51_Sensory_Bridge
bash run_live.sh --external-model --lang fi --trace-language --mobile --mobile-port 8788 --source "$HOME/Lataukset/Ghost_Recovery5_Evidence_Bridge/runs/live/ghost_test.db"
```
Seuraavalla kerralla jätä --source pois. Alkuperäinen DB jää koskemattomaksi. Sama Android-sovellus ja avain.

Näkömallia ei asenneta automaattisesti. Jos paikallisessa Ollamassa (127.0.0.1:11434) on jo yhteensopiva näkömalli, aseta GHOST_VISION_MODEL sen tarkkaan nimeen ennen käynnistystä. Esim. aiemmassa RC8:ssa käytetty qwen2.5vl:3b. Tarkista muisti ja kuormitus ennen oikean mallin ajamista. Ilman mallia näköhavainnon tilaraportti toimii mutta esinetunnistus ei. Testaa puhelimen kamera päällä: 'Mitä näet?' ja uudestaan kameran pysäytyksen jälkeen. Ei automaattista pilviyhteyttä.

21 kohdennettua testiä läpäisty; synteettinen media, simuloitu tulkitsija/GPU/FinGPT, oikea paikallinen SQLite ja mobiiligateway. Ei todellista laiteajoa, oikeaa kuvantunnistusta eikä koko regressiosarjaa. Katso TESTILOKI_RECOVERY51.txt.
