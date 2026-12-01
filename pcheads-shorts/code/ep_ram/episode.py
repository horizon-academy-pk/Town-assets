"""PC-Heads ep: 'When You Download More RAM' (Cop vs Villain)."""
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
VIL_HI = shot((2.15, 1.95, -1.25), (2.25, 1.8, -1.45), (2.55, 0.74, -2.8), (2.55, 0.76, -2.8), 52)
VIL_LOWR = shot((2.8, 0.75, -1.0), (2.7, 0.8, -1.2), (2.55, 0.8, -2.8), (2.55, 0.8, -2.8), 50)
TWO    = shot((3.0, 1.15, -0.3), (3.0, 1.1, -0.45), (3.0, 0.72, -2.8), (3.0, 0.72, -2.8), 60)
TWO_R  = shot((2.8, 1.2, -0.3), (2.9, 1.12, -0.45), (3.0, 0.72, -2.8), (3.0, 0.72, -2.8), 60)
PRN_SH = shot((1.75, 1.05, -4.0), (1.55, 0.95, -4.3), (1.05, 0.62, -5.42), (1.05, 0.6, -5.42), 50)
REACT_COP = shot((3.46, 0.95, -1.15), (3.46, 0.95, -1.17), (3.45, 0.76, -2.8), (3.45, 0.76, -2.8), 50)
VIL_HI_W = shot((2.1, 2.05, -1.0), (2.2, 1.9, -1.2), (2.55, 0.65, -2.8), (2.55, 0.67, -2.8), 52)
VIL_CU_R = shot((2.54, 0.97, -1.15), (2.54, 0.97, -1.18), (2.55, 0.78, -2.8), (2.55, 0.78, -2.8), 50)
COP_CU_S = shot((3.46, 0.96, -1.05), (3.46, 0.96, -1.12), (3.45, 0.76, -2.8), (3.45, 0.76, -2.8), 50)
VIL_SNEAK = shot((2.05, 1.0, -1.0), (2.05, 0.98, -1.1), (2.0, 0.78, -2.8), (2.0, 0.78, -2.8), 52)
TWO_W  = shot((2.9, 1.2, -0.25), (2.6, 1.15, -0.4), (2.9, 0.72, -2.8), (2.55, 0.72, -2.8), 62)

# ---------- running gag: RAM sticks taped on his head ("antennas") ----------
def _stick(c, x, y, rot, h=120):
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -17, -h, 34, h, 4); fs(c, (0.12, 0.5, 0.25), 4)
    for j in range(4): c.rectangle(-9, -h + 14 + j * 24, 18, 14); c.set_source_rgb(0.08, 0.08, 0.09); c.fill()
    c.rectangle(-15, -8, 30, 6); c.set_source_rgb(0.95, 0.78, 0.2); c.fill()
    c.restore(); c.new_path()
def _tape(c, x, y, rot):
    c.save(); c.translate(x, y); c.rotate(rot); rrect(c, -30, -9, 60, 18, 3); c.set_source_rgba(0.93, 0.86, 0.62, 0.92); c.fill(); c.restore(); c.new_path()
STICKS = [(-95, -112, -0.35), (-35, -118, -0.1), (35, -118, 0.1), (95, -112, 0.35)]
def ov_ram(c, extra5=False):
    for (x, y, r) in STICKS: _stick(c, x, y, r)
    if extra5: _stick(c, 0, -120, 0.0, 150)
    for (x, y, r) in STICKS: _tape(c, x, y - 4, r * 0.5)
    if extra5: _tape(c, 0, -124, 0)
def ov_ram2(c): ov_ram(c, True)
R1 = dict(overlay=ov_ram); R2 = dict(overlay=ov_ram2)
_T = [0.0]; _KT = [0.0]
def _spinner(c, r=38, cx=0, cy=-10):
    c.set_source_rgba(0, 0, 0, 0.55); c.arc(cx, cy, r + 22, 0, 7); c.fill()
    for j in range(8):
        a = j / 8 * 2 * math.pi + _T[0] * 9; c.set_source_rgba(1, 1, 1, 0.2 + 0.8 * j / 8)
        c.arc(cx + r * math.cos(a), cy + r * math.sin(a), 8, 0, 7); c.fill()
    c.new_path()
