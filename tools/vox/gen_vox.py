"""Génère les répliques des pilotes (Kyutai Pocket TTS, voix du catalogue), une par fichier WAV.
Lancé sur le Mac par tools/vox/make_vox.sh ; écrit dans $OUT/<perso>_<événement>_<n>.wav"""
import json, os, sys
if sys.platform == "darwin": os.environ.setdefault("HF_HOME", os.path.expanduser("~/models/hf")); os.environ["HF_HUB_OFFLINE"] = "1"
import numpy as np, scipy.io.wavfile, torch
from pocket_tts import TTSModel
out = sys.argv[2]
data = json.load(open(sys.argv[1], encoding='utf-8'))
model = TTSModel.load_model(language='french', temp=0.6)
sr = model.sample_rate
for cid, c in data.items():
    state = model.get_state_for_audio_prompt(c['voice'])
    for ev, lines in c['lines'].items():
        for n, txt in enumerate(lines):
            torch.manual_seed(7 + n)
            a = model.generate_audio(state, txt, frames_after_eos=6).numpy()
            loud = np.nonzero(np.abs(a) > np.abs(a).max() * 0.02)[0]
            if len(loud): a = a[max(0, loud[0] - 600): loud[-1] + 2400]
            f = min(len(a), int(sr * 0.05)); a[-f:] *= np.linspace(1, 0, f)
            scipy.io.wavfile.write(os.path.join(out, f'{cid}_{ev}_{n}.wav'), sr, (a * 32767).astype(np.int16))
            print(cid, ev, n, round(len(a) / sr, 2), flush=True)
