# Neural Repair R1 – hyväksyttyjen varmistettujen korjausten testipaketti

**Ei tuotantohyväksyntä.** Oppimisen P4 ei täyty. Tämä paketti on erillinen korjauskandidaatti, ei R4.2 eikä R17. Sen laskennan oletus on alkuperäinen OFF eikä R4.1:n dynaaminen fasilitaatio.

- `engine/src`: alkuperäinen R4.1 laboratoriomoottorin OFF-kopio. Vain `r15_causal_driver.c` muuttuu: semanttinen checkpoint-validaatio, 64-bittinen interventioaikaraja, uusi R4.1 v4 checkpoint ja lukijat vanhoille v1/v2. R15 learningin erillinen v2/header1 ei ole sama schema ja jätetään vanhaan lukijaan.
- `r16/src`: R16-erillinen oppija, vanha v3 palautuu uuteen v5/header2-formaattiin. `route_kernel.c` on R16:n tutkimusreittimaskin korjaus; ei korvaa `r16_kernel.c`:tä normaalissa R16-oppimisessa. Estetyn reitin uutta e/z-krediittiä ei muodosteta ja paino ei muutu eston aikana, vanha jälki vanhenee ilman nollausta. R15:n S1 on edelleen sähköinen interventio, ei tämä koe.
- `reporting`: korjatut analyysi-/mittauslähteet. `r15_chem_timing.c` on vanhan R15 tutkimusajurin korjauskopio, ei samasta checkpoint-muodosta riippumaton uusi ajuri. `dominance.c` on R4.1a:n diagnostiikka, korjattu lock-label. Käytä vastaavaa alkuperäistä ympäristöä ja diff-tiedostojen ohjeita; vanhat tutkimusmateriaalit säilyvät.
- `../branches`: kokeelliset erillisversiot, joissa on lähteet, patchit ja testit. Refraktaari/vaimenemis/homeostaasi/DA/EI/reseptorit/varanto/noise eivät kuulu hyväksyttyyn yhteiseen ytimeen. Hävikin kirjaus on validoitu valinnainen observer, suhteutettu varantovähennys erillinen ehdotus.

Paikalliset testit:
```
cd ~/Ghost_Micro_Lab/Neural_Repair_R1
bash integration/run_courses.sh "$PWD/accepted/engine/src" oma-ajo
bash integration/run_heldout.sh "$PWD/accepted/engine/src" oma-ajo
bash integration/run_continuity.sh "$PWD/accepted/engine/src" oma-ajo
```
Ajot kirjoittavat vain uusiin `integration/logs/oma-ajo-*`-kansioihin. Nämä eivät muuta alkuperäistä verkkoa eivätkä lataa opittuja checkpointteja kirjoitettaviksi. Integraatiotestien alkuperäisiin R15/R14 arkistoihin viittaavat polut edellyttävät alkuperäisen Ghost_Micro_Lab-hakemiston säilymistä. `integration/run_r16.sh` käyttää kiinteää lokinimeä, joten toista se erillisessä nimetyssä lokihakemistossa. Älä korvaa vanhoja tutkimuslokeja.
