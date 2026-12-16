"""bt_cam.py - named camera presets + movie moves (Dec 9 2026, from the 'levels world' and army references).

Pure python (no bpy): bt_render, bt_check and bt_orient.cam_at all use it, so the checks see the same camera as the render.

Shot "cam" keys added here (all optional, the old p0/p1/l0/l1/orbit keys still work):
  preset  : one of PRESETS below. Numbers are written for a subject at the origin whose front faces -Y
            (towards a default camera). The preset fills p0/p1/l0/l1/lens/fstop/ease and sets dist 1.
  at      : the subject: a char id from the shot (its x,y) | [x,y] | [x,y,z]   (default [0,0,0])
  to      : end point for travelling presets (GROUND_TRACK) - char id or [x,y,z]
  yaw     : rotate the whole preset around the subject (degrees, + = counter-clockwise seen from above).
            Use the subject's facing: a character turned to rz 90 wants yaw 90.
  side    : -1 mirrors left/right (over the other shoulder)
  scale   : multiplies every offset (bigger = further away)
  travel  : SQUAD_WALK_TOWARD distance the squad walks (units, default 8)
  ease    : inout (default) | out (lands softly on a face) | in | linear | swoop (fast start, long settle)
  path    : [[[px,py,pz],[lx,ly,lz]], ...] 3+ keys, smooth Catmull-Rom move through all of them (fly-throughs)
  chain   : true = start exactly where the previous shot's camera ended (one-take feel; shots must share a set)
  whipIn / whipOut : true or {"deg":70,"dur":0.25,"dir":1} - the look swings sideways in the first/last 0.25 s
            (pair shot N whipOut with shot N+1 whipIn, same dir). Turns motion blur on.
  roll    : [deg0, deg1] camera roll over the shot (top-down descents, handheld inserts)
  blur    : true/false force Cycles/EEVEE motion blur (auto when the camera moves fast or whips)
"""
import math, os, json, copy

