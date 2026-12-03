"""PC-Heads ep: 'When Someone Puts the Empty Milk Back' (Cop vs Villain)."""
import sys, os, json, math, random, subprocess
sys.path.insert(0, os.path.expanduser('~/pcheads_ep'))
import numpy as np, soundfile as sf, cairo
from pcheads_lib import *
from pcheads_fx import react, speed_lines, impact_frame, snap_zoom, apply_zoom, squash, freeze_label
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FPS = 30; CHAR_H = 0.95
UA = os.path.expanduser('~/pcheads_assets/user')
ANCH = {'vil': (2.55, 0, -2.8), 'cop': (3.45, 0, -2.8)}
PRN = (1.05, 0.52, -5.42); TABLE = (3.0, 0.4, -2.2)

def S(n): return f"{SFX}/{n}.ogg"
def U(n): return f"{UA}/sfx/{n}.wav"

def shot(p0, p1, t0, t1, fov=50): return dict(p0=p0, p1=p1, t0=t0, t1=t1, fov=fov)
OPEN   = shot((1.8, 1.9, -0.55), (2.25, 1.35, -0.9), (2.95, 0.78, -2.8), (2.95, 0.76, -2.8), 54)
COP_CU = shot((3.5, 0.98, -0.95), (3.47, 0.95, -1.2), (3.45, 0.76, -2.8), (3.45, 0.76, -2.8), 50)
VIL_CU = shot((2.5, 0.98, -0.95), (2.53, 0.95, -1.2), (2.55, 0.76, -2.8), (2.55, 0.76, -2.8), 50)
COP_LOW= shot((3.25, 0.45, -0.85), (3.3, 0.47, -1.05), (3.45, 0.92, -2.8), (3.45, 0.92, -2.8), 50)
VIL_HI = shot((2.15, 1.95, -1.25), (2.25, 1.8, -1.45), (2.55, 0.6, -2.8), (2.55, 0.62, -2.8), 50)
VIL_LOWR = shot((2.8, 0.75, -1.0), (2.7, 0.8, -1.2), (2.55, 0.8, -2.8), (2.55, 0.8, -2.8), 50)
TWO    = shot((3.0, 1.15, -0.3), (3.0, 1.1, -0.45), (3.0, 0.72, -2.8), (3.0, 0.72, -2.8), 60)
TWO_R  = shot((2.8, 1.2, -0.3), (2.9, 1.12, -0.45), (3.0, 0.72, -2.8), (3.0, 0.72, -2.8), 60)
PRN_SH = shot((1.75, 1.05, -4.0), (1.55, 0.95, -4.3), (1.05, 0.62, -5.42), (1.05, 0.6, -5.42), 50)
REACT_COP = shot((3.46, 0.95, -1.15), (3.46, 0.95, -1.17), (3.45, 0.76, -2.8), (3.45, 0.76, -2.8), 50)

_T = [0.0]

def milk_stache(c):
    # milk moustache on the villain's screen (running gag): smooth handlebar + drips, sits just above the mouth
    c.save(); c.translate(0, 22)
    c.move_to(-88, -6)
    c.curve_to(-70, -22, -30, -16, 0, -6); c.curve_to(30, -16, 70, -22, 88, -6)
    c.curve_to(96, -14, 100, -22, 94, -28)          # right curl
    c.curve_to(104, -12, 96, 6, 78, 8)
    c.curve_to(50, 12, 20, 6, 8, 12); c.curve_to(10, 22, -2, 26, -4, 12)   # centre drip
    c.curve_to(-20, 6, -50, 12, -78, 8)
    c.curve_to(-96, 6, -104, -12, -94, -28); c.curve_to(-100, -22, -96, -14, -88, -6)
    c.close_path()
    c.set_source_rgb(0.97, 0.98, 1); c.fill_preserve(); c.set_source_rgb(0.55, 0.62, 0.72); c.set_line_width(4); c.stroke()
    c.move_to(-50, 9); c.curve_to(-52, 26, -40, 26, -42, 9); c.close_path(); c.set_source_rgb(0.97, 0.98, 1); c.fill()
    c.restore(); c.new_path()
