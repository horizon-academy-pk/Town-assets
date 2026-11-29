# Generic Kokoro VO: python3 gen_tts3.py kokoro.onnx voices.bin script.json out.wav words.json
# script.json = {"voice":"am_puck","speed":1.12,"lines":[...],"gaps":{"3":0.6}}  (gap AFTER line i, default 0.18)
import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1], sys.argv[2]); S = json.load(open(sys.argv[3]))
lines = S["lines"]; gaps = {int(a): b for a, b in S.get("gaps", {}).items()}
sr=24000; out=[np.zeros(int(sr*0.15))]; words=[]; lt=[]; t=0.15
for i, ln in enumerate(lines):
    a, sr = k.create(ln, voice=S.get("voice","am_puck"), speed=S.get("speed",1.12), lang="en-us")
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0,nz[0]-150):nz[-1]+150]
    d = len(a)/sr; ws = ln.split(); L = sum(len(w)+1 for w in ws); c=0
    lt.append([ln, round(t,2), round(t+d,2)])
    for w in ws:
        s = t + d*c/L; c += len(w)+1; words.append([w.lower(), round(s,2), round(t+d*c/L,2)])
    gap = gaps.get(i, 0.18); out += [a, np.zeros(int(sr*gap))]; t += d + gap
sf.write(sys.argv[4], np.concatenate(out), sr)
json.dump({"words": words, "lines": lt}, open(sys.argv[5], "w"))
for l in lt: print(l)
print(round(t,2))
