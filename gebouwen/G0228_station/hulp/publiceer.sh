#!/bin/sh
# Maakt van voorbeeld/ een map voor GitHub Pages: alleen wat de demopagina nodig heeft.
# De PNG-beelden worden JPEG (kleiner voor een telefoon); de pagina verwijst daar dan naar.
# Gebruik:  gebouwen/G0228_station/hulp/publiceer.sh <doelmap>
# De doelmap is daarna de inhoud van de branch gh-pages.
set -e
HIER="$(cd "$(dirname "$0")/.." && pwd)"
DOEL="$1"
[ -n "$DOEL" ] || { echo "Geef een doelmap op."; exit 1; }
mkdir -p "$DOEL"
cp "$HIER/voorbeeld/station_web.glb" "$HIER/voorbeeld/interieur_web.glb" "$HIER/voorbeeld/lucht.jpg" "$HIER/voorbeeld/hemel.jpg" "$HIER/voorbeeld/uitzicht.jpg" "$DOEL/"
for png in "$HIER"/voorbeeld/*.png; do
  naam="$(basename "$png" .png)"
  sips -s format jpeg -s formatOptions 82 -Z 1920 "$png" --out "$DOEL/$naam.jpg" >/dev/null
done
sed 's/\.png"/.jpg"/g' "$HIER/voorbeeld/index.html" > "$DOEL/index.html"
touch "$DOEL/.nojekyll"
du -sh "$DOEL" | awk '{print "Pagina klaar in " $2 ": " $1}'