V = dict(overlay=milk_stache)
U_CRICK = 'synth_crickets'; U_TROMB = 'synth_sad_trombone'

BEATS = [
 dict(sp='cop', a='c1', txt="WHO. PUT. THE EMPTY MILK. BACK IN THE FRIDGE?!", key=['WHO.', 'EMPTY', 'MILK.', 'FRIDGE?!'], ex='angry', cam=OPEN, slam=0.05, extra_vil=V,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.9), (0.02, U('yt_cartoon_metal_thunk_02'), 0.5)], icons=[(0.3, 'cop', 'anger')]),
 dict(sp='vil', a='v1', txt="It's not empty! There's ONE drop left.", key=['ONE', 'drop'], ex='smug', cam=VIL_CU, extra_vil=V),
 dict(sp='cop', a='c2', txt="One drop.", key=['drop.'], ex='deadpan', cam=COP_LOW, extra_vil=V),
 dict(sp='vil', a='v2', txt="That drop is for LATER.", key=['LATER.'], ex='smug', cam=VIL_LOWR, extra_vil=V, zoom=0.6),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.8, cam=REACT_COP, extra_vil=V, sfx=[(0.05, U(U_CRICK), 0.6)]),
 dict(sp='cop', a='c3', txt="WHO drinks ONE drop?!", key=['WHO', 'ONE', 'drop?!'], ex='angry', cam=TWO, extra_vil=V, slam=0.05, icons=[(0.2, 'cop', 'anger')],
      sfx=[(0.05, U('yt_cartoon_metal_thunk_01'), 0.4)]),
 dict(sp='vil', a='v3', txt="ME! I have a SYSTEM!", key=['ME!', 'SYSTEM!'], ex='angry', cam=VIL_HI, extra_vil=V, icons=[(0.1, 'vil', 'excl')], speed=(0.0, 0.35)),
 dict(act='sched', d=2.1, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3)] + [(0.2 + 0.18 * i, U('yt_cartoon_boing'), 0.15) for i in range(5)] +
      [(1.35, S('UIAlert_SciFiHighTechError_OS_01'), 0.5)]),
 dict(sp='cop', a='c4', txt="It expired in 2019.", key=['expired', '2019.'], ex='deadpan', cam=COP_CU, extra_vil=V, zoom=0.5),
 dict(sp='vil', a='v4', txt="...that's VINTAGE. HAHAHA!", key=['VINTAGE.', 'HAHAHA!'], ex='smug', cam=VIL_LOWR, extra_vil=V, extra=dict(fan=6)),
 dict(act='prn', d=0.5, cam=PRN_SH, sfx=[(0.0, S('UIClick_CasualMusicalConfirm_OS_01'), 0.4), (0.1, S('MACHMisc_MachineGeneric_LOOP_01'), 0.35)]),
 dict(act='evid', who='vil', d=1.75, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (1.25, U('yt_slapping_three_faces'), 0.7),
      (1.3, S('DSGNImpt_ImpactCreepyReverb_OS_01'), 0.4)]),
 dict(sp='vil', a='v5', txt="AGH- wait... what's on page TWO?", key=['AGH-', 'TWO?'], ex='panic', cam=VIL_HI, extra_vil=V, icons=[(0.05, 'vil', 'sweat')],
      extra=dict(fan=9), sfx=[(0.0, U('record_scratch_baby'), 0.5)]),
 dict(act='evid', who='cop', d=1.9, sfx=[(0.0, U('yt_drum_roll_02'), 0.4), (1.3, U('yt_face_stretch_01'), 0.5), (1.35, S('UIClick_CasualMusicalConfirm_OS_01'), 0.5)]),
 dict(sp='vil', a='v6', txt="ONE SIP?! OF JUICE?!", key=['ONE', 'SIP?!', 'JUICE?!'], ex='shock', cam=VIL_CU, extra_vil=V, zoom=0.3,
      icons=[(0.05, 'vil', 'shock')], speed=(0.0, 0.4)),
 dict(sp='cop', a='c5', txt="...that's different.", key=['different.'], ex='sus', cam=COP_CU, extra_vil=V, icons=[(0.15, 'cop', 'sweat')]),
 dict(sp='vil', a='v7', txt="HOW?!", key=['HOW?!'], ex='angry', cam=VIL_HI, extra_vil=V, icons=[(0.05, 'vil', 'anger')], extra=dict(fan=12),
      sfx=[(0.02, U('yt_cartoon_metal_thunk_03'), 0.35)]),
 dict(sp='cop', a='c6', txt="I'm the POLICE.", key=['POLICE.'], ex='smug', cam=COP_LOW, zoom=0.45, sfx=[(0.6, S('MUSCStngr_VictoryMallet_OS_01'), 0.35)]),
 dict(act='freeze', d=1.8, title="WHO'S WORSE?", sub="comment: MILK guy or JUICE cop",
      sfx=[(0.0, U('record_scratch_stop'), 0.9), (0.3, U(U_TROMB), 0.6)]),
]

