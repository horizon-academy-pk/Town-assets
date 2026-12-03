"""PC-Heads ep: 'When Someone Eats Your Biryani' (Cop vs Villain)."""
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

def rice_overlay(c):
    rnd = random.Random(11)
    for i in range(14):
        x = rnd.uniform(-135, 135); y = rnd.uniform(-90, 80)
        if abs(x) < 100 and -25 < y < 70: x = 110 * (1 if x > 0 else -1) + rnd.uniform(-20, 20)
        c.save(); c.translate(x, y); c.rotate(rnd.uniform(0, 3.14)); c.scale(1, 0.45); c.arc(0, 0, 9, 0, 7)
        c.set_source_rgb(0.98, 0.95, 0.82) if i % 3 else c.set_source_rgb(1, 0.72, 0.25); c.fill(); c.restore()
    c.new_path()
def bone_body(c):
    # chicken bone poking out of the top drive bay
    c.save(); c.translate(70, -228); c.rotate(-0.5)
    c.set_source_rgb(*INK); c.set_line_width(22); c.move_to(0, 0); c.line_to(70, 0); c.stroke()
    c.set_source_rgb(0.97, 0.94, 0.86); c.set_line_width(13); c.move_to(0, 0); c.line_to(70, 0); c.stroke()
    for dy in (-9, 9):
        c.arc(74, dy, 11, 0, 7); c.set_source_rgb(0.97, 0.94, 0.86); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.restore(); c.new_path()
def boti_on_cap(c):
    c.save(); c.translate(70, -200); c.rotate(0.3)
    c.move_to(-26, 0); c.curve_to(-30, -26, 20, -30, 28, -6); c.curve_to(30, 14, -20, 18, -26, 0)
    c.set_source_rgb(0.65, 0.3, 0.1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.set_source_rgba(1, 0.6, 0.2, 0.7); c.arc(-4, -8, 7, 0, 7); c.fill(); c.restore(); c.new_path()
def bone_held(c):
    c.save(); c.translate(185, -330); c.rotate(-1.25)
    c.set_source_rgb(*INK); c.set_line_width(24); c.move_to(-40, 0); c.line_to(40, 0); c.stroke()
    c.set_source_rgb(0.97, 0.94, 0.86); c.set_line_width(14); c.move_to(-40, 0); c.line_to(40, 0); c.stroke()
    for ex_ in (-44, 44):
        for dy in (-10, 10):
            c.arc(ex_, dy, 12, 0, 7); c.set_source_rgb(0.97, 0.94, 0.86); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.restore(); c.new_path()
V = dict(overlay=rice_overlay, body=bone_body)
COPB = dict(overlay=boti_on_cap)
U_CRICK = 'synth_crickets'; U_TROMB = 'synth_sad_trombone'

BEATS = [
 dict(sp='cop', a='c1', txt="WHO. ATE. MY. BIRYANI?!", key=['WHO.', 'ATE.', 'BIRYANI?!'], ex='angry', cam=OPEN, slam=0.05, extra_vil=V,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.9), (0.02, U('yt_cartoon_metal_thunk_02'), 0.5)], icons=[(0.3, 'cop', 'anger')]),
 dict(sp='vil', a='v1', txt="Biryani? Never heard of her.", key=['Biryani?', 'her.'], ex='smug', cam=VIL_CU, extra_vil=V),
 dict(sp='cop', a='c2', txt="There's rice... on your SCREEN.", key=['rice...', 'SCREEN.'], ex='deadpan', cam=COP_LOW, extra_vil=V),
 dict(sp='vil', a='v2', txt="That's my WALLPAPER! 4K RICE!", key=['WALLPAPER!', '4K', 'RICE!'], ex='panic', cam=VIL_LOWR, extra_vil=V, zoom=0.9,
      icons=[(0.2, 'vil', 'sweat')], extra=dict(fan=6)),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=1.0, cam=REACT_COP, extra_vil=V, sfx=[(0.05, U(U_CRICK), 0.6)]),
 dict(sp='vil', a='v3', txt="Okay okay... the CAT ate it.", key=['CAT'], ex='sus', cam=VIL_CU, extra_vil=V, icons=[(0.3, 'vil', 'quest')]),
 dict(sp='cop', a='c3', txt="We don't have a cat.", key=['cat.'], ex='deadpan', cam=TWO, extra_vil=V),
 dict(sp='vil', a='v4', txt="Then who's been eating MY food?!", key=['MY', 'food?!'], ex='panic', cam=VIL_HI, extra_vil=V, extra=dict(fan=9),
      icons=[(0.05, 'vil', 'shock')], speed=(0.0, 0.4), sfx=[(0.0, U('yt_face_stretch_01'), 0.3)]),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.6, cam=REACT_COP, extra_vil=V, sfx=[(0.15, S('MUSCStngr_BanjoHumorous_OS_02'), 0.45)]),
 dict(sp='cop', a='c4', txt="Show me your browser history.", key=['browser', 'history.'], ex='smirk', cam=COP_LOW, extra_vil=V),
 dict(sp='vil', a='v5', txt="NO-NO-NO-NO-", key=['NO-NO-NO-NO-'], ex='panic', cam=VIL_HI, extra_vil=V, extra=dict(fan=12), speed=(0.0, 0.5),
      icons=[(0.05, 'vil', 'sweat')], sfx=[(0.1, U('yt_siren_whistle'), 0.25)]),
 dict(act='history', d=2.4, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3)] + [(0.25 + 0.4 * i, U('yt_cartoon_boing'), 0.22) for i in range(4)] +
      [(1.95, S('UIClick_CasualMusicalConfirm_OS_01'), 0.5)]),
 dict(sp='vil', a='v6', txt="HAHAHA! You'll never pro-", key=['HAHAHA!'], ex='smug', cam=VIL_LOWR, extra_vil=V, hold=0.0),
 dict(act='boti', d=1.1, cam=TWO, extra_vil=V, sfx=[(0.0, U('yt_slide_whistle_rise_and_fall_01'), 0.35), (0.7, U('yt_slapping_three_faces'), 0.55)]),
 dict(act='prn', d=0.7, cam=PRN_SH, sfx=[(0.0, S('UIClick_CasualMusicalConfirm_OS_01'), 0.4), (0.1, S('MACHMisc_MachineGeneric_LOOP_01'), 0.35)]),
 dict(act='evid', d=2.0, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (1.35, U('yt_slapping_three_faces'), 0.7),
      (1.4, S('DSGNImpt_ImpactCreepyReverb_OS_01'), 0.4)]),
 dict(sp='cop', a='c5', txt="Nice try.", key=['Nice', 'try.'], ex='smirk', cam=COP_CU, zoom=0.15, extra_cop=COPB),
 dict(sp='vil', a='v7', txt="I was HUNGRY! ...it had EXTRA boti...", key=['HUNGRY!', 'EXTRA', 'boti...'], ex='panic', cam=VIL_HI, extra_vil=V,
      icons=[(0.1, 'vil', 'sweat')], sfx=[(0.3, U('yt_face_stretch_02'), 0.25)]),
 dict(sp='cop', a='c6', txt="...extra boti?", key=['extra', 'boti?'], ex='shock', cam=COP_CU, extra_cop=COPB, zoom=0.3, icons=[(0.2, 'cop', 'excl')]),
 dict(sp='vil', a='v8', txt="Don't worry. I saved you... the BONE.", key=['BONE.'], ex='smug', cam=VIL_LOWR, extra_vil=dict(overlay=rice_overlay, body=lambda c: bone_held(c)),
      zoom=1.5),
 dict(act='freeze', d=2.0, title="YEP. BONE APPETIT.", sub="he ate the biryani. you got the bone.",
      sfx=[(0.0, U('record_scratch_stop'), 0.9), (0.35, U(U_TROMB), 0.7)]),
]

