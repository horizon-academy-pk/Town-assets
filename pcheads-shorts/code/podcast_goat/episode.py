"""PC-Heads Podcast Debate: 'Messi vs Ronaldo' (Blaze = Team Ronaldo #7, Bloxy = Team Messi #10). ElevenLabs v3 voices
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
G_JUMP  = shot((2.95, 1.0, -1.25), (2.9, 1.05, -1.35), (2.37, 1.0, -3.4), (2.37, 1.1, -3.4), 56)
B_REV   = shot((3.2, 1.1, -2.0), (3.1, 1.13, -1.6), (3.63, 0.95, -3.4), (3.63, 0.95, -3.4), 50)

BEATS = [
 dict(sp='gta', a='g1', txt="RONALDO is the GOAT! Debate OVER!", key=['RONALDO', 'GOAT!', 'OVER!'], ex='shout', cam=WIDE, slam=0.05, impact=0.08,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.85), (0.02, U('yt_siren_whistle'), 0.25)], icons=[(0.4, 'gta', 'excl')]),
 dict(sp='rbx', a='b1', txt="Messi has eight Ballon d'Ors.", key=['eight', "d'Ors."], ex='deadpan', ins='ballon', pre=0.2,
      sfx=[(0.0, S('SWSH_Swoosh_OS_02'), 0.3)] + [(0.35 + 0.16 * i, DING, 0.2 + 0.04 * i) for i in range(8)]),
 dict(sp='gta', a='g2', txt="That's just French for... shiny ball.", key=['French', 'shiny', 'ball.'], ex='smug', cam=G_LOW, zoom=1.5, icons=[(1.0, 'gta', 'quest')]),
 dict(act='react', who='rbx', ex='deadpan', icon='dots', d=0.9, cam=B_REACT, sfx=[(0.05, U('synth_crickets'), 0.5)]),
 dict(sp='rbx', a='b2', txt="...Yes. That's the whole point.", key=['whole', 'point.'], ex='deadpan', cam=B_CU, sfx=[(1.6, S('MUSCStngr_SnareCrash_OS_01'), 0.3)]),
 dict(sp='gta', a='g3', txt="Ronaldo has ABS!", key=['ABS!'], ex='shout', cam=G_CU, slam=1.05, sfx=[(1.05, U('yt_cartoon_metal_thunk_01'), 0.45)], icons=[(1.0, 'gta', 'excl')]),
 dict(sp='rbx', a='b3', txt="Your abs are buffering.", key=['buffering.'], ex='smug', cam=G_OTS, gscreen='abs', sfx=[(0.1, S('UIClick_CasualPopsConfirm_OS_01'), 0.4)]),
 dict(sp='gta', a='g4', txt="And he does the... SIUUUUUU!", key=['SIUUUUUU!'], ex='quiet', ex2=(1.35, 'shout'), cam=G_JUMP, jump=(1.4, 0.95), speed=(1.4, 2.0),
      sfx=[(1.4, U('yt_slide_whistle_rise_and_fall_01'), 0.35), (2.35, U('yt_cartoon_metal_thunk_02'), 0.6), (2.35, U('yt_cartoon_ringing_hit_01'), 0.4)], impact=2.36),
 dict(act='react', who='gta', ex='panic', icon='skull', d=0.9, cam=G_REACT, gscreen='landing', sfx=[(0.05, S('UIAlert_CasualPopsError_OS_01'), 0.5)]),
 dict(sp='rbx', a='b4', txt="Nobody needs to SIUUU.", key=['Nobody', 'SIUUU.'], ex='deadpan', cam=B_CU2),
 dict(act='meanwhile', d=2.4, sfx=[(0.0, U('record_scratch_baby'), 0.45)] + [(0.55 + 0.22 * i, S('UIClick_CasualPopsConfirm_OS_01'), 0.35) for i in range(5)] + [(1.75, DING, 0.5)]),
 dict(sp='gta', a='g5', txt="Ronaldo fans run the INTERNET!", key=['INTERNET!'], ex='smug', ex2=(1.0, 'shout'), cam=G_LOW, slam=3.2, zoom=3.2,
      sfx=[(3.2, U('yt_cartoon_metal_thunk_03'), 0.4)], icons=[(3.3, 'gta', 'excl')]),
 dict(sp='rbx', a='b5', txt="Then why is YOUR wallpaper Messi?", key=['YOUR', 'wallpaper', 'Messi?'], ex='smug', cam=G_OTS, gscreen='wall10', gfrom=1.3,
      sfx=[(0.3, U('yt_drum_roll_02'), 0.3), (1.3, U('record_scratch_baby'), 0.5)], speed=(1.3, 1.8)),
 dict(sp='gta', a='g6', txt="AGH-", key=['AGH-'], ex='glitch', cam=G_HI, glitch=(0.0, 0.7), impact=0.02,
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.6), (0.05, S('UIAlert_ScifiHightechError_OS_01'), 0.5), (0.0, S('FGHTImpt_PunchHarder_OS_02'), 0.5)]),
 dict(sp='gta', a='g7', txt="It was a GIFT! Show me YOURS!", key=['GIFT!', 'YOURS!'], ex='panic', ex2=(1.6, 'shout'), cam=G_CU2, icons=[(1.8, 'gta', 'anger')]),
 dict(act='react', who='rbx', ex='deadpan', icon='excl', d=1.0, cam=B_REV, rscreen='wall7', zoom=0.05, speed=(0.0, 0.45),
      sfx=[(0.0, U('record_scratch_stop'), 0.6), (0.05, U('yt_face_stretch_01'), 0.35)], impact=0.03),
 dict(sp='rbx', a='b6', txt="...Motivation.", key=['Motivation.'], ex='deadpan', cam=B_REACT, rscreen='wall7'),
 dict(act='react', who='gta', ex='shock', icon='quest', d=0.6, cam=G_REACT, sfx=[(0.15, S('MUSCStngr_BanjoHumorous_OS_02'), 0.6)]),
 dict(act='freeze', who='gta', ex='quiet', d=2.0, cam=END2, gscreen='wall10', rscreen='wall7', freeze=("WHO'S WORSE?", "TEAM MESSI or TEAM RONALDO?"),
      sfx=[(0.0, U('record_scratch_stop'), 0.8)]),
]

# ---------------- audio ----------------
TEMPO = 1.12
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
def gold_ball(c, x, y, r):
    c.move_to(x - r * 0.55, y + r * 0.8); c.line_to(x + r * 0.55, y + r * 0.8); c.line_to(x + r * 0.42, y + r * 1.3); c.line_to(x - r * 0.42, y + r * 1.3); c.close_path()
    fs(c, (0.3, 0.22, 0.12), 4)
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 1, 0.97, 0.7); g.add_color_stop_rgb(0.5, 1, 0.78, 0.18); g.add_color_stop_rgb(1, 0.65, 0.42, 0.05)
    c.arc(x, y, r, 0, 7); c.set_source(g); c.fill()
    c.save(); c.arc(x, y, r, 0, 7); c.clip(); c.set_source_rgba(0.6, 0.38, 0.02, 0.75)
    def pent(px, py, pr):
        for i in range(5):
            a = -math.pi / 2 + i * 2 * math.pi / 5; (c.move_to if i == 0 else c.line_to)(px + pr * math.cos(a), py + pr * math.sin(a))
        c.close_path(); c.fill()
    pent(x, y, r * 0.3)
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5; pent(x + r * 0.85 * math.cos(a), y + r * 0.85 * math.sin(a), r * 0.28)
    c.restore()
    c.arc(x, y, r, 0, 7); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.arc(x - r * 0.4, y - r * 0.45, r * 0.15, 0, 7); c.set_source_rgba(1, 1, 1, 0.8); c.fill()

def draw_ballon(c, k):   # 8 golden balls pop onto a shelf
    c.set_source_rgb(0.08, 0.06, 0.12); c.paint()
    g = cairo.RadialGradient(360, 700, 50, 360, 700, 600); g.add_color_stop_rgba(0, 1, 0.8, 0.2, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.paint()
    T(c, "TROPHY CABINET", 360, 420, 46, (1, 0.86, 0.1))
    for row in range(2):
        c.rectangle(60, 748 + row * 240, 600, 22); fs(c, (0.45, 0.3, 0.17), 5)
    for i in range(8):
        t0 = 0.15 + 0.16 * i
        if k < t0: break
        p = max(0.05, ease(min(1, (k - t0) / 0.12))) * (1 + 0.25 * math.exp(-(k - t0) * 12))
        x = 135 + (i % 4) * 150; y = 680 + (i // 4) * 240
        c.save(); c.translate(x, y); c.scale(p, p); gold_ball(c, 0, 0, 52); c.restore()
    n = min(8, max(0, int((k - 0.15) / 0.16) + 1))
    if n: T(c, f"x{n}", 360, 1170, 90 if n < 8 else 110, (1, 1, 1) if n < 8 else (1, 0.86, 0.1))

COMMENTS = [("@goatwatcher", "Messi > Ronaldo", 0), ("@siu_daily", "Ronaldo > Messi", 0), ("@kev1987", "my dad says Pele", 0),
            ("@grandma_jo", "who is Messi?", 1)]
def draw_meanwhile(c, k):   # cutaway: the comment section war
    if k < 0.5:
        c.set_source_rgb(0.05, 0.05, 0.06); c.paint()
        p = max(0.05, ease(min(1, k / 0.12)))
        c.save(); c.translate(360, 640); c.scale(p, p); c.rotate(-0.04)
        T(c, "MEANWHILE,", 0, -20, 84, (1, 0.86, 0.1)); T(c, "IN THE COMMENTS...", 0, 60, 52, (1, 1, 1)); c.restore(); return
    kk = k - 0.5
    c.set_source_rgb(0.06, 0.06, 0.08); c.paint()
    T(c, "Comments", 50, 380, 52, (1, 1, 1), center=False)
    y = 440
    for i, (u, txt, odd) in enumerate(COMMENTS):
        t0 = 0.05 + i * 0.22
        if kk < t0: break
        p = max(0.05, ease(min(1, (kk - t0) / 0.1)))
        c.save(); c.translate(40, y); c.scale(1, p)
        c.arc(40, 46, 34, 0, 7); c.set_source_rgb(*[(0.9, 0.3, 0.3), (0.3, 0.6, 0.95), (0.3, 0.8, 0.45), (0.85, 0.6, 0.9)][i]); c.fill()
        T(c, u, 95, 30, 26, (0.6, 0.6, 0.65), center=False)
        T(c, txt, 95, 80, 44 if not odd else 46, (1, 0.86, 0.1) if odd else (1, 1, 1), center=False)
        c.restore(); y += 135
    if kk > 1.25:
        p = max(0.05, ease(min(1, (kk - 1.25) / 0.1)))
        c.save(); c.translate(360, 1080); c.scale(p, p); c.rotate(-0.05)
        rrect(c, -290, -60, 580, 100, 20); c.set_source_rgb(0.85, 0.12, 0.12); c.fill()
        T(c, "1,000,000 replies", 0, 10, 50, (1, 1, 1)); c.restore()

INSERTS = dict(ballon=draw_ballon, meanwhile=draw_meanwhile)

# ---------------- head-screen gags ----------------
CUR = {}
def stick(c, x, y, s, pose, num):   # generic silhouette, number only (no likeness)
    c.save(); c.translate(x, y); c.scale(s, s); c.set_source_rgb(1, 1, 1); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(0, -62, 15, 0, 7); c.fill()
    c.move_to(0, -45); c.line_to(0, 5)
    if pose == 'siu':   # mid-air, arms flung down and out
        c.move_to(0, -38); c.line_to(-38, -2); c.move_to(0, -38); c.line_to(38, -2)
        c.move_to(0, 5); c.line_to(-14, 38); c.move_to(0, 5); c.line_to(14, 38)
    else:               # dribbling
        c.move_to(0, -38); c.line_to(-30, -20); c.move_to(0, -38); c.line_to(28, -50)
        c.move_to(0, 5); c.line_to(-18, 42); c.move_to(0, 5); c.line_to(24, 30); c.line_to(30, 44)
    c.stroke()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(26)
    e = c.text_extents(num); c.move_to(-e.width / 2 - e.x_bearing, -12); c.set_source_rgb(0.1, 0.1, 0.1); c.show_text(num)
    if pose != 'siu': c.arc(42, 44, 9, 0, 7); c.set_source_rgb(1, 1, 1); c.fill()
    c.restore(); c.new_path()
def scr_abs(c):
    c.set_source_rgb(0.08, 0.05, 0.04); c.paint()
    for i in range(6):
        x = -45 + (i % 2) * 52; y = -62 + (i // 2) * 36
        if i < 1 or int(CUR['t'] * 4) % 6 == i: rrect(c, x, y, 46, 30, 10); c.set_source_rgb(1, 0.6, 0.3); c.fill()
        else: rrect(c, x, y, 46, 30, 10); c.set_source_rgba(1, 0.6, 0.3, 0.35); c.set_line_width(3); c.stroke()
    T(c, "ABS.exe", 0, 70, 30, (1, 1, 1))
    c.save(); c.translate(95, -20); c.rotate(CUR['t'] * 8)
    for i in range(8): c.arc(26 * math.cos(i * 0.785), 26 * math.sin(i * 0.785), 5, 0, 7); c.set_source_rgba(1, 1, 1, (i + 1) / 8); c.fill()
    c.restore(); T(c, "2%", 95, 30, 26, (1, 0.86, 0.1))
def scr_landing(c):
    c.set_source_rgb(0.0, 0.3, 0.75); c.paint()
    T(c, ":(", -100, -30, 70, (1, 1, 1))
    T(c, "ERROR:", 25, -40, 30, (1, 1, 1)); T(c, "LANDING", 25, 5, 38, (1, 0.86, 0.1)); T(c, "NOT FOUND", 25, 48, 34, (1, 0.86, 0.1))
def wall(c, num, pose, label, col):
    g = cairo.LinearGradient(0, -95, 0, 90); g.add_color_stop_rgb(0, *col); g.add_color_stop_rgb(1, 0.05, 0.05, 0.1)
    c.set_source(g); c.paint()
    for i in range(5): c.arc(-120 + i * 60, -80, 3, 0, 7); c.set_source_rgba(1, 1, 1, 0.6); c.fill()
    stick(c, -60, 30, 1.15, pose, num)
    T(c, label, 55, -10, 34 if len(label) < 6 else 28, (1, 0.86, 0.1)); T(c, "#" + num, 55, 40, 46, (1, 1, 1))
    if int(CUR['t'] * 3) % 2: c.arc(118, -70, 12, 0, 7); c.set_source_rgb(1, 0.3, 0.5); c.fill()   # heart blink
def scr_wall10(c): wall(c, "10", 'drib', "GOAT", (0.35, 0.65, 0.95))
def scr_wall7(c): wall(c, "7", 'siu', "SIUUU", (0.85, 0.15, 0.2))
SCR = dict(abs=scr_abs, landing=scr_landing, wall10=scr_wall10, wall7=scr_wall7)

# ---------------- scene ----------------
def png(p): return cairo.ImageSurface.create_from_png(p)
def head_screen(who, cm):
    pr = project((HIP[who][0], HEADY, HIP[who][2]), cm)
    if not pr: return None
    s = pr[3] * UPPER / 540; return pr[0], pr[1], 340 * s, 220 * s, pr[3]

GTA_LISTEN = {'b1': 'confident', 'b2': 'quiet', 'b3': 'panic', 'b4': 'smug', 'b5': 'panic', 'b6': 'shout'}
RBX_LISTEN = {'g2': 'shock', 'g4': 'shock', 'g6': 'smug', 'g7': 'smug'}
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
    jy = 0
    if b.get('jump') and b.get('sp') == who:
        jt = (kt - b.get('vo_off', 0) - b['jump'][0]) / b['jump'][1]
        if 0 <= jt <= 1: jy = 4 * jt * (1 - jt) * 0.42 * hp[3]
    if jy:
        hp = (hp[0], hp[1] - jy) + hp[2:]; kp = (kp[0], kp[1] - jy) + kp[2:]; fp = (fp[0], fp[1] - jy) + fp[2:]
    legs(c, hp[:2], kp[:2], fp[:2], hp[3], DIR[who])
    s = hp[3] * UPPER / 540; sx, sy = 1, 1; extra = dict(blink=(int((t + (0.7 if who == 'rbx' else 0)) * 10) % 31 == 0))
    if b.get('slam') is not None and b.get('sp') == who:
        ks = kt - b['slam']
        extra['slam'] = -60 * max(0, 1 - abs(ks) / 0.15) if ks < 0.2 else 0
        sx, sy = squash(kt, b['slam'] + 0.05)
    extra['num'] = '7' if who == 'gta' else '10'
    CUR.update(kt=kt, t=t)
    if who == 'gta' and b.get('gscreen') and kt - b.get('vo_off', 0) >= b.get('gfrom', -9): extra['screen'] = SCR[b['gscreen']]
    if who == 'rbx' and b.get('rscreen'): extra['screen'] = SCR[b['rscreen']]
    if b.get('jump') and b.get('sp') == who: sx, sy = squash(kt - b.get('vo_off', 0), b['jump'][0] + b['jump'][1], 0.22)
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
    mus, _ = sf.read(f'{UA}/music/nutty_comedy.wav', always_2d=True); mus = mus.mean(1)
    L = int(TOTAL * SR); Lm = int(FREEZE_T * SR); bed = mus[int(9 * SR):int(9 * SR) + Lm]
    mw = next(b for b in TL if b.get('act') == 'meanwhile'); gate = np.ones(len(bed))   # music cut dead on the MEANWHILE scratch
    gate[int(mw['t'] * SR):int((mw['t'] + mw['d']) * SR)] = 0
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
