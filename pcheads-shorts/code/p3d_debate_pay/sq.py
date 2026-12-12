import sys, numpy as np, soundfile as sf
import os
MAXP=float(os.environ.get("MAXP","0.14"))
for p in sys.argv[1:]:
    a, sr = sf.read(p); w = int(0.02*sr)
    r = np.array([np.sqrt(np.mean(a[i:i+w]**2)) for i in range(0, len(a)-w, w)]); q = r < 0.01
    keep = np.ones(len(a), bool); i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j-i)*0.02 > MAXP and i > 0 and j < len(q): keep[i*w + int(MAXP/2*sr): j*w - int(MAXP/2*sr)] = False
            i = j
        else: i += 1
    b = a[keep]; idx = np.where(np.abs(b) > 0.01)[0]
    if len(idx): b = b[max(0, idx[0]-int(0.03*sr)): idx[-1]+int(0.08*sr)]
    sf.write(p, b, sr); print(p, round(len(a)/sr,2), '->', round(len(b)/sr,2))
