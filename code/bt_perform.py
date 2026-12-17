# bt_perform.py - drives a Roblox avatar from a bt_act plan, frame by frame (bpy).
# Layers per frame:  base (idle / walk / run Roblox animation, per-character phase)
#   -> action (procedural gesture or Roblox emote) blended 0.25 s between beats, one-shots settle back
#   -> additive: head + torso look-at (gaze target), breathing, weight shifts, talk head-bobs, a 'take' on face changes
#   -> face decal: expression + blink + pupils toward the gaze target + lip flap from the voice while talking.
# Gesture angles are degrees in ROBLOX joint axes, composed R = Ry(y) @ Rz(z) @ Rx(x):
#   UpperArm x = raise forward, z = raise sideways (right arm +, mirrored for left), y = swing in/out horizontally
#   LowerArm x = bend elbow (toward the arm's front), z = bend in the arm's side plane
#   Head/UpperTorso x = look up / lean back (negative = down / forward), y = turn to the character's left
#   UpperLeg x = lift thigh forward, LowerLeg x negative = bend knee. 'root' = hips offset (studs, y up, z back)
import math, os, random, os
from mathutils import Matrix, Vector, Quaternion
import bt_avatar, bt_act, bt_face

B = {'RUA': 'RightUpperArm', 'RLA': 'RightLowerArm', 'RH': 'RightHand', 'LUA': 'LeftUpperArm', 'LLA': 'LeftLowerArm', 'LH': 'LeftHand',
     'Head': 'Head', 'UT': 'UpperTorso', 'LT': 'LowerTorso', 'RUL': 'RightUpperLeg', 'RLL': 'RightLowerLeg', 'LUL': 'LeftUpperLeg', 'LLL': 'LeftLowerLeg',
     'RF': 'RightFoot', 'LF': 'LeftFoot'}
UPPER = ('RUA', 'RLA', 'RH', 'LUA', 'LLA', 'LH', 'Head')

def R3(x, y, z):
    return Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(x), 3, 'X')

def sm(u): u = max(0.0, min(1.0, u)); return u*u*(3-2*u)
def back(u):   # ease-out with a small overshoot (snappy cartoon hit)
    u = max(0.0, min(1.0, u)); s = 1.7; u -= 1; return 1+u*u*((s+1)*u+s)
def both(d, side_r, x, y, z, side_l=None):
    d[side_r] = (x, y, z); d[side_l or ('L'+side_r[1:])] = (x, -y, -z); return d

# ---------------- gesture library: g(t since the beat, amt, ctx) -> {key: (x,y,z)} (+ 'root': (x,y,z)) ----------------
def _env(t, rise=0.22): return back(t/rise)
def g_gasp(t, a, c):
    e = _env(t, 0.18); tr = math.sin(t*38)*1.5*min(1, t*2)
    d = both({}, 'RUA', 60*e, 50*e, 0); both(d, 'RLA', 120*e, 0, 0); d['Head'] = (9*e+tr*0.5, 0, 0); d['UT'] = (7*e, 0, 0); d['root'] = (0, 0, 0.12*e); return d
def g_handshead(t, a, c):
    e = _env(t, 0.22); w = math.sin(t*5)*4
    d = both({}, 'RUA', 25*e, 15*e, 145*e); both(d, 'RLA', 20*e, 0, 85*e); d['Head'] = (-4*e, w, 0); d['UT'] = (4*e, 0, 0); return d
def g_facepalm(t, a, c):
    e = _env(t, 0.25); d = {'RUA': (62*e, 54*e, 0), 'RLA': (125*e, 0, 0), 'Head': (-20*e, -6*e, 0), 'UT': (-6*e, 0, 0)}
    d['LUA'] = (10*e, 0, -8*e); return d
def g_think(t, a, c):
    e = _env(t, 0.3); tap = math.sin(t*6)*3
    return {'RUA': (40*e, 50*e, 0), 'RLA': (140*e+tap, 0, 0), 'LUA': (30*e, -38*e, 0), 'LLA': (95*e, 0, 0), 'Head': (8*e, -10*e, 9*e), 'UT': (0, -6*e, 0)}
def g_shrug(t, a, c):
    e = _env(t, 0.25); k = 1-0.25*sm((t-0.6)/0.5)
    d = both({}, 'RUA', 8*e, -18*e, 32*e*k); both(d, 'RLA', 78*e, 0, -28*e); d['Head'] = (0, 0, 12*e*k); d['UT'] = (3*e, 0, 0); return d
def g_point(t, a, c):
    e = _env(t, 0.2); yaw = c.get('yaw', 0.0)      # target direction (deg, + = character's left, +-180 = behind)
    side = 'L' if yaw > 15 else 'R'; s = 1 if side == 'R' else -1; o = 'L' if side == 'R' else 'R'; A = abs(yaw)
    if A <= 80:
        ay = max(-75, min(75, yaw)); d = {f'{side}UA': (88*e, ay*e, 0), f'{side}LA': (6*e, 0, 0), 'Head': (2*e, ay*0.25*e, 0), 'UT': (0, ay*0.2*e, 0)}
    else:   # target behind: arm out to that side and back, over-the-shoulder point
        k = min(1.0, (A-80)/90); d = {f'{side}UA': ((60-75*k)*e, 0, s*80*e), f'{side}LA': (8*e, 0, 0), 'UT': (0, -s*10*k*e, 0)}
    d[f'{o}UA'] = (6*e, 0, -s*6*e)
    return d
def g_wave(t, a, c):
    e = _env(t, 0.22); w = math.sin(t*12)*26*min(1, t*3)
    return {'RUA': (12*e, 0, 150*e), 'RLA': (0, 0, (28+w)*e), 'Head': (0, 0, -7*e), 'UT': (0, 0, -3*e)}
def g_fistpump(t, a, c):
    u = t/0.9; up = math.sin(min(1, u)*math.pi)
    return {'RUA': (30*up, 0, 140*up), 'RLA': (0, 0, 60*up), 'LUA': (20*up, 0, -10*up), 'LLA': (60*up, 0, 0), 'Head': (10*up, 0, 0), 'root': (0, 0.55*abs(math.sin(min(1, u)*math.pi)), 0),
            'RUL': (40*up, 0, 0), 'RLL': (-60*up, 0, 0)}
def g_hips(t, a, c):
    e = _env(t, 0.25); d = both({}, 'RUA', -8*e, -42*e, 40*e); both(d, 'RLA', 85*e, 0, -45*e); d['Head'] = (4*e, 0, 7*e); d['UT'] = (3*e, 0, 0); return d
def g_cross(t, a, c):
    e = _env(t, 0.3); d = both({}, 'RUA', 36*e, 40*e, 6*e); both(d, 'RLA', 108*e, 0, 0); d['Head'] = (-3*e, 0, -5*e); d['UT'] = (2*e, 0, 0); return d
def g_nod(t, a, c):
    k = t/0.8; n = (-16*math.sin(min(1, k)*math.pi*2.0))*(1-k*0.4) if k < 1 else 0
    return {'Head': (n, 0, 0)}
def g_shake(t, a, c):
    k = t/0.9; y = 22*math.sin(min(1, k)*math.pi*3)*(1-min(1, k)) if k < 1 else 0
    return {'Head': (-3, y, 0), 'UT': (0, y*0.15, 0)}
