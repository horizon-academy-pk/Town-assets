"""PC-Heads Podcast Debate: Real Tree vs Fake Tree (Blaze real, Bloxy fake). ElevenLabs v3 voices
(Blaze = Quibble 8BzjalMgEzfm9kp80AYY, Bloxy = Adam IRHApOXLvnW57QJPQH2P)."""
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
G_CU    = shot((2.92, 1.15, -1.55), (2.85, 1.12, -1.75), (2.37, 0.95, -3.4), (2.37, 0.95, -3.4), 50)
G_CU2   = shot((2.8, 1.12, -1.75), (2.9, 1.15, -1.55), (2.37, 0.95, -3.4), (2.37, 0.95, -3.4), 50)
B_CU    = shot((3.08, 1.15, -1.55), (3.15, 1.12, -1.75), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)
B_CU2   = shot((3.2, 1.12, -1.75), (3.1, 1.15, -1.55), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)
G_LOW   = shot((2.72, 0.5, -1.7), (2.67, 0.52, -1.9), (2.37, 1.15, -3.4), (2.37, 1.15, -3.4), 50)
G_HI    = shot((2.92, 2.0, -1.8), (2.82, 1.85, -1.95), (2.37, 0.97, -3.4), (2.37, 0.99, -3.4), 50)
B_OTS   = shot((1.6, 1.3, -1.7), (1.75, 1.25, -1.85), (3.55, 0.95, -3.4), (3.55, 0.95, -3.4), 50)
G_OTS   = shot((4.4, 1.3, -1.7), (4.25, 1.25, -1.85), (2.45, 0.95, -3.4), (2.45, 0.95, -3.4), 50)
G_REACT = shot((2.87, 1.12, -1.7), (2.86, 1.12, -1.72), (2.37, 0.95, -3.4), (2.37, 0.95, -3.4), 50)
B_REACT = shot((3.13, 1.12, -1.7), (3.14, 1.12, -1.72), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)
B_PUSH  = shot((3.2, 1.1, -1.95), (3.09, 1.14, -1.55), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)
END2    = shot((3.0, 1.2, -0.55), (3.0, 1.2, -0.55), (3.0, 0.82, -3.4), (3.0, 0.82, -3.4), 60)
DING = S('UIClick_CasualMusicalConfirm_OS_01')
CRICK = U('synth_crickets'); TROMB = U('synth_sad_trombone')

