#!/bin/sh
# Zet three/site/ als map three/ op de branch gh-pages, naast de bestaande demopagina.
# Raakt niets anders aan op gh-pages: alleen de map three/ wordt vervangen.
# Haalt gh-pages vlak voor het pushen op, en pusht nooit met geweld. Wijst de push af
# (iemand anders was net eerder), dan opnieuw ophalen en het nog eens proberen.
#
# Gebruik:  gebouwen/G0228_station/three/gereedschap/publiceer.sh "<bericht>"
set -e
HIER="$(cd "$(dirname "$0")/.." && pwd)"
SITE="$HIER/site"
BERICHT="${1:-Three.js-kijker station Nijmegen (G0228)}"
[ -f "$SITE/index.html" ] || { echo "Geen $SITE/index.html: draai eerst pak.mjs"; exit 1; }
REPO="$(git -C "$HIER" rev-parse --show-toplevel)"
WERK="$(mktemp -d)/gh-pages"
BRON="$(git -C "$REPO" rev-parse --short HEAD)"
for poging in 1 2 3; do
  git -C "$REPO" fetch -q origin gh-pages
  rm -rf "$WERK"
  git -C "$REPO" worktree add -q --detach "$WERK" origin/gh-pages
  rm -rf "$WERK/three"
  mkdir -p "$WERK/three"
  cp -R "$SITE/." "$WERK/three/"
  git -C "$WERK" add -A three
  if git -C "$WERK" diff --cached --quiet; then
    echo "Niets veranderd in three/."
    git -C "$REPO" worktree remove --force "$WERK"
    exit 0
  fi
  # alleen three/ mag veranderd zijn
  if git -C "$WERK" diff --cached --name-only | grep -v '^three/' >/dev/null; then
    echo "Er zou iets buiten three/ veranderen; gestopt."
    git -C "$REPO" worktree remove --force "$WERK"
    exit 1
  fi
  git -C "$WERK" commit -q -m "$BERICHT

Gebouwd uit $BRON (map gebouwen/G0228_station/three). Alleen de map three/ is gewijzigd.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
  if git -C "$WERK" push -q origin HEAD:gh-pages; then
    echo "Gepubliceerd: $(git -C "$WERK" rev-parse --short HEAD)"
    git -C "$REPO" worktree remove --force "$WERK"
    exit 0
  fi
  echo "Push afgewezen (gh-pages was intussen veranderd); opnieuw ophalen."
  git -C "$REPO" worktree remove --force "$WERK"
  sleep 5
done
echo "Drie keer afgewezen; niet gepubliceerd."
exit 1
