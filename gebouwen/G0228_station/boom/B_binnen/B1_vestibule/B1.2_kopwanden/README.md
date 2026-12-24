# B1.2 Kopwanden

*G0228 Station › Binnen › Vestibule › Kopwanden* · issue: [10](https://github.com/thwhendriks/oud-nijmegen/issues/10) · [terug naar de vestibule](../README.md)

## Wat het is

De korte wanden aan de zuid- en noordkant van de vestibule. Ze zijn geleed in vier vakken, met boven, op
de hoogte van de gaanderij, geschilderde landschappen en stadsgezichten (B1.2.1).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3210 | 1:50 (118 px/m) | zuidwand: vijf lisenen met vier verdiepte vakken op de gordelassen (ca. 3,3 / 2,9 / 2,9 / 3,1 m); **geen openingen** | x 1850-2500, y 2000-3900 |
| HUA 959-3210 | 1:50 | noordwand: dezelfde vier vakken; **twee openingen van ca. 0,97 m** in de twee vakken aan de pleinzijde; in de pleinhoek achter de wand de wenteltrap van de traptoren (A4) | x 5550-6200, y 2000-3900 |
| HUA 959-3203 | 1:100 | achter de noordwand: garderobe en gang | x 2600-5300, y 2600-4400 |
| HUA 959-3211 | 1:50 | langs de kopwanden geen gaanderij, alleen een richel van ca. 0,2 m | |

Werkuitsneden (lokaal, niet in git): `t10_kopwand_links.jpg`, `t10_kopwand_rechts.jpg`,
`t10_kopwand_rechts_deur.jpg`.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F65730 | 1895 | één blinde boog per vak, gebandeerde zuiltjes die doorlopen naar het gewelf; schilderingen boven | geleding, schilderingen |
| F65731 | 1892 | dezelfde wand, bovenzone nog kaal, geen galerij | toestand bij de bouw |
| ZN36252 | uiterlijk 1913 | de noordwand, gespiegeld afgedrukt; dezelfde opname als HUA 152534 | derde deur met boogblad, affiches, opschriften |
| HUA-beeldbank 163532 | 1946 | de ruïne: bogen, zuiltjes en nissen staan er nog | bevestigt de opbouw tot het einde |
| HUA-beeldbank 152535 | 1945-1947 | bogen en schilderingen nog zichtbaar | bevestigt de toestand tot 1944 |
| F65729 | 1895 | waarschijnlijk de noordwand, schuin (links het plaatskaartenbureau, rechts het tochtportaal): blinde bogen, twee deuren, mededelingenbord, schilderingen | geleding beneden en boven (W32, W33) |
| HUA-beeldbank 152534 | 1913 of eerder | dezelfde noordwand, recht van voren: schilderingen, een rij affiches, opschriften boven de deuren | toestand dichter bij het peiljaar |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Wanddikte kopwand | ca. 0,42 m | 959-3210 (50 px) | A |
| Vakken | vier, op de gordelassen | 959-3210 | A |
| Openingen zuid | geen | 959-3210 | A |
| Openingen noord op de tekening | twee, 1,055 m breed tussen de omlijsting, hart op y 3,105 en 6,11 (het issue noemt 0,97 m; op een uitvergroting is de muuropening 1,08 m en de dag van het kozijn 0,86 m) | 959-3210, F65729 | A |
| Derde deur noord | hart op y 8,95, blad tot in de boog, opschrift "Post en Telegraaf"; later gemaakt | ZN36252, HUA 152534 (uiterlijk 1913) | B |
| Opbouw in twee vlakken | onder een vak tussen lisenen (0,06 m diep), boven gelijk met de lisenen met vier nissen van 0,11 m diep | 959-3210, 959-3211 | A |
| Blinde bogen | vier, geboorte 5,15 m, kruin 6,145 m; rug met drie uitstekende blokken | F65729, F65730 | B |
| Banden | 3,02-3,20 m en 4,42-4,62 m, boven vier smallere naast de nissen | F65729, F65730 | B |
| Lijst onder de nissen | 6,90-6,975 m, steekt 0,20 m uit | 959-3211, F65729 | A |
| Nissen | hart y 3,155 / 6,09 / 8,985 / 12,02, breedte 1,53 tot 1,90 m, hoogte 7,13-10,78 m | 959-3211, F65729 | A |
| Zuiltjes | op de drie zuilenrijen, 0,22 m dik, van 4,63 tot 7,20 m, baksteen en natuursteen om en om | 959-3211, F65729, F65730 | A |

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W32 | Benedenzone van de noordwand: drie blinde bogen met een getande rug; daartussen gestreepte zuiltjes op uitgehakte consoles; donkere banden op twee hoogten. Onder twee bogen een donkere deur met een geprofileerde stenen omlijsting en een rondboog; daarnaast de tegellambrisering, tot ongeveer halverwege de deur. Tussen de deuren staat het mededelingenbord (W18, B1.10). | F65729, x 0-1050, y 1450-2300 | geleding en deuren van de kopwand; het model heeft zes gelijke bogen |

- W10 en W33 (schilderingen): zie [B1.2.1](B1.2.1_schilderingen.md).

## Het model nu

- Code: `kopwand` en de functies erboven in `bouwlib/interieur_inrichting.py`; maten in `[kopwanden]` van `interieur.toml`.
  De bundels van het gewelf staan in `bouwlib/interieur_gewelf.py` (`wandbundel`, `hoekbundel`).
- Vier vakken per wand, bogen, banden, nissen en zuiltjes zoals in de tabel. Zuidwand zonder deuren, noordwand met drie.
- Geen gaanderij, hek of zuiltjes langs de kopwanden.
- Webversie: 7.922 driehoeken voor beide wanden samen, zonder de bundels van het gewelf.

## Interpretatie

- ZN36252 is gespiegeld afgedrukt en toont de noordwand (A: 152534 is dezelfde opname, goed om, en het opschrift is daar leesbaar).
  De twee deuren op die foto zijn de middelste getekende deur (y 6,11) en de latere derde deur (y 8,95). De deur het dichtst bij
  het plein valt achter een zuil.
- De derde deur staat niet op 959-3210 en ook niet op F65729 (1895). Voor het peiljaar 1935-1939 is ze overgenomen (B): na 1913
  is er geen foto van deze wand voor de oorlog bekend.
- De balustrade in de bovenzone is geschilderd (W33, B). 959-3211 toont langs de kopwanden alleen de lijst.
- 959-3211 tekent de drie zuiltjes 3 tot 7 cm dichter bij het plein dan de zuilenrijen. Beide foto's geven de zuilenrij, op 2 cm na.
  Het model volgt de foto's en de rijen van 959-3210.
- De console in de hoek aan het plein staat op geen foto; die is gelijk gehouden aan de hoek aan het perron (C).
- De indeling van de deurbladen is gemeten op de deur bij y 6,11 (F65729); de andere twee zijn daaraan gelijk gehouden (C).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| B1.2.1 | Schilderingen in de bovenzone | [dossier](B1.2.1_schilderingen.md) | open |

## Open vragen

- Was de derde deur ("Post en Telegraaf") er in 1935-1939 nog?
- Hoe zag de hoek aan het plein eruit, onder de gaanderij?

De twee deuren in de zuidwand van het oude model hadden geen bron; ze zijn weg.