BEATS = [
 dict(sp='gta', a='g1', txt="REAL trees are the ONLY Christmas!", key=['REAL', 'ONLY', 'Christmas!'], ex='shout', cam=WIDE, slam=0.05, impact=0.08,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.85), (0.02, U('yt_cartoon_metal_thunk_02'), 0.4)], icons=[(0.4, 'gta', 'excl')]),
 dict(sp='rbx', a='b1', txt="You're covered in needles.", key=['needles.'], ex='deadpan', cam=B_CU),
 dict(sp='gta', a='g2', txt="That's called... the SMELL of Christmas!", key=['SMELL', 'Christmas!'], ex='quiet', ex2=(1.25, 'shout'), cam=G_LOW, zoom=1.4, speed=(1.4, 1.8)),
 dict(sp='rbx', a='b2', txt="It's December seventh. Your tree is BALD.", key=['seventh.', 'BALD.'], ex='deadpan', cam=B_OTS),
 dict(act='bald', d=1.5, sfx=[(0.0, S('SWSH_Swoosh_OS_02'), 0.3), (0.5, U('yt_cartoon_boing'), 0.3), (0.75, TROMB, 0.45)]),
 dict(sp='gta', a='g3', txt="It's... a MINIMALIST tree!", key=['MINIMALIST', 'tree!'], ex='panic', cam=G_CU2, icons=[(0.2, 'gta', 'sweat')]),
 dict(act='react', who='rbx', ex='deadpan', icon='dots', d=0.5, cam=B_REACT, sfx=[(0.05, CRICK, 0.55)]),
 dict(sp='rbx', a='b3', txt="Mine's fake. Same tree. ELEVEN years.", key=['fake.', 'ELEVEN', 'years.'], ex='smug', cam=B_CU2),
 dict(sp='gta', a='g4', txt="FAKE trees have no SOUL!", key=['FAKE', 'SOUL!'], ex='shout', cam=G_LOW, slam=1.2, icons=[(0.3, 'gta', 'anger')],
      sfx=[(1.2, U('yt_cartoon_metal_thunk_03'), 0.45)]),
 dict(sp='rbx', a='b4', txt="Yours has SPIDERS.", key=['SPIDERS.'], ex='deadpan', cam=B_CU, zoom=0.7),
 dict(act='react', who='gta', ex='panic', icon='sweat', d=0.6, cam=G_REACT, gscreen='spiders', sfx=[(0.1, DING, 0.4), (0.15, U('yt_face_stretch_02'), 0.3)]),
 dict(sp='gta', a='g5', txt="They're... FESTIVE spiders!", key=['FESTIVE', 'spiders!'], ex='quiet', ex2=(1.0, 'shout'), cam=G_HI, zoom=1.0),
 dict(sp='rbx', a='b5', txt="Your robot vacuum texted.", key=['robot', 'vacuum'], ex='deadpan', ins='vacuum', pre=0.15, hold=0.35,
      sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (0.12, DING, 0.4), (0.5, DING, 0.45), (1.0, S('UIAlert_CasualPopsError_OS_01'), 0.6),
      (1.02, U('yt_slapping_three_faces'), 0.45)], impact=1.02),
 dict(sp='gta', a='g6', txt="Even my VACUUM left me! Anyway. Real is better.", key=['VACUUM', 'me!', 'better.'], ex='panic', ex2=(1.9, 'confident'), cam=G_CU,
      icons=[(0.2, 'gta', 'sweat')]),
 dict(sp='rbx', a='b6', txt="How much was it?", key=['How', 'much'], ex='deadpan', cam=B_CU),
 dict(sp='gta', a='g7', txt="Only NINETY!", key=['NINETY!'], ex='smug', cam=G_LOW, zoom=0.5),
 dict(sp='rbx', a='b7', txt="Every year.", key=['Every', 'year.'], ex='smug', cam=B_PUSH, zoom=0.05),
 dict(act='react', who='gta', ex='quiet', icon='dots', d=0.85, cam=G_REACT, gscreen='calc',
      sfx=[(0.0, U('yt_drum_roll_02'), 0.3), (0.55, DING, 0.5)]),
 dict(sp='gta', a='g8', txt="AGH-", key=['AGH-'], ex='glitch', cam=G_HI, glitch=(0.0, 0.7), impact=0.02,
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.6), (0.05, S('UIAlert_ScifiHightechError_OS_01'), 0.5), (0.0, S('FGHTImpt_PunchHarder_OS_02'), 0.5)]),
 dict(sp='gta', a='g9', txt="But mine SMELLS like Christmas!", key=['SMELLS', 'Christmas!'], ex='shout', cam=G_CU2, icons=[(0.2, 'gta', 'anger')]),
 dict(sp='rbx', a='b8', txt="Pine candle. Three ninety-nine.", key=['Pine', 'candle.', 'ninety-nine.'], ex='smug', ins='candle', pre=0.2,
      sfx=[(0.0, S('SWSH_Swoosh_OS_03'), 0.3), (1.2, DING, 0.45)]),
 dict(sp='gta', a='g10', txt="...three ninety-nine?!", key=['ninety-nine?!'], ex='panic', cam=G_HI, speed=(0.3, 0.8), icons=[(0.1, 'gta', 'shock')],
      sfx=[(0.1, U('yt_face_stretch_01'), 0.35)]),
 dict(act='react', who='gta', ex='quiet', icon='dots', d=0.65, cam=G_REACT, shed=True,
      sfx=[(0.05, U('yt_slide_whistle_rise_and_fall_01'), 0.35), (0.35, S('MUSCStngr_BanjoHumorous_OS_02'), 0.55)]),
 dict(act='freeze', who='gta', ex='quiet', d=1.5, cam=END2, shed=True, freeze=("WHO'S RIGHT?", "TEAM REAL or TEAM FAKE?"),
      sfx=[(0.0, U('record_scratch_stop'), 0.8)]),
]
GTA_LISTEN = {'b1': 'panic', 'b2': 'panic', 'b3': 'shout', 'b4': 'panic', 'b5': 'quiet', 'b6': 'confident', 'b7': 'quiet', 'b8': 'panic'}
RBX_LISTEN = {'g1': 'deadpan', 'g3': 'smug', 'g7': 'smug', 'g10': 'smug'}

