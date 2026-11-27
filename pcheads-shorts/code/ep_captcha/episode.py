"""PC-Heads ep: 'When the Captcha Says You're a Robot' (Cop vs Villain, top-creator standard)."""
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
# ---- camera library (room: x 0.3..5.7, z -5.6..-0.3) ----
OPEN   = shot((4.2, 1.85, -0.55), (3.75, 1.35, -0.9), (3.05, 0.78, -2.8), (3.2, 0.76, -2.8), 54)
COP_CU = shot((3.5, 0.98, -0.95), (3.47, 0.95, -1.2), (3.45, 0.76, -2.8), (3.45, 0.76, -2.8), 50)
VIL_CU = shot((2.5, 0.98, -0.95), (2.53, 0.95, -1.2), (2.55, 0.76, -2.8), (2.55, 0.76, -2.8), 50)
COP_LOW= shot((3.25, 0.5, -1.15), (3.3, 0.52, -1.35), (3.45, 0.98, -2.8), (3.45, 0.98, -2.8), 50)
VIL_HI = shot((2.15, 1.95, -1.25), (2.25, 1.8, -1.45), (2.55, 0.6, -2.8), (2.55, 0.62, -2.8), 50)
TWO    = shot((3.0, 1.1, -0.45), (3.0, 1.05, -0.75), (3.0, 0.72, -2.8), (3.0, 0.72, -2.8), 50)
TWO_L  = shot((2.2, 1.15, -0.7), (2.4, 1.1, -0.9), (3.0, 0.72, -2.8), (3.0, 0.72, -2.8), 50)
PRN_SH = shot((1.75, 1.05, -4.0), (1.55, 0.95, -4.3), (1.05, 0.62, -5.42), (1.05, 0.6, -5.42), 50)
REACT_COP = shot((3.46, 0.95, -1.15), (3.46, 0.95, -1.17), (3.45, 0.76, -2.8), (3.45, 0.76, -2.8), 50)

BEATS = [
 dict(sp='cop', a='c1', txt="PROVE you're NOT a ROBOT!", key=['PROVE', 'ROBOT!'], ex='angry', cam=OPEN, slam=0.05,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.9)], icons=[(0.35, 'cop', 'anger')]),
 dict(sp='vil', a='v1', txt="Easy. I'm 100% HUMAN.", key=['HUMAN.'], ex='smug', cam=VIL_CU),
 dict(act='cap1', d=1.85, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (0.75, S('UIClick_CasualMusicalConfirm_OS_01'), 0.5),
      (1.15, S('UIAlert_SciFiHighTechError_OS_01'), 0.55)]),
 dict(sp='vil', a='v2', txt="The POLE counts! Everybody knows the pole counts!", key=['POLE'], ex='panic', cam=VIL_HI,
      icons=[(0.1, 'vil', 'sweat')], extra=dict(fan=6)),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.75, cam=REACT_COP),
 dict(sp='cop', a='c2', txt="Bicycles.", key=['Bicycles.'], ex='deadpan', cam=COP_LOW, zoom=0.05),
 dict(act='cap2', d=1.7, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3)] + [(0.25 + 0.07 * i, U('yt_cartoon_boing'), 0.18) for i in range(9)] +
      [(1.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.55)]),
 dict(sp='vil', a='v3', txt="Is the SEAT a bicycle?! Is the WHEEL a bicycle?!", key=['SEAT', 'WHEEL'], ex='panic', cam=VIL_CU,
      icons=[(0.05, 'vil', 'quest'), (1.0, 'vil', 'sweat')], extra=dict(fan=9), speed=(0.0, 0.45)),
 dict(sp='cop', a='c3', txt="Last chance. Just... click the box.", key=['click', 'box.'], ex='deadpan', cam=TWO),
 dict(act='cap3', d=2.3, sfx=[(0.0, U('yt_drum_roll_02'), 0.5), (1.45, S('FGHTImpt_PunchHarder_OS_02'), 0.8),
      (1.5, S('MUSCStngr_ElectricGuitarNegative_OS_01'), 0.5)], impact=1.45),
 dict(sp='vil', a='v4', txt="AGH- I can explain-", key=['AGH-'], ex='glitch', cam=VIL_HI, glitch=True, impact=0.02,
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.6), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5)]),
 dict(act='prn', d=0.7, cam=PRN_SH, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.35)]),
 dict(act='evid', d=1.75, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (1.2, U('yt_slapping_three_faces'), 0.7),
      (1.25, S('DSGNImpt_ImpactCreepyReverb_OS_01'), 0.4)]),
 dict(sp='cop', a='c4', txt="You have a cooling FAN.", key=['FAN.'], ex='deadpan', cam=TWO_L, vis='fan',
      sfx=[(0.05, S('MACHFan_Fan_LOOP_01'), 0.5)]),
 dict(sp='vil', a='v5', txt="...so do YOU.", key=['YOU.'], ex='smug', cam=VIL_CU, zoom=0.45),
 dict(act='react', who='cop', ex='panic', icon='shock', d=0.6, cam=REACT_COP, icons2=[(0.15, 'cop', 'sweat')], speed=(0.0, 0.6),
      sfx=[(0.0, U('yt_cartoon_ringing_hit_01'), 0.35)]),
 dict(act='freeze', d=2.0, title="YEP. WE'RE BOTH COMPUTERS.", sub="you're probably wondering how we got here...",
      sfx=[(0.0, U('record_scratch_stop'), 0.9), (0.45, S('MUSCStngr_BanjoHumorous_OS_01'), 0.6)]),
]

