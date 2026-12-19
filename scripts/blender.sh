#!/usr/bin/env bash
# Start Blender, waar het ook staat. Gebruik: scripts/blender.sh --background --python bouw.py
# Zet de variabele BLENDER als Blender op een andere plek staat.
set -euo pipefail
if [ -n "${BLENDER:-}" ]; then
  exec "$BLENDER" "$@"
elif command -v blender >/dev/null 2>&1; then
  exec blender "$@"
elif [ -x "/Applications/Blender.app/Contents/MacOS/Blender" ]; then
  exec "/Applications/Blender.app/Contents/MacOS/Blender" "$@"
else
  echo "Blender is niet gevonden. Installeer Blender (blender.org) of zet BLENDER=/pad/naar/blender." >&2
  exit 127
fi
