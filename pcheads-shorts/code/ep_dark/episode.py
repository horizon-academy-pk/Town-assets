"""PC-Heads Podcast Debate: 'Dark Mode vs Light Mode'."""
import sys, os, json, math, random, subprocess
sys.path.insert(0, os.path.expanduser('~/pcheads_ep')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf, cairo
from pcheads_lib import *
from pcheads_fx import react, speed_lines, impact_frame, snap_zoom, apply_zoom, squash, freeze_label
from podlib import host, legs, ORANGE, GREEN2, _blaze_face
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


CUR = {}
def _lightbg(c):
    c.set_source_rgb(0.98, 0.97, 0.93); c.paint()
def scr_light(c):   # Blaze lives in LIGHT MODE: blinding white screen
    _lightbg(c); _blaze_face(c, CUR['ex'], CUR['m'], CUR['t'], CUR['blink'], CUR['fo'])
def scr_battery(c):
    _lightbg(c); battery(c, 0, -5, 0.04, (0.95, 0.15, 0.15), 0.7)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(34)
    e = c.text_extents("4%"); c.move_to(-e.width / 2 - e.x_bearing, 75); c.set_source_rgb(0.9, 0.1, 0.1); c.show_text("4%"); c.new_path()
def scr_cool(c):    # dark mode on: he looks cool now (glint on the shades)
    _blaze_face(c, CUR['ex'], CUR['m'], CUR['t'], CUR['blink'], CUR['fo'])
    k = (CUR['t'] * 1.3) % 1.0; x = -110 + 220 * k
    glow(c, [[(x - 10 + CUR['fo'], -36), (x + 10 + CUR['fo'], -8)]], (1, 1, 1), 5)
    for sx, sy, r in ((118, -62, 14), (-120, 50, 9)):
        glow(c, [[(sx, sy - r), (sx, sy + r)], [(sx - r, sy), (sx + r, sy)]], (1, 0.9, 0.5), 4)
SCR = {'light': scr_light, 'battery': scr_battery, 'cool': scr_cool}
R = lambda f: (0.05, U(f), 0.35)
LIGHT = 'light'
BEATS = [
 dict(sp='gta', a='g1', txt="LIGHT MODE is better. EASY!", key=['LIGHT', 'MODE', 'EASY!'], ex='shout', cam=WIDE, slam=0.05,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.85)], icons=[(0.4, 'gta', 'excl')]),
 dict(sp='rbx', a='b1', txt="Says the guy wearing SUNGLASSES indoors.", key=['SUNGLASSES'], ex='deadpan', cam=B_CU),
 dict(act='react', who='gta', ex='panic', icon='sweat', d=0.5, cam=G_REACT, sfx=[R('yt_cartoon_boing')]),
 dict(sp='gta', a='g2', txt="Light mode looks CLEAN! Professional!", key=['CLEAN!', 'Professional!'], ex='confident', cam=G_LOW, zoom=0.3),
 dict(sp='rbx', a='b2', txt="It looks like staring into a fridge.", key=['fridge.'], ex='smug', cam=B_OTS, zoom=1.2),
 dict(act='react', who='gta', ex='quiet', icon='dots', d=0.5, cam=G_REACT, sfx=[(0.15, S('MUSCStngr_SnareCrash_OS_01'), 0.4)]),
 dict(sp='gta', a='g3', txt="Dark mode is for hackers and vampires!", key=['hackers', 'vampires!'], ex='confident', cam=G_CU, icons=[(0.2, 'gta', 'excl')]),
 dict(sp='rbx', a='b3', txt="And people on their phone at 3 AM. So... everyone.", key=['3', 'AM.', 'everyone.'], ex='smug', cam=B_CU, zoom=2.2),
 dict(act='flash', d=1.7, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (0.45, S('UIClick_CasualMusicalConfirm_OS_01'), 0.4),
      (0.55, S('FGHTImpt_PunchHarder_OS_02'), 0.7), (0.6, U('yt_cartoon_ringing_hit_01'), 0.45)], impact=0.55),
 dict(sp='gta', a='g4', txt="My battery lasts LONGER in light mode!", key=['LONGER'], ex='shout', cam=G_LOW, slam=0.1, icons=[(0.3, 'gta', 'anger')],
      sfx=[(0.1, U('yt_cartoon_metal_thunk_01'), 0.6)]),
 dict(sp='rbx', a='b4', txt="Your battery's at four percent.", key=['four', 'percent.'], ex='deadpan', cam=B_CU),
 dict(act='react', who='gta', ex='panic', icon='excl', d=0.7, cam=G_REACT, gscreen='battery',
      sfx=[(0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.45)]),
 dict(sp='gta', a='g5', txt="AGH- that's unrelated!", key=['AGH-', 'unrelated!'], ex='glitch', cam=G_HI, glitch=(0.0, 0.55), impact=0.02,
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.6), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5)]),
 dict(sp='rbx', a='b5', txt="Here. Dark mode.", key=['Dark', 'mode.'], ex='smug', cam=B_CU, zoom=0.5),
 dict(act='toggle', d=1.3, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (0.32, S('UIClick_CasualMusicalConfirm_OS_01'), 0.55), (0.6, U('yt_cartoon_boing'), 0.3)]),
 dict(sp='gta', a='g6', txt="...whoa. I look AMAZING.", key=['AMAZING.'], ex='smug', cam=G_CU, gscreen='cool', speed=(0.0, 0.5),
      sfx=[(0.0, S('MUSCStngr_VictoryMallet_OS_01'), 0.35)]),
 dict(sp='rbx', a='b6', txt="Welcome to the dark side.", key=['dark', 'side.'], ex='smug', cam=B_OTS, gscreen='cool', zoom=0.9),
 dict(sp='gta', a='g7', txt="...don't tell my followers.", key=['followers.'], ex='quiet', cam=G_CU, gscreen='cool'),
 dict(act='react', who='gta', ex='quiet', icon='dots', d=1.6, gscreen='cool',
      cam=dict(p0=(2.9, 1.15, -1.5), p1=(2.82, 1.12, -1.85), t0=(2.37, 0.95, -3.4), t1=(2.37, 0.95, -3.4), fov=50),
      sfx=[(0.3, S('MUSCStngr_BanjoHumorous_OS_02'), 0.6)]),
]