# ---------------- audio ----------------
TEMPO = 1.3
def trim(a, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    return a if not len(idx) else a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.06 * SR))]
def squeeze(a, sr=SR, thr=0.012, keep=0.14, minrun=0.25):
    win = int(0.02 * sr); n = len(a) // win
    if n < 3: return a
    out = []; run = []
    def flush():
        r = np.concatenate(run); out.append(r if len(r) < minrun * sr else r[:int(keep * sr)])
    for i in range(n):
        seg = a[i * win:(i + 1) * win]
        if np.abs(seg).max() > thr:
            if run: flush(); run = []
            out.append(seg)
        else: run.append(seg)
    if run: flush()
    out.append(a[n * win:]); return np.concatenate(out)
def vfile(name):
    src = f'vo/{name}.wav'; dst = f'vo/_f_{name}.wav'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', dst], check=True)
    return squeeze(trim(load(dst)))
def timeline():
    t = 0.0; out = []
    for b in BEATS:
        b = dict(b)
        if 'sp' in b:
            b['audio'] = vfile(b['a']); b['vo_off'] = b.get('pre', 0.0)
            b['d'] = b['vo_off'] + len(b['audio']) / SR + b.get('hold', 0.05)
        b['t'] = t; t += b['d']; out.append(b)
    return out, t
TL, TOTAL = timeline(); NF = int(math.ceil(TOTAL * FPS))
FREEZE_T = next(b['t'] for b in TL if b.get('act') == 'freeze')
def beat_at(t):
    for i, b in enumerate(TL):
        if b['t'] <= t < b['t'] + b['d']: return i, b
    return len(TL) - 1, TL[-1]

def cam_for(n):
    t = n / FPS; i, b = beat_at(t)
    if b.get('act') == 'freeze': t = b['t']
    cs = b.get('cam') or WIDE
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
            n = int((b['t'] + b['vo_off']) * FPS) + k
            if n < NF + 2: AMP[b['sp']][n] = min(1, np.sqrt(np.mean(a[k * spf:(k + 1) * spf] ** 2)) * 8)

# ---------------- helpers ----------------
def T(c, s, x, y, sz, col, a=1.0, center=True):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz)
    e = c.text_extents(s); c.move_to(x - (e.width / 2 + e.x_bearing if center else 0), y); c.set_source_rgba(*col, a); c.show_text(s); c.new_path()

def stamp(c, s, x, y, k, col=(0.9, 0.1, 0.1), size=64, rot=-0.14):
    if k < 0: return
    sc = 1.6 - 0.6 * ease(min(1, k / 0.1))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = c.text_extents(s); rrect(c, -e.width / 2 - 26, -size * 0.95, e.width + 52, size * 1.45, 12)
    c.set_source_rgba(1, 1, 1, 0.92); c.fill_preserve(); c.set_source_rgb(*col); c.set_line_width(10); c.stroke()
    c.move_to(-e.width / 2 - e.x_bearing, size * 0.2); c.show_text(s); c.restore()

def mitten(c, x, y, rot=0.4, sc=1.6):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.move_to(-16, -14); c.curve_to(-22, 18, 18, 24, 22, 4); c.curve_to(26, -14, 8, -26, -16, -14); fs(c, (0.93, 0.93, 0.95), 5)
    c.restore()

