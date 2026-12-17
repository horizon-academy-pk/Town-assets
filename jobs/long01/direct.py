# long01 'The Slowest Kid' - Leo & Friends long video #1 (16:9, ~5 min, Dec 16 2026). Writes long01.json.
# Story card: WANT = Leo (slowest kid, picked last) must not lose the relay for his team in 10 days.
#   obstacle: he is slow + Jake (captain) wants him off the team. Midpoint turn: Grandpa (1971 relay champion, also the slowest)
#   teaches him that relays are won by HANDS (never look back, open your hand, trust the one behind you). Clues shown first:
#   Jake's team keeps dropping the baton in practice; Leo's handoff is perfect. Twist that re-reads the start: on Sports Day
#   Jake makes Leo the ANCHOR because he never drops it; 7B (fastest team) loses time on a dropped baton. Payoff: photo finish,
#   7A by one hand; Grandpa lifts his 1971 medal; Mom's giant banner (comedy callback). CTA: 'were you ever picked last?'
# Director's logic test: every turn has a cause we SEE (drops shown before they matter, the handoff is trained on screen),
# staging = meaning (Leo alone on the line -> Leo in the middle of the team), comedy is physical (bike coach, trash bin,
# the banner that hides Vex), the place is always established by a wide/far shot, long one-take camera moves (fewer cuts):
# ONER A cold open (drone -> track-side), ONER B crane over the school ground into the team pick, ONER C sunrise street,
# ONER D the race (aerial -> track-side follow), ONER E ending pull-back over the stadium.
import json, os, math, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'code'))
D = os.path.dirname(os.path.abspath(__file__)); IMG = 'img'
DURS = json.load(open(f'{D}/durs.json')) if os.path.exists(f'{D}/durs.json') else None

# ---------------- track geometry (same maths as code/bt_track.py) ----------------
XS, R0, LW, FIN = 60.0, 40.0, 4.2, 30.0
def LR(k): return R0+LW*(k-0.5)
def LP(k, s):
    r = LR(k); L1 = 2*XS; Lc = math.pi*r; s = s % (2*L1+2*Lc); a = XS-FIN
    if s < a: return (FIN+s, -r)
    s -= a
    if s < Lc: t = -math.pi/2+s/r; return (XS+r*math.cos(t), r*math.sin(t))
    s -= Lc
    if s < L1: return (XS-s, r)
    s -= L1
    if s < Lc: t = math.pi/2+s/r; return (-XS+r*math.cos(t), r*math.sin(t))
    s -= Lc; return (-XS+s, -r)
def PER(k): return 4*XS+2*math.pi*LR(k)
A, B = 4, 3            # lanes: 7A (Leo's team) lane 4 (nearer the grandstand), 7B lane 3
SA, SB = PER(A), PER(B)
E1A, E2A, E3A = 196.0, 322.0, 494.0             # exchange points on lane 4 (arc length from the finish, counter-clockwise)
def sB(sa): return sa*SB/SA                       # same place on lane 3

CAST = {
    'leo':   {'avatar': 'pov_kid', 'facekit': {'iris': '#3a7ad0', 'freckles': True}},
    'sam':   {'avatar': 'pov_sam', 'facekit': {'iris': '#4a2e1a', 'eyeY': 0.49, 'mouthY': 0.235}},
    'jake':  {'avatar': 'streetboy', 'facekit': {'iris': '#3a5a2a'}},
    'mia':   {'avatar': 'pinkgirl', 'facekit': {'iris': '#8a3a6a', 'lashes': True}},
    'ash':   {'avatar': 'squire', 'facekit': {'iris': '#4a7ad0'}},
    'vex':   {'avatar': 'emo', 'facekit': {'iris': '#5a5a7a', 'eyeY': 0.49, 'mouthY': 0.235}},
    'coach': {'avatar': 'coach', 'facekit': {'iris': '#3a2a1a', 'brow': '#1a1410'}},
    'mom':   {'avatar': 'pov_mom', 'facekit': {'iris': '#3a7ad0', 'lashes': True}},
    'grandpa': {'avatar': 'pov_grandpa', 'facekit': {'iris': '#5a4a3a'}},
    'blake': {'avatar': 'rival_cap', 'facekit': {'iris': '#3a6a9a'}},
    'rb':    {'avatar': 'rival_b', 'facekit': {'iris': '#2a1a10'}},
    'rc':    {'avatar': 'rival_c', 'facekit': {'iris': '#3a5a2a', 'lashes': True}},
    'rd':    {'avatar': 'rival_d', 'facekit': {'iris': '#3a2a1a'}},
    'tw1': {'avatar': 'twin_a'}, 'tw2': {'avatar': 'twin_b'}, 'mx': {'avatar': 'max'}, 'ly': {'avatar': 'lily'},
    'gm': {'avatar': 'grandma'}, 'pol': {'avatar': 'police'}, 'dn': {'avatar': 'danny'}, 'sis': {'avatar': 'pov_sister'},
    'dad': {'avatar': 'pov_dad'}, 'rose': {'avatar': 'rose'}, 'hen': {'avatar': 'henry'},
}
for _f in ('tw1', 'tw2', 'mx', 'ly', 'gm', 'pol', 'dn', 'sis', 'dad', 'rose', 'hen'): CAST['c_'+_f] = dict(CAST[_f], facekit=False)
VOICE = {'narrator': None, 'leo': 1.5, 'sam': 1.5, 'jake': 1.2, 'mia': 0.0, 'coach': None, 'mom': None, 'grandpa': None, 'blake': 1.2}   # ElevenLabs (Dec 16): young adult voices lifted a little to sound like kids

# ---------------- helpers ----------------
def C(p0, p1, l0, l1=None, lens=24, size='med', **k):
    c = {'p0': [round(v, 2) for v in p0], 'p1': [round(v, 2) for v in p1], 'l0': [round(v, 2) for v in l0], 'l1': [round(v, 2) for v in (l1 or l0)],
         'lens': lens, 'dist': 1.0, 'size': size, 'ease': 'inout'}; c.update(k); return c
def P(i, xy, face, act, **k):
    e = {'id': i, 'cast': i, 'x': round(xy[0], 2), 'y': round(xy[1], 2), 'face': face, 'act': act}; e.update(k); return e
def H(xy, z=4.4): return [round(xy[0], 2), round(xy[1], 2), z]
def RUN(i, k, s0, s1, dur, face='determined', act=None, t0=0.0, **kw):
    """runner on lane k from arc s0 to s1 in dur seconds (constant speed, run pose, faces where he runs)"""
    n = max(2, int(abs(s1-s0)/10)); pts = [LP(k, s0+(s1-s0)*j/n) for j in range(n+1)]
    e = P(i, pts[0], face, act or [[0, 'keep', face]], to=[round(pts[-1][0], 2), round(pts[-1][1], 2)], toDur=dur, toAt=t0, ease='linear', pose='run', poseEnd='run')
    if n > 1: e['via'] = [[round(p[0], 2), round(p[1], 2)] for p in pts[1:-1]]
    e.update(kw); e['_lane'] = [k, s0, s1, dur, t0]; return e
def HANDOFF(g, r, k, sx, dur, t_r=0.5, d=0.7, vg=12.8, vr=9.0, face_g='determined', face_r='determined', look_back=False, drop=False, rbg=False, gbg=False):
    """baton exchange on lane k at arc sx: receiver r waits at sx, starts at t_r (speed vr); giver g (speed vg) arrives so the
    gap is exactly 3.0 units at the swap (t_r+d) and stops there (no bodies mixing). Returns (chars, swap time, receiver arc at t)"""
    ts = t_r+d; sg0 = sx+vr*d-3.0-vg*ts
    gi = RUN(g, k, sg0, sg0+vg*ts, ts, face_g, act=[[0, 'keep', face_g], [max(0.1, ts-0.55), 'reach', face_g]], prop='baton', propUntil=ts if not drop else ts-0.05, bg=gbg)
    gi['poseEnd'] = 'idle'; gi['_stop'] = True
    lk = {'look': H(LP(k, sg0+vg*ts))} if look_back else {}
    ra = [[0, 'keep', 'nervous' if look_back else face_r, lk] if lk else [0, 'keep', face_r], [max(0.05, ts-0.6), 'reach', 'worried' if look_back else face_r] + ([lk] if lk else []),
          [ts+0.4, 'keep', 'panic' if drop else face_r]]
    rr = RUN(r, k, sx, sx+vr*(dur-t_r), dur-t_r, face_r, act=ra, t0=t_r, bg=rbg)
    if not drop: rr.update(prop='baton', propAt=ts)
    return [gi, rr], ts
def ALONG(k, s, dt, v):   # where a runner (lane k, starts at s, speed v) is after dt seconds
    return LP(k, s+v*dt)
def TRK(k, s0, v, dur, side=-9.0, h=3.0, ahead=6.0, lens=24, lead=0.0, size='med', **kw):
    """camera that tracks a runner on lane k (start arc s0, speed v) for dur s: beside him at 'side' units off the lane
    (negative = outside / grandstand side on the home straight), looking 'ahead' units in front of him"""
    def at(t, off):
        x, y = LP(k, s0+v*t+lead); x2, y2 = LP(k, s0+v*t+lead+1.0); dx, dy = x2-x, y2-y; L = math.hypot(dx, dy) or 1; dx, dy = dx/L, dy/L
        nx, ny = dy, -dx   # right-hand normal = outward from the oval for a counter-clockwise runner
        return x, y, dx, dy, nx, ny
    x0, y0, dx0, dy0, nx0, ny0 = at(0, 0); x1, y1, dx1, dy1, nx1, ny1 = at(dur, 0)
    p0 = [x0-nx0*side+dx0*ahead*0.3, y0-ny0*side+dy0*ahead*0.3, h]; p1 = [x1-nx1*side+dx1*ahead*0.3, y1-ny1*side+dy1*ahead*0.3, h]
    l0 = [x0+dx0*ahead*0.15, y0+dy0*ahead*0.15, 3.6]; l1 = [x1+dx1*ahead*0.15, y1+dy1*ahead*0.15, 3.6]
    c = C(p0, p1, l0, l1, lens, size, ease='linear', noPace=True); c.update(kw)
    c['_trk'] = dict(k=k, s0=s0, v=v, dur=dur, side=side, h=h, ahead=ahead, lens=lens, lead=lead, size=size, kw=kw); return c

# grandstand rows (bt_track.GS: 7 rows y -74..-104, step i top z = 1.857*(i+1), row centre y = -74-4.286*(i+0.5))
def ROW(i): return -74-4.286*(i+0.5), 1.857*(i+1)
FANS = ['tw1', 'tw2', 'mx', 'ly', 'gm', 'pol', 'dn', 'sis', 'dad', 'rose', 'hen']
def crowd(x0, x1, rows=(0, 1, 2), skip=(), act='cheer', face='excited', seed=0, n=None, pre='f', step=5.0):
    """fans standing on the grandstand steps (bg, cheering on different beats); real avatars, different per seat"""
    out = []; k = seed; xs = [x0+i*step for i in range(int((x1-x0)/step)+1)]
    for r in rows:
        y, z = ROW(r)
        for j, x in enumerate(xs):
            xx = x+(step/2 if r % 2 else 0)
            if any(abs(xx-a) < 3.4 and r == b for (a, b) in skip): continue
            cid = 'c_'+FANS[k % len(FANS)]; k += 1   # crowd copies keep the avatar's own face (cheap: no per-frame face drawing)
            tt = 0.15*((j*7+r*3) % 5); pool = [act, 'clap' if (j+r) % 2 else 'fistpump', 'cheer' if act != 'cheer' else 'armsup', act]
            fpool = [face, 'joy', 'excited' if face != 'excited' else 'happy', face]
            out.append({'id': f'{pre}{r}_{j}', 'cast': cid, 'x': round(xx, 2), 'y': round(y, 2), 'z': round(z, 2), 'face': face,
                        'act': [[round(tt+1.15*q, 2), pool[q % 4], fpool[q % 4]] for q in range(7)], 'bg': True, 'rz': [round(xx, 2), -40]})
            if n and len(out) >= n: return out
    return out
def stands_still(x0, x1, rows=(0, 1, 2), skip=(), seed=3, face='worried'):
    out = crowd(x0, x1, rows, skip, 'tremble', face, seed)
    for c in out: c['act'] = [[round(0.2*q, 2), 'tremble' if q % 2 == 0 else 'keep', face if q % 2 == 0 else 'nervous'] for q in range(0, 12, 1)][:1] + [[1.3, 'keep', 'nervous'], [2.6, 'tremble', face]]
    return out

