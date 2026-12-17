# bt_orient.py - pure-python staging maths shared by bt_render.py and bt_check.py (no bpy).
# Why: hand-written rz angles caused characters/snowmen to show their backs and to run backwards
# (Snowman ep.1, Dec 2026). Now orientation is computed, never guessed:
#   rz omitted / "auto" / "cam" -> faces the camera            (default)
#   rz "<char id>"              -> faces that character
#   rz "3q:<char id>"           -> three-quarter: halfway between the camera and that character (talking pairs)
#   rz [x, y]                   -> faces that point
#   rz <number>                 -> kept, but clamped to <= MAXOFF degrees off the camera so the face stays visible
#   "back": true                -> allow the back to the camera (looking out of a window, walking away on purpose)
#   while moving ("to")         -> always faces the travel direction (unless "backwards": true), walk/run pose added
#   "glide": true              -> moves facing travel but keeps its pose (skating, sliding, being pushed)
#   after arriving              -> turns smoothly (0.4 s) to its rz rule and switches to "poseEnd" (default idle)
# Rig facts: front = -Y at rz 0; front vector = (sin rz, -cos rz).
import math

MAXOFF = 65          # degrees a numeric rz may point away from the camera before it is clamped
WALK_SPEED = 5.0     # units/s that the 'walk' leg cycle matches (run ~ 12)
CLOSE, WIDE = 1.15, 1.8
SENSOR = 24.0        # bt_lib camera sensor width (mm); sensor fit AUTO -> applies to the longer side (height in 9:16)
MOVE_POSES = ('walk', 'run', 'zwalk', 'holdwalk')

def V(a): return [float(a[0]), float(a[1]), float(a[2]) if len(a) > 2 else 0.0]
def sub(a, b): return [a[i]-b[i] for i in range(3)]
def add(a, b): return [a[i]+b[i] for i in range(3)]
def mul(a, k): return [x*k for x in a]
def dot(a, b): return sum(a[i]*b[i] for i in range(3))
def norm(a):
    l = math.sqrt(dot(a, a)); return [x/l for x in a] if l > 1e-9 else [0, 0, 0]
def lerp(a, b, u): u = max(0, min(1, u)); return [a[i]+(b[i]-a[i])*u for i in range(3)]
def smooth(u): u = max(0, min(1, u)); return u*u*(3-2*u)
def wrap(d): return (d+180) % 360-180
def ang_to(src, dst):
    """rz (deg) that makes a character at src face dst"""
    return math.degrees(math.atan2(dst[0]-src[0], -(dst[1]-src[1])))
def front(rz): r = math.radians(rz); return [math.sin(r), -math.cos(r), 0]

# ---------------- camera (mirrors bt_render exactly, minus handheld drift) ----------------
def cam_at(cam, u):
    """camera position and look point at shot progress u (0..1)"""
    import bt_cam
    lens = cam.get('lens', 30); K = cam.get('dist', CLOSE if lens >= 34 else WIDE); e = bt_cam.ease(cam, u)
    if cam.get('path'):
        p, l = bt_cam.path_at(cam, e); return p, l
    P = []
    for j in (0, 1):
        L = V(cam['l%d' % j]); p = add(L, mul(sub(V(cam['p%d' % j]), L), K)); p[2] = max(cam.get('floorZ', 0.0)+0.7, p[2]); P.append(p)   # Dec 17: floorZ for pits (jungle ravine floor z -26)
    p = lerp(P[0], P[1], e); l = lerp(V(cam['l0']), V(cam['l1']), e)
    if cam.get('orbit'):
        a = math.radians(cam['orbit'][0]+(cam['orbit'][1]-cam['orbit'][0])*e); r = cam.get('r', 10); L0 = V(l)
        p = add(L0, [math.sin(a)*r, -math.cos(a)*r, cam.get('h', 2)])
    return p, l

# ---------------- frame format (Dec 16 2026: story key "aspect": "16:9" -> landscape YouTube video) ----------------
LANDSCAPE = False
def is_landscape(js): return str(js.get('aspect', '9:16')).replace(' ', '') in ('16:9', 'landscape', 'wide')
def set_aspect(js):
    global LANDSCAPE; LANDSCAPE = is_landscape(js); return LANDSCAPE
def frame_wh(js=None):
    """final video size in pixels: 1080x1920 (Shorts) or 1920x1080 (16:9)"""
    land = is_landscape(js) if js is not None else LANDSCAPE
    return (1920, 1080) if land else (1080, 1920)

