# C5 Middenperron (het eilandperron)

*G0228 Station › Perron › Middenperron* · issue: [#35](https://github.com/thwhendriks/oud-nijmegen/issues/35) · [terug naar het perron](../README.md)

## Wat het is

Het eilandperron tussen spoor 3 en 4, op de bladen "Middenperron". Het is 15,94 m breed en over 340 m overdekt. De kap is van
bestek 1014 (1890-1891): 35 vakwerkbogen op twee rijen gietijzeren kolommen, met een lichtband, goten en een luifel aan beide kanten.
Het perron is alleen door de tunnel te bereiken: met een trap vanaf de personentunnel en met een lange helling naar het zuiden en naar
het noorden. Boven die gang staan de wachtverblijven, het privaatgebouw en seinhuis P.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3216, 3217, 3218 (blad 1-3) | 1:200 | ligging, breedte, lengte, kolommen, gebouwtjes, toegangen | 3216: x 2350-6900, y 1950-3450; 3217: x 1950-6250, y 2000-3900; 3218: x 1500-4100, y 2000-2450 |
| HUA 959-3199 (bestek 1014) | 1:40 | trapgat, lichtopeningen, hellingen, hekken en leuningen, met maatcijfers | heel blad |
| HUA 959-3200, 3195 | 1:1 tot 1:10 | hek en leuning; gegoten ramen in de perronmuur | zie C5.1 |
| HUA 959-3348-1, scan 01 tot en met 12 | 1:10, 1:5, 1:2, ware grootte | overkapping middenperron (bestek 1014) | zie C5.2 |

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| HUA-beeldbank 809779 (KLM) | 1930-1940 | de kap over de volle lengte, met de boogvormige kopgevel | lengte en ligging (WC12) |
| RAN [21.12122/58081](https://hdl.handle.net/21.12122/58081), prentbriefkaart | voor 1902 | de zuidkop recht van voren | versiering, luifels, perronrand |
| RAN [21.12122/2167896695](https://hdl.handle.net/21.12122/2167896695) | 26-9-1913 | de kap van opzij, hek, sporen en seinhuis P, vanaf het hoofdperron | ligging, gootbeugels, gevel van seinhuis P |
| HUA-beeldbank 169135, 169136 | ca. 1960 | onder de kap, bij de verbouwing van de tunnel | spanten, gordingen, lichtband, kolommen |
| RAN [21.12122/2112764332](https://hdl.handle.net/21.12122/2112764332), Ger Loeffen | 1989 | het wachtverblijf 3e klasse, vanaf het hoofdperron | gevels van de gebouwtjes |

De foto HUA 154650 (1945) stond hier eerder als bron. Die past niet bij deze kap (geen boog, lichtband of gietijzeren
kolommen) en is niet gebruikt; zie 0.2.7.

## Wat we weten

Zie de onderdelen.

## Waarnemingen

| Nr | In kort | Dossier |
|---|---|---|
| WC12 | lange kap met boogvormige kopgevel | C5.2 |

## Het model nu

Gebouwd in `bouwlib/perron/`: `middenkap.py`, `middenkap_sier.py`, `middenvloer.py` en `middengebouwtjes.py`. De maten staan in `gebouw.toml`
onder `[[bouwdeel.kappen]]` "middenperron" en `[bouwdeel.middenperron]`. Spanten, gordingen, karbelen en kolommen zijn dezelfde vormen als
op het hoofdperron; alleen de maten die anders zijn, staan apart.

Getoetst op vijf foto's met een geijkte camera (`[[standpunt]]` in `gebouw.toml`): 809779, 58081, 2167896695, 169136 en 2112764332.

## Interpretatie

Zie de onderdelen.

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| C5.1 | Ligging, perron, gang en trappen | [dossier](C5.1_ligging_en_perron.md) | gebouwd, wacht op review |
| C5.2 | Overkapping | [dossier](C5.2_overkapping.md) | gebouwd, wacht op review |
| C5.3 | Gebouwtjes | [dossier](C5.3_gebouwtjes.md) | gebouwd, gevels deels aangenomen; wacht op review |

## Open vragen

- Welk deel van de kap is bewaard, en waar staat het nu? Dat kan de maatstok zijn.
- Het hokje Plaatskaarten (peiljaar, zo staat het nu in het model) of alleen wat 3217 tekent (ontwerp)? Seinhuis P stond er al in 1913.
- De zuidkant van het perron is na 1902 verlengd; het model volgt 3216. Zie C5.1.