N = 'narrator'
def DN(i, d): return DURS[i] if DURS and i < len(DURS) else d
def L(who, text): return {'who': who, 'line': text}

# ---------------- positions ----------------
# Ch1 team pick (school_track, ordinary day): the class stands in a line along Y on the home straight at x 0, facing EAST
# (toward the coach); the coach + captain Jake stand at x 12 facing WEST. Cameras from the east (OTS of the coach) or north-east.
LINE = {'tw1': (0, -42.6), 'mx': (0, -45.8), 'ash': (0, -49.0), 'mia': (0, -52.2), 'leo': (0, -55.4), 'vex': (0, -58.6), 'sam': (0, -61.8)}
COACH = (12.5, -50.5); JAKE = (12.0, -55.6)
PICK = {'ash': (9.0, -59.4), 'mia': (13.0, -63.2)}
EAST = [40, -52]   # look target for people on the line facing the coach
# Sports Day (school_track + sportsday): the front row of the grandstand: Mom, Grandpa, Sam, Vex (row 0 at x -16..-4)
R0Y, R0Z = ROW(0); R1Y, R1Z = ROW(1)
MOM = (-16.0, R0Y); GPA = (-11.6, R0Y); SAM = (-7.2, R0Y); VEX = (-9.4, R1Y)
SKIP = [(MOM[0], 0), (GPA[0], 0), (SAM[0], 0), (VEX[0], 1), (-13.8, 1), (-5, 1)]

def fam_stand(face_m='excited', face_g='proud', face_s='excited', act_m=None, act_g=None, act_s=None, vex=True, banner=True, medal=False, look=None, bg=False):
    lk = look or [10, -55, 3.5]   # they watch the track (north); cameras on the stands come from the track side (yaw 180)
    out = [P('mom', MOM, face_m, act_m or [[0, 'cheer', face_m, {'look': lk}], [1.2, 'jump', 'joy', {'look': lk}]], z=R0Z, prop='banner' if banner else None, propShow='always', bannerImg=IMG+'/banner_small.png', look=lk, bg=bg, rz=[MOM[0], -40]),
           P('grandpa', GPA, face_g, act_g or [[0, 'keep', face_g, {'look': lk}], [1.0, 'clap', 'happy', {'look': lk}]], z=R0Z, prop='medal' if medal else None, propShow='always', look=lk, bg=bg, rz=[GPA[0], -40]),
           P('sam', SAM, face_s, act_s or [[0, 'fistpump', face_s, {'look': lk}], [1.1, 'cheer', 'joy', {'look': lk}]], z=R0Z, look=lk, bg=bg, rz=[SAM[0], -40])]
    if vex: out.append(P('vex', VEX, 'bored', [[0, 'keep', 'bored', {'look': lk}], [1.4, 'keep', 'deadpan', {'look': lk}]], z=R1Z, look=lk, bg=True, rz=[VEX[0], -40]))
    out = [{k: v for k, v in c.items() if v is not None} for c in out]
    return out

shots = []
def S(line, chars, cam, **k):
    d = dict(line=line['line'], _who=line['who'], chars=chars, cam=cam); d.update(k); shots.append(d); return d

# ======================= COLD OPEN: Sports Day, last lap (ONER A) =======================
SD = dict(set='school_track', look='pov_sun', sportsday=True, board=IMG+'/board_blank.png', hdr='kloofendal_48d_partly_cloudy_puresky')
v_leo, v_bl = 12.6, 13.4
s_leo0 = 488.0; s_bl0 = sB(488.0)-9   # Blake a little behind, inside lane
def leo_run(t0, dur, s0, face='determined', **kw): return RUN('leo', A, s0, s0+v_leo*dur, dur, face, prop='baton', propShow='always', **kw)
def blake_run(dur, s0, face='determined', **kw): return RUN('blake', B, s0, s0+v_bl*dur, dur, face, **kw)
S(L(N, 'Sports Day. Last lap. Everybody was watching one kid.'),   # 0 drone over the whole stadium, falling toward the home straight
  [leo_run(0, 3.4, s_leo0), blake_run(3.4, s_bl0)] + fam_stand(bg=True) + crowd(-40, 40, (0, 1, 2, 3), SKIP),
  C((-120, -235, 120), (-80, -110, 34), (-20, -40, 0), (-40, -52, 3), 22, 'far', ease='in', blur=True, noPace=True), allowFloor=True, **SD,
  overlays=[], sfx=['crowd_cheer:0.55@0', 'running_steps:0.35@0.4', 'heartbeat:0.4@1.2'], music='race')
S(L(N, 'The slowest kid in the whole school.'),   # 1 lands beside Leo: low track-side follow, Blake behind him in the inside lane
  [leo_run(0, 2.4, s_leo0+v_leo*3.4, 'determined', act=[[0, 'keep', 'determined'], [1.2, 'keep', 'worried']]), blake_run(2.4, s_bl0+v_bl*3.4, 'angry', bg=True)],
  TRK(A, s_leo0+v_leo*3.4, v_leo, 2.4, side=-9.0, h=2.6, ahead=7, lens=22, size='med', chain=True), allowFloor=True, **SD,
  sfx=['running_steps:0.5@0', 'breathing_heavy:0.4@0.3'])
S(L(N, 'Ten days ago, nobody wanted him on the team.'),   # 2 ECU slow-mo on Leo's face -> freeze '10 DAYS EARLIER'
  [leo_run(0, 2.8, s_leo0+v_leo*5.8, 'determined', act=[[0, 'keep', 'determined'], [1.6, 'keep', 'scared']])],
  TRK(A, s_leo0+v_leo*5.8, v_leo, 2.8, side=-8.5, h=4.6, ahead=3, lens=24, size='close', fstop=2.8), **SD,
  freeze={'t': 2.0, 'dur': 0.9, 'label': '10 DAYS EARLIER', 'cx': 960, 'cy': 540, 'r': 0}, sfx=['heartbeat:0.6@0', 'record_scratch:0.4@2.0'])

# ======================= CH 1: PICKED LAST (school_track, ordinary day) (ONER B) =======================
PR = dict(set='school_track', look='pov_sun', hdr='kloofendal_48d_partly_cloudy_puresky')
def line_kids(skip=(), faces=None, acts=None, bg_all=False):
    out = []
    for i, xy in LINE.items():
        if i in skip: continue
        f = (faces or {}).get(i, 'neutral'); a = (acts or {}).get(i, [[0.2*len(out), 'keep', f, {'look': [COACH[0], COACH[1], 4.6]}]])
        out.append(P(i, xy, f, a, rz=EAST, look=[COACH[0], COACH[1], 4.6], bg=bg_all or i not in ('leo', 'ash', 'mia')))
    return out
def COACH_C(face='happy', act=None, **k):
    k.setdefault('rz', [0, -51]); k.setdefault('look', [0, -51, 4.4]); return P('coach', COACH, face, act or [[0, 'talk', face]], prop='clipboard', propShow='always', **k)
def JAKE_C(face='smug', act=None, **k):
    k.setdefault('rz', [0, -52]); k.setdefault('look', [0, -51, 4.4]); return P('jake', JAKE, face, act or [[0, 'keep', face]], **k)
S(L(N, 'Every year at Sports Day, Leo finished last.'),   # 3 crane from over the school down across the field to the class (title card)
  line_kids() + [COACH_C('happy', [[0, 'keep', 'happy']]), JAKE_C()],
  C((-20, 170, 95), (40, -20, 14), (0, 60, 0), (4, -52, 3.5), 20, 'far', ease='inout', blur=True, noPace=True), allowFloor=True, **PR, chapter='Picked Last',
  overlays=[{'type': 'title', 'text': 'THE SLOWEST KID', 't': 0.4, 'dur': 2.4, 'y': 0.42, 'size': 150}], sfx=['whistle_blow:0.35@0.2', 'kid_laugh:0.15@1.5'], music='school')
S(L('coach', "Relay team! Jake, you're captain. Pick your three."),   # 4 lands over the coach's shoulder onto the line
  line_kids() + [COACH_C('happy', [[0, 'point', 'happy', {'look': [12, -55.6, 4.4]}], [1.4, 'present', 'happy', {'look': [0, -51, 4.4]}]]), JAKE_C('proud', [[0.6, 'fistpump', 'proud']], bg=False)],
  C((40, -20, 14), (5.5, -41.0, 6.0), (4, -52, 3.5), (12.0, -53.0, 4.0), 20, 'wide', chain=True, ease='out', noPace=True), **PR)
S(L(N, 'Jake picked fast. Ash. Then Mia.'),   # 5 Ash and Mia walk out of the line to Jake (camera slides with them)
  line_kids(skip=('ash', 'mia')) + [P('ash', LINE['ash'], 'proud', [[0, 'keep', 'proud'], [0.9, 'fistpump', 'proud']], to=PICK['ash'], via=[[3.5, -49.0]], toDur=1.3, toAt=0.4, poseEnd='idle'),
                                   P('mia', LINE['mia'], 'happy', [[0, 'keep', 'happy'], [1.5, 'wave', 'joy']], to=PICK['mia'], via=[[3.5, -52.2], [6.0, -65.0]], toDur=1.3, toAt=1.2, poseEnd='idle'),
                                   JAKE_C('smug', [[0, 'point', 'smug', {'look': [0, -49, 4.4]}], [1.0, 'point', 'smug', {'look': [0, -52, 4.4]}]], bg=False), COACH_C('happy', [[0, 'keep', 'happy']], bg=True)],
  C((35, -42, 9.5), (35, -64, 9.0), (4, -50, 3.4), (7, -58, 3.4), 20, 'wide', ease='inout'), **PR, sfx=['footsteps_gravel:0.3@0.4', 'footsteps_gravel:0.3@1.2'])
S(L(N, 'Then there was one spot left. And one kid.'),   # 6 the slow reveal: the line is empty except Leo (others went to their teams)
  [P('leo', LINE['leo'], 'nervous', [[0, 'keep', 'nervous', {'look': [12, -55, 4.6]}], [1.2, 'keep', 'sad', {'look': [12, -55, 4.6]}]], rz=EAST),
   P('ash', PICK['ash'], 'smug', [[0, 'cross', 'smug']], bg=True), P('mia', PICK['mia'], 'happy', [[0, 'keep', 'happy']], bg=True), JAKE_C('smug', [[0, 'cross', 'smug']]),
   P('tw1', (-14, -46), 'happy', [[0, 'talk', 'happy']], bg=True), P('mx', (-17.5, -48), 'laugh', [[0, 'laugh', 'laugh']], bg=True),
   P('vex', (-15, -63), 'bored', [[0, 'keep', 'bored']], bg=True), P('sam', (-18.5, -61), 'worried', [[0, 'keep', 'worried', {'look': H(LINE['leo'])}]], bg=True)],
  C((0.0, -24.0, 15.0), (2.0, -30.0, 11.0), (0, -55.4, 2.0), (0, -55.4, 2.6), 22, 'wide', ease='inout'), allowFloor=True, **PR, sfx=['crickets:0.25@0.3'], pad=0.4)
S(L('jake', 'Coach... can we just run with three?'),   # 7 PUNCH: Jake, deadpan to the coach
  [JAKE_C('smug', [[0, 'shrug', 'smug', {'look': H(COACH, 4.6)}], [1.0, 'keep', 'troll', {'look': H(COACH, 4.6)}]], look=H(COACH, 4.6), rz=[COACH[0], COACH[1]]),
   ],
  C((7.6, -50.2, 4.5), (7.9, -50.6, 4.5), (12.0, -55.6, 4.4), None, 24, 'close', still=True), **PR, punch=True, sfx=['record_scratch:0.3@0.1'])
S(L(N, ''),   # 8 reaction: Ash + Mia crack up, Leo looks down
  [P('ash', PICK['ash'], 'laugh', [[0, 'laugh', 'laugh', {'look': H(JAKE)}]], rz=[0, -56]), P('mia', PICK['mia'], 'giggle', [[0.1, 'laugh', 'giggle', {'look': H(JAKE)}]], rz=[0, -56]),
   P('leo', LINE['leo'], 'sad', [[0, 'keep', 'hurt', {'look': [3, -56, 1.0]}]], rz=EAST)],
  C((3.0, -67.0, 4.8), (3.6, -66.0, 4.7), (8.0, -59.0, 3.8), None, 20, 'wide'), **PR, dur=1.7, sfx=['kid_laugh:0.5@0.0'])