# ---------------- audio prep ----------------
def trim(a, sr=SR, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * sr)): min(len(a), idx[-1] + int(0.05 * sr))]

TEMPO = 1.18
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
            b['audio'] = voice(b['a']); b['d'] = len(b['audio']) / SR + (0.0 if b.get('last') else 0.06)
        b['t'] = t; t += b['d']; out.append(b)
    return out, t

TL, TOTAL = timeline()
NF = int(math.ceil(TOTAL * FPS))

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
def captcha_card(c, title, sub):
    c.set_source_rgb(0.1, 0.1, 0.11); c.paint()
    rrect(c, 60, 250, 600, 790, 18); c.set_source_rgb(0.97, 0.97, 0.98); c.fill()
    rrect(c, 80, 270, 560, 150, 8); c.set_source_rgb(0.26, 0.52, 0.96); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(28)
    c.set_source_rgb(1, 1, 1); c.move_to(105, 320); c.show_text("Select all images with")
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(52)
    c.move_to(105, 385); c.show_text(title)

def tile(c, x, y, s, kind, k):
    rnd = random.Random(k)
    c.save(); c.rectangle(x, y, s, s); c.clip()
    c.set_source_rgb(0.55 + rnd.uniform(-.05, .05), 0.7, 0.85); c.paint()           # sky
    c.set_source_rgb(0.42, 0.42, 0.45); c.rectangle(x, y + s * 0.72, s, s * 0.28); c.fill()  # road
    if kind == 'light':
        c.set_source_rgb(0.2, 0.2, 0.22); c.rectangle(x + s * 0.45, y + s * 0.35, s * 0.08, s * 0.65); c.fill()
        rrect(c, x + s * 0.33, y + s * 0.05, s * 0.32, s * 0.42, 8); c.set_source_rgb(0.15, 0.15, 0.17); c.fill()
        for j, col in enumerate([(1, .2, .2), (1, .8, .1), (.2, .9, .3)]):
            c.set_source_rgb(*col); c.arc(x + s * 0.49, y + s * (0.13 + 0.12 * j), s * 0.045, 0, 7); c.fill()
    elif kind == 'pole':
        c.set_source_rgb(0.2, 0.2, 0.22); c.rectangle(x + s * 0.45, y, s * 0.08, s); c.fill()
    elif kind == 'bike':
        c.set_source_rgb(0.1, 0.1, 0.12); c.set_line_width(5)
        for wx in (0.3, 0.7): c.arc(x + s * wx, y + s * 0.66, s * 0.15, 0, 7); c.stroke()
        c.move_to(x + s * .3, y + s * .66); c.line_to(x + s * .45, y + s * .45); c.line_to(x + s * .62, y + s * .45); c.line_to(x + s * .7, y + s * .66)
        c.move_to(x + s * .45, y + s * .45); c.line_to(x + s * .5, y + s * .66); c.line_to(x + s * .62, y + s * .45); c.stroke()
    else:
        c.set_source_rgb(0.75, 0.6, 0.45); c.rectangle(x + s * 0.1, y + s * 0.3, s * 0.35, s * 0.42); c.fill()
        c.set_source_rgb(0.6, 0.5, 0.4); c.rectangle(x + s * 0.55, y + s * 0.2, s * 0.3, s * 0.52); c.fill()
    c.restore()

