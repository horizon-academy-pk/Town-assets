"""PC-Heads Podcast Debate: 'Cats vs Dogs'."""
import sys, os, json, math, random, subprocess
sys.path.insert(0, os.path.expanduser('~/pcheads_ep')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf, cairo
from pcheads_lib import *
from pcheads_fx import react, speed_lines, impact_frame, snap_zoom, apply_zoom, squash, freeze_label
from podlib import host, legs, ORANGE, GREEN2
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FPS = 30; UA = os.path.expanduser('~/pcheads_assets/user')
SEAT_Y = 0.38; UPPER = 0.9
HIP = {'gta': (2.37, SEAT_Y, -3.4), 'rbx': (3.63, SEAT_Y, -3.4)}
DIR = {'gta': 1, 'rbx': -1}
TABLE = (3.0, 0.3, -3.4)
def KNEE(w): x, y, z = HIP[w]; return (x + 0.27 * DIR[w], 0.44, z)
def FOOT(w): x, y, z = HIP[w]; return (x + 0.36 * DIR[w], 0.0, z)
def S(n): return f"{SFX}/{n}.ogg"
def U(n): return f"{UA}/sfx/{n}.wav"
def shot(p0, p1, t0, t1, fov=50): return dict(p0=p0, p1=p1, t0=t0, t1=t1, fov=fov)
HEADY = SEAT_Y + UPPER * 370 / 540
WIDE    = shot((3.0, 1.3, -0.3), (3.0, 1.18, -0.6), (3.0, 0.8, -3.4), (3.0, 0.8, -3.4), 60)
WIDE_END= shot((3.0, 1.18, -0.6), (3.0, 1.28, -0.3), (3.0, 0.8, -3.4), (3.0, 0.8, -3.4), 60)
G_CU    = shot((2.92, 1.15, -1.55), (2.85, 1.12, -1.75), (2.37, 0.95, -3.4), (2.37, 0.95, -3.4), 50)
B_CU    = shot((3.08, 1.15, -1.55), (3.15, 1.12, -1.75), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)
G_LOW   = shot((2.72, 0.5, -1.7), (2.67, 0.52, -1.9), (2.37, 1.15, -3.4), (2.37, 1.15, -3.4), 50)
G_HI    = shot((2.92, 2.0, -1.8), (2.82, 1.85, -1.95), (2.37, 0.75, -3.4), (2.37, 0.77, -3.4), 50)
B_OTS   = shot((1.6, 1.3, -1.7), (1.75, 1.25, -1.85), (3.55, 0.95, -3.4), (3.55, 0.95, -3.4), 50)
G_OTS   = shot((4.4, 1.3, -1.7), (4.25, 1.25, -1.85), (2.45, 0.95, -3.4), (2.45, 0.95, -3.4), 50)
G_REACT = shot((2.87, 1.12, -1.7), (2.86, 1.12, -1.72), (2.37, 0.95, -3.4), (2.37, 0.95, -3.4), 50)


def sadscreen(c):   # Blaze's screen: the dog left
    k = min(1, getattr(sadscreen, 't', 0) / 0.6)
    c.set_source_rgb(0.08, 0.06, 0.06); c.paint()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for txt, sz, yy, col in (("DOG LEFT", 40, -20, (1, 0.55, 0.15)), ("THE CHAT", 40, 30, (1, 0.55, 0.15))):
        c.set_font_size(sz); e = c.text_extents(txt); c.move_to(-e.width / 2 - e.x_bearing, yy); c.set_source_rgba(*col, k); c.show_text(txt)
    c.new_path()
loading = sadscreen

R = lambda f: (0.05, U(f), 0.35)
BEATS = [
 dict(sp='gta', a='g1', txt="DOGS are better than cats. EASY!", key=['DOGS', 'EASY!'], ex='shout', cam=WIDE, slam=0.05,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.85)], icons=[(0.4, 'gta', 'excl')]),
 dict(sp='rbx', a='b1', txt="A cat has never eaten my homework.", key=['homework.'], ex='deadpan', cam=B_CU),
 dict(act='react', who='gta', ex='panic', icon='sweat', d=0.55, cam=G_REACT, sfx=[R('yt_cartoon_boing')]),
 dict(sp='gta', a='g2', txt="Dogs are LOYAL! A dog waits for you at the door!", key=['LOYAL!', 'door!'], ex='confident', cam=G_LOW, zoom=0.3),
 dict(sp='rbx', a='b2', txt="He waits for the FOOD. You're the delivery guy.", key=['FOOD.', 'delivery'], ex='smug', cam=B_OTS, zoom=1.9),
 dict(act='react', who='gta', ex='quiet', icon='dots', d=0.6, cam=G_REACT, sfx=[(0.2, S('MUSCStngr_SnareCrash_OS_01'), 0.4)]),
 dict(sp='gta', a='g3', txt="Dogs play fetch!", key=['fetch!'], ex='confident', cam=G_CU, icons=[(0.2, 'gta', 'excl')]),
 dict(sp='rbx', a='b3', txt="You throw a ball. He brings it back. You throw it again. Who's training who?", key=['training', 'who?'], ex='smug', cam=B_CU, zoom=2.6),
 dict(act='react', who='gta', ex='panic', icon='quest', d=0.6, cam=G_REACT, sfx=[R('yt_face_stretch_01')]),
 dict(sp='gta', a='g4', txt="Cats just SIT there and judge you!", key=['SIT', 'judge'], ex='shout', cam=G_LOW, slam=0.1, icons=[(0.3, 'gta', 'anger')],
      sfx=[(0.1, U('yt_cartoon_metal_thunk_01'), 0.6)]),
 dict(sp='rbx', a='b4', txt="Correct. Somebody has to.", key=['Correct.'], ex='deadpan', cam=B_OTS, zoom=0.05),
 dict(sp='gta', a='g5', txt="Dogs protect your house!", key=['protect'], ex='confident', cam=G_HI),
 dict(sp='rbx', a='b5', txt="Yours barked at a plastic bag for forty minutes.", key=['plastic', 'bag'], ex='deadpan', cam=B_CU),
 dict(sp='gta', a='g6', txt="It was a SUSPICIOUS bag!", key=['SUSPICIOUS'], ex='shout', cam=G_LOW, icons=[(0.2, 'gta', 'sweat')]),
 dict(act='report', d=2.4, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (0.2, S('UIClick_CasualMusicalConfirm_OS_01'), 0.5),
      (1.55, U('yt_slapping_three_faces'), 0.8), (1.7, S('MUSCStngr_BanjoHumorous_OS_01'), 0.5)], impact=1.55),
 dict(sp='gta', a='g7', txt="Okay but cats knock stuff off tables!", key=['knock', 'tables!'], ex='confident', cam=G_OTS),
 dict(sp='rbx', a='b6', txt="Only stuff that deserves it.", key=['deserves'], ex='smug', cam=B_CU, zoom=0.6),
 dict(sp='gta', a='g8', txt="My dog ATE my sofa!", key=['ATE', 'sofa!'], ex='panic', cam=G_HI, icons=[(0.1, 'gta', 'shock')]),
 dict(sp='rbx', a='b7', txt="And my cat... sleeps on mine.", key=['sleeps'], ex='smug', cam=B_OTS, zoom=1.9),
 dict(sp='gta', a='g9', txt="AGH-", key=['AGH-'], ex='glitch', cam=G_HI, glitch=(0.0, 0.6), impact=0.02, hold=0.45,
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.6), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5)]),
 dict(sp='rbx', a='b8', txt="Also. Your dog just came in here... and sat on MY lap.", key=['MY', 'lap.'], ex='deadpan', cam=WIDE_END),
 dict(sp='gta', a='g10', txt="...traitor.", key=['traitor.'], ex='quiet', cam=G_CU),
 dict(act='react', who='gta', ex='quiet', icon='dots', d=1.8, screen=True,
      cam=dict(p0=(2.9, 1.15, -1.5), p1=(2.82, 1.12, -1.85), t0=(2.37, 0.95, -3.4), t1=(2.37, 0.95, -3.4), fov=50),
      sfx=[(0.35, S('MUSCStngr_BanjoHumorous_OS_02'), 0.6)]),
]

