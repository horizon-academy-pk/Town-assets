# iy_voice.py <story.json> : Kokoro narration per shot -> audio/sNN.wav + durs.json (clip + pad). Free voice for tests.
import sys, os, json, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
S = json.load(open(sys.argv[1])); D = os.path.dirname(os.path.abspath(sys.argv[1])); os.makedirs(f'{D}/audio', exist_ok=True)
K = os.path.expanduser('~/.kokoro'); k = Kokoro(f'{K}/kokoro-v1.0.int8.onnx', f'{K}/voices-v1.0.bin')
durs = []
for i, sh in enumerate(S['shots']):
    a, sr = k.create(sh['line'], voice=S.get('voice', 'am_michael'), speed=S.get('speed', 1.0), lang='en-us')
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 800): nz[-1] + 1600] if len(nz) else a
    sf.write(f'{D}/audio/s{i:02d}.wav', a, sr); durs.append(round(len(a) / sr + sh.get('pad', S.get('pad', 0.25)), 3))
durs[-1] += 0.6
json.dump(durs, open(f'{D}/durs.json', 'w')); print('durs', durs, 'total', round(sum(durs), 2))