def g_shiver(t, a, c):
    e = _env(t, 0.3); j = math.sin(t*44)*2.2
    d = both({}, 'RUA', 40*e, 56*e, 0); both(d, 'RLA', 110*e, 0, 0); d['Head'] = (-6*e+j*0.6, j*0.8, 0); d['UT'] = (-5*e, j*0.5, j*0.6)
    d['RUL'] = (6*e, 6*e, 0); d['LUL'] = (6*e, -6*e, 0); d['RLL'] = (-10*e, 0, 0); d['LLL'] = (-10*e, 0, 0); d['root'] = (0, -0.08*e, 0); return d
def g_hold(t, a, c):
    e = _env(t, 0.3); d = both({}, 'RUA', 45*e, 32*e, 0); both(d, 'RLA', 75*e, 0, 0); d['Head'] = (-3*e, 0, 0); return d
def g_read(t, a, c):
    e = _env(t, 0.3); d = both({}, 'RUA', 34*e, 30*e, 0); both(d, 'RLA', 62*e, 0, 0); d['Head'] = (-6*e, math.sin(t*1.3)*5, 0); return d   # letter at chest height: the face stays visible
def g_present(t, a, c):
    e = _env(t, 0.22); d = both({}, 'RUA', 38*e, -32*e, 14*e); both(d, 'RLA', 30*e, 0, 0); d['Head'] = (5*e, 0, 8*e); return d
def g_sneak(t, a, c):
    e = _env(t, 0.35); b = math.sin(t*4.5)
    d = both({}, 'RUA', 46*e, 20*e, 10*e); both(d, 'RLA', 96*e, 0, 0); d['UT'] = (-16*e, b*3, 0); d['Head'] = (12*e, -b*8, 0)
    d['RUL'] = (18*e, 0, 0); d['LUL'] = (18*e, 0, 0); d['RLL'] = (-30*e, 0, 0); d['LLL'] = (-30*e, 0, 0); d['root'] = (0, -0.18*e+0.04*b, 0); return d
def g_slump(t, a, c):
    e = _env(t, 0.5); br = math.sin(t*1.6)*2
    d = both({}, 'RUA', 2*e, 10*e, -4*e); both(d, 'RLA', 8*e, 0, 0); d['Head'] = (-24*e+br, 0, 4*e); d['UT'] = (-11*e+br*0.5, 0, 0); return d
def g_cower(t, a, c):
    e = _env(t, 0.25); j = math.sin(t*36)*1.5
    d = both({}, 'RUA', 100*e, 45*e, 10*e); both(d, 'RLA', 112*e, 0, 0); d['Head'] = (-22*e+j, 0, 0); d['UT'] = (-24*e, 0, j)
    for s in ('R', 'L'): d[f'{s}UL'] = (62*e, 0, 0); d[f'{s}LL'] = (-105*e, 0, 0)
    d['root'] = (0, -1.15*e, 0.25*e); return d
def g_jump(t, a, c):
    k = t/0.75; h = math.sin(min(1, k)*math.pi); pre = sm(t/0.12)*(1-min(1, k*3))
    d = both({}, 'RUA', 20*h, 0, 150*h); both(d, 'RLA', 0, 0, 20*h)
    for s in ('R', 'L'): d[f'{s}UL'] = (30*h+20*pre, 0, 0); d[f'{s}LL'] = (-55*h-30*pre, 0, 0)
    d['Head'] = (12*h, 0, 0); d['root'] = (0, 1.25*h-0.25*pre, 0); return d
def g_flinch(t, a, c):
    k = t/0.55; h = back(min(1, k/0.35)); rel = 1-0.45*sm((k-0.5)/0.5)
    d = both({}, 'RUA', 60*h*rel, 20*h*rel, 40*h*rel); both(d, 'RLA', 70*h*rel, 0, 0); d['Head'] = (14*h*rel, 0, 0); d['UT'] = (12*h*rel, 0, 0); d['root'] = (0, 0.18*math.sin(min(1, k)*math.pi), 0.35*h)
    return d
def g_knock(t, a, c):
    e = _env(t, 0.2); kn = max(0, math.sin(t*14))**3*22 if t < 1.6 else 0
    return {'RUA': (74*e, 14*e, 0), 'RLA': ((92-kn)*e, 0, 0), 'Head': (0, 0, 0), 'UT': (0, 0, 0)}
def g_post(t, a, c):
    k = t/0.9; r = sm(k/0.4); p = sm((k-0.45)/0.35)
    return {'RUA': (60*r+25*p, 10*r, 0), 'RLA': (80*r-70*p, 0, 0), 'UT': (-8*p, 0, 0), 'Head': (-6*p, 0, 0)}
def g_reach(t, a, c):
    e = _env(t, 0.3); d = both({}, 'RUA', 78*e, 8*e, 0); both(d, 'RLA', 12*e, 0, 0); d['UT'] = (-10*e, 0, 0); return d
def g_lookaround(t, a, c):
    y = math.sin(t*2.4)*40; return {'Head': (4, y, 0), 'UT': (0, y*0.25, 0)}
def g_clap(t, a, c):
    e = _env(t, 0.2); k = (math.sin(t*20)+1)/2
    d = both({}, 'RUA', 56*e, (30+10*k)*e, 0); both(d, 'RLA', 70*e, 0, 0); d['Head'] = (6*e, 0, 0); return d
def g_tremble(t, a, c):
    e = _env(t, 0.3); j = math.sin(t*40)*1.8; j2 = math.cos(t*33)*1.5
    d = both({}, 'RUA', 30*e, 46*e, 4*e); both(d, 'RLA', 100*e, 0, 0); d['Head'] = (-4*e+j*0.5, j2, 0); d['UT'] = (-4*e, j*0.6, j2*0.4)
    for s, sg in (('R', 1), ('L', -1)): d[f'{s}UL'] = (14*e, sg*5*e, 0); d[f'{s}LL'] = (-22*e+j, 0, 0)
    d['root'] = (0, -0.12*e, 0); return d
def g_sigh(t, a, c):
    k = t/1.2; up = math.sin(min(1, k/0.45)*math.pi/2)*(1-sm((k-0.45)/0.3)); dn = sm((k-0.5)/0.4)
    return {'UT': (6*up-8*dn, 0, 0), 'Head': (8*up-18*dn, 0, 0), 'RUA': (0, 0, 6*up), 'LUA': (0, 0, -6*up)}
def g_beckon(t, a, c):
    e = _env(t, 0.22); w = math.sin(t*9)*25
    return {'RUA': (60*e, 0, 14*e), 'RLA': ((70+w)*e, 0, 0), 'Head': (0, 0, 8*e)}
def g_stop(t, a, c):
    e = _env(t, 0.18); return {'RUA': (95*e, 4*e, 0), 'RLA': (40*e, 0, 0), 'UT': (8*e, 0, 0), 'Head': (6*e, 0, 0), 'root': (0, 0, 0.15*e)}
def g_hug(t, a, c):
    e = _env(t, 0.3); d = both({}, 'RUA', 66*e, 56*e, 0); both(d, 'RLA', 55*e, 0, 0); d['Head'] = (-6*e, 0, 10*e); return d