S(L('coach', "Four runners, Jake. Leo's on your team."),   # 9 the coach decides (low angle, clipboard)
  [COACH_C('determined', [[0, 'keep', 'determined', {'look': H(JAKE, 4.6)}], [1.0, 'point', 'determined', {'look': H(LINE['leo'], 4.0)}]], look=H(JAKE, 4.6), rz=[8, -60])],
  {'preset': 'LOW_WIDE_CLOSE', 'at': 'coach', 'yaw': 60}, **PR)
S(L('jake', 'Great. Then we already lost.'),   # 10 Jake turns away (facepalm), Leo in the background out of focus
  [JAKE_C('grumpy', [[0, 'facepalm', 'grumpy'], [1.0, 'keep', 'angry']], rz='cam', look='cam'), P('leo', LINE['leo'], 'sad', [[0, 'keep', 'sad', {'look': H(JAKE)}]], rz=EAST, bg=True)],
  {'preset': 'ARC_MEDIUM', 'at': 'jake', 'yaw': 25}, **PR)
S(L(N, "Leo didn't say a word. He just put his headphones on."),   # 11 ECU Leo: hands to the headphones, eyes close
  [P('leo', LINE['leo'], 'sad', [[0, 'keep', 'sad', {'look': [8, -57, 3.0]}], [0.4*2.8, 'sigh', 'teary', {'look': [6, -62, 0.5]}], [0.75*2.8, 'keep', 'sad', {'look': [6, -62, 0.5]}]], rz=[20, -62])],
  {'preset': 'PUSH_ZOOM', 'at': 'leo', 'yaw': 35}, **PR, sfx=['heartbeat:0.25@0.2'])
S(L(N, 'Sports Day was in ten days.'),   # 12 insert: the poster on the fence, push in
  [P('leo', (-4.0, -71.0), 'sad', [[0, 'keep', 'sad', {'look': [-20, -74, 6]}]], rz=[-20, -74], bg=True)],
  C((-17.0, -60.5, 6.4), (-18.6, -64.0, 6.3), (-20.0, -72.4, 6.2), None, 26, 'insert', insert=True),
  banners=[[-20.0, -72.4, 6.2, 9.0, 4.6, 180, IMG+'/poster_sportsday.png']], **PR, sfx=['clock_tick:0.35@0'])

# ======================= CH 2: TRAINING (elm_street summer, sunrise) (ONER C) =======================
EL = dict(set='elm_street', look='pov_dawn', hdr='kloppenheim_06_puresky', summer=True, bins=[], porch=[31.5, -4.0, -90])
# Leo jogs on the road toward the camera (-Y), Sam rides next to him (x +3), the camera leads them
VJ = 6.5   # Leo's jog (units/s)
def leo_jog(y0, dur, face='determined', act=None, x=1.5, **kw):
    return P('leo', (x, y0), face, act or [[0, 'keep', face]], to=[x, y0-VJ*dur], toDur=dur, ease='linear', pose='run', **kw)
def sam_bike(y0, dur, face='excited', act=None, x=-1.4, **kw):
    return P('sam', (x, y0), face, act or [[0, 'keep', face]], to=[x, y0-VJ*dur], toDur=dur, ease='linear', ride='#2e86de', **kw)
S(L(N, 'Day one. Six in the morning.'),   # 13 sunrise: from the sky down the street to the two kids (chapter card)
  [leo_jog(40, DN(13, 4.0)), sam_bike(40, DN(13, 4.0))],
  C((4, -40, 60), (3.5, 40-VJ*DN(13, 4.0)-11, 5.0), (0, 40, 0), (2.0, 40-VJ*DN(13, 4.0)+1, 3.8), 20, 'far', ease='inout', blur=True, noPace=True), allowFloor=True, **EL, chapter='Training Day',
  overlays=[{'type': 'title', 'text': 'DAY 1', 't': 0.3, 'dur': 1.4, 'y': 0.25, 'size': 110}], sfx=['morning_birds:0.4@0', 'bike_bell:0.4@1.6'], music='funny')
y14 = 40-VJ*DN(13, 4.0); d14 = DN(14, 2.4)
S(L('sam', "Coach Sam is here! Let's go, let's go!"),   # 14 camera leads them down the street (one take with 13)
  [leo_jog(y14, d14, 'tired', [[0, 'keep', 'tired', {'look': [5, y14-6, 4.6]}]]), sam_bike(y14, d14, 'excited', [[0, 'wave', 'excited', {'look': [1.5, y14, 4.4]}], [1.0, 'keep', 'excited', {'look': [1.5, y14, 4.4]}]], talk=True)],
  C((3.5, y14-11, 5.0), (3.0, y14-VJ*d14-8, 4.6), (2.0, y14+1, 3.8), (0.5, y14-VJ*d14, 3.9), 22, 'med', chain=True, ease='linear', noPace=True), **EL)
y15 = y14-VJ*d14; d15 = DN(15, 2.8)
S(L(N, 'Sam had a bike, a whistle, and zero plan.'),   # 15 side track: Sam rides in circles around Leo... (a slow loop past)
  [leo_jog(y15, d15, 'tired'), sam_bike(y15-3.0, d15, 'smug', [[0, 'keep', 'smug'], [1.0, 'present', 'proud'], [2.0, 'wave', 'proud']])],
  C((13, y15-5, 3.6), (13, y15-VJ*d15-5, 3.6), (0, y15-1.5, 3.6), (0, y15-VJ*d15-1.5, 3.6), 24, 'med', ease='linear', noPace=True), **EL, sfx=['bike_bell:0.3@0.5'])
y16 = y15-VJ*d15
S(L('sam', "Faster! Faster! Leo, that's slower!"),   # 16 PUNCH: Leo actually slows down (deadpan), Sam overtakes him
  [P('leo', (1.5, y16), 'tired', [[0, 'keep', 'tired'], [0.9, 'keep', 'deadpan', {'look': 'cam'}]], to=[1.5, y16-5.5], toDur=1.6, pose='walk', ease='out', _fit=True),
   sam_bike(y16+2, 1.6, 'angry', [[0, 'point', 'angry', {'look': [1.5, y16-3, 4.4]}], [0.8, 'shake', 'furious', {'look': [1.5, y16-4, 4.4]}]], x=-2.2, talk=True)],
  C((2.8, y16-14, 4.2), (2.8, y16-17, 4.2), (2.8, y16, 4.0), (2.8, y16-4, 4.0), 22, 'med', still=False, ease='linear', noPace=True), **EL, punch=True, sfx=['slide_whistle:0.35@0.9'])
y17 = y16-5.5
BIN = (9.4, round(y17-14.0, 1))   # the bin waits 14 units ahead of where Leo is at shot 17 (voice lengths move the street)
for _sh in shots[-4:]: _sh['bins'] = [[BIN[0], BIN[1], None]]   # same bin, same place, in the earlier street shots
S(L(N, 'Leo looked back at Sam, and forgot to look forward.'),   # 17 Leo runs toward the camera on the sidewalk side, head turned back to Sam; the bin waits in the foreground
  [P('leo', (6.8, y17+2), 'laugh', [[0, 'keep', 'happy', {'look': [5, y17+12, 4.4]}], [0.5, 'laugh', 'laugh', {'look': [5, y17+12, 4.4]}]], to=[8.6, BIN[1]+3.2], toDur=2.6, ease='linear', pose='run', _fit=True),
   sam_bike(y17+7, 2.6, 'laugh', [[0, 'laugh', 'laugh', {'look': [7.5, y17, 4.4]}]], x=4.0, bg=True)],
  C((5.6, BIN[1]-9.0, 2.4), (5.9, BIN[1]-7.5, 2.6), (9.0, y17-6, 3.8), (9.8, BIN[1]+3, 3.6), 22, 'med', ease='linear', noPace=True), **dict(EL, bins=[[BIN[0], BIN[1], None]]), sfx=['running_steps:0.3@0'])
S(L(N, ''),   # 18 CRASH: Leo hits the bin, the bin tips, Leo falls flat (Roblox oof), wide so we see the whole gag
  [P('leo', (9.7, BIN[1]+3.2), 'surprised', [[0, 'keep', 'shocked', {'look': 'cam'}], [0.25, 'fall', 'dizzy']], to=[10.0, BIN[1]+1.4], toDur=0.3, pose='run', poseEnd='idle'),
   P('sam', (4.0, BIN[1]+12), 'shocked', [[0, 'keep', 'shocked', {'look': [10, BIN[1], 3]}], [0.6, 'handshead', 'gasp', {'look': [10, BIN[1], 3]}]], to=[4.5, BIN[1]+5.0], toDur=0.9, ride='#2e86de', ease='out')],
  C((-2.0, BIN[1]-10.0, 5.2), (-1.4, BIN[1]-9.0, 5.0), (8.6, BIN[1]+1.0, 2.6), None, 22, 'wide'), **dict(EL, bins=[[BIN[0], BIN[1], 0.28]]), dur=2.0,
  fx=[{'type': 'flash', 't': 0.28}], sfx=['trash_can_crash:0.7@0.26', 'boing:0.5@0.4', 'body_fall:0.5@0.5'])
S(L('sam', 'Okay. New rule. Eyes on the road.'),   # 19 top-down: Leo lying next to the tipped bin, Sam's face over him
  [P('leo', (10.0, BIN[1]+1.4), 'dizzy', [[0, 'fall', 'dizzy'], [1.0, 'keep', 'deadpan', {'look': 'cam'}]], poseEnd='fall'),
   P('sam', (6.2, BIN[1]+1.0), 'deadpan', [[0, 'keep', 'deadpan', {'look': [10, BIN[1]+1.4, 0.5]}], [0.8, 'point', 'deadpan', {'look': [10, BIN[1]-12, 1]}]], ride='#2e86de', talk=True)],
  {'preset': 'TOPDOWN_DESCEND', 'at': [8.4, BIN[1]+1.2, 0]}, **dict(EL, bins=[[BIN[0], BIN[1], -5.0]]), sfx=['morning_birds:0.25@0'])
S(L(N, 'Day two. Leo tripped over his own shoelace.'),   # 19b side track: Leo jogs, steps on his lace, face-plants (wide)
  [P('leo', (1.5, 30.0), 'determined', [[0, 'keep', 'determined'], [1.15, 'flinch', 'shocked'], [1.35, 'fall', 'dizzy']], to=[1.5, 22.0], toDur=1.3, pose='run', poseEnd='idle', ease='out'),
   sam_bike(36.0, 2.4, 'excited', x=5.0, bg=True)],
  C((-11.0, 34.0, 3.2), (-11.0, 24.0, 3.2), (1.5, 30.0, 2.8), (1.5, 22.0, 2.4), 22, 'wide', ease='linear', noPace=True), **dict(EL, bins=[]),
  overlays=[{'type': 'title', 'text': 'DAY 2', 't': 0.15, 'dur': 1.2, 'y': 0.22, 'size': 100}], sfx=['body_fall:0.6@1.4', 'boing:0.4@1.35'], pad=0.6)
S(L('sam', 'That is not even a real obstacle!'),   # 19c PUNCH: Sam on the bike, arms wide; Leo lifts one thumb from the ground
  [P('sam', (5.0, 24.0), 'furious', [[0, 'shrug', 'furious', {'look': [1.5, 22, 1]}], [1.0, 'facepalm', 'deadpan']], ride='#2e86de', rz=[1.5, 18]),
   P('leo', (1.5, 22.0), 'dizzy', [[0, 'fall', 'dizzy'], [1.2, 'keep', 'deadpan', {'look': 'cam'}]], poseEnd='fall')],
  {'preset': 'LOW_WIDE_CLOSE', 'at': [3.0, 23.0, 0], 'yaw': -150}, **dict(EL, bins=[]), punch=True, sfx=['crickets:0.3@1.4'])
