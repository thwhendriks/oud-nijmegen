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
cp "$HIER/voorbeeld/station_web.glb" "$HIER/voorbeeld/interieur_web.glb" "$HIER/voorbeeld/lucht.hdr" "$HIER/voorbeeld/hemel.jpg" "$HIER/voorbeeld/uitzicht.jpg" "$DOEL/"
# Voor telefoons (weinig geheugen voor texturen): de hemelbeelden op 2048 px, en van elk model een lichte
# versie met texturen van 1024 px. De pagina neemt de lichte modellen alleen als de gewone niet wilden laden.
for beeld in hemel uitzicht; do
  sips -Z 2048 -s format jpeg -s formatOptions 85 "$HIER/voorbeeld/$beeld.jpg" --out "$DOEL/${beeld}_klein.jpg" >/dev/null
done
for model in station_web interieur_web; do
  python3 "$HIER/hulp/maak_klein.py" "$DOEL/$model.glb" "$DOEL/${model}_klein.glb" 1024
done
for png in "$HIER"/voorbeeld/*.png; do
  naam="$(basename "$png" .png)"
  sips -s format jpeg -s formatOptions 82 -Z 1920 "$png" --out "$DOEL/$naam.jpg" >/dev/null
done
sed 's/\.png"/.jpg"/g' "$HIER/voorbeeld/index.html" > "$DOEL/index.html"
touch "$DOEL/.nojekyll"
du -sh "$DOEL" | awk '{print "Pagina klaar in " $2 ": " $1}'