def g_laugh(t, a, c):
    e = _env(t, 0.25); b = abs(math.sin(t*9.5))
    d = {'UT': ((10+5*b)*e, 0, 0), 'Head': ((14+6*b)*e, 0, 0), 'RUA': (30*e, 30*e, 0), 'RLA': (84*e, 0, 0), 'LUA': (8*e, 0, (-24-6*b)*e), 'LLA': (40*e, 0, 0)}
    d['root'] = (0, 0.06*b*e, 0); return d
def g_cheer(t, a, c):
    e = _env(t, 0.2); b = abs(math.sin(t*7.5)); d = both({}, 'RUA', 18*e, 0, (150+8*b)*e); both(d, 'RLA', 0, 0, (18+10*b)*e)
    d['Head'] = (12*e, 0, 0); d['root'] = (0, 0.55*b*e, 0)
    for s in ('R', 'L'): d[f'{s}UL'] = (18*b*e, 0, 0); d[f'{s}LL'] = (-34*b*e, 0, 0)
    return d
def g_armsup(t, a, c):
    e = _env(t, 0.22); w = math.sin(t*5)*6; d = both({}, 'RUA', 20*e, 0, (132+w)*e); both(d, 'RLA', 0, 0, 16*e); d['Head'] = (14*e, 0, 0); return d
def g_tiphat(t, a, c):
    k = t/1.1; u = math.sin(min(1, k)*math.pi)
    return {'RUA': (40*u, 24*u, 70*u), 'RLA': (0, 0, 110*u), 'Head': (-14*u, 0, 6*u), 'UT': (-6*u, 0, 0)}
def g_float(t, a, c):
    b = math.sin(t*2.2); d = both({}, 'RUA', 10, 0, 16+4*b); both(d, 'RLA', 20, 0, 0)
    d['root'] = (0, 0.25+0.18*b, 0); d['RUL'] = (8, 0, 0); d['RLL'] = (-14, 0, 0); return d
def g_scratch(t, a, c):
    e = _env(t, 0.25); s = math.sin(t*14)*8
    return {'RUA': (30*e, 20*e, 130*e), 'RLA': (0, 0, (100+s)*e), 'Head': (-3*e, 0, -10*e)}
def g_peek(t, a, c):
    e = _env(t, 0.35); return {'UT': (-8*e, 0, 14*e), 'Head': (4*e, 0, 10*e), 'RUA': (30*e, 10*e, 0), 'RLA': (60*e, 0, 0), 'root': (0.2*e, -0.1*e, 0)}
def g_proud(t, a, c):
    e = _env(t, 0.3); d = g_hips(t, a, c); d['Head'] = (12*e, 0, 4*e); d['UT'] = (8*e, 0, 0); return d
def g_cry(t, a, c):
    e = _env(t, 0.3); s = math.sin(t*7)*4
    d = both({}, 'RUA', 62*e, 50*e, 0); both(d, 'RLA', 125*e, 0, 0); d['Head'] = (-18*e+s*0.5, 0, 0); d['UT'] = (-10*e+s*0.4, 0, 0); return d
def g_hush(t, a, c):
    e = _env(t, 0.22); return {'RUA': (55*e, 52*e, 0), 'RLA': (128*e, 0, 0), 'UT': (-8*e, 0, 0), 'Head': (-4*e, 0, 6*e)}
def g_aim(t, a, c):   # rifle at the shoulder, both hands on it, torso + arms turned/tilted onto the target (Dec 10)
    e = _env(t, 0.18); sway = math.sin(t*1.7)*0.8
    yw = max(-60, min(60, c.get('yaw', 0.0)*0.65)); pt = max(-25, min(25, c.get('pitch', 0.0)))
    return {'RUA': ((76+pt*0.8)*e, -8*e, 0), 'RLA': (18*e, 0, 0), 'LUA': ((52+pt*0.8)*e, 14*e, 0), 'LLA': (70*e, 0, 0),
            'Head': (6*e, -6*e+sway, 0), 'UT': (0, (yw-8)*e, 0)}
def g_hit(t, a, c):   # struck: snaps back, arms fly out, then sags
    k = _kern(t, 0.07, 0.5) if t < 0.6 else 0.0; s2 = 1-_kern(t-0.25, 0.2, 0.4)*0.0
    return {'UT': (20*k, 0, 6*k), 'Head': (26*k, 0, -8*k), 'RUA': (10*k, 0, 70*k), 'LUA': (10*k, 0, -70*k), 'RLA': (20*k, 0, 0), 'LLA': (20*k, 0, 0)}
def g_fall(t, a, c):   # arms flail up while the body tips over (the tip itself is done on the armature in Performer.frame)
    e = _env(t, 0.15); w = math.sin(t*14)*12*max(0.0, 1-t/0.7)
    return {'RUA': (40*e, 0, (120+w)*e), 'LUA': (40*e, 0, (-120-w)*e), 'RLA': (30*e, 0, 0), 'LLA': (30*e, 0, 0), 'Head': (10*e, 0, 0)}
def g_ready(t, a, c):   # low ready: rifle across the body, muzzle down-forward (default for gun holders)
    e = _env(t, 0.25); b = math.sin(t*1.3)*2
    return {'RUA': (48*e+b, -14*e, 0), 'RLA': (30*e, 0, 0), 'LUA': (52*e+b, 34*e, 0), 'LLA': (48*e, 0, 0), 'UT': (0, -5*e, 0)}
def g_fire(t, a, c):   # aim + recoil kicks (~9 shots/s); pair with fx muzzle + gunshot sfx
    d = g_aim(t, a, c); k = max(0.0, math.sin(t*2*math.pi*9))**6*4
    d['RUA'] = (d['RUA'][0]+k, d['RUA'][1], 0); d['LUA'] = (d['LUA'][0]+k, d['LUA'][1], 0); d['UT'] = (-k*0.6, d['UT'][1], 0); return d
# ---- Dec 12 (POV v2 'No Signal Today'): everyday family gestures
def g_call(t, a, c):     # phone at the right ear, a small nod while listening/talking
    e = _env(t, 0.22); n = math.sin(t*2.2)*3
    return {'RUA': (30*e, 62*e, 24*e), 'RLA': (142*e, 0, 0), 'Head': (n*e, 0, 10*e), 'UT': (0, 0, 3*e)}
def g_selfie(t, a, c):   # right arm up in front holding the phone, head tilted, little pose bobs
    e = _env(t, 0.22); b = math.sin(t*3.0)*4
    return {'RUA': (112*e, -18*e, 22*e), 'RLA': (14*e, 0, 0), 'Head': ((6+b)*e, 0, 12*e), 'UT': (0, 0, 4*e), 'LUA': (0, 0, -8*e)}
def g_type(t, a, c):     # both hands forward on a keyboard, fingers tapping
    e = _env(t, 0.25); j = math.sin(t*26)*3; j2 = math.cos(t*23)*3
    d = {'RUA': ((46+j)*e, 10*e, 0), 'LUA': ((46+j2)*e, -10*e, 0)}; both(d, 'RLA', 52*e, 0, 0); d['Head'] = (-6*e, 0, 0); return d
