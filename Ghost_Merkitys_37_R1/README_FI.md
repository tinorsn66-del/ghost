# Ghost Merkitys 37 R1 — palautuminen ja synaptinen toimintakyky

Tavoite: erottaa lepo, painojen konsolidaatio ja lyhytaikainen palautuva synaptinen tila. Ei SSD-integraatiota, tuotantoverkon muutoksia, verkko- tai laiteoikeuksia. Ajo käyttää vain Academy 2.11.1/2.12:n hyväksyttyjä muistokuvioita lukutilassa (M36:n alkuperäinen lähdetarkastus). Uusi eristetty graafi, ei aikaisempien painojen latausta.

## Ajo

```bash
cd ~/Lataukset
unzip -n Ghost_Merkitys_37_R1.zip
cd Ghost_Merkitys_37_R1
source ~/Ghost_2.0/qwen-env/bin/activate
sha256sum -c SHA256SUMS.txt && python -u recovery.py --threads 2
```

Tarvitsee Pythonin ja NumPyn. M36:n alkuperäiset Academy-polkuargumentit `--academy-candidate` ja `--academy-access` toimivat. `--self-test` käyttää synteettistä 384 neuronin/48 tuloyhteyden pienverkkoa, kahta siementä; normaali koe 2048 neuronia, 96 tuloyhteyspaikkaa, 6 siementä. Tulokset `runs/<aikaleima>/summary.json`, graafi ja lähtöpainot `world_*.npz`, intervention jälkeiset painot `after_*.npz`. Keskeytys Ctrl-C tai STOP-tiedosto pakettikansiossa / ~/.config/ghost-ai/STOP. Tässä vaiheessa ei asenneta mitään.

## A: M36:n alkuperäinen merkkidynamiikka

Kolme peräkkäistä neljän muistokuvion koulutusvaihetta, sama lähtöpaino kaikille käsittelyille. 24 offline-paikkaa, sitten yhteinen 24 päivityksen uuden tehtävän koulutus. Vertailu: idle (ei päivityksiä), wake_extra, replay, homeostasis (positiivinen rivikohtainen L1-normin skaalaus kohti ensimmäisen vaiheen tasoa), abstract_frozen (heikko sisäinen tanh-aktiivisuus, painot eivät muutu), replay_homeostasis. Skaalaus kerran jakson lopussa, rajattu kertoimiin .75–1.25. Offline-paikkojen määrä sama, ei sama FLOP- tai painopäivitysbudjetti. Alkuperäisen sign-dynamiikan positiivinen riviskaalaus ei matemaattisesti muuta merkkiä; mittaa myös myöhemmän oppimisen vaikutus. Abstract_frozen-tilaa ei siirretä muistihakuihin, joten se on tarkoituksellinen painoihin vaikuttamattoman toiminnan kontrolli. Ei väitä mittaavansa oikeaa fysiologista väsymystä.

## B: kokeellinen lyhytaikaisen depression malli

Samat lähtöpainot jäädytettyinä. Uusi tanh-aktivaatio ja presynaptinen käytettävyys r (yksi tila lähtöneuronia kohti, jaettu sen ulosmeneville yhteyksille). r seuraava = clip(r + .04*(1-r) - .12*abs(aktiivisuus)*r, 0,1). Tämä on itse valittu yksinkertaistus, EI biologinen parametriestimaatti eikä M36:n olemassa oleva ominaisuus. Malli tuottaa kuormituksesta riippuvan palautumisen määritelmänsä vuoksi. Riippumattomat toiminnalliset mittarit: piilotettujen bittien tarkkuus ja vasteen amplitudi. Koetunnustelut käyttävät tilakopioita eikä mittaus muuta varsinaista tilaa. Verrataan hiljaista matalan vahvistuksen jaksoa (.15), ulkoista syötettä vailla olevaa normaalia rekurrenttia aktiivisuutta (2.0), ja jatkuvaa ärsykettä (2.0), kohdissa 1,4,16,64. Sama resurssiyhtälö kaikissa. Null-kontrollissa resurssimalli pois. Tämä ei mittaa uuden oppimisen nopeutta resurssimallissa: uuden oppimisen koe on erillinen A-osa. Vasteen suurempi amplitudi ei ole sama kuin parempi muistaminen. Koe ei osoita subjektiivista väsymystä, unta tai tunnetta.

## Mittarit ja tulkinta

A: ennen/jälkeen bittitarkkuus, top1, painon RMS, rivin absoluuttinen summa, painomuutos sekä uuden oppimisen käyrä 1/4/8/16/24 päivityksellä; vanha ja uusi erikseen. B: lähtö/kuormitettu/palautuminen, aktiivisuus, käytettävyys, vasteen amplitudi ja muistamisen bittitarkkuus. Tavoite ei ole pakottaa myönteistä tulosta. Itsekokeessa hiljaisen jakson resurssi palautui .4451 -> .9592, vaste .2361 -> .5237, mutta bittitarkkuus .7589 -> .7327. A:ssa kertaus paransi välitöntä muistamista, hyöty ei säilynyt uuden oppimisvaiheen jälkeen. Kaikki viisi teknistä kontrollia läpäistiin; lähde-eheyskontrolli synteettisessä itsekokeessa on tyhjä (ei Academy-tiedostoja). Varsinaista BC-250-ajoa ei ole tehty täällä.

M36:n summary-kenttä dream_similarity on univektorin suurin absoluuttinen samankaltaisuus johonkin opittuun muistokuvioon, EI suora univektorien keskinäinen samankaltaisuus. M36 tallentaa erilliset dream_groups ja dream_vectors, joita tarvitaan yksipuolisuuden varmistamiseen.

## Tutkimustausta

- Tononi & Cirelli, Sleep and synaptic homeostasis: a hypothesis (2003), https://pubmed.ncbi.nlm.nih.gov/14638388/
- Sleep and synaptic down-selection, https://pmc.ncbi.nlm.nih.gov/articles/PMC6612535/
- Sleep and Synaptic Renormalization: A Computational Study, https://doi.org/10.1152/jn.00593.2010
- Release-Independent Short-Term Synaptic Depression in Cultured Hippocampal Neurons, https://pmc.ncbi.nlm.nih.gov/articles/PMC6772230/
- Sleep-like unsupervised replay reduces catastrophic forgetting in artificial neural networks, https://doi.org/10.1038/s41467-022-34938-7

Inspiraatiolähteitä, ei suoria toisintoja. Synaptinen homeostaasi ja lyhytaikainen depressio ovat eri ilmiöitä. Keinotekoisen verkon hyöty mitattava erikseen.