def project(p, l, lens, pt, aspect=None):
    """screen coords of world point pt: (x, y) in -1..1 (y up), depth; None if behind the camera"""
    f = norm(sub(l, p)); up = [0, 0, 1]
    r = norm([f[1]*up[2]-f[2]*up[1], f[2]*up[0]-f[0]*up[2], f[0]*up[1]-f[1]*up[0]])
    u = [r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0]]
    d = sub(pt, p); z = dot(d, f)
    if z <= 0.05: return None
    if LANDSCAPE and aspect is None:   # sensor fit AUTO spans the WIDTH in 16:9
        th = (SENSOR/2)/lens; tv = th*9/16
    else:
        tv = (SENSOR/2)/lens; th = tv*(aspect or 9/16)            # portrait: the sensor spans the height
    return dot(d, r)/z/th, dot(d, u)/z/tv, z

# ---------------- actors ----------------
def _profile(u, a, b):
    """trapezoid speed profile (Dec 16 2026, user: 'movement achi karo'): starts slowly (a), cruises, slows into the
    stop (b). returns (progress 0..1, speed fraction 0..1). Old moves were linear = instant start/stop + foot sliding."""
    u = max(0.0, min(1.0, u)); vm = 1.0/max(0.05, 1-a/2-b/2)
    if u < a: return 0.5*vm*u*u/a, u/a
    if u > 1-b: w = 1-u; return 1-0.5*vm*w*w/b, w/b
    return vm*(a/2+(u-a)), 1.0

def _route(e):
    """polyline start -> via... -> to (for curved walks)"""
    pts = [(e.get('x', 0), e.get('y', 0))] + [tuple(v[:2]) for v in e.get('via', [])] + [tuple(e['to'][:2])]
    seg = [math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1]) for i in range(len(pts)-1)]
    return pts, seg, sum(seg) or 1e-6

def _along(pts, seg, tot, k):
    """point + heading at fraction k of a polyline, corners rounded (heading blends over 1.2 units around a corner)"""
    s_ = k*tot; acc = 0.0
    for i, L in enumerate(seg):
        if s_ <= acc+L or i == len(seg)-1:
            q = (s_-acc)/L if L else 0.0; a, b = pts[i], pts[i+1]
            x, y = a[0]+(b[0]-a[0])*q, a[1]+(b[1]-a[1])*q; d = [b[0]-a[0], b[1]-a[1], 0]
            if i+1 < len(seg) and acc+L-s_ < 1.2:   # approaching a corner: turn early
                c = pts[i+2]; w = 1-(acc+L-s_)/1.2; n2 = [c[0]-b[0], c[1]-b[1], 0]; d1, d2 = norm(d), norm(n2)
                d = [d1[0]*(1-w*0.5)+d2[0]*w*0.5, d1[1]*(1-w*0.5)+d2[1]*w*0.5, 0]
            return x, y, d
        acc += L
    return pts[-1][0], pts[-1][1], [0, 1, 0]

def eased(e):
    """walkers accelerate/decelerate; bikes, gliders, cars and 'ease':'linear' keep the old constant speed"""
    return not (e.get('ride') or e.get('glide') or e.get('ease') in ('linear', 'out') or e.get('kind') == 'crowd')

def travel(e, t):
    """(x, y, moving, k, dir) at shot time t"""
    x, y = e.get('x', 0), e.get('y', 0)
    if not e.get('to'): return x, y, False, 1.0, None
    t0 = e.get('toAt', 0); dur = max(0.5, e.get('toDur', 2.0)); u = (t-t0)/dur; k = max(0.0, min(1.0, u))
    if e.get('ease') == 'out': k = 1-(1-k)**2   # slows down to a stop (bike rolling out)
    elif eased(e): k = _profile(k, min(0.3, 0.45/dur), min(0.35, 0.55/dur))[0]
    moving = 0 < u < 1 or (u <= 0 and t0 <= 0)
    if e.get('via') and not e.get('ride'):
        pts, seg, tot = _route(e); px, py, d = _along(pts, seg, tot, k)
        return px, py, moving, k, [d[0], d[1], 0] if math.hypot(d[0], d[1]) > 1e-6 else [e['to'][0]-x, e['to'][1]-y, 0]
    tx, ty = e['to'][0], e['to'][1]; d = [tx-x, ty-y, 0]
    return x+d[0]*k, y+d[1]*k, moving, k, d

def speed(e):
    if not e.get('to'): return 0.0
    L = _route(e)[2] if e.get('via') else math.hypot(e['to'][0]-e.get('x', 0), e['to'][1]-e.get('y', 0))
    return L/max(0.5, e.get('toDur', 2.0))