# Day four: Leo's front yard (house right side y -10, fence x 24, porch rocker (31.5,-4)); mom in the yard with a giant banner
YARD = dict(EL, look='pov_dawn', bins=[], banners=[[19.0, -14.0, 6.6, 17.0, 6.4, -90, IMG+'/banner_big.png']])
S(L(N, 'Day four. Leo was still slow. But now he had fans.'),   # 20 wide street: Leo jogs past his house, mom waits at the gate
  [P('leo', (2.0, 6), 'tired', [[0, 'keep', 'tired']], to=[2.0, -8], toDur=2.6, pose='run', ease='linear'),
   P('mom', (17.0, -10.0), 'excited', [[0, 'wave', 'excited', {'look': [2, -2, 4.4]}]], rz=[0, -6]),
   P('grandpa', (31.5, -4.0), 'happy', [[0, 'keep', 'happy', {'look': [2, -6, 4.4]}]], sit=True, z=0.8, rz=[0, -6], bg=True)],
  C((2.0, -42.0, 10.0), (2.5, -36.0, 7.5), (8.0, -6.0, 3.6), (8.0, -8.0, 3.6), 20, 'wide'), allowFloor=True, **YARD, chapter='Fans', overlays=[{'type': 'title', 'text': 'DAY 4', 't': 0.2, 'dur': 1.3, 'y': 0.25, 'size': 110}],
  sfx=['morning_birds:0.3@0', 'running_steps:0.25@0'])
S(L('mom', 'Look, sweetie! I made you a banner!'),   # 21 crane up: the banner (GO LEO!!) is as long as the yard
  [P('mom', (17.0, -10.0), 'joy', [[0, 'present', 'joy', {'look': [4, -8, 4.4]}], [1.0, 'cheer', 'excited', {'look': [4, -8, 4.4]}]], rz=[4, -8], talk=True),
   P('leo', (4.0, -8.5), 'surprised', [[0, 'keep', 'surprised', {'look': [17, -10, 4.6]}], [0.9, 'keep', 'shocked', {'look': [19, -14, 8]}]], rz=[17, -10])],
  {'preset': 'CRANE_UP_REVEAL', 'at': [10.0, -12.0, 0], 'yaw': -100}, **YARD, sfx=['pop:0.35@0.3', 'fanfare:0.25@0.9'])
S(L('leo', "Mom, it's bigger than our house."),   # 22 PUNCH: Leo deadpan close, banner looming behind him
  [P('leo', (4.0, -8.5), 'deadpan', [[0, 'keep', 'deadpan', {'look': 'cam'}], [0.9, 'facepalm', 'embarrassed']], rz='cam', talk=True)],
  {'preset': 'LOW_WIDE_CLOSE', 'at': 'leo', 'yaw': -60}, **YARD, punch=True, sfx=['crickets:0.3@0.2'])
S(L(N, 'And on the porch, someone was watching every step.'),   # 23 long lens from the street onto Grandpa on the porch (compressed, warm)
  [P('grandpa', (31.5, -4.0), 'thinking', [[0, 'keep', 'thinking', {'look': [4, -9, 4.4]}], [1.4, 'keep', 'proud', {'look': [4, -9, 4.4]}]], sit=True, z=0.8, rz=[4, -9])],
  {'preset': 'FAR_LONG_LENS', 'at': [31.5, -4.0, 0], 'yaw': -90, 'scale': 0.7}, **YARD, sfx=['clock_tick:0.15@0'])

# ======================= CH 3: GRANDPA'S SECRET (pov_home, golden evening) =======================
HO = dict(set='pov_home', look='pov_warm')
SO_G, SO_L = (-3.6, -4.4), (1.6, -4.4)     # sofa seats: grandpa left, Leo right (facing +Y, window behind)
def sofa(face_g, act_g, face_l, act_l, **k):
    return [P('grandpa', SO_G, face_g, act_g, sit=True, z=0.3, rz=[SO_G[0]+2.5, SO_G[1]+6], look=[SO_L[0], SO_L[1]+6, 4.3]),
            P('leo', SO_L, face_l, act_l, sit=True, z=0.3, rz=[SO_L[0]-2.5, SO_L[1]+6], look=[SO_G[0], SO_G[1]+6, 4.3])]
S(L('grandpa', 'You run just like I used to.'),   # 24 WIDE room, golden sun behind them
  sofa('happy', [[0, 'talk', 'happy']], 'tired', [[0, 'keep', 'tired'], [1.0, 'keep', 'curious']]), C((8.5, 9.5, 7.5), (7.5, 8.6, 7.0), (-1.0, -4.4, 3.0), None, 20, 'wide'), **HO, chapter="Grandpa's Secret", music='warm')
S(L('leo', 'Slow?'),   # 25 Leo close: shrug
  sofa('happy', [[0, 'keep', 'happy']], 'grumpy', [[0, 'shrug', 'grumpy']], ), C((5.2, 2.4, 4.8), (4.8, 1.9, 4.8), (1.6, -4.4, 4.3), None, 22, 'med'), **HO, dur=1.4)
S(L('grandpa', 'The slowest on my whole team.'),   # 26 grandpa laughs at himself
  sofa('laugh', [[0, 'laugh', 'laugh']], 'surprised', [[0.3, 'keep', 'surprised']]), C((-0.2, 2.0, 4.8), (-0.8, 1.6, 4.8), (-3.6, -4.4, 4.3), None, 22, 'med'), **HO, sfx=['kid_laugh:0.1@0.2'])
S(L(N, 'Grandpa opened an old box. Inside was a gold medal.'),   # 27 insert top-down: the lid opens, the medal shines
  [P('grandpa', SO_G, 'proud', [[0, 'reach', 'proud', {'look': [-1, -1.6, 2.2]}]], sit=True, z=0.3, bg=True)],
  C((-1.2, -2.6, 9.0), (-1.05, -2.0, 5.4), (-1.0, -1.5, 2.0), (-1.0, -1.45, 2.1), 26, 'insert', roll=[0, 18]), medalBox=[-1.0, -1.6, 2.0, 0, 0.9], **HO, insert=True, sfx=['box_open:0.5@0.9', 'fanfare:0.2@1.5'])
S(L('leo', 'You won? But you were the slowest!'),   # 28 Leo gasps, grandpa holds up the medal
  sofa('proud', [[0, 'present', 'proud']], 'gasp', [[0, 'keep', 'gasp'], [0.9, 'point', 'starstruck', {'look': [SO_G[0], SO_G[1]-1, 3.8]}]]) , C((-1.6, 2.4, 5.2), (-0.6, 2.1, 5.2), (-1.0, -4.4, 4.3), None, 20, 'med'), **HO,
  medalBox=[-1.0, -1.6, 2.0, 0, True])
shots[-1]['chars'][0].update(prop='medal', propShow='always')
S(L('grandpa', 'My team had three fast kids. And me.'),   # 28b grandpa counts on his fingers, smiling
  sofa('happy', [[0, 'talk', 'happy'], [1.2, 'laugh', 'laugh']], 'curious', [[0, 'keep', 'curious'], [1.3, 'laugh', 'giggle']]), C((-5.0, 2.6, 5.6), (3.0, 2.6, 5.6), (-2.0, -4.4, 4.2), (0.0, -4.4, 4.2), 20, 'wide'), **HO,
  medalBox=[-1.0, -1.6, 2.0, 0, True])
shots[-1]['chars'][0].update(prop='medal', propShow='always')
S(L('grandpa', 'Every other team dropped the baton. We never did.'),   # 28c the medal close, catching the golden light
  [P('grandpa', SO_G, 'proud', [[0, 'present', 'proud', {'look': [SO_L[0], SO_L[1]+6, 4.3]}], [1.6, 'nod', 'proud']], sit=True, z=0.3, prop='medal', propShow='always', rz=[SO_G[0]+2.5, SO_G[1]+6])],
  {'preset': 'LOW_WIDE_CLOSE', 'at': 'grandpa', 'yaw': 200}, **HO, sfx=['fanfare:0.12@1.5'])
S(L('grandpa', "Races aren't won by legs, Leo. They're won by hands."),   # 29 ECU reveal on grandpa (the lesson)
  [P('grandpa', SO_G, 'determined', [[0, 'keep', 'determined', {'look': 'cam'}], [0.55*3.3, 'present', 'proud', {'look': 'cam'}]], sit=True, z=0.3, rz='cam', prop='medal', propShow='always')],
  {'preset': 'ECU_REVEAL', 'at': 'grandpa', 'yaw': 180}, **HO, sfx=['heartbeat:0.15@0'])
# standing practice in the middle of the room (rug at (-1,-1.5)): Leo in front facing the camera (+Y), grandpa behind him
PL, PG = (-1.0, 0.8), (-1.0, -3.2)
S(L(N, 'Fast kids lose relays all the time. They drop the baton.'),   # 30 grandpa drops the baton on purpose (demonstration), it bounces on the floor
  [P('grandpa', PG, 'thinking', [[0, 'keep', 'thinking', {'look': [-1, 2, 1]}], [0.6, 'reach', 'thinking', {'look': [-1, 2, 1]}]], rz='cam'),
   P('leo', PL, 'curious', [[0, 'keep', 'curious', {'look': [-1, -1, 1]}]], rz=[3, 8], bg=True)],
  C((15.0, 6.0, 8.0), (13.0, 4.5, 7.2), (-1.0, -1.2, 2.8), None, 18, 'wide'), **HO, batonDrop=[1.0, [-0.2, -1.6, 3.6], [0.4, -0.6], 30], sfx=['baton_drop:0.6@1.4', 'clang_wobble:0.3@1.4'])
S(L('grandpa', 'Never look back. Open your hand. Trust the one behind you.'),   # 31 Leo's hand opens behind him, grandpa places the baton
  [P('leo', PL, 'determined', [[0, 'keep', 'nervous', {'look': 'cam'}], [0.3*3.4, 'reach', 'determined', {'look': 'cam'}], [0.8*3.4, 'keep', 'proud', {'look': 'cam'}]], rz='cam', prop='baton', propAt=0.75*3.4),
   P('grandpa', PG, 'proud', [[0, 'talk', 'proud', {'look': [-1, 1.2, 3.2]}], [0.7*3.4, 'reach', 'proud', {'look': [-1, 1.2, 3.0]}]], prop='baton', propUntil=0.78*3.4, rz='cam')],
  C((6.5, 4.0, 4.6), (5.8, 3.4, 4.6), (-1.0, 0.0, 4.0), (-1.0, 0.2, 4.2), 26, 'med', lens1=34), **HO)
S(L(N, 'So they practised the handoff. Again. And again. With their eyes closed.'),   # 32 slow orbit around the two: handoff after handoff, Leo's eyes closed
  [P('leo', PL, 'sleepy', [[0, 'reach', 'sleepy'], [1.0, 'keep', 'sleepy'], [1.4, 'reach', 'sleepy'], [2.4, 'reach', 'happy']], rz='cam', prop='baton', propAt=1.0),
   P('grandpa', PG, 'happy', [[0, 'reach', 'happy', {'look': [-1, 1.2, 3]}], [1.2, 'reach', 'happy', {'look': [-1, 1.2, 3]}], [2.3, 'nod', 'proud', {'look': [-1, 1.2, 3]}]], rz='cam', prop='baton', propUntil=1.0)],
  C((5.5, 3.5, 6.5), (-6.5, 3.0, 6.5), (-1.0, -1.2, 3.2), None, 20, 'wide'), **HO, sfx=['clock_tick:0.2@0'])

# ======================= CH 3b: THE LAST PRACTICE (school_track, golden afternoon) =======================
PG2 = dict(set='school_track', look='pov_warm', hdr='kloppenheim_06_puresky')
# relay practice on the back straight (lane 4 = y +54.7), runners go WEST (-X); cameras from the infield (y ~ 40)
S(L(N, 'Day nine. The last practice.'),   # 33 far: the whole ground in gold, four kids practising
  [RUN('mia', A, 240, 300, 4.2, 'determined', prop='baton', propShow='always', bg=True), P('jake', LP(A, 305), 'neutral', [[0, 'keep', 'neutral', {'look': H(LP(A, 290))}]], bg=True),
   P('ash', LP(A, 200), 'tired', [[0, 'hips', 'tired']], bg=True), P('coach', (-10, 30), 'neutral', [[0, 'keep', 'neutral']], prop='clipboard', propShow='always', bg=True)],
  C((160, 36, 58), (118, 46, 36), (20, 52, 0), (0, 54, 2), 20, 'far', ease='inout', blur=True, noPace=True), **PG2, chapter='The Last Practice',
  overlays=[{'type': 'title', 'text': 'DAY 9', 't': 0.2, 'dur': 1.3, 'y': 0.25, 'size': 110}], music='tense')
