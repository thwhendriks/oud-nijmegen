# A4 Traptoren

*G0228 Station › Buitenkant › Traptoren* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

De slanke toren op de noordelijke voorhoek van de middenbouw, rechts naast het risaliet gezien vanaf het
plein. Binnen een wenteltrap; buiten een achtkante schacht met smalle trapvensters, een boogjesrand,
daarboven een open klokverdieping en een ingezwenkte leien spits met dakkapelletjes en een ijzeren bekroning
met windvaan. Het hoogste punt van het gebouw (ca. 29-30 m).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3203 | 1:100 (59 px/m) | plattegrond: buitenkant achtkant, binnen een rond trappenhuis met wenteltrap; half voor de gevel van de middenbouw | x 4700-5100, y 3550-3950 |
| HUA 959-3205 | 1:100 | de hele toren van voren | x 4800-5700, y 2100-4000 |
| HUA 959-3206 | 1:100 (59 px/m) | de toren van het perron uit | x 2800-3100, y 2400-4250 |
| HUA 959-3204 (kapplan) | 1:200 (29,5 px/m) | de toren als cirkel | zie `3204_c2_x3950_y3000.jpg` |

Werkuitsneden (lokaal, niet in git): `pl_traptoren_x4700_y3550_x3.png`, `vg_traptoren.jpg`, `pg_midden.jpg`;
van de onderzoeker van de kap `3205_traptoren_x4800_y2200.jpg`, `3204_c2_x3950_y3000.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| [RAN F65727](https://hdl.handle.net/21.12122/224287) | 1893-1894 (archief: 1892) | de toren van dichtbij, van de speklagen tot de lelie op de windvaan | maten en vorm |
| [RAN F65726](https://hdl.handle.net/21.12122/266063), [GN8178](https://hdl.handle.net/21.12122/17742) | 1893-1894 (archief: 1892), ca. 1930 | de toren van rechts, en van het plein | vensters in het zuidoost- en oostvlak, dakje op de hoek |
| GN8177 (uitsnede x 2450-2950, y 400-1800) | ca. 1930 | de hele toren scherp: banden, boogjesrand, lancetten, ingezwenkte spits, dakkapelletjes, windvaan | vorm en peiljaar |
| F33007 | 1930 | de toren schuin | ijkpunten (dakvoet, windvaan) |
| GN44447 | 1930 volgens het archief, vermoedelijk ouder | idem, onscherp | ijkpunten |
| KLM-luchtfoto 809779 | 1930-1940 | de toren van boven, met facetten | plattegrond |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Plattegrond buitenkant | achtkant, 2,54 m over de vlakken, voorvlak 1,05 m | 3203, 3204, 3210; F65727 | A |
| Plattegrond binnen | rond trappenhuis met wenteltrap | 3203 | A |
| Hart | x 15,9 m, y 0,52 m | 3203, 3204, 3205 (3210 en 3206 geven 16,05-16,1) | A |
| Breedte op 3205 | schacht ca. 2,35 m en klokverdieping ca. 2,57 m: smaller dan op de plattegronden en F65727 | 3205 | niet gevolgd |
| Hoogten schacht | als op 3205, tot en met de voet van de galerij | 3205; F65727, F65726, GN8178, GN8177 | A |
| Hoogten klokverdieping | 0,1 tot 0,15 m hoger uitgevoerd dan getekend; dakvoet 17,5 m | vier foto's, geijkt op de speklagen | A |
| Top | 29,4 m (3205: 30,4 m) | F65727, GN8177 | A |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Peiljaar |
|---|---|---|---|---|
| WA3 | Sterk ingezwenkte spits met dakkapelletjes; zie [A4.3](A4.3_spits.md) | GN8177 | hoogste silhouet | 1930 |
| WA13 | De toren toont facetten op de luchtfoto; de zuidelijke toren is daar rond (onderzoeker kap) | KLM 809779 | rond of achtkant | 1930-1940 |
| WA20 | Van de klokverdieping zijn alleen de rechte vlakken open; in de schuine vlakken zit een dichte nis. 3204 tekent het ook zo, 3205 tekent drie open vensters | F65727, F65726, GN8177, GN8178 | vorm van de klokverdieping | gelijk in 1893-1894 en ca. 1930 |

## Het model nu

- Code: `traptoren()` in `bouwlib/torens/traptoren.py`, aangeroepen in `middenbouw()` (`bouwlib/station.py`). De leien spits en de
  dakkapelletjes komen uit `bouwlib/torens/spits.py` (F7). Gebouwd in #57.
- Maten in `gebouw.toml`, `[traptoren]`: hart, `straal_m` 1,27, `straal_boven_m` 1,38, `hoogte_kraag_m` 14,79, `hoogte_goot_m` 17,5,
  `hoogte_spits_m` 25,1, `hoogte_top_m` 29,4; `speklagen_m`, `plint`, `trapvensters`, `trapvenster` en `muurhoek` (schacht);
  `galerij` en `klok` (klokverdieping); `dakje`; en `[bouwdeel.bekroning]`.
- `dakje` is het leien dakje tussen het noordwestvlak en het dak van de middenbouw (3204, 3205, GN8177, F65727).

## Interpretatie

- Hoe het oostvlak achter de toren in het dak van de rechtervleugel overgaat, is op geen bron te zien. (C)

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A4.1 | Schacht met trapvensters | [dossier](A4.1_schacht.md) | gedaan (#57) |
| A4.2 | Klokverdieping met boogjesrand | [dossier](A4.2_klokverdieping.md) | gedaan (#57) |
| A4.3 | Spits | [dossier](A4.3_spits.md) | gedaan (#56); dakkapelletjes en zinken rand wijken af → F7 |
| A4.4 | Bekroning en windvaan | [dossier](A4.4_bekroning.md) | gedaan (#57); snijwerk in de vaan onbekend |

A4.1 tot en met A4.4 zijn nieuw ten opzichte van de eerste inhoudsopgave.

## Open vragen

- Beslispunt 0.1.2, rond of achtkant: in #57 als achtkant gebouwd. Alle tekeningen en foto's wijzen die kant op; ook het kapplan 3204,
  dat een achthoek met een cirkel erin tekent. De keuze is aan de eigenaar.
- Op F65727 hebben de dakkapelletjes een breder, klokvormig dak met een knop halverwege de makelaar. De rand onder de spits is op alle
  foto's donker, in het model licht zink. Beide staan in `spits.py`, dat ook de andere twee torens maakt (F7).
