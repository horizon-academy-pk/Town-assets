# iy_post.py <story.json> --final : frames fr/sNN_FFFF.jpg + audio/sNN.wav -> <slug>.mp4 (1080x1920 30fps) + chk.jpg
# Captions (2-3 words, white Poppins Bold with black outline, key words yellow), narration, real SFX (insideyou/sfx), music bed.
import sys, os, json, glob, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SP = os.path.abspath(sys.argv[1]); WD = os.path.dirname(SP); S = json.load(open(SP))
TA = os.environ.get('BT_ASSETS', '/home/claude/town-assets'); IYH = os.environ.get('IY_HOME', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS = S.get('fps', 30); OW, OH = 1080, 1920; SR = 48000
DURS = json.load(open(f'{WD}/durs.json'))
def find(*c):
    for p in c:
        h = sorted(glob.glob(p, recursive=True))
        if h: return h[0]
def font(sz): return ImageFont.truetype(find('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', f'{TA}/fonts/Poppins-Bold.ttf', f'{WD}/../fonts/Poppins-Bold.ttf'), sz)
def load_audio(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()

# ---- caption chunks: words spread over the clip by length
def chunks(sh, t0, clip):
    words = sh['line'].split(); hot = {h.lower().strip('.,?!') for h in sh.get('hot', [])}
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 3 or w[-1] in '.,?!' or sum(len(x) for x in cur) > 14: groups.append(cur); cur = []
    if cur: groups.append(cur)
    tot = sum(len(' '.join(g)) for g in groups) or 1; t = t0 + 0.05; out = []
    for g in groups:
        d = clip * len(' '.join(g)) / tot; out.append((t, t + d, g, hot)); t += d
    return out

F_CAP = font(92)
def draw_caption(im, g, hot):
    d = ImageDraw.Draw(im); words = [w.upper() for w in g]
    ws = [d.textlength(w + ' ', font=F_CAP) for w in words]; total = sum(ws) - d.textlength(' ', font=F_CAP)
    lines = [list(range(len(words)))] if total < OW * 0.86 else [list(range(len(words) // 2 + len(words) % 2)), list(range(len(words) // 2 + len(words) % 2, len(words)))]
    y = int(OH * 0.70)
    for ln in lines:
        lw = sum(ws[i] for i in ln) - d.textlength(' ', font=F_CAP); x = (OW - lw) / 2
        for i in ln:
            col = (255, 222, 40) if words[i].lower().strip('.,?!') in hot else (255, 255, 255)
            d.text((x, y), words[i], font=F_CAP, fill=col, stroke_width=9, stroke_fill=(0, 0, 0)); x += ws[i]
        y += 112

def final():
    frames = sorted(glob.glob(f'{WD}/fr/s*_*.jpg'))
    starts = np.cumsum([0] + DURS[:-1]); total = sum(DURS)
    caps = []
    for i, sh in enumerate(S['shots']):
        a = f'{WD}/audio/s{i:02d}.wav'; clip = (len(load_audio(a)) / SR) if os.path.exists(a) else DURS[i]
        caps += chunks(sh, starts[i] + 0.1, clip)
    # ---- video: draw captions on the rendered frames, encode once
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', f'{WD}/_v.mp4'], stdin=subprocess.PIPE)
    k = 0
    for i in range(len(S['shots'])):
        fs = sorted(glob.glob(f'{WD}/fr/s{i:02d}_*.jpg'))
        for f in fs:
            t = starts[i] + (int(f[-8:-4]) - 1) / FPS
            im = Image.open(f).convert('RGB')
            if im.size != (OW, OH): im = im.resize((OW, OH), Image.LANCZOS)
            c = next((c for c in caps if c[0] <= t < c[1]), None)
            if c and S.get('captions', True): draw_caption(im, c[2], c[3])
            ff.stdin.write(im.tobytes()); k += 1
    ff.stdin.close(); ff.wait()
    # ---- audio
    n = int((k / FPS) * SR) + SR; mix = np.zeros(n, np.float32)
    def put(x, t, g=1.0):
        a = int(t * SR); x = x[:max(0, n - a)]; mix[a:a + len(x)] += x * g
    for i, sh in enumerate(S['shots']):
        a = f'{WD}/audio/s{i:02d}.wav'
        if os.path.exists(a): put(load_audio(a), starts[i] + 0.1, 1.0)
        for s in sh.get('sfx', []):
            nm, _, at = s.partition('@'); p = find(f'{TA}/insideyou/sfx/{nm}.mp3', f'{IYH}/sfx/{nm}.mp3', f'{WD}/sfx/{nm}.mp3')
            if p:
                x = load_audio(p)[: int(SR * sh.get('sfxMax', 2.5))]; fl = min(len(x), int(SR * 0.25))
                if fl: x[-fl:] *= np.linspace(1, 0, fl)
                put(x, starts[i] + float(at or 0), sh.get('sfxGain', 0.55))
    mp = find(f'{TA}/insideyou/music/{S.get("music", "curious_kitten")}.*', f'{IYH}/music/{S.get("music", "curious_kitten")}.*', f'{WD}/music/{S.get("music", "curious_kitten")}.*')
    if mp:
        m = load_audio(mp); m = np.tile(m, int(math.ceil(n / max(len(m), 1))))[:n] * S.get('musicGain', 0.12)
        fo = int(SR * 1.2); m[-fo:] *= np.linspace(1, 0, fo); mix += m
    pk = np.max(np.abs(mix)) or 1; mix = mix / max(pk, 1.0) * 0.95
    import soundfile as sf; sf.write(f'{WD}/_a.wav', mix, SR)
    out = f'{WD}/{S["slug"]}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{WD}/_v.mp4', '-i', f'{WD}/_a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    subprocess.run(f'ffmpeg -v error -y -i {out} -vf "fps=2,scale=180:-1,tile=8x4" -frames:v 1 {WD}/chk.jpg', shell=True)
    print('FINAL', out, k, 'frames')

if __name__ == '__main__':
    if '--final' in sys.argv: final()