def gait(e, t, base):
    """(leg-cycle time, speed fraction) so the feet never slide: the cycle advances with the distance really walked"""
    t0 = e.get('toAt', 0); dur = max(0.5, e.get('toDur', 2.0)); sp = speed(e)
    if not eased(e): return t*max(0.6, min(1.7, sp/base)), 1.0
    u = (t-t0)/dur
    if u <= 0: return 0.0, 0.0
    k, vf = _profile(min(1.0, u), min(0.3, 0.45/dur), min(0.35, 0.55/dur))
    dist = k*sp*dur; ts = max(0.6, min(1.7, sp/base))
    return (dist*ts/sp if sp > 0 else 0.0), (vf if u < 1 else 0.0)

def target_rz(e, pos, cam_p, others):
    """rz the character should hold when standing still (applies the visibility clamp)"""
    spec = e.get('rz', 'auto'); cam_a = ang_to(pos, cam_p)
    if spec in (None, 'auto', 'cam'): return cam_a, 'cam'
    if isinstance(spec, str) and spec.startswith('3q:') and spec[3:] in others:
        oa = ang_to(pos, others[spec[3:]]); return cam_a+wrap(oa-cam_a)/2, '3q'
    if isinstance(spec, str) and spec in others: r = ang_to(pos, others[spec]); how = 'other'
    elif isinstance(spec, (list, tuple)): r = ang_to(pos, V(spec)); how = 'point'
    else:
        try: r = float(spec); how = 'num'
        except (TypeError, ValueError): return cam_a, 'cam'
    if e.get('back'): return r, how
    off = wrap(r-cam_a)
    if abs(off) > MAXOFF: return cam_a+math.copysign(MAXOFF, off), how+'-clamped'
    return r, how

def actor_state(e, t, cam_p, others, D=None):
    """-> dict(x, y, rz, pose, tpose(time scale for leg cycle), note)"""
    x, y, moving, k, d = travel(e, t); pos = [x, y, 0]
    pose = e.get('pose', 'idle'); note = ''; ts = 1.0
    if moving and d and math.hypot(d[0], d[1]) > 0.3 and not e.get('backwards'):
        rz = ang_to([0, 0, 0], d); sp = speed(e)
        if e.get('glide') or e.get('ride'): return dict(x=x, y=y, rz=rz, pose=pose, ts=1.0, note='glide')   # skating / sliding: keep the pose, no leg cycle
        if pose == 'hold': pose = 'holdwalk'
        if pose not in MOVE_POSES: pose = 'run' if sp > 8 else 'walk'
        base = {'walk': WALK_SPEED, 'run': 12.0, 'zwalk': 3.0, 'holdwalk': WALK_SPEED}[pose]; ts = max(0.6, min(1.7, sp/base))
        wt, mv = gait(e, t, base); note = 'travel'
        t0 = e.get('toAt', 0)
        if eased(e) and t0 > 0 and 0 <= t-t0 < 0.35:   # Dec 16: turn INTO the walk (0.35 s) instead of snapping to the new heading
            h0, _ = target_rz(e, [e.get('x', 0), e.get('y', 0), 0], cam_p, others); u = smooth((t-t0)/0.35); rz = h0+wrap(rz-h0)*u
        return dict(x=x, y=y, rz=rz, pose=pose, ts=ts, wt=wt, mv=mv, note=note)
    else:
        rz, note = target_rz(e, pos, cam_p, others)
        if moving and e.get('backwards'):
            rz = e.get('rz', rz) if isinstance(e.get('rz'), (int, float)) else rz
            if pose not in MOVE_POSES: pose = 'walk'
        elif e.get('to'):
            pose = e.get('poseEnd', 'idle' if pose in ('walk', 'run') else 'zstand' if pose == 'zwalk' else 'hold' if pose == 'holdwalk' else pose)
            t_end = e.get('toAt', 0)+max(0.5, e.get('toDur', 2.0)); d = d or [0, 1, 0]
            if t_end <= t < t_end+0.4 and math.hypot(d[0], d[1]) > 0.3:      # ease from travel heading to the hold heading
                ta = ang_to([0, 0, 0], d); u = smooth((t-t_end)/0.4); rz = ta+wrap(rz-ta)*u
        elif pose in MOVE_POSES and not e.get('inplace'):
            pose = {'zwalk': 'zstand'}.get(pose, 'idle'); note += ' walk-without-to->idle'
    if e.get('turn'): rz = rz+180-180*min(1, max(0, (t-e.get('turnAt', 0.6))/0.5))
    return dict(x=x, y=y, rz=rz, pose=pose, ts=ts, note=note)