# ---------------- audio prep ----------------
def trim(a, sr=SR, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * sr)): min(len(a), idx[-1] + int(0.05 * sr))]

TEMPO = float(os.environ.get('TEMPO', 1.08))
def vfile(name):
    src = f'vo/{name}.wav'; dst = f'vo/_f_{name}.wav'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', dst], check=True)
    return trim(load(dst))
def voice(name):
    if name == 'c1cut':
        a = vfile('c1'); return a[:int(len(a) * 0.66)]
    return vfile(name)

def timeline():
    t = 0.0; out = []
    for b in BEATS:
        b = dict(b)
        if 'sp' in b:
            b['audio'] = voice(b['a']); b['d'] = len(b['audio']) / SR + b.get('hold', 0.06)
        b['t'] = t; t += b['d']; out.append(b)
    return out, t

TL, TOTAL = timeline()
NF = int(math.ceil(TOTAL * FPS))
BOTI_T = 1e9

def beat_at(t):
    for i, b in enumerate(TL):
        if b['t'] <= t < b['t'] + b['d']: return i, b
    return len(TL) - 1, TL[-1]

# ---------------- camera ----------------
def cam_for(n):
    t = n / FPS; i, b = beat_at(t)
    if b.get('act') == 'freeze':   # hold the previous beat's last camera
        return cam_for(int((b['t'] - 1e-3) * FPS))
    cs = b.get('cam') or TL[i - 1].get('cam') or TWO
    k = ease((t - b['t']) / max(b['d'], 1e-3))
    pos = [cs['p0'][j] + (cs['p1'][j] - cs['p0'][j]) * k for j in range(3)]
    tgt = [cs['t0'][j] + (cs['t1'][j] - cs['t0'][j]) * k for j in range(3)]
    if b.get('slam') is not None:
        ks = t - b['t'] - b['slam']
        if 0 <= ks < 0.35:
            amp = 0.035 * (1 - ks / 0.35); rnd = random.Random(n)
            pos = [pos[0] + rnd.uniform(-amp, amp), pos[1] + rnd.uniform(-amp, amp), pos[2]]
    if b.get('glitch'):
        rnd = random.Random(n * 7); pos = [p + rnd.uniform(-0.015, 0.015) for p in pos]
    return dict(pos=pos, target=tgt, fov=cs['fov'])

def project(P, c):
    pos = np.array(c['pos']); f = np.array(c['target']) - pos; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    v = np.asarray(P, float) - pos; z = v @ f
    if z < 0.05: return None
    th = math.tan(math.radians(c['fov']) / 2)
    sx = (v @ r) / (z * th * W / H); sy = (v @ u) / (z * th)
    return (sx + 1) / 2 * W, (1 - sy) / 2 * H, z, H / 2 / (z * th)