J0 = LP(A, 322.0)
HO34, T34 = HANDOFF('mia', 'jake', A, 322.0, 2.2, t_r=0.6, drop=True, face_r='neutral')
S(L(N, "Jake's team dropped the baton once."),   # 34 Mia -> Jake: the baton hits the track
  HO34, C((J0[0]+8, J0[1]-15, 3.0), (J0[0]-4, J0[1]-15, 3.0), (J0[0]+8, J0[1], 3.0), (J0[0]-3, J0[1], 2.4), 22, 'med', ease='linear', noPace=True),
  **PG2, batonDrop=[T34, list(LP(A, 319.0))+[3.2], list(LP(A, 320.5)), 80], sfx=['running_steps:0.3@0', f'baton_drop:0.6@{T34+0.4:.2f}'])
A0 = LP(A, 196.0)
HO35, T35 = HANDOFF('ash', 'mia', A, 196.0, 1.6, t_r=0.3, d=0.6, drop=True, face_r='neutral')
S(L(N, 'Twice.'),   # 35 quick: Ash -> Mia, drop again (wide from the inside)
  HO35, C((A0[0]-6, A0[1]-18, 5.0), (A0[0]-5, A0[1]-17, 5.0), (A0[0]-4, A0[1], 2.4), None, 22, 'wide'), allowFloor=True, **PG2, dur=1.8,
  batonDrop=[T35, list(LP(A, 194.0))+[3.2], list(LP(A, 195.0)), 10], sfx=[f'baton_drop:0.6@{T35+0.35:.2f}', 'crowd_ooh:0.2@1.2'])
S(L('jake', 'Who is even holding it right?!'),   # 36 Jake rage, hands on his head, baton on the ground
  [P('jake', J0, 'furious', [[0, 'handshead', 'furious', {'look': 'cam'}], [1.0, 'shake', 'rage', {'look': 'cam'}]], rz='cam', talk=True)],
  {'preset': 'LOW_POWER_ORBIT', 'at': 'jake', 'yaw': 180}, batons=[[J0[0]+2.2, J0[1]+0.8, 70]], **PG2, sfx=['sad_trombone:0.25@1.1'])
L0 = LP(A, 494.0)
HO37, T37 = HANDOFF('jake', 'leo', A, 494.0, 3.0, t_r=0.7, d=0.75, vr=10.5)
S(L(N, 'Then the baton reached Leo. Clean. Perfect. Gone.'),   # 37 Jake -> Leo on the home straight: perfect handoff, Leo shoots off (low track side)
  HO37, C((L0[0]-12, L0[1]-9, 1.9), (L0[0]+14, L0[1]-9, 2.0), (L0[0]-6, L0[1], 3.3), (L0[0]+18, L0[1], 3.4), 20, 'med', ease='linear', noPace=True), **PG2,
  sfx=['running_steps:0.4@0', f'whoosh:0.35@{T37:.2f}'])
S(L(N, "For the first time, Jake didn't laugh."),   # 38 Jake stops, watches Leo go: surprised -> respect
  [P('jake', LP(A, 494.0+10.5*0.75-3.0), 'surprised', [[0, 'keep', 'surprised', {'look': [L0[0]+40, L0[1], 4.4]}], [1.0, 'keep', 'thinking', {'look': [L0[0]+50, L0[1], 4.4]}]], rz=[L0[0]+40, L0[1]-3])],
  C((-38.0, -58.5, 4.4), (-40.0, -57.8, 4.4), (-52.0, -54.7, 4.3), None, 26, 'med', lens1=34), **PG2)
S(L(N, "What's harder? Being fast, or being trusted? Tell me below."),   # 39 mid-video question over a golden wide, Leo far away running
  [RUN('leo', A, 536, 572, 3.2, 'happy', prop='baton', propShow='always', bg=True, poseEnd='idle'), P('jake', L0, 'thinking', [[0, 'keep', 'thinking']], bg=True)],
  C((-30, -10, 22), (0, -6, 26), (20, -55, 2), (34, -55, 2), 20, 'far', ease='inout'), allowFloor=True, **PG2,
  overlays=[{'type': 'title', 'text': 'FAST or TRUSTED?|comment below', 't': 0.3, 'dur': 3.0, 'y': 0.2, 'size': 96}])

NI = dict(set='pov_home', look='pov_warm', night=True)
S(L(N, "The night before Sports Day, Leo couldn't sleep."),   # 39b kitchen corner, Leo alone at the window with the baton (warm lamp)
  [P('leo', (6.4, -6.6), 'worried', [[0, 'keep', 'worried', {'look': [6.4, -12, 6]}], [1.5, 'sigh', 'sad', {'look': [6.4, -12, 5]}]], rz=[6.4, -12], back=False, prop='baton', propShow='always')],
  {'preset': 'WIDE_ROOM', 'at': [6.4, -6.6, 0], 'yaw': 180}, **NI, chapter='The Night Before', music='warm', sfx=['clock_tick:0.3@0'], pad=0.6)
S(L('leo', 'Grandpa? What if I let them down?'),   # 39c grandpa comes in; Leo turns to him
  [P('leo', (6.4, -6.6), 'sad', [[0, 'keep', 'sad', {'look': [1.0, -2.0, 4.6]}]], rz=[1.0, -2.0], prop='baton', propShow='always'),
   P('grandpa', (-2.0, 1.0), 'calm', [[0, 'keep', 'calm', {'look': [6.4, -6.6, 4.4]}]], to=[2.0, -2.2], toDur=1.6, pose='walk', poseEnd='idle', rz=[6.4, -6.6])],
  {'preset': 'ARC_MEDIUM', 'at': [4.2, -4.4, 0], 'yaw': 150}, **NI)
S(L('grandpa', 'Nobody remembers who was fastest. They remember who they could count on.'),   # 39d ECU grandpa, hand on Leo's shoulder
  [P('grandpa', (2.0, -2.2), 'calm', [[0, 'keep', 'calm', {'look': [6.4, -6.6, 4.4]}], [1.6, 'nod', 'proud', {'look': [6.4, -6.6, 4.4]}]], rz=[6.4, -6.6]),
   P('leo', (6.4, -6.6), 'teary', [[0, 'keep', 'teary', {'look': [2.0, -2.2, 4.6]}], [2.6, 'keep', 'determined', {'look': [2.0, -2.2, 4.6]}]], rz=[2.0, -2.2], prop='baton', propShow='always', bg=True)],
  C((6.6, 0.2, 5.0), (6.2, -0.1, 5.0), (2.0, -2.2, 4.9), None, 26, 'close', fstop=2.8), **NI, pad=0.8)

# ======================= CH 4: SPORTS DAY (school_track + sportsday, bright sun) (ONER D) =======================
S(L(N, 'Sports Day.'),   # 40 aerial orbit over the full stadium
  crowd(-60, 60, (0, 1, 2, 3), SKIP) + fam_stand(bg=True),
  C((-125, -150, 88), (125, -150, 82), (-10, -25, 0), (10, -25, 0), 20, 'far', ease='inout', noPace=True), **SD, chapter='Sports Day', music='race', sfx=['crowd_stadium:0.5@0', 'crowd_cheer:0.4@0'])
S(L(N, 'The whole town came to watch.'),   # 41 parallax slide along the cheering stands
  crowd(-40, 10, (0, 1, 2), SKIP) + fam_stand(),
  C((-30, -60, 5.0), (-2, -60, 5.0), (-28, -82, 6.0), (-4, -82, 6.0), 20, 'wide', ease='inout'), **SD, sfx=['crowd_cheer:0.5@0', 'applause:0.3@0.6'])
S(L('mom', "Go, Leo! That's my son!"),   # 42 PUNCH: mom's banner covers Vex's whole view (Vex deadpan)
  fam_stand('excited', 'happy', 'excited', act_m=[[0, 'cheer', 'excited', {'look': [10, -55, 3.5]}]], vex=False) + [P('vex', VEX, 'deadpan', [[0, 'keep', 'bored'], [1.0, 'keep', 'deadpan', {'look': 'cam'}]], z=R1Z, rz=[VEX[0], -40])],
  C((MOM[0]+3.5, -64.0, 7.4), (MOM[0]+3.0, -65.2, 7.3), (MOM[0]+2.4, R0Y-2.5, 6.6), None, 22, 'med'), **SD, punch=True, sfx=['crowd_cheer:0.4@0', 'cartoon_gulp:0.35@1.2'])
TALK = dict(set='school_track', look='pov_sun', sportsday=True, board=IMG+'/board_blank.png', hdr='kloofendal_48d_partly_cloudy_puresky')
# pre-race on the home straight near the finish: 7A at y -58 (lanes 5) facing north, 7B at y -47 facing south
TA = {'leo': (12.0, -58.5), 'jake': (16.0, -58.5), 'mia': (20.0, -58.5), 'ash': (24.0, -58.5)}
TB = {'blake': (14.0, -46.5), 'rd': (18.0, -46.5), 'rc': (22.0, -46.5), 'rb': (26.0, -46.5)}
def teamA(faces=None, acts=None, bg=()):
    return [P(i, xy, (faces or {}).get(i, 'nervous'), (acts or {}).get(i, [[0, 'keep', (faces or {}).get(i, 'nervous'), {'look': [xy[0], -46.5, 4.6]}]]), rz=[xy[0]+1, -40], look=[xy[0], -46.5, 4.6], bg=i in bg) for i, xy in TA.items()]
def teamB(faces=None, acts=None, bg=()):
    return [P(i, xy, (faces or {}).get(i, 'smug'), (acts or {}).get(i, [[0, 'cross', (faces or {}).get(i, 'smug'), {'look': [xy[0], -58.5, 4.6]}]]), rz=[xy[0]-1, -70], look=[xy[0], -58.5, 4.6], bg=i in bg) for i, xy in TB.items()]
S(L(N, 'And there they were. Class Seven B. Undefeated for three years.'),   # 43 7B walks in, slow, in red, camera leads them (low)
  [P(i, (xy[0]-26, -47.5+(k % 2)*0.6), 'smug', [[0, 'keep', 'smug'], [1.4+0.2*k, 'cross' if k % 2 else 'keep', 'smug']], to=[xy[0]-6, -47.5], toDur=3.0, pose='walk', ease='out', _fit=True) for k, (i, xy) in enumerate(TB.items())],
  C((-2, -30.0, 2.6), (10, -30.0, 2.8), (-10, -47, 4.0), (6, -47, 4.0), 22, 'wide', ease='linear', noPace=True), **TALK, sfx=['footsteps_concrete:0.3@0', 'heartbeat:0.3@0.4'], tags=True,
  chars_tag={'blake': {'name': 'Blake', 'role': 'Captain 7B'}})
S(L('blake', "Nice team. Who's the last guy, your mascot?"),   # 44 Blake points at Leo (OTS of Leo)
  teamB(acts={'blake': [[0, 'keep', 'smug', {'look': H(TA['jake'], 4.6)}], [0.9, 'point', 'troll', {'look': H(TA['leo'], 4.2)}]], 'rd': [[0.8, 'laugh', 'laugh']]}, bg=('rc', 'rb')) + teamA(bg=('mia', 'ash', 'jake')),
  C((8.0, -67.0, 5.8), (8.6, -66.0, 5.7), (14.0, -46.5, 4.3), None, 24, 'med'), **TALK, sfx=['kid_laugh:0.2@1.2'])
S(L('jake', "He's our anchor."),   # 45 the twist: Jake steps in front of Leo (low, hero)
  teamA(faces={'jake': 'determined', 'leo': 'surprised'}, acts={'jake': [[0, 'keep', 'determined', {'look': H(TB['blake'], 4.6)}], [0.3, 'point', 'determined', {'look': H(TA['leo'], 4.2)}]], 'leo': [[0, 'keep', 'surprised', {'look': H(TA['jake'], 4.4)}]]}, bg=('mia', 'ash')),
  {'preset': 'LOW_WIDE_CLOSE', 'at': 'jake', 'yaw': 200}, **TALK, sfx=['record_scratch:0.25@0'])
S(L('leo', 'Me? Anchor runs last. Everyone will see if I lose.'),   # 46 Leo panics (close)
  [P('leo', TA['leo'], 'panic', [[0, 'keep', 'shocked', {'look': H(TA['jake'])}], [1.0, 'handshead', 'panic', {'look': H(TA['jake'])}]], rz=[14, -50], look=H(TA['jake']))],
  {'preset': 'MEDIUM_PUSH', 'at': 'leo', 'yaw': 200, 'scale': 0.75}, **TALK)