def ov_lag(c):   # cop buffers in the middle of his line
    if BUF[0] <= _KT[0] < BUF[1]: _spinner(c)
BUF = [9, 9]
def ov_lag_always(c): _spinner(c)
def ov_ram_lag(c): _spinner(c)
def scr_frozen(c):
    face(c, 'cop', 'angry', 0.55, 3.3, False)
    c.set_source_rgba(1, 1, 1, 0.28); rrect(c, -148, -100, 296, 190, 10); c.fill()
    rrect(c, -148, -100, 296, 34, 8); c.set_source_rgba(0.9, 0.92, 0.96, 0.95); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(19)
    s_ = "(Not Responding)"; e = c.text_extents(s_); c.move_to(-e.width / 2, -76); c.set_source_rgb(0.2, 0.2, 0.25); c.show_text(s_); c.new_path()
def ov_64(c):
    rrect(c, 62, -96, 82, 36, 8); c.set_source_rgb(0.15, 0.75, 0.3); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(22); c.set_source_rgb(1, 1, 1)
    c.move_to(70, -70); c.show_text("64 GB"); c.new_path()
LAG = dict(overlay=ov_lag); FROZEN = dict(screen=scr_frozen); FAST = dict(overlay=ov_64)
VLAG = dict(overlay=ov_ram_lag)
SNEAK = (0.0, -0.55)