# rig ~5.1 units tall, head centre z ~4.4, chest ~3.2; 1 m ~ 3.4 units
PRESETS = {
    # establishing / place changes
    'DRONE_RISE':      dict(p0=[0, -8, 4],    p1=[0, -3, 24],   l0=[0, 10, 4],   l1=[0, 45, 14], lens=20, ease='inout', blur=True),
    'TOWN_FLYOVER':    dict(p0=[0, -20, 1.8], p1=[0, 12, 18],   l0=[0, 0, 1.5],  l1=[0, 45, 9],  lens=18, ease='swoop', blur=True),
    'SKY_DROP':        dict(p0=[0, -60, 70],  p1=[2, -16, 5],   l0=[0, 0, 2],    l1=[0, 0, 3.8], lens=22, ease='swoop', blur=True),
    'TOPDOWN_DESCEND': dict(p0=[0, -0.6, 22], p1=[0, -1.8, 9],  l0=[0, 0, 0.5],  l1=[0, 0, 1.5], lens=24, roll=[0, 30]),
    # characters
    'INTRO_PUSH':      dict(p0=[1.0, -12, 3.2], p1=[0.3, -7.5, 3.8], l0=[0, 0, 4.2], l1=[0, 0, 4.4], lens=26, ease='out'),
    'MEDIUM_PUSH':     dict(p0=[2.5, -11, 3.4], p1=[1.5, -8.5, 3.6], l0=[0, 0, 3.6], l1=[0, 0, 3.9], lens=24),
    'ECU_REVEAL':      dict(orbit=[-10, 10], r=6.5, h=-0.4, l0=[0, 0, 5.3], l1=[0, 0, 5.3], lens=40, fstop=2.8, ease='linear'),
    'LOW_POWER_ORBIT': dict(orbit=[-35, 35], r=7, h=-2.8, l0=[0, 0, 4.8], l1=[0, 0, 4.8], lens=22),
    'TWO_SHOT_ORBIT':  dict(orbit=[-20, 20], r=11, h=0.2, l0=[0, 0, 3.9], l1=[0, 0, 3.9], lens=24),
    'HERO_OTS_TRACK':  dict(p0=[1.4, -3.6, 5.2], p1=[1.0, -2.6, 5.0], l0=[0, 12, 4], l1=[0, 14, 4.2], lens=22, back=True),
    'DIALOG_OTS':      dict(p0=[1.8, -3.2, 4.6], p1=[1.2, -2.6, 4.5], l0=[0, 6, 4.3], l1=[0, 6, 4.4], lens=28, back=True),
    'HEAD_FLIP':       dict(orbit=[0, 180], r=4, h=3.5, l0=[0, 0, 4.4], l1=[0, 0, 4.4], lens=22, ease='inout', blur=True),
    # objects / clues
    'PROP_INSERT':     dict(p0=[0.6, -3.0, 0.4], p1=[0.3, -2.2, 0.2], l0=[0, 0, 0], l1=[0, 0, 0], lens=40, fstop=2.8, roll=[-3, 2], hand=0.06, insert=True),
    'GROUND_TRACK':    dict(p0=[1.6, -2.0, 0.6], p1=[1.6, -2.0, 0.6], l0=[0, 0, 0.6], l1=[0, 0, 0.6], lens=20, travel_to=True),
    'POV_PAN':         dict(p0=[0, 0.5, 4.4], p1=[0, 0.5, 4.4], l0=[-12, 40, 6], l1=[12, 40, 9], lens=24, hand=0.08),
    'TRAIL_TILT':      dict(p0=[0, -2, 3], p1=[0, 1, 4], l0=[0, 5, 0], l1=[0, 40, 12], lens=24),
    # army
    'SQUAD_WALK_TOWARD': dict(p0=[0, -14, 3.5], p1=[0, -14, 3.5], l0=[0, 0, 3.2], l1=[0, 0, 3.2], lens=28, ease='linear', walk=True),
    'OVERWATCH_HIGH':  dict(p0=[3, -10, 14], p1=[1, -8, 12], l0=[0, 25, 2], l1=[0, 25, 2], lens=22),
    'CREST_PEEK':      dict(p0=[0, -2, 2.0], p1=[0, 1, 6.5], l0=[0, 4, 2], l1=[0, 30, 3], lens=22, ease='out'),
    # wide coverage (Dec 11 reference study: 'rostory' dinner Short - wides every 3-4 shots + wide-lens close-ups)
    'WIDE_ROOM':       dict(p0=[3.0, -19, 7.5], p1=[2.0, -16, 7.0], l0=[0, 0, 3.0], l1=[0, 0, 3.2], lens=18, ease='inout'),
    'WIDE_REVERSE':    dict(p0=[-3.0, 19, 7.0], p1=[-2.0, 16, 6.6], l0=[0, 0, 3.0], l1=[0, 0, 3.2], lens=18, ease='inout'),
    'WIDE_GROUP_DOLLY':dict(p0=[-7, -17, 4.5], p1=[7, -17, 4.5], l0=[-2, 0, 3.4], l1=[2, 0, 3.4], lens=20, ease='inout'),
    'WIDE_LOW_HERO':   dict(p0=[2.5, -15, 1.2], p1=[1.5, -13, 1.6], l0=[0, 0, 4.0], l1=[0, 0, 4.2], lens=16, ease='out'),
    'LOW_WIDE_CLOSE':  dict(p0=[1.2, -5.2, 3.0], p1=[0.6, -4.4, 3.3], l0=[0, 0, 4.4], l1=[0, 0, 4.5], lens=16, ease='out'),
    # Dec 16 cinematic pack (user: 'camera movement karta rahe, kabhi wide kabhi zoom, door ke scenes bhi'). lens1 = zoom.
    'EXTREME_WIDE':    dict(p0=[-6, -62, 26], p1=[-3, -54, 20], l0=[0, 0, 3], l1=[0, 2, 3], lens=20, ease='inout'),
    'FAR_LONG_LENS':   dict(p0=[-6, -58, 6.5], p1=[-2, -58, 6.2], l0=[0, 0, 3.8], l1=[0, 0, 3.8], lens=75, lens1=85, fstop=4.0, ease='linear'),
    'AERIAL_ORBIT':    dict(orbit=[-25, 20], r=34, h=20, l0=[0, 0, 2], l1=[0, 0, 2], lens=20, ease='linear'),
    'PULL_BACK_REVEAL':dict(p0=[0.6, -6.5, 4.4], p1=[4, -36, 15], l0=[0, 0, 4.4], l1=[0, 4, 3], lens=24, ease='inout'),
    'CRANE_UP_REVEAL': dict(p0=[2.5, -11, 1.3], p1=[1.0, -17, 17], l0=[0, 0, 4.2], l1=[0, 14, 3], lens=20, ease='inout'),
    'PUSH_ZOOM':       dict(p0=[0.8, -11, 4.1], p1=[0.5, -9.8, 4.2], l0=[0, 0, 4.2], l1=[0, 0, 4.4], lens=22, lens1=42, ease='inout'),
    'DOLLY_ZOOM':      dict(p0=[0, -19, 4.3], p1=[0, -8, 4.3], l0=[0, 0, 4.4], l1=[0, 0, 4.4], lens=48, lens1=20, ease='inout'),
    'PARALLAX_SLIDE':  dict(p0=[-5, -10, 3.8], p1=[5, -10, 3.8], l0=[-1.2, 0, 3.9], l1=[1.2, 0, 3.9], lens=26, ease='inout'),
    'ARC_MEDIUM':      dict(orbit=[-30, 18], r=11, h=0.0, l0=[0, 0, 3.9], l1=[0, 0, 4.0], lens=24, ease='inout'),
    'WIDE_TO_CLOSE':   dict(p0=[-6, -24, 9], p1=[0.8, -7, 4.1], l0=[0, 0, 3], l1=[0, 0, 4.4], lens=20, lens1=30, ease='swoop'),
    'LOW_TRACK_SIDE':  dict(p0=[-6, -7, 1.6], p1=[6, -7, 1.6], l0=[-2, 0, 3.4], l1=[2, 0, 3.6], lens=20, ease='linear'),
}
# shot size of each preset (bt_check coverage rhythm + auto director)
SIZE = {'EXTREME_WIDE': 'far', 'FAR_LONG_LENS': 'far', 'AERIAL_ORBIT': 'far', 'PULL_BACK_REVEAL': 'far', 'DRONE_RISE': 'far',
        'TOWN_FLYOVER': 'far', 'SKY_DROP': 'far', 'CRANE_UP_REVEAL': 'wide', 'WIDE_ROOM': 'wide', 'WIDE_REVERSE': 'wide',
        'WIDE_GROUP_DOLLY': 'wide', 'WIDE_LOW_HERO': 'wide', 'OVERWATCH_HIGH': 'wide', 'WIDE_TO_CLOSE': 'wide',
        'PARALLAX_SLIDE': 'med', 'MEDIUM_PUSH': 'med', 'ARC_MEDIUM': 'med', 'TWO_SHOT_ORBIT': 'med', 'LOW_TRACK_SIDE': 'med',
        'DOLLY_ZOOM': 'close', 'PUSH_ZOOM': 'close', 'INTRO_PUSH': 'close', 'ECU_REVEAL': 'close', 'LOW_WIDE_CLOSE': 'close',
        'LOW_POWER_ORBIT': 'close', 'HEAD_FLIP': 'close', 'PROP_INSERT': 'insert', 'GROUND_TRACK': 'insert'}