def g_shakeit(t, a, c):  # holds a device in both hands and shakes it (no signal!)
    e = _env(t, 0.15); j = math.sin(t*28)*9*e
    d = {'RUA': ((58+j)*e, 18*e, 0), 'LUA': ((58+j)*e, -18*e, 0)}; both(d, 'RLA', 48*e, 0, 0); d['Head'] = (-4*e, j*0.4, 0); d['UT'] = (j*0.3, 0, 0); return d
def g_phoneup(t, a, c):  # phone held up high hunting for signal, stretching on the toes
    e = _env(t, 0.25); w = math.sin(t*2.6)*10
    return {'RUA': (165*e, 0, (10+w)*e), 'RLA': (6*e, 0, 0), 'Head': (22*e, w*0.6*e, 0), 'UT': (8*e, 0, 0), 'root': (0, 0.25*e, 0)}
def g_pour(t, a, c):     # pours from a jug: arm forward, wrist tips over time
    e = _env(t, 0.3); tip = min(1, max(0, (t-0.3)/0.6))
    return {'RUA': (62*e, 6*e, (8+18*tip)*e), 'RLA': (36*e, 0, 0), 'LUA': (44*e, -10*e, 0), 'LLA': (60*e, 0, 0), 'UT': (-8*e, 0, 0), 'Head': (-10*e, 0, 0)}
def g_pull(t, a, c):     # crouched reach then a sharp yank back (pulling a plug)
    r = _env(t, 0.2); y = 1/(1+math.exp(-(t-0.45)*22))
    return {'RUA': ((70-55*y)*r, 6*r, 0), 'RLA': ((14+50*y)*r, 0, 0), 'UT': ((-18+22*y)*r, 0, 0), 'Head': (-8*r+10*y*r, 0, 0),
            'RUL': (24*r, 0, 0), 'LUL': (24*r, 0, 0), 'RLL': (-40*r, 0, 0), 'LLL': (-40*r, 0, 0), 'root': (0, -0.3*r, -0.15*y*r)}
def g_shove(t, a, c):    # left arm pushes sideways (out of the selfie)
    e = _env(t, 0.12); p = min(1, t/0.25)
    return {'LUA': (40*e, 0, (20+60*p)*e), 'LLA': (10*e, 0, 0), 'UT': (0, -10*p*e, 0), 'Head': (0, -6*e, 0)}
def g_later(t, a, c):    # 'later' hand raised palm out without looking, other hand still typing
    e = _env(t, 0.18); j = math.sin(t*24)*3
    return {'LUA': (70*e, -10*e, 30*e), 'LLA': (95*e, 0, 0), 'RUA': ((46+j)*e, 10*e, 0), 'RLA': (52*e, 0, 0), 'Head': (-6*e, 0, 0)}
def g_deal(t, a, c):     # deals cards with flicks of the right hand
    e = _env(t, 0.22); f = max(0, math.sin(t*9))**3
    return {'RUA': (52*e, (-8-24*f)*e, 0), 'RLA': (40*e, 0, 0), 'LUA': (46*e, 14*e, 0), 'LLA': (66*e, 0, 0), 'Head': (-12*e, 0, 0)}
def g_kick(t, a, c):     # sly little kick forward (pushing a cable under the sofa)
    k = math.sin(min(1, t/0.5)*math.pi)
    return {'RUL': (38*k, 0, 0), 'RLL': (-10*k, 0, 0), 'UT': (-4*k, 0, 0), 'LUA': (0, 0, -10*k)}
G = {k[2:]: v for k, v in globals().items() if k.startswith('g_')}

def stress_peaks(env, talk):
    """Dec 10 acting v2: syllable peaks of the voice (local maxima of the envelope inside talk windows), strongest ~40% = stressed.
    Head nods and hand beats land ONLY on these, so movement follows the words instead of a sine wobble."""
    if not env: return []
    e, r = env; pk = []
    for i in range(2, len(e)-2):
        t = i/r
        if not any(a <= t <= b for a, b in talk): continue
        v = float(e[i])
        if v > 0.42 and v >= max(e[i-2:i+3]):
            if pk and t-pk[-1][0] < 0.24:
                if v > pk[-1][1]: pk[-1] = (t, v)
                continue
            pk.append((t, v))
    if not pk: return []
    vs = sorted(v for _, v in pk); thr = vs[int(len(vs)*0.6)] if len(vs) > 2 else 0
    return [(t, v) for t, v in pk if v >= thr]

def _kern(dt, rise=0.1, fall=0.32):
    """0 -> 1 at dt=rise -> back to 0 at rise+fall (smooth); 0 outside"""
    if dt < 0 or dt > rise+fall: return 0.0
    return sm(dt/rise) if dt < rise else 1-sm((dt-rise)/fall)

def talk_gesture(t, peaks, ph):
    """beat gestures while speaking: a small hand lift + chin dip on each STRESSED syllable, alternating hands; still between"""
    d = {'RUA': (22, 10, 6), 'RLA': (55, 0, 0), 'LUA': (14, -8, -6), 'LLA': (40, 0, 0)}
    for n, (tp, v) in enumerate(peaks):
        k = _kern(t-tp+0.06)*min(1.0, v)
        if k <= 0: continue
        side = 'RUA' if (n+int(ph)) % 2 == 0 else 'LUA'; lo = 'RLA' if side == 'RUA' else 'LLA'
        a = d[side]; d[side] = (a[0]+16*k, a[1], a[2]); b = d[lo]; d[lo] = (b[0]+22*k, 0, 0)
    return d

def head_beats(t, peaks):
    """chin dip on stressed syllables (down 3.5 deg, back up with a 1 deg overshoot) - the only talk head motion"""
    x = 0.0
    for tp, v in peaks:
        dt = t-tp+0.05
        if -0.05 < dt < 0.6: x += -3.5*min(1.0, v)*_kern(dt, 0.09, 0.2) + 1.0*_kern(dt-0.29, 0.1, 0.2)
    return max(-5.0, min(3.0, x))

# ---------------- performer ----------------
def _blend(A, Bp, w):
    if w >= 1: return Bp
    if w <= 0: return A
    out = {}
    for b in bt_avatar.ORDER:
        ra, pa = A[b]; rb, pb = Bp[b]
        out[b] = (ra.to_quaternion().slerp(rb.to_quaternion(), w).to_matrix(), pa.lerp(pb, w))
    return out

QI = Quaternion()
ARMX = float(os.environ.get('BT_ARMX', '0'))   # rest = arms down at the sides; the idle's own swing is calmed by ra
def ARMS_DOWN(ra):   # rig rest = T-pose: drop the arms to the sides
    d = both({}, 'RUA', ARMX*ra, 0, 0); both(d, 'RLA', 8*ra, 0, 0); return d
def _add(L, d, w=1.0, only=None, calm=0.0):
    """additive gesture rotations on top of local pose L. calm: how much of the base rotation of the bones the
    gesture uses is removed first (a stylised idle twists the arms; a gesture must start from a neutral arm)"""
    out = dict(L)
    for k, v in d.items():
        if k == 'root':
            R, P = out['LowerTorso']; out['LowerTorso'] = (R, P+Vector(v)*w); continue
        if only and k not in only: continue
        b = B[k]; R, P = out[b]
        if calm > 0: R = R.to_quaternion().slerp(QI, calm*min(1.0, w*1.5)).to_matrix()
        out[b] = (R @ R3(v[0]*w, v[1]*w, v[2]*w), P)
    return out

