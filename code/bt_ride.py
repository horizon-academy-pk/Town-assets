# bt_ride.py - bicycles for Roblox avatars (riding pose + pedalling), the giant toon monster and the teddy bear.
# Dec 5 2026, "In this town we've been cycling for 100 years" (cycle01).
#   char key  "ride": true | "#colour"  -> the avatar sits on a bike that moves/turns with it, wheels spin, legs pedal,
#             hands on the bars unless a gesture beat (point, wave, fistpump...) uses the arms.
#   prop      {"type":"bike","x","y","rz","s","c","fall":true}            parked / dropped bike
#   prop      {"type":"monster","x","y","rz","s","to","toDur","toAt","roar":[t..],"mood":[[t,"angry|happy|sad|surprised|calm"]],
#              "look":"cam"|[x,y,z],"kneel":[t,dur],"give":[t,dur],"hold":"teddy","stomp":true,"wave":[t..],"bike":true}
#   prop      {"type":"teddy","x","y","z","rz","s","fall":true}
import bpy, math
from mathutils import Vector, Matrix
from bt_lib import mat, _cube, _cyl
import bt_orient

def _m(name, col, rough=0.6, metal=0, emit=None, es=3):
    return bpy.data.materials.get(name) or mat(name, col, rough, metal, emit, es)

def tube(a, b, r, m, v=10):
    a, b = Vector(a), Vector(b); d = b-a
    o = _cyl(r, d.length, (a+b)/2, m, v=v); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return o

def _par(objs, root):
    for o in objs:
        if o.parent is None: o.parent = root
        o['world'] = 1