# ---------------- audio ----------------
TEMPO = 1.2
def trim(a, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    return a if not len(idx) else a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.05 * SR))]
def vfile(name):
    src = f'vo/{name}.wav'; dst = f'vo/_f_{name}.wav'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', dst], check=True)
    return squeeze(trim(load(dst)))
def squeeze(a, sr=SR, thr=0.012, keep=0.16):
    win = int(0.02 * sr); n = len(a) // win
    if n < 3: return a
    out = []; run = []
    for i in range(n):
        seg = a[i*win:(i+1)*win]
        if np.abs(seg).max() > thr:
            if run: out.append(np.concatenate(run)[:int(keep*sr)]); run = []
            out.append(seg)
        else: run.append(seg)
    out.append(a[n*win:]); return np.concatenate(out)
def voice(name):
    if name == 'g5':
        agh = trim(load(f'{UA}/voice/vil_agh_callum_panic.wav'))
        return np.concatenate([agh, np.zeros(int(0.05 * SR)), vfile('g5')])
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
def draw_flash(c, k):   # 3 AM: open an app in light mode
    if k < 0.55:
        c.set_source_rgb(0.03, 0.03, 0.06); c.paint()
        c.save(); c.translate(360, 700)
        rrect(c, -170, -330, 340, 660, 40); fs(c, (0.08, 0.08, 0.1), 10)
        text(c, "3:00", 0, -150, 110, (0.85, 0.85, 0.9), 0); text(c, "AM", 0, -80, 44, (0.6, 0.6, 0.7), 0)
        rrect(c, -60, 60, 120, 120, 28); c.set_source_rgb(0.25, 0.45, 0.95); c.fill()
        c.restore()
        if k < 0.5: p = ease(min(1, k / 0.42)); mitten(c, 620 - 240 * p, 1240 - 400 * p, -0.4, 2.4)
        return
    f = min(1, (k - 0.55) / 0.08)
    c.set_source_rgb(0.03 + 0.97 * f, 0.03 + 0.97 * f, 0.06 + 0.94 * f); c.paint()
    text(c, "LIGHT MODE", 360, 560, 80, (0.75, 0.75, 0.78), 0)
    for i in range(10):
        a = i / 10 * 2 * math.pi + 0.3; r0 = 140 + 30 * math.sin(k * 20 + i)
        c.move_to(360 + r0 * math.cos(a), 760 + r0 * math.sin(a)); c.line_to(360 + (r0 + 120) * math.cos(a), 760 + (r0 + 120) * math.sin(a))
    c.set_source_rgba(1, 0.85, 0.2, 0.8); c.set_line_width(14); c.stroke()
    if k > 0.85: stamp(c, "BLINDED", 360, 1040, k - 0.85, -0.12, 86)

