"""PC-Heads ep: When You Eat the Whole Advent Calendar (Cop vs Villain)."""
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
CHOC = (0.36, 0.2, 0.1)

def choco(c, full=True):
    # running gag: chocolate smeared all over his face + a gold foil wrapper stuck on the screen
    c.set_source_rgba(*CHOC, 0.95)
    if full:
        for (x, y, r) in ((-72, 74, 20), (-50, 82, 14), (62, 70, 18), (80, 52, 11), (-95, 28, 9), (20, 86, 12)):
            c.arc(x, y, r, 0, 7); c.fill()
        c.move_to(62, 80); c.line_to(70, 108); c.line_to(54, 108); c.close_path(); c.fill()   # drip
        c.arc(62, 108, 8, 0, 7); c.fill()
    else:
        c.arc(132, 80, 12, 0, 7); c.fill()
    c.save(); c.translate(-120, -78); c.rotate(-0.35)
    c.move_to(-26, -20); c.line_to(22, -26); c.line_to(28, 18); c.line_to(-4, 26); c.line_to(-30, 14); c.close_path()
    c.set_source_rgb(1, 0.8, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(3); c.move_to(-12, -12); c.line_to(10, 4); c.stroke()
    c.restore(); c.new_path()

def cop_choc(c):   # final reveal: the cop has chocolate on HIS moustache too
    c.set_source_rgba(*CHOC, 0.95)
    for (x, y, r) in ((-40, 34, 13), (30, 30, 15), (52, 40, 10), (-12, 40, 9)):
        c.arc(x, y, r, 0, 7); c.fill()
    c.new_path()

def scr_wall(c):
    c.rectangle(-148, -100, 296, 190); c.set_source_rgb(0.3, 0.17, 0.08); c.fill()
    for i in range(4):
        for j in range(3):
            rrect(c, -132 + i * 66, -88 + j * 52, 58, 44, 6); c.set_source_rgb(0.42, 0.25, 0.12); c.fill()
    rrect(c, -140, 50, 280, 34, 6); c.set_source_rgba(0, 0, 0, 0.6); c.fill()
    text(c, "wallpaper.jpg (real)", 0, 75, 22, (1, 1, 1), 0)
    choco(c, False)
def scr_update(c):
    c.rectangle(-148, -100, 296, 190); c.set_source_rgb(0.0, 0.33, 0.62); c.fill()
    text(c, "Installing", 0, -48, 28, (1, 1, 1), 0); text(c, "CHRISTMAS 24.0", 0, -10, 34, (1, 0.9, 0.3), 0)
    rrect(c, -110, 14, 220, 26, 6); c.set_source_rgb(1, 1, 1); c.set_line_width(3); c.stroke()
    c.rectangle(-106, 18, 212 * min(1, 0.4 + 0.6 * ((_T[0] * 0.7) % 1)), 18); c.fill()
    text(c, "do not open the fridge", 0, 70, 18, (0.85, 0.9, 1), 0)
    choco(c, False)
def scr_nogift(c):
    c.rectangle(-148, -100, 296, 190); c.set_source_rgb(0.08, 0.05, 0.05); c.fill()
    rrect(c, -40, -70, 80, 64, 6); fs(c, (0.45, 0.45, 0.48), 4); c.rectangle(-6, -70, 12, 64); c.set_source_rgb(0.3, 0.3, 0.32); c.fill()
    text(c, "PRESENTS:", 0, 32, 30, (1, 1, 1), 0); text(c, "0", 0, 80, 46, (1, 0.25, 0.25), 0)
    choco(c, False)
V = dict(overlay=choco); VWALL = dict(screen=scr_wall); VUPD = dict(screen=scr_update); VNG = dict(screen=scr_nogift)
CC = dict(overlay=cop_choc)
U_CRICK = 'synth_crickets'; U_TROMB = 'synth_sad_trombone'
GLITCH = [(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.5), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5), (0.05, S('FGHTImpt_PunchHarder_OS_02'), 0.5)]

