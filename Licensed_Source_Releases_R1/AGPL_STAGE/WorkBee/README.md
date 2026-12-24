# WorkBee — local message bridge (bounded release R1)

The original research project and its license history are unchanged. This prospective bounded release covers only the own contributions of Ray Mikael Puolakanaho, 2026, developed with AI assistance. It does not claim copyright in third-party material, model responses, or ideas. The AGPL-3.0-only identifier applies to included own source. No provider SDK, model, model weights, provider responses, private transcripts, credentials, or live database is included. This is a research prototype, not a production security boundary. Existing third-party licenses and notices, if any, remain applicable.

Alkuperäinen tutkimusprojekti ja lisenssihistoria ovat ennallaan. Tämä rajattu uusi julkaisu koskee vain Ray Mikael Puolakanaho -nimisen tekijän, vuoden 2026 omia kontribuutioita yhteistyössä tekoälyavusteisen kehityksen kanssa. Se ei tarkoita omistajuusväitettä kolmannen osapuolen aineistoon, mallivastauksiin tai ideoihin. Mukana ei ole SDK:ta, mallia, mallipainoja, palveluvastauksia, yksityisiä keskusteluja, tunnuksia tai oikeaa tietokantaa. Tutkimusprototyyppi, ei tuotantotason tietoturvaraja.

## EN

Standalone queue bridge based on the previously privacy-reviewed WorkBee MultiAgent R1. Supports local text messages, explicit synthetic responses, parent/reply correlation, idempotency, hop limits and STOP. Fresh databases start halted. The local operator may explicitly resume a synthetic queue. This code has no provider sender, cloud API, model, shell execution or automatic external relay. Live-mode claims are disabled. Delivery states are local annotations, not proof of receipt by any external service. Local HTTP UI is loopback-only, but not a multi-user authenticated service: only use on a trusted local machine, never expose to a network.

Requirements: Python 3.10+ standard library with SQLite, Linux/POSIX shell. No dependency installation. From this directory:

```sh
python3 -B -m unittest -v test_bridge
tmp=$(mktemp -d)
python3 -B bridge.py --db "$tmp/fixture.sqlite" status
python3 -B bridge.py --db "$tmp/fixture.sqlite" resume
python3 -B bridge.py --db "$tmp/fixture.sqlite" send Operator AgentA "Synthetic example" --mode simulated --source-id fixture-1
python3 -B bridge.py --db "$tmp/fixture.sqlite" delivered 1
python3 -B bridge.py --db "$tmp/fixture.sqlite" reply 1 "Synthetic acknowledgement" --source-id fixture-2
python3 -B bridge.py --db "$tmp/fixture.sqlite" stop
python3 -B bridge.py --db "$tmp/fixture.sqlite" history
```

Optional local UI (fresh synthetic queue; pick an unused port):
```sh
python3 -B bridge.py --db "$tmp/fixture.sqlite" serve --port 8767
```
Only use operator-created/test data; don't import prior/private databases. The external credential-aware WorkBee R3 provider adapter, local model HTTP client, command runner, original projects and real execution modes are excluded. They are unnecessary for this local bridge and have not received a fresh live security/rights audit here.

## FI

Paikallinen tekstiviestijono perustuu aiemmin yksityisyystarkastettuun WorkBee MultiAgent R1 -siltaan. Viestien tunnisteet, vastausketjut, samaan tunnisteeseen perustuva toistojen esto, kierrosraja ja STOP säilyvät. Uusi tietokanta alkaa pysäytettynä; testaaja voi sallia paikallisen synteettisen kokeen erikseen. Todellisen ulkoyhteyden väite on poistettu, eikä ohjelma lähetä viestejä palveluihin tai suorita komentotulkkia. Toimitusmerkintä on paikallinen tila, ei ulkoisen vastaanottajan kuittaus. Käyttöliittymä on vain paikallinen; se ei ole monikäyttäjätason todennettu verkkopalvelu.

Ajoympäristö: Python 3.10+, SQLite ja Linux/POSIX-komentotulkki. Suorita edellä olevat komennot. Kokeet käyttävät erillistä synteettistä tietokantaa. Älä käytä alkuperäisiä tai yksityisiä tietokantoja. WorkBee R3:n tunnuksia käsittelevät palveluadapterit, paikallisen mallin HTTP-asiakas, komentojen ajo ja käyttöönotto eivät sisälly tähän rajattuun julkaisuun.
