"""PC-Heads ep: 'I Can Explain-' (Recycle Bin) - opening 12 s built as a reusable TikTok sound."""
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

def scr_shutdown(c):
    c.set_source_rgb(0, 0, 0); rrect(c, -148, -100, 296, 190, 10); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(26)
    e = c.text_extents("Shutting down..."); c.move_to(-e.width / 2, 40); c.set_source_rgb(0.85, 0.85, 0.85); c.show_text("Shutting down...")
    for j in range(6):
        a = j / 6 * 2 * math.pi + _T[0] * 6; c.set_source_rgba(1, 1, 1, 0.25 + 0.75 * j / 6); c.arc(22 * math.cos(a), -25 + 22 * math.sin(a), 5, 0, 7); c.fill()
    c.new_path()
def scr_restore(c):
    c.set_source_rgb(0.08, 0.2, 0.45); rrect(c, -148, -100, 296, 190, 10); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(24); c.set_source_rgb(1, 1, 1)
    for i, s_ in enumerate(["Restore previous", "session?"]):
        e = c.text_extents(s_); c.move_to(-e.width / 2, -40 + i * 32); c.show_text(s_)
    rrect(c, -90, 20, 80, 40, 6); c.set_source_rgb(0.2, 0.75, 0.3); c.fill(); rrect(c, 10, 20, 80, 40, 6); c.set_source_rgb(0.5, 0.5, 0.55); c.fill()
    c.set_font_size(22); c.set_source_rgb(1, 1, 1); c.move_to(-72, 48); c.show_text("YES"); c.move_to(32, 48); c.show_text("NO")
    c.new_path()
_T = [0.0]

def _folder(c, x, y, sc, lab=None):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.move_to(-30, -18); c.line_to(-8, -18); c.line_to(-2, -10); c.line_to(30, -10); c.line_to(30, 20); c.line_to(-30, 20); c.close_path()
    fs(c, (1, 0.8, 0.25), 4)
    if lab: c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(11); c.set_source_rgb(.3, .2, 0); c.move_to(-24, 12); c.show_text(lab)
    c.restore(); c.new_path()
def ov_files(c):  # running gag: office files peeking out of his screen corner
    _folder(c, 112, 62, 0.9, "OFFICE")
def ov_files2(c):
    _folder(c, 112, 62, 0.9, "OFFICE"); _folder(c, -115, 60, 0.8, "HR"); _folder(c, 105, -72, 0.75, "TAX")
F1 = dict(overlay=ov_files); F2 = dict(overlay=ov_files2)
def scr_bin(c):
    c.set_source_rgb(0.12, 0.28, 0.55); rrect(c, -148, -100, 296, 190, 10); c.fill()
    c.move_to(-40, -50); c.line_to(40, -50); c.line_to(30, 50); c.line_to(-30, 50); c.close_path(); fs(c, (0.85, 0.88, 0.92), 5)
    rrect(c, -48, -64, 96, 14, 4); fs(c, (0.85, 0.88, 0.92), 5)
    glow(c, [[(-18, -12), (-10, -12)], [(10, -12), (18, -12)]], RED, 4)
    c.new_path()
def scr_printed(c):
    face(c, 'cop', 'smug', 0, _T[0], False)