# ---------------- bicycle ----------------
# geometry for a kid avatar (hip at z 1.99): front = -Y. Seat top z 2.2, crank (0,-0.6,0.85), wheels r 0.85.
WR = 0.85; CRANK = Vector((0, -0.6, 0.85)); FRONT = Vector((0, -2.05, WR)); REAR = Vector((0, 1.45, WR))
def bike(col='#e83a3a', name='bike'):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    fr = _m(f'bk_{col}', col, 0.35, 0.2); blk = _m('bk_tyre', '#16161a', 0.85); chrome = _m('bk_chrome', '#d8d8dc', 0.25, 0.9)
    seat = _m('bk_seat', '#2a2228', 0.6); grip = _m('bk_grip', '#1e1e22', 0.7)
    parts = []; wheels = []
    for c in (FRONT, REAR):
        w = bpy.data.objects.new('bk_wheel', None); bpy.context.scene.collection.objects.link(w); w.location = c; w.parent = root
        bpy.ops.mesh.primitive_torus_add(major_radius=WR-0.08, minor_radius=0.1, major_segments=28, minor_segments=8, location=(0, 0, 0), rotation=(0, math.pi/2, 0))
        t = bpy.context.object; t.data.materials.append(blk); t.parent = w
        bpy.ops.mesh.primitive_torus_add(major_radius=WR-0.2, minor_radius=0.035, major_segments=28, minor_segments=6, location=(0, 0, 0), rotation=(0, math.pi/2, 0))
        rr = bpy.context.object; rr.data.materials.append(chrome); rr.parent = w
        for k in range(6):   # spokes
            a = k/6*math.pi; s = tube((0, -math.cos(a)*(WR-0.22), -math.sin(a)*(WR-0.22)), (0, math.cos(a)*(WR-0.22), math.sin(a)*(WR-0.22)), 0.018, chrome, 4); s.parent = w
        h = _cyl(0.12, 0.3, (0, 0, 0), chrome, (0, math.pi/2, 0), 10); h.parent = w
        for o in (t, rr, h): o['world'] = 1
        wheels.append(w); w['world'] = 1
    head_t, head_b = Vector((0, -1.55, 2.35)), Vector((0, -1.68, 1.75)); seat_p = Vector((0, 0.2, 2.15))
    parts += [tube(CRANK, seat_p, 0.1, fr), tube(seat_p+Vector((0, 0, -0.1)), head_t, 0.09, fr), tube(CRANK, head_b, 0.11, fr),
              tube(CRANK, REAR, 0.07, fr), tube(seat_p+Vector((0, 0, -0.15)), REAR, 0.06, fr), tube(head_t, head_b, 0.12, fr)]
    for sx in (-0.16, 0.16): parts.append(tube(head_b+Vector((sx, 0, 0)), FRONT+Vector((sx, 0, 0)), 0.06, fr))
    bar_c = Vector((0, -1.42, 3.0)); parts.append(tube(head_t, bar_c, 0.07, chrome))
    parts.append(tube(bar_c+Vector((-1.05, 0.15, 0)), bar_c+Vector((1.05, 0.15, 0)), 0.06, chrome))
    for sx in (-1, 1): parts.append(tube(bar_c+Vector((sx*0.8, 0.15, 0)), bar_c+Vector((sx*1.15, 0.2, 0)), 0.1, grip))
    s = _cube((0.55, 0.95, 0.16), seat_p+Vector((0, 0.05, 0.12)), seat); parts.append(s)
    parts.append(_cyl(0.42, 0.06, CRANK+Vector((0.14, 0, 0)), chrome, (0, math.pi/2, 0), 20))   # chainring
    fender = _m(f'bk_f{col}', col, 0.35, 0.2)
    bpy.ops.mesh.primitive_torus_add(major_radius=WR+0.08, minor_radius=0.07, major_segments=20, minor_segments=4, location=REAR, rotation=(0, math.pi/2, 0))
    fe = bpy.context.object; fe.data.materials.append(fender); fe.scale = (1, 1, 1); parts.append(fe)
    # basket on the front (kid bike look)
    parts.append(_cube((0.9, 0.6, 0.45), (0, -2.0, 2.65), _m('bk_basket', '#c89a5a', 0.8)))
    # crank arms + pedals rotate around the crank axis
    cr = bpy.data.objects.new('bk_crank', None); bpy.context.scene.collection.objects.link(cr); cr.location = CRANK; cr.parent = root; cr['world'] = 1
    for sx, sgn in ((0.3, 1), (-0.3, -1)):
        a = tube((sx, 0, 0), (sx, 0, -0.45*sgn), 0.05, chrome, 6); a.parent = cr
        p = _cube((0.34, 0.24, 0.07), (sx*1.45, 0, -0.45*sgn), blk); p.parent = cr; a['world'] = p['world'] = 1
    _par(parts, root)
    return {'root': root, 'wheels': wheels, 'crank': cr}

def attach_rider(ch, col):
    """bike under an avatar (child of its armature, so it moves and turns with it; scaled to the avatar's hip height)"""
    av = ch['av']; arm = av['arm']; b = bike(col if isinstance(col, str) else '#e83a3a', arm.name+'_bike')
    k = av['J']['LowerTorso'].z/1.99; b['root'].scale = (k, k, k); b['root'].parent = arm; b['k'] = k
    ch['bike'] = b; return b

def spin(b, dist, k=1.0):
    """roll the wheels/crank for distance travelled (world units / avatar scale)"""
    a = dist/(WR*k)
    for w in b['wheels']: w.rotation_euler = (-a, 0, 0)
    b['crank'].rotation_euler = (-a*0.55, 0, 0)

def ride_pose(t, ph, pedal, bars):
    """additive-absolute dict for bt_perform: seated, legs pedal (phase 'pedal' radians), hands on the bars (weight bars)"""
    d = {}
    for s, o in (('R', 0.0), ('L', math.pi)):
        a = pedal+o
        d[f'{s}UL'] = (62+16*math.sin(a), 0, 0); d[f'{s}LL'] = (-82-26*math.cos(a), 0, 0)
    d['root'] = (0, 0.22, 0.05)
    if bars > 0:
        d['RUA'] = (62*bars, 12*bars, 4*bars); d['LUA'] = (62*bars, -12*bars, -4*bars)
        d['RLA'] = (22*bars, 0, 0); d['LLA'] = (22*bars, 0, 0); d['UT'] = (-12*bars, 0, 0)
    return d