def draw_toggle(c, k):
    on = k >= 0.32; d = ease(min(1, max(0, (k - 0.32) / 0.12)))
    v = 0.95 - 0.87 * d; c.set_source_rgb(v, v, v * 0.98 + 0.02 * d); c.paint()
    text(c, "SETTINGS", 360, 420, 48, (0.5, 0.5, 0.55), 0)
    c.save(); c.translate(360, 700)
    rrect(c, -230, -110, 460, 220, 110); c.set_source_rgb(0.85 - 0.6 * d, 0.85 - 0.55 * d, 0.88 - 0.1 * d); c.fill()
    kx = -120 + 240 * d
    c.arc(kx, 0, 92, 0, 7); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    if d < 0.5:
        c.arc(kx, 0, 38, 0, 7); c.set_source_rgb(1, 0.8, 0.15); c.fill()
        for i in range(8):
            a = i * math.pi / 4; c.move_to(kx + 50 * math.cos(a), 50 * math.sin(a)); c.line_to(kx + 70 * math.cos(a), 70 * math.sin(a))
        c.set_source_rgb(1, 0.8, 0.15); c.set_line_width(8); c.stroke()
    else:
        c.arc(kx, 0, 42, 0, 7); c.set_source_rgb(0.25, 0.3, 0.6); c.fill()
        c.arc(kx + 18, -12, 36, 0, 7); c.set_source_rgb(1, 1, 1); c.fill()
    c.restore()
    if k < 0.36: p = ease(min(1, k / 0.3)); mitten(c, 640 - 380 * p, 1180 - 420 * p, -0.3, 2.4)
    if k > 0.6:
        pop = min(1, (k - 0.6) / 0.1); c.save(); c.translate(360, 990); c.scale(0.6 + 0.4 * pop, 0.6 + 0.4 * pop)
        text(c, "DARK MODE: ON", 0, 0, 70, (0.4, 0.75, 1.0), 12); c.restore()

def mitten(c, x, y, rot=0.4, sc=1.6):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.move_to(-16, -14); c.curve_to(-22, 18, 18, 24, 22, 4); c.curve_to(26, -14, 8, -26, -16, -14); fs(c, (0.93, 0.93, 0.95), 5)
    c.restore()
def stamp(c, s_, x, y, k, rot=-0.12, sz=62, col=(0.9, 0.1, 0.1)):
    if k < 0: return
    sc = 1.6 - 0.6 * ease(min(1, k / 0.12))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz)
    e = c.text_extents(s_); w = e.width + 60
    rrect(c, -w / 2, -sz * 1.1, w, sz * 1.8, 14); c.set_source_rgba(*col, 0.95); c.set_line_width(10); c.stroke()
    c.move_to(-e.width / 2 - e.x_bearing, sz * 0.25); c.set_source_rgb(*col); c.show_text(s_); c.restore()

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
    elif b.get('sp') == 'rbx' and who == 'gta' and b['a'] in ('b1', 'b2', 'b3', 'b4'): ex = 'panic'
    elif b.get('sp') == 'gta' and who == 'rbx': ex = 'deadpan'
    if b.get('act') == 'react' and b['who'] == who: ex = b['ex']
    legs(c, hp[:2], kp[:2], fp[:2], hp[3], DIR[who])
    s = hp[3] * UPPER / 540; sx, sy = 1, 1; extra = dict(blink=(int((t + (0.7 if who == 'rbx' else 0)) * 10) % 31 == 0))
    if b.get('slam') is not None and b.get('sp') == who:
        ks = kt - b['slam']
        extra['slam'] = -60 * max(0, 1 - abs(ks) / 0.15) if ks < 0.2 else 0
        sx, sy = squash(kt, b['slam'] + 0.05)
    if who == 'gta':
        mode = b.get('gscreen', LIGHT)
        if mode == LIGHT and ex == 'glitch': mode = None
        if mode:
            CUR.update(ex=ex, m=AMP[who][n] if b.get('sp') == who else 0, t=t, blink=extra['blink'], fo=19)
            extra['screen'] = SCR[mode]
        if mode in (LIGHT, 'battery'):   # light-mode glare around his head
            hs = head_screen('gta', cm)
            if hs:
                g = cairo.RadialGradient(hs[0], hs[1], 0, hs[0], hs[1], hs[2] * 1.1)
                g.add_color_stop_rgba(0, 1, 1, 0.95, 0.35); g.add_color_stop_rgba(1, 1, 1, 0.95, 0)
                c.set_source(g); c.arc(hs[0], hs[1], hs[2] * 1.1, 0, 7); c.fill()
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
    if b.get('speed') and b['speed'][0] <= kt < b['speed'][1]:
        hs = head_screen(b.get('sp') or b.get('who'), cm)
        speed_lines(c, t, 1.0, n, *(hs[:2] if hs else (W / 2, H / 2)))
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
    if b.get('act') in ('flash', 'toggle'):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); {'flash': draw_flash, 'toggle': draw_toggle}[b['act']](cairo.Context(surf), kt)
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
