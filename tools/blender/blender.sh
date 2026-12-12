#!/bin/bash
# Lance un script Blender sans fenêtre (sur le Mac) : bash tools/blender/blender.sh <script.py> <sortie> [arguments...]
# Depuis la VM : bash ../Youtube/_commun/tools/onmac.sh bash tools/blender/blender.sh tools/blender/arch.py assets/models
cd "$(dirname "$0")/../.."
SCRIPT="$1"; shift
OUT="$1"
case "$OUT" in /*) OUTABS="$OUT" ;; *) OUTABS="$(pwd)/$OUT" ;; esac
mkdir -p "$OUTABS"
mkdir -p assets/raw/blender
LOG="assets/raw/blender/blender.log"
"/Applications/Blender.app/Contents/MacOS/Blender" -b --factory-startup -P "$SCRIPT" -- "$OUTABS" "${@:2}" > "$LOG" 2>&1
CODE=$?
grep -a -E "BLENDER|Error|Traceback|error:|line [0-9]+" "$LOG" | head -40
echo "code $CODE"