BEATS = [
 # ===== TIKTOK SOUND SEGMENT (no music, clean gaps) =====
 dict(sp='cop', a='c1', txt="WHERE. WERE. YOU.", key=['WHERE.', 'YOU.'], ex='angry', cam=OPEN, slam=0.05, extra_vil=F1,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.9), (0.02, U('yt_cartoon_metal_thunk_02'), 0.5)], icons=[(0.3, 'cop', 'anger')]),
 dict(sp='vil', a='v1', txt="...I can explain-", key=['explain-'], ex='sus', cam=VIL_CU, extra_vil=F1, icons=[(0.2, 'vil', 'sweat')]),
 dict(sp='cop', a='c2', txt="Nice try.", key=['Nice', 'try.'], ex='deadpan', cam=COP_CU, zoom=0.15),
 dict(sp='vil', a='v2', txt="I didn't even SAY anything!", key=['SAY'], ex='panic', cam=VIL_HI, extra_vil=F1, extra=dict(fan=6)),
 dict(sp='cop', a='c3', txt="Your face did.", key=['face'], ex='smirk', cam=COP_LOW, zoom=0.3),
 dict(sp='vil', a='v3', txt="...my face is a SCREEN.", key=['SCREEN.'], ex='smug', cam=VIL_LOWR, extra_vil=F1, zoom=0.6),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.9, cam=REACT_COP, sfx=[(0.2, S('MUSCStngr_BanjoHumorous_OS_02'), 0.5)]),
 # ===== ACT 2 =====
 dict(sp='cop', a='c4', txt="The office files... are GONE.", key=['GONE.'], ex='angry', cam=TWO, extra_vil=F1, music=True),
 dict(sp='vil', a='v4', txt="I was... defragmenting.", key=['defragmenting.'], ex='sus', cam=VIL_CU, extra_vil=F1, icons=[(0.3, 'vil', 'quest')]),
 dict(act='defrag', d=2.2, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3)] + [(0.2 + 0.18 * i, U('yt_cartoon_boing'), 0.15) for i in range(6)] + [(1.5, S('UIAlert_SciFiHighTechError_OS_01'), 0.5)], impact=1.5),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.55, cam=REACT_COP),
 dict(sp='cop', a='c5', txt="You moved them to your OWN drive.", key=['OWN'], ex='stern', cam=COP_LOW, extra_vil=F1),
 dict(sp='vil', a='v5', txt="Airplane mode! I'm not even HERE.", key=['Airplane', 'HERE.'], ex='panic', cam=VIL_HI, extra_vil=F1, extra=dict(fan=8), icons=[(0.2, 'vil', 'sweat')]),
 dict(act='airplane', d=2.0, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (0.35, S('UIClick_CasualMusicalConfirm_OS_01'), 0.5), (0.4, U('yt_slide_whistle_rise_and_fall_01'), 0.25), (1.2, U('yt_siren_whistle'), 0.35)]),
 dict(act='prn', d=0.8, cam=PRN_SH, sfx=[(0.1, S('UIAlert_SciFiHighTechError_OS_01'), 0.35), (0.4, S('UIAlert_SciFiHighTechError_OS_01'), 0.35)]),
 dict(sp='cop', a='c6', txt="The printer says you're lying.", key=['printer', 'lying.'], ex='smirk', cam=TWO_R, extra_vil=F1),
 dict(sp='vil', a='v6', txt="The printer is ALWAYS lying.", key=['ALWAYS'], ex='smug', cam=VIL_CU, extra_vil=F1),
 dict(act='jam', d=1.5, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (0.6, U('yt_cartoon_metal_thunk_03'), 0.5), (0.7, S('UIAlert_SciFiHighTechError_OS_01'), 0.5)], impact=0.6),
 dict(sp='vil', a='v7', txt="See? It can't even print.", key=["can't"], ex='smug', cam=VIL_LOWR, extra_vil=F2, zoom=0.5,
      sfx=[(0.0, U('yt_cartoon_boing'), 0.4)]),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.6, cam=REACT_COP, sfx=[(0.15, S('MUSCStngr_BanjoHumorous_OS_01'), 0.4)]),
 dict(sp='cop', a='c7', txt="Incognito won't save you.", key=['Incognito'], ex='stern', cam=COP_CU, extra_vil=F2),
 dict(sp='vil', a='v8', txt="Incognito means INVISIBLE!", key=['INVISIBLE!'], ex='smug', cam=VIL_CU, extra_vil=F2),
 dict(act='incog', d=2.1, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (1.2, S('UIAlert_SciFiHighTechError_OS_01'), 0.5)]),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.55, cam=REACT_COP),
 dict(sp='cop', a='c8', txt="Where. Are. The files.", key=['files.'], ex='angry', cam=COP_LOW, slam=0.05, extra_vil=F2,
      sfx=[(0.05, U('yt_slapping_three_faces'), 0.5)]),
 dict(sp='vil', a='v9', txt="...in the Recycle Bin. With me.", key=['Recycle', 'Bin.'], ex='sus', cam=VIL_CU, extra_vil=dict(screen=scr_bin),
      sfx=[(0.0, U('yt_xylophone_tiptoe_scale'), 0.3)]),
 dict(act='bin', d=2.0, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3)] + [(0.2 + 0.25 * i, U('yt_cartoon_boing'), 0.18) for i in range(4)]),
 dict(sp='cop', a='c9', txt="Printer. RESTORE.", key=['RESTORE.'], ex='angry', cam=TWO_R, extra_vil=dict(screen=scr_bin), sfx=[(0.3, U('yt_drum_roll_02'), 0.3)]),
 dict(act='prn', d=0.6, cam=PRN_SH, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.35)]),
 dict(act='evid', d=2.0, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (1.35, U('yt_slapping_three_faces'), 0.7), (1.4, S('DSGNImpt_ImpactCreepyReverb_OS_01'), 0.4)]),
 dict(sp='cop', a='c10', txt="Right-click. Restore. GUILTY.", key=['GUILTY.'], ex='smug', cam=TWO, zoom=1.0, who_zoom='cop', extra_vil=F2,
      sfx=[(1.1, S('MUSCStngr_ElectricGuitarNegative_OS_01'), 0.45)]),
 dict(sp='vil', a='v10', txt="AGH- I can explain-", key=['AGH-'], ex='glitch', cam=VIL_HI, glitch=True, impact=0.02, extra_vil=F2,
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.6), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5), (0.0, S('FGHTImpt_PunchHarder_OS_02'), 0.6)]),
 # ===== CALLBACK FLIP =====
 dict(sp='vil', a='v11', txt="Nice try. I emptied the bin.", key=['Nice', 'try.'], ex='smug', cam=VIL_LOWR, extra_vil=F2, zoom=0.2),
 dict(act='react', who='cop', ex='glitch', icon='shock', d=0.6, cam=REACT_COP, sfx=[(0.0, U('record_scratch_baby'), 0.6)]),
 dict(sp='cop', a='c11', txt="...I printed it ALREADY.", key=['ALREADY.'], ex='smirk', cam=TWO, extra_vil=F2, zoom=0.7, who_zoom='cop', paper=True),
 dict(act='freeze', d=2.0, title="YEP. PAPER BEATS DELETE.", sub="you can't empty a printer",
      sfx=[(0.0, U('record_scratch_stop'), 0.9), (0.4, S('MUSCStngr_BanjoHumorous_OS_01'), 0.6)]),
]