# what each preset is for (shown by --list and used in the skill)
USE = {
    'DRONE_RISE': 'end of an act / establish a place: rises over the facade to roofs and mountains',
    'TOWN_FLYOVER': 'place change without a cut: skims the ground then climbs',
    'SKY_DROP': 'episode opener / new location: from the sky down to the hero',
    'TOPDOWN_DESCEND': 'someone lying down, a bucket, a map table: top-down with a slow roll',
    'INTRO_PUSH': 'every new character (with a name tag): push in, lands softly on the face',
    'MEDIUM_PUSH': 'normal talking/acting beat, medium shot',
    'ECU_REVEAL': 'the twist / secret: 4-7 s slow orbit on the face, shallow focus',
    'LOW_POWER_ORBIT': 'villain or hero power moment from below, sky behind the head',
    'TWO_SHOT_ORBIT': 'two characters talking, orbit around both',
    'HERO_OTS_TRACK': 'behind the hero (his hair in the corner): what he sees. Hero must face +Y (rz 180 / back)',
    'DIALOG_OTS': 'over the listener shoulder onto the speaker at +6 Y',
    'HEAD_FLIP': 'ending: 180 deg over the top of the head',
    'PROP_INSERT': 'radio, binoculars, letter, apple: at = the prop position incl. z',
    'GROUND_TRACK': 'wheel, boots, crawling: at = start, to = end',
    'POV_PAN': 'looking up there / scanning a hill from the POV character head (he faces +Y)',
    'TRAIL_TILT': 'footprints or a clue path running away from the camera up a hill',
    'SQUAD_WALK_TOWARD': 'army opener: squad walks toward -Y, camera leads (travel = distance)',
    'OVERWATCH_HIGH': 'high behind the enemy: shows the trap and the target in one frame',
    'CREST_PEEK': 'rise over a hill crest or wall (first frames are grass = a wipe in)',
    'WIDE_ROOM': 'whole room / whole squad from a high corner, slow push: re-establish every 3-4 shots',
    'WIDE_REVERSE': 'the same wide from the opposite side (stay on one side of the action line unless re-establishing)',
    'WIDE_GROUP_DOLLY': 'slow sideways dolly past the whole group: everyone + the place in one frame',
    'WIDE_LOW_HERO': 'very wide from near the ground: hero big, sky/ceiling and the place behind',
    'LOW_WIDE_CLOSE': 'reference signature: 16 mm close-up from below, face big AND the room visible behind',
    'EXTREME_WIDE': 'far establishing (60 units away, high): the whole place, people small - every new place + act ends',
    'FAR_LONG_LENS': 'seen from far away with a long lens (75-85 mm): compressed background, someone watching / lonely beat',
    'AERIAL_ORBIT': 'high drone circling the whole place (works in 16:9 and 9:16)',
    'PULL_BACK_REVEAL': 'starts on the face, flies back and up until the whole place shows (endings, "he was not alone")',
    'CRANE_UP_REVEAL': 'from near the ground rises high over the hero toward what is ahead',
    'PUSH_ZOOM': 'slow push + zoom 22->42 mm on a face: realisation, decision, joke set-up',
    'DOLLY_ZOOM': 'vertigo: dolly in while zooming out - shock / horror beat (max 1 per episode)',
    'PARALLAX_SLIDE': 'sideways truck, background slides behind the subject: gives depth to talking beats',
    'ARC_MEDIUM': 'medium arc of ~50 deg around one or two characters',
    'WIDE_TO_CLOSE': 'one-take: starts wide on the place and swoops into a medium close-up of the subject',
    'LOW_TRACK_SIDE': 'low sideways track next to walking / running characters (they walk along +X or -X)',
}

