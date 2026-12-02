"""PC-Heads Podcast Debate: 'Pineapple on Pizza' (Blaze pro-pineapple, Bloxy against). ElevenLabs v3 voices."""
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
G_CU    = shot((2.92, 1.15, -1.55), (2.85, 1.12, -1.75), (2.37, 0.95, -3.4), (2.37, 0.95, -3.4), 50)
G_CU2   = shot((2.8, 1.12, -1.75), (2.9, 1.15, -1.55), (2.37, 0.95, -3.4), (2.37, 0.95, -3.4), 50)
B_CU    = shot((3.08, 1.15, -1.55), (3.15, 1.12, -1.75), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)
B_CU2   = shot((3.2, 1.12, -1.75), (3.1, 1.15, -1.55), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)
G_LOW   = shot((2.72, 0.5, -1.7), (2.67, 0.52, -1.9), (2.37, 1.15, -3.4), (2.37, 1.15, -3.4), 50)
G_HI    = shot((2.92, 2.0, -1.8), (2.82, 1.85, -1.95), (2.37, 0.75, -3.4), (2.37, 0.77, -3.4), 50)
B_OTS   = shot((1.6, 1.3, -1.7), (1.75, 1.25, -1.85), (3.55, 0.95, -3.4), (3.55, 0.95, -3.4), 50)
G_OTS   = shot((4.4, 1.3, -1.7), (4.25, 1.25, -1.85), (2.45, 0.95, -3.4), (2.45, 0.95, -3.4), 50)
G_REACT = shot((2.87, 1.12, -1.7), (2.86, 1.12, -1.72), (2.37, 0.95, -3.4), (2.37, 0.95, -3.4), 50)
B_REACT = shot((3.13, 1.12, -1.7), (3.14, 1.12, -1.72), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)
B_PUSH  = shot((3.2, 1.1, -1.95), (3.09, 1.14, -1.55), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)
B_END   = shot((3.09, 1.14, -1.55), (3.09, 1.14, -1.55), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)
DING = S('UIClick_CasualMusicalConfirm_OS_01')