# ---------------- inserts ----------------
def pine(c, x, y, sc, bald=0.0, star=True):
    """Cartoon pine tree, bottom of the trunk at (x,y). bald 0..1 removes the needles."""
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rrect(c, -60, -20, 120, 90, 10); fs(c, (0.75, 0.15, 0.15), 6)               # pot
    c.rectangle(-14, -120, 28, 110); fs(c, (0.45, 0.28, 0.14), 6)                 # trunk
    if bald < 1:
        a = 1 - bald
        for i, (w, y0) in enumerate(((210, -120), (170, -230), (125, -330), (80, -420))):
            c.move_to(-w, y0); c.line_to(w, y0); c.line_to(0, y0 - 170); c.close_path()
            c.set_source_rgba(0.12, 0.5, 0.25, a); c.fill_preserve(); c.set_source_rgba(*INK, a); c.set_line_width(6); c.stroke()
    else:   # bald branches
        c.set_source_rgb(0.42, 0.27, 0.14); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(0, -120); c.line_to(0, -560); c.stroke()
        for i, y0 in enumerate((-160, -250, -340, -430)):
            w = 150 - i * 30
            for s in (-1, 1): c.move_to(0, y0); c.line_to(s * w, y0 + 30); c.stroke()
        c.arc(-60, -300, 18, 0, 7); fs(c, (0.9, 0.2, 0.25), 4)                  # one lonely bauble
    if star:
        c.save(); c.translate(0, -580 if bald >= 1 else -600)
        for i in range(10):
            r = 40 if i % 2 == 0 else 17; ang = -math.pi / 2 + i * math.pi / 5
            (c.move_to if i == 0 else c.line_to)(r * math.cos(ang), r * math.sin(ang))
        c.close_path(); fs(c, (1, 0.82, 0.2), 4); c.restore()
    c.restore()

def draw_bald(c, k):   # photo of Blaze's living-room tree on day 7
    c.set_source_rgb(0.08, 0.06, 0.05); c.paint()
    c.save(); c.translate(360, 700); c.rotate(-0.03)
    c.rectangle(-300, -420, 600, 760); c.set_source_rgb(0.97, 0.96, 0.92); c.fill()
    c.rectangle(-270, -390, 540, 600); c.set_source_rgb(0.78, 0.68, 0.55); c.fill()
    c.rectangle(-270, 110, 540, 100); c.set_source_rgb(0.5, 0.36, 0.25); c.fill()
    rnd = random.Random(5)
    c.set_source_rgb(0.15, 0.45, 0.22); c.set_line_width(4)                        # needle carpet on the floor
    for i in range(260):
        x = rnd.uniform(-260, 260); y = rnd.uniform(110, 205); a = rnd.uniform(0, 3.14)
        c.move_to(x, y); c.line_to(x + 14 * math.cos(a), y + 5 * math.sin(a))
    c.stroke()
    pine(c, 0, 150, 0.62, bald=1.0)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    T(c, "BLAZE'S HOUSE - DAY 7", 0, 290, 38, (0.2, 0.15, 0.1))
    c.restore()
    if k > 0.5: stamp(c, "BALD", 470, 470, k - 0.5, size=80, rot=0.12)

def draw_vacuum(c, k):   # the robot vacuum quits by text
    c.set_source_rgb(0.95, 0.95, 0.97); c.paint()
    c.set_source_rgb(0.88, 0.88, 0.92); c.rectangle(0, 340, W, 170); c.fill()
    c.arc(360, 405, 46, 0, 7); fs(c, (0.25, 0.27, 0.32), 5)
    c.arc(360, 405, 20, 0, 7); c.set_source_rgb(0.3, 0.9, 0.5); c.fill()
    T(c, "Robo-Vac", 360, 490, 32, (0.15, 0.15, 0.2))
    def bubble(txt, y, p, col=(0.86, 0.86, 0.9), tcol=(0.1, 0.1, 0.12)):
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(40)
        e = c.text_extents(txt); w = e.width + 56
        c.save(); c.translate(40, y); c.scale(p, p)
        rrect(c, 0, -52, w, 84, 34); c.set_source_rgb(*col); c.fill(); T(c, txt, 28, 4, 40, tcol, center=False); c.restore()
    if k >= 0.12: bubble("4,000 needles.", 640, max(0.05, ease(min(1, (k - 0.12) / 0.1))))
    if k >= 0.5: bubble("Today.", 750, max(0.05, ease(min(1, (k - 0.5) / 0.1))))
    if k >= 1.0: bubble("I QUIT.", 880, max(0.05, ease(min(1, (k - 1.0) / 0.1))), (0.85, 0.15, 0.15), (1, 1, 1))
    if k > 1.2: T(c, "Robo-Vac has left the chat", 360, 1010, 30, (0.5, 0.5, 0.55))