class Performer:
    """one avatar in one shot: perf.frame(t, state_from_bt_orient, cam_pos, actor_positions)"""
    def __init__(self, ch, e, sh, idx, W, dur, ids, env, faces, style_key, seed):
        self.ch = ch; self.av = ch['av']; self.e = e; self.env = env; self.faces = faces; self.sk = style_key
        self.pl = bt_act.plan(e, sh, W, dur, ids, seed=seed)
        rnd = random.Random(seed*13+7); self.ph = rnd.uniform(0, 6); self.spd = rnd.uniform(0.85, 1.15)
        if sh.get('calm'): self.spd *= 0.55   # Dec 17: narrated long videos - slow, quiet idle (no busy default movement)
        self.idle = bt_avatar.emote(e.get('idleAnim', 'toy_idle'))   # neutral stance; life comes from the additive layer
        self.walk = {}; self.amt = e.get('amt', 1.0)
        self.look = Vector((0, 0, 0)); self.fc = ch.get('face')
        self.held = hand_prop(self.av, e.get('prop'), e) if e.get('prop') else None
        self.peaks = stress_peaks(env, self.pl['talk'])
    def _idle(self, t):
        L = bt_avatar.sample(self.idle, t*self.spd+self.ph)
        ra = self.e.get('relaxArms', 0.8)   # Dec 9: toy_idle holds the arms out like a toy; references stand relaxed, arms down
        if ra: L = _add(L, ARMS_DOWN(ra), 1.0, only=('RUA', 'LUA', 'RLA', 'LLA'), calm=1.0)
        return L
    def _base(self, st, t):
        if st['pose'] in ('walk', 'run', 'holdwalk', 'zwalk'):
            slug = bt_avatar.act(st['pose'])
            # Dec 16 (user: 'characters ki movement achi karo'): the leg cycle follows the distance really walked (no foot
            # sliding while speeding up / slowing down) and blends in from / out to the idle stance by the real speed
            wt = st.get('wt'); mv = st.get('mv', 1.0)
            W_ = bt_avatar.sample(bt_avatar.emote(slug), (wt if wt is not None else t*st['ts'])+self.ph)
            if mv < 0.999: W_ = _blend(self._idle(t), W_, sm(min(1.0, mv*1.6)))
            lean = -3.0 if st['pose'] == 'run' else -1.2   # a little forward lean sells the weight (-X = forward)
            W_ = _add(W_, {'UT': (lean*min(1.0, mv*1.4), 0, 0)})
            return W_, mv > 0.3
        return self._idle(t), False
    def _beat_pose(self, beat, t, base, moving, ctx):
        tb, a, f, o = beat; tl = t-tb
        if tb <= 0.02 and not bt_act.ACTIONS.get(a, ('', None, None))[2]: tl += 1.5   # holds that start the shot are already in place (no group arm-raise at frame 0)
        if a in ('emote', 'dance'):
            slug = o.get('slug') or {'dance': 'floss_dance'}.get(a, 'stylish_idle')
            return bt_avatar.sample(bt_avatar.emote(slug), tl, speed=o.get('speed', 1.0))
        g = G.get(a)
        if not g:
            if a == 'talk' or self._talking(t): return _add(base, talk_gesture(t, self.peaks, self.ph), 1.0)
            return base
        d = g(tl, o.get('amt', self.amt), ctx); w = o.get('amt', self.amt)
        L = bt_act.ACTIONS.get(a, ('', None, None))[2]
        if L and tl > L: w *= 1-sm((tl-L)/0.3)            # one-shot: settle back to the base
        return _add(base, d, w, UPPER if moving else None, calm=0.85)
    def _talking(self, t): return any(a <= t <= b for a, b in self.pl['talk'])
    def _env(self, t):
        if not self.env: return 0.0
        e, r = self.env; i = int(t*r)
        if not (0 <= i < len(e)): return 0.0
        return float(max(e[max(0, i-1):i+2]))
    def frame(self, t, st, cam_p, pos):
        av = self.av; arm = av['arm']; beats = [b for b in self.pl['beats'] if b[1] != '_shift' and b[1] != 'keep']
        base, moving = self._base(st, t)
        # target yaw for pointing etc.
        tgt = self._target(t, cam_p, pos)
        yp = self._yaw_pitch(tgt) if tgt is not None else (0.0, 0.0)
        ctx = {'yaw': yp[0], 'pitch': yp[1]}
        if os.environ.get('BT_DEBUG'): print('DBG', self.e.get('id'), round(t, 2), 'yaw', round(ctx['yaw'], 1), 'tgt', tuple(round(v, 1) for v in tgt) if tgt is not None else None, 'rz', round(math.degrees(self.av['arm'].rotation_euler.z), 1))
        i = max([k for k, b in enumerate(beats) if b[0] <= t] or [0])
        cur = self._beat_pose(beats[i], t, base, moving, ctx)
        tl = t-beats[i][0]
        if i > 0 and tl < 0.28 and beats[i][0] > 0.02:
            prev = self._beat_pose(beats[i-1], t, base, moving, ctx); cur = _blend(prev, cur, sm(tl/0.28))
        if self.e.get('ride'):   # seated on a bike (bt_ride): legs pedal, hands on the bars unless a gesture uses the arms
            import bt_ride, bt_orient
            x_, y_, mv, kk, dd = bt_orient.travel(self.e, t)
            dist = kk*math.hypot(dd[0], dd[1]) if dd else 0.0
            if self.e.get('pedal'): dist += t*self.e['pedal']
            pedal = dist/(bt_ride.WR*self.av['J']['LowerTorso'].z/1.99)*0.55
            def gest(b): return b[1] in G and b[1] not in ('talk',)
            g_now = gest(beats[i]); g_prev = i > 0 and gest(beats[i-1]); u = sm(tl/0.28) if beats[i][0] > 0.02 else 1.0
            L = bt_act.ACTIONS.get(beats[i][1], ('', None, None))[2]
            if g_now and L and tl > L: bars = sm((tl-L)/0.3)
            elif g_now: bars = 1-u if g_prev is False else 0.0
            else: bars = u if g_prev else 1.0
            rp = bt_ride.ride_pose(t, self.ph, pedal, bars)
            legs = {k: v for k, v in rp.items() if k in ('RUL', 'RLL', 'LUL', 'LLL', 'root')}
            arms = {k: v for k, v in rp.items() if k not in legs}
            cur = _add(cur, legs, 1.0, calm=1.0)
            if bars > 0: cur = _add(cur, arms, 1.0, calm=0.9*bars)
        if self.e.get('sit'):   # Dec 11: seated on a sofa/chair (char key "sit": true or seat height; place with "z" so the hips rest on the seat)
            sw = self.e.get('swing', 0.0); kick = math.sin(t*5.0+self.ph)*sw
            legs = {'RUL': (86, 4, 0), 'LUL': (86, -4, 0), 'RLL': (-80-10*kick, 0, 0), 'LLL': (-80+10*kick, 0, 0)}
            cur = _add(cur, legs, 1.0, calm=1.0)
        # additive life: breathing, weight shift beats, look-at, takes on face changes, talk bobs
        add = {'UT': (math.sin(t*2.3+self.ph)*1.2, 0, 0)}
        for tb, a, f, o in self.pl['beats']:
            if a == '_shift' and 0 <= t-tb < 1.2:
                k = math.sin((t-tb)/1.2*math.pi); add['root'] = (0.08*k, 0, 0); add['UT'] = (add['UT'][0], 0, -2*k); add['Head'] = (0, 0, 1.2*k)
        for tf, fx in self.pl['faces'][1:]:
            if 0 <= t-tf < 0.35:
                k = math.sin((t-tf)/0.35*math.pi); h = add.get('Head', (0, 0, 0)); add['Head'] = (h[0]+3.5*k, h[1], h[2])
        if self._talking(t):
            h = add.get('Head', (0, 0, 0)); add['Head'] = (h[0]+head_beats(t, self.peaks), h[1], h[2])
        cur = _add(cur, add)
        yaw = pitch = 0.0
        if tgt is not None and not self.e.get('noLook'):
            yaw, pitch = self._yaw_pitch(tgt)
            # blend gaze switches over 0.35 s
            lt = [l for l in self.pl['looks'] if l[0] <= t]
            if len(lt) > 1 and t-lt[-1][0] < 0.35:
                pt = self._resolve(lt[-2][1], cam_p, pos)
                if pt is not None:
                    y0, p0 = self._yaw_pitch(pt); u = sm((t-lt[-1][0])/0.35); yaw = y0+(yaw-y0)*u; pitch = p0+(pitch-p0)*u
            tg_now = ([l for l in self.pl['looks'] if l[0] <= t] or self.pl['looks'][:1])[-1][1] if self.pl['looks'] else 'cam'
            # Dec 10: low cameras (z 2-3.5) made every 'look cam' a head-down stare. Looking at the lens/a person = eye-line:
            # pitch -6..+10. Only an explicit low point (a clue on the ground, z < 2.5) may pull the head down, max -18.
            low = isinstance(tg_now, (list, tuple)) and len(tg_now) > 2 and tg_now[2] < 2.5
            hy = max(-55, min(55, yaw)); hp = max(-18 if low else -6, min(10 if tg_now in (None, 'cam') else 18, pitch))
            k = 0.0 if beats[i][1] in ('emote', 'dance', 'cower', 'nod', 'shake', 'lookaround') else 1.0
            if beats[i][1] in ('aim', 'fire') and not self.e.get('back'): k = 0.4   # film cheat: torso + rifle point at the target, the face stays 3/4 to the lens
            cur = _add(cur, {'Head': (hp*0.75*k, hy*0.72*k, 0), 'UT': (0, hy*0.25*k, 0)})
        bt_avatar.apply(av, cur)
        fb = [b for b in beats if b[1] == 'fall' and b[0] <= t]
        if fb:   # tip over backwards around the feet, a small bounce, lie flat face up (Roblox 'oof')
            u = (t-fb[-1][0])/0.55; k = sm(u) if u < 1 else 1.0+0.06*math.sin(min(1.0, u-1)*math.pi*2)*max(0.0, 1-(u-1)*2)
            ang = -86*k; arm.rotation_euler = (math.radians(ang), 0, arm.rotation_euler.z)
            arm.location = (arm.location.x, arm.location.y, 0.5*self.av['J']['LowerTorso'].z/1.99*min(1.0, k))
        if self.held:   # letter in the hand only while reading / holding / posting it
            a = beats[i][1]; show = a in ('read', 'hold', 'post', 'reach', 'present', 'hug', 'call', 'selfie', 'shakeit', 'phoneup', 'pour', 'deal', 'type') and not (a == 'post' and tl > 0.62)
            if self.e.get('propShow') == 'always': show = True
            if t < self.e.get('propAt', -1): show = False
            if t >= self.e.get('propUntil', 1e9): show = False
            if self.held.get('_barrel'):   # real gun: relaxed in the hand, or pointed EXACTLY at the target while aiming
                from mathutils import Matrix as _M
                self.held.matrix_basis = _M([self.held['_basis'][r*4:r*4+4] for r in range(4)])
                if show and a in ('aim', 'fire') and tgt is not None:
                    import bpy as _b, bt_vfx as _v
                    _b.context.view_layer.update(); pb = arm.pose.bones['RightHand']
                    hand = arm.matrix_world @ ((pb.head+pb.tail)/2)
                    o_ = beats[i][3] if len(beats[i]) > 3 else {}
                    aimz = 3.3 if isinstance(self._look_now(t), str) else Vector(tgt).z   # a point target (detonator) is hit exactly
                    _v.point_gun(self.held, hand, (tgt[0], tgt[1], aimz))
                if not show: self.held.scale = (0.001, 0.001, 0.001)
            else:
                bs = self.held.get('bs') or tuple(self.held.scale); self.held['bs'] = bs
                self.held.scale = bs if show else (0.001, 0.001, 0.001)
                for c_ in self.held.children:   # phone glow off when the phone is put away
                    if c_.type == 'LIGHT': c_['e0'] = c_.get('e0', c_.data.energy); c_.data.energy = c_['e0'] if show else 0.0
            if os.environ.get('BT_PROBE') and not self.held.get('_barrel'):
                import bpy as _b; _b.context.view_layer.update(); print('PROBE', self.e.get('id'), round(t, 2), [round(v, 2) for v in self.held.matrix_world.translation])
            if self.held.get('flash'):
                import bt_vfx
                firing = show and a == 'fire'; bt_vfx.muzzle(self.held, firing, t)
                o = beats[i][3] if len(beats[i]) > 3 else {}
                if tgt is not None or not firing:   # visible bullet streak muzzle -> target + impact flash
                    aim_pt = Vector(tgt) if tgt is not None else None
                    if aim_pt is not None: aim_pt = Vector((aim_pt.x, aim_pt.y, 3.3 if isinstance(self._look_now(t), str) else aim_pt.z))
                    bt_vfx.tracer(self.held, aim_pt, firing, t, hit=bool(o.get('hit')), seed=int(self.ph*1000))

        # face
        if self.fc:
            ex = self.pl['faces'][0][1]
            for tf, fx in self.pl['faces']:
                if tf <= t: ex = fx
            bl = 0.0
            for tb in self.pl['blinks']:
                d = abs(t-tb-0.06)
                if d < 0.09: bl = max(bl, 1.0 if d < 0.045 else 0.5)
            gx = max(-1, min(1, yaw/38.0)); gy = max(-1, min(1, pitch/28.0))
            mouth = None
            if self._talking(t):
                ev = self._env(t); cl = bt_face.EXPR.get(ex, bt_face.EXPR['neutral'])[2]; op = bt_face.OPEN_FOR.get(cl, ('smallopen', 'open'))
                mouth = op[1] if ev > 0.6 else op[0] if ev > 0.22 else None
            self.fc['tex'].image = self.faces.get(self.sk, self.fc['skincol'], ex, bl, (gx, gy), mouth)
    def _look_now(self, t):
        tg = self.pl['looks'][0][1]
        for tl, x in self.pl['looks']:
            if tl <= t: tg = x
        return tg
    def _resolve(self, tg, cam_p, pos):
        if tg in (None, 'cam'): return Vector(cam_p)
        if isinstance(tg, str): return Vector(pos[tg]) if tg in pos else Vector(cam_p)
        return Vector((tg[0], tg[1], tg[2] if len(tg) > 2 else 4.4))
    def _target(self, t, cam_p, pos):
        tg = self.pl['looks'][0][1]
        for tl, x in self.pl['looks']:
            if tl <= t: tg = x
        return self._resolve(tg, cam_p, pos)
    def _yaw_pitch(self, P):
        arm = self.av['arm']; hj = self.av['J']['Head']
        loc = arm.matrix_basis.inverted() @ Vector(P) - (hj+Vector((0, 0, 0.6)))   # basis = world (no parent), no depsgraph update needed
        r = bt_avatar.AT @ loc            # Roblox local: forward = -Z, left = -X
        yaw = math.degrees(math.atan2(-r.x, -r.z)); pitch = math.degrees(math.atan2(r.y, math.hypot(r.x, r.z)))
        return yaw, pitch                  # behind = +-180; head/torso clamp it, point() turns it into an over-the-shoulder point

