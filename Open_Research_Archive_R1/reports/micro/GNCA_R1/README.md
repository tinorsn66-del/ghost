# Ghost Neural Causal Analyzer (GNCA R1)

Independent read-only research tool, not a new Ghost learning rule. researcher requested 22 Dec 2026 23:07 EET. Only new files in GNCA_R1. Micro Ghost 100 neurons, 9900 directed slots, 8 branches, 6 ion-gate states, 30 chemical regions, all 20 model channels. Reference files are byte copies of R15, and original R15 checkpoints open read-only.

## Evidence levels
- OBSERVED: exact instrumentation of the execution, time-indexed source spikes, synaptic routes and weights, dendrites, potentials, threshold, behavior, chemistry and plasticity. Observed temporal links are not necessarily functionally necessary.
- LOCAL CONTROL: same prior cell/chemistry and all other inputs, remove one transmitted edge in source-major accumulation order, rerun only the copied cell; local channel omission suppresses channel deviation in the cell model (not a whole-network conclusion). Copies discarded.
- NETWORK CONTROL: matched complete checkpoints, no-mask/sham and a temporary neuron, synapse or group mask, or initial chemical-field neutralization. Replay same input or separately permit closed-loop consequences. A result is specific to the state/horizon/intervention, never a permanent functional label.
- HYPOTHESIS: interpretations needing independent seeds/tasks, redundant-path group controls and future learning, with uncertainty retained. Weight change and stored state alone do not prove useful memory.

No original source/state modifications, no R16 code or acceptance gates touched; no external publication, no pretrained model. Start with one validated local dataset, retain raw observations, exact state parity tests, SHA-256 manifests, evidence-aware HTML viewer and reproducible command-line probes. Scaling roadmap: sparse event records, indexed source/target adjacency, windowed sampling, per-region/chunk aggregation, selective counterfactuals from complete snapshots, memory-mapped chunks and streamed UI, no 100×100 dense assumption for larger networks.

## Käyttö Bazzitella

Avaa `GNCA_R1.html` tiedostonhallinnassa tai paikallisessa selaimessa (offline, kaikki data sisällä). Neuroni-ID 0–99, synapsi-ID 0–9899, tikin valinta, potentiaalin/kynnyksen kuvaaja, dendriittisyyt, 20 kemiallista kanavaa, reittien aikajäljitys sekä painomuutosten näyte. Kaikki tarkka raakadata säilyy lokikansiossa. Selain ei voi muuttaa eikä ajaa neuroverkkoa.

```sh
cd ~/Ghost_Micro_Lab/GNCA_R1
bash run.sh analyze                      # oletuksena alkuperäinen R15 Map-0 start checkpoint
CHECKPOINT="$(find ../BioNeuron/BN09_R15_Adaptive_Cell/logs -path '*/Map-0-all-*/start.bin' -print -quit)"
bash run.sh probe "$CHECKPOINT" 5 9899  # synapsi 9899 siirron esto, pari sham + fixed ja closed loop
bash run.sh probe "$CHECKPOINT" 3 66    # neuronin 66 piikin esto
bash run.sh probe "$CHECKPOINT" 7 66    # saapuvien synapsien ryhmäesto
bash run.sh probe "$CHECKPOINT" 99 5   # DA-kentän alkutilan poikkeaman neutralointi
ACTIVE="$(find ../BioNeuron/BN09_R15_Adaptive_Cell/logs -path '*/Map-1-all-*/start.bin' -print -quit)"
bash run.sh neutral "$ACTIVE"          # 1000 tikkiä, lukitut painot, ei ulkoista syötettä
bash run.sh neutral-groups "$ACTIVE"   # 64 tikin ryhmäesto + 64 tikin vapaa jatko
```

Maskit 0 ei muutosta, 1 sham, 2 lähtevän signaalin esto, 3 piikin esto, 4 kemiallisen vapautumisen esto, 5 yhden synapsin siirron esto, 6 yhden painon jäädytys, 7/8 saapuvat/lähtevät kaikki reitit, 99 yhden kanavan alkupoikkeaman neutralointi. Kontrollit käyttävät ehjää tilapalautusta. 99 ei sammuta kanavan sisäistä vapautusta. Uudet ajot luovat uuden aikaleimatun lokihakemiston, eivät muuta vanhoja.

V1:n epäonnistunut käännös ja ensimmäinen raskas HTML-näkymä säilytetty. Viimeinen generaattori tallentaa myös ennen-aluekenttäarvon suoraan, ei delta+baseline-rekonstruktiona. HTML:n painojälkinäytössä ensimmäiset/viimeiset kolme ja suurin painomuutos; koko raakadata CSV:ssä. Oikeaa GUI-renderöintiä ei testattu, mutta JS-syntaksi ja valintalogiikka testattiin V8:ssa sekä oikean HTML:n sisäinen data tarkistettiin.

## Skaalaus myöhemmin

Nykyinen tarkka poistokontrolli käyttää 100/99-verkossa järjestetyn täydellisen reittitaulukon tunnisteita. Suurella large-network project-verkolla on ensin otettava käyttöön sparse CSR/CSC reitti-indeksit, 64-bittiset pysyvät tunnisteet, aikaleimatut tapahtumablokit, sisääntulevan haaran lähdejärjestyksen indeksi, valittujen neuronien ja alueiden rengaspuskurit, vaiheittainen suoratoisto levylle ja valikoitu kopioitujen solujen poistokoe. Tarkka tilapalaute säilyttää kaikki muuttuvat kentät, mutta tikkikohtainen täyden tilan vertailu erotetaan tuotannon mittauksesta. Ei globaalia kaikkien edge×tick×kanavien tapahtumataulukkoa. Ensin varmennetaan numeerinen pariteetti, sitten mitataan muistiliikenne, kirjoitusnopeus ja kontrolliajojen kustannus. Ei suuremman verkon tai GPU/RISC-V:n varmennusta vielä.
