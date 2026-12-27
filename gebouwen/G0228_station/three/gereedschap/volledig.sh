#!/bin/zsh
# Maakt de data voor de kijker met het volledige model (web/volledig) in één keer: bouw, licht en indeling. Publiceert niets.
#
#   three/gereedschap/volledig.sh <commit>          alles achter elkaar
#   three/gereedschap/volledig.sh <commit> --droog  alleen de voorwaarden nakijken en zeggen wat er nog moet gebeuren
#
# <commit> is wat er gebouwd moet worden; de werkmap moet daar precies op staan, zonder losse wijzigingen.
# Alles komt in three/cache/volledig/<commit>/. Stopt hij onderweg, geef dan dezelfde opdracht nog eens: wat klaar is slaat hij over.
#
# Anders dan bij de gewone kijker (alles.sh) bakt Blender hier geen licht. Dat doet een eigen programma op de videokaart (licht/), op
# precies de vorm die de browser krijgt: Blender rondt de vorm bij het uitvoeren niet af, en licht en vorm horen dus altijd bij elkaar.
set -u
cd "${0:A:h}/../.." || exit 1
COMMIT="$(git rev-parse -q --verify "${1:?geef de commit}^{commit}")" || { echo "onbekende commit: $1"; exit 1; }
DROOG="${2:-}"
BAK="$PWD/three/cache/volledig/${COMMIT[1,8]}"; G="$PWD/three/gereedschap"
UIT="$BAK/uit"; LICHT="$BAK/licht"; SITE="$BAK/site"; DELEN="$BAK/delen"; LOG="$BAK/log"
PY=(/Applications/Blender.app/Contents/Resources/*/python/bin/python3*(N))
zeg() { echo "$(date +%H:%M) $*"; }
stop() { zeg "GESTOPT: $*"; exit 1; }
eis() { [ "$DROOG" = "--droog" ] && zeg "LET OP: $*" || stop "$*"; }
vrij() { df -k /System/Volumes/Data | awk 'END{print int($4/1048576)}'; }

[ "$(git rev-parse HEAD)" = "$COMMIT" ] || eis "de werkmap staat op $(git rev-parse --short HEAD), niet op ${COMMIT[1,8]}"
[ -z "$(git status --porcelain --untracked-files=no)" ] || eis "er zijn losse wijzigingen in de werkmap"
for p in node basisu swiftc caffeinate; do whence -p $p > /dev/null || stop "$p is niet gevonden"; done
[ -d "$G/node_modules/meshoptimizer" ] || stop "npm ci in three/gereedschap is nog niet gedaan"
[ -n "${PY[1]:-}" ] || stop "het Python van Blender is niet gevonden"
NODIG=3; [ -f "$UIT/scene.json" ] && NODIG=2           # een hele ronde vraagt onderweg ruim 2 GB (de pagina's, de vorm en het losse licht)
[ "$(vrij)" -ge $NODIG ] || eis "nog maar $(vrij) GB vrij, er is $NODIG GB nodig"
if [ ! -f "$BAK/planten.klaar" ] && pgrep -x Blender > /dev/null; then eis "er draait al een Blender"; fi

stap() {  # stap <naam> <opdracht...>: slaat over wat klaar is; het log per stap in $LOG
  local naam="$1"; shift
  if [ -f "$BAK/$naam.klaar" ]; then zeg "$naam: was al klaar"; return; fi
  if [ "$DROOG" = "--droog" ]; then zeg "$naam: moet nog"; return; fi
  # elke stap leest zijn eigen scripts: is daar intussen iets aan veranderd, dan hoort de uitkomst niet meer bij deze commit
  git diff --quiet "$COMMIT" -- . ':(exclude)*.md' ':(exclude)three/web' && git diff --quiet "$COMMIT" -- three/web/volledig/lopen.js || stop "de bouwcode of het gereedschap is veranderd sinds ${COMMIT[1,8]}"
  mkdir -p "$LOG"
  local t=$SECONDS
  zeg "$naam: begint ($(vrij) GB vrij)"
  "$@" >> "$LOG/$naam.log" 2>&1 || { tail -5 "$LOG/$naam.log" | cut -c1-300; stop "$naam mislukte, zie $LOG/$naam.log"; }
  touch "$BAK/$naam.klaar"
  zeg "$naam: klaar in $(( (SECONDS - t) / 60 )) min"
}

blender() { mkdir -p "$UIT"; caffeinate -i ../../scripts/blender.sh --background --python-exit-code 1 --python bouw.py -- "$@" --uit "$UIT"; }
krimp() { ditto --noclone --hfsCompression "$1" "$1.klein" && mv -f "$1.klein" "$1"; }      # gecomprimeerd op schijf, voor elk programma gewoon te lezen
bouw() { THREE_VOLLEDIG=1 blender --three && [ -s "$UIT/scene.json" ] && krimp "$UIT/buiten.glb" && krimp "$UIT/binnen.glb"; }      # samen 570 MB, wordt 180
planten() { blender --three-planten && [ -s "$UIT/planten.json" ]; }
planten_in() { THREE_UIT="$UIT" THREE_SITE="$SITE" node "$G/pak.mjs" --alleen-planten; }
programma() {
  # Op sommige Macs staat dezelfde module twee keer in de Command Line Tools ("redefinition of module 'SwiftBridging'"): dan de ene overslaan.
  swiftc -O -o "$BAK/lichtprog" "$G/licht/licht.swift" -framework Metal && return 0
  local map=/Library/Developer/CommandLineTools/usr/include/swift
  : > "$BAK/leeg.modulemap"
  echo "{ \"version\": 0, \"case-sensitive\": \"false\", \"roots\": [ { \"type\": \"directory\", \"name\": \"$map\", \"contents\": [ { \"type\": \"file\", \"name\": \"module.modulemap\", \"external-contents\": \"$BAK/leeg.modulemap\" } ] } ] }" > "$BAK/overlay.yaml"
  swiftc -O -vfsoverlay "$BAK/overlay.yaml" -Xcc -ivfsoverlay -Xcc "$BAK/overlay.yaml" -o "$BAK/lichtprog" "$G/licht/licht.swift" -framework Metal
}
achterkant() {   # vlakken die je van achteren ziet krijgen een achterkant; daarna de vorm opnieuw, nu met die achterkanten
  export THREE_UIT="$UIT" THREE_LICHT="$LICHT" LICHT_METAL="$G/licht/licht.metal"
  rm -f "$UIT"/achterkant.{bin,json}
  node "$G/licht_vorm.mjs" && node "$G/achterkanten.mjs" ogen && "$BAK/lichtprog" kanten "$LICHT" "$LICHT/ogen.json" 262144 && node "$G/achterkanten.mjs" maak && node "$G/licht_vorm.mjs"
}
licht() { export LICHT_METAL="$G/licht/licht.metal"; "$BAK/lichtprog" dubbel "$LICHT" && "${PY[1]}" -W ignore "$G/voorrang.py" "$LICHT" "$UIT" && caffeinate -i "$BAK/lichtprog" bak "$LICHT" 1024 6; }
opslag() { "${PY[1]}" -W ignore "$G/licht_opslag.py" "$LICHT" "$UIT" && rm -f "$LICHT"/licht_*.bin "$LICHT/vorm.bin" "$LICHT/dubbel.bin"; }     # licht_vorm.mjs maakt de vorm in 10 s opnieuw
delen() { THREE_UIT="$UIT" THREE_LICHT="$LICHT" THREE_SITE="$SITE" THREE_DELEN="$DELEN" caffeinate -i node "$G/delen.mjs" alles; }
geluid() { THREE_UIT="$UIT" THREE_DELEN="$DELEN" caffeinate -i node "$G/geluid/galm.mjs" "$BAK/geluid" && rm -rf "$BAK/geluid"; }      # hoe het station klinkt: 6 min op de videokaart

zeg "volledig model van versie ${COMMIT[1,8]}, uitvoer in $BAK"
stap bouw bouw
stap planten planten
stap planten_in planten_in
stap programma programma
stap achterkant achterkant
stap licht licht
stap opslag opslag
stap delen delen
stap geluid geluid
[ "$DROOG" = "--droog" ] && exit 0
# klank.bin en galm.bin zijn uitgerekend met een bouw: van een andere bouw klinkt een verbouwde hal nog als de oude
THREE_DELEN="$DELEN" node "$G/delen.mjs" keur > "$LOG/keur.log" 2>&1 || { grep '^Error' "$LOG/keur.log"; stop "het geluid hoort niet bij dit model. Haal $BAK/geluid.klaar weg en geef dezelfde opdracht nog eens"; }
zeg "KLAAR. Niet gepubliceerd: de data staat in $DELEN. Met \"node delen.mjs site\" komt de pagina erbij, in $SITE/volledig"
