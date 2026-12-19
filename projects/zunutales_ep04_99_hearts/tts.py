#!/usr/bin/env python3
"""Generate trimmed Kokoro narration clips + assembled VO for ZunuTales.
python3 tts.py  -> build/tts/L*_t.wav, prints durations and internal pauses."""
import json, os, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, "build", "tts")
LINES = json.load(open(os.path.join(HERE, "script.json")))
k = Kokoro(os.path.join(T, "kokoro-v1.0.onnx"), os.path.join(T, "voices-v1.0.bin"))
only = sys.argv[1:]
for ln in LINES:
    if only and ln["id"] not in only: continue
    a, sr = k.create(ln["text"], voice=ln.get("voice", "am_michael"), speed=ln.get("speed", 1.1), lang="en-us")
    idx = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, idx[0] - int(0.02 * sr)): idx[-1] + int(0.05 * sr)]
    sf.write(os.path.join(T, f"{ln['id']}_t.wav"), a, sr)
    env = np.array([np.abs(a[i:i + sr // 100]).max() for i in range(0, len(a), sr // 100)])
    gaps, s = [], None
    for i, v in enumerate(env):
        if v < 0.012 and s is None: s = i
        if v >= 0.012 and s is not None:
            if i - s >= 10: gaps.append((s / 100, i / 100))
            s = None
    print(ln["id"], round(len(a) / sr, 2), gaps)
