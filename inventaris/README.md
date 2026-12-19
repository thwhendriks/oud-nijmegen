# Inventaris Oud Nijmegen (peiljaar 1935-1939)

Dit is de werklijst van het project. Elke regel is een onderdeel dat iemand kan oppakken.

## Bestanden
- `gebieden.csv`   - de 7 gebieden met aantallen
- `straten.csv`    - 107 straten per gebied, met aantal archiefrecords per periode
- `gebouwen.csv`   - 227 kandidaat-gebouwen, automatisch uit fototitels gehaald
- `tramlijnen.csv` - de route van tramlijn 1 (feitelijke gegevens)

## Herkomst van de cijfers
Geteld in het open-databestand van het Regionaal Archief Nijmegen
(NL-NmRAN_Beelddocumenten_v2, CC-BY 4.0, 139.682 records, download 19-12-2026).
Meegeteld: records met een straat in het straatveld, datering t/m 1943,
en een dateringsmarge van hoogstens 15 jaar.

## Vaste nummers
Elke straat heeft een nummer (`S001`) en elk gebouw ook (`G0001`). Verander een
nummer nooit. Voeg je een regel toe, laat `id` dan leeg: het script vult het in.
De kolom `in_brondata` zegt of de regel in het archiefbestand voorkomt ("ja") of
met de hand is toegevoegd ("nee").

## Let op
- De indeling van straten in gebieden is voorlopig. Verbeter waar nodig.
- `gebouwen.csv` is een ruwe kandidatenlijst. Namen komen dubbel voor
  (St. Stevenskerk / Stevenskerk). Een gebouw staat soms bij een straat
  waar het alleen op de achtergrond te zien is.
- Gewone woon- en winkelpanden staan er nog niet in. Het archiefbestand
  heeft geen huisnummers. Die moeten per straat worden toegevoegd.
- `lot_na_1939` is nog leeg ("te onderzoeken"). Bron: Historische @tlas Nijmegen.

## Kolom `lot_na_1939`
bewaard | verwoest feb 1944 | verwoest sep 1944 | gesloopt na 1945 | verbouwd | te onderzoeken

## Kolom `status`
1. geïnventariseerd   - staat op de lijst
2. bronnen verzameld  - referentiefoto's en kaart gekoppeld (documentnummers)
3. massamodel         - volume op de juiste plek en schaal
4. gevel gemodelleerd - ramen, deuren, daklijn
5. gedetailleerd      - materialen, verwering, reclame, straatmeubilair
6. gecontroleerd      - door een tweede persoon vergeleken met de bronnen

## Kolom `betrouwbaarheid_ABC`
A - gedocumenteerd met meerdere foto's of tekeningen
B - deels gedocumenteerd, rest afgeleid
C - afgeleid uit kaart en buurpanden

## Meewerken
Zie `CONTRIBUTING.md` in de hoofdmap.