# ---------------- teddy bear ----------------
def teddy(loc=(0, 0, 0), rz=0, s=1.0, name='teddy'):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    fur = _m('td_fur', '#9a6434', 0.95); tan = _m('td_tan', '#e0b882', 0.9); blk = _m('td_eye', '#120c0a', 0.3); red = _m('td_bow', '#d82a3a', 0.6)
    patch = _m('td_patch', '#5a8ad8', 0.9)
    P = []
    def sph(r, p, m, sc=(1, 1, 1)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=16, ring_count=10); o = bpy.context.object; o.scale = sc; o.data.materials.append(m); P.append(o); return o
    sph(0.5, (0, 0, 0.62), fur, (1, 0.85, 1.1)); sph(0.3, (0, -0.32, 0.6), tan, (1, 0.5, 1.1))   # body + belly
    sph(0.42, (0, 0, 1.35), fur); sph(0.17, (0, -0.36, 1.28), tan, (1.2, 0.8, 0.9))           # head + snout
    sph(0.06, (0, -0.5, 1.33), blk); sph(0.055, (-0.15, -0.37, 1.47), blk); sph(0.055, (0.15, -0.37, 1.47), blk)
    for sx in (-1, 1):
        sph(0.16, (sx*0.32, 0, 1.68), fur); sph(0.09, (sx*0.32, -0.08, 1.68), tan)            # ears
        sph(0.17, (sx*0.5, -0.1, 0.8), fur, (1, 1, 1.6))                                        # arms
        sph(0.2, (sx*0.25, -0.18, 0.16), fur, (1, 1.3, 0.8))                                    # legs
    sph(0.11, (0.18, -0.4, 0.75), patch, (1, 0.3, 1))                                            # patch
    sph(0.1, (0, -0.33, 1.05), red, (1.8, 0.7, 0.8)); sph(0.07, (-0.18, -0.33, 1.05), red, (1.4, 0.7, 1.4)); sph(0.07, (0.18, -0.33, 1.05), red, (1.4, 0.7, 1.4))
    _par(P, root)
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rz)); root.scale = (s, s, s); return root

