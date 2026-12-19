"""Sound mix for episode.py from real repo SFX (sfx/). Writes sound.wav (48k stereo)."""
import subprocess, numpy as np, math, os
D = os.path.dirname(os.path.abspath(__file__)); SR = 48000; FPS = 30; N = 405
out = np.zeros((int((N / FPS + 1.0) * SR), 2), np.float32)
def load(n):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/sfx/{n}.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2)
def put(frame, n, gain=1., start=0., dur=None, pan=0., fade=.02, rate=1.0):
    a = load(n); a = a[int(start * SR):]
    if dur: a = a[:int(dur * SR)]
    if rate != 1.0:
        idx = np.arange(0, len(a) - 1, rate); a = np.stack([np.interp(idx, np.arange(len(a)), a[:, c]) for c in (0, 1)], 1)
    a = a.copy(); fl = int(fade * SR)
    if len(a) > 2 * fl: a[-fl:] *= np.linspace(1, 0, fl)[:, None]; a[:fl] *= np.linspace(0, 1, fl)[:, None]
    a[:, 0] *= gain * min(1, 1 - pan); a[:, 1] *= gain * min(1, 1 + pan)
    i = int(frame / FPS * SR); j = min(len(out), i + len(a)); out[i:j] += a[:j - i]

# ambience: crickets outside, muffled inside
for f0, f1, g in ((0, 72, .55), (72, 336, .14), (336, N, .55)):
    seg = load('crickets_g1'); L = int((f1 - f0) / FPS * SR); rep = np.tile(seg, (L // len(seg) + 1, 1))[:L].copy()
    fl = int(.15 * SR); rep[:fl] *= np.linspace(0, 1, fl)[:, None]; rep[-fl:] *= np.linspace(1, 0, fl)[:, None]
    i = int(f0 / FPS * SR); out[i:i + L] += rep * g
# soft tip-toe steps exactly where each glide foot lands (same maths as episode.path / glide)
W0, W1 = 70, 190
def ease(a, b, t):
    u = max(0, min(1, (t - a) / (b - a))); return u * u * (3 - 2 * u)
prev = {}
for f in range(W0, W1 + 1):
    u = ease(W0, W1, f) * .15 + max(0, min(1, (f - W0) / (W1 - W0))) * .85
    ph = (u * (3.3 + .38)) / .42 * math.pi
    for side, off, pan in (('l', 0, -.25), ('r', math.pi, .25)):
        c = math.cos(ph + off); land = prev.get(side, 1) > 0 >= c and math.sin(ph + off) > 0
        if land: put(f, 'footsteps_concrete_2', .38, .523, .2, pan, rate=1.15)
        prev[side] = c
put(224, 'glass', .28, .074, .09)                     # glass set down: tiny tink
put(224, 'metal_click_g1', .22, .62, .12)
put(258, 'whoosh_3', .35)                              # turning away
put(268, 'punch_g2', .55, .2, .3)                      # elbow bump
put(274, 'whistle_fall_g2', .4, .45, .75, fade=.05)    # falling whistle
put(293, 'glass', 1.0)                                 # smash
put(293, 'water_splash_1', .55, 0, 1.2, fade=.2)
put(352, 'metal_click_g1', .55, 2.62, .25)             # light switch in the other room
put(360, 'dog_bark_1', .7, 0, 1.0, .3)
pk = np.abs(out).max(); out *= .89 / pk if pk > .89 else 1
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', f'{D}/sound.wav'], input=out.tobytes())
print('sound.wav', out.shape[0] / SR)
