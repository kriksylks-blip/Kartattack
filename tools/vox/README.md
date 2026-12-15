# Voix des pilotes

1. Répliques par pilote et par événement : `lines.json` (voix Kyutai du catalogue pour chacun).
2. Génération (dans la VM : le Mac n'a pas les voix du catalogue, son réseau bloque Hugging Face) :
   `PYTHONUTF8=1 uv run --project C:/Users/jeaili/Documents/Kyutai python tools/vox/gen_vox.py tools/vox/lines.json <dossier_wav>`
3. Hauteur et effet par pilote, puis MP3 dans `assets/audio/vox/` (ffmpeg) :
   renard ×1,2 · Bolt ×1,12 + robot (afftfilt) + écho · Kiki ×1,38 · Rex ×1,25 + grain (acrusher) · Nova ×1,14 · Zip ×1,3
   (`asetrate=24000*r,aresample=24000,…,highpass=f=120,loudnorm=I=-14:TP=-1`, mono 56 kb/s).
Le jeu attend `assets/audio/vox/<perso>_<événement>_<n>.mp3` (nombres par événement : `VOX_N` dans index.html).