BEATS = [
 dict(sp='gta', a='g1', txt="PINEAPPLE on pizza is a MASTERPIECE!", key=['PINEAPPLE', 'MASTERPIECE!'], ex='shout', cam=WIDE, slam=0.05, impact=0.08,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.85)], icons=[(0.4, 'gta', 'excl')]),
 dict(sp='rbx', a='b1', txt="It's fruit. On bread. With cheese.", key=['fruit.', 'bread.', 'cheese.'], ex='deadpan', cam=B_CU),
 dict(sp='gta', a='g2', txt="So is CHEESECAKE!", key=['CHEESECAKE!'], ex='confident', cam=G_LOW, zoom=0.2, icons=[(0.6, 'gta', 'excl')]),
 dict(act='react', who='rbx', ex='deadpan', icon='dots', d=0.6, cam=B_REACT, sfx=[(0.05, S('TOONBoing_BounceCartoony_OS_02'), 0.3)]),
 dict(sp='rbx', a='b2', txt="...that's not how cheesecake works.", key=['not', 'works.'], ex='deadpan', cam=B_OTS),
 dict(sp='gta', a='g3', txt="It's SWEET and SALTY! Perfect BALANCE!", key=['SWEET', 'SALTY!', 'BALANCE!'], ex='confident', cam=G_CU),
 dict(act='scale', d=1.45, sfx=[(0.0, S('SWSH_Swoosh_OS_02'), 0.3), (0.15, U('yt_slide_whistle_rise_and_fall_01'), 0.35),
      (0.72, U('yt_cartoon_metal_thunk_01'), 0.8), (0.95, S('MUSCStngr_BanjoHumorous_OS_01'), 0.5)], impact=0.72),
 dict(sp='rbx', a='b3', txt="So... ketchup on ice cream?", key=['ketchup', 'ice', 'cream?'], ex='smug', cam=B_CU2, zoom=0.7),
 dict(sp='gta', a='g4', txt="...don't tempt me.", key=['tempt'], ex='quiet', cam=G_REACT, icons=[(0.1, 'gta', 'sweat')]),
 dict(sp='gta', a='g5', txt="Italians are just JEALOUS!", key=['JEALOUS!'], ex='shout', cam=G_LOW, slam=0.9,
      sfx=[(0.95, U('yt_cartoon_metal_thunk_02'), 0.5)]),
 dict(sp='rbx', a='b4', txt="Blaze. ITALY is typing.", key=['ITALY', 'typing.'], ex='deadpan', ins='nonna', pre=0.35,
      sfx=[(0.0, S('SWSH_Swoosh_OS_03'), 0.3)] + [(0.15 + 0.22 * i, DING, 0.25 + 0.06 * i) for i in range(6)]),
 dict(act='react', who='gta', ex='panic', icon='sweat', d=0.5, cam=G_REACT, sfx=[(0.05, U('yt_face_stretch_02'), 0.35)]),
 dict(sp='gta', a='g6', txt="And it's HEALTHY! It's basically a SALAD!", key=['HEALTHY!', 'SALAD!'], ex='confident', cam=G_CU2),
 dict(sp='rbx', a='b5', txt="That's not a salad. That's a cry for help.", key=['salad.', 'cry', 'help.'], ex='deadpan', ins='label', pre=0.3,
      sfx=[(0.0, S('SWSH_Swoosh_OS_04'), 0.3), (0.95, U('yt_slapping_three_faces'), 0.55)]),
 dict(sp='rbx', a='b6', txt="Name ONE person who agrees.", key=['ONE', 'agrees.'], ex='smug', cam=G_OTS, zoom=0.3),
 dict(sp='gta', a='g7', txt="My MOM!", key=['MOM!'], ex='shout', cam=G_LOW, slam=0.15, sfx=[(0.15, U('yt_cartoon_metal_thunk_03'), 0.45)]),
 dict(act='mom', d=1.7, sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (0.1, DING, 0.45), (0.65, DING, 0.5), (1.15, S('UIAlert_CasualPopsError_OS_01'), 0.6)]),
 dict(sp='gta', a='g8', txt="AGH-", key=['AGH-'], ex='glitch', cam=G_HI, glitch=(0.0, 0.55), impact=0.02,
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.6), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5), (0.0, S('FGHTImpt_PunchHarder_OS_02'), 0.5)]),
 dict(sp='gta', a='g9', txt="Fine. One pepperoni... extra pineapple.", key=['pepperoni...', 'pineapple.'], ex='quiet', cam=G_CU, icons=[(0.3, 'gta', 'sweat')]),
 dict(act='react', who='rbx', ex='deadpan', icon='dots', d=1.0, cam=B_PUSH, sfx=[(0.3, S('MUSCStngr_BanjoHumorous_OS_02'), 0.6)]),
 dict(act='freeze', who='rbx', ex='deadpan', d=1.7, cam=B_END, freeze=("YEP. NO CURE.", "PINEAPPLE GANG 4 LIFE"),
      sfx=[(0.0, U('record_scratch_stop'), 0.8)]),
]

# ---------------- audio ----------------
TEMPO = 1.2
def trim(a, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    return a if not len(idx) else a[max(0, idx[0] - int(0.02 * SR)): min(len(a), idx[-1] + int(0.06 * SR))]
def vfile(name):
    src = f'vo/{name}.wav'; dst = f'vo/_f_{name}.wav'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', dst], check=True)
    return trim(load(dst))
def timeline():
    t = 0.0; out = []
    for b in BEATS:
        b = dict(b)
        if 'sp' in b:
            b['audio'] = vfile(b['a']); b['vo_off'] = b.get('pre', 0.0)
            b['d'] = b['vo_off'] + len(b['audio']) / SR + 0.05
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

# ---------------- inserts ----------------
def T(c, s, x, y, sz, col, a=1.0, center=True):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz)
    e = c.text_extents(s); c.move_to(x - (e.width / 2 + e.x_bearing if center else 0), y); c.set_source_rgba(*col, a); c.show_text(s)

def stamp(c, s, x, y, k, col=(0.9, 0.1, 0.1), size=64, rot=-0.14):
    if k < 0: return
    sc = 1.6 - 0.6 * ease(min(1, k / 0.1))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = c.text_extents(s); rrect(c, -e.width / 2 - 26, -size * 0.95, e.width + 52, size * 1.45, 12)
    c.set_source_rgba(1, 1, 1, 0.9); c.fill_preserve(); c.set_source_rgb(*col); c.set_line_width(10); c.stroke()
    c.move_to(-e.width / 2 - e.x_bearing, size * 0.2); c.show_text(s); c.restore()