# ---------------- audio ----------------
TEMPO = 1.15
def trim(a, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    return a if not len(idx) else a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def vfile(name):
    src = f'vo/{name}.wav'; dst = f'vo/_f_{name}.wav'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', dst], check=True)
    return trim(load(dst))
def voice(name):
    if name == 'g1cut': a = vfile('g1'); return a[:int(len(a) * 0.42)]
    return vfile(name)
def timeline():
    t = 0.0; out = []
    for b in BEATS:
        b = dict(b)
        if 'sp' in b: b['audio'] = voice(b['a']); b['d'] = len(b['audio']) / SR + 0.05 + b.get('hold', 0)
        b['t'] = t; t += b['d']; out.append(b)
    return out, t
TL, TOTAL = timeline(); NF = int(math.ceil(TOTAL * FPS))
def beat_at(t):
    for i, b in enumerate(TL):
        if b['t'] <= t < b['t'] + b['d']: return i, b
    return len(TL) - 1, TL[-1]

def cam_for(n):
    t = n / FPS; i, b = beat_at(t)
    cs = b.get('cam') or TL[i - 1].get('cam') or WIDE
    k = ease((t - b['t']) / max(b['d'], 1e-3))
    pos = [cs['p0'][j] + (cs['p1'][j] - cs['p0'][j]) * k for j in range(3)]
    tgt = [cs['t0'][j] + (cs['t1'][j] - cs['t0'][j]) * k for j in range(3)]
    if b.get('slam') is not None:
        ks = t - b['t'] - b['slam']
        if 0 <= ks < 0.35:
            amp = 0.035 * (1 - ks / 0.35); rnd = random.Random(n); pos = [pos[0] + rnd.uniform(-amp, amp), pos[1] + rnd.uniform(-amp, amp), pos[2]]
    if b.get('glitch'):
        rnd = random.Random(n * 7); pos = [p + rnd.uniform(-0.015, 0.015) for p in pos]
    return dict(pos=pos, target=tgt, fov=cs['fov'])

def project(P, c):
    pos = np.array(c['pos']); f = np.array(c['target']) - pos; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    v = np.asarray(P, float) - pos; z = v @ f
    if z < 0.05: return None
    th = math.tan(math.radians(c['fov']) / 2)
    return ((v @ r) / (z * th * W / H) + 1) / 2 * W, (1 - (v @ u) / (z * th)) / 2 * H, z, H / 2 / (z * th)

AMP = {'gta': np.zeros(NF + 2), 'rbx': np.zeros(NF + 2)}
for b in TL:
    if 'sp' in b:
        a = b['audio']; spf = SR // FPS
        for k in range(int(len(a) / spf)):
            n = int(b['t'] * FPS) + k
            if n < NF + 2: AMP[b['sp']][n] = min(1, np.sqrt(np.mean(a[k * spf:(k + 1) * spf] ** 2)) * 8)

# ---------------- inserts ----------------
def draw_report(c, k):   # DOG SECURITY REPORT
    c.set_source_rgb(0.1, 0.1, 0.12); c.paint()
    p = ease(min(1, k / 0.2))
    c.save(); c.translate(360, 640); c.scale(0.7 + 0.3 * p, 0.7 + 0.3 * p)
    rrect(c, -300, -420, 600, 800, 30); fs(c, (0.97, 0.96, 0.9), 10)
    rrect(c, -300, -420, 600, 130, 30); c.set_source_rgb(0.12, 0.2, 0.45); c.fill()
    text(c, "DOG SECURITY", 0, -370, 52, (1, 0.85, 0.1), 8); text(c, "REPORT", 0, -310, 44, (1, 1, 1), 8)
    rows = [("Threats stopped:", "0"), ("Bags barked at:", "312"), ("Mailman:", "STILL ALIVE"), ("Sofa:", "EATEN")]
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for i, (l, v) in enumerate(rows):
        if k > 0.3 + i * 0.25:
            y = -190 + i * 130; c.set_font_size(38); c.set_source_rgb(0.15, 0.15, 0.2); c.move_to(-260, y); c.show_text(l)
            c.set_font_size(44); c.set_source_rgb(0.85, 0.1, 0.1); e = c.text_extents(v); c.move_to(260 - e.width - e.x_bearing, y + 50); c.show_text(v)
    c.restore()
    if k >= 1.55:
        ks = k - 1.55; sc = 1.6 - 0.6 * ease(min(1, ks / 0.12))
        c.save(); c.translate(360, 1040); c.rotate(-0.12); c.scale(sc, sc)
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(64)
        e = c.text_extents("RATING: GOOD BOY"); rrect(c, -e.width / 2 - 25, -64, e.width + 50, 94, 12)
        c.set_source_rgb(0.9, 0.1, 0.1); c.set_line_width(9); c.stroke(); c.move_to(-e.width / 2 - e.x_bearing, 10); c.show_text("RATING: GOOD BOY"); c.restore()

# ---------------- scene ----------------
def png(p): return cairo.ImageSurface.create_from_png(p)
def head_screen(who, cm):
    pr = project((HIP[who][0], HEADY, HIP[who][2]), cm)
    if not pr: return None
    s = pr[3] * UPPER / 540; return pr[0], pr[1], 340 * s, 220 * s, pr[3]

def draw_host(c, who, b, t, n, cm):
    hp = project(HIP[who], cm); kp = project(KNEE(who), cm); fp = project(FOOT(who), cm)
    if not (hp and kp and fp): return
    kt = t - b['t']
    ex = {'gta': 'confident', 'rbx': 'deadpan'}[who]
    if b.get('sp') == who: ex = b['ex']
    elif b.get('sp') == 'rbx' and who == 'gta' and b['a'] in ('b2', 'b3', 'b5', 'b7', 'b8'): ex = 'panic'
    elif b.get('sp') == 'gta' and who == 'rbx': ex = 'deadpan'
    if b.get('act') == 'react' and b['who'] == who: ex = b['ex']
    legs(c, hp[:2], kp[:2], fp[:2], hp[3], DIR[who])
    s = hp[3] * UPPER / 540; sx, sy = 1, 1; extra = dict(blink=(int((t + (0.7 if who == 'rbx' else 0)) * 10) % 31 == 0))
    if b.get('slam') is not None and b.get('sp') == who:
        ks = kt - b['slam']
        extra['slam'] = -60 * max(0, 1 - abs(ks) / 0.15) if ks < 0.2 else 0
        sx, sy = squash(kt, b['slam'] + 0.05)
    if b.get('screen') and b['who'] == who:
        loading.t = kt; extra['screen'] = loading
    m = AMP[who][n] if b.get('sp') == who else 0
    c.save(); c.translate(hp[0], hp[1]); c.scale(s * sx, s * sy); host(c, who, ex, m, t, DIR[who], extra); c.restore()

def draw_scene(n, b, t, cm):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    c.set_source_surface(png(f'fr/{n:04d}_bg.png'), 0, 0); c.paint()
    order = sorted(['gta', 'rbx'], key=lambda w: -(project(HIP[w], cm) or (0, 0, 99))[2])
    tp = project(TABLE, cm); fg_done = False
    for who in order:
        hp = project(HIP[who], cm)
        if tp and hp and not fg_done and tp[2] < hp[2] and who == order[0]:
            pass
        draw_host(c, who, b, t, n, cm)
        if who == order[0] and tp and hp and tp[2] < hp[2] - 0.15:   # table is in front of the far host -> occlude him
            c.set_source_surface(png(f'fr/{n:04d}_fg.png'), 0, 0); c.paint(); fg_done = True
    kt = t - b['t']
    for (off, who, kind) in b.get('icons', []) + b.get('icons2', []) + ([(0.05, b['who'], b['icon'])] if b.get('act') == 'react' else []):
        hs = head_screen(who, cm)
        if hs: react(c, kind, hs[0] + 0.55 * hs[2], hs[1] - 0.5 * hs[3], kt, off, size=max(hs[4] / 700, 0.6), dur=b['d'] if kind == 'dots' else 0.7)
    return surf

def vignette(c):
    g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 900); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.5)
    c.set_source(g); c.paint()

