"""PC-Heads Podcast Debate: 'iPhone vs Android' (Blaze pro iPhone, Bloxy Android)."""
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

def loading(c):   # Blaze's screen gag: quietly switching sides
    k = min(1, (getattr(loading, 't', 0)) / 0.9)
    c.set_source_rgb(0.06, 0.08, 0.07); c.paint()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(26)
    c.set_source_rgb(*GREEN2); te = c.text_extents("SWITCHING SIDES..."); c.move_to(-te.width / 2 - te.x_bearing, -30); c.show_text("SWITCHING SIDES...")
    rrect(c, -125, 0, 250, 34, 8); c.set_source_rgb(*GREEN2); c.set_line_width(4); c.stroke()
    c.rectangle(-119, 6, 238 * (0.15 + 0.84 * k), 22); c.fill()
    c.set_font_size(28); c.move_to(-30, 70); c.show_text(f"{int(15 + 84 * k)}%")

BEATS = [
 dict(sp='gta', a='g1', txt="iPhone is the BEST phone. PERIOD!", key=['BEST', 'PERIOD!'], ex='shout', cam=WIDE, slam=0.05,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.85)], icons=[(0.4, 'gta', 'excl')]),
 dict(sp='rbx', a='b1', txt="Your charger costs more than my phone.", key=['charger', 'phone.'], ex='deadpan', cam=B_CU),
 dict(act='react', who='gta', ex='panic', icon='sweat', d=0.55, cam=G_REACT, sfx=[(0.05, U('yt_cartoon_boing'), 0.35)]),
 dict(sp='gta', a='g2', txt="It's PREMIUM! The CAMERA alone-", key=['PREMIUM!', 'CAMERA'], ex='confident', cam=G_LOW, zoom=0.25),
 dict(sp='rbx', a='b2', txt="You use it to photograph your parking spot.", key=['parking', 'spot.'], ex='smug', cam=B_OTS),
 dict(act='full', d=2.0, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (0.1, S('UIAlert_Notification_OS_01') if os.path.exists(S('UIAlert_Notification_OS_01')) else S('UIClick_CasualMusicalConfirm_OS_01'), 0.6),
      (1.15, U('yt_slapping_three_faces'), 0.8), (1.2, S('MUSCStngr_BanjoHumorous_OS_01'), 0.5)], impact=1.15),
 dict(sp='gta', a='g3', txt="AGH- ...that's a FEATURE.", key=['AGH-', 'FEATURE.'], ex='glitch', cam=G_HI, glitch=(0.0, 0.5), impact=0.02,
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.6), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5)]),
 dict(sp='rbx', a='b3', txt="Cool. Text me later.", key=['Text'], ex='deadpan', cam=B_CU),
 dict(act='chat', d=1.7, sfx=[(0.05, S('SWSH_Swoosh_OS_01'), 0.3), (0.35, S('UIClick_CasualMusicalConfirm_OS_01'), 0.45), (0.95, U('yt_slide_whistle_rise_and_fall_01'), 0.4)]),
 dict(sp='gta', a='g4', txt="...can I borrow your charger?", key=['charger?'], ex='quiet', cam=G_CU, icons=[(0.2, 'gta', 'sweat')]),
 dict(sp='rbx', a='b4', txt="It's the SAME charger now.", key=['SAME'], ex='smug', cam=G_OTS, zoom=0.3),
 dict(act='react', who='gta', ex='quiet', icon='dots', d=1.1, cam=G_REACT, screen=True,
      sfx=[(0.1, U('yt_xylophone_tiptoe_scale'), 0.45)]),
 dict(sp='rbx', a='b5', txt="So... which one's better?", key=['better?'], ex='smug', cam=WIDE_END),
 dict(act='react', who='gta', ex='quiet', icon='dots', d=1.5, cam=dict(p0=(3.0, 1.25, -0.45), p1=(2.8, 1.15, -1.45), t0=(2.9, 0.85, -3.4), t1=(2.37, 0.95, -3.4), fov=56),
      icons2=[(0.5, 'gta', 'sweat')], sfx=[(0.25, S('MUSCStngr_BanjoHumorous_OS_02'), 0.6)]),
]