def pineapple(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for a in (-0.5, -0.2, 0.15, 0.45):
        c.save(); c.rotate(a); c.move_to(-12, -50); c.curve_to(-14, -100, 14, -100, 12, -50); c.close_path(); fs(c, (0.25, 0.7, 0.3), 5); c.restore()
    c.save(); c.scale(1, 1.35); c.arc(0, 0, 40, 0, 7); c.restore(); fs(c, (1, 0.78, 0.15), 6)
    c.save(); c.scale(1, 1.35); c.arc(0, 0, 37, 0, 7); c.restore(); c.clip()
    c.set_source_rgba(0.6, 0.35, 0.05, 0.8); c.set_line_width(3)
    for i in range(-4, 5):
        c.move_to(-60, i * 16 - 40); c.line_to(60, i * 16 + 40); c.move_to(60, i * 16 - 40); c.line_to(-60, i * 16 + 40)
    c.stroke(); c.reset_clip(); c.restore()

def cheese(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-60, 30); c.line_to(60, 30); c.line_to(50, -40); c.close_path(); fs(c, (1, 0.85, 0.3), 6)
    c.set_source_rgb(0.85, 0.65, 0.15)
    for (hx, hy, r) in ((22, 8, 9), (42, -12, 6), (-20, 20, 6)): c.arc(hx, hy, r, 0, 7); c.fill()
    c.restore()

def draw_scale(c, k):   # 'perfect balance' scale tips over and crashes
    c.set_source_rgb(0.1, 0.09, 0.12); c.paint()
    T(c, "PERFECT BALANCE™", 360, 420, 52, (1, 0.86, 0.1))
    ang = 0.0 if k < 0.2 else (min(1, (k - 0.2) / 0.5) ** 2) * 0.42 + 0.04 * math.sin(k * 40) * (k < 0.7)
    c.set_source_rgb(0.75, 0.6, 0.3); c.rectangle(350, 560, 20, 360); c.fill()
    c.move_to(280, 930); c.line_to(440, 930); c.line_to(400, 900); c.line_to(320, 900); c.close_path(); fs(c, (0.75, 0.6, 0.3), 5)
    c.save(); c.translate(360, 560); c.rotate(ang)   # right (sweet) side drops
    rrect(c, -250, -10, 500, 20, 8); fs(c, (0.85, 0.7, 0.35), 5)
    for s in (-1, 1):
        if s == 1 and k > 0.72: continue
        c.save(); c.translate(s * 230, 0); c.rotate(-ang)
        c.set_source_rgb(*INK); c.set_line_width(4); c.move_to(0, 0); c.line_to(-70, 150); c.move_to(0, 0); c.line_to(70, 150); c.stroke()
        c.move_to(-90, 150); c.curve_to(-60, 190, 60, 190, 90, 150); c.close_path(); fs(c, (0.85, 0.7, 0.35), 5)
        if s == -1: cheese(c, 0, 118, 0.9); text(c, "SALTY", 0, 240, 36)
        else: pineapple(c, 0, 92, 0.7); text(c, "SWEET", 0, 240, 36)
        c.restore()
    c.restore()
    if k > 0.72:   # sweet pan fell off and crashed
        kk = min(1, (k - 0.72) / 0.12); pineapple(c, 590, 760 + 150 * kk, 0.7)
        if kk >= 1:
            for i in range(7):
                a = i * 0.9 + 0.3; r = 40 + (k - 0.84) * 300
                c.arc(590 + r * math.cos(a), 920 - abs(r * 0.5 * math.sin(a)), 9, 0, 7); fs(c, (1, 0.85, 0.2), 3)
    stamp(c, "BALANCE: BROKEN", 360, 440, k - 0.75, size=54)

FLAG = [(0.0, 0.57, 0.27), (0.97, 0.97, 0.97), (0.8, 0.15, 0.18)]
MSGS = ["MAMMA MIA", "NO.", "who is this boy", "I pray for you", "BLOCKED."]
def draw_nonna(c, k):   # Italy's grandma group chat
    c.set_source_rgb(0.92, 0.89, 0.84); c.paint()
    c.set_source_rgb(0.07, 0.37, 0.33); c.rectangle(0, 340, W, 150); c.fill()
    for i, col in enumerate(FLAG): c.set_source_rgb(*col); c.rectangle(40 + i * 30, 375, 30, 80); c.fill()
    T(c, "ITALY", 150, 420, 48, (1, 1, 1), center=False)
    num = max(1, int(min(1, k / 1.3) ** 2 * 1_000_000))
    T(c, f"{num:,} nonnas are typing" + "." * (1 + int(k * 6) % 3), 150, 466, 27, (0.75, 1, 0.85), center=False)
    y = 590
    for i, m in enumerate(MSGS):
        t0 = 0.2 + i * 0.28
        if k < t0: break
        p = max(0.05, ease(min(1, (k - t0) / 0.1)))
        c.save(); c.translate(60, y); c.scale(p, p)
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(36)
        e = c.text_extents(m); rrect(c, 0, -58, max(e.width, 200) + 50, 92, 22); c.set_source_rgb(1, 1, 1); c.fill()
        T(c, "Nonna #" + f"{(i * 271_183 + 7) % 999_999:,}", 25, -26, 20, (0.8, 0.3, 0.1), center=False)
        T(c, m, 25, 18, 36, (0.85, 0.1, 0.1) if m == "BLOCKED." else (0.1, 0.1, 0.12), center=False); c.restore()
        y += 106

def draw_label(c, k):   # nutrition facts: not a salad
    c.set_source_rgb(0.12, 0.13, 0.11); c.paint()
    rrect(c, 110, 430, 500, 560, 10); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(0, 0, 0); c.set_line_width(8); c.stroke()
    T(c, "Nutrition Facts", 135, 500, 52, (0, 0, 0), center=False)
    T(c, "Pineapple Pizza, 1 slice", 135, 545, 28, (0, 0, 0), center=False)
    c.set_source_rgb(0, 0, 0); c.rectangle(135, 565, 450, 14); c.fill()
    rows = [("Cheese", "300%"), ("Pineapple", "2 cubes"), ("Vitamins", "2%"), ("Lettuce", "0%"), ("REGRET", "100%")]
    for i, (n_, v) in enumerate(rows):
        t0 = 0.08 + i * 0.12
        if k < t0: break
        y = 635 + i * 70; red = n_ == "REGRET"; sz = 46 if red else 36
        col = (0.85, 0.05, 0.05) if red else (0, 0, 0)
        T(c, n_, 135, y, sz, col, center=False)
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz)
        e = c.text_extents(v); T(c, v, 585 - e.width - e.x_bearing, y, sz, col, center=False)
        c.set_source_rgb(0, 0, 0); c.rectangle(135, y + 18, 450, 3); c.fill()
    stamp(c, "NOT A SALAD", 370, 820, k - 0.95, size=64)