def tick(c, x, y, s):
    c.set_source_rgba(0.26, 0.52, 0.96, 0.35); c.rectangle(x, y, s, s); c.fill()
    c.set_source_rgb(0.26, 0.52, 0.96); c.arc(x + 26, y + 26, 20, 0, 7); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.move_to(x + 16, y + 26); c.line_to(x + 24, y + 34); c.line_to(x + 37, y + 18); c.stroke()

def mitten(c, x, y, rot=0.4):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(1.6, 1.6)
    c.move_to(-16, -14); c.curve_to(-22, 18, 18, 24, 22, 4); c.curve_to(26, -14, 8, -26, -16, -14); fs(c, (0.93, 0.93, 0.95), 5)
    c.restore()

def fail_bar(c, k, msg="Please try again."):
    if k <= 0: return
    a = min(1, k / 0.1); rrect(c, 80, 930, 560, 80, 8); c.set_source_rgba(0.9, 0.15, 0.15, a); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(36)
    e = c.text_extents(msg); c.move_to(360 - e.width / 2, 983); c.set_source_rgba(1, 1, 1, a); c.show_text(msg)

GX, GY, GS, GG = 80, 440, 180, 10
def draw_cap(c, which, k):
    if which == 'cap1':
        captcha_card(c, "TRAFFIC LIGHTS", "")
        kinds = ['light', 'bld', 'light', 'pole', 'bld', 'bld', 'light', 'bld', 'pole']
    else:
        captcha_card(c, "BICYCLES", "")
        kinds = ['bike', 'bld', 'bld', 'bld', 'bike', 'bld', 'bld', 'bld', 'bike']
    for i, kd in enumerate(kinds):
        x = GX + (i % 3) * (GS + GG); y = GY + (i // 3) * (GS + GG); tile(c, x, y, GS, kd, i)
    if which == 'cap1':
        hx, hy = GX + 0 * (GS + GG) + GS * 0.5, GY + 2 * (GS + GG) + GS * 0.5   # target: pole at index 8? use 3
        tx, ty = GX + 0 * (GS + GG) + GS / 2, GY + 1 * (GS + GG) + GS / 2       # index 3 = pole
        if k >= 0.75: tick(c, GX, GY + (GS + GG), GS)
        p = ease(min(1, k / 0.7)); mx, my = 640 + (tx - 640) * p, 1180 + (ty - 1180) * p
        if k > 0.75: mx, my = mx + (k - 0.75) * 900, my + (k - 0.75) * 300
        mitten(c, mx, my); fail_bar(c, k - 1.15)
    else:
        n = int(max(0, (k - 0.25) / 0.07)) + (1 if k >= 0.25 else 0)
        for i in range(min(9, n)): tick(c, GX + (i % 3) * (GS + GG), GY + (i // 3) * (GS + GG), GS)
        if k < 1.0:
            i = min(8, max(0, n - 1)); mitten(c, GX + (i % 3) * (GS + GG) + GS / 2, GY + (i // 3) * (GS + GG) + GS / 2)
        fail_bar(c, k - 1.05, "Nope. Try again.")

def draw_box(c, k):
    c.set_source_rgb(0.1, 0.1, 0.11); c.paint()
    rrect(c, 70, 500, 580, 180, 12); c.set_source_rgb(0.97, 0.97, 0.98); c.fill()
    c.set_source_rgb(0.6, 0.6, 0.65); c.set_line_width(3); rrect(c, 70, 500, 580, 180, 12); c.stroke()
    bx, by = 120, 555
    if k < 0.9 or k >= 1.45:
        rrect(c, bx, by, 70, 70, 6); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(0.5, 0.5, 0.55); c.set_line_width(4); c.stroke()
    else:   # spinner
        for j in range(10):
            a = j / 10 * 2 * math.pi + k * 12; c.set_source_rgba(0.26, 0.52, 0.96, 0.25 + 0.75 * j / 10)
            c.arc(bx + 35 + 26 * math.cos(a), by + 35 + 26 * math.sin(a), 6, 0, 7); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(44)
    c.set_source_rgb(0.15, 0.15, 0.18); c.move_to(225, 605); c.show_text("I'm not a robot")
    if k < 0.9:   # shaky mitten approaching
        p = ease(min(1, k / 0.8)); jit = math.sin(k * 70) * 9 * (1 - p * 0.3)
        mitten(c, 600 + (bx + 35 - 600) * p + jit, 1100 + (by + 45 - 1100) * p + jit * 0.6)
    if k >= 1.45:   # stamp
        ks = k - 1.45; sc = 1.5 - 0.5 * ease(min(1, ks / 0.12))
        c.save(); c.translate(360, 860); c.rotate(-0.12); c.scale(sc, sc)
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(62)
        e = c.text_extents("ROBOT DETECTED"); w = e.width + 60
        rrect(c, -w / 2, -70, w, 115, 14); c.set_source_rgba(0.9, 0.1, 0.1, 0.95); c.set_line_width(10); c.stroke()
        c.move_to(-e.width / 2 - e.x_bearing, 15); c.set_source_rgb(0.9, 0.1, 0.1); c.show_text("ROBOT DETECTED"); c.restore()

def draw_evid(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    c.save(); c.translate(360, 1000); c.scale(2.6, 2.6); printer(c, 0, 0, k, 1); c.restore()
    slide = ease(min(1, k / 1.0)); top = 1000 - 140 * 2.6 + 30 - 600 * slide
    c.rectangle(170, top, 380, 600 * slide + 10); c.set_source_rgb(0.98, 0.98, 0.96); c.fill()
    lines = [("SUSPECT REPORT", 40, (0.1, 0.1, 0.1)), ("Has CPU ........ YES", 30, (0.15, 0.15, 0.15)),
             ("Has fan ......... YES", 30, (0.15, 0.15, 0.15)), ("Has feelings ... ???", 30, (0.15, 0.15, 0.15)),
             ("RESULT: COMPUTER", 36, (0.8, 0.1, 0.1))]
    c.save(); c.rectangle(170, top, 380, 600 * slide + 10); c.clip()
    for j, (s_, sz, col) in enumerate(lines):
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz)
        c.set_source_rgb(*col); c.move_to(195, top + 70 + j * 95); c.show_text(s_)
    c.restore()
    if k >= 1.2:
        ks = k - 1.2; sc = 1.8 - 0.8 * ease(min(1, ks / 0.12))
        c.save(); c.translate(360, 640); c.rotate(-0.2); c.scale(sc, sc)
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(70)
        e = c.text_extents("EVIDENCE"); rrect(c, -e.width / 2 - 25, -65, e.width + 50, 100, 10)
        c.set_source_rgba(0.85, 0.1, 0.1, 0.9); c.set_line_width(9); c.stroke()
        c.move_to(-e.width / 2 - e.x_bearing, 12); c.set_source_rgba(0.85, 0.1, 0.1, 0.9); c.show_text("EVIDENCE"); c.restore()

def draw_fan(c, k):
    c.set_source_rgb(0.12, 0.12, 0.14); c.paint()
    rrect(c, 60, 330, 600, 720, 40); fs(c, (0.14, 0.14, 0.16), 12)                       # villain's CPU body close-up
    for i in range(2): rrect(c, 110, 370 + i * 70, 500, 50, 10); fs(c, (0.22, 0.22, 0.24), 6); c.set_source_rgb(*RED); c.arc(560, 395 + i * 70, 8, 0, 7); c.fill()
    cx, cy, R = 360, 760, 200; c.arc(cx, cy, R + 20, 0, 7); fs(c, (0.2, 0.2, 0.22), 10)
    spd = 8 + 60 * min(1, k / 1.0)
    for blur in range(6):
        for j in range(5):
            a = k * spd + j * 2 * math.pi / 5 - blur * 0.06
            c.set_source_rgba(*RED, 0.9 if blur == 0 else 0.18); c.set_line_width(26)
            c.move_to(cx, cy); c.line_to(cx + R * math.cos(a), cy + R * math.sin(a)); c.stroke()
    c.arc(cx, cy, 40, 0, 7); fs(c, (0.25, 0.25, 0.28), 8)
    rpm = int(1200 + 8800 * min(1, k / 1.1))
    text(c, f"FAN: {rpm:,} RPM", 360, 1150, 62, (1, 0.3, 0.25) if rpm > 8000 else (1, 1, 1), 12)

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
    if b.get('sp') == 'cop' and b['a'] in ('c3', 'c4'): ex_of['vil'] = 'panic' if b['a'] == 'c4' else 'sus'
    order = sorted(['vil', 'cop'], key=lambda w: -(project(ANCH[w], cm) or (0, 0, 0))[2] if project(ANCH[w], cm) else 0)
    for who in order:
        pr = project(ANCH[who], cm)
        if not pr: continue
        x, y, z, ppu = pr; s = ppu * CHAR_H / 540
        extra = dict(blink=(int((t + (0.7 if who == 'vil' else 0)) * 10) % 33 == 0))
        if who == 'vil': extra.update(b.get('extra', {})); extra.update(b.get('extra_vil', {}))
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
    if 'sp' not in b: return
    words = b['txt'].split(); kt = t - b['t']; dur = len(b['audio']) / SR
    shown = min(len(words), int(kt / max(dur, 0.01) * len(words) * 1.15) + 1)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    # layout lines (max width 640)
    lines = [[]]; widths = [0]
    for i, w in enumerate(words):
        sz = 70 if w in b['key'] else 58; c.set_font_size(sz); ww = c.text_extents(w + ' ').x_advance
        if widths[-1] + ww > 590 and lines[-1]: lines.append([]); widths.append(0)
        lines[-1].append((i, w, sz, ww)); widths[-1] += ww
    if len(lines) > 1 and len(lines[-1]) == 1 and len(lines[-2]) > 2:   # no orphan word on the last line
        mv = lines[-2].pop(); widths[-2] -= mv[3]; lines[-1].insert(0, mv); widths[-1] += mv[3]
    y = 235
    for li, ln in enumerate(lines):
        x = W / 2 - widths[li] / 2
        for (i, w, sz, ww) in ln:
            if i < shown:
                age = kt - (i / (len(words) * 1.15)) * dur; pop = 1 + 0.12 * max(0, 1 - age / 0.1)
                col = (1, 0.86, 0.1) if w in b['key'] else (1, 1, 1)
                c.set_font_size(sz); wordw = c.text_extents(w).x_advance
                c.save(); c.translate(x + wordw / 2, y); c.scale(pop, pop)
                text(c, w, 0, 0, sz, col, 12); c.restore()
            x += ww
        y += 80

def frame(n):
    t = n / FPS; i, b = beat_at(t); kt = t - b['t']
    if b.get('act') == 'freeze':
        n0 = int((b['t'] - 1e-3) * FPS); pb = TL[i - 1]
        surf = draw_scene(n0, pb, n0 / FPS, cam_for(n0)); c = cairo.Context(surf)
        g = cairo.Context(surf); vignette(g)
        freeze_label(c, t, b['t'], b['title'], b['sub'], b['d'] + 0.1)
        return surf
    if b.get('act') in ('cap1', 'cap2'):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); draw_cap(c, b['act'], kt)
    elif b.get('act') == 'cap3':
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); draw_box(c, kt)
    elif b.get('vis') == 'fan':
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); draw_fan(c, kt)
    elif b.get('act') == 'evid':
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); draw_evid(c, kt)
    else:
        cm = cam_for(n); surf = draw_scene(n, b, t, cm)
        if b.get('zoom') is not None:
            who = b.get('sp') or b.get('who'); hs = head_screen(who, cm)
            if b['a'] == 'c4': hs = head_screen('vil', cm)   # zoom onto the villain's fan line
            z = snap_zoom(t, b['t'] + b['zoom'])
            if hs: surf = apply_zoom(surf, z, hs[0], hs[1] + (hs[3] * 1.4 if b['a'] == 'c4' else 0))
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
