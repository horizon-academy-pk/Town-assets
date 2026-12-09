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
        L = V(cam['l%d' % j]); p = add(L, mul(sub(V(cam['p%d' % j]), L), K)); p[2] = max(0.7, p[2]); P.append(p)
    p = lerp(P[0], P[1], e); l = lerp(V(cam['l0']), V(cam['l1']), e)
    if cam.get('orbit'):
        a = math.radians(cam['orbit'][0]+(cam['orbit'][1]-cam['orbit'][0])*e); r = cam.get('r', 10); L0 = V(l)
        p = add(L0, [math.sin(a)*r, -math.cos(a)*r, cam.get('h', 2)])
    return p, l

def project(p, l, lens, pt, aspect=9/16):
    """screen coords of world point pt: (x, y) in -1..1 (y up), depth; None if behind the camera"""
    f = norm(sub(l, p)); up = [0, 0, 1]
    r = norm([f[1]*up[2]-f[2]*up[1], f[2]*up[0]-f[0]*up[2], f[0]*up[1]-f[1]*up[0]])
    u = [r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0]]
    d = sub(pt, p); z = dot(d, f)
    if z <= 0.05: return None
    tv = (SENSOR/2)/lens; th = tv*aspect            # portrait: the sensor spans the height
    return dot(d, r)/z/th, dot(d, u)/z/tv, z

# ---------------- actors ----------------
def travel(e, t):
    """(x, y, moving, k, dir) at shot time t"""
    x, y = e.get('x', 0), e.get('y', 0)
    if not e.get('to'): return x, y, False, 1.0, None
    t0 = e.get('toAt', 0); dur = max(0.5, e.get('toDur', 2.0)); k = max(0.0, min(1.0, (t-t0)/dur))
    if e.get('ease') == 'out': k = 1-(1-k)**2   # slows down to a stop (bike rolling out)
    tx, ty = e['to'][0], e['to'][1]; d = [tx-x, ty-y, 0]
    return x+d[0]*k, y+d[1]*k, 0 < k < 1 or (k == 0 and t0 <= 0), k, d

def speed(e):
    if not e.get('to'): return 0.0
    return math.hypot(e['to'][0]-e.get('x', 0), e['to'][1]-e.get('y', 0))/max(0.5, e.get('toDur', 2.0))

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
        note = 'travel'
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