# ---------------- audio ----------------
TEMPO = 1.05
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
        if 'sp' in b: b['audio'] = voice(b['a']); b['d'] = len(b['audio']) / SR + (0 if b.get('last') else 0.05)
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
def draw_full(c, k):   # storage-full popup on Blaze's phone
    c.set_source_rgb(0.08, 0.08, 0.1); c.paint()
    rrect(c, 130, 170, 460, 940, 60); fs(c, (0.12, 0.12, 0.14), 14)            # phone
    rrect(c, 150, 190, 420, 900, 44); c.set_source_rgb(0.22, 0.2, 0.3); c.fill()
    for i in range(12):                                                           # photo grid of parking spots
        x = 160 + (i % 3) * 136; y = 220 + (i // 3) * 136
        c.rectangle(x, y, 130, 130); c.set_source_rgb(0.4, 0.4, 0.43); c.fill()
        c.set_source_rgb(1, 1, 1); c.set_line_width(4)
        for j in range(3): c.move_to(x + 20 + j * 40, y + 20); c.line_to(x + 20 + j * 40, y + 110); c.stroke()
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(26)
        c.set_source_rgb(1, 1, 1); c.move_to(x + 52, y + 75); c.show_text("P")
    p = ease(min(1, k / 0.2))
    c.save(); c.translate(360, 760); c.scale(0.6 + 0.4 * p, 0.6 + 0.4 * p)
    rrect(c, -230, -150, 460, 300, 28); c.set_source_rgba(0.97, 0.97, 0.98, p); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for txt, sz, yy, col in (("STORAGE FULL", 46, -80, (0.85, 0.1, 0.1)), ("38,412 photos of", 30, -20, (0.15, 0.15, 0.2)),
                             ("PARKING SPOTS", 40, 28, (0.15, 0.15, 0.2)), ("Buy more storage?", 30, 100, (0.2, 0.45, 0.95))):
        c.set_font_size(sz); e = c.text_extents(txt); c.move_to(-e.width / 2 - e.x_bearing, yy); c.set_source_rgba(*col, p); c.show_text(txt)
    c.restore()
    if k >= 1.15:
        ks = k - 1.15; sc = 1.5 - 0.5 * ease(min(1, ks / 0.12))
        c.save(); c.translate(360, 1030); c.rotate(-0.14); c.scale(sc, sc)
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(60)
        e = c.text_extents("$9.99/MONTH"); rrect(c, -e.width / 2 - 25, -62, e.width + 50, 92, 12)
        c.set_source_rgb(0.9, 0.1, 0.1); c.set_line_width(9); c.stroke(); c.move_to(-e.width / 2 - e.x_bearing, 10); c.show_text("$9.99/MONTH"); c.restore()

def draw_chat(c, k):   # Blaze texts Bloxy: the bubble comes out GREEN
    c.set_source_rgb(0.95, 0.95, 0.97); c.paint()
    c.set_source_rgb(0.9, 0.9, 0.93); c.rectangle(0, 0, W, 300); c.fill()
    c.arc(360, 190, 55, 0, 7); c.set_source_rgb(0.1, 0.42, 0.52); c.fill()
    glow(c, [[(335, 175), (345, 175)], [(375, 175), (385, 175)], [(338, 205), (382, 205)]], GREEN2, 4)
    text(c, "Bloxy", 360, 285, 34, (0.15, 0.15, 0.2), 0)
    if k > 0.3:
        p = max(0.02, ease(min(1, (k - 0.3) / 0.15))); col = (0.2, 0.75, 0.3) if k > 0.55 else (0.15, 0.5, 1.0)
        c.save(); c.translate(560, 700); c.scale(p, p)
        rrect(c, -230, -60, 260, 100, 40); c.set_source_rgb(*col); c.fill()
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(40)
        c.set_source_rgb(1, 1, 1); c.move_to(-190, 5); c.show_text("hey bro"); c.restore()
    if k > 0.6:
        text(c, "...it's GREEN.", 360, 900, 64, (0.2, 0.75, 0.3), 10)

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
    elif b.get('sp') == 'rbx' and who == 'gta' and b['a'] in ('b2', 'b4'): ex = 'panic'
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
    if b.get('sp') == 'gta' and b['a'] == 'g4': extra['shrug'] = False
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
    if b.get('act') == 'full':
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); draw_full(cairo.Context(surf), kt)
    elif b.get('act') == 'chat':
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); draw_chat(cairo.Context(surf), kt)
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
    mus, _ = sf.read(f'{UA}/music/nutty_comedy.wav', always_2d=True); mus = mus.mean(1)
    L = int(TOTAL * SR); bed = mus[int(3 * SR):int(3 * SR) + L]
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
        subprocess.run(['node', os.path.expanduser('~/pcheads_ep/drive2.js'), 'cams_peek.json', 'fr_peek', 'podcast/scene.html'], check=True)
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