BEATS = [
 dict(sp='cop', a='c1', txt="WHERE. IS. MY. RAM?!", key=['WHERE.', 'RAM?!'], ex='angry', cam=OPEN, slam=0.05, extra_vil=R1, music=True,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.9), (0.02, U('yt_cartoon_metal_thunk_02'), 0.5)], icons=[(0.3, 'cop', 'anger')], impact=0.05),
 dict(sp='vil', a='v1', txt="What RAM? I was BORN with this RAM.", key=['BORN'], ex='smug', cam=VIL_CU, extra_vil=R1),
 dict(act='prnbeep', d=0.75, cam=PRN_SH, sfx=[(0.08, S('UIAlert_SciFiHighTechError_OS_01'), 0.45), (0.35, S('UIAlert_SciFiHighTechError_OS_01'), 0.45)]),
 dict(sp='cop', a='c2', txt="Then why is RAM taped to your HEAD?", key=['RAM', 'HEAD?'], ex='stern', cam=COP_LOW, extra_vil=R1),
 dict(sp='vil', a='v2', txt="...Those are my ANTENNAS.", key=['ANTENNAS.'], ex='sus', cam=VIL_HI_W, extra_vil=R1, zoom=0.5,
      icons=[(0.2, 'vil', 'sweat')], sfx=[(0.3, U('yt_face_stretch_01'), 0.25)]),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.6, cam=REACT_COP, extra_vil=R1, sfx=[(0.1, S('MUSCStngr_BanjoHumorous_OS_02'), 0.4)]),
 dict(sp='cop', a='c3', txt="I'm so slow I can't even fin... finish my SENTENCES!", key=['slow', 'SENTENCES!'], ex='angry', cam=COP_CU, extra_vil=R1,
      extra_cop=LAG, buf=(0.36, 0.62)),
 dict(sp='vil', a='v3', txt="Sounds like a YOU problem.", key=['YOU'], ex='smirk', cam=VIL_LOWR, extra_vil=R1, extra=dict(fan=4)),
 dict(sp='cop', a='c4', txt="It's a RAM problem!", key=['RAM'], ex='angry', cam=TWO, slam=0.05, extra_vil=R1, who_zoom='cop', zoom=0.1,
      sfx=[(0.05, U('yt_slapping_three_faces'), 0.55)], icons=[(0.15, 'cop', 'anger')]),
 # ---- excuse 1: download
 dict(sp='vil', a='v4', txt="FINE! I DOWNLOADED more RAM!", key=['DOWNLOADED', 'RAM!'], ex='panic', cam=VIL_HI, extra_vil=R1, extra=dict(fan=8),
      icons=[(0.1, 'vil', 'sweat')], speed=(0.0, 0.4)),
 dict(act='download', d=2.0, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (0.4, U('yt_cartoon_metal_thunk_01'), 0.35), (1.45, S('UIClick_CasualMusicalConfirm_OS_01'), 0.55)]),
 dict(sp='cop', a='c5', txt="You can't download RAM.", key=["can't", 'RAM.'], ex='deadpan', cam=COP_CU, extra_vil=R1),
 dict(sp='vil', a='v5', txt="Then what did I DOWNLOAD?!", key=['DOWNLOAD?!'], ex='shock', cam=VIL_CU, extra_vil=R1, icons=[(0.15, 'vil', 'quest')]),
 dict(act='virus', d=2.1, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3)] + [(0.3 + 0.25 * i, U('yt_cartoon_boing'), 0.18) for i in range(4)] +
      [(1.45, S('UIAlert_SciFiHighTechError_OS_01'), 0.6)], impact=1.45),
 dict(act='react', who='vil', ex='panic', icon='skull', d=0.6, cam=VIL_CU_R, extra_vil=R1, extra=dict(fan=8), sfx=[(0.1, S('MUSCStngr_LossMallet_OS_01'), 0.4)]),
 # ---- excuse 2: Chrome
 dict(sp='vil', a='v6', txt="Okay. Chrome GAVE it to me.", key=['Chrome', 'GAVE'], ex='smug', cam=VIL_LOWR, extra_vil=R2,
      sfx=[(0.15, U('yt_cartoon_boing'), 0.45)]),
 dict(sp='cop', a='c6', txt="Chrome has NEVER given anyone RAM.", key=['NEVER'], ex='stern', cam=COP_LOW, extra_vil=R2, zoom=0.5),
 dict(act='tm', d=2.0, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3)] + [(0.15 + 0.22 * i, U('yt_cartoon_boing'), 0.18) for i in range(3)] + [(1.25, U('yt_cartoon_metal_thunk_03'), 0.45)]),
 dict(act='react', who='vil', ex='sus', icon='sweat', d=0.55, cam=VIL_CU_R, extra_vil=R2),
 # ---- excuse 3: the cloud
 dict(sp='vil', a='v7', txt="Fine. I got it from the CLOUD.", key=['CLOUD.'], ex='smug', cam=VIL_CU, extra_vil=R2),
 dict(act='cloud', d=1.9, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3)] + [(0.3 + 0.2 * i, U('yt_cartoon_boing'), 0.15) for i in range(4)]),
 dict(sp='cop', a='c7', txt="The cloud is just someone ELSE'S computer.", key=["ELSE'S", 'computer.'], ex='deadpan', cam=COP_CU, extra_vil=R2),
 dict(sp='vil', a='v8', txt="Exactly. YOURS.", key=['YOURS.'], ex='smug', cam=VIL_LOWR, extra_vil=R2, zoom=0.45),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.6, cam=REACT_COP, extra_vil=R2),
 dict(sp='vil', a='v9', txt="...wait.", key=['wait.'], ex='shock', cam=VIL_CU, extra_vil=R2, icons=[(0.0, 'vil', 'excl')], extra=dict(fan=8),
      sfx=[(0.0, U('record_scratch_baby'), 0.5)]),
 # ---- mid twist: the cop freezes, the villain sneaks out
 dict(sp='cop', a='c8', txt="You just confe-", key=['confe-'], ex='angry', cam=TWO, extra_vil=R2, sfx_tail=True),
 dict(act='freezecop', d=1.1, cam=COP_CU_S, extra_cop=FROZEN, extra_vil=R2,
      sfx=[(0.0, S('UIAlert_SciFiHighTechError_OS_01'), 0.5), (0.25, U('yt_slide_whistle_rise_and_fall_01'), 0.25)], impact=0.0),
 dict(sp='vil', a='v10', txt="He's frozen. I'm OUT.", key=['frozen.', 'OUT.'], ex='smug', cam=TWO_W, extra_cop=FROZEN, extra_vil=R2, vdx=SNEAK,
      sfx=[(0.0, U('yt_xylophone_tiptoe_scale'), 0.45)]),
 dict(sp='cop', a='c9', txt="Nice try.", key=['Nice', 'try.'], ex='smirk', cam=COP_CU, extra_vil=R2, vdx=(-0.55, -0.55), zoom=0.05),
 dict(act='react', who='vil', ex='panic', icon='sweat', d=0.6, cam=VIL_SNEAK, extra_vil=R2, vdx=(-0.55, -0.55), extra=dict(fan=9),
      sfx=[(0.05, S('MUSCStngr_BanjoHumorous_OS_01'), 0.4)]),
 # ---- printer B-plot + evidence
 dict(sp='cop', a='c10', txt="Printer! PRINT the confession!", key=['PRINT', 'confession!'], ex='angry', cam=TWO_R, extra_vil=R2,
      sfx=[(0.3, U('yt_drum_roll_02'), 0.3)]),
 dict(act='jam', d=1.3, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (0.6, U('yt_cartoon_metal_thunk_03'), 0.5), (0.7, S('UIAlert_SciFiHighTechError_OS_01'), 0.5)], impact=0.6),
 dict(sp='vil', a='v11', txt="Ha! Even the printer's on MY side!", key=['printer', 'MY'], ex='smug', cam=VIL_LOWR, extra_vil=R2),
 dict(act='slap', d=0.7, sfx=[(0.22, U('yt_slapping_three_faces'), 0.8), (0.25, U('yt_cartoon_ringing_hit_01'), 0.35)], impact=0.24),
 dict(act='evid', d=2.0, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (1.35, U('yt_slapping_three_faces'), 0.7), (1.4, S('DSGNImpt_ImpactCreepyReverb_OS_01'), 0.4)]),
 dict(sp='cop', a='c11', txt="Printers jam for everyone... except the POLICE.", key=['POLICE.'], ex='smug', cam=TWO, extra_vil=R2, who_zoom='cop', zoom=None,
      sfx_end=(S('MUSCStngr_ElectricGuitarNegative_OS_01'), 0.45)),
 dict(sp='vil', a='v12', txt="AGH- I can explain-", key=['AGH-'], ex='glitch', cam=VIL_HI, glitch=True, impact=0.02, extra_vil=R2,
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.6), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5), (0.0, S('FGHTImpt_PunchHarder_OS_02'), 0.6)]),
 # ---- double ending: RAM goes home, now HE lags
 dict(act='ramfly', d=1.0, cam=TWO, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.4)] + [(0.25 + 0.12 * i, U('yt_cartoon_boing'), 0.25) for i in range(5)]),
 dict(sp='cop', a='c12', txt="Ahh. Sixty-four gigs. I feel TWENTY again!", key=['Sixty-four', 'TWENTY'], ex='smug', cam=COP_LOW, extra_cop=FAST,
      speed=(0.0, 0.6), icons=[(0.1, 'cop', 'excl')], sfx=[(0.0, S('MUSCStngr_VictoryMallet_OS_01'), 0.35)]),
 dict(sp='vil', a='v13', txt="I c-c-can expl...", key=['expl...'], ex='panic', cam=VIL_HI_W, extra_vil=VLAG, extra=dict(fan=0.3)),
 dict(sp='cop', a='c13', txt="Sounds like a YOU problem.", key=['YOU'], ex='deadpan', cam=COP_CU, extra_cop=FAST, zoom=0.55),
 dict(act='freeze', d=2.0, title="YEP. KARMA LOADED.", sub="100% complete. 0% lag.",
      sfx=[(0.0, U('record_scratch_stop'), 0.9), (0.4, S('MUSCStngr_BanjoHumorous_OS_01'), 0.6)]),
]


