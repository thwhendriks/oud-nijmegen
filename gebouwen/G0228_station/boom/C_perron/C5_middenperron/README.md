# C5 Middenperron (het eilandperron)

*G0228 Station › Perron › Middenperron* · issue: nog aan te maken · [terug naar het perron](../README.md)

## Wat het is

Het eilandperron tussen de sporen, op de bladen "Middenperron". Het is bereikbaar door de tunnel, via een
zuidelijke en een noordelijke toegang en een trap. Het is 15,94 m breed en ca. 340 m overdekt. De kap is
van bestek 1014 (1890-1891) en lijkt op die van de hal: een vakwerkboog tussen twee kolomrijen, met
lichtbanden en luifels. Op het perron staan wachtverblijven, dienstlokalen en een privaatgebouw. Een deel
van de kap bestaat nog.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3216, 3217, 3218 (blad 1-3) | 1:200 | ligging, breedte, lengte, kolommen, gebouwtjes, toegangen | 3216: x 2350-6900, y 1950-3450; 3217: x 1950-6250, y 2000-3900; 3218: x 1500-4100, y 2000-2450 (`3218_middenperron_maat.jpg`, lokaal, niet in git) |
| HUA 959-3348-1, scan 01 tot en met 12 | 1:5, 1:2 | overkapping middenperron (bestek 1014) | zie C5.2 |
| HUA 959-3199, 3200 (details bestek 1014) | | hekken en trapleuningen middenperron | alleen verkleind bekeken |

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| HUA-beeldbank 809779 | 1930-1940 | de lange kap met boogvormige kopgevel aan de zuidkant | WC12 |

## Wat we weten

Zie de onderdelen.

## Waarnemingen

| Nr | In kort | Dossier |
|---|---|---|
| WC12 | lange kap met boogvormige kopgevel | C5.2 |

## Het model nu

- `gebouw.toml` regel 431: `{ naam = "middenperron", x_m = [-150.0, 140.0], y_m = [40.0, 54.0],
  hoogte_voet_m = 6.2, hoogte_kruin_m = 9.8, spantafstand_m = 9.0 }`, "alleen als massa", betrouwbaarheid C
  (luchtfoto 809779).
- `station.py` dezelfde lus als de hoofdkap; palen aan beide kanten (y 40,3 en 53,7); perron als doos y 40
  tot 55,5, z 0 tot 0,70.

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| C5.1 | Ligging en perron | [dossier](C5.1_ligging_en_perron.md) | wijkt af (9,5 m te dicht bij het gebouw) |
| C5.2 | Overkapping | [dossier](C5.2_overkapping.md) | wijkt sterk af |
| C5.3 | Gebouwtjes en toegangen | [dossier](C5.3_gebouwtjes.md) | ontbreekt |

## Open vragen

- Welk deel van de kap is bewaard, en waar staat het nu? Dat kan de maatstok zijn.