BEATS = [
 dict(sp='cop', a='c1', txt="WHO ate the ADVENT calendar?!", key=['WHO', 'ADVENT', 'calendar?!'], ex='angry', cam=OPEN, slam=0.05, extra_vil=V, lst='shock',
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.9), (0.02, U('yt_cartoon_metal_thunk_02'), 0.5)], icons=[(0.3, 'cop', 'anger')]),
 dict(sp='vil', a='v1', txt="Not me. I'm on a DIET.", key=['DIET.'], ex='smug', cam=VIL_CU, extra_vil=V, lst='sus'),
 dict(sp='cop', a='c2', txt="There's chocolate on your FACE.", key=['chocolate', 'FACE.'], ex='deadpan', cam=COP_LOW, extra_vil=V, zoom=0.7, lst='smug'),
 dict(sp='vil', a='v2', txt="That's... my WALLPAPER.", key=['WALLPAPER.'], ex='sus', cam=VIL_LOWR, extra_vil=VWALL, icons=[(0.1, 'vil', 'sweat')], lst='deadpan'),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.6, cam=REACT_COP, extra_vil=VWALL, sfx=[(0.05, U(U_CRICK), 0.6)]),
 dict(sp='cop', a='c3', txt="It's December SEVENTH. All twenty-four doors are open.", key=['SEVENTH.', 'twenty-four', 'open.'], ex='deadpan', cam=COP_CU, extra_vil=V, lst='sus'),
 dict(sp='vil', a='v3', txt="I didn't EAT them! I DOWNLOADED them!", key=['EAT', 'DOWNLOADED'], ex='smug', cam=VIL_HI, extra_vil=V, icons=[(0.9, 'vil', 'excl')], lst='deadpan'),
 dict(act='download', d=1.65, sfx=[(0.05, S('UIClick_CasualMusicalConfirm_OS_01'), 0.35), (1.15, S('UIClick_CasualMusicalConfirm_OS_01'), 0.55), (1.2, U('yt_cartoon_boing'), 0.4)]),
 dict(sp='vil', a='v4', txt="It was an UPDATE! Christmas version... twenty-four!", key=['UPDATE!', 'twenty-four!'], ex='panic', cam=VIL_CU, extra_vil=VUPD, lst='deadpan'),
 dict(sp='cop', a='c4', txt="Updates don't come with CARAMEL.", key=['CARAMEL.'], ex='deadpan', cam=COP_LOW, extra_vil=V, zoom=0.9, lst='panic', sfx=[(1.3, S('MUSCStngr_SnareCrash_OS_01'), 0.3)]),
 dict(sp='vil', a='v5', txt="FINE! I pressed FAST FORWARD! HAHAHA", key=['FINE!', 'FAST', 'FORWARD!', 'HAHAHA'], ex='angry', ex2=(2.3, 'smug'), cam=VIL_LOWR, extra_vil=V, extra=dict(fan=6), lst='deadpan',
      speed=(0.6, 1.0)),
 dict(act='ffwd', d=1.75, sfx=[(0.2, U('yt_cartoon_metal_thunk_01'), 0.4), (0.35, U('yt_slide_whistle_rise_and_fall_01'), 0.3), (1.35, U('yt_slapping_three_faces'), 0.5)]),
 dict(sp='cop', a='c5', txt="So Christmas is OVER.", key=['OVER.'], ex='deadpan', cam=TWO, extra_vil=V, lst='shock'),
 dict(sp='vil', a='v6', txt="...wait. What about my PRESENTS?!", key=['PRESENTS?!'], ex='panic', cam=VIL_CU, extra_vil=VNG, lst='smug', icons=[(0.2, 'vil', 'sweat')],
      sfx=[(0.6, U(U_TROMB), 0.35)]),
 dict(act='prn', d=0.55, cam=PRN_SH, extra_vil=V, sfx=[(0.05, S('UIClick_CasualMusicalConfirm_OS_01'), 0.4), (0.1, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3)]),
 dict(act='evid', d=1.6, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (1.3, U('yt_slapping_three_faces'), 0.7), (1.32, S('DSGNImpt_ImpactCreepyReverb_OS_01'), 0.4)]),
 dict(sp='vil', a='v7', txt="AGH- WHO TOOK THAT?!", key=['AGH-', 'TOOK', 'THAT?!'], ex='glitch', cam=VIL_HI, extra_vil=V, glitch=True, extra=dict(fan=12), impact=0.05, lst='deadpan', sfx=GLITCH),
 dict(sp='vil', a='v8', txt="Wait... where's YOUR calendar?", key=['YOUR', 'calendar?'], ex='sus', cam=VIL_LOWR, extra_vil=V, lst='deadpan', icons=[(0.2, 'vil', 'quest')]),
 dict(sp='cop', a='c7', txt="Ate it in November.", key=['November.'], ex='deadpan', cam=COP_CU, extra_vil=V, extra_cop=CC, lst='shock', zoom=0.6),
 dict(sp='vil', a='v9', txt="NOVEMBER?!", key=['NOVEMBER?!'], ex='panic', cam=VIL_HI, extra_vil=V, extra_cop=CC, lst='deadpan', speed=(0.0, 0.5), icons=[(0.05, 'vil', 'shock')],
      sfx=[(0.0, U('yt_face_stretch_01'), 0.35)]),
 dict(sp='cop', a='c8', txt="I'm on a diet.", key=['diet.'], ex='smug', cam=COP_LOW, extra_vil=V, extra_cop=CC, zoom=0.15, lst='panic', sfx=[(0.6, S('MUSCStngr_SnareCrash_OS_01'), 0.3)]),
 dict(act='freeze', d=1.6, title="WHO'S WORSE?", sub="TEAM DAY 1 or TEAM NOVEMBER?",
      sfx=[(0.0, U('record_scratch_stop'), 0.9), (0.35, S('MUSCStngr_BanjoHumorous_OS_01'), 0.5)]),
]