# ---------------- lip-sync amplitude ----------------
AMP = {'cop': np.zeros(NF + 2), 'vil': np.zeros(NF + 2)}
for b in TL:
    if 'sp' in b:
        a = b['audio']; spf = SR // FPS
        for k in range(int(len(a) / spf)):
            n = int(b['t'] * FPS) + k
            if n < NF + 2: AMP[b['sp']][n] = min(1, np.sqrt(np.mean(a[k * spf:(k + 1) * spf] ** 2)) * 8)

# ---------------- inserts ----------------
def mitten(c, x, y, rot=0.4, sc=1.6):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.move_to(-16, -14); c.curve_to(-22, 18, 18, 24, 22, 4); c.curve_to(26, -14, 8, -26, -16, -14); fs(c, (0.93, 0.93, 0.95), 5)
    c.restore()

def keycap(c, x, y, w, label, down):
    h = 170; dy = 18 if down else 0
    rrect(c, x - w / 2, y - h / 2 + 22, w, h, 22); c.set_source_rgb(0.05, 0.05, 0.06); c.fill()
    rrect(c, x - w / 2, y - h / 2 + dy, w, h, 22); fs(c, (0.93, 0.93, 0.95) if not down else (0.8, 0.86, 1.0), 8)
    text(c, label, x, y + 26 + dy, 76, (0.12, 0.12, 0.14), 0)

