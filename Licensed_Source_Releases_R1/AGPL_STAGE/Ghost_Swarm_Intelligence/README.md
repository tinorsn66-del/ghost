# Ghost Swarm Intelligence — offline evidential ledger (bounded release R1)

The original research project and its license history are unchanged. This prospective bounded release covers only the own contributions of Ray Mikael Puolakanaho, 2026, developed with AI assistance. It does not claim copyright in third-party material, model responses, or ideas. The AGPL-3.0-only identifier applies to included own source. No provider SDK, model, model weights, provider responses, private transcripts, credentials, or live database is included. This is a research prototype, not a production security boundary. Existing third-party licenses and notices, if any, remain applicable.

Alkuperäinen tutkimusprojekti ja lisenssihistoria ovat ennallaan. Tämä rajattu uusi julkaisu koskee vain Ray Mikael Puolakanaho -nimisen tekijän, vuoden 2026 omia kontribuutioita yhteistyössä tekoälyavusteisen kehityksen kanssa. Se ei tarkoita omistajuusväitettä kolmannen osapuolen aineistoon, mallivastauksiin tai ideoihin. Mukana ei ole SDK:ta, mallia, mallipainoja, palveluvastauksia, yksityisiä keskusteluja, tunnuksia tai oikeaa tietokantaa. Tutkimusprototyyppi, ei tuotantotason tietoturvaraja.

## EN

A local SQLite evidence ledger and bounded deliberation harness, originally the R4-005 experimental component. It distinguishes hypotheses and synthetic evidence, tracks lineage/declared family, quarantines invalid evidence, and bounds simulated debates by novelty/stall and an eight-round limit. These safeguards demonstrate fixture contracts, not actual model independence or factual correctness. No outbound transport exists; STOP is locked at 1. Historical peer-response hashes and import paths were removed from the staged source. Do not reuse private or original experiment databases with this release.

Requirements: Python 3.10+ standard library with SQLite, Linux/POSIX shell for commands below. No build, packages, GPU, Docker, credentials, API or network. Run from this directory:

```sh
python3 -B -m unittest -v test_gateway
tmp=$(mktemp -d)
cp epistemic.py run_fixtures.py FIXTURE_PLAN.json "$tmp/"
(cd "$tmp" && python3 -B run_fixtures.py)
# Results are in the temporary directory printed here. Keep or remove only these new test files.
printf '%s
' "$tmp"
```

The fixture run creates synthetic JSONL/JSON and SQLite databases, and refuses pre-existing outputs. Expected: 162 cases across 18 synthetic fixture databases (558 rounds). No original study data shipped. Declared fixture families and sources are not authenticated real identities. The local process can modify the DB schema, so append-only triggers deter normal application writes, not arbitrary local attackers. The prior verify_replay helper is omitted because it requires private original replay data. Other swarm versions, real receipt imports, provider adapter contracts, actual gateways, runtime logs and deployment artifacts are deliberately excluded.

## FI

Paikallinen SQLite-tutkimuskirjanpito ja synteettinen keskustelukoe R4-005:stä. Hypoteesit, keinotekoiset havainnot, lähteet ja invalidointi erotetaan toisistaan. Keskustelulla on pysähtymisehto ja kahdeksan kierroksen yläraja. Kokeellinen lähde- ja perheluokitus ei todista todellista toimijoiden riippumattomuutta tai väitteen totuutta. Ulkoista viestireittiä ei ole ja STOP=1 on lukittu. Historiallisten vastausten tunnisteet ja tuontipolku on poistettu tästä julkaisukopiosta. Ei käytä alkuperäisiä eikä yksityisiä tietokantoja.

Ajoympäristö: Python 3.10+, SQLite ja Linux/POSIX-komentotulkki. Ei käännöstä tai ulkoisia palveluja. Suorita yllä olevat komennot. Odotettu tulos: 162 synteettistä tapausta, 558 kierrosta, 18 tietokantaa. Tulokset syntyvät vain uuteen väliaikaishakemistoon. Muut Swarm-versiot, alkuperäinen replay-raaka-aineisto, lähtevät adapterit, lokit ja käyttöönotto eivät kuulu tähän julkaisuun.
