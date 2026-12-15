# Song -> per-frame mouth-open curve (vocal band 250-3200 Hz) + bass-onset beats, for lip-sync and cuts.
# usage: python3 -I song_curve.py song.wav out.json [fps=30]
import sys, json, wave, subprocess, numpy as np
src, out = sys.argv[1], sys.argv[2]
fps = int(sys.argv[3]) if len(sys.argv) > 3 else 30
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "22050", "/tmp/_mono.wav"], check=True)
w = wave.open("/tmp/_mono.wav"); sr = 22050
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
hop = sr // fps; n = len(x) // hop; win = np.hanning(2048); f = np.fft.rfftfreq(2048, 1 / sr)
band = (f > 250) & (f < 3200); low = (f > 40) & (f < 160); voc = []; bass = []
for i in range(n):
    c = i * hop + hop // 2; seg = x[max(0, c - 1024):c + 1024]
    seg = np.pad(seg, (0, 2048 - len(seg)))
    S = np.abs(np.fft.rfft(seg * win)); voc.append(S[band].sum()); bass.append(S[low].sum())
voc = np.array(voc); bass = np.array(bass)
v = np.clip((voc / np.percentile(voc, 95) - 0.25) / 0.75, 0, 1)
v = np.convolve(v, [0.25, 0.5, 0.25], "same")
d = np.maximum(0, np.diff(bass, prepend=bass[0])); d /= d.max()
on = [i for i in range(2, n - 2) if d[i] > 0.35 and d[i] == d[i - 2:i + 3].max()]
json.dump({"mouth": [round(float(a), 3) for a in v], "beats": [round(i / fps, 3) for i in on], "dur": len(x) / sr}, open(out, "w"))
print("beats:", [round(i / fps, 2) for i in on])