# ---------------- the monster (low-poly toon, ~22 units tall at s 1) ----------------
def monster(loc=(0, 0, 0), rz=0, s=1.0, col='#7a52d8', belly='#cdb6f4'):
    root = bpy.data.objects.new('monster', None); bpy.context.scene.collection.objects.link(root)
    body_m = _m('mo_body', col, 0.92); belly_m = _m('mo_belly', belly, 0.95); spot = _m('mo_spot', '#5a38b0', 0.92)
    white = _m('mo_white', '#fbfbf6', 0.35, 0, '#ffffff', 0.25); black = _m('mo_pupil', '#0e0a12', 0.25); horn = _m('mo_horn', '#f2e2b4', 0.6)
    mouth = _m('mo_mouth', '#3a0c22', 0.8); tongue = _m('mo_tongue', '#ff6a8a', 0.6); hi = _m('mo_hi', '#ffffff', 0.2, 0, '#ffffff', 2)
    brow = _m('mo_brow', '#3a2470', 0.9)
    R = {'root': root}
    def sph(r, p, m, sc=(1, 1, 1), par=None, seg=14, rings=9, smooth=False):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=seg, ring_count=rings); o = bpy.context.object; o.scale = sc; o.data.materials.append(m)
        if smooth: bpy.ops.object.shade_smooth()
        o.parent = par or body; o['world'] = 1; return o
    body = bpy.data.objects.new('mo_bodypivot', None); bpy.context.scene.collection.objects.link(body); body.parent = root; body.location = (0, 0, 5.5); body['world'] = 1
    sph(1, (0, 0, 5.2), body_m, (7.2, 6.2, 8.2), body); sph(1, (0, -3.7, 2.6), belly_m, (5.0, 2.6, 5.4), body)
    for p, r in (((4.2, -3.6, 9.5), 1.0), ((-5.1, -2.2, 4.0), 1.3), ((5.4, -1.8, 2.5), 0.8), ((-3.6, -4.3, 10.5), 0.7)):
        sph(r, p, spot, (1, 0.45, 1), body)
    for k in range(7):   # fur tufts on top
        a = (k-3)*0.32; bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.9, depth=2.4, location=(math.sin(a)*3.6, 0.6, 13.0+math.cos(a)*0.6), rotation=(0.15, a*0.8, 0))
        o = bpy.context.object; o.data.materials.append(body_m); o.parent = body; o['world'] = 1
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.9, radius2=0.12, depth=3.6, location=(sx*4.2, 0.4, 13.4), rotation=(0, sx*0.55, 0))
        o = bpy.context.object; o.data.materials.append(horn); o.parent = body; o['world'] = 1
    R['eyes'] = []; R['pupils'] = []; R['brows'] = []
    for sx in (-1, 1):
        e = sph(2.1, (sx*2.5, -4.9, 9.6), white, par=body, seg=24, rings=14, smooth=True); R['eyes'].append(e)
        pv = bpy.data.objects.new('mo_pv', None); bpy.context.scene.collection.objects.link(pv); pv.parent = body; pv.location = (sx*2.5, -4.9, 9.6)
        p = sph(1.0, (0, -1.72, 0), black, par=pv, seg=18, rings=10, smooth=True); p.scale = (1, 0.5, 1); h = sph(0.32, (0.35, -2.3, 0.4), hi, par=pv)
        R['pupils'].append(pv); R.setdefault('pupobj', []).append(p)
        bp = bpy.data.objects.new('mo_bp', None); bpy.context.scene.collection.objects.link(bp); bp.parent = body; bp.location = (sx*2.5, -4.0, 11.9)
        b = _cube((2.7, 0.6, 0.65), (0, 0, 0), brow); b.parent = bp; b['world'] = 1; R['brows'].append(bp)
    mp = bpy.data.objects.new('mo_mouthpivot', None); bpy.context.scene.collection.objects.link(mp); mp.parent = body; mp.location = (0, -6.3, 5.6)
    m_ = sph(1, (0, 0, 0), mouth, (3.2, 0.5, 1.0), mp, 20, 10, True); tg = sph(1, (0, -0.2, -0.45), tongue, (1.7, 0.35, 0.5), mp, 14, 8, True)
    R['mouth'] = mp; R['teeth'] = []
    for sx in (-1.6, 1.6):
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.42, depth=1.0, location=(sx, -0.55, 0.75), rotation=(math.pi, 0, 0))
        tt = bpy.context.object; tt.data.materials.append(white); tt.parent = mp; tt['world'] = 1; R['teeth'].append(tt)
    R['arms'] = []
    for sx in (-1, 1):
        sh = bpy.data.objects.new('mo_sh', None); bpy.context.scene.collection.objects.link(sh); sh.parent = body; sh.location = (sx*6.6, -0.5, 7.2)
        a = tube((0, 0, 0), (sx*1.2, -0.4, -5.2), 1.35, body_m, 12); a.parent = sh
        hnd = sph(1.65, (sx*1.4, -0.6, -5.8), body_m, par=sh)
        for k in range(3):
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.25, depth=0.8, location=(sx*1.4+(k-1)*0.6, -2.0, -6.4), rotation=(math.pi/2+0.4, 0, 0))
            c = bpy.context.object; c.data.materials.append(horn); c.parent = sh; c['world'] = 1
        a['world'] = 1; R['arms'].append(sh)
    R['legs'] = []
    for sx in (-1, 1):
        hp = bpy.data.objects.new('mo_hip', None); bpy.context.scene.collection.objects.link(hp); hp.parent = root; hp.location = (sx*3.2, 0, 6.0)
        l = _cyl(1.9, 5.4, (0, 0, -3.0), body_m, v=12); l.parent = hp; l['world'] = 1
        f = sph(1, (0, -1.0, -5.3), body_m, (2.3, 3.0, 1.0), hp)
        for k in range(3):
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.35, depth=0.9, location=((k-1)*1.1, -3.9, -5.3), rotation=(math.pi/2, 0, 0))
            c = bpy.context.object; c.data.materials.append(horn); c.parent = hp; c['world'] = 1
        R['legs'].append(hp)
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rz)); root.scale = (s, s, s)
    return R