def keys_insert(c, labels, widths, presses, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    n = len(labels); gap = 30; tot = sum(widths) + gap * (n - 1); x = W / 2 - tot / 2; cy = 720
    for i, (lb, w, tp) in enumerate(zip(labels, widths, presses)):
        down = k >= tp
        keycap(c, x + w / 2, cy, w, lb, down)
        if k < tp + 0.15 and (i == 0 or k >= presses[i - 1]):
            p = ease(min(1, (k - (presses[i - 1] if i else 0)) / max(0.05, tp - (presses[i - 1] if i else 0))))
            mitten(c, x + w / 2 + 55, 1150 + (cy + 95 - 1150) * p, -0.3, 2.0)
        x += w + gap
        if i < n - 1: text(c, "+", x - gap / 2, cy + 30, 70, (1, 1, 1), 10)

def window(c, x, y, w, h, title):
    rrect(c, x, y, w, h, 14); fs(c, (0.97, 0.97, 0.98), 8)
    c.save(); rrect(c, x, y, w, 64, 14); c.clip(); c.set_source_rgb(0.2, 0.42, 0.85); c.paint(); c.restore()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(30)
    c.set_source_rgb(1, 1, 1); c.move_to(x + 24, y + 43); c.show_text(title)
    c.set_source_rgb(0.9, 0.2, 0.2); rrect(c, x + w - 58, y + 14, 40, 36, 6); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(4); c.move_to(x + w - 48, y + 22); c.line_to(x + w - 28, y + 42); c.move_to(x + w - 28, y + 22); c.line_to(x + w - 48, y + 42); c.stroke()

def stamp(c, s_, x, y, k, rot=-0.12, sz=62, col=(0.9, 0.1, 0.1)):
    if k < 0: return
    sc = 1.6 - 0.6 * ease(min(1, k / 0.12))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz)
    e = c.text_extents(s_); w = e.width + 60
    rrect(c, -w / 2, -sz * 1.1, w, sz * 1.8, 14); c.set_source_rgba(*col, 0.95); c.set_line_width(10); c.stroke()
    c.move_to(-e.width / 2 - e.x_bearing, sz * 0.25); c.set_source_rgb(*col); c.show_text(s_); c.restore()

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
def draw_sched(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    window(c, 40, 330, 640, 740, "MILK_SCHEDULE.xlsx")
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for i, d in enumerate(DAYS):
        if k < 0.2 + 0.18 * i: continue
        y = 420 + i * 72
        rrect(c, 60, y, 600, 62, 6); c.set_source_rgb(0.93, 0.97, 0.93) if i % 2 else c.set_source_rgb(1, 1, 1); c.fill()
        c.set_font_size(30); c.set_source_rgb(0.15, 0.15, 0.2); c.move_to(85, y + 43); c.show_text(d)
        c.set_source_rgb(0.2, 0.45, 0.85); c.move_to(300, y + 43); c.show_text("1 drop")
    if k > 1.35:
        rrect(c, 60, 935, 600, 110, 10); c.set_source_rgb(1, 0.9, 0.9); c.fill()
        text(c, "EXPIRES: 2019", 360, 1010, 58, (0.85, 0.1, 0.1), 0)

def draw_boti_fly(c, kt, cm):
    hv = head_screen('vil', cm); hc = head_screen('cop', cm)
    if not hv or not hc: return
    p = min(1, kt / 0.7); x = hv[0] + (hc[0] + 0.2 * hc[2] - hv[0]) * p; y = hv[1] + (hc[1] - 0.75 * hc[3] - hv[1]) * p - math.sin(p * math.pi) * 220
    if p < 1:
        c.save(); c.translate(x, y); c.rotate(kt * 14); sc = hv[4] / 700 * 1.4; c.scale(sc, sc)
        c.arc(0, -6, 26, 0, 7)
        c.set_source_rgb(0.78, 0.15, 0.1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke(); c.restore()
    if kt < 0.6:
        text(c, "*COUGH*", hv[0], hv[1] - 0.9 * hv[3], 54, (1, 1, 1), 10)

def draw_evid(c, k, who='vil'):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    c.save(); c.translate(360, 1060); c.scale(2.4, 2.4); printer(c, 0, 0, k, 1); c.restore()
    slide = ease(min(1, k / 0.9)); top = 1060 - 140 * 2.4 + 30 - 560 * slide
    c.save(); c.rectangle(130, top, 460, 560 * slide + 10); c.clip()
    c.rectangle(130, top, 460, 570); c.set_source_rgb(0.98, 0.98, 0.96); c.fill()
    c.rectangle(155, top + 25, 410, 380); c.set_source_rgb(0.30, 0.34, 0.36); c.fill()
    # open fridge on the right
    c.rectangle(395, top + 60, 150, 330); c.set_source_rgb(0.85, 0.9, 0.92); c.fill()
    for yy in (150, 230, 310): c.rectangle(400, top + yy, 140, 6); c.set_source_rgb(0.6, 0.65, 0.7); c.fill()
    c.save(); c.translate(260, top + 400); c.scale(0.5, 0.5)
    t_ = k * 3
    character(c, who, 0, 0, 'smug', 0.3 + 0.3 * math.sin(t_ * 4), t_, 1, dict(hide_hands=True))
    c.restore()
    # the carton / bottle being put back
    if who == 'vil':
        rrect(c, 440, top + 245, 45, 62, 4); c.set_source_rgb(1, 1, 1); c.fill()
        c.move_to(440, top + 245); c.line_to(462, top + 225); c.line_to(485, top + 245); c.close_path(); c.fill()
        c.set_font_size(15); c.set_source_rgb(0.2, 0.4, 0.8); c.move_to(445, top + 285); c.show_text("MILK")
        label = "Put back: EMPTY MILK"
    else:
        rrect(c, 448, top + 225, 36, 82, 8); c.set_source_rgb(1, 0.6, 0.1); c.fill()
        rrect(c, 456, top + 212, 20, 16, 3); c.set_source_rgb(0.2, 0.6, 0.2); c.fill()
        c.set_font_size(15); c.set_source_rgb(1, 1, 1); c.move_to(450, top + 275); c.show_text("OJ")
        label = "Put back: 1 SIP OF JUICE"
    rnd = random.Random(int(k * 20))
    for i in range(200): c.set_source_rgba(1, 1, 1, 0.12); c.rectangle(155 + rnd.uniform(0, 405), top + 25 + rnd.uniform(0, 375), 3, 3); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(24)
    c.set_source_rgb(1, 0.2, 0.2); c.arc(178, top + 52, 8, 0, 7); c.fill(); c.move_to(195, top + 61); c.show_text("REC  FRIDGE CAM")
    c.set_source_rgb(1, 1, 1); c.move_to(400, top + 390); c.show_text("3:07 AM")
    c.set_font_size(30); c.set_source_rgb(0.1, 0.1, 0.1); c.move_to(160, top + 460); c.show_text("Suspect: " + ("RED" if who == 'vil' else "BLUE (cop)"))
    c.set_source_rgb(0.8, 0.1, 0.1); c.move_to(160, top + 510); c.show_text(label)
    c.restore()
    if who == 'vil': stamp(c, "EVIDENCE", 360, 470, k - 1.25, -0.2, 70, (0.85, 0.1, 0.1))
    else: stamp(c, "PAGE 2", 360, 820, k - 1.3, 0.1, 60, (0.95, 0.55, 0.05))

# ---------------- scene frame ----------------
_bgcache = {}
def png(p):
    return cairo.ImageSurface.create_from_png(p)

def head_screen(who, cm):
    ax, ay, az = ANCH[who]; pr = project((ax, ay + 0.74, az), cm)
    if not pr: return None
    s = pr[3] * CHAR_H / 540; return pr[0], pr[1], 340 * s, 230 * s, pr[3]

def draw_scene(n, b, t, cm):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    c.set_source_surface(png(f'fr/{n:04d}_bg.png'), 0, 0); c.paint()
    kt = t - b['t']
    ex_of = {'cop': 'stern', 'vil': 'sus'}
    if b.get('sp'): ex_of[b['sp']] = b['ex']
    if b.get('act') == 'react': ex_of[b['who']] = b['ex']
    # listener expressions
    if b.get('sp') == 'vil' and b['ex'] == 'panic': ex_of['cop'] = 'deadpan'
    _T[0] = t
    LST = {'c1': 'shock', 'c2': 'smug', 'c3': 'sus', 'c4': 'sus', 'c5': 'angry', 'c6': 'glitch', 'v1': 'deadpan', 'v2': 'deadpan', 'v3': 'deadpan', 'v4': 'deadpan', 'v5': 'smirk', 'v6': 'sus', 'v7': 'sus'}
    if b.get('sp') and b['a'] in LST: ex_of['cop' if b['sp'] == 'vil' else 'vil'] = LST[b['a']]
    order = sorted(['vil', 'cop'], key=lambda w: -(project(ANCH[w], cm) or (0, 0, 0))[2] if project(ANCH[w], cm) else 0)
    for who in order:
        pr = project(ANCH[who], cm)
        if not pr: continue
        x, y, z, ppu = pr; s = ppu * CHAR_H / 540
        extra = dict(blink=(int((t + (0.7 if who == 'vil' else 0)) * 10) % 33 == 0))
        if who == 'vil': extra.update(b.get('extra', {})); extra.update(b.get('extra_vil', {}))
        if who == 'cop':
            extra.update(b.get('extra_cop', {}))
        sx, sy = 1, 1
        if b.get('slam') is not None and b.get('sp') == who:
            ks = kt - b['slam']; extra['slam_up'] = 80 * max(0, 1 - abs(ks) / 0.15) if ks < 0.15 else 0
            sx, sy = squash(kt, b['slam'] + 0.05)
        m = AMP[who][n] if (b.get('sp') == who) else 0
        c.save(); c.translate(x, y); c.scale(s * sx, s * sy)
        character(c, who, 0, 0, ex_of[who], m, t, +1 if who == 'vil' else -1, extra); c.restore()
    pp = project(PRN, cm)
    if pp:
        s = pp[3] * 0.36 / 190; c.save(); c.translate(pp[0], pp[1]); c.scale(s, s); printer(c, 0, 0, t, b.get('act') == 'prn'); c.restore()
        if b.get('act') == 'prn':  # paper starting to come out
            c.save(); c.translate(pp[0], pp[1]); c.scale(s, s)
            c.rectangle(-60, -140 - 120 * min(1, kt / 1.0), 120, 120 * min(1, kt / 1.0)); c.set_source_rgb(0.98, 0.98, 0.96); c.fill(); c.restore()
    tp = project(TABLE, cm); cp = project(ANCH['vil'], cm)
    if tp and cp and tp[2] < cp[2] and os.path.exists(f'fr/{n:04d}_fg.png'):
        c.set_source_surface(png(f'fr/{n:04d}_fg.png'), 0, 0); c.paint()
    # icons
    for (off, who, kind) in b.get('icons', []) + b.get('icons2', []) + ([(0.05, b['who'], b['icon'])] if b.get('act') == 'react' else []):
        hs = head_screen(who, cm)
        if hs: react(c, kind, hs[0] + 0.55 * hs[2], hs[1] - 0.45 * hs[3], kt, off, size=hs[4] / 700)
    if b.get('speed') and b['speed'][0] <= kt < b['speed'][1]:
        who = b.get('sp') or b.get('who'); hs = head_screen(who, cm)
        speed_lines(c, t, 1.0, n, *(hs[:2] if hs else (W / 2, H / 2)))
    return surf

def vignette(c):
    g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 900); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g); c.paint()