S(L('jake', "You never drop it. That's why."),   # 47 Jake hands Leo the baton
  [P('jake', TA['jake'], 'proud', [[0, 'present', 'proud', {'look': H(TA['leo'])}], [1.0, 'nod', 'proud', {'look': H(TA['leo'])}]], rz=[10, -55], prop='baton', propUntil=0.9),
   P('leo', TA['leo'], 'surprised', [[0, 'reach', 'surprised', {'look': H(TA['jake'])}], [1.0, 'keep', 'determined', {'look': H(TA['jake'])}]], rz=[18, -55], prop='baton', propAt=0.9)],
  {'preset': 'WIDE_GROUP_DOLLY', 'at': [14.0, -58.5, 0], 'yaw': 180}, **TALK)
ST = LP(A, 0.0); STB = LP(B, 0.0)
S(L('coach', 'On your marks. Get set.'),   # 48 start line: Ash + 7B's first runner crouch, the coach with his flag; stands hold their breath
  [P('ash', (ST[0]-0.5, ST[1]), 'determined', [[0, 'keep', 'determined', {'look': [60, ST[1], 3]}], [0.6, 'hold', 'determined', {'look': [60, ST[1], 3]}]], rz=[60, ST[1]], prop='baton', propShow='always'),
   P('rb', (STB[0]-0.5, STB[1]), 'determined', [[0, 'keep', 'smug', {'look': [60, STB[1], 3]}], [0.6, 'hold', 'determined', {'look': [60, STB[1], 3]}]], rz=[60, STB[1]], prop='baton', propShow='always'),
   P('coach', (FIN+6, -36.5), 'determined', [[0, 'armsup', 'determined', {'look': [FIN, -52, 3]}]], rz=[FIN, -52], talk=True)],
  {'preset': 'LOW_TRACK_SIDE', 'at': [FIN+1, -52.0, 0], 'yaw': 270}, **TALK, sfx=['crowd_ooh:0.2@0', 'heartbeat:0.45@0.3'], pad=0.5)
S(L(N, ''),   # 49 WHISTLE: they explode off the line (crane up to the aerial)
  [RUN('ash', A, 0, 26, 1.9, 'determined', prop='baton', propShow='always'), RUN('rb', B, 0, 31, 1.9, 'determined', prop='baton', propShow='always'),
   P('coach', (FIN+6, -36.5), 'excited', [[0, 'point', 'excited', {'look': [60, -52, 3]}]], rz=[FIN, -52])] + crowd(-10, 40, (0, 1), SKIP),
  C((FIN-7, -61, 2.6), (FIN-6, -88, 26), (FIN+4, -52, 3), (FIN+30, -40, 2), 20, 'wide', ease='inout', blur=True, noPace=True), **TALK, dur=1.9,
  sfx=['whistle_blow:0.8@0', 'crowd_cheer:0.6@0.15', 'running_steps:0.4@0.1'])
S(L(N, 'Seven B flew ahead. Of course they did.'),   # 50 aerial over the east curve: 7B pulls away (high, both lanes readable)
  [RUN('ash', A, 30, 30+11.5*3.0, 3.0, 'determined', prop='baton', propShow='always'), RUN('rb', B, 38, 38+13.6*3.0, 3.0, 'smug', prop='baton', propShow='always')],
  C((70, -95, 34), (125, -45, 30), (72, -30, 2), (98, 8, 2), 24, 'far', ease='linear', noPace=True), **TALK)
E1 = LP(A, 196.0)
HO51, T51 = HANDOFF('ash', 'mia', A, 196.0, 2.4, t_r=0.5, d=0.7)
S(L(N, 'Ash to Mia. Clean.'),   # 51 exchange 1 (east end of the back straight), side view from the infield
  HO51, C((E1[0]+3, E1[1]-15, 3.0), (E1[0]-12, E1[1]-15, 3.0), (E1[0]+3, E1[1], 3.4), (E1[0]-12, E1[1], 3.4), 22, 'med', ease='linear', noPace=True), **TALK,
  sfx=['running_steps:0.4@0', f'crowd_cheer:0.3@{T51:.2f}'])
E2B = LP(B, sB(322.0))
HO52, T52 = HANDOFF('rc', 'rd', B, sB(322.0), 2.2, t_r=0.3, d=1.2, vr=7.0, look_back=True, drop=True)
S(L(N, "Then Seven B's runner looked back."),   # 52 7B's exchange: the receiver turns his head BACK (the mistake grandpa warned about)
  HO52, C((E2B[0]+14, E2B[1]-14, 3.2), (E2B[0]+2, E2B[1]-14, 3.2), (E2B[0]+10, E2B[1], 3.6), (E2B[0]-1, E2B[1], 3.6), 22, 'med', ease='linear', noPace=True), **TALK)
S(L(N, 'And their baton hit the track.'),   # 53 slow-mo insert: the baton bounces, the crowd gasps
  [P('rd', (E2B[0]-6.0, E2B[1]), 'panic', [[0, 'keep', 'panic', {'look': [E2B[0], E2B[1], 0.2]}], [0.8, 'handshead', 'panic', {'look': [E2B[0], E2B[1], 0.2]}]], rz=[E2B[0]-12, E2B[1]], bg=True)],
  C((E2B[0]+2.5, E2B[1]-5.0, 1.0), (E2B[0]+1.8, E2B[1]-4.6, 1.0), (E2B[0], E2B[1], 0.6), None, 30, 'insert', fstop=2.8), **TALK, insert=True, slow=0.5,
  batonDrop=[0.05, [E2B[0]+0.5, E2B[1], 3.0], [E2B[0], E2B[1]+0.4], 15], sfx=['baton_drop:0.7@0.4', 'crowd_gasp:0.5@0.45'])
E3 = LP(A, 494.0)
S(L(N, 'Mia to Jake. Seven B was still ahead. But closer.'),   # 54 west curve: Jake (lane 4) chases 7B's runner (lane 3), wide from the infield
  [RUN('jake', A, 380, 380+12.8*3.0, 3.0, 'determined', prop='baton', propShow='always'), RUN('rd', B, sB(388), sB(388)+12.0*3.0, 3.0, 'worried', prop='baton', propShow='always')],
  C((-132, 4, 8), (-128, -40, 6), (-104, 18, 3), (-96, -40, 3), 22, 'wide', ease='linear', noPace=True), allowFloor=True, **TALK, sfx=['running_steps:0.4@0', 'crowd_cheer:0.4@0'])
S(L(N, 'Leo stood in the zone. The whole school was screaming.'),   # 54b Leo waits in the exchange zone, looking forward, crowd a blur behind
  [P('leo', E3, 'nervous', [[0, 'keep', 'nervous', {'look': [E3[0]+30, E3[1], 4.4]}], [1.6, 'keep', 'determined', {'look': [E3[0]+30, E3[1], 4.4]}]], rz=[E3[0]+30, E3[1]-4]),
   P('blake', LP(B, sB(494)), 'smug', [[0, 'keep', 'smug', {'look': H(E3)}]], rz=[E3[0]+30, E3[1]+4], bg=True)],
  {'preset': 'PUSH_ZOOM', 'at': 'leo', 'yaw': -60}, **TALK, sfx=['crowd_stadium:0.6@0', 'heartbeat:0.4@0.8'])
S(L('jake', 'Leo! Open your hand!'),   # 55 Jake close, running, shouting (track side)
  [RUN('jake', A, 466, 466+12.8*1.6, 1.6, 'determined', prop='baton', propShow='always', act=[[0, 'keep', 'determined'], [0.2, 'keep', 'excited']], talk=True)],
  TRK(A, 466, 12.8, 1.6, side=-9.5, h=4.2, ahead=4, lens=22, size='close'), **TALK)
HO56, T56 = HANDOFF('jake', 'leo', A, 494.0, 3.4, t_r=1.0, d=0.85, vr=9.5)
S(L(N, "Leo didn't look back. He trusted the hand behind him."),   # 56 THE handoff: Leo looks forward, hand open behind, Jake slaps the baton in (slow-mo, low)
  HO56, C((E3[0]-6, E3[1]-9.5, 3.0), (E3[0]+10, E3[1]-9.5, 3.0), (E3[0]-6, E3[1], 3.4), (E3[0]+12, E3[1], 3.4), 24, 'med', ease='linear', noPace=True), **TALK,
  sfx=['heartbeat:0.5@0', f'slow_mo_whoosh:0.4@{T56:.2f}'])
s57 = 494.0+9.5*(3.4-1.0)
S(L(N, 'And Leo ran.'),   # 57 wide-to-close: Leo bursts down the home straight
  [RUN('leo', A, s57, s57+12.6*1.5, 1.5, 'determined', prop='baton', propShow='always'), RUN('blake', B, sB(s57)+6, sB(s57)+6+13.4*1.5, 1.5, 'angry', prop='baton', propShow='always', bg=True)],
  TRK(A, s57, 12.6, 1.5, side=-14.0, h=6.5, ahead=10, lens=20, size='wide'), **TALK, dur=1.8, sfx=['crowd_cheer:0.6@0', 'running_steps:0.5@0'])
s58 = s57+12.6*1.8
S(L(N, 'The slowest kid in school was in front.'),   # 58 from the stands: Leo nearest, Blake behind on the inside
  [RUN('leo', A, s58, s58+12.6*2.4, 2.4, 'determined', prop='baton', propShow='always'), RUN('blake', B, sB(s58)-4, sB(s58)-4+13.4*2.4, 2.4, 'angry', prop='baton', propShow='always')] + crowd(-50, -30, (0,), SKIP, n=5),
  TRK(A, s58, 12.6, 2.4, side=-20.0, h=9.0, ahead=8, lens=22, size='wide', lead=-14), allowFloor=True, **TALK, sfx=['crowd_cheer:0.6@0'])
S(L(N, 'His legs were burning.'),   # 58b low tracking shot on the legs/feet (Leo's lane), the lane lines flying past
  [RUN('leo', A, s58+12.6*2.4, s58+12.6*4.4, 2.0, 'tired', prop='baton', propShow='always', act=[[0, 'keep', 'tired'], [1.0, 'keep', 'determined']])],
  TRK(A, s58+12.6*2.4, 12.6, 2.0, side=-4.5, h=1.2, ahead=2, lens=20, size='close'), **TALK, sfx=['breathing_heavy:0.6@0', 'running_steps:0.6@0'])
s58 = s58+12.6*2.0
s59 = s58+12.6*2.4
S(L(N, "But Seven B's anchor was the fastest kid in school."),   # 59 Blake close, closing in (track side, inside)
  [RUN('blake', B, sB(s59)-4, sB(s59)-4+13.6*2.6, 2.6, 'angry', prop='baton', propShow='always', act=[[0, 'keep', 'angry'], [1.2, 'keep', 'furious']]), RUN('leo', A, s59, s59+12.6*2.6, 2.6, 'determined', prop='baton', propShow='always', bg=True)],
  TRK(B, sB(s59)-4, 13.6, 2.6, side=7.0, h=3.0, ahead=6, lens=24, size='med'), **TALK, sfx=['heartbeat:0.5@0', 'running_steps:0.5@0'])
S(L('sam', 'Run, Leo, run!'),   # 60 Sam in the stands, both fists up
  fam_stand('worried', 'worried', 'furious', act_s=[[0, 'cheer', 'furious', {'look': [20, -55, 3.5]}]], vex=False, banner=False),
  C((SAM[0]+4, -62, 4.6), (SAM[0]+1, -62.5, 4.8), (SAM[0]-2, R0Y-2, 6.4), None, 18, 'wide'), **TALK, sfx=['crowd_cheer:0.5@0'])
S(L('grandpa', "Don't look back. Don't look back."),   # 61 Grandpa clutches the medal, whispering
  [P('grandpa', GPA, 'nervous', [[0, 'hold', 'nervous', {'look': 'cam'}], [1.0, 'keep', 'worried', {'look': [24, -55, 6.0]}]], z=R0Z, prop='medal', propShow='always', rz='cam')],
  C((GPA[0]+1.8, R0Y+6.8, R0Z+4.6), (GPA[0]+1.2, R0Y+6.0, R0Z+4.6), (GPA[0], R0Y, R0Z+4.6), None, 32, 'close', fstop=2.8, still=True), **TALK, sfx=['heartbeat:0.6@0'])
FX_ = FIN
S(L(N, 'Ten meters. Five.'),   # 62 head-on from beyond the finish: both runners coming straight at us
  [RUN('leo', A, SA-18, SA-4, 1.4, 'determined', prop='baton', propShow='always'), RUN('blake', B, SB-17, SB-3, 1.4, 'furious', prop='baton', propShow='always')],
  C((FX_+28, -52.5, 4.0), (FX_+26, -52.5, 4.0), (FX_-6, -52.5, 3.6), None, 26, 'med', ease='linear', noPace=True), allowFloor=True, **TALK, sfx=['heartbeat:0.7@0'])
