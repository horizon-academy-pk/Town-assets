import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1], sys.argv[2])
lines = ["Sam had one goal today.", "The last cookie in Grandma's bakery.", "Plan A. Walk in, casually.", "Grandma saw him instantly.",
         "Plan B. Hide behind the crates.", "Grandma knew.", "Plan C. Send Uncle Joe.", "Uncle Joe ate the cookie.",
         "Sam has a new goal now.", "Revenge."]
sr=24000; out=[np.zeros(int(sr*0.15))]; words=[]; lt=[]; t=0.15
for ln in lines:
    a, sr = k.create(ln, voice="am_puck", speed=1.12, lang="en-us")
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0,nz[0]-150):nz[-1]+150]
    d = len(a)/sr; ws = ln.split(); L = sum(len(w)+1 for w in ws); c=0
    lt.append([ln, round(t,2), round(t+d,2)])
    for w in ws:
        s = t + d*c/L; c += len(w)+1; words.append([w.lower(), round(s,2), round(t+d*c/L,2)])
    gap = {3:0.6,5:0.6,7:1.0}.get(lines.index(ln),0.18)
    out += [a, np.zeros(int(sr*gap))]; t += d + gap
sf.write(sys.argv[3], np.concatenate(out), sr)
json.dump({"words": words, "lines": lt}, open(sys.argv[4], "w"))
for l in lt: print(l)
print(t)
