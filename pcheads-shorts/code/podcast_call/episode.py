"""PC-Heads Podcast Debate: 'Call vs Text' (Blaze = Team CALL, Bloxy = Team TEXT). ElevenLabs v3 voices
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
G_JUMP  = shot((2.95, 1.0, -1.25), (2.9, 1.05, -1.35), (2.37, 1.0, -3.4), (2.37, 1.1, -3.4), 56)
END2    = shot((3.0, 1.2, -0.55), (3.0, 1.2, -0.55), (3.0, 0.82, -3.4), (3.0, 0.82, -3.4), 60)
DING = S('UIClick_CasualMusicalConfirm_OS_01')
BUZZ = U('synth_phone_buzz'); RING = U('synth_phone_ring')
NOTE = S('UIAlert_Notification_OS_02')

BEATS = [
 dict(sp='gta', a='g1', txt="Texting is for COWARDS! Real ones CALL!", key=['COWARDS!', 'CALL!'], ex='shout', cam=WIDE, slam=0.05, impact=0.08,
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.85), (0.1, BUZZ, 0.3)], icons=[(0.4, 'gta', 'excl')]),
 dict(sp='rbx', a='b1', txt="You're calling me. Right now.", key=['calling', 'me.'], ex='deadpan', ins='missed', pre=0.2,
      sfx=[(0.0, S('SWSH_Swoosh_OS_02'), 0.3), (0.25, BUZZ, 0.6), (1.1, BUZZ, 0.6)]),
 dict(sp='gta', a='g2', txt="'Cause you never PICK UP!", key=['PICK', 'UP!'], ex='smug', cam=G_LOW, zoom=0.8, icons=[(0.9, 'gta', 'excl')]),
 dict(sp='rbx', a='b2', txt="I'm sitting right here.", key=['right', 'here.'], ex='deadpan', cam=B_CU, sfx=[(0.2, BUZZ, 0.35)]),
 dict(act='react', who='gta', ex='quiet', icon='dots', d=0.9, cam=G_REACT, gscreen='calling', sfx=[(0.05, U('synth_crickets'), 0.5), (0.1, RING, 0.25)]),
 dict(sp='gta', a='g3', txt="Calls are FASTER! Two seconds!", key=['FASTER!', 'seconds!'], ex='shout', cam=G_CU, slam=0.1, sfx=[(0.1, U('yt_cartoon_metal_thunk_01'), 0.45)], icons=[(0.2, 'gta', 'anger')]),
 dict(sp='rbx', a='b3', txt="Your last call was three hours.", key=['three', 'hours.'], ex='deadpan', cam=B_OTS),
 dict(act='calllog', d=1.8, sfx=[(0.0, S('SWSH_Swoosh_OS_03'), 0.3), (0.15, DING, 0.35), (0.75, S('UIClick_CasualPopsConfirm_OS_01'), 0.5), (1.1, U('record_scratch_baby'), 0.45)], impact=1.11),
 dict(sp='gta', a='g4', txt="...It was a GOOD sandwich.", key=['GOOD', 'sandwich.'], ex='smug', cam=G_CU2, icons=[(0.5, 'gta', 'quest')], sfx=[(0.0, U('yt_cartoon_boing'), 0.25)]),
 dict(sp='gta', a='g5', txt="Texts have no... EMOTION!", key=['EMOTION!'], ex='quiet', ex2=(1.1, 'shout'), cam=G_JUMP, speed=(1.1, 1.7), zoom=1.1,
      sfx=[(1.1, U('yt_cartoon_metal_thunk_02'), 0.5)], impact=None),
 dict(sp='rbx', a='b4', txt='You sent "k"... as a voice note.', key=['"k"...', 'voice', 'note.'], ex='smug', ins='voicenote', pre=0.25,
      sfx=[(0.0, S('SWSH_Swoosh_OS_01'), 0.3), (0.15, NOTE, 0.45)]),
 dict(sp='gta', a='g6', txt="Voice notes are calls you can't INTERRUPT!", key=['INTERRUPT!'], ex='smug', ex2=(2.95, 'shout'), cam=G_LOW, slam=3.0, zoom=3.0, icons=[(3.05, 'gta', 'excl')], sfx=[(0.0, U('yt_cartoon_boing'), 0.2), (3.0, U('yt_cartoon_metal_thunk_03'), 0.45)]),
 dict(sp='rbx', a='b5', txt="So... a hostage situation.", key=['hostage', 'situation.'], ex='deadpan', cam=B_CU2, sfx=[], tail_sfx=(S('MUSCStngr_SnareCrash_OS_01'), 0.35)),
 dict(act='react', who='gta', ex='panic', icon='sweat', d=0.6, cam=G_REACT, sfx=[(0.05, U('yt_face_stretch_02'), 0.3)]),
 dict(sp='rbx', a='b6', txt="Okay. Call the pizza place.", key=['pizza', 'place.'], ex='smug', cam=B_PUSH, zoom=0.6, sfx=[(0.0, U('yt_drum_roll_02'), 0.25)]),
 dict(act='react', who='gta', ex='panic', icon='excl', d=1.0, cam=G_HI, gscreen='dialing', sfx=[(0.0, U('record_scratch_baby'), 0.45), (0.15, RING, 0.5)], speed=(0.0, 0.4)),
 dict(sp='gta', a='g7', txt="W-wait... what do I SAY?!", key=['SAY?!'], ex='panic', cam=G_CU, icons=[(0.2, 'gta', 'sweat')], sfx=[(0.0, RING, 0.3)]),
 dict(act='meanwhile', d=1.8, sfx=[(0.0, U('record_scratch_baby'), 0.4), (0.5, RING, 0.55), (1.15, NOTE, 0.35)]),
 dict(sp='gta', a='g8', txt="AGH-", key=['AGH-'], ex='glitch', cam=G_HI, glitch=(0.0, 0.7), impact=0.02,
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.6), (0.05, S('UIAlert_ScifiHightechError_OS_01'), 0.5), (0.0, S('FGHTImpt_PunchHarder_OS_02'), 0.5)]),
 dict(sp='gta', a='g9', txt="...Can I just order on the app?", key=['app?'], ex='quiet', cam=G_CU2),
 dict(sp='rbx', a='b7', txt="Heh. Coward.", key=['Coward.'], ex='smug', cam=B_PUSH, zoom=0.25, speed=(0.25, 0.7), sfx=[(0.25, U('yt_face_stretch_01'), 0.3)]),
 dict(act='react', who='gta', ex='quiet', icon='dots', d=0.7, cam=G_REACT, gscreen='app', sfx=[(0.1, DING, 0.4), (0.25, S('MUSCStngr_BanjoHumorous_OS_02'), 0.6)]),
 dict(act='freeze', who='gta', ex='quiet', d=1.9, cam=END2, gscreen='app', freeze=("WHO'S RIGHT?", "TEAM CALL or TEAM TEXT?"),
      sfx=[(0.0, U('record_scratch_stop'), 0.8)]),
]

# ---------------- audio ----------------
TEMPO = 1.25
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
def phone_frame(c, bg):
    c.set_source_rgb(0.08, 0.08, 0.1); c.paint()
    rrect(c, 70, 300, 580, 900, 60); fs(c, (0.13, 0.13, 0.16), 14)
    rrect(c, 95, 330, 530, 840, 40); c.set_source_rgb(*bg); c.fill()

def draw_missed(c, k):   # Bloxy's phone: Blaze calls him from 1 m away
    sh = 10 * math.sin(k * 80) * (1 if (0.25 < k < 0.7 or 1.1 < k < 1.55) else 0)
    c.save(); c.translate(sh, 0); phone_frame(c, (0.12, 0.14, 0.24))
    T(c, "3:42", 360, 480, 120, (1, 1, 1))
    n = 45 + (k > 0.25) + (k > 1.1)
    for i in range(3):
        y = 600 + i * 150; p = max(0.05, ease(min(1, (k - 0.08 * i) / 0.12)))
        c.save(); c.translate(360, y); c.scale(p, p)
        rrect(c, -240, -60, 480, 120, 24); c.set_source_rgba(1, 1, 1, 0.9 - 0.2 * i); c.fill()
        c.arc(-180, 0, 34, 0, 7); c.set_source_rgb(0.95, 0.45, 0.1); c.fill(); T(c, "B", -180, 14, 40, (1, 1, 1))
        T(c, "Blaze", -125, -8, 40, (0.1, 0.1, 0.12), center=False)
        T(c, "Missed call", -125, 34, 28, (0.85, 0.15, 0.15), center=False)
        c.restore()
    T(c, f"{n} missed calls", 360, 1080, 54, (1, 0.86, 0.1))
    c.restore()

def draw_calllog(c, k):   # 'Calls are FASTER!' -> his last call
    phone_frame(c, (0.97, 0.97, 0.98))
    T(c, "Recents", 135, 430, 54, (0.1, 0.1, 0.12), center=False)
    rows = [("Mom", "0:41"), ("Blaze", "3:12:47"), ("Pizza Palace", "never")]
    for i, (nm, du) in enumerate(rows):
        y = 540 + i * 150; hl = i == 1
        if hl:
            p = 1 + 0.08 * max(0, 1 - abs(k - 0.75) / 0.15)
            c.save(); c.translate(360, y + 20); c.scale(p, p); c.translate(-360, -(y + 20))
            rrect(c, 110, y - 50, 500, 140, 20); c.set_source_rgb(1, 0.92, 0.5); c.fill()
        T(c, nm, 140, y + 10, 44, (0.1, 0.1, 0.12), center=False)
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(44 if hl else 34)
        e = c.text_extents(du); c.move_to(590 - e.width - e.x_bearing, y + 10)
        c.set_source_rgb(*((0.85, 0.15, 0.15) if hl else (0.5, 0.5, 0.55))); c.show_text(du); c.new_path()
        if hl:
            if k > 0.75: T(c, "Topic: his sandwich", 140, y + 62, 32, (0.4, 0.3, 0.1), center=False)
            c.restore()
    stamp(c, "3 HOURS", 360, 1060, k - 1.1, size=76, rot=-0.1)

def draw_voicenote(c, k):   # the 4:32 voice note that just says "k"
    phone_frame(c, (0.06, 0.12, 0.1))
    T(c, "Blaze", 360, 410, 44, (1, 1, 1))
    p = max(0.05, ease(min(1, k / 0.15)))
    c.save(); c.translate(130, 560); c.scale(p, p)
    rrect(c, 0, -70, 460, 140, 40); c.set_source_rgb(0.12, 0.45, 0.3); c.fill()
    c.arc(65, 0, 36, 0, 7); c.set_source_rgb(1, 1, 1); c.fill()
    c.move_to(55, -18); c.line_to(55, 18); c.line_to(82, 0); c.close_path(); c.set_source_rgb(0.12, 0.45, 0.3); c.fill()
    rnd = random.Random(5); prog = min(1, k / 2.2)
    for i in range(26):
        h = rnd.uniform(8, 44); x = 120 + i * 11
        c.rectangle(x, -h / 2, 6, h); c.set_source_rgba(1, 1, 1, 1 if i / 26 < prog else 0.45); c.fill()
    T(c, "4:32", 410, 55, 26, (0.85, 1, 0.9))
    c.restore()
    if k > 0.6:
        tr = "uhh... so... hmm... yeah... k."; nch = int(min(len(tr), (k - 0.6) / 0.05)); vis = tr[:nch]
        rrect(c, 130, 680, 460, 190, 30); c.set_source_rgb(0.95, 0.95, 0.95); c.fill()
        T(c, "Transcript:", 160, 735, 30, (0.4, 0.4, 0.45), center=False)
        T(c, vis[:19], 160, 790, 36, (0.1, 0.1, 0.12), center=False)
        if nch > 20: T(c, vis[20:], 160, 840, 36, (0.1, 0.1, 0.12), center=False)
    if k > 1.5:
        q = max(0.05, ease(min(1, (k - 1.5) / 0.12)))
        c.save(); c.translate(360, 1030); c.scale(q, q); T(c, "4 MIN FOR 'k'", 0, 0, 62, (1, 0.86, 0.1)); c.restore()

def draw_meanwhile(c, k):
    if k < 0.5:
        c.set_source_rgb(0.05, 0.05, 0.06); c.paint()
        p = max(0.05, ease(min(1, k / 0.12)))
        c.save(); c.translate(360, 640); c.scale(p, p); c.rotate(-0.04)
        T(c, "MEANWHILE,", 0, -30, 84, (1, 0.86, 0.1)); T(c, "AT PIZZA PALACE...", 0, 60, 56, (1, 1, 1)); c.restore(); return
    kk = k - 0.5
    for i in range(0, W, 90):   # red/white tile wall
        for j in range(0, 900, 90):
            c.rectangle(i, j, 90, 90); c.set_source_rgb(*((0.85, 0.15, 0.15) if (i // 90 + j // 90) % 2 else (0.97, 0.95, 0.9))); c.fill()
    c.rectangle(0, 880, W, 400); c.set_source_rgb(0.42, 0.28, 0.16); c.fill(); c.rectangle(0, 880, W, 30); c.set_source_rgb(0.3, 0.2, 0.1); c.fill()
    c.rectangle(80, 260, 560, 110); fs(c, (0.1, 0.1, 0.12), 6); T(c, "PIZZA PALACE", 360, 335, 62, (1, 0.8, 0.2))
    # pizza boxes stack
    for i in range(3):
        c.rectangle(440, 860 - i * 40, 220, 38); fs(c, (0.85, 0.72, 0.5), 5)
    # ringing counter phone
    sh = 8 * math.sin(kk * 70) if int(kk * 3) % 2 == 0 else 0
    c.save(); c.translate(230 + sh, 820)
    rrect(c, -90, -40, 180, 80, 16); fs(c, (0.15, 0.15, 0.18), 6)
    c.move_to(-110, -50); c.curve_to(-110, -95, 110, -95, 110, -50); c.line_to(80, -40); c.line_to(-80, -40); c.close_path(); fs(c, (0.2, 0.2, 0.24), 6)
    c.set_source_rgb(1, 0.86, 0.1); c.set_line_width(7)
    for r in (130, 165):
        c.new_sub_path(); c.arc(0, -40, r, -2.6, -2.0); c.new_sub_path(); c.arc(0, -40, r, -1.1, -0.5)
    c.stroke(); c.restore()
    if kk > 0.55:
        q = max(0.05, ease(min(1, (kk - 0.55) / 0.12)))
        c.save(); c.translate(360, 560); c.scale(q, q)
        rrect(c, -250, -80, 500, 150, 40); fs(c, (1, 1, 1), 6)
        T(c, "Pizza Palace,", 0, -12, 46, (0.1, 0.1, 0.12)); T(c, "hello? ...HELLO??", 0, 44, 40, (0.85, 0.15, 0.15)); c.restore()

INSERTS = dict(missed=draw_missed, calllog=draw_calllog, voicenote=draw_voicenote, meanwhile=draw_meanwhile)

# ---------------- Blaze head-screen gags ----------------
CUR = {}
def scr_calling(c):   # he is still calling Bloxy
    c.set_source_rgb(0.08, 0.3, 0.16); c.paint()
    p = 1 + 0.12 * math.sin(CUR['t'] * 12)
    c.save(); c.translate(-80, -5); c.scale(p, p); c.arc(0, 0, 40, 0, 7); c.set_source_rgb(0.3, 0.95, 0.5); c.fill(); c.restore()
    T(c, "CALLING", 45, -12, 36, (1, 1, 1)); T(c, "BLOXY...", 45, 30, 32, (0.7, 1, 0.8))
def scr_dialing(c):
    c.set_source_rgb(0.06, 0.06, 0.09); c.paint()
    sh = 6 * math.sin(CUR['t'] * 60)
    T(c, "PIZZA PALACE", sh, -40, 34, (1, 0.8, 0.2)); T(c, "ringing...", sh, 0, 28, (0.8, 0.8, 0.85))
    c.arc(sh, 52, 26, 0, 7); c.set_source_rgb(0.9, 0.2, 0.2); c.fill()
def scr_app(c):
    c.set_source_rgb(0.97, 0.95, 0.9); c.paint()
    c.move_to(-120, -55); c.line_to(-40, -55); c.line_to(-80, 45); c.close_path(); fs(c, (1, 0.75, 0.25), 5)
    for (x, y) in ((-95, -35), (-70, -30), (-80, 0)): c.arc(x, y, 7, 0, 7); c.set_source_rgb(0.85, 0.2, 0.15); c.fill()
    T(c, "ORDER", 50, -15, 38, (0.1, 0.55, 0.25)); T(c, "PLACED", 50, 28, 38, (0.1, 0.55, 0.25))
    c.new_path(); glow(c, [[(15, 50), (35, 70), (90, 40)]], (0.1, 0.7, 0.3), 5)
SCR = dict(calling=scr_calling, dialing=scr_dialing, app=scr_app)

# ---------------- scene ----------------
def png(p): return cairo.ImageSurface.create_from_png(p)
def head_screen(who, cm):
    pr = project((HIP[who][0], HEADY, HIP[who][2]), cm)
    if not pr: return None
    s = pr[3] * UPPER / 540; return pr[0], pr[1], 340 * s, 220 * s, pr[3]

GTA_LISTEN = {'b1': 'smug', 'b2': 'quiet', 'b3': 'panic', 'b5': 'quiet', 'b6': 'panic', 'b7': 'quiet'}
RBX_LISTEN = {'g2': 'shock', 'g5': 'shock', 'g6': 'shock'}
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
        extra['phone'] = b.get('act') != 'freeze' and b.get('a') not in ('g8',)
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
        if b.get('tail_sfx'): add(out, load(b['tail_sfx'][0]), b['t'] + b['d'] + 0.05, b['tail_sfx'][1])
        for (off, p, g) in b.get('sfx', []):
            a = load(p); ln = min(len(a), int(1.6 * SR)); add(out, a[:ln] * np.linspace(1, 0, ln) ** 0.3, b['t'] + off, g)
        if k > 0 and b.get('act') != 'freeze': add(out, load(S('SWSH_Swoosh_OS_01')), b['t'], 0.16)
    mus, _ = sf.read(f'{UA}/music/curious_kitten.wav', always_2d=True); mus = mus.mean(1)
    L = int(TOTAL * SR); Lm = int(FREEZE_T * SR); bed = mus[int(14 * SR):int(14 * SR) + Lm]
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
