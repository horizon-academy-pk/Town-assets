"""bt_vo.py - free Kokoro voices for a job (Dec 10 2026).
usage: python3 bt_vo.py <job dir>   (reads lines.txt 'voice|line' per shot, writes audio/orig/sNN.wav + audio/sNN.wav)
then:  python3 bt_post.py <story.json> --voicefx   (tempo/pitch from the story, per-shot vtempo/vpitch)
Only lines whose wav is missing are made (delete a wav to remake it)."""
import sys, os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
VOICES = {'hawk': ('am_liam', 'en-us', 1.0), 'brooks': ('am_michael', 'en-us', 1.0), 'viper': ('bm_george', 'en-gb', 0.95),
          'soldier': ('am_eric', 'en-us', 1.05), 'reed': ('am_onyx', 'en-us', 0.95)}
KD = os.environ.get('KOKORO', '/home/claude/kokoro')
job = sys.argv[1]
if os.path.exists(f'{job}/voices.json'):   # Dec 16 long videos: per-job cast voices {"leo": ["af_sky", "en-us", 1.0], ...}
    import json; VOICES.update({k: tuple(v) for k, v in json.load(open(f'{job}/voices.json')).items()}); aud = f'{job}/audio'; od = f'{aud}/orig'; os.makedirs(od, exist_ok=True)
K = Kokoro(f'{KD}/kokoro-v1.0.onnx', f'{KD}/voices-v1.0.bin')
for i, ln in enumerate(open(f'{job}/lines.txt').read().strip().split('\n')):
    who, text = ln.split('|', 1); o = f'{od}/s{i:02d}.wav'
    if os.path.exists(o) or not text.strip(): continue   # empty line = silent action shot (uses the shot's dur)
    v, lang, sp = VOICES.get(who, VOICES['hawk']); text = text.replace('...', ',')
    a, sr = K.create(text, voice=v, speed=sp, lang=lang); raw = f'{od}/_r.wav'; sf.write(raw, a, sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af',
                    'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
                    'silenceremove=stop_periods=-1:stop_duration=0.12:stop_threshold=-45dB', o], check=True)
    os.remove(raw); print(i, who, round(sf.info(o).duration, 2), text)