def caption(c, b, t):
    if 'sp' not in b: return
    words = b['txt'].split(); kt = t - b['t']; dur = len(b['audio']) / SR
    shown = min(len(words), int(kt / max(dur, 0.01) * len(words) * 1.15) + 1)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    lines = [[]]; widths = [0]
    for i, w in enumerate(words):
        sz = 70 if w in b['key'] else 58; c.set_font_size(sz); ww = c.text_extents(w + ' ').x_advance
        if widths[-1] + ww > 590 and lines[-1]: lines.append([]); widths.append(0)
        lines[-1].append((i, w, sz, ww)); widths[-1] += ww
    if len(lines) > 1 and len(lines[-1]) == 1 and len(lines[-2]) > 2:
        mv = lines[-2].pop(); widths[-2] -= mv[3]; lines[-1].insert(0, mv); widths[-1] += mv[3]
    y = 235
    for li, ln in enumerate(lines):
        x = W / 2 - widths[li] / 2
        for (i, w, sz, ww) in ln:
            if i < shown:
                age = kt - (i / (len(words) * 1.15)) * dur; pop = 1 + 0.25 * max(0, 1 - age / 0.12)
                col = (1, 0.86, 0.1) if w in b['key'] else (1, 1, 1)
                c.set_font_size(sz); wordw = c.text_extents(w).x_advance
                c.save(); c.translate(x + wordw / 2, y); c.scale(pop, pop); text(c, w, 0, 0, sz, col, 12); c.restore()
            x += ww
        y += 80

