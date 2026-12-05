"""PC-Heads ep: 'When You Open Your Presents Early' (Cop vs Villain)."""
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

def bow(c):
    # running gag: a gift bow stuck on top of his monitor + tape on the screen corners
    c.save(); c.translate(60, -132); c.rotate(0.25)
    for s_ in (-1, 1):
        c.save(); c.scale(s_, 1)
        c.move_to(0, 0); c.curve_to(30, -48, 78, -40, 70, -6); c.curve_to(66, 18, 30, 12, 0, 0); c.close_path(); fs(c, (0.88, 0.1, 0.15), 6)
        c.move_to(4, 4); c.curve_to(20, 30, 30, 50, 44, 62); c.line_to(30, 66); c.curve_to(18, 48, 8, 28, 0, 6); c.close_path(); fs(c, (0.88, 0.1, 0.15), 5)
        c.restore()
    c.arc(0, 0, 14, 0, 7); fs(c, (0.75, 0.05, 0.1), 5); c.restore()
    for (x, y, r) in ((-140, -96, -0.6), (140, 84, -0.6)):
        c.save(); c.translate(x, y); c.rotate(r); c.rectangle(-34, -10, 68, 20); c.set_source_rgba(0.95, 0.88, 0.65, 0.75); c.fill(); c.restore()
    c.new_path()

def scr_update(c):
    c.rectangle(-148, -100, 296, 190); c.set_source_rgb(0.05, 0.3, 0.65); c.fill()
    text(c, "Updating present...", 0, -40, 28, (1, 1, 1), 0)
    rrect(c, -120, -10, 240, 34, 8); c.set_source_rgb(1, 1, 1); c.set_line_width(4); c.stroke()
    rrect(c, -116, -6, 232 * 0.99, 26, 6); c.set_source_rgb(0.3, 1, 0.5); c.fill()
    text(c, "99%", 0, 62, 36, (1, 0.9, 0.2), 0)
    text(c, "Do not turn off Christmas", 0, 84, 18, (0.85, 0.9, 1), 0)
    bow(c)
def scr_404(c):
    c.rectangle(-148, -100, 296, 190); c.set_source_rgb(0.02, 0.02, 0.03); c.fill()
    text(c, "404", 0, 10, 96, RED, 0); text(c, "EXCUSE NOT FOUND", 0, 64, 26, (1, 1, 1), 0)
    bow(c)
V = dict(overlay=bow)
VU = dict(screen=scr_update); V404 = dict(screen=scr_404)
U_CRICK = 'synth_crickets'; U_TROMB = 'synth_sad_trombone'