def draw_candle(c, k):   # Bloxy's 3.99 pine candle
    c.set_source_rgb(0.1, 0.12, 0.1); c.paint()
    p = max(0.05, ease(min(1, k / 0.25)))
    c.save(); c.translate(360, 760); c.scale(p, p)
    rrect(c, -140, -200, 280, 300, 30); fs(c, (0.25, 0.55, 0.35), 8)            # jar
    rrect(c, -110, -110, 220, 120, 12); fs(c, (0.97, 0.95, 0.88), 5)
    T(c, "PINE", 0, -62, 46, (0.15, 0.4, 0.22)); T(c, "FOREST", 0, -14, 34, (0.15, 0.4, 0.22))
    c.set_source_rgb(*INK); c.set_line_width(6); c.move_to(0, -200); c.line_to(0, -235); c.stroke()
    fl = 1 + 0.12 * math.sin(k * 30)
    c.save(); c.translate(0, -255); c.scale(fl, fl)
    c.move_to(0, -45); c.curve_to(30, -10, 22, 18, 0, 18); c.curve_to(-22, 18, -30, -10, 0, -45); fs(c, (1, 0.7, 0.15), 4); c.restore()
    c.restore()
    for i in range(3):   # scent waves
        ph = (k * 0.8 + i / 3) % 1
        c.set_source_rgba(0.6, 0.9, 0.65, 1 - ph); c.set_line_width(6)
        x0 = 300 + i * 60; y0 = 430 - ph * 120
        c.move_to(x0, y0); c.curve_to(x0 + 20, y0 - 25, x0 - 20, y0 - 45, x0, y0 - 70); c.stroke()
    if k > 1.0: stamp(c, "3.99", 520, 1040, k - 1.0, col=(0.1, 0.55, 0.25), size=80, rot=-0.1)

INSERTS = dict(bald=draw_bald, vacuum=draw_vacuum, candle=draw_candle)

# ---------------- Blaze head-screen gags ----------------
CUR = {}
def spider(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.9, 0.9, 0.95); c.set_line_width(3)
    for sd in (-1, 1):
        for i in range(4):
            a = sd * (0.4 + i * 0.35) + 0.1 * math.sin(t * 20 + i)
            c.move_to(0, 0); c.line_to(sd * 18, -8 + i * 6); c.line_to(sd * 26, 4 + i * 6)
    c.stroke(); c.arc(0, 0, 9, 0, 7); c.fill(); c.restore()
def scr_spiders(c):
    c.set_source_rgb(0.06, 0.05, 0.08); c.paint()
    T(c, "NEW ROOMMATES:", 0, -50, 30, (1, 0.55, 0.12))
    T(c, "47", 0, 10, 56, (1, 1, 1))
    for i, (x, y) in enumerate(((-110, 50), (-60, 70), (70, 60), (115, 30), (0, 72), (-120, -15))):
        spider(c, x + 6 * math.sin(CUR['t'] * 5 + i), y, 0.8, CUR['t'] + i)
def scr_calc(c):
    c.set_source_rgb(0.05, 0.05, 0.08); c.paint()
    k = CUR['kt']
    T(c, "90 x 11 YEARS", 0, -40, 34, (1, 0.55, 0.12))
    if k < 0.55: T(c, "CALCULATING" + "." * (int(k * 8) % 4), 0, 20, 26, (0.8, 0.8, 0.85))
    else: T(c, "= 990", 0, 40, 66, (1, 0.25, 0.25))
SCR = dict(spiders=scr_spiders, calc=scr_calc)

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
    if b.get('sp') == who:
        ex = b['ex']
        if b.get('ex2') and kt - b.get('vo_off', 0) >= b['ex2'][0]: ex = b['ex2'][1]
    elif b.get('sp') == 'rbx' and who == 'gta': ex = GTA_LISTEN.get(b['a'], ex)
    elif b.get('sp') == 'gta' and who == 'rbx': ex = RBX_LISTEN.get(b['a'], 'deadpan')
    if b.get('act') in ('react', 'freeze') and b['who'] == who: ex = b['ex']
    if b.get('act') == 'freeze' and who == 'rbx': ex = 'smug'
    legs(c, hp[:2], kp[:2], fp[:2], hp[3], DIR[who])
    s = hp[3] * UPPER / 540; sx, sy = 1, 1; extra = dict(blink=(int((t + (0.7 if who == 'rbx' else 0)) * 10) % 31 == 0))
    if b.get('slam') is not None and b.get('sp') == who:
        ks = kt - b['slam']
        extra['slam'] = -60 * max(0, 1 - abs(ks) / 0.15) if ks < 0.2 else 0
        sx, sy = squash(kt, b['slam'] + 0.05)
    if who == 'gta':
        if b.get('gscreen'):
            CUR.update(kt=kt, t=t); extra['screen'] = SCR[b['gscreen']]
    m = AMP[who][n] if b.get('sp') == who else 0
    c.save(); c.translate(hp[0], hp[1]); c.scale(s * sx, s * sy); host(c, who, ex, m, t, DIR[who], extra); c.restore()