S(L(N, 'They hit the line together.'),   # 63 top-down on the finish line, white flash + freeze
  [RUN('leo', A, SA-4, SA+6, 1.0, 'determined', prop='baton', propShow='always'), RUN('blake', B, SB-3, SB+7, 1.0, 'furious', prop='baton', propShow='always')],
  C((FX_+0.5, -52.6, 26), (FX_+0.5, -52.6, 24), (FX_, -52.6, 0), None, 22, 'wide', ease='linear', noPace=True, roll=[0, 0]), allowFloor=True, **TALK, dur=1.6,
  fx=[{'type': 'flash', 't': 0.55}], freeze={'t': 0.6, 'dur': 0.7, 'label': 'PHOTO FINISH', 'cx': 960, 'cy': 540, 'r': 0}, sfx=['camera_shutter:0.6@0.55', 'crowd_gasp:0.5@0.6'])

# ======================= CH 5: BY ONE HAND (ONER E) =======================
S(L(N, 'Nobody breathed.'),   # 64 the stands frozen, silence (wide)
  stands_still(-50, 20, (0, 1, 2), SKIP) + fam_stand('worried', 'worried', 'worried', [[0, 'tremble', 'worried'], [1.0, 'keep', 'nervous']], [[0, 'hold', 'worried'], [1.0, 'keep', 'nervous']], [[0, 'tremble', 'worried'], [0.9, 'handshead', 'nervous']], vex=False, banner=False, medal=True),
  C((-14, -60, 5.0), (-14, -61.5, 5.4), (-14, -84, 6.0), None, 18, 'wide', still=True), **TALK, chapter='By One Hand', music='none', silence=True, sfx=['heartbeat:0.6@0'])
S(L(N, 'Then the scoreboard flashed.'),   # 65 the scoreboard across the field (long lens from the stands)
  [], C((-24, -70, 9), (-24, -68, 9.4), (-24, 96, 24), None, 50, 'far'), **TALK, sfx=['alarm_beep:0.4@1.0'], boardFlash=[1.1, IMG+'/board_7a.png'])
S(L(N, 'Seven A. By one hand.'),   # 66 insert: '1st 7A' + the photo-finish picture (hands)
  [], C((-24, 60, 22), (-24, 66, 23), (-24, 96, 24), None, 32, 'insert'), **dict(TALK, board=IMG+'/board_7a.png'), insert=True, sfx=['fanfare:0.5@0.1'])
S(L('sam', 'He did it! He did it!'),   # 67 the stands erupt (Sam jumps, Mom waves the banner, Vex finally smiles)
  crowd(-40, 10, (0, 1, 2), SKIP, act='cheer', face='joy') + fam_stand('joy', 'joy', 'joy', [[0, 'cheer', 'joy']], [[0, 'armsup', 'joy']], [[0, 'jump', 'joy'], [0.6, 'cheer', 'joy']]),
  C((-4, -63, 4.4), (-10, -63, 5.0), (-10, -82, 6.4), (-12, -82, 6.4), 18, 'wide'), **TALK, music='win', sfx=['crowd_cheer:0.9@0', 'applause:0.6@0.2'])
FIN_A = LP(A, 30.0)
S(L('jake', 'Told you. You never drop it.'),   # 68 past the finish: Jake reaches Leo first, the team piles in
  [P('leo', (FIN_A[0], FIN_A[1]), 'tired', [[0, 'keep', 'tired', {'look': H((FIN_A[0]-6, FIN_A[1]))}], [1.0, 'laugh', 'joy', {'look': H((FIN_A[0]-6, FIN_A[1]))}]], rz=[FIN_A[0]-6, FIN_A[1]-3], prop='baton', propShow='always'),
   P('jake', (FIN_A[0]-12, FIN_A[1]+1), 'joy', [[0, 'keep', 'joy', {'look': H(FIN_A)}], [1.0, 'clap', 'proud', {'look': H(FIN_A)}]], to=[FIN_A[0]-3.4, FIN_A[1]], toDur=1.0, pose='run', poseEnd='idle', talk=True),
   P('mia', (FIN_A[0]-14, FIN_A[1]-4), 'joy', [[0, 'cheer', 'joy']], to=[FIN_A[0]-1.0, FIN_A[1]-3.6], toDur=1.3, pose='run', poseEnd='idle', bg=True),
   P('ash', (FIN_A[0]-15, FIN_A[1]+4), 'joy', [[0, 'fistpump', 'joy']], to=[FIN_A[0]+0.2, FIN_A[1]+3.4], toDur=1.4, pose='run', poseEnd='idle', bg=True)],
  {'preset': 'ARC_MEDIUM', 'at': [FIN_A[0]-1.5, FIN_A[1], 0], 'yaw': 170}, **TALK, sfx=['crowd_cheer:0.5@0'])
S(L(N, 'In the stands, Grandpa held up a medal from nineteen seventy one.'),   # 69 Grandpa lifts his medal high, low angle with the sky
  [P('grandpa', GPA, 'proud', [[0, 'keep', 'teary', {'look': [20, -55, 3.5]}], [0.8, 'armsup', 'proud', {'look': [20, -55, 6]}]], z=R0Z, prop='medal', propShow='always', rz=[GPA[0], -40]),
   P('mom', MOM, 'joy', [[0, 'cheer', 'joy'], [1.2, 'jump', 'excited']], z=R0Z, bg=True, rz=[MOM[0], -40]), P('sam', SAM, 'joy', [[0, 'clap', 'joy'], [1.1, 'cheer', 'excited']], z=R0Z, bg=True, rz=[SAM[0], -40])],
  {'preset': 'LOW_POWER_ORBIT', 'at': [GPA[0], GPA[1], R0Z], 'yaw': 180}, **TALK, sfx=['fanfare:0.3@0.8'])
S(L('mom', "That's my son! That's my son!"),   # 70 mom waves the banner (the strangers behind her duck)
  fam_stand('joy', 'proud', 'joy', [[0, 'cheer', 'joy'], [0.8, 'jump', 'excited']], vex=True) + crowd(-26, -8, (1, 2), SKIP, act='cower', face='surprised', n=6),
  C((MOM[0]+8, -50, 9), (MOM[0]+2.5, R0Y+8.5, R0Z+4.4), (MOM[0], R0Y, R0Z+3.5), (MOM[0], R0Y, R0Z+4.6), 22, 'wide', lens1=30), **TALK, sfx=['crowd_cheer:0.5@0', 'kid_laugh:0.2@0.8'])
BK = (FIN_A[0]+4.0, FIN_A[1]+7.0)
S(L('blake', 'Hey. Nice hands, anchor.'),   # 70b Blake walks up and offers his hand (callback to 'mascot')
  [P('blake', (BK[0]+6, BK[1]+2), 'calm', [[0, 'keep', 'calm', {'look': H(FIN_A)}], [1.0, 'present', 'happy', {'look': H(FIN_A)}]], to=list(BK), toDur=1.0, pose='walk', poseEnd='idle', talk=True),
   P('leo', FIN_A, 'surprised', [[0, 'keep', 'surprised', {'look': H(BK)}]], rz=[BK[0], BK[1]], prop='baton', propShow='always')],
  C((71.0, -57.0, 4.8), (70.0, -57.6, 4.8), (62.0, -51.2, 4.2), None, 24, 'med'), **TALK)
S(L('leo', 'Thanks. Nice running, captain.'),   # 70c they shake hands, Leo smiles (first proud smile of the film)
  [P('leo', FIN_A, 'proud', [[0, 'reach', 'shy', {'look': H(BK)}], [1.0, 'keep', 'proud', {'look': H(BK)}]], rz=[BK[0], BK[1]], prop='baton', propShow='always'),
   P('blake', BK, 'happy', [[0, 'reach', 'happy', {'look': H(FIN_A)}], [1.0, 'nod', 'happy', {'look': H(FIN_A)}]], rz=[FIN_A[0], FIN_A[1]])],
  {'preset': 'LOW_WIDE_CLOSE', 'at': 'leo', 'yaw': -140}, **TALK, sfx=['applause:0.4@0.6'])
TEAM_END = [P('leo', (18.0, -58.0), 'joy', [[0, 'cheer', 'joy']], rz='cam', prop='baton', propShow='always'), P('jake', (14.6, -58.0), 'proud', [[0, 'clap', 'proud', {'look': H((18, -58))}]], rz='cam'),
            P('mia', (21.4, -58.0), 'joy', [[0.2, 'cheer', 'joy']], rz='cam'), P('ash', (24.8, -58.0), 'laugh', [[0.1, 'fistpump', 'laugh']], rz='cam'),
            P('coach', (11.0, -60.5), 'proud', [[0, 'clap', 'proud']], rz='cam', bg=True)]
S(L(N, 'Leo was still the slowest kid on the team.'),   # 71 the team around Leo (wide, low, the stands cheering behind)
  TEAM_END + crowd(-4, 22, (0, 1), SKIP, n=10), {'preset': 'WIDE_LOW_HERO', 'at': [19, -58, 0], 'yaw': 180}, **TALK, sfx=['crowd_cheer:0.4@0'])
S(L(N, 'He was just the one everybody trusted.'),   # 72 ending: pull back and up off Leo's face to the whole stadium
  TEAM_END + crowd(-60, 18, (0, 1, 2, 3), SKIP) + fam_stand('joy', 'proud', 'joy', banner=True, medal=True),
  {'preset': 'PULL_BACK_REVEAL', 'at': 'leo', 'yaw': 180, 'scale': 1.6}, **TALK, sfx=['crowd_cheer:0.4@0'])
S(L(N, 'Were you ever picked last? Tell me your story in the comments.'),   # 73 CTA over the aerial (continues the climb)
  TEAM_END + crowd(-60, 18, (0, 1, 2, 3), SKIP),
  C((40, 10, 46), (-40, 30, 70), (18, -58, 2), (0, -50, 0), 20, 'far', ease='inout', noPace=True), allowFloor=True, **TALK,
  overlays=[{'type': 'title', 'text': 'WERE YOU EVER|PICKED LAST?', 't': 0.4, 'dur': 4.0, 'y': 0.3, 'size': 110}], sfx=['crowd_cheer:0.3@0'])


# ---------------- Dec 17 v2: LEO NARRATES (first person, one free Kokoro voice) ----------------
# user: 'ek hi narrator ho, Leo khud, baqi saare scene wo bataye, visuals se scene samajh aayen' -> no character lip-sync at all
NARR = ["Sports Day. Last lap. Everybody was watching me.", "The slowest kid in the whole school.", "Ten days ago, nobody wanted me on the team.",
 "Every year at Sports Day, I finished last.", "Coach made Jake captain. He had to pick three runners.", "Jake picked fast. Ash. Then Mia.",
 "Then there was one spot left. And one kid. Me.", "Jake asked if they could just run with three.", "",
 "Coach said no. Four runners. I was on Jake's team.", "Jake said, great. Then we already lost.", "I didn't say a word. I just wanted to disappear.",
 "Sports Day was in ten days.", "Day one. Six in the morning.", "My best friend Sam showed up as my coach.", "Sam had a bike, a whistle, and zero plan.",
 "He kept yelling faster. I got slower.", "I looked back at Sam, and forgot to look forward.", "", "Sam's new rule. Eyes on the road.",
 "Day two. I tripped over my own shoelace.", "Sam said that wasn't even a real obstacle.", "Day four. I was still slow. But now I had fans.",
 "My mom made me a banner.", "It was bigger than our house.", "And on the porch, someone was watching every step.",
 "Grandpa said I ran just like he used to.", "Slow?", "The slowest on his whole team.", "Then Grandpa opened an old box. Inside was a gold medal.",
 "He won? But he was the slowest!", "His team had three fast kids. And him.", "Every other team dropped the baton. His team never did.",
 "Races aren't won by legs, he said. They're won by hands.", "Fast kids lose relays all the time. They drop the baton.",
 "Never look back. Open your hand. Trust the one behind you.", "So we practised the handoff. Again. And again. With my eyes closed.",
 "Day nine. The last practice.", "Jake's team dropped the baton once.", "Twice.", "Jake could not believe it.",
 "Then the baton reached me. Clean. Perfect. Gone.", "For the first time, Jake didn't laugh.", "What's harder? Being fast, or being trusted? Tell me below.",
 "The night before Sports Day, I couldn't sleep.", "What if I let them down?", "Grandpa said, nobody remembers who was fastest. They remember who they could count on.",
 "Sports Day.", "The whole town came to watch.", "And my mom brought the banner. Again.", "And there they were. Class Seven B. Undefeated for three years.",
 "Their captain, Blake, called me their mascot.", "Then Jake said I was our anchor.", "Me? The anchor runs last. Everyone would see me lose.",
 "Jake said, you never drop it. That's why.", "On your marks. Get set.", "", "Seven B flew ahead. Of course they did.", "Ash to Mia. Clean.",
 "Then Seven B's runner looked back.", "And their baton hit the track.", "Mia to Jake. Seven B was still ahead. But closer.",
 "I stood in the zone. The whole school was screaming.", "I heard Jake behind me. Open your hand!", "I didn't look back. I trusted the hand behind me.",
 "And I ran.", "The slowest kid in school was in front.", "My legs were burning.", "But Seven B's anchor was the fastest kid in school.",
 "Sam was screaming my name.", "Grandpa whispered, don't look back.", "Ten meters. Five.", "We hit the line together.", "Nobody breathed.",
 "Then the scoreboard flashed.", "Seven A. By one hand.", "Sam went crazy.", "Jake said, told you. You never drop it.",
 "In the stands, Grandpa held up his medal from nineteen seventy one.", "And Mom kept yelling, that's my son!", "Blake came over. Nice hands, anchor.",
 "Thanks, I said. Nice running, captain.", "I'm still the slowest kid on the team.", "I'm just the one everybody trusts.",
 "Were you ever picked last? Tell me your story in the comments."]