def caption(c, b, t):
    # reference style: only 1-2 words on screen at a time, big, popping
    if 'sp' not in b: return
    words = b['txt'].split(); kt = t - b['t']; dur = max(len(b['audio']) / SR, 0.01)
    chunks = []; i = 0
    while i < len(words):
        n = 1 if (words[i] in b['key'] or len(words[i]) > 9 or i + 1 >= len(words) or words[i + 1] in b['key']) else 2
        chunks.append(words[i:i + n]); i += n
    lens = [sum(len(w) + 2 for w in ch) for ch in chunks]; tot = sum(lens); acc = 0; k = 0
    for j, L_ in enumerate(lens):
        if kt < (acc + L_) / tot * dur * 0.95: k = j; break
        acc += L_; k = j
    start = acc / tot * dur * 0.95; age = kt - start; pop = 1 + 0.22 * max(0, 1 - age / 0.12)
    ch = chunks[k]; key = any(w in b['key'] for w in ch); s_ = ' '.join(ch)
    sz = 92 if key else 74
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz)
    wdt = c.text_extents(s_).x_advance
    if wdt > 620: sz = sz * 620 / wdt
    c.save(); c.translate(W / 2, 250); c.scale(pop, pop); c.rotate(-0.03 if key else 0)
    text(c, s_, 0, 0, sz, (1, 0.86, 0.1) if key else (1, 1, 1), 16); c.restore()

