# post.py picture.mp4 out.mp4 [--photo photo.jpg] [--final]
# captions (word chunks timed to the measured voice), phone-screen inserts, title cards, original score, real SFX, end photo
import sys, os, subprocess, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
TA = os.environ.get('BT_ASSETS', '/home/claude/town-assets')
args = sys.argv[1:]; PIC, OUTF = args[0], args[1]
PHOTO = args[args.index('--photo')+1] if '--photo' in args else None
FINAL = '--final' in args
VO = os.environ.get('VO', '/home/claude/walter/audio/cloned_voice.mp3')
W, H = (1080, 1920) if FINAL else (360, 640); SC = W/1080
FPS = 30; END3D = 97.4; ENDCARD = 3.4; TOTAL = END3D+ENDCARD
F = TA+'/fonts/Poppins-'
def font(w, s): return ImageFont.truetype(F+w+'.ttf', int(s*SC))

# ---- measured speech segments (silencedetect on the cloned voice) -> caption chunks
SEG = [(0.0, 6.0, "At midnight, a twenty-year-old college student started walking. He had *twenty* *miles* to go, and only a few hours to get there."),
       (7.07, 8.60, "His name was *Walter* *Carr.*"),
       (8.83, 14.65, "He lived in Homewood, Alabama, and the next morning was the *first* *day* of his new job with a moving company called Bellhops."),
       (15.01, 16.97, "But the night before, his car *broke* *down.*"),
       (17.31, 18.56, "He tried to find a ride."), (18.73, 19.91, "*Nobody* could take him."),
       (20.26, 22.31, "Most people would have called in and said sorry."), (22.70, 23.39, "Walter *didn't.*"),
       (24.06, 24.93, "He checked the map,"), (25.23, 27.44, "packed a few things, and stepped out into the *dark.*"),
       (28.51, 30.53, "Hour after hour, he kept walking."), (30.69, 31.71, "*Empty* roads."), (31.89, 32.96, "*Silent* streets."),
       (33.41, 36.43, "Nothing but streetlights and the sound of his own footsteps."),
       (36.79, 43.00, "His legs started to *hurt.* Around *four* in the morning, after about *fourteen* *miles,* he finally sat down to rest."),
       (43.35, 45.81, "And that's when a *police* *car* pulled up beside him."),
       (46.88, 49.47, "The officer asked what he was doing out there at that hour."),
       (49.63, 50.89, "Walter told him the truth."), (51.20, 53.61, "He had a job to get to, and he wasn't going to *miss* *it.*"),
       (53.98, 55.24, "More officers arrived."), (55.50, 58.17, "But instead of sending him home, they took him to *breakfast.*"),
       (58.62, 60.13, "Then they drove him the rest of the way."),
       (61.19, 64.30, "Walter showed up at the family's house before the rest of the crew."),
       (64.49, 65.79, "They offered him a place to rest."), (65.91, 68.00, "He said *no,* and got straight to *work.*"),
       (68.36, 70.60, "When the homeowner asked how he got there so early,"),
       (70.76, 72.30, "Walter answered with just two words."), (72.30, 73.43, "*\"I* *walked.\"*"),
       (74.48, 79.40, "She shared his story online, and it spread *everywhere.* It even reached the company's CEO, Luke Marklin."),
       (79.77, 85.56, "A few days later, the CEO drove all the way from *Tennessee* to meet Walter. Then he did something nobody expected."),
       (85.91, 88.03, "He handed Walter the *keys* to his own car."),
       (89.08, 89.90, "Walter said,"), (90.16, 92.70, "\"Nothing is *impossible* unless you make it impossible.\""),
       (93.05, 96.91, "Twenty miles. One dark night. And a first day that nobody will ever *forget.*")]
def chunks():
    out = []
    for a, b, txt in SEG:
        words = txt.split(); groups = []; cur = []
        for wd in words:
            cur.append(wd)
            if len(cur) >= 3 or wd[-1:] in ',.!?"' and len(cur) >= 2: groups.append(cur); cur = []
        if cur: groups.append(cur)
        L = sum(sum(len(w) for w in g)+2 for g in groups); t = a
        for g in groups:
            d = (b-a)*(sum(len(w) for w in g)+2)/L; out.append((t, t+d, g)); t += d
    return out