BEATS = [
 dict(sp='cop', a='c1', txt="WHO. OPENED. THE PRESENTS?!", key=['WHO.', 'OPENED.', 'PRESENTS?!'], ex='angry', cam=OPEN, slam=0.05, extra_vil=V, lst='shock',
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.9), (0.02, U('yt_cartoon_metal_thunk_02'), 0.5)], icons=[(0.3, 'cop', 'anger')]),
 dict(sp='vil', a='v1', txt="Not me. I was ASLEEP.", key=['ASLEEP.'], ex='smug', cam=VIL_CU, extra_vil=V, lst='sus'),
 dict(sp='cop', a='c2', txt="There's a BOW on your head.", key=['BOW', 'head.'], ex='deadpan', cam=COP_LOW, extra_vil=V, zoom=0.5, lst='smug'),
 dict(sp='vil', a='v2', txt="That's... a HAT. It's FASHION!", key=['HAT.', 'FASHION!'], ex='sus', cam=VIL_LOWR, extra_vil=V, icons=[(0.1, 'vil', 'sweat')], lst='deadpan'),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.7, cam=REACT_COP, extra_vil=V, sfx=[(0.05, U(U_CRICK), 0.6)]),
 dict(sp='cop', a='c3', txt="The tag says... do not open.", key=['DO', 'NOT', 'open.'], ex='deadpan', cam=COP_CU, extra_vil=V, lst='sus'),
 dict(sp='vil', a='v3', txt="I didn't OPEN it! I just... PREVIEWED it!", key=['OPEN', 'PREVIEWED', 'it!'], ex='smug', cam=VIL_HI, extra_vil=V, icons=[(0.1, 'vil', 'excl')], lst='deadpan'),
 dict(act='preview', d=1.45, sfx=[(0.25, S('UIClick_CasualMusicalConfirm_OS_01'), 0.5), (0.9, U('yt_cartoon_boing'), 0.35)]),
 dict(sp='cop', a='c4', txt="Then why is it unwrapped?", key=['unwrapped?'], ex='deadpan', cam=TWO, extra_vil=V, lst='sus'),
 dict(sp='vil', a='v4', txt="Because it needed... an UPDATE!", key=['UPDATE!'], ex='panic', cam=VIL_CU, extra_vil=VU, zoom=0.55, speed=(0.5, 0.85), lst='deadpan',
      sfx=[(0.5, S('UIAlert_SciFiHighTechError_OS_01'), 0.3)]),
 dict(sp='cop', a='c5', txt="And Santa's cookies?", key=['cookies?'], ex='sus', cam=COP_LOW, extra_vil=V, lst='panic'),
 dict(sp='vil', a='v5', txt="Santa said I could have them!", key=['Santa', 'them!'], ex='smug', cam=VIL_LOWR, extra_vil=V, extra=dict(fan=3), lst='deadpan',
      icons=[(0.2, 'vil', 'quest')]),
 dict(act='text', d=1.6, sfx=[(0.1, S('UIClick_CasualMusicalConfirm_OS_01'), 0.4), (1.1, U('yt_face_stretch_01'), 0.4)]),
 dict(sp='cop', a='c6', txt="Santa texted you... from YOUR phone.", key=['YOUR', 'phone.'], ex='deadpan', cam=COP_CU, extra_vil=V, zoom=0.9, lst='panic'),
 dict(sp='vil', a='v6', txt="...he BORROWED it?", key=['BORROWED'], ex='panic', cam=VIL_HI, extra_vil=V404, extra=dict(fan=7), lst='deadpan', icons=[(0.1, 'vil', 'sweat')], sfx=[(0.0, S('UIAlert_SciFiHighTechError_OS_01'), 0.45)]),
 dict(act='evid', d=1.65, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (1.25, U('yt_slapping_three_faces'), 0.7), (1.3, S('DSGNImpt_ImpactCreepyReverb_OS_01'), 0.4)]),
 dict(sp='vil', a='v7', txt="AGH- wait-wait- I can expl-", key=['AGH-'], ex='glitch', cam=VIL_HI, extra_vil=V, glitch=True, extra=dict(fan=12), impact=0.05, lst='deadpan',
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.5), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5), (0.05, S('FGHTImpt_PunchHarder_OS_02'), 0.5)]),
 dict(sp='cop', a='c7', txt="Nice try.", key=['Nice', 'try.'], ex='smug', cam=COP_LOW, extra_vil=V, zoom=0.15, lst='panic', sfx=[(0.5, S('MUSCStngr_SnareCrash_OS_01'), 0.3)]),
 dict(act='gift', d=1.8, sfx=[(0.0, U('yt_drum_roll_02'), 0.35), (0.6, U('yt_cartoon_boing'), 0.5), (1.1, U('record_scratch_baby'), 0.5)]),
 dict(sp='cop', a='c8', txt="...You previewed MY gift too?", key=['MY', 'gift'], ex='sus', cam=COP_CU, extra_vil=V, icons=[(0.15, 'cop', 'anger')], lst='smug'),
 dict(sp='vil', a='v8', txt="It was SOCKS! HAHAHA-", key=['SOCKS!', 'HAHAHA-'], ex='smug', cam=VIL_LOWR, extra_vil=V, extra=dict(fan=8), zoom=0.4, lst='angry'),
 dict(act='freeze', d=1.7, title="OPEN EARLY or WAIT?", sub="comment: TEAM EARLY or TEAM WAIT",
      sfx=[(0.0, U('record_scratch_stop'), 0.9), (0.35, S('MUSCStngr_BanjoHumorous_OS_01'), 0.5)]),
]