# ---------------- audio prep ----------------
def trim(a, sr=SR, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * sr)): min(len(a), idx[-1] + int(0.05 * sr))]

TEMPO = 1.2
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
def draw_defrag(c, k):
    _bg(c); window(c, 50, 400, 620, 560, "Disk Defragmenter")
    _txt(c, "Moving: Office Files", 90, 520, 34)
    for i in range(6):
        if k > 0.2 + 0.18 * i:
            p = ease(min(1, (k - 0.2 - 0.18 * i) / 0.3)); _folder(c, 130 + 460 * p, 600 + (i % 3) * 40, 1.0)
    _txt(c, "C:\\OFFICE", 80, 760, 28, (0.4, 0.4, 0.45)); _txt(c, "D:\\MY STUFF", 460, 760, 28, (0.85, 0.1, 0.1))
    p = min(1, k / 1.4); rrect(c, 90, 800, 540, 46, 10); c.set_source_rgb(0.85, 0.85, 0.88); c.fill()
    rrect(c, 90, 800, 540 * p, 46, 10); c.set_source_rgb(0.2, 0.75, 0.3); c.fill()
    if k > 1.5: stamp(c, "THAT'S STEALING", 360, 1060, k - 1.5, -0.1, 54)
def draw_airplane(c, k):
    _bg(c); rrect(c, 80, 420, 560, 200, 30); fs(c, (0.97, 0.97, 0.98), 8)
    _txt(c, "Airplane mode", 110, 535, 36)
    on = k > 0.35; kx = 520 if on else 490
    rrect(c, 460, 485, 140, 70, 35); c.set_source_rgb(0.2, 0.75, 0.3) if on else c.set_source_rgb(0.7, 0.7, 0.75); c.fill()
    c.arc(kx + 30 * (1 if on else 0), 520, 28, 0, 7); c.set_source_rgb(1, 1, 1); c.fill()
    if k < 0.4: mitten(c, 640 - 100 * ease(k / 0.35), 760 - 220 * ease(k / 0.35), -0.3, 2.0)
    if k > 0.9:
        pop = min(1, (k - 0.9) / 0.1); c.save(); c.translate(360, 800); c.scale(pop, pop); c.translate(-360, -800)
        rrect(c, 70, 680, 580, 250, 16); fs(c, (1, 0.96, 0.96), 8)
        text(c, "STILL VISIBLE TO:", 360, 770, 46, (0.15, 0.15, 0.18), 0); text(c, "POLICE", 360, 870, 80, (0.9, 0.1, 0.1), 0); c.restore()