def draw_mom(c, k):   # Blaze texts Mom
    c.set_source_rgb(0.95, 0.95, 0.97); c.paint()
    c.set_source_rgb(0.88, 0.88, 0.92); c.rectangle(0, 340, W, 160); c.fill()
    c.arc(360, 400, 42, 0, 7); c.set_source_rgb(0.95, 0.55, 0.65); c.fill()
    T(c, "M", 360, 416, 44, (1, 1, 1)); T(c, "Mom", 360, 482, 30, (0.15, 0.15, 0.2))
    def bubble(txt, right, y, col, tcol, p):
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(32)
        e = c.text_extents(txt); w = e.width + 56
        x = W - 40 - w if right else 40
        c.save(); c.translate(x + (w if right else 0), y); c.scale(p, p); c.translate(-(w if right else 0), 0)
        rrect(c, 0, -46, w, 76, 34); c.set_source_rgb(*col); c.fill(); T(c, txt, 28, 4, 32, tcol, center=False); c.restore()
    bubble("mom u like pineapple pizza right?", True, 610, (0.15, 0.5, 1.0), (1, 1, 1), 1.0)
    if 0.2 < k < 0.6:
        for i in range(3):
            c.arc(80 + i * 34, 730 - 8 * abs(math.sin(k * 12 + i)), 10, 0, 7); c.set_source_rgb(0.6, 0.6, 0.65); c.fill()
    if k >= 0.6: bubble("who raised you like this??", False, 730, (0.86, 0.86, 0.9), (0.1, 0.1, 0.12), max(0.05, ease(min(1, (k - 0.6) / 0.1))))
    if k >= 1.15:
        p = ease(min(1, (k - 1.15) / 0.1)); T(c, "Mom left the chat.", 360, 880, 44 * (0.6 + 0.4 * p), (0.85, 0.1, 0.1))

INSERTS = dict(scale=draw_scale, nonna=draw_nonna, label=draw_label, mom=draw_mom)

# ---------------- scene ----------------
def png(p): return cairo.ImageSurface.create_from_png(p)
def head_screen(who, cm):
    pr = project((HIP[who][0], HEADY, HIP[who][2]), cm)
    if not pr: return None
    s = pr[3] * UPPER / 540; return pr[0], pr[1], 340 * s, 220 * s, pr[3]