CH = chunks()
# ---- graphic events
PHONES = [(11.85, 14.6, 'job'), (20.35, 22.65, 'sorry'), (24.1, 25.2, 'map'), (75.9, 77.05, 'post')]
TITLES = [(1.9, 3.3, '20 MILES', 'AT MIDNIGHT'), (7.2, 8.8, 'WALTER CARR, 20', 'HOMEWOOD, ALABAMA'),
          (39.7, 40.85, '4:00 AM', '14 MILES WALKED'), (61.3, 63.4, 'PELHAM, ALABAMA', 'FIRST DAY ON THE JOB'),
          (79.9, 81.9, 'TENNESSEE -> ALABAMA', 'THE CEO DRIVES DOWN')]

def outlined(d, xy, txt, f, fill, stroke=6, anchor='mm'):
    d.text(xy, txt, font=f, fill=fill, stroke_width=int(stroke*SC), stroke_fill=(0, 0, 0), anchor=anchor)

def overlay(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # phone inserts slide up from the bottom (in-world reading is too small at phone size)
    for a, b, name in PHONES:
        if a <= t < b:
            u = min(1, (t-a)/.25, (b-t)/.2); e = u*u*(3-2*u)
            ph = Image.open(f'{HERE}/screens/{name}.png').convert('RGBA'); pw = int(330*SC); phh = int(pw*ph.height/ph.width)
            ph = ph.resize((pw, phh)); frame = Image.new('RGBA', (pw+int(36*SC), phh+int(36*SC)), (12, 12, 16, 255))
            m = Image.new('L', frame.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, *frame.size], int(52*SC), fill=255)
            frame.paste(ph, (int(18*SC), int(18*SC))); fr = Image.new('RGBA', frame.size, (0, 0, 0, 0)); fr.paste(frame, (0, 0), m)
            sh = Image.new('RGBA', (frame.width+80, frame.height+80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([40, 40, 40+frame.width, 40+frame.height], 60, fill=(0, 0, 0, 150))
            sh = sh.filter(ImageFilter.GaussianBlur(int(22*SC)+1))
            x = int(W*.965)-fr.width+int((1-e)*W*.6); y = int(H*.665)-fr.height
            im.alpha_composite(sh, (x-40, y-20)); im.alpha_composite(fr, (x, y))
    for a, b, big, small in TITLES:
        if a <= t < b:
            u = min(1, (t-a)/.18, (b-t)/.18); al = int(255*u)
            f1 = font('Bold', 92); f2 = font('Bold', 40)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            outlined(dl, (W//2, int(H*.17)), big, f1, (255, 214, 40), 9); outlined(dl, (W//2, int(H*.17)+int(82*SC)), small, f2, (255, 255, 255), 6)
            lay.putalpha(lay.getchannel('A').point(lambda v: v*al//255)); im.alpha_composite(lay)
    # captions (lower third, clear of the app buttons)
    for a, b, g in CH:
        if a <= t < b:
            f = font('Bold', 66); words = [(w.strip('*'), w.startswith('*') or w.endswith('*')) for w in g]
            widths = [d.textlength(w+' ', font=f) for w, _ in words]; x = W/2-sum(widths)/2; y = int(H*.70)
            pop = 1.0
            for (w, hot), wd in zip(words, widths):
                outlined(d, (x, y), w, f, (255, 214, 40) if hot else (255, 255, 255), 7, 'lm'); x += wd
    return im

def endcard(t):
    """real photo with credit (reenactment ends, archival begins)"""
    im = Image.new('RGB', (W, H), (10, 10, 12)); d = ImageDraw.Draw(im)
    if PHOTO and os.path.exists(PHOTO):
        p = Image.open(PHOTO).convert('RGB'); k = W*.94/p.width; p = p.resize((int(p.width*k), int(p.height*k)))
        z = 1+.03*(t-END3D)/ENDCARD; p = p.resize((int(p.width*z), int(p.height*z)))
        im.paste(p, ((W-p.width)//2, int(H*.30)))
        outlined(d, (W//2, int(H*.30)+p.height+int(60*SC)), 'Photo: Pelham Police Dept. via Incredible Humans', font('Medium', 34), (220, 220, 220), 3)
    else:
        d.rectangle([int(W*.05), int(H*.30), int(W*.95), int(H*.58)], outline=(120, 120, 120), width=max(1, int(3*SC)))
        outlined(d, (W//2, int(H*.44)), '[ REAL PHOTO HERE ]', font('Bold', 50), (160, 160, 160), 2)
    outlined(d, (W//2, int(H*.16)), 'THE REAL WALTER CARR', font('Bold', 74), (255, 214, 40), 7)
    outlined(d, (W//2, int(H*.16)+int(80*SC)), 'Pelham, Alabama - July 2018', font('Medium', 40), (255, 255, 255), 4)
    outlined(d, (W//2, int(H*.86)), '#BeLikeWalter', font('Bold', 62), (255, 255, 255), 6)
    outlined(d, (W//2, int(H*.92)), '3D reenactment based on news reports', font('Medium', 30), (200, 200, 200), 3)
    return im

# ---------------------------------------------------------------- picture
def picture():
    tmp = OUTF+'.pic.mp4'
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', PIC, '-vf', f'scale={W}:{H}:flags=lanczos'+(',unsharp=5:5:0.45' if FINAL else ''),
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '17' if FINAL else '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n = 0; last = None
    while True:
        raw = dec.stdout.read(W*H*3)
        if len(raw) < W*H*3: break
        t = n/FPS; fr = Image.frombytes('RGB', (W, H), raw)
        # gentle fade through black at the location changes
        for c in (7.07, 28.51, 55.50, 61.19, 74.48):
            k = abs(t-c)
            if k < .12: fr = Image.blend(Image.new('RGB', (W, H)), fr, k/.12)
        fr = fr.convert('RGBA'); fr.alpha_composite(overlay(t)); fr = fr.convert('RGB'); last = fr
        enc.stdin.write(fr.tobytes()); n += 1
    while n < int(TOTAL*FPS):
        t = n/FPS; u = min(1, (t-END3D)/.4)
        fr = Image.blend(last, endcard(t), u) if u < 1 else endcard(t); enc.stdin.write(fr.tobytes()); n += 1
    enc.stdin.close(); enc.wait(); return tmp, n

# ---------------------------------------------------------------- original score (piano + pad), written here
SR = 44100
def score():
    N = int(TOTAL*SR); out = np.zeros(N)
    bpm = 76; beat = 60/bpm
    prog = [(48, [0, 4, 7]), (43, [0, 4, 7]), (45, [0, 3, 7]), (41, [0, 4, 7])]   # C G Am F
    def note(midi, t0, dur, amp, kind='piano'):
        f = 440*2**((midi-69)/12); i0 = int(t0*SR); n = int(dur*SR)
        if i0 >= N: return
        n = min(n, N-i0); tt = np.arange(n)/SR
        if kind == 'piano':
            env = np.exp(-tt*3.2)*np.minimum(1, tt/.005)
            sig = sum(np.sin(2*np.pi*f*h*tt)*a for h, a in ((1, 1), (2, .45), (3, .2), (4, .1)))
        else:
            env = np.minimum(1, tt/1.2)*np.minimum(1, (dur-tt)/1.2)
            sig = sum(np.sin(2*np.pi*f*d*tt+d) for d in (1, 1.004, .996))/3
        out[i0:i0+n] += sig*env*amp
    t = 0.0; bar = 0
    while t < TOTAL:
        root, ch = prog[bar % 4]
        # intensity: soft at night, warmer in the morning, full for the gift
        lvl = .55 if t < 28 else .45 if t < 43 else .7 if t < 61 else .8 if t < 79 else 1.0
        for k in range(8):
            nt = t+k*beat/2; m = root+12+ch[k % 3]+(12 if k in (3, 7) else 0)
            note(m, nt, 1.6, .05*lvl)
        for c in ch: note(root+c, t, beat*4, .045*lvl, 'pad')
        note(root-12, t, beat*4, .05*lvl, 'pad')
        if t > 79: note(root+24+ch[(bar) % 3], t+beat*2, 2, .05)
        t += beat*4; bar += 1
    # simple room: two short echoes
    for dl, g in ((.19, .25), (.37, .12)):
        k = int(dl*SR); out[k:] += out[:-k]*g
    return out

def sfx_track():
    lib = TA+'/sfx/army'
    def load(name, gain=1.0):
        import glob
        fs = sorted(glob.glob(f'{lib}/{name}_*.mp3'))
        if not fs: return None
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', fs[0], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.float32).astype(float)*gain
    N = int(TOTAL*SR); out = np.zeros(N)
    def put(name, t0, gain=.5, maxdur=None, fade=.3, loop_to=None):
        s = load(name, gain)
        if s is None: return
        if loop_to: reps = int(math.ceil((loop_to-t0)*SR/len(s))); s = np.tile(s, reps)[:int((loop_to-t0)*SR)]
        if maxdur: s = s[:int(maxdur*SR)]
        f = int(min(fade, len(s)/SR/2)*SR)
        if f > 0: s[-f:] *= np.linspace(1, 0, f); s[:min(f, 600)] *= np.linspace(0, 1, min(f, 600))
        i = int(t0*SR); s = s[:max(0, N-i)]; out[i:i+len(s)] += s
    put('footsteps_concrete', 0.0, .35, loop_to=7.0); put('crickets', 0, .18, loop_to=7.1)
    put('crickets', 7.07, .16, loop_to=28.5); put('phone_buzz', 11.6, .35, 1.2)
    put('jeep_engine', 14.7, .5, 1.6); put('pop', 16.1, .45); put('wind_strong', 15.3, .12, 3.0)
    put('phone_buzz', 17.4, .25, 1.0)
    put('footsteps_concrete', 26.0, .3, loop_to=40.6); put('crickets', 28.5, .2, loop_to=46.0); put('wind_mountain', 30.6, .14, 3.0)
    put('clock_tick', 39.6, .3, 1.3); put('alarm_siren', 43.5, .22, 1.1); put('radio_squelch', 45.2, .35)
    put('door_slam', 47.0, .35); put('radio_squelch', 54.0, .3); put('alarm_siren', 54.1, .12, .8)
    put('spoon_bowl', 55.7, .4); put('pour', 56.6, .3, 1.5); put('whoosh', 58.6, .35); put('jeep_engine', 58.7, .25, 2.4)
    put('birds_forest', 61.19, .18, loop_to=74.4); put('door_slam', 61.4, .25); put('paper_drop', 66.9, .35)
    put('phone_buzz', 74.6, .3, .8); put('pop', 76.2, .35); put('pop', 76.5, .3); put('pop', 76.8, .3); put('keyboard_typing', 77.1, .3, 1.4)
    put('whoosh', 79.8, .35); put('jeep_engine', 79.9, .2, 2.6); put('birds_forest', 82.6, .16, loop_to=97.3)
    put('metal_click', 86.0, .6); put('metal_click', 86.25, .45); put('crowd_cheer', 88.05, .3, 2.6); put('applause', 88.2, .22, 3.0)
    put('camera_shutter', END3D+.05, .5)
    return out

def mix(tmp_pic, n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', VO, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    vo = np.frombuffer(raw, np.float32).astype(float); N = int(TOTAL*SR); v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
    mus = score(); fx = sfx_track()
    # duck the score under the voice, let it rise in the pauses
    env = np.convolve(np.abs(v), np.ones(4410)/4410, 'same'); duck = np.clip(1-env*9, .45, 1.0)
    duck = np.convolve(duck, np.ones(8820)/8820, 'same')
    mus = mus/ (np.abs(mus).max()+1e-9)*.33*duck
    tail = int(END3D*SR); mus[tail:] *= 1.5
    mix = v*1.0+mus+fx*.8
    peak = np.abs(mix).max(); mix = mix/max(1.0, peak/.95)
    pcm = (np.clip(mix, -1, 1)*32767).astype(np.int16).tobytes()
    open(OUTF+'.wav', 'wb').write(wav_header(len(pcm))+pcm)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp_pic, '-i', OUTF+'.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-af', 'loudnorm=I=-14:TP=-1.0', '-movflags', '+faststart', '-shortest', OUTF], check=True)
def wav_header(n):
    import struct
    return b'RIFF'+struct.pack('<I', 36+n)+b'WAVEfmt '+struct.pack('<IHHIIHH', 16, 1, 1, SR, SR*2, 2, 16)+b'data'+struct.pack('<I', n)

if __name__ == '__main__':
    p, n = picture(); mix(p, n); os.remove(p)
    print('OK', OUTF, n, 'frames')