# ---------------- episode inserts ----------------
def draw_preview(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    window(c, 40, 330, 640, 700, "present.gift - Preview")
    # opened box + console
    p = ease(min(1, k / 0.35))
    rrect(c, 150, 640, 420, 260, 10); fs(c, (0.85, 0.1, 0.15), 8)
    c.rectangle(310, 640, 100, 260); c.set_source_rgb(1, 0.82, 0.2); c.fill()
    c.save(); c.translate(360 + 330 * p, 640 + 60 * p); c.rotate(0.9 * p); rrect(c, -230, -40, 460, 50, 8); fs(c, (0.9, 0.12, 0.18), 7); c.restore()
    rrect(c, 230, 540 - 40 * p, 260, 150, 14); fs(c, (0.15, 0.15, 0.18), 7)
    text(c, "GAME", 360, 600 - 40 * p, 44, (1, 1, 1), 6); text(c, "CONSOLE", 360, 650 - 40 * p, 40, (0.4, 0.8, 1), 6)
    text(c, "Opened: 3:07 AM", 360, 960, 40, (0.1, 0.1, 0.12), 0)
    if k > 0.25: mitten(c, 600, 900 - 40 * min(1, (k - 0.25) / 0.2), -0.4, 1.8)
    stamp(c, "100% UNWRAPPED", 360, 450, k - 0.9, -0.06, 46)

def draw_text(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    rrect(c, 110, 260, 500, 860, 50); fs(c, (0.08, 0.08, 0.09), 12)
    rrect(c, 130, 300, 460, 790, 30); c.set_source_rgb(0.95, 0.95, 0.97); c.fill()
    c.save(); rrect(c, 130, 300, 460, 120, 30); c.clip(); c.set_source_rgb(0.85, 0.1, 0.15); c.paint(); c.restore()
    c.arc(200, 360, 32, 0, 7); c.set_source_rgb(1, 1, 1); c.fill()
    c.move_to(176, 352); c.line_to(200, 322); c.line_to(224, 352); c.close_path(); c.set_source_rgb(0.85, 0.1, 0.15); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(36); c.set_source_rgb(1, 1, 1)
    c.move_to(250, 372); c.show_text("SANTA (real)")
    if k > 0.15:
        rrect(c, 160, 470, 380, 210, 26); c.set_source_rgb(0.85, 0.87, 0.9); c.fill()
        c.set_font_size(32); c.set_source_rgb(0.1, 0.1, 0.12)
        for i, ln in enumerate(["Ho ho ho! RED can", "eat ALL the cookies.", "- Santa, North Pole"]):
            c.move_to(185, 525 + i * 52); c.show_text(ln)
    if k > 0.9:
        rrect(c, 150, 760, 420, 130, 16); c.set_source_rgb(1, 0.92, 0.3); c.fill()
        text(c, "Sent from:", 360, 810, 34, (0.1, 0.1, 0.12), 0); text(c, "RED'S PHONE", 360, 862, 46, (0.85, 0.1, 0.1), 0)
    stamp(c, "FAKE", 360, 1000, k - 1.15, -0.15, 80)

def draw_evid(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    c.save(); c.translate(360, 1060); c.scale(2.4, 2.4); printer(c, 0, 0, k, 1); c.restore()
    slide = ease(min(1, k / 0.9)); top = 1060 - 140 * 2.4 + 30 - 560 * slide
    c.save(); c.rectangle(130, top, 460, 560 * slide + 10); c.clip()
    c.rectangle(130, top, 460, 570); c.set_source_rgb(0.98, 0.98, 0.96); c.fill()
    c.rectangle(155, top + 25, 410, 380); c.set_source_rgb(0.30, 0.28, 0.27); c.fill()
    # fireplace
    c.rectangle(380, top + 210, 170, 190); c.set_source_rgb(0.55, 0.3, 0.25); c.fill()
    c.rectangle(405, top + 270, 120, 130); c.set_source_rgb(0.1, 0.08, 0.08); c.fill()
    for fx_, col in ((0, (1, 0.5, 0.1)), (12, (1, 0.85, 0.2))):
        c.move_to(425 + fx_, top + 400); c.curve_to(430 + fx_, top + 330, 465, top + 350, 465, top + 300); c.curve_to(480, top + 350, 505 - fx_, top + 340, 505 - fx_, top + 400)
        c.close_path(); c.set_source_rgb(*col); c.fill()
    # torn paper + empty plate
    rnd = random.Random(3)
    for i in range(14):
        c.save(); c.translate(170 + rnd.uniform(0, 220), top + 360 + rnd.uniform(0, 35)); c.rotate(rnd.uniform(0, 3))
        c.rectangle(-14, -8, 28, 16); c.set_source_rgb(*((0.85, 0.1, 0.15) if i % 2 else (0.2, 0.6, 0.3))); c.fill(); c.restore()
    c.save(); c.scale(1, 0.4); c.arc(480, (top + 205) / 0.4, 42, 0, 7); c.set_source_rgb(0.95, 0.95, 0.95); c.fill(); c.restore()
    c.save(); c.translate(270, top + 380); c.scale(0.45, 0.45)
    t_ = k * 3; character(c, 'vil', 0, 0, 'smug', 0.3 + 0.3 * math.sin(t_ * 4), t_, 1, dict(hide_hands=True, overlay=bow)); c.restore()
    for i in range(200):
        c.set_source_rgba(1, 1, 1, 0.12); c.rectangle(155 + rnd.uniform(0, 405), top + 25 + rnd.uniform(0, 375), 3, 3); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(24)
    c.set_source_rgb(1, 0.2, 0.2); c.arc(178, top + 52, 8, 0, 7); c.fill(); c.move_to(195, top + 61); c.show_text("REC  FIREPLACE CAM")
    c.set_source_rgb(1, 1, 1); c.move_to(420, top + 100); c.show_text("3:07 AM")
    c.set_font_size(30); c.set_source_rgb(0.1, 0.1, 0.1); c.move_to(160, top + 455); c.show_text("Presents opened: 14")
    c.set_source_rgb(0.8, 0.1, 0.1); c.move_to(160, top + 505); c.show_text("Cookies eaten: ALL")
    c.restore()
    stamp(c, "EVIDENCE", 360, 470, k - 1.25, -0.2, 70, (0.85, 0.1, 0.1))

def draw_gift(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    text(c, "COP'S GIFT", 360, 330, 66, (1, 0.86, 0.1), 12)
    lift = ease(min(1, max(0, k - 0.55) / 0.25))
    rrect(c, 170, 700, 380, 300, 12); fs(c, (0.18, 0.5, 0.95), 9)
    c.rectangle(330, 700, 60, 300); c.set_source_rgb(1, 1, 1); c.fill()
    c.save(); c.translate(360 - 420 * lift, 700 - 150 * lift); c.rotate(-0.9 * lift)
    rrect(c, -210, -60, 420, 70, 10); fs(c, (0.2, 0.55, 1), 9); c.rectangle(-30, -60, 60, 70); c.set_source_rgb(1, 1, 1); c.fill(); c.restore()
    # tag
    c.save(); c.translate(520, 760); c.rotate(0.2); rrect(c, -10, -10, 170, 90, 10); fs(c, (1, 0.97, 0.85), 5)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(24); c.set_source_rgb(0.1, 0.1, 0.1)
    c.move_to(6, 22); c.show_text("To: COP"); c.move_to(6, 58); c.show_text("From: RED"); c.restore()
    if k > 0.75:
        up = ease(min(1, (k - 0.75) / 0.3))
        c.save(); c.translate(360, 720 - 170 * up); c.rotate(-0.05)
        rrect(c, -190, -110, 380, 220, 10); fs(c, (1, 1, 0.94), 6)
        text(c, "PREVIEWED", 0, -40, 54, (0.15, 0.6, 0.25), 0)
        text(c, "It was socks.", 0, 22, 42, (0.1, 0.1, 0.12), 0); text(c, "- Red", 60, 80, 34, (0.85, 0.1, 0.1), 0)
        c.restore()
    stamp(c, "ALREADY OPENED", 360, 1110, k - 1.2, -0.08, 48)

INSERTS = dict(preview=draw_preview, text=draw_text, evid=draw_evid, gift=draw_gift)

# ---------------- audio prep ----------------
def trim(a, sr=SR, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(0.02 * sr)): min(len(a), idx[-1] + int(0.05 * sr))]

TEMPO = float(os.environ.get('TEMPO', 1.3))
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
    if b.get('sp'): ex_of[b['sp']] = b['ex']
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
