# Micro Ghost: modern research series / moderni tutkimussarja

This is a curated research release, not a production neural core. Original experiment reports, implementation and available scientific tables are arranged by original study names. Unsuccessful and partly validated studies are deliberately retained. The architecture used here is computational: 100 neurons, 9,900 directed synaptic slots, 800 dendritic branches, 20 chemical channels and 30 regions where the relevant versions support these. Neurochemical quantities are simulation variables, not human doses or biological measurements.

Tämä on rajattu tutkimusjulkaisu, ei tuotantoydin. Alkuperäisten tutkimusten raportit, toteutus ja saatavilla olevat tieteelliset taulukot ovat tutkimuskohtaisissa kansioissa. Epäonnistuneet ja osittain varmennetut kokeet ovat mukana. Neurokemialliset muuttujat ovat simulaatiosuureita, eivät ihmisen lääkeannoksia tai biologisia mittauksia.

| Order | Study | Focus / tavoite | Research disposition / tutkimuksen tila |
|---:|---|---|---|
| 1 | GNCA_R1 | Causal tracing / kausaalinen jäljitys | Diagnostic tool / analyysityökalu |
| 2 | GNCA_R2_Internal_Dynamics | Recurrence / rekurrentti aktiivisuus | Mechanistic observations / mekanistisia havaintoja |
| 3 | GNCA_R3_Silent_Memory | Silent information / piilevä informaatio | Distinct hidden states; not semantic memory / piileviä tilaeroja, ei osoitettua sisältömuistia |
| 4 | GNCA_R4_Biological_Mechanisms | Precision and facilitation / tarkkuus ja fasilitaatio | Experimental / kokeellinen |
| 5 | GNCA_R4_1a_Causal_Dynamics_and_Saturation | Saturation / kyllästyminen | Diagnostic only / diagnostinen |
| 6 | Full_Neural_Source_Code_Audit_R1 | Code audit / lähdekoodin auditointi | Confirmed issues and candidate fixes / virheitä ja korjausehdotuksia |
| 7 | Neural_Repair_R1 | Repair / ohjelmistokorjaukset | Candidate, not overall production acceptance / korjauskandidaatti |
| 8 | Neural_Repair_R2 | Plasticity gain / plastisuuden vahvistus | Diagnostic / diagnostinen |
| 9 | Neural_Repair_R3 | Precision mapping / säätökartoitus | Incomplete stability solution / ei kattavaa vakausratkaisua |
| 10 | Neural_Repair_R4 | Functional credit / toiminnallinen synapsikrediitti | No production learning gate established / ei hyväksyttyä oppimisratkaisua |
| 11 | Neural_Repair_R5 | Event-driven chemical credit / tapahtumakohtainen neurokemiallinen krediitti | Experimental learning rules not accepted / kokeellista oppimista ei hyväksytty tuotantoon |
| 12 | Neural_Repair_R6 | Local regulation and memory / paikallinen säätely ja muisti | No accepted learning correction / ei hyväksyttyä oppimiskorjausta |
| 13 | NCIS_R1 | Chemical interaction / neurokemiallinen vuorovaikutus | Baseline diagnostics / vertailudiagnostiikka |
| 14 | EN_R1 | Endogenous chemistry / endogeeninen neurokemia | 20 mechanisms in experimental network; not production / 20 kokeellista mekanismia, ei tuotantohyväksyntää |
| 15 | NCIS_R2 | Chemical interaction replay / vuorovaikutuksen uusintakoe | History-dependent physiological effects / historiariippuvia fysiologisia vaikutuksia |
| 16 | NPM_R1 | Physiological memory / fysiologinen muisti | No general functional content memory established / ei yleistä toiminnallista sisältömuistia |
| 17 | NSL_R1 | Native symbols / natiivi symbolikieli | Meaning learning not established / merkitysten oppimista ei osoitettu |
| 18 | NST_R1 | Signal tracing / signaalijäljitys | Diagnostic causal feedback inhibition / palautereitin diagnostinen esto |
| 19 | NSR_R1 | Local signal regulation / paikallinen säätely | Acceptance failed / hyväksymisportti jäi läpäisemättä |
| 20 | NSA_R1 | Sensory gain / aistivahvistus | Acceptance failed / hyväksymisportti jäi läpäisemättä |
| 21 | NCA_R1 | Contrast / kontrasti | Acceptance failed / hyväksymisportti jäi läpäisemättä |
| 22 | NSB_R1 | Buffering / puskurointi | Partial discovery effect; independent gate failed / alustava hyöty, riippumaton portti ei läpäisty |
| 23 | NSP_NSI_R1 | Phase and integration / ajoitus ja integraatio | Independent gate failed; symbol training not started / riippumaton portti ei läpäisty, symboliopetusta ei aloitettu |

## Validation tiers / varmennustasot

The original reports identify experimental observations, hypotheses and limitations. They are historical records, not an assurance that every quoted statistic has independently been recomputed during archive preparation. The archive-level independent re-analysis is narrower and documented in `NSP_NSI_R1/verified_raw_subset/`. It verifies precise bitmask-derived data and established gate rows, not general intelligence, semantic language or human physiology. See the accompanying reproducible verifier for exact coverage.

Alkuperäisraporttien havainnot, hypoteesit ja rajaukset ovat historiallista aineistoa; kaikkia niiden numeerisia tuloksia ei ole arkistoinnin yhteydessä laskettu riippumattomasti uudelleen. Rajattu uudelleenlaskenta on dokumentoitu kansiossa `NSP_NSI_R1/verified_raw_subset/`. Se varmentaa täsmällisiä impulssimaskien tilastoja ja hyväksymisportin rivejä, ei yleisälyä, semanttista kieltä eikä biologista fysiologiaa.

## Publication scope / julkaisun rajaus

`FILES.csv` lists selected original research files and original/public SHA-256, with redaction markers as applicable. `DISPOSITION_SUMMARY.csv` includes held source-tree data grouped by study, type and reason. `HELD_ARCHIVES.csv` records separately inventoried original ZIPs, not released as opaque archives; member metadata alone is not sufficient privacy verification. The specially constructed verified raw subset contains only documented scientific streams and tables, not opaque original ZIPs. Generated archive documentation and verified-raw artifacts are additionally covered by the final checksum list. Binary states, build outputs, unreviewed graphics/audio, duplicates and large raw streams remain local. Historical report links may refer to held material. No unreviewed material is implied to be public.

`FILES.csv` luettelee valitut alkuperäistiedostot ja niiden alkuperäiset/julkiset SHA-256-tiivisteet sekä mahdolliset anonymisointimerkinnät. `DISPOSITION_SUMMARY.csv` erittelee julkaisematta jääneen aineiston tutkimuksen, tyypin ja syyn mukaan. `HELD_ARCHIVES.csv` dokumentoi alkuperäiset ZIP-paketit; pelkkä jäsentietojen tarkastus ei riitä tietosuojan varmistukseen. Erillinen varmennettu raakadataosajoukko sisältää ainoastaan dokumentoidut tieteelliset datavirrat ja taulukot. Arkistossa luodut tiedostot sisältyvät lopulliseen tarkistussummaluetteloon. Binääritilat, käännöstulokset, tarkastamattomat kuvat/äänet, päällekkäisyydet ja suuret raakavirrat jäävät paikallisiksi. Raporttien viittaukset voivat osoittaa julkaisematta jääneeseen aineistoon.