assert len(NARR) == len(shots), (len(NARR), len(shots))
for _i, _s in enumerate(shots):
    if _s['line'] or NARR[_i]: _s['line'] = NARR[_i]; _s['_who'] = 'narrator'
    for _c in _s['chars']: _c.pop('talk', None)
VOICE['narrator'] = 3.0   # am_puck +3 semitones = a boy's voice

# ---------------- acting filler: no character goes 2.2 s without a new beat (subtle face changes, the life layer does the rest) ----------------
VAR = {'happy': 'joy', 'joy': 'happy', 'sad': 'teary', 'teary': 'sad', 'determined': 'proud', 'proud': 'determined', 'neutral': 'calm', 'calm': 'neutral',
       'excited': 'joy', 'worried': 'nervous', 'nervous': 'worried', 'smug': 'troll', 'troll': 'smug', 'angry': 'furious', 'furious': 'angry',
       'tired': 'determined', 'bored': 'deadpan', 'deadpan': 'bored', 'surprised': 'curious', 'curious': 'surprised', 'laugh': 'joy', 'panic': 'scared',
       'thinking': 'curious', 'shocked': 'gasp', 'gasp': 'shocked', 'dizzy': 'deadpan', 'grumpy': 'angry', 'shy': 'happy', 'giggle': 'happy', 'awe': 'happy'}
def fill(sh, dur):
    for c in sh['chars']:
        a = c.setdefault('act', [])
        num = sorted(b[0] for b in a if isinstance(b[0], (int, float)))
        last_face = c.get('face', 'neutral')
        for b in a:
            if len(b) > 2 and isinstance(b[2], str): last_face = b[2]
        t = (num[-1] if num else 0.0)+2.0; k = 0
        while t < dur-0.4:
            f = VAR.get(last_face, 'happy') if k % 2 == 0 else last_face; a.append([round(t, 2), 'keep', f]); t += 2.0; k += 1
        if len([b for b in a if b[1] != 'keep']) < 1 and dur > 1.6 and not c.get('to'): a.append([round(min(1.0, dur/2), 2), 'nod', last_face])
        if len(a) < 2: a.append([round(min(0.9, dur*0.6), 2), 'keep', VAR.get(last_face, 'happy')])

# ---------------- finish the json ----------------
lines = [f"{s['_who']}|{s['line']}" for s in shots]
for i, s in enumerate(shots):
    w = s.pop('_who'); vp = VOICE.get(w)
    if vp is not None: s['vpitch'] = vp
    if w != 'narrator' and s['line']:
        for c in s['chars']:
            if c.get('id') == w: c.setdefault('talk', True)
    s.pop('chars_tag', None); s.pop('tags', None)
    s.setdefault('cam', {})
    if s['cam'].pop('noPace', None): s['noPace'] = True   # tracking cameras must keep up with the runners (pace limiter off)
    if not s['line'] and s.get('dur') is None: s['dur'] = 1.8
    if s['line'] and 'pad' not in s:
        sz = s['cam'].get('size') or {'EXTREME_WIDE': 'far', 'AERIAL_ORBIT': 'far', 'PULL_BACK_REVEAL': 'far', 'FAR_LONG_LENS': 'far', 'WIDE_ROOM': 'wide',
                                      'CRANE_UP_REVEAL': 'wide', 'WIDE_LOW_HERO': 'wide', 'WIDE_TO_CLOSE': 'wide', 'ECU_REVEAL': 'close'}.get(s['cam'].get('preset'), 'med')
        s['pad'] = {'far': 1.9, 'wide': 1.4, 'insert': 1.0, 'close': 0.9}.get(sz, 0.85)   # Dec 17 v2: visuals carry the story, give them time
        if s.get('chapter'): s['pad'] = max(s['pad'], 1.8)
        if s.get('punch'): s['pad'] = 0.6
story = {'title': 'The Slowest Kid', 'slug': 'long01', 'aspect': '16:9', 'fps': 24, 'size': [450, 800], 'samples': 3, 'gpuSamples': 16,
         'capStyle': 'ref', 'capY': 900, 'voiceFx': 'natural', 'tempo': 1.0, 'pitch': 0, 'pad': 0.22, 'rim': True, 'lufs': -14,
         'musicVol': 0.22, 'sfxVol': 0.5, 'cast': CAST, 'shots': shots, 'music': 'none'}
MF = {'race': 'file:sfx/army/mus_epic3_1.mp3', 'school': 'file:sfx/army/mus_fun_1.mp3', 'funny': 'file:sfx/army/mus_fun_1.mp3',
      'warm': 'file:sfx/army/mus_warm2_1.mp3', 'tense': 'file:sfx/army/mus_fun_1.mp3', 'win': 'file:sfx/army/mus_epic5_1.mp3', 'none': 'none'}   # Kevin MacLeod (CC BY), user rejected the Flow tracks
story['musicChanges'] = [{'shot': i, 'music': MF[sh.pop('music')]} for i, sh in enumerate(shots) if sh.get('music')]
def extend(sh, D):
    """runners/riders keep moving until the shot really ends (durations come from the voice), tracking cameras follow them"""
    for c in sh['chars']:
        ln = c.pop('_lane', None); stop = c.pop('_stop', False)
        if c.pop('_fit', False) and c.get('to'): c['toDur'] = round(D-c.get('toAt', 0)-0.1, 2); continue   # same end point, arrives as the shot ends
        if stop or not c.get('to'): continue
        t0 = c.get('toAt', 0); td = c.get('toDur', 2.0)
        if t0+td >= D-0.05 or c.get('poseEnd') == 'idle': continue
        if ln:
            k, s0, s1, dur, t0_ = ln; v = (s1-s0)/max(0.05, dur); s1n = s0+v*(D-t0_)
            n = RUN(c['id'], k, s0, s1n, D-t0_, c.get('face', 'determined'))
            for key in ('x', 'y', 'to', 'toDur', 'via'):
                if key in n: c[key] = n[key]
                elif key in c: c.pop(key)
        else:
            x0, y0 = c['x'], c['y']; tx, ty = c['to']; k = (D-t0)/td
            if c.get('via'): x0, y0 = c['via'][-1]; k = 1+(D-t0-td)/td
            c['to'] = [round(x0+(tx-x0)*k, 2), round(y0+(ty-y0)*k, 2)] if not c.get('via') else [round(tx+(tx-x0)*(k-1)*0.5, 2), round(ty+(ty-y0)*(k-1)*0.5, 2)]
            c['toDur'] = round(D-t0, 2)
    cam = sh['cam'].pop('_trk', None)
    if cam and cam['dur'] < D-0.05:
        n = TRK(cam['k'], cam['s0'], cam['v'], D, cam['side'], cam['h'], cam['ahead'], cam['lens'], cam['lead'], cam['size'], **cam['kw'])
        n.pop('_trk', None); n.pop('noPace', None); sh['cam'].update({k: n[k] for k in ('p0', 'p1', 'l0', 'l1')})
    sh['cam'].pop('_trk', None)
    for c in sh['chars']: c.pop('_lane', None); c.pop('_stop', None)
if DURS and len(DURS) == len(shots):
    for i, sh in enumerate(shots): extend(sh, DURS[i])   # Dec 17: no fill() - gestures come from the narration words (autoAct), idle otherwise
else:
    for sh in shots: extend(sh, 99); sh['cam'].pop('_trk', None)

# ---------------- Dec 17 v2 camera pass (user: 'face dusri taraf', handoff from behind, team pick unclear) ----------------
import bt_orient as _O
SUBJ = {4: 'coach', 7: 'jake', 9: 'coach', 10: 'jake', 14: 'sam', 16: 'sam', 19: 'sam', 21: 'sam', 23: 'mom', 24: 'leo', 26: 'grandpa', 27: 'leo', 28: 'grandpa',
        30: 'leo', 31: 'grandpa', 32: 'grandpa', 33: 'grandpa', 40: 'jake', 45: 'leo', 46: 'grandpa', 49: 'mom', 51: 'blake', 52: 'jake',
        53: 'leo', 54: 'jake', 63: 'jake', 69: 'sam', 70: 'grandpa', 76: 'sam', 77: 'jake', 79: 'mom', 80: 'blake', 81: 'leo'}
def _ch(sh, i): return next((c for c in sh['chars'] if c.get('id') == i), None)
def _gaze(e, x, y):
    g = e.get('look')
    if g is None: g = next((b[3]['look'] for b in e.get('act', []) if len(b) > 3 and isinstance(b[3], dict) and isinstance(b[3].get('look'), list)), None)
    if not isinstance(g, list) and isinstance(e.get('rz'), list): g = e['rz']
    if isinstance(g, list) and math.hypot(g[0]-x, g[1]-y) > 0.5: a = math.atan2(g[1]-y, g[0]-x); return math.cos(a), math.sin(a)
    return None
def SPKCAM(i, who, ang=38, dist=7.5, lens=26, dz=0.3, push=0.85, frame_with=None):
    """camera in front of 'who' (ang degrees off his gaze, toward the side that also sees frame_with), easy push-in; follows him if he moves"""
    sh = shots[i]; e = _ch(sh, who); Dd = DURS[i]
    pts = []
    for t in (0.0, Dd):
        x, y, mv, k, d = _O.travel(e, t)
        g = (d[0]/math.hypot(d[0], d[1]), d[1]/math.hypot(d[0], d[1])) if mv and d and math.hypot(d[0], d[1]) > 0.3 else _gaze(e, x, y) or (0.0, 1.0)
        pts.append((x, y, g))
    zh = (e.get('z', 0) or 0)+(3.3 if e.get('sit') else 4.4)
    sg = 1
    if frame_with:
        o = _ch(sh, frame_with); x, y, g = pts[0]
        if o: sg = 1 if (g[0]*(o['y']-y)-g[1]*(o['x']-x)) < 0 else -1   # turn to the side away from the partner so he stays in frame
    def cam_for(x, y, g, dd):
        a = math.atan2(g[1], g[0])+math.radians(ang)*sg; return [x+math.cos(a)*dd, y+math.sin(a)*dd, zh+dz]
    (x0, y0, g0), (x1, y1, g1) = pts
    c = C(cam_for(x0, y0, g0, dist), cam_for(x1, y1, g1, dist*push), [x0, y0, zh-0.2], [x1, y1, zh-0.2], lens, 'med', ease='linear' if (x0, y0) != (x1, y1) else 'inout')
    sh['cam'] = c; sh['noPace'] = True
for _i, _w in SUBJ.items():
    _e = _ch(shots[_i], _w)
    if _e: _e['focus'] = True

exec(open(f'{D}/camfix.py').read()) if os.path.exists(f'{D}/camfix.py') else None
for sh in shots: sh.update(autoAct=True, calm=True, hero='leo')
json.dump(story, open(f'{D}/long01.json', 'w'), indent=1)
open(f'{D}/lines.gen.txt', 'w').write('\n'.join(lines)+'\n')
print(len(shots), 'shots')