def _rot(v, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return [v[0]*c - v[1]*s, v[0]*s + v[1]*c] + list(v[2:])

def _where(ref, sh, default=(0, 0, 0)):
    if ref is None: return list(default)
    if isinstance(ref, str):
        for c in sh.get('chars', []):
            if c.get('id') == ref or c.get('cast') == ref: return [c.get('x', 0), c.get('y', 0), 0]
        return list(default)
    r = list(ref) + [0]*(3-len(ref)); return r[:3]

def expand(cam, sh):
    """fill p0/p1/l0/l1 (+lens/fstop/...) of a preset camera in place"""
    name = cam.get('preset')
    if not name: return cam
    pr = PRESETS.get(name.upper())
    if pr is None: raise ValueError(f'unknown camera preset {name}; known: {", ".join(PRESETS)}')
    S = _where(cam.get('at'), sh); E = _where(cam.get('to'), sh, S); yaw = cam.get('yaw', 0); k = cam.get('scale', 1.0); sd = cam.get('side', 1)
    import bt_orient
    if bt_orient.LANDSCAPE and SIZE.get(name.upper()) not in ('far', 'wide') and not cam.get('_land'):
        # Dec 16: presets are written for 9:16. A 16:9 frame is 44% as tall at the same lens, so close/medium/wide presets
        # step back 1.3x and widen the lens 0.75x: the same head-and-shoulders height, the room visible to the sides.
        k *= 1.3; cam['_land'] = True
        for kk in ('lens', 'lens1'):
            v = cam.get(kk, pr.get(kk))
            if v is not None: cam[kk] = max(14, round(v*0.75, 1))
    def off(v, base):
        v = [v[0]*k*sd, v[1]*k, v[2]*(k if abs(v[2]) > 6 else 1)]
        v = _rot(v, yaw); return [round(base[0]+v[0], 3), round(base[1]+v[1], 3), round(base[2]+v[2], 3)]
    for key in ('lens', 'lens1', 'fstop', 'ease', 'roll', 'hand', 'blur', 'orbit', 'r', 'h'):
        if key in pr and key not in cam: cam[key] = copy.deepcopy(pr[key])
    if 'orbit' in pr and 'orbit' in cam and not cam.get('_yawed'): cam['orbit'] = [a+yaw for a in cam['orbit']]; cam['_yawed'] = True
    if 'r' in pr and cam.get('r') == pr['r']: cam['r'] = pr['r']*k
    if 'orbit' in pr:
        L = off(pr['l0'], S); cam.update(p0=L, p1=L, l0=L, l1=L)
    else:
        b1 = E if pr.get('travel_to') else S
        p0, p1, l0, l1 = pr['p0'], pr['p1'], pr['l0'], pr['l1']
        if pr.get('walk'):   # camera leads a squad walking toward -Y
            tv = cam.get('travel', 8); p1 = [p0[0], p0[1]-tv, p0[2]]; l1 = [l0[0], l0[1]-tv, l0[2]]
        cam.update(p0=off(p0, S), p1=off(p1, b1), l0=off(l0, S), l1=off(l1, b1))
    cam['dist'] = 1.0
    if pr.get('insert'): sh.setdefault('insert', True)
    if pr.get('back') and isinstance(cam.get('at'), str):   # over-the-shoulder: the hero turns his back to us and looks where the camera looks
        for c in sh.get('chars', []):
            if c.get('id') == cam['at'] and 'rz' not in c: c['back'] = True; c['rz'] = cam['l1'][:2]
    return cam

def ease(cam, u):
    u = max(0.0, min(1.0, u)); e = cam.get('ease', 'inout')
    if e == 'linear': return u
    if e == 'out': return 1-(1-u)**3
    if e == 'in': return u**3
    if e == 'swoop': return 1-(1-u)**4 if u < 1 else 1.0
    return u*u*(3-2*u)

def _cr(p0, p1, p2, p3, t):
    t2, t3 = t*t, t*t*t
    return [0.5*((2*p1[i]) + (-p0[i]+p2[i])*t + (2*p0[i]-5*p1[i]+4*p2[i]-p3[i])*t2 + (-p0[i]+3*p1[i]-3*p2[i]+p3[i])*t3) for i in range(3)]

def path_at(cam, e):
    """smooth position + look point along cam.path at eased progress e"""
    K = cam['path']; n = len(K)-1; x = max(0, min(n-1e-6, e*n)); i = int(x); t = x-i
    g = lambda j, w: K[max(0, min(n, j))][w]
    return _cr(g(i-1, 0), g(i, 0), g(i+1, 0), g(i+2, 0), t), _cr(g(i-1, 1), g(i, 1), g(i+1, 1), g(i+2, 1), t)

def _wspec(w):
    if not w: return None
    d = {'deg': 70, 'dur': 0.25, 'dir': 1}
    if isinstance(w, dict): d.update(w)
    return d

def whip(cam, p, l, tr, D):
    """swing the look point around the camera in the first (whipIn) / last (whipOut) fraction of a second"""
    ang = 0.0
    wo = _wspec(cam.get('whipOut')); wi = _wspec(cam.get('whipIn'))
    if wo and tr > D-wo['dur']: k = (tr-(D-wo['dur']))/wo['dur']; ang += wo['deg']*wo['dir']*k**3
    if wi and tr < wi['dur']: k = 1-tr/wi['dur']; ang -= wi['deg']*wi['dir']*k**3
    if not ang: return l
    d = [l[0]-p[0], l[1]-p[1], l[2]-p[2]]; r = _rot(d, ang)
    return [p[0]+r[0], p[1]+r[1], p[2]+r[2]]

def lens_at(cam, e):
    """focal length at eased progress e: 'lens1' = zoom during the shot (PUSH_ZOOM, DOLLY_ZOOM, FAR_LONG_LENS)"""
    a = cam.get('lens', 30); b = cam.get('lens1')
    return a if b is None else a+(b-a)*e

def roll_at(cam, e):
    r = cam.get('roll')
    if not r: return 0.0
    return r[0]+(r[1]-r[0])*e

def wants_blur(cam):
    return bool(cam.get('blur') or cam.get('whipIn') or cam.get('whipOut') or cam.get('path'))

FAST_OK = ('SKY_DROP', 'TOWN_FLYOVER', 'DRONE_RISE', 'TOPDOWN_DESCEND', 'CREST_PEEK', 'HEAD_FLIP', 'EXTREME_WIDE', 'AERIAL_ORBIT',
           'PULL_BACK_REVEAL', 'CRANE_UP_REVEAL', 'WIDE_TO_CLOSE')
PACE = 0.2      # Dec 10 (user: 'camera bohat tez, clarity nahi'): max camera travel per second = PACE x distance to the subject
ORBIT_DPS = 12  # max orbit speed in deg/s

def pace(cam, D, k=1.0):
    """slow a camera down so the viewer can read the shot: shrink the move around its END (presets land on the face).
    returns the factor used (1 = unchanged). cam['fast']=true or a FAST_OK preset gets 2.5x the budget."""
    import bt_orient
    if cam.get('path') or cam.get('chain') or not D: return 1.0
    kk = k*(2.5 if cam.get('fast') or cam.get('preset') in FAST_OK else 1.0)
    if cam.get('orbit'):
        a0, a1 = cam['orbit']; lim = ORBIT_DPS*kk*D
        if abs(a1-a0) > lim:
            f = lim/abs(a1-a0); cam['orbit'] = [round(a1+(a0-a1)*f, 2), a1]; return f
        return 1.0
    P0, L0 = bt_orient.cam_at(cam, 0.0); P1, L1 = bt_orient.cam_at(cam, 1.0)
    d = max(2.0, (math.dist(P0, L0)+math.dist(P1, L1))/2)
    mv = max(math.dist(P0, P1), 0.8*math.dist(L0, L1)); lim = PACE*kk*d*D
    if mv <= lim: return 1.0
    f = lim/mv
    for a, b in (('p0', 'p1'), ('l0', 'l1')):
        cam[a] = [round(cam[b][i]+(cam[a][i]-cam[b][i])*f, 3) for i in range(3)]
    return f

SHOOT_ANGLE = 55   # deg between the camera direction and the target direction (seen from the shooter): face 3/4 + rifle reads
def shooter_yaw(cam, sh, prev):
    """Dec 10 director rule: a preset aimed at a SHOOTER (aim/fire at a target) and no explicit yaw gets the camera
    55 deg off the shooter->target line, on the same side of that line as the previous camera (180 rule). Drawn faces
    are decals: a profile (90 deg) hides them, a frontal camera hides the rifle; 55 deg shows both."""
    if not cam.get('preset') or not isinstance(cam.get('at'), str) or ('yaw' in cam and cam['yaw'] != 'auto'): return
    ch = next((c for c in sh.get('chars', []) if c.get('id') == cam['at']), None)
    if not ch: return
    pos = {c.get('id'): (c.get('x', 0), c.get('y', 0)) for c in sh.get('chars', []) if c.get('id')}
    pos.update({k: (v[0], v[1]) for k, v in sh.get('_offscreen', {}).items()})
    tg = None
    for b in ch.get('act', []):
        o = b[3] if len(b) > 3 and isinstance(b[3], dict) else {}
        if len(b) > 1 and b[1] in ('aim', 'fire') and isinstance(o.get('at') or o.get('look'), str): tg = o.get('at') or o.get('look')
    if tg not in pos: cam.pop('yaw', None) if cam.get('yaw') == 'auto' else None; return
    sx, sy = ch.get('x', 0), ch.get('y', 0); tx, ty = pos[tg]; ta = math.degrees(math.atan2(ty-sy, tx-sx))
    side = None
    if prev and prev.get('p0'):
        px, py = prev['p0'][0], prev['p0'][1]; side = 1 if (tx-sx)*(py-sy)-(ty-sy)*(px-sx) > 0 else -1
    best = None
    for sg in (1, -1):
        a = ta+sg*SHOOT_ANGLE; cx, cy = sx+math.cos(math.radians(a))*10, sy+math.sin(math.radians(a))*10
        s_ = 1 if (tx-sx)*(cy-sy)-(ty-sy)*(cx-sx) > 0 else -1
        if best is None or s_ == side: best = a
        if s_ == side: break
    cam['yaw'] = round(((best+90+180) % 360)-180, 1)   # preset default looks from -90 deg (south): yaw = direction + 90
    L = math.hypot(tx-sx, ty-sy) or 1.0   # lead room: frame centre moves toward the target, the rifle points INTO the frame
    cam['_lead'] = [round((tx-sx)/L, 4), round((ty-sy)/L, 4)]   # unit direction; size set after expand (0.12 x distance)

INTENT_K = {'dialogue': 0.45, 'normal': 1.0, 'action': 1.4, 'reveal': 0.35}
def intent(sh):
    """why the camera moves (Dec 10 director pass): dialogue = near still (slow push), reveal/punch = still, action =
    handheld + faster follow. A move without a reason is noise."""
    if sh.get('intent'): return sh['intent']
    if sh.get('punch') or sh.get('cam', {}).get('preset') == 'ECU_REVEAL': return 'reveal'
    acts = {b[1] for c in sh.get('chars', []) for b in c.get('act', []) if len(b) > 1}
    if acts & {'fire', 'fall', 'hit', 'jump', 'flinch'} or any(c.get('to') for c in sh.get('chars', [])) \
            or any(p.get('type') == 'vdb' for p in sh.get('props', [])): return 'action'
    if any(c.get('talk') for c in sh.get('chars', [])): return 'dialogue'
    return 'normal'

INTERIORS = ('office', 'bar', 'warehouse', 'max_room', 'pov_living', 'pov_home', 'rail_tunnel')
CYCLE_OUT = ['MEDIUM_PUSH', 'LOW_WIDE_CLOSE', 'WIDE_GROUP_DOLLY', 'PUSH_ZOOM', 'PARALLAX_SLIDE', 'EXTREME_WIDE', 'INTRO_PUSH', 'ARC_MEDIUM', 'CRANE_UP_REVEAL']
CYCLE_IN = ['MEDIUM_PUSH', 'LOW_WIDE_CLOSE', 'WIDE_ROOM', 'PUSH_ZOOM', 'PARALLAX_SLIDE', 'WIDE_REVERSE', 'INTRO_PUSH', 'ARC_MEDIUM', 'WIDE_ROOM']
def _subject(sh, group=False):
    cs = [c for c in sh.get('chars', []) if not c.get('bg')] or sh.get('chars', [])
    for c in cs:
        if c.get('talk'): return c.get('id') or [c.get('x', 0), c.get('y', 0)]
    if len(cs) == 1 or (cs and not group): return cs[0].get('id') or [cs[0].get('x', 0), cs[0].get('y', 0)]
    if cs: return [round(sum(c.get('x', 0) for c in cs)/len(cs), 2), round(sum(c.get('y', 0) for c in cs)/len(cs), 2)]
    return [0, 0]

def auto_cams(js):
    """Dec 16 auto director (user: 'tum ne khud usko perfect banana hai'): every shot whose cam is missing, {} or
    {"auto": true} gets a preset by film grammar: a FAR establishing shot on every new place, then a rotating
    medium -> close -> wide -> zoom -> slide -> far rhythm (wide or far at least every 3rd shot, never the same preset twice
    in a row), PUSH_ZOOM on punchlines, PULL_BACK_REVEAL on the last shot. Explicit cams are left alone."""
    last_set = None; prev = None; k = 0; since_wide = 0; n = len(js.get('shots', []))
    for i, sh in enumerate(js.get('shots', [])):
        cam = sh.get('cam'); st = sh.get('set', js.get('set'))
        auto = cam is None or cam == {} or (isinstance(cam, dict) and cam.get('auto'))
        if not auto:
            pr = (cam or {}).get('preset'); since_wide = 0 if SIZE.get(pr) in ('far', 'wide') else since_wide+1
            last_set = st; prev = pr; continue
        keep = {kk: v for kk, v in (cam or {}).items() if kk not in ('auto', 'preset')}
        inside = st in INTERIORS; cyc = CYCLE_IN if inside else CYCLE_OUT
        if st != last_set: name = 'WIDE_ROOM' if inside else ('EXTREME_WIDE' if i else 'WIDE_TO_CLOSE')
        elif i == n-1 and n > 3: name = 'PULL_BACK_REVEAL' if not inside else 'WIDE_ROOM'
        elif sh.get('punch'): name = 'PUSH_ZOOM'
        elif sh.get('insert'): name = 'PROP_INSERT'
        elif since_wide >= 2: name = ('WIDE_LOW_HERO' if len(sh.get('chars', [])) <= 1 else 'WIDE_ROOM') if inside else ('EXTREME_WIDE' if k % 2 else 'WIDE_GROUP_DOLLY')
        else:
            name = cyc[k % len(cyc)]; k += 1
            if name == prev: name = cyc[k % len(cyc)]; k += 1
        if name == prev: name = 'ARC_MEDIUM' if name != 'ARC_MEDIUM' else 'MEDIUM_PUSH'
        c = dict(preset=name, at=keep.pop('at', None) or _subject(sh)); c.update(keep); c['_auto'] = True
        if SIZE.get(name) in ('far', 'wide') and len(sh.get('chars', [])) > 1 and 'at' not in keep:   # wides frame the whole group
            cs = sh['chars']; c['at'] = [round(sum(x.get('x', 0) for x in cs)/len(cs), 2), round(sum(x.get('y', 0) for x in cs)/len(cs), 2)]
        sub = next((x for x in sh.get('chars', []) if isinstance(c.get('at'), str) and x.get('id') == c['at']), None)
        if sub is not None and sub.get('to') and SIZE.get(name) in ('close', 'med'): c['preset'] = name = 'LOW_TRACK_SIDE' if name != prev else 'ARC_MEDIUM'
        if sub is not None and sub.get('sit') and name in ('LOW_WIDE_CLOSE', 'WIDE_LOW_HERO', 'LOW_TRACK_SIDE'): c['preset'] = name = 'INTRO_PUSH'   # low angles see only arms + table
        shoots = sub is not None and any(len(b) > 1 and b[1] in ('aim', 'fire') for b in sub.get('act', []))
        if shoots: c['yaw'] = 'auto'   # army: shooter shots keep the 55 deg shooter->target camera (shooter_yaw, 180 rule)
        elif 'yaw' not in keep: c = _place(c, sh); name = c['preset']
        sh['cam'] = c; since_wide = 0 if SIZE.get(name) in ('far', 'wide') else since_wide+1; last_set = st; prev = name

def _seg_d(a, b, q):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy or 1e-9
    u = max(0.0, min(1.0, ((q[0]-ax)*dx+(q[1]-ay)*dy)/L)); return math.hypot(ax+dx*u-q[0], ay+dy*u-q[1])

def _bad(cam, sh):
    import bt_orient
    """score of an auto camera: camera inside / right next to a character, or a character between lens and subject"""
    tmp = copy.deepcopy(cam); sh2 = copy.deepcopy(sh); expand(tmp, sh2); S = _where(tmp.get('at'), sh2); bad = 0
    for u in (0.0, 0.5, 1.0):
        if tmp.get('orbit'):
            a = math.radians(tmp['orbit'][0]+(tmp['orbit'][1]-tmp['orbit'][0])*u); r = tmp.get('r', 10); P = (S[0]+math.sin(a)*r, S[1]-math.cos(a)*r)
        else: P = tuple(tmp['p0'][i]+(tmp['p1'][i]-tmp['p0'][i])*u for i in range(2))
        for c in sh.get('chars', []):
            q = (c.get('x', 0), c.get('y', 0))
            if c.get('to'): q = (q[0]+(c['to'][0]-q[0])*u, q[1]+(c['to'][1]-q[1])*u)   # walkers: where they are at that moment
            if math.hypot(P[0]-q[0], P[1]-q[1]) < 3.2: bad += 3
            elif math.hypot(q[0]-S[0], q[1]-S[1]) > 1.0 and _seg_d(P, S[:2], q) < 1.3 and math.hypot(P[0]-q[0], P[1]-q[1]) < math.hypot(P[0]-S[0], P[1]-S[1]): bad += 1
    if SIZE.get(tmp.get('preset')) in ('wide', 'med', 'close') and sh.get('chars') and not all(x.get('sit') for x in sh['chars']):   # same 'empty floor' rule as bt_check
        p_, l_ = bt_orient.cam_at(tmp, 0.5); ys = [bt_orient.project(p_, l_, lens_at(tmp, 0.5), [x.get('x', 0), x.get('y', 0), 0.2]) for x in sh['chars']]
        ys = [v[1] for v in ys if v and abs(v[0]) < 1]
        if ys and (min(ys)+1)*50 > 28: bad += 2
    return bad

def _place(c, sh):
    """turn an auto camera around its subject until no character blocks it (0, +-30, +-60, +-90 deg), else step back"""
    if c.get('preset') in ('PROP_INSERT',) or 'yaw' in c: return c
    import bt_orient
    base = 0.0; sub = next((x for x in sh.get('chars', []) if isinstance(c.get('at'), str) and x.get('id') == c['at']), None)
    if sub is not None and not sub.get('back'):   # a character turned to a desk / window / person: go round to its FACE
        rz = sub.get('rz'); pos = [sub.get('x', 0), sub.get('y', 0), 0]
        oth = {x.get('id'): [x.get('x', 0), x.get('y', 0), 0] for x in sh.get('chars', []) if x.get('id')}
        if isinstance(rz, (int, float)): base = float(rz)
        elif isinstance(rz, (list, tuple)): base = bt_orient.ang_to(pos, rz)
        elif isinstance(rz, str) and rz in oth: base = bt_orient.ang_to(pos, oth[rz])
        elif isinstance(rz, str) and rz.startswith('3q:') and rz[3:] in oth: base = bt_orient.ang_to(pos, oth[rz[3:]])*0.5
        if sub.get('to'): base = bt_orient.ang_to(pos, list(sub['to'][:2])+[0])   # walkers: lead them, in front
    best = None
    for y in [base+d for d in (0, 30, -30, 60, -60, 90, -90)]:
        t = dict(c, yaw=round(y, 1)) if y else dict(c); b = _bad(t, sh)
        if best is None or b < best[0]: best = (b, t)
        if b == 0: break
    if best[0] and SIZE.get(c['preset']) in ('close', 'med', 'wide'):
        alts = ('MEDIUM_PUSH', 'ARC_MEDIUM', 'LOW_WIDE_CLOSE', 'WIDE_GROUP_DOLLY') if SIZE.get(c['preset']) != 'wide' else ('WIDE_LOW_HERO', 'WIDE_GROUP_DOLLY', 'WIDE_REVERSE', 'CRANE_UP_REVEAL')
        for alt in alts:
            t = dict(c, preset=alt); b = _bad(t, sh)
            if b < best[0]: best = (b, t)
            if b == 0: break
    if best[0]:   # last resort: same framing, closer
        for sc in (0.8, 0.65):
            t = dict(best[1], scale=sc); b = _bad(t, sh)
            if b < best[0]: best = (b, t)
            if b == 0: break
    return best[1]

def drift(cam):
    """the camera never stands still (user: 'camera movement karta rahe'): a dead-static camera gets a slow 7% push +
    a small sideways arc. 'still': true keeps it locked (deliberate comedy deadpan)."""
    if cam.get('still') or cam.get('orbit') or cam.get('path') or cam.get('lens1'): return
    p0, p1, l0 = cam['p0'], cam['p1'], cam['l0']
    if math.dist(p0, p1) > 0.25 or math.dist(cam['l0'], cam['l1']) > 0.25: return
    d = [l0[i]-p0[i] for i in range(3)]; L = math.sqrt(sum(v*v for v in d)) or 1.0
    side = [-d[1]/L, d[0]/L, 0]
    cam['p1'] = [round(p0[i]+d[i]*0.07+side[i]*L*0.03, 3) for i in range(3)]; cam['_drift'] = True

def prepare(js, durs=None):
    """expand presets and chained cameras for the whole story (idempotent). Call right after loading the json.
    durs (list of shot seconds) turns on the pace limiter (story key "camPace": 1.0 = default speed budget, 0 = off)."""
    import bt_orient
    bt_orient.set_aspect(js)
    if js.get('camAuto', True): auto_cams(js)
    if durs is None and js.get('_work') and os.path.exists(os.path.join(js['_work'], 'durs.json')):
        durs = json.load(open(os.path.join(js['_work'], 'durs.json')))
    prev = None
    # Dec 10: off-screen characters keep their place. A shooter in a close-up aims at an enemy who is not in this shot:
    # every shot gets _offscreen = {id: [x, y, 4.4]} from the nearest shot of the same set that has that character.
    sl = js.get('shots', [])
    for i, sh in enumerate(sl):
        st = sh.get('set', js.get('set')); here = {c.get('id') for c in sh.get('chars', [])}; off = {}
        for j in sorted(range(len(sl)), key=lambda j: abs(j-i)):
            if sl[j].get('set', js.get('set')) != st: continue
            for c in sl[j].get('chars', []):
                cid = c.get('id')
                if cid and cid not in here and cid not in off and 'x' in c: off[cid] = [c.get('x', 0), c.get('y', 0), 4.4]
        sh['_offscreen'] = off
    for sh in js.get('shots', []):
        ids = {c.get('id') for c in sh.get('chars', [])} | set(sh.get('_offscreen', {}))
        for c in sh.get('chars', []):   # shooters turn three-quarter onto their target (face still readable, gun points at it)
            for b in c.get('act', []):
                o = b[3] if len(b) > 3 and isinstance(b[3], dict) else {}
                tg = o.get('at') or o.get('look')
                if len(b) > 1 and b[1] in ('fire', 'aim') and isinstance(tg, str) and tg in ids and 'rz' not in c:
                    c['rz'] = tg if c.get('back') else '3q:' + tg; break   # OTS (back to camera): square onto the target
        cam = sh.setdefault('cam', {})
        if cam.get('_prepared'): prev = cam; continue
        shooter_yaw(cam, sh, prev)
        expand(cam, sh)
        if cam.get('_lead'):
            K_ = cam.get('dist', 1.0); dd = math.dist(cam['p1'], cam['l1'])*K_; m = cam.get('lead', 0.12)*dd
            for k in ('l0', 'l1'): cam[k] = [cam[k][0]+cam['_lead'][0]*m, cam[k][1]+cam['_lead'][1]*m, cam[k][2]]
        if cam.get('path'):
            K = cam['path']; cam.update(p0=K[0][0], p1=K[-1][0], l0=K[0][1], l1=K[-1][1], dist=1.0); sh.setdefault('noFix', True)
        if cam.get('chain') and prev is not None:
            pe, le = bt_orient.cam_at(prev, 1.0)
            if not cam.get('path'):
                lens = cam.get('lens', 30); K = cam.get('dist', bt_orient.CLOSE if lens >= 34 else bt_orient.WIDE)
                L1 = cam['l1']; cam['p1'] = [L1[i]+(cam['p1'][i]-L1[i])*K for i in range(3)]
                cam.update(p0=[round(v, 3) for v in pe], l0=[round(v, 3) for v in le], dist=1.0); cam.pop('orbit', None)
                sh.setdefault('noFix', True)   # the auto-fix would break the join
        for key in ('p0', 'p1', 'l0', 'l1'):
            if key not in cam: raise ValueError(f'shot "{sh.get("line", "")[:30]}": cam needs {key} or a preset')
        if js.get('camDrift', True): drift(cam)
        if durs and js.get('camPace', 1.0) and not sh.get('noPace'):
            i = js['shots'].index(sh)
            if i < len(durs): cam['_pace'] = round(pace(cam, durs[i], js.get('camPace', 1.0)*INTENT_K[intent(sh)]), 3)
            if intent(sh) == 'action' and 'hand' not in cam: cam['hand'] = 0.07   # handheld energy in action, not speed
        cam['_prepared'] = True; prev = cam
    return js

if __name__ == '__main__':
    import sys
    if '--list' in sys.argv:
        for k in PRESETS: print(f'{k:18s} {USE.get(k, "")}')
