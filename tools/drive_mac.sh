#!/bin/bash
# Lance tools/drive_mac.mjs sur le Mac avec un petit serveur web local.
# Depuis la VM : bash ../Youtube/_commun/tools/onmac.sh bash tools/drive_mac.sh <scenario.json> <dossier_captures> ["paramètres d'URL"]
cd "$(dirname "$0")/.."
export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH
python3 -m http.server 8799 >/dev/null 2>&1 &
SRV=$!
sleep 1
mkdir -p "$2"
node tools/drive_mac.mjs "$1" "$2" "$3"
kill $SRV
