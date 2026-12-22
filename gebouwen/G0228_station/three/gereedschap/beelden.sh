#!/bin/sh
# Rendert de beelden onder de kijker opnieuw uit het huidige model, zoals de eerste versie ze toont:
# de fotoreeks (echte lens, scherptediepte), de hal vanaf de standpunten van de archieffoto's, de doorsnede,
# de eindrender, het model vanaf de standpunten van GN8177, F33007 en GN44447, en de betrouwbaarheidskaart.
# Schrijft PNG naar three/uit/beelden/ (niet in git); pak.mjs maakt er JPEG van in site/beelden/.
#
# Gebruik:  gebouwen/G0228_station/three/gereedschap/beelden.sh
# Duur op de Mac mini M1: ongeveer een uur (de fotoreeks alleen al 35 tot 40 minuten).
set -e
GEBOUW="$(cd "$(dirname "$0")/../.." && pwd)"
REPO="$(git -C "$GEBOUW" rev-parse --show-toplevel)"
UIT="$GEBOUW/three/uit/beelden"
mkdir -p "$UIT"
bouw() {
  echo "== bouw.py $* ($(date +%H:%M))"
  "$REPO/scripts/blender.sh" --background --python "$GEBOUW/bouw.py" -- "$@" --uit "$UIT"
}
bouw --fotos
bouw --interieur --render F33161,F65731,F65730,F33162,doorsnede
bouw --render eindrender,GN8177,F33007,GN44447
bouw --render geen --betrouwbaarheid
echo "== klaar ($(date +%H:%M)): $(ls "$UIT"/*.png | wc -l | tr -d ' ') beelden in $UIT"