# ---------------- audio prep ----------------
def trim(a, sr=SR, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * sr)): min(len(a), idx[-1] + int(0.05 * sr))]

TEMPO = 1.05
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

def _bg(c): c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
def _txt(c, s_, x, y, sz, col=(0.12, 0.12, 0.15)):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz); c.set_source_rgb(*col); c.move_to(x, y); c.show_text(s_)
def _ramicon(c, x, y, sc=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    rrect(c, -80, -26, 160, 52, 6); fs(c, (0.12, 0.5, 0.25), 5)
    for j in range(4): c.rectangle(-66 + j * 36, -16, 24, 20); c.set_source_rgb(0.08, 0.08, 0.09); c.fill()
    c.rectangle(-74, 14, 148, 8); c.set_source_rgb(0.95, 0.78, 0.2); c.fill(); c.restore(); c.new_path()
def draw_download(c, k):
    _bg(c); window(c, 40, 360, 640, 660, "freeram.totallyreal")
    text(c, "DOWNLOAD", 360, 500, 64, (0.12, 0.12, 0.15), 0); text(c, "FREE RAM", 360, 575, 64, (0.15, 0.6, 0.25), 0)
    _ramicon(c, 360, 650, 1.3)
    _txt(c, "64 GB  -  100% LEGIT  -  NO VIRUS", 92, 730, 26, (0.85, 0.1, 0.1))
    down = 0.4 <= k < 0.5
    rrect(c, 160, 770, 400, 90, 16); c.set_source_rgb(0.12, 0.62, 0.25) if not down else c.set_source_rgb(0.08, 0.45, 0.18); c.fill()
    text(c, "DOWNLOAD", 360, 832, 46, (1, 1, 1), 0)
    if k < 0.55: p = ease(min(1, k / 0.4)); mitten(c, 640 - 220 * p, 1220 - 380 * p, -0.3, 2.0)
    if k > 0.55:
        p = min(1, (k - 0.55) / 0.85); rrect(c, 90, 900, 540, 46, 10); c.set_source_rgb(0.85, 0.85, 0.88); c.fill()
        rrect(c, 90, 900, 540 * p, 46, 10); c.set_source_rgb(0.2, 0.75, 0.3); c.fill()
        _txt(c, f"Downloading RAM... {int(p*100)}%", 92, 990, 30)
    if k > 1.45: stamp(c, "RAM ADDED?", 360, 1120, k - 1.45, -0.08, 56, (0.15, 0.6, 0.25))
def draw_virus(c, k):
    _bg(c); window(c, 50, 380, 620, 600, "FREE_RAM.exe - Setup")
    _txt(c, "Installed successfully:", 90, 490, 34)
    rows = [("RAM", "0 GB", (0.45, 0.45, 0.5)), ("Viruses", "47", (0.85, 0.1, 0.1)), ("Toolbars", "3", (0.9, 0.45, 0.05)), ("Crypto miner", "1", (0.85, 0.1, 0.1))]
    for i, (nm, v, col) in enumerate(rows):
        if k < 0.3 + 0.25 * i: continue
        y = 570 + i * 90; _txt(c, nm, 100, y, 40); c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(44)
        e = c.text_extents(v); c.move_to(620 - e.width, y); c.set_source_rgb(*col); c.show_text(v)
    if k > 1.45: stamp(c, "SCAMMED", 360, 1090, k - 1.45, -0.12, 76)
def draw_tm(c, k):
    _bg(c); window(c, 40, 330, 640, 720, "Task Manager")
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(26); c.set_source_rgb(0.45, 0.45, 0.5); c.move_to(70, 440); c.show_text("NAME"); c.move_to(480, 440); c.show_text("MEMORY")
    rows = [("chrome.exe (84 tabs)", "ALL OF IT", (0.85, 0.1, 0.1)), ("Villain.exe", "64 GB", (0.9, 0.45, 0.05)), ("Cop.exe", "0.5 GB", (0.45, 0.45, 0.5))]
    for i, (nm, st, col) in enumerate(rows):
        if k < 0.15 + 0.22 * i: continue
        y = 470 + i * 120
        if i == 0: rrect(c, 55, y, 610, 100, 8); c.set_source_rgb(1.0, 0.88, 0.88); c.fill()
        c.set_font_size(30); c.set_source_rgb(0.1, 0.1, 0.12); c.move_to(70, y + 64); c.show_text(nm)
        c.set_font_size(30); c.set_source_rgb(*col); c.move_to(480, y + 63); c.show_text(st)
    if k > 0.9: _txt(c, "RAM given away: 0 bytes", 70, 880, 34, (0.2, 0.2, 0.25))
    if k > 1.25: stamp(c, "IT ONLY TAKES", 360, 990, k - 1.25, -0.08, 56)
def _cloud(c, x, y, sc):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    P = [(-90, 10, 60), (-20, -30, 80), (70, -5, 65), (120, 25, 45), (-140, 35, 40)]
    for lw, col in ((14, INK), (0, (0.97, 0.98, 1.0))):
        for (cx, cy, r) in P: c.new_sub_path(); c.arc(cx, cy, r + lw / 2, 0, 7)
        c.rectangle(-150 - lw / 2, 20, 290 + lw, 60 + lw / 2); c.set_source_rgb(*col); c.fill()
    c.restore(); c.new_path()
def draw_cloud(c, k):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.35, 0.6, 0.95); g.add_color_stop_rgb(1, 0.65, 0.82, 1); c.set_source(g); c.paint()
    _cloud(c, 360, 420, 1.3)
    rnd = random.Random(3)
    for i in range(7):
        t0 = 0.15 + i * 0.14
        if k < t0: continue
        f = (k - t0) / 0.9; x = 200 + rnd.uniform(0, 320); y = 520 + f * 700
        if y < H + 60: _ramicon(c, x, y, 0.6, rnd.uniform(-0.6, 0.6) + f)
    if k > 1.0:   # the cable from the cloud goes straight into... the cop's PC
        p = ease(min(1, (k - 1.0) / 0.35))
        c.set_source_rgb(*INK); c.set_line_width(10); c.move_to(470, 500); c.curve_to(620, 600, 650, 800, 650, 800 + 260 * p); c.stroke()
        if p >= 1:
            rrect(c, 380, 1030, 300, 80, 12); fs(c, (0.16, 0.18, 0.25), 6)
            text(c, "COP'S PC", 530, 1088, 44, (0.35, 0.65, 1.0), 8)