def frame(n):
    t = n / FPS; i, b = beat_at(t); kt = t - b['t']
    if b.get('act') == 'freeze':
        n0 = int((b['t'] - 1e-3) * FPS); pb = TL[i - 1]
        surf = draw_scene(n0, pb, n0 / FPS, cam_for(n0)); c = cairo.Context(surf)
        g = cairo.Context(surf); vignette(g)
        freeze_label(c, t, b['t'], b['title'], b['sub'], b['d'] + 0.1, y=950)
        return surf
    if b.get('act') in ('sched',):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
        draw_sched(c, kt)
    elif b.get('act') == 'evid':
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); draw_evid(c, kt, b.get('who', 'vil'))
    else:
        cm = cam_for(n); surf = draw_scene(n, b, t, cm)
        if b.get('zoom') is not None:
            who = b.get('sp') or b.get('who'); hs = head_screen(who, cm)
            z = snap_zoom(t, b['t'] + b['zoom'])
            if hs: surf = apply_zoom(surf, z, hs[0], hs[1])
        c = cairo.Context(surf)
        if b.get('glitch') and (int(t * 14) % 2 == 0): c.set_source_rgba(0, 0, 0, 0.75); c.paint()
        vignette(c)
    if b.get('impact') is not None and abs(kt - b['impact']) < 1.5 / FPS: impact_frame(surf)
    c = cairo.Context(surf)
    caption(c, b, t)
    if t > TOTAL - 0.25: c.set_source_rgba(0, 0, 0, min(1, (t - (TOTAL - 0.25)) / 0.25)); c.paint()
    if kt < 0.04 and n > 0: c.set_source_rgba(1, 1, 1, 0.5); c.paint()
    return surf