def hand_prop(av, kind, e=None):
    """a letter held in the right hand (bone-parented; shown/hidden per beat)"""
    import bpy
    if kind == 'teddy':   # cycle01: teddy bear in the right hand
        import bt_ride
        k = av['J']['LowerTorso'].z/1.99   # held against the chest (bone UpperTorso), so hug/hold/armsup never put it over the face
        ob = bt_ride.teddy((0, -0.95*k, 2.05*k), 0, 0.8*k, av['arm'].name+'_teddy'); bpy.context.view_layer.update()
        mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'UpperTorso'
        bpy.context.view_layer.update(); ob.matrix_world = mw
        return ob
    if kind == 'tray':   # Dec 16 (Change of Seat): lunch tray carried in front of the chest with both hands (bone UpperTorso)
        import bt_school
        k = av['J']['LowerTorso'].z/1.99; ob = bt_school.tray(0, -1.25*k, 0, name=av['arm'].name+'_tray', z=2.55*k)
        ob.scale = (0.7*k, 0.7*k, 0.7*k); bpy.context.view_layer.update()
        mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'UpperTorso'
        bpy.context.view_layer.update(); ob.matrix_world = mw
        return ob
    if kind == 'juice':   # juice box in the right hand
        import bt_school
        k = av['J']['LowerTorso'].z/1.99; h = av['J']['RightHand']
        ob = bt_school.juicebox(h[0], h[1]-0.35*k, h[2]-0.35*k, name=av['arm'].name+'_juice'); ob.scale = (0.9*k,)*3; bpy.context.view_layer.update()
        mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'RightHand'
        bpy.context.view_layer.update(); ob.matrix_world = mw
        return ob
    if kind == 'detonator':   # Dec 10 (ep2): yellow hand detonator, red LED, held up in the right hand
        import bt_rail
        k = av['J']['LowerTorso'].z/1.99; d = bt_rail.detonator({'s': 0.9*k}); ob = d['root']
        h = av['J']['RightHand']; ob.location = Vector(h)+Vector((0, -0.35*k, 0.25*k)); bpy.context.view_layer.update()
        mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'RightHand'
        bpy.context.view_layer.update(); ob.matrix_world = mw
        return ob
    if kind == 'radio':   # Dec 11 (snow03): walkie-talkie in the right hand, LED on, screen 'TX ON'
        import bt_rail
        k = av['J']['LowerTorso'].z/1.99; d = bt_rail.radio({'s': 0.6*k, 'screen': 'TX ON', 'x': 0, 'y': 0, 'z': 0}); ob = d['root']
        d['ledmat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 12.0
        h = av['J']['RightHand']; ob.location = Vector(h)+Vector((0, -0.4*k, -0.75*k)); bpy.context.view_layer.update()
        mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'RightHand'
        bpy.context.view_layer.update(); ob.matrix_world = mw
        return ob
    if kind and kind.startswith('gun:'):   # real gun (bt_vfx, Quaternius CC0) in the right hand
        import bt_vfx
        k = av['J']['LowerTorso'].z/1.99; ob = bt_vfx.gun(kind[4:], 3.6*k)
        if not ob: return None
        # Dec 10: the rifle lies ALONG the forearm (rest = arm down -> muzzle down, 15 deg forward). Raising the arm to
        # aim then points the muzzle at the target; before, a forward-pointing rest gun ended up vertical when aiming.
        from mathutils import Matrix
        ob.matrix_world = Matrix.Rotation(math.radians(75), 4, 'X') @ ob.matrix_world
        dvec = Vector((0, -math.sin(math.radians(15)), -math.cos(math.radians(15))))
        h = av['J']['RightHand']; ob.location = Vector(h)+dvec*(0.85*k)+Vector((0, -0.25*k, 0)); bpy.context.view_layer.update()
        mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'RightHand'
        bpy.context.view_layer.update(); ob.matrix_world = mw
        ob['_basis'] = [v for row in ob.matrix_basis for v in row]   # the relaxed in-hand pose (restored when not aiming)
        return ob
    if kind in ('jug', 'plug'):   # Dec 12: juice jug (downloaded model when the pack has it) / a pulled power plug with a cable tail
        import bt_home
        k = av['J']['LowerTorso'].z/1.99; ob = bpy.data.objects.new(av['arm'].name+'_'+kind, None); bpy.context.scene.collection.objects.link(ob)
        if kind == 'jug':
            m = bt_home._m(f'{bt_home.PH}/jug_01', (0, 0, 0), 90, h=1.1*k, name=av['arm'].name+'_jugm')
            if not m:
                bpy.ops.mesh.primitive_cylinder_add(radius=0.42*k, depth=1.4*k, location=(0, 0, 0.7*k)); m = bpy.context.object
                mt = bpy.data.materials.new('jug'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1.0, 0.55, 0.15, 1); m.data.materials.append(mt)
            m.parent = ob; m.location = (0, 0, -0.75*k)
        else:
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); pl = bpy.context.object; pl.scale = (0.32*k, 0.22*k, 0.45*k)
            mt = bpy.data.materials.new('plug'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.92, 0.92, 0.9, 1); pl.data.materials.append(mt); pl.parent = ob
            for dx in (-0.08, 0.08):
                bpy.ops.mesh.primitive_cube_add(size=1, location=(dx*k, 0, 0.3*k)); pin = bpy.context.object; pin.scale = (0.03*k, 0.06*k, 0.18*k); pin.parent = ob
            bpy.ops.mesh.primitive_cylinder_add(radius=0.06*k, depth=1.6*k, location=(0, 0, -1.0*k)); cb = bpy.context.object
            mb = bpy.data.materials.new('cab'); mb.use_nodes = True; mb.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.05, 0.05, 0.06, 1); cb.data.materials.append(mb); cb.parent = ob
        h = av['J']['RightHand']; ob.location = Vector(h)+Vector((0, -0.3*k, -0.15*k)); bpy.context.view_layer.update()
        mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'RightHand'
        bpy.context.view_layer.update(); ob.matrix_world = mw
        return ob
    if kind in ('phone', 'cards'):   # Dec 11 (POV wifi01): glowing phone / a fan of playing cards in the right hand
        k = av['J']['LowerTorso'].z/1.99; ob = bpy.data.objects.new(av['arm'].name+'_'+kind, None); bpy.context.scene.collection.objects.link(ob)
        def box(sz, loc, col, em=0.0, rz=0.0):
            bpy.ops.mesh.primitive_cube_add(size=1, location=loc); c = bpy.context.object; c.scale = sz; c.rotation_euler = (0, rz, 0)
            m = bpy.data.materials.new(kind+'_m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
            b.inputs['Base Color'].default_value = col+(1,); b.inputs['Roughness'].default_value = 0.35
            if em: b.inputs['Emission Color'].default_value = col+(1,); b.inputs['Emission Strength'].default_value = em
            c.data.materials.append(m); c.parent = ob; return c
        if kind == 'phone':
            import bt_home   # Dec 12: real iPhone model (user: 'phone download karo'), screen side toward the holder
            ip = bt_home._m(f'{bt_home.SF}/apple_iphone_13_pro_max_4328de.glb', (0, 0, -0.6*k), 180, h=1.2*k, name=av['arm'].name+'_iphone')   # screen toward the lens side (story: we read the screen)
            if ip: ip.parent = ob
            else: box((0.62*k, 0.05*k, 1.15*k), (0, 0, 0), (0.05, 0.05, 0.06))
            sc = box((0.54*k, 0.01*k, 1.1*k), (0, -0.045*k, 0), (0.35, 0.6, 1.0), 6.0) if ip else box((0.54*k, 0.08*k, 1.02*k), (0, 0, 0), (0.35, 0.6, 1.0), 6.0)   # screen faces the holder
            img = e.get('screen') if isinstance(e, dict) else None
            if img:   # Dec 12: real screen content ('No Internet', chat) on the glowing screen
                mt = sc.data.materials[0]; nt = mt.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(bt_home.rel(img), check_existing=True)
                b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.6
            bpy.ops.object.light_add(type='POINT', location=(0, -0.6*k, 0.2*k)); L = bpy.context.object; L.data.energy = 40*k*k; L.data.color = (0.5, 0.72, 1.0); L.data.shadow_soft_size = 0.3; L.parent = ob; L['phonelight'] = 1
        else:
            for i, (col) in enumerate(((0.95, 0.95, 0.92), (0.95, 0.95, 0.92), (0.95, 0.2, 0.2), (0.95, 0.95, 0.92), (0.95, 0.2, 0.2))):
                box((0.42*k, 0.01*k, 0.62*k), (0.09*k*(i-2), -0.012*k*i, 0.02*k*abs(i-2)), col, 0.15, math.radians(14*(i-2)))
        h = av['J']['RightHand']; ob.location = Vector(h)+Vector((0, -0.42*k, -0.3*k)); ob.rotation_euler = (math.radians(-60), 0, 0); bpy.context.view_layer.update()
        mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'RightHand'
        bpy.context.view_layer.update(); ob.matrix_world = mw
        return ob
    if kind in ('baton', 'medal', 'clipboard', 'banner'):   # Dec 16 (Long #1 'The Slowest Kid'): sports props (bt_track)
        import bt_track
        k = av['J']['LowerTorso'].z/1.99
        if kind == 'banner':   # big 'GO LEO!!' banner held up over the head with both hands (bone UpperTorso)
            ob = bt_track.banner_obj(e.get('bannerImg', 'img/banner.png') if isinstance(e, dict) else 'img/banner.png', 7.0*k, 2.6*k, av['arm'].name+'_banner')
            ob.location = (0, -0.9*k, 6.6*k); bpy.context.view_layer.update()
            mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'UpperTorso'
            bpy.context.view_layer.update(); ob.matrix_world = mw
            return ob
        ob = {'baton': bt_track.baton_obj, 'medal': bt_track.medal_obj, 'clipboard': bt_track.clipboard_obj}[kind](k, av['arm'].name+'_'+kind)
        h = av['J']['RightHand']
        off = {'baton': (0, -0.25*k, -0.35*k), 'medal': (0, -0.45*k, -0.2*k), 'clipboard': (0.1*k, -0.45*k, -0.1*k)}[kind]
        ob.location = Vector(h)+Vector(off); bpy.context.view_layer.update()
        mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'RightHand'
        bpy.context.view_layer.update(); ob.matrix_world = mw
        return ob
    if kind == 'paper' and e and e.get('paperImg'):   # Dec 17 repcard01: a sheet with a real image (report card), held up at chest height facing the lens
        import bt_home
        J = av['J']; h = J['RightHand']
        bpy.ops.mesh.primitive_plane_add(size=1); ob = bpy.context.object; ob.name = av['arm'].name+'_paper'; ob.scale = (0.85, 1.1, 1)
        ob.rotation_euler = (math.radians(90), 0, 0)
        m = bpy.data.materials.new('paper_m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(bt_home.rel(e['paperImg']), check_existing=True); nt.links.new(t.outputs[0], b.inputs['Base Color'])
        nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.35; b.inputs['Roughness'].default_value = 0.85
        ob.data.materials.append(m)
        ob.location = Vector(h)+Vector((0.25, -0.35, 0.25)); bpy.context.view_layer.update()
        mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'RightHand'
        bpy.context.view_layer.update(); ob.matrix_world = mw
        return ob
    if kind != 'letter': return None
    J = av['J']; h = J['RightHand']
    me = bpy.data.meshes.new('heldletter'); w, t, ht = 0.95, 0.04, 0.62
    v = [(-w/2, -t, -ht/2), (w/2, -t, -ht/2), (w/2, t, -ht/2), (-w/2, t, -ht/2), (-w/2, -t, ht/2), (w/2, -t, ht/2), (w/2, t, ht/2), (-w/2, t, ht/2)]
    f = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me.from_pydata(v, [], f); ob = bpy.data.objects.new(av['arm'].name+'_letter', me); bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new('heldletter_m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.82, 0.72, 0.52, 1); b.inputs['Roughness'].default_value = 0.8
    b.inputs['Emission Color'].default_value = (1, 0.85, 0.6, 1); b.inputs['Emission Strength'].default_value = 0.25
    me.materials.append(m)
    ob.location = Vector(h)+Vector((0.3, -0.3, -0.35)); bpy.context.view_layer.update()
    mw = ob.matrix_world.copy(); ob.parent = av['arm']; ob.parent_type = 'BONE'; ob.parent_bone = 'RightHand'
    bpy.context.view_layer.update(); ob.matrix_world = mw
    return ob

def envelope(path, fps):
    """voice loudness (0..1) sampled at 2*fps"""
    import os
    if not path or not os.path.exists(path): return None
    import soundfile as sf, numpy as np
    x, sr = sf.read(path); x = x.mean(1) if x.ndim > 1 else x; hop = int(sr/fps/2)
    e = np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0, len(x), hop)]); e = e/(np.percentile(e, 95)+1e-9)
    return (np.clip(e, 0, 1.2), fps*2)