def draw_jam(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    sh = 6 * math.sin(k * 60) if 0.6 < k < 0.9 else 0
    c.save(); c.translate(360 + sh, 1000); c.scale(2.6, 2.6); printer(c, 0, 0, k, 1); c.restore()
    c.save(); c.translate(360 + sh, 640); c.rotate(0.3 * math.sin(k * 8) if k > 0.6 else 0)
    c.move_to(-120, 0); c.curve_to(-60, -80, 40, 60, 120, -30); c.line_to(110, 30); c.curve_to(40, 100, -60, -30, -120, 50); c.close_path(); fs(c, (0.98, 0.98, 0.96), 6); c.restore()
    if k > 0.65 and int(k * 6) % 2 == 0: text(c, "PAPER JAM", 360, 420, 90, (1, 0.2, 0.2), 14)
def draw_slap(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    sh = 14 * math.sin(k * 70) * max(0, 1 - (k - 0.24) / 0.3) if k > 0.24 else 0
    c.save(); c.translate(360 + sh, 1000); c.scale(2.6, 2.6); printer(c, 0, 0, k, 1); c.restore()
    p = ease(min(1, k / 0.24)); mitten(c, -60 + 330 * p, 560 + 90 * p, 0.6 - 0.9 * p, 3.4)
    if k > 0.24:
        for i in range(6):
            a = i / 6 * 2 * math.pi; r = 90 + 160 * min(1, (k - 0.24) / 0.25)
            c.move_to(330 + r * math.cos(a), 700 + r * math.sin(a)); c.line_to(330 + (r + 60) * math.cos(a), 700 + (r + 60) * math.sin(a))
        c.set_source_rgb(1, 0.9, 0.2); c.set_line_width(12); c.stroke()
        text(c, "SLAP!", 360, 420, 110, (1, 0.85, 0.1), 16)

def draw_evid(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    c.save(); c.translate(360, 1000); c.scale(2.6, 2.6); printer(c, 0, 0, k, 1); c.restore()
    slide = ease(min(1, k / 1.0)); top = 1000 - 140 * 2.6 + 30 - 600 * slide
    c.rectangle(150, top, 420, 600 * slide + 10); c.set_source_rgb(0.98, 0.98, 0.96); c.fill()
    lines = [("TRANSCRIPT 10:42 AM", 34, (0.1, 0.1, 0.1)), ("COP: someone ELSE'S", 30, (0.15, 0.15, 0.15)),
             ("        computer.", 30, (0.15, 0.15, 0.15)), ("RED: Exactly. YOURS.", 32, (0.8, 0.1, 0.1)),
             ("VERDICT: RAM THIEF", 36, (0.8, 0.1, 0.1))]
    c.save(); c.rectangle(150, top, 420, 600 * slide + 10); c.clip()
    for j, (s_, sz, col) in enumerate(lines):
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz)
        c.set_source_rgb(*col); c.move_to(180, top + 70 + j * 95); c.show_text(s_)
    c.restore()
    stamp(c, "EVIDENCE", 360, 640, k - 1.35, -0.2, 70, (0.85, 0.1, 0.1))
# ---------------- scene frame ----------------
_bgcache = {}
def png(p):
    return cairo.ImageSurface.create_from_png(p)

_VDX = [0.0]
def AN(who):
    ax, ay, az = ANCH[who]
    return (ax + (_VDX[0] if who == 'vil' else 0), ay, az)
def set_vdx(b, t):
    v = b.get('vdx')
    _VDX[0] = 0.0 if not v else v[0] + (v[1] - v[0]) * ease((t - b['t']) / max(b['d'], 1e-3))
def head_screen(who, cm):
    ax, ay, az = AN(who); pr = project((ax, ay + 0.74, az), cm)
    if not pr: return None
    s = pr[3] * CHAR_H / 540; return pr[0], pr[1], 340 * s, 230 * s, pr[3]

def draw_scene(n, b, t, cm):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    c.set_source_surface(png(f'fr/{n:04d}_bg.png'), 0, 0); c.paint()
    kt = t - b['t']; set_vdx(b, t); _KT[0] = kt
    if b.get('buf'): BUF[0] = b['buf'][0] * b['d']; BUF[1] = b['buf'][1] * b['d']
    ex_of = {'cop': 'stern', 'vil': 'sus'}
    if b.get('sp'): ex_of[b['sp']] = b['ex']
    if b.get('act') == 'react': ex_of[b['who']] = b['ex']
    # listener expressions
    if b.get('sp') == 'vil' and b['ex'] == 'panic': ex_of['cop'] = 'deadpan'
    _T[0] = t
    LST = {'c1': 'shock', 'v1': 'deadpan', 'c2': 'sus', 'v2': 'deadpan', 'c3': 'smug', 'v3': 'angry', 'c4': 'shock', 'v4': 'deadpan', 'c5': 'sus',
           'v5': 'deadpan', 'v6': 'sus', 'c6': 'shock', 'v7': 'deadpan', 'c7': 'smug', 'v8': 'deadpan', 'v9': 'smirk', 'c8': 'panic', 'v10': 'angry',
           'c9': 'panic', 'c10': 'smug', 'v11': 'deadpan', 'c11': 'panic', 'v12': 'smirk', 'c12': 'panic', 'v13': 'smug', 'c13': 'panic'}
    if b.get('sp') and b['a'] in LST: ex_of['cop' if b['sp'] == 'vil' else 'vil'] = LST[b['a']]
    order = sorted(['vil', 'cop'], key=lambda w: -(project(AN(w), cm) or (0, 0, 0))[2] if project(AN(w), cm) else 0)
    for who in order:
        pr = project(AN(who), cm)
        if not pr: continue
        x, y, z, ppu = pr; s = ppu * CHAR_H / 540
        extra = dict(blink=(int((t + (0.7 if who == 'vil' else 0)) * 10) % 33 == 0))
        if who == 'vil': extra.update(b.get('extra', {})); extra.update(b.get('extra_vil', {}))
        if who == 'cop': extra.update(b.get('extra_cop', {}))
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
    tp = project(TABLE, cm); cp = project(AN('vil'), cm)
    if tp and cp and tp[2] < cp[2] and os.path.exists(f'fr/{n:04d}_fg.png'):
        c.set_source_surface(png(f'fr/{n:04d}_fg.png'), 0, 0); c.paint()
    if b.get('act') == 'prnbeep' and pp:
        s = pp[3] * 0.36 / 190
        if int(kt * 8) % 2 == 0:
            c.set_source_rgba(1, 0.1, 0.1, 0.28); c.arc(pp[0], pp[1] - 70 * s, 140 * s, 0, 7); c.fill()
        react(c, 'excl', pp[0] + 110 * s, pp[1] - 200 * s, kt, 0.05, size=pp[3] / 700 * 1.2)
        text(c, "LIE DETECTED", pp[0], pp[1] - 300 * s, 62, (1, 0.2, 0.2), 10)
    if b.get('act') == 'ramfly':
        hv = head_screen('vil', cm); hc = head_screen('cop', cm)
        if hv and hc:
            for i_ in range(4):
                f = ease(min(1, max(0, (kt - 0.1 - 0.1 * i_) / 0.5)))
                if f <= 0:
                    x0 = hv[0] + (STICKS[i_][0] / 340) * hv[2]; y0 = hv[1] - 0.75 * hv[3]
                    _ramicon(c, x0, y0, hv[2] / 420, 1.57 + STICKS[i_][2]); continue
                x = hv[0] + (hc[0] - hv[0]) * f; y = hv[1] - 0.7 * hv[3] - 260 * math.sin(f * math.pi) * hv[2] / 300
                if f < 1: _ramicon(c, x, y, hv[2] / 260, f * 9)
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

INS = {'download': draw_download, 'virus': draw_virus, 'tm': draw_tm, 'cloud': draw_cloud, 'jam': draw_jam, 'slap': draw_slap}
def frame(n):
    t = n / FPS; i, b = beat_at(t); kt = t - b['t']
    if b.get('act') == 'freeze':
        n0 = int((b['t'] - 1e-3) * FPS); pb = TL[i - 1]
        surf = draw_scene(n0, pb, n0 / FPS, cam_for(n0)); c = cairo.Context(surf)
        g = cairo.Context(surf); vignette(g)
        freeze_label(c, t, b['t'], b['title'], b['sub'], b['d'] + 0.1)
        return surf
    if b.get('act') in INS:
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
        INS[b['act']](c, kt)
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
        if b.get('sfx_end'): add(out, load(b['sfx_end'][0]), b['t'] + b['d'] - 0.05, b['sfx_end'][1])
    # music bed: ducked under voice, cut dead at the freeze
    mus, msr = sf.read(f'{UA}/music/got_him_from_behind.wav', always_2d=True); mus = mus.mean(1)
    st = int(6.0 * SR); fz = [b for b in TL if b.get('act') == 'freeze'][0]['t']
    M0 = int([b for b in TL if b.get('music')][0]['t'] * SR); L = int(fz * SR); bed = np.zeros(L); bed[M0:] = mus[st:st + L - M0]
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