def zzz(c, cm, t):   # running gag: Zzz float off Blaze the whole time
    hs = head_screen('gta', cm)
    if not hs: return
    x0, y0, w, h, ppu = hs
    for i in range(3):
        ph = (t * 0.45 + i / 3) % 1.0
        x = x0 - 0.55 * w - 0.25 * w * ph + 0.06 * w * math.sin(t * 3 + i)
        y = y0 - 0.55 * h - 1.1 * h * ph
        sz = (0.24 + 0.2 * ph) * h; a = min(1, ph * 4) * (1 - ph)
        if y < 310 or x < -50: continue   # stay clear of the captions
        c.save(); c.translate(x, y); c.rotate(-0.25)
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz)
        c.move_to(0, 0); c.text_path("Z"); c.set_source_rgba(0, 0, 0, a); c.set_line_width(max(2, sz * 0.12)); c.stroke_preserve()
        c.set_source_rgba(0.6, 0.78, 1, a); c.fill(); c.restore()

def needles(c, cm, t, b):   # running gag: pine needles stuck all over Blaze, a few always falling off
    hs = head_screen('gta', cm)
    if not hs: return
    x0, y0, w, h, ppu = hs; s = w / 340
    shed = b.get('shed'); kt = t - b['t']
    fall = 0 if not shed else (1.0 if b.get('act') == 'freeze' else min(1, kt / 0.6))
    rnd = random.Random(11)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    pts = []
    for i in range(70):
        if i < 40:
            side = rnd.random()
            if side < 0.5: ux = rnd.choice((-1, 1)) * rnd.uniform(150, 175); uy = rnd.uniform(-115, 110)
            else: ux = rnd.uniform(-170, 170); uy = rnd.choice((-112, 104)) + rnd.uniform(-6, 6)
        else: ux = rnd.uniform(-62, 62); uy = rnd.uniform(160, 360)
        pts.append((ux, uy, rnd.uniform(0, 3.14), rnd.uniform(0.6, 1.4)))
    for (ux, uy, a, sp) in pts:
        if shed and fall >= 1: continue
        dy = fall * fall * 900 * sp; L = 22 * s
        px = x0 + ux * s; py = y0 + uy * s + dy
        for lw, col in ((max(2, 7 * s), INK), (max(1, 4 * s), (0.2, 0.62, 0.3))):
            c.set_source_rgb(*col); c.set_line_width(lw); c.move_to(px, py); c.line_to(px + L * math.cos(a + fall * 4), py + L * math.sin(a + fall * 4)); c.stroke()
    if not shed:
        for i in range(3):   # always shedding
            ph = (t * 0.6 + i / 3) % 1; ux = (-120 + i * 110); uy = 110 + ph * 500
            px = x0 + ux * s; py = y0 + uy * s
            c.set_source_rgba(0.2, 0.62, 0.3, 1 - ph); c.set_line_width(max(1, 4 * s))
            c.move_to(px, py); c.line_to(px + 20 * s * math.cos(t * 3 + i), py + 20 * s * math.sin(t * 3 + i)); c.stroke()

