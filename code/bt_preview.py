# bt_preview.py - acting preview: fast frames (BT_ENGINE=WORKBENCH BT_NOSET=1 BT_STEP=2) -> mp4 with the voice + sheets
# usage: python3 bt_preview.py <story.json> <frames dir> [--sheets]   -> <work>/preview.mp4 (+ <work>/acting/sNN.jpg)
# Every sheet tile shows the time and the word being spoken, so beats can be checked against the voice.
import sys, os, json, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw
import bt_act
SP = os.path.abspath(sys.argv[1]); WORK = os.path.dirname(SP); FR = os.path.abspath(sys.argv[2]); JS = json.load(open(SP)); FPS = JS.get('fps', 24)
DURS = json.load(open(os.path.join(WORK, 'durs.json')))
LAND = str(JS.get('aspect', '9:16')).replace(' ', '') in ('16:9', 'landscape', 'wide')   # Dec 16: 16:9 previews/sheets
tmp = os.path.join(WORK, '_pv'); os.makedirs(tmp, exist_ok=True)
lst = []; audio = []; sr = 24000; last = None
for i, sh in enumerate(JS['shots']):
    fs = sorted((glob.glob(f'{FR}/s{i:02d}_*.png') or glob.glob(f'{FR}/s{i:02d}_*.jpg')))
    if not fs: continue
    last = fs[-1]
    n = max(1, round(DURS[i]*FPS)); step = max(1, n//max(1, len(fs))) if len(fs) > 1 else n
    for k, f in enumerate(fs):
        nxt = int(os.path.basename(fs[k+1])[4:8]) if k+1 < len(fs) else n
        cur = int(os.path.basename(f)[4:8]); lst.append(f"file '{f}'\nduration {(nxt-cur)/FPS:.4f}")
    w = os.path.join(WORK, 'audio', f's{i:02d}.wav'); seg = np.zeros(int(DURS[i]*sr))
    if os.path.exists(w):
        x, r = sf.read(w); x = x.mean(1) if x.ndim > 1 else x
        if r != sr: x = np.interp(np.arange(0, len(x)*sr/r)*r/sr, np.arange(len(x)), x)
        seg[:min(len(seg), len(x))] = x[:len(seg)]
    audio.append(seg)
lst.append(f"file '{last}'")
open(f'{tmp}/list.txt', 'w').write('\n'.join(lst)); sf.write(f'{tmp}/a.wav', np.concatenate(audio), sr)
out = os.path.join(WORK, 'preview.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-i', f'{tmp}/a.wav', '-vf', 'fps=24,scale=' + ('640:360' if LAND else '270:480') + ',format=yuv420p',
                '-c:v', 'libx264', '-crf', '26', '-c:a', 'aac', '-b:a', '96k', '-shortest', out])
print('preview', out)
if '--sheets' in sys.argv:   # one sheet per shot: 8 moments, labelled with time + spoken word
    od = os.path.join(WORK, 'acting'); os.makedirs(od, exist_ok=True)
    for i, sh in enumerate(JS['shots']):
        fs = sorted((glob.glob(f'{FR}/s{i:02d}_*.png') or glob.glob(f'{FR}/s{i:02d}_*.jpg')))
        if not fs: continue
        W = bt_act.words(sh.get('line', ''), os.path.join(WORK, 'audio', f's{i:02d}.wav'), DURS[i])
        pick = [fs[round(k*(len(fs)-1)/7)] for k in range(8)] if len(fs) >= 8 else fs
        tw, th = (320, 180) if LAND else (180, 320); img = Image.new('RGB', (tw*len(pick), th+40), (20, 20, 24)); d = ImageDraw.Draw(img)
        for k, f in enumerate(pick):
            t = int(os.path.basename(f)[4:8])/FPS; wd = ([w for w in W if w[1] <= t] or [('', 0, 0)])[-1][0]
            img.paste(Image.open(f).convert('RGB').resize((tw, th)), (k*tw, 0)); d.text((k*tw+4, th+4), f'{t:.2f}s', fill=(255, 255, 0)); d.text((k*tw+4, th+20), wd, fill=(160, 220, 255))
        d.text((4, 4), f'#{i} {sh.get("line", "")[:60]}', fill=(255, 255, 255))
        img.save(f'{od}/s{i:02d}.jpg', quality=82)
    print('sheets', od)