# ---------------- audio prep ----------------
def trim(a, sr=SR, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * sr)): min(len(a), idx[-1] + int(0.05 * sr))]

TEMPO = float(os.environ.get('TEMPO', 1.05))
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
BOTI_T = [b for b in TL if b.get('act') == 'boti'][0]['t']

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

HIST = ["how to eat biryani silently", "is it a crime if it's delicious", "cat for rent near me", "how to remove rice from screen"]
def draw_history(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    window(c, 40, 340, 640, 700, "History")
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(26); c.set_source_rgb(0.45, 0.45, 0.5); c.move_to(70, 450); c.show_text("Today - 2:10 AM")
    for i, h in enumerate(HIST):
        if k < 0.25 + 0.4 * i: continue
        y = 480 + i * 115
        rrect(c, 60, y, 600, 95, 10); c.set_source_rgb(1, 0.93, 0.6) if i == 1 else c.set_source_rgb(0.93, 0.95, 1.0); c.fill()
        c.set_source_rgb(0.25, 0.4, 0.85); c.arc(95, y + 47, 14, 0, 7); c.set_line_width(5); c.stroke()
        c.move_to(104, y + 57); c.line_to(114, y + 67); c.stroke()
        c.set_font_size(29 if len(h) < 28 else 25); c.set_source_rgb(0.1, 0.1, 0.15); c.move_to(130, y + 57); c.show_text(h)
    stamp(c, "GUILTY", 360, 1110, k - 1.95, -0.12, 74)

def draw_boti_fly(c, kt, cm):
    hv = head_screen('vil', cm); hc = head_screen('cop', cm)
    if not hv or not hc: return
    p = min(1, kt / 0.7); x = hv[0] + (hc[0] + 0.2 * hc[2] - hv[0]) * p; y = hv[1] + (hc[1] - 0.75 * hc[3] - hv[1]) * p - math.sin(p * math.pi) * 220
    if p < 1:
        c.save(); c.translate(x, y); c.rotate(kt * 14); sc = hv[4] / 700 * 1.4; c.scale(sc, sc)
        c.move_to(-26, 0); c.curve_to(-30, -26, 20, -30, 28, -6); c.curve_to(30, 14, -20, 18, -26, 0)
        c.set_source_rgb(0.65, 0.3, 0.1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke(); c.restore()
    if kt < 0.6:
        text(c, "*COUGH*", hv[0], hv[1] - 0.9 * hv[3], 54, (1, 1, 1), 10)

def draw_evid(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    c.save(); c.translate(360, 1060); c.scale(2.4, 2.4); printer(c, 0, 0, k, 1); c.restore()
    slide = ease(min(1, k / 1.0)); top = 1060 - 140 * 2.4 + 30 - 560 * slide
    c.save(); c.rectangle(130, top, 460, 560 * slide + 10); c.clip()
    c.rectangle(130, top, 460, 570); c.set_source_rgb(0.98, 0.98, 0.96); c.fill()
    c.rectangle(155, top + 25, 410, 380); c.set_source_rgb(0.32, 0.36, 0.33); c.fill()
    # grainy CCTV: villain body, head INSIDE a pot
    c.save(); c.translate(360, top + 400); c.scale(0.55, 0.55)
    rrect(c, -95, -260, 190, 260, 24); fs(c, (0.14, 0.14, 0.16), 8)
    c.set_source_rgb(*INK); c.set_line_width(8)
    for sx in (-1, 1): c.move_to(sx * 88, -215); c.curve_to(sx * 160, -260, sx * 150, -330, sx * 130, -360); c.stroke()
    rrect(c, -165, -470, 330, 220, 30); fs(c, (0.75, 0.75, 0.78), 9)
    rrect(c, -190, -480, 380, 40, 14); fs(c, (0.85, 0.85, 0.88), 7)
    for i in range(10):
        c.set_source_rgb(0.98, 0.9, 0.6); c.arc(-140 + i * 31, -495 - (i % 3) * 8, 9, 0, 7); c.fill()
    c.restore()
    rnd = random.Random(int(k * 20))
    for i in range(200): c.set_source_rgba(1, 1, 1, 0.12); c.rectangle(155 + rnd.uniform(0, 405), top + 25 + rnd.uniform(0, 375), 3, 3); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(24)
    c.set_source_rgb(1, 0.2, 0.2); c.arc(178, top + 52, 8, 0, 7); c.fill(); c.move_to(195, top + 61); c.show_text("REC  CAM 2 - KITCHEN")
    c.set_source_rgb(1, 1, 1); c.move_to(400, top + 390); c.show_text("2:14 AM")
    c.set_font_size(32); c.set_source_rgb(0.1, 0.1, 0.1); c.move_to(160, top + 460); c.show_text("Suspect: RED")
    c.set_source_rgb(0.8, 0.1, 0.1); c.move_to(160, top + 510); c.show_text("Location: INSIDE the pot")
    c.restore()
    stamp(c, "EVIDENCE", 360, 470, k - 1.35, -0.2, 70, (0.85, 0.1, 0.1))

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
    if b.get('act') == 'boti': ex_of['vil'] = 'panic'; ex_of['cop'] = 'shock'
    # listener expressions
    if b.get('sp') == 'vil' and b['ex'] == 'panic': ex_of['cop'] = 'deadpan'
    _T[0] = t
    LST = {'c1': 'shock', 'c2': 'sus', 'c3': 'panic', 'c4': 'panic', 'c5': 'panic', 'c6': 'smug', 'v1': 'deadpan', 'v2': 'deadpan', 'v3': 'deadpan', 'v4': 'deadpan', 'v5': 'smirk', 'v6': 'deadpan', 'v7': 'deadpan', 'v8': 'shock'}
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
            if b['t'] > BOTI_T + 0.7: extra.setdefault('overlay', boti_on_cap)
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
    if b.get('act') == 'boti': draw_boti_fly(c, kt, cm)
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
    if b.get('act') in ('history',):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
        draw_history(c, kt)
    elif b.get('act') == 'evid':
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); draw_evid(c, kt)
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
    mus, msr = sf.read(f'{UA}/music/sneaky_business.wav', always_2d=True); mus = mus.mean(1)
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