def draw_jam(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    sh = 6 * math.sin(k * 60) if 0.6 < k < 0.9 else 0
    c.save(); c.translate(360 + sh, 1000); c.scale(2.6, 2.6); printer(c, 0, 0, k, 1); c.restore()
    c.save(); c.translate(360 + sh, 640); c.rotate(0.3 * math.sin(k * 8) if k > 0.6 else 0)
    c.move_to(-120, 0); c.curve_to(-60, -80, 40, 60, 120, -30); c.line_to(110, 30); c.curve_to(40, 100, -60, -30, -120, 50); c.close_path(); fs(c, (0.98, 0.98, 0.96), 6); c.restore()
    if k > 0.65 and int(k * 6) % 2 == 0: text(c, "PAPER JAM", 360, 420, 90, (1, 0.2, 0.2), 14)
def draw_incog(c, k):
    c.set_source_rgb(0.1, 0.1, 0.12); c.paint(); rrect(c, 50, 360, 620, 640, 18); fs(c, (0.2, 0.21, 0.25), 8)
    c.save(); c.translate(360, 520); c.arc(-40, 0, 26, 0, 7); c.arc(40, 0, 26, 0, 7); c.set_source_rgb(.85, .85, .9); c.set_line_width(8); c.stroke()
    c.move_to(-90, -40); c.line_to(90, -40); c.line_to(60, -90); c.line_to(-60, -90); c.close_path(); c.fill(); c.restore()
    text(c, "You've gone Incognito", 360, 660, 40, (1, 1, 1), 0)
    if k > 0.6: _txt(c, "Hidden from: history", 100, 760, 34, (0.7, 0.75, 0.8))
    if k > 1.2: _txt(c, "NOT hidden from:", 100, 850, 34, (1, 0.35, 0.35)); _txt(c, "the cop in front of you", 100, 905, 34, (1, 0.35, 0.35))
def draw_bin(c, k):
    _bg(c); window(c, 40, 330, 640, 720, "Recycle Bin")
    rows = [("Office_Files (2,341)", (0.1, 0.1, 0.12)), ("HR_Folder", (0.1, 0.1, 0.12)), ("Excuses.txt", (0.9, 0.45, 0.05)), ("Villain.exe  (hiding)", (0.85, 0.1, 0.1))]
    for i, (nm, col) in enumerate(rows):
        if k < 0.2 + 0.25 * i: continue
        y = 440 + i * 120; _folder(c, 100, y + 40, 1.2); _txt(c, nm, 150, y + 55, 34, col)
    if k > 1.3: stamp(c, "FOUND", 360, 980, k - 1.3, -0.12, 70, (0.2, 0.6, 0.2))
def draw_evid(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    c.save(); c.translate(360, 1000); c.scale(2.6, 2.6); printer(c, 0, 0, k, 1); c.restore()
    slide = ease(min(1, k / 1.0)); top = 1000 - 140 * 2.6 + 30 - 600 * slide
    c.rectangle(150, top, 420, 600 * slide + 10); c.set_source_rgb(0.98, 0.98, 0.96); c.fill()
    lines = [("RESTORED FROM BIN", 34, (0.1, 0.1, 0.1)), ("Office_Files . 2,341", 30, (0.15, 0.15, 0.15)),
             ("Moved by ...... RED", 30, (0.15, 0.15, 0.15)), ("Excuses ........ 4", 30, (0.15, 0.15, 0.15)),
             ("VERDICT: GUILTY", 36, (0.8, 0.1, 0.1))]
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
    LST = {'c1': 'panic', 'c2': 'sus', 'c3': 'shock', 'c4': 'sus', 'c5': 'panic', 'c6': 'sus', 'c7': 'smug', 'c8': 'panic', 'c9': 'panic', 'c10': 'panic', 'c11': 'panic', 'v1': 'stern', 'v2': 'deadpan', 'v3': 'deadpan', 'v4': 'deadpan', 'v5': 'deadpan', 'v6': 'deadpan', 'v7': 'deadpan', 'v8': 'deadpan', 'v9': 'stern', 'v10': 'smug', 'v11': 'shock'}
    if b.get('sp') and b['a'] in LST: ex_of['cop' if b['sp'] == 'vil' else 'vil'] = LST[b['a']]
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
    if b.get('act') in ('defrag', 'airplane', 'jam', 'incog', 'bin'):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
        {'defrag': draw_defrag, 'airplane': draw_airplane, 'jam': draw_jam, 'incog': draw_incog, 'bin': draw_bin}[b['act']](c, kt)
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
    mus, msr = sf.read(f'{UA}/music/tiptoes.wav', always_2d=True); mus = mus.mean(1)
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