GTA_LISTEN = {'b1': 'confident', 'b2': 'confident', 'b3': 'quiet', 'b4': 'panic', 'b5': 'panic', 'b6': 'confident'}
RBX_LISTEN = {'g2': 'shock', 'g4': 'shock', 'g6': 'shock'}
def draw_host(c, who, b, t, n, cm):
    hp = project(HIP[who], cm); kp = project(KNEE(who), cm); fp = project(FOOT(who), cm)
    if not (hp and kp and fp): return
    kt = t - b['t']
    ex = {'gta': 'confident', 'rbx': 'deadpan'}[who]
    if b.get('sp') == who: ex = b['ex']
    elif b.get('sp') == 'rbx' and who == 'gta': ex = GTA_LISTEN.get(b['a'], ex)
    elif b.get('sp') == 'gta' and who == 'rbx': ex = RBX_LISTEN.get(b['a'], 'deadpan')
    if b.get('act') in ('react', 'freeze') and b['who'] == who: ex = b['ex']
    if b.get('act') in ('react', 'freeze') and b['who'] == 'rbx' and who == 'gta': ex = 'quiet'
    legs(c, hp[:2], kp[:2], fp[:2], hp[3], DIR[who])
    s = hp[3] * UPPER / 540; sx, sy = 1, 1; extra = dict(blink=(int((t + (0.7 if who == 'rbx' else 0)) * 10) % 31 == 0))
    if b.get('slam') is not None and b.get('sp') == who:
        ks = kt - b['slam']
        extra['slam'] = -60 * max(0, 1 - abs(ks) / 0.15) if ks < 0.2 else 0
        sx, sy = squash(kt, b['slam'] + 0.05)
    m = AMP[who][n] if b.get('sp') == who else 0
    c.save(); c.translate(hp[0], hp[1]); c.scale(s * sx, s * sy); host(c, who, ex, m, t, DIR[who], extra); c.restore()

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
    kt = t - b['t']
    for (off, who, kind) in b.get('icons', []) + ([(0.05, b['who'], b['icon'])] if b.get('act') == 'react' else []):
        hs = head_screen(who, cm)
        if hs: react(c, kind, hs[0] + 0.55 * hs[2], hs[1] - 0.5 * hs[3], kt, off, size=max(hs[4] / 700, 0.6), dur=b['d'] if kind == 'dots' else 0.7)
    return surf

def vignette(c):
    g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 900); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.5)
    c.set_source(g); c.paint()

def caption(c, b, t):
    if 'sp' not in b: return
    words = b['txt'].split(); kt = t - b['t'] - b['vo_off']; dur = len(b['audio']) / SR
    if kt < 0: return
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
                age = kt - (i / (len(words) * 1.15)) * dur; pop = 1 + 0.12 * max(0, 1 - age / 0.12)
                col = (1, 0.86, 0.1) if w in b['key'] else (1, 1, 1)
                c.set_font_size(sz); wordw = c.text_extents(w).x_advance
                c.save(); c.translate(x + wordw / 2, y); c.scale(pop, pop); text(c, w, 0, 0, sz, col, 12); c.restore()
            x += ww
        y += 80

def frame(n):
    t = n / FPS; i, b = beat_at(t); kt = t - b['t']
    ins = b.get('ins') or (b['act'] if b.get('act') in INSERTS else None)
    if ins:
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); INSERTS[ins](cairo.Context(surf), kt)
    else:
        cm = cam_for(n); tt = b['t'] if b.get('act') == 'freeze' else t
        surf = draw_scene(n, b, tt, cm)
        if b.get('zoom') is not None:
            hs = head_screen(b.get('sp') or b.get('who'), cm)
            if hs: surf = apply_zoom(surf, snap_zoom(t, b['t'] + b.get('vo_off', 0) + b['zoom']), hs[0], hs[1])
        c = cairo.Context(surf)
        if b.get('glitch') and b['glitch'][0] <= kt < b['glitch'][1] and int(t * 14) % 2 == 0: c.set_source_rgba(0, 0, 0, 0.7); c.paint()
        vignette(c)
    if b.get('impact') is not None and abs(kt - b['impact']) < 1.5 / FPS: impact_frame(surf)
    c = cairo.Context(surf); caption(c, b, t)
    if b.get('freeze'): freeze_label(c, t, b['t'], b['freeze'][0], b['freeze'][1], dur=b['d'] + 1)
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
    mus, _ = sf.read(f'{UA}/music/curious_kitten.wav', always_2d=True); mus = mus.mean(1)
    L = int(TOTAL * SR); Lm = int(FREEZE_T * SR); bed = mus[int(9 * SR):int(9 * SR) + Lm]
    env = np.convolve(np.abs(vo[:Lm]) > 0.02, np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same')
    out[:len(bed)] += bed * 10 ** ((-24 - 8 * np.clip(env[:len(bed)] * 3, 0, 1)) / 20) * 5.5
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
