# Lähteet ja arkkitehtuuri
Tarkastettu 19.12.2026.
- MNN Chat: https://github.com/alibaba/MNN/blob/master/apps/Android/MnnLlmChat/README.md
  Tukee FastVLM:ää, valmiita SANA-malleja, paikallista API:ta ja Androidia.
- MNN API USB: https://github.com/alibaba/MNN/blob/master/apps/Android/MnnLlmChat/docs/api_access_from_pc.md
- MNN Diffusion: https://github.com/alibaba/MNN/blob/master/transformers/diffusion/README.md
- Mobile-O: https://github.com/Amshaker/Mobile-O
- Mobile-O iOS-export: https://github.com/Amshaker/Mobile-O/blob/main/Mobile-O-App/export.py
- Checkpoint: https://huggingface.co/Amshaker/Mobile-O-0.5B
- Paperi: https://arxiv.org/abs/2602.20161
- Show-o2: https://github.com/showlab/Show-o/tree/main/show-o2
- TaoAvatar: https://github.com/alibaba/MNN/tree/master/apps/Android/MnnTaoAvatar
- MNN Chat diffusion kaatumisraportti: https://github.com/alibaba/MNN/issues/4958

Mobile-O 0.5B on 1.6B kokonaisparametrin malli, jonka VLM:n kerrosten
sisäiset tilat liitetään Mobile Conditioning Projectorilla SANA-pohjaiseen
diffusion head -osaan. Tämä yhdistetty koulutettu kokonaisuus säilytetään.
Standardi FastVLM + standardi SANA ilman Mobile-O:n omaa projektoria
ei ole Mobile-O. MNN tuen löytyminen osille ei todista koko porttia.
Ensimmäinen oikeiden painojen vienti on juuri connector.
Jatkossa LLM:n kaikkien tarvittavien piilotilojen vienti, DiT-askel,
VAE-decode ja generointisilmukan aikataulu sekä maskit validoidaan
upstreamia vasten. Varsinainen promptien tokenisointi, multimodaalinen
syöte, KV-välimuisti ja generointisilmukka eivät sisälly R2-vientiin.

MNN-projekti Apache 2.0; Show-o2 Apache 2.0; Mobile-O upstream
CC BY-NC-SA 4.0 tutkimus/ei-kaupallinen. Tarkista kaikki mallikortit
ja mahdolliset kolmansien osapuolten lisenssit ennen jakelua.
R2 ei sisällä upstream-lähdekoodia eikä painoja, ainoastaan omia
sovitusohjelmia ja dokumentaatiota. R1 säilytetään sellaisenaan.