def calendar(c, x, y, w, h, opened=24, k=0):
    rrect(c, x, y, w, h, 14); fs(c, (0.75, 0.1, 0.12), 8)
    cw = (w - 40) / 6; ch = (h - 40) / 4
    for i in range(24):
        cx = x + 20 + (i % 6) * cw; cy = y + 20 + (i // 6) * ch
        rrect(c, cx + 4, cy + 4, cw - 8, ch - 8, 6)
        if i < opened:
            c.set_source_rgb(0.2, 0.08, 0.06); c.fill()
            c.set_source_rgba(1, 0.8, 0.2, 0.8); c.rectangle(cx + 8, cy + ch - 18, 14, 8); c.fill()   # empty foil
        else:
            fs(c, (0.95, 0.9, 0.8), 4); text(c, str(i + 1), cx + cw / 2, cy + ch / 2 + 10, min(30, ch * 0.4), (0.6, 0.1, 0.1), 0)

def draw_download(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    window(c, 40, 380, 640, 520, "Downloads")
    c.save(); c.translate(80, 480)
    rrect(c, 0, 0, 120, 140, 10); fs(c, (0.95, 0.8, 0.3), 6); text(c, "ZIP", 60, 85, 36, (0.4, 0.25, 0.05), 0)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(30); c.set_source_rgb(0.1, 0.1, 0.12)
    c.move_to(145, 45); c.show_text("Advent_Chocolates"); c.move_to(145, 85); c.show_text("_1-24.zip")
    p = ease(min(1, k / 1.05))
    rrect(c, 0, 180, 560, 40, 10); c.set_source_rgb(0.85, 0.85, 0.88); c.fill()
    rrect(c, 0, 180, 560 * p, 40, 10); c.set_source_rgb(0.2, 0.7, 0.3); c.fill()
    text(c, f"{int(p * 100)}%", 280, 212, 30, (0.1, 0.1, 0.12), 0)
    if k > 1.15:
        c.set_font_size(32); c.set_source_rgb(0.1, 0.1, 0.12); c.move_to(0, 290); c.show_text("Saved to:")
    c.restore()
    stamp(c, "STOMACH (C:)", 360, 840, k - 1.15, -0.1, 60, (0.85, 0.1, 0.1))

def draw_ffwd(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    calendar(c, 60, 330, 600, 420, 24)
    # date counter flipping 7 -> 24
    d = 7 + int(17 * ease(min(1, max(0, k - 0.3) / 0.9)))
    rrect(c, 200, 790, 320, 120, 16); fs(c, (1, 1, 1), 8)
    text(c, f"DEC {d}", 360, 875, 74, (0.8, 0.1, 0.1), 0)
    keycap(c, 360, 1040, 200, ">>", k > 0.2)
    if k < 0.35: mitten(c, 430, 1200 - 140 * ease(min(1, k / 0.2)), -0.3, 2.0)
    if 0.3 < k < 1.2: speed_lines(c, k, 0.6, 3, 360, 850)
    stamp(c, "CHRISTMAS: OVER", 360, 560, k - 1.35, -0.14, 40, (0.85, 0.1, 0.1))

def draw_evid(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    c.save(); c.translate(360, 1060); c.scale(2.4, 2.4); printer(c, 0, 0, k, 1); c.restore()
    slide = ease(min(1, k / 0.9)); top = 1060 - 140 * 2.4 + 30 - 560 * slide
    c.save(); c.rectangle(130, top, 460, 560 * slide + 10); c.clip()
    c.rectangle(130, top, 460, 570); c.set_source_rgb(0.98, 0.98, 0.96); c.fill()
    # sepia webcam photo: him with his head inside the calendar at 3 AM
    c.rectangle(150, top + 20, 420, 440); c.set_source_rgb(0.42, 0.33, 0.22); c.fill()
    c.save(); c.translate(360, top + 470); c.scale(0.62, 0.62)
    character(c, 'vil', 0, 0, 'smug', 0.6 * abs(math.sin(k * 9)), k, 1, dict(overlay=choco)); c.restore()
    calendar(c, 175, top + 300, 370, 150, 24)
    c.set_source_rgba(0.55, 0.4, 0.2, 0.35); c.rectangle(150, top + 20, 420, 440); c.fill()
    text(c, "WEBCAM  03:02 AM", 360, top + 60, 32, (1, 0.3, 0.3), 6)
    c.set_source_rgb(0.85, 0.1, 0.1); c.arc(170, top + 48, 8, 0, 7); c.fill()
    text(c, "Dec 1st", 360, top + 515, 34, (0.1, 0.1, 0.12), 0)
    c.restore()
    stamp(c, "EVIDENCE", 360, 470, k - 1.3, -0.2, 76, (0.85, 0.1, 0.1))

INSERTS = dict(download=draw_download, ffwd=draw_ffwd, evid=draw_evid)


# ---------------- audio prep ----------------
def trim(a, sr=SR, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * sr)): min(len(a), idx[-1] + int(0.05 * sr))]

TEMPO = float(os.environ.get('TEMPO', 1.25))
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
    if b.get('sp'):
        ex_of[b['sp']] = b['ex']
        if b.get('ex2') and kt >= b['ex2'][0]: ex_of[b['sp']] = b['ex2'][1]
    if b.get('act') == 'react': ex_of[b['who']] = b['ex']
    # listener expressions
    if b.get('sp') == 'vil' and b['ex'] == 'panic': ex_of['cop'] = 'deadpan'
    _T[0] = t
    if b.get('sp') and b.get('lst'): ex_of['cop' if b['sp'] == 'vil' else 'vil'] = b['lst']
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
    if b.get('act') in INSERTS:
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); INSERTS[b['act']](c, kt)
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
    mus, msr = sf.read(f'{UA}/music/jingle_bells_bed.wav', always_2d=True); mus = mus.mean(1)
    st = int(0.0 * SR); fz = [b for b in TL if b.get('act') == 'freeze'][0]['t']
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
        subprocess.run(['node', os.path.expanduser('~/pcheads_ep/drive2.js'), 'cams_peek.json', 'fr_peek', 'xmas.html'], check=True)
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