GIVE = [-60, 0, -35]   # kneeling hand-over: teddy ~ (3.3, y-9, 5.4) in front of the belly at s 1
MOODS = {   # brow tilt (deg, inner end), brow lift, mouth open, mouth width, pupil scale
    'angry': (-24, -0.5, 0.55, 1.0, 0.85), 'calm': (0, 0, 0.25, 0.9, 1.0), 'happy': (12, 0.5, 0.45, 1.15, 1.15),
    'sad': (22, 0.3, 0.18, 0.7, 1.25), 'surprised': (6, 1.1, 0.9, 0.75, 0.75), 'shy': (16, 0.4, 0.15, 0.6, 1.3)}

def _at(seq, t, d=None):
    v = d
    for tt, x in seq or []:
        if t >= tt: v = x
    return v

def monster_frame(R, sp, t, cam_p, others):
    """animate the monster prop at shot time t"""
    root = R['root']; s = sp.get('s', 1.0); x0, y0 = sp.get('x', 0), sp.get('y', 0); x, y = x0, y0; moving = False; d = None
    if sp.get('to'):
        k = max(0, min(1, (t-sp.get('toAt', 0))/max(0.1, sp.get('toDur', 2.0)))); x, y = x0+(sp['to'][0]-x0)*k, y0+(sp['to'][1]-y0)*k
        moving = 0 < k < 1 or (k == 0 and sp.get('toAt', 0) <= 0); d = (sp['to'][0]-x0, sp['to'][1]-y0)
    z = sp.get('z', 0)
    rz = sp.get('rz', 'cam')
    if moving and d and math.hypot(*d) > 0.5: yaw = bt_orient.ang_to([0, 0, 0], [d[0], d[1], 0])
    elif isinstance(rz, (int, float)): yaw = rz
    else: yaw, _ = bt_orient.target_rz(dict(sp, back=True), [x, y, 0], list(cam_p), others)
    body = R['mouth'].parent; ph = t*(5.2 if moving else 1.4)
    stomp = moving or sp.get('stomp')
    bob = abs(math.sin(ph))*0.9 if stomp else math.sin(t*1.6)*0.25
    # kneel / give
    kn = 0.0
    if sp.get('kneel'):
        a, dd = sp['kneel']; kn = max(0, min(1, (t-a)/max(0.1, dd))); kn = kn*kn*(3-2*kn)
    root.location = (x, y, z - kn*3.6*s); root.rotation_euler = (0, 0, math.radians(yaw))
    body.location = (0, 0, 5.5+bob); body.rotation_euler = (math.radians(kn*16 + (math.sin(ph*2)*3 if stomp else 0)), math.radians(math.sin(ph)*5 if stomp else math.sin(t*0.9)*2), 0)
    for i, hp in enumerate(R['legs']):
        if sp.get('bike'): a = t*6+i*math.pi; hp.rotation_euler = (math.radians(-55+25*math.sin(a)), 0, 0)
        else: hp.rotation_euler = (math.radians((math.sin(ph+i*math.pi)*26 if stomp else 0)-kn*60), 0, 0)
    # roar: mouth wide, arms up, shake
    ro = 0.0
    for tr in sp.get('roar', []):
        u = (t-tr)/1.3
        if 0 <= u <= 1: ro = max(ro, math.sin(u*math.pi)**0.6)
    mood = _at(sp.get('mood'), t, sp.get('face', 'angry'))
    bt_, bl, mo, mw, ps = MOODS.get(mood, MOODS['calm'])
    for i, bp in enumerate(R['brows']):
        sx = -1 if i == 0 else 1; tilt = bt_ - 14*ro
        bp.rotation_euler = (0, math.radians(sx*tilt), 0); bp.location.z = 11.9+bl+0.3*ro
    talk = 0.0
    for a, b in sp.get('talk', []):
        if a <= t <= b: talk = 0.25+0.25*abs(math.sin(t*11))
    op = max(mo, ro*1.7, talk); R['mouth'].scale = (mw*(1+0.25*ro), 1, max(0.08, op*2.0)); R['mouth'].location = (0, -6.3, 5.6-0.6*op)
    if ro: body.location.x = math.sin(t*60)*0.25*ro
    # arms: swing / roar up / wave / give forward
    wv = 0.0
    for tw in sp.get('wave', []):
        u = (t-tw)/1.6
        if 0 <= u <= 1: wv = math.sin(u*math.pi)
    gv = 0.0
    if sp.get('give'):
        a, dd = sp['give']; gv = max(0, min(1, (t-a)/max(0.1, dd))); gv = gv*gv*(3-2*gv)
    for i, sh in enumerate(R['arms']):
        sx = -1 if i == 0 else 1
        swing = math.sin(ph+i*math.pi)*22 if stomp else math.sin(t*1.3+i)*4
        rx = swing*(1-ro)*(1-gv) + GIVE[0]*gv; ry = sx*(-40*ro) + GIVE[1]*gv*(i == 1); rzz = GIVE[2]*gv*(i == 1)
        if i == 1 and wv: ry = -120*wv; rx = 0
        if sp.get('bike'): rx = -60; ry = sx*-10
        sh.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rzz))
    # eyes: pupils toward the target, blink
    tg = sp.get('look', 'cam')
    if tg == 'cam' or tg is None: P = Vector(cam_p)
    elif isinstance(tg, str) and tg in others: P = Vector(others[tg]); P.z = 3.5
    elif isinstance(tg, (list, tuple)): P = Vector((tg[0], tg[1], tg[2] if len(tg) > 2 else 4))
    else: P = Vector(cam_p)
    for pv in R['pupils']:
        mw_ = pv.matrix_world.copy(); loc = mw_.to_translation(); dl = (P-loc)
        inv = pv.parent.matrix_world.to_3x3().normalized().inverted(); dv = inv @ dl
        yy = math.atan2(dv.x, -dv.y); pp = math.atan2(dv.z, math.hypot(dv.x, dv.y))
        pv.rotation_euler = (max(-0.5, min(0.5, -pp)), 0, max(-0.6, min(0.6, yy)))
    bl_ = 1.0
    for tb in [0.7, 2.6, 4.4, 6.1, 8.0] + sp.get('blink', []):
        if abs(t-tb) < 0.08: bl_ = 0.12
    for e in R['eyes']: e.scale = (1, 1, bl_)
    for po in R['pupobj']: po.scale = (ps, 0.5*ps, ps*bl_)
    # held teddy
    hd = R.get('held')
    if hd: k_ = hd.get('s0', 1.6); hd.scale = (k_,)*3 if sp.get('holdAt', 0) <= t < sp.get('dropAt', 1e9) else (0.001,)*3

def monster_hold(R, kind='teddy'):
    """teddy in the right hand (child of the arm pivot)"""
    sh = R['arms'][1]; o = teddy((0, 0, 0), 0, 1.6, 'mo_teddy'); o.parent = sh; o.location = (1.4, -2.6, -7.6); o['s0'] = 1.6; R['held'] = o; return o
