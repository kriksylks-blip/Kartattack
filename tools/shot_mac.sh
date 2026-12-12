#!/bin/bash
# Capture d'écran du jeu avec le Chrome du Mac (WebGL), sans fenêtre.
# Depuis la VM : bash ../Youtube/_commun/tools/onmac.sh bash tools/shot_mac.sh <sortie.png> ["paramètres d'URL"] [attente_ms]
cd "$(dirname "$0")/.."
OUT="${1:-assets/raw/shot.png}"; Q="${2:-}"; WAIT="${3:-12000}"
PORT=8799
python3 -m http.server $PORT >/dev/null 2>&1 &
SRV=$!
sleep 1
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu-sandbox --use-angle=metal \
  --enable-unsafe-swiftshader --hide-scrollbars --window-size=1280,720 --virtual-time-budget=$WAIT \
  --enable-logging=stderr --v=0 --user-data-dir="$(mktemp -d)" \
  --screenshot=/tmp/kart_shot.png "http://localhost:$PORT/?$Q" 2>&1 | grep -aE "CONSOLE|Uncaught|rror" | grep -v "no image data" | head -20
cp /tmp/kart_shot.png "$OUT"
kill $SRV
ls -la "$OUT"