# ---------------- cams ----------------
def write_cams():
    json.dump([cam_for(n) for n in range(NF)], open('cams.json', 'w'))
    print('frames', NF, 'dur', round(TOTAL, 2))

# ---------------- audio mix ----------------
def mix():
    N = int((TOTAL + 0.5) * SR); out = np.zeros(N); vo = np.zeros(N)
    def add(buf, a, t, g):
        s = int(t * SR); e = min(N, s + len(a));
        if e > s: buf[s:e] += a[:e - s] * g
    for k, b in enumerate(TL):
        if 'sp' in b:   # loudness-match every line to the same RMS (-16 dBFS), shouts stay a bit hotter
            a = b['audio']; r = np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)) + 1e-9
            add(vo, a * (10 ** (-16 / 20) / r), b['t'], 1.0)
        for (off, p, g) in b.get('sfx', []):
            a = load(p)
            if 'LOOP' in p: a = a[:int(min(len(a), b['d'] * SR))] * np.linspace(1, 0, min(len(a), int(b['d'] * SR))) ** 0.5
            add(out, a, b['t'] + off, g)
        if k > 0: add(out, load(S('SWSH_Swoosh_OS_01')), b['t'], 0.16)
    # music bed: ducked under voice, cut dead at the freeze
    mus, msr = sf.read(f'{UA}/music/got_him_from_behind.wav', always_2d=True); mus = mus.mean(1)
    st = int(6.0 * SR); fz = [b for b in TL if b.get('act') == 'freeze'][0]['t']
    L = int(fz * SR); bed = mus[st:st + L].copy()
    env = np.convolve(np.abs(vo[:L]) > 0.02, np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same')
    duck = 10 ** ((-24 - 8 * np.clip(env * 3, 0, 1)) / 20) * 5.5
    out[:L] += bed * duck
    out += vo
    out = out[:int(TOTAL * SR)]
    nf = int(0.3 * SR); out[-nf:] *= np.linspace(1, 0, nf)   # gentle audio tail, no chop
    out = out / np.abs(out).max() * 0.95
    sf.write('mix_raw.wav', out, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), 'mix.wav'], check=True)

def final():
    mix()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', 'mix.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', 'out.mp4'], stdin=subprocess.PIPE)
    for n in range(NF):
        s = frame(n); s.flush(); p.stdin.write(bytes(s.get_data()))
        if n % 100 == 0: print('frame', n, '/', NF, flush=True)
    p.stdin.close(); p.wait(); print('done out.mp4')

def peek(ts):
    os.makedirs('peek', exist_ok=True)
    ns = [min(NF - 1, int(float(tt) * FPS)) for tt in ts]
    need = sorted({m for n in ns for m in (n, int((beat_at(n / FPS)[1]['t'] - 1e-3) * FPS)) if m >= 0 and not os.path.exists(f'fr/{m:04d}_bg.png')})
    if need:
        json.dump([cam_for(m) for m in need], open('cams_peek.json', 'w'))
        subprocess.run(['node', os.path.expanduser('~/pcheads_ep/drive.js'), 'cams_peek.json', 'fr_peek'], check=True)
        os.makedirs('fr', exist_ok=True)
        for i, m in enumerate(need):
            for kind in ('bg', 'fg'): os.replace(f'fr_peek/{i:04d}_{kind}.png', f'fr/{m:04d}_{kind}.png')
        subprocess.run(['rm', '-rf', 'fr_peek'])
    for n in ns:
        frame(n).write_to_png(f'peek/p_{n:04d}.png'); print('peek', n)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'cams': write_cams()
    elif cmd == 'final': final()
    elif cmd == 'peek': peek(sys.argv[2:])
    elif cmd == 'mids': pass
    elif cmd == 'tl':
        for b in TL: print(round(b['t'], 2), round(b['d'], 2), b.get('sp') or b.get('act'), b.get('txt', ''))
        print('TOTAL', round(TOTAL, 2))

def mids(): return [round(b['t'] + b['d'] * 0.6, 2) for b in TL]
if __name__ == '__main__' and sys.argv[1] == 'mids': print(' '.join(map(str, mids())))