def frame(n):
    t = n / FPS; i, b = beat_at(t); kt = t - b['t']
    if b.get('act') == 'report':
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); draw_report(cairo.Context(surf), kt)
    else:
        cm = cam_for(n); surf = draw_scene(n, b, t, cm)
        if b.get('zoom') is not None:
            hs = head_screen(b.get('sp') or b.get('who'), cm)
            if hs: surf = apply_zoom(surf, snap_zoom(t, b['t'] + b['zoom']), hs[0], hs[1])
        c = cairo.Context(surf)
        if b.get('glitch') and b['glitch'][0] <= kt < b['glitch'][1] and int(t * 14) % 2 == 0: c.set_source_rgba(0, 0, 0, 0.7); c.paint()
        vignette(c)
    if b.get('impact') is not None and abs(kt - b['impact']) < 1.5 / FPS: impact_frame(surf)
    c = cairo.Context(surf); caption(c, b, t)
    if t > TOTAL - 0.25: c.set_source_rgba(0, 0, 0, min(1, (t - (TOTAL - 0.25)) / 0.25)); c.paint()
    if kt < 0.04 and n > 0: c.set_source_rgba(1, 1, 1, 0.5); c.paint()
    return surf

def write_cams():
    json.dump([cam_for(n) for n in range(NF)], open('cams.json', 'w')); print('frames', NF, 'dur', round(TOTAL, 2))