def draw_scene(n, b, t, cm):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    c.set_source_surface(png(f'fr/{n:04d}_bg.png'), 0, 0); c.paint()
    order = sorted(['gta', 'rbx'], key=lambda w: -(project(HIP[w], cm) or (0, 0, 99))[2])
    tp = project(TABLE, cm)
    for who in order:
        hp = project(HIP[who], cm)
        draw_host(c, who, b, t, n, cm)
        if who == order[0] and tp and hp and tp[2] < hp[2] - 0.15:
            c.set_source_surface(png(f'fr/{n:04d}_fg.png'), 0, 0); c.paint()
    needles(c, cm, t, b)
    kt = t - b['t']
    for (off, who, kind) in b.get('icons', []) + ([(0.05, b['who'], b['icon'])] if b.get('act') == 'react' else []):
        hs = head_screen(who, cm)
        if hs: react(c, kind, hs[0] + 0.55 * hs[2], hs[1] - 0.5 * hs[3], kt, off, size=max(hs[4] / 700, 0.6), dur=b['d'] if kind == 'dots' else 0.7)
    if b.get('speed') and b['speed'][0] <= kt - b.get('vo_off', 0) < b['speed'][1]:
        hs = head_screen(b.get('sp') or b.get('who'), cm)
        speed_lines(c, t, 1.0, n, *(hs[:2] if hs else (W / 2, H / 2)))
    return surf

def vignette(c):
    g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 900); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.5)
    c.set_source(g); c.paint()

def caption(c, b, t):
    # reference style: only 1-2 words on screen at a time, big, popping
    if 'sp' not in b: return
    words = b['txt'].split(); kt = t - b['t'] - b['vo_off']; dur = max(len(b['audio']) / SR, 0.01)
    if kt < 0: return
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
    ins = b.get('ins') or (b['act'] if b.get('act') in INSERTS else None)
    if ins:
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); INSERTS[ins](cairo.Context(surf), kt)
    else:
        cm = cam_for(n); tt = b['t'] if b.get('act') == 'freeze' else t
        nn = min(NF - 1, int(math.ceil(b['t'] * FPS))) if b.get('act') == 'freeze' else n
        surf = draw_scene(nn, b, tt, cm)
        if b.get('zoom') is not None:
            hs = head_screen(b.get('sp') or b.get('who'), cm)
            if hs: surf = apply_zoom(surf, snap_zoom(t, b['t'] + b.get('vo_off', 0) + b['zoom']), hs[0], hs[1])
        c = cairo.Context(surf)
        if b.get('glitch') and b['glitch'][0] <= kt < b['glitch'][1] and int(t * 14) % 2 == 0: c.set_source_rgba(0, 0, 0, 0.7); c.paint()
        vignette(c)
    if b.get('impact') is not None and abs(kt - b['impact']) < 1.5 / FPS: impact_frame(surf)
    c = cairo.Context(surf); caption(c, b, t)
    if b.get('freeze'): freeze_label(c, t, b['t'], b['freeze'][0], b['freeze'][1], dur=b['d'] + 1, y=900)
    if t > TOTAL - 0.25: c.set_source_rgba(0, 0, 0, min(1, (t - (TOTAL - 0.25)) / 0.25)); c.paint()
    if kt < 0.04 and n > 0 and b.get('act') != 'freeze': c.set_source_rgba(1, 1, 1, 0.5); c.paint()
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
            a = b['audio']; r = np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)) + 1e-9; add(vo, a * (10 ** (-16 / 20) / r), b['t'] + b['vo_off'], 1.0)
        for (off, p, g) in b.get('sfx', []):
            a = load(p); ln = min(len(a), int(1.6 * SR)); add(out, a[:ln] * np.linspace(1, 0, ln) ** 0.3, b['t'] + off, g)
        if k > 0 and b.get('act') != 'freeze': add(out, load(S('SWSH_Swoosh_OS_01')), b['t'], 0.16)
    mus, _ = sf.read(f'{UA}/music/jingle_bells_bed.wav', always_2d=True); mus = mus.mean(1)
    L = int(TOTAL * SR); Lm = int(FREEZE_T * SR); bed = mus[:Lm]
    gate = np.ones(len(bed))
    g8 = next(b for b in TL if b.get('a') == 'g8'); gate[int(g8['t'] * SR):int((g8['t'] + g8['d']) * SR)] = 0   # music cut dead on the AGH
    env = np.convolve(np.abs(vo[:Lm]) > 0.02, np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same')
    out[:len(bed)] += bed * gate * 10 ** ((-24 - 8 * np.clip(env[:len(bed)] * 3, 0, 1)) / 20) * 5.5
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