def mix():
    N = int((TOTAL + 0.5) * SR); out = np.zeros(N); vo = np.zeros(N)
    def add(buf, a, t, g):
        s = int(t * SR); e = min(N, s + len(a))
        if e > s: buf[s:e] += a[:e - s] * g
    for k, b in enumerate(TL):
        if 'sp' in b:
            a = b['audio']; r = np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)) + 1e-9; add(vo, a * (10 ** (-16 / 20) / r), b['t'], 1.0)
        for (off, p, g) in b.get('sfx', []):
            a = load(p); add(out, a[:int(1.6 * SR)] * np.linspace(1, 0, min(len(a), int(1.6 * SR))) ** 0.3, b['t'] + off, g)
        if k > 0: add(out, load(S('SWSH_Swoosh_OS_01')), b['t'], 0.16)
    mus, _ = sf.read(f'{UA}/music/curious_kitten.wav', always_2d=True); mus = mus.mean(1)
    L = int(TOTAL * SR); bed = mus[int(12 * SR):int(12 * SR) + L]
    env = np.convolve(np.abs(vo[:L]) > 0.02, np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same')
    out[:L] += bed * 10 ** ((-24 - 8 * np.clip(env * 3, 0, 1)) / 20) * 5.5
    out += vo; out = out[:L]; nf = int(0.4 * SR); out[-nf:] *= np.linspace(1, 0, nf); out = out / np.abs(out).max() * 0.95; sf.write('mix_raw.wav', out, SR)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', 'mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), 'mix.wav'], check=True)

def final():
    mix()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', 'mix.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'out.mp4'], stdin=subprocess.PIPE)
    for n in range(NF):
        s = frame(n); s.flush(); p.stdin.write(bytes(s.get_data()))
        if n % 200 == 0: print('frame', n, '/', NF, flush=True)
    p.stdin.close(); p.wait(); print('done out.mp4')

def peek(ts):
    os.makedirs('peek', exist_ok=True); ns = [min(NF - 1, int(float(x) * FPS)) for x in ts]
    need = sorted({m for m in ns if not os.path.exists(f'fr/{m:04d}_bg.png')})
    if need:
        json.dump([cam_for(m) for m in need], open('cams_peek.json', 'w'))
        subprocess.run(['node', os.path.expanduser('~/pcheads_ep/drive2.js'), 'cams_peek.json', 'fr_peek', 'ep_pets/scene.html'], check=True)
        os.makedirs('fr', exist_ok=True)
        for i, m in enumerate(need):
            for kind in ('bg', 'fg'): os.replace(f'fr_peek/{i:04d}_{kind}.png', f'fr/{m:04d}_{kind}.png')
    for n in ns: frame(n).write_to_png(f'peek/p_{n:04d}.png'); print('peek', n)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'cams': write_cams()
    elif cmd == 'final': final()
    elif cmd == 'peek': peek(sys.argv[2:])
    elif cmd == 'mids': print(' '.join(str(round(b['t'] + b['d'] * 0.6, 2)) for b in TL))
    elif cmd == 'tl':
        for b in TL: print(round(b['t'], 2), round(b['d'], 2), b.get('sp') or b.get('act'), b.get('txt', ''))
        print('TOTAL', round(TOTAL, 2))
