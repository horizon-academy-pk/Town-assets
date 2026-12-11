import math
# bt_style.py - v3 "top creator" character look for the blocky rig (import AFTER bt_lib).
# Layered outfits (jacket, suit, trench coat, hoodie, vest, dress, police, apron-chef), hair styles,
# shoes + belt, soft bevelled edges, toy-plastic skin + fabric materials, look-at head turns,
# and a camera-relative rim light so every character separates from the background.
# Rig facts (rest pose, char at origin, front = -Y): head cube x/y -0.6..0.6 z 3.9..5.1, torso x -1..1 y -0.5..0.5 z 2..4,
# arms x +-1..2 z 2..4 (Upperarm 3.49->3.01, Lowerarm 3.01->2.21, Hand 2.21->2.01), legs x 0..+-1 z 0..2
# (Upperleg 1.99->0.99, Lowerleg 0.99->0.19). Rig ".L" bones are the character's RIGHT side (x < 0).
import bpy, math, random
from mathutils import Vector
import bt_lib
from bt_lib import mat, hexc, bone_attach, _cube, _cyl

# ---------------- materials ----------------
_MC = {}
def _cached(key):
    m = _MC.get(key)
    if m is None: return None
    try: m.name; return m
    except ReferenceError: _MC.clear(); return None   # new .blend opened (setup() per shot)
def _inp(b, names, v):
    for n in names:
        if n in b.inputs:
            b.inputs[n].default_value = v; return
def cloth(col, kind='cotton'):
    """fabric: fine weave bump + sheen. kind: cotton | denim | leather | wool | silk | knit"""
    key = f'cl_{kind}_{col}'
    if _cached(key): return _MC[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
    b.inputs['Base Color'].default_value = (*hexc(col), 1)
    rough = {'cotton': 0.85, 'denim': 0.9, 'leather': 0.38, 'wool': 0.95, 'silk': 0.35, 'knit': 0.95}.get(kind, 0.85)
    b.inputs['Roughness'].default_value = rough
    if kind in ('cotton', 'wool', 'knit', 'denim'): _inp(b, ['Sheen Weight'], 0.35); _inp(b, ['Sheen Roughness'], 0.6)
    if kind == 'leather': _inp(b, ['Coat Weight'], 0.25); _inp(b, ['Coat Roughness'], 0.3)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = {'denim': 60, 'knit': 45, 'wool': 30}.get(kind, 38); nz.inputs['Detail'].default_value = 4
    bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = {'leather': 0.12, 'silk': 0.03}.get(kind, 0.18)
    L.new(nz.outputs['Fac'], bm.inputs['Height']); L.new(bm.outputs[0], b.inputs['Normal'])
    _MC[key] = m; return m
def plastic(m, rough=0.5):
    """toy-plastic body: soft clearcoat highlight like premium Roblox renders."""
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    _inp(b, ['Coat Weight'], 0.18); _inp(b, ['Coat Roughness'], 0.25); _inp(b, ['Subsurface Weight'], 0.0)
def hairmat(col, gloss=False):
    key = f'hair_{col}_{gloss}'
    if _cached(key): return _MC[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
    b.inputs['Base Color'].default_value = (*hexc(col), 1); b.inputs['Roughness'].default_value = 0.28 if gloss else 0.5
    _inp(b, ['Coat Weight'], 0.35 if gloss else 0.1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 9; wv.inputs['Distortion'].default_value = 3
    L.new(tc.outputs['Object'], wv.inputs['Vector']); bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.25
    L.new(wv.outputs['Fac'], bm.inputs['Height']); L.new(bm.outputs[0], b.inputs['Normal']); _MC[key] = m; return m

def soft(o, w=0.05, seg=2):
    md = o.modifiers.new('bev', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'; return o
def _b(ch, sz, loc, m, bone, rot=(0, 0, 0), bev=0.05, seg=2):
    o = _cube(sz, loc, m, rot); soft(o, bev, seg); bone_attach(ch, o, bone); return o

# ---------------- outfit pieces ----------------
def _sleeves(ch, m, long=True, cuff=None, short=False):
    for x, s in ((-1.5, 'L'), (1.5, 'R')):
        _b(ch, (1.1, 1.1, 1.06), (x, 0, 3.5), m, f'Upperarm.{s}')
        if short: continue
        if long: _b(ch, (1.08, 1.08, 0.74), (x, 0, 2.66), m, f'Lowerarm.{s}')
        if cuff: _b(ch, (1.12, 1.12, 0.14), (x, 0, 2.3), cuff, f'Lowerarm.{s}', bev=0.03)
def _shell(ch, m, front=True, open_gap=0.0):
    """torso shell (z 2..4) split at 3.0 so it bends with the spine. open_gap>0 = open front (shirt shows)."""
    for z0, z1, bone in ((2.0, 3.0, 'Lowertorso'), (3.0, 4.06, 'Uppertorso')):
        zc, h = (z0+z1)/2, z1-z0
        _b(ch, (2.12, 0.12, h), (0, 0.53, zc), m, bone)                                   # back
        for sx in (-1, 1): _b(ch, (0.12, 1.12, h), (sx*1.03, 0, zc), m, bone)            # sides
        if front:
            if open_gap <= 0: _b(ch, (2.12, 0.12, h), (0, -0.54, zc), m, bone)
            else:
                w = (2.12-open_gap)/2
                for sx in (-1, 1): _b(ch, (w, 0.12, h), (sx*(open_gap/2+w/2), -0.54, zc), m, bone)
    _b(ch, (2.12, 1.12, 0.1), (0, 0, 4.02), m, 'Uppertorso', bev=0.03)                    # shoulders
def _collar(ch, m, up=True):
    for sx in (-1, 1): _b(ch, (0.5, 0.12, 0.42 if up else 0.22), (sx*0.42, -0.5, 4.12 if up else 3.98), m, 'Uppertorso', (math.radians(-18 if up else 30), 0, sx*math.radians(12)), 0.03)
    _b(ch, (1.1, 0.14, 0.38 if up else 0.2), (0, 0.5, 4.14 if up else 4.02), m, 'Uppertorso', bev=0.03)
def _lapels(ch, m):
    for sx in (-1, 1): _b(ch, (0.22, 0.06, 1.25), (sx*0.36, -0.61, 3.45), m, 'Uppertorso', (0, sx*math.radians(-14), 0), 0.02)
def _buttons(ch, col, xs=(0.0,), zs=(2.35, 2.75)):
    bm = mat('btn_'+col, col, 0.3, 0.4)
    for x in xs:
        for z in zs: o = _cyl(0.06, 0.04, (x, -0.62, z), bm, (math.pi/2, 0, 0), 10); bone_attach(ch, o, 'Lowertorso' if z < 3 else 'Uppertorso')
def belt(ch, a):
    lm = cloth(a.get('beltc', '#1a120c'), 'leather'); gold = mat('buckle', a.get('buckle', '#c8a050'), 0.25, 1)
    _b(ch, (2.16, 1.16, 0.2), (0, 0, 2.06), lm, 'Lowertorso', bev=0.03); _b(ch, (0.32, 0.06, 0.24), (0, -0.6, 2.06), gold, 'Lowertorso', bev=0.02)
def shoes(ch, a):
    sm = cloth(a.get('shoes', '#17120e'), 'leather'); sole = mat('sole_'+a.get('sole', '#d8d2c8'), a.get('sole', '#2a2622'), 0.8)
    for x, s in ((-0.5, 'L'), (0.5, 'R')):
        _b(ch, (1.06, 1.2, 0.36), (x, -0.08, 0.2), sm, f'Lowerleg.{s}', bev=0.08, seg=3)
        _b(ch, (1.08, 1.24, 0.1), (x, -0.08, 0.04), sole, f'Lowerleg.{s}', bev=0.02)
def pants_cuffs(ch, a):
    m = cloth(a.get('pants', '#333333'), 'denim' if a.get('jeans') else 'wool')
    for x, s in ((-0.5, 'L'), (0.5, 'R')): _b(ch, (1.07, 1.07, 0.16), (x, 0, 0.45), m, f'Lowerleg.{s}', bev=0.03)

def outfit(ch, a):
    kind = a.get('outfit'); shirt = a.get('shirt', '#888888'); jc = a.get('jacket', '#2a2a30')
    if not kind: return
    if kind == 'tee':
        _collar(ch, cloth(shirt), up=False); _sleeves(ch, cloth(shirt), short=True)
    elif kind == 'jacket':        # Max: open jacket over a tee, rolled cuffs
        jm = cloth(jc, a.get('jkind', 'cotton')); _shell(ch, jm, open_gap=0.75); _collar(ch, jm); _sleeves(ch, jm, cuff=cloth(a.get('cuffc', jc)))
        zp = mat('zip', '#b8b0a0', 0.3, 1)
        for sx in (-1, 1): _b(ch, (0.04, 0.05, 1.9), (sx*0.36, -0.61, 3.0), zp, 'Uppertorso', bev=0.0)
        for sx in (-1, 1): _b(ch, (0.42, 0.05, 0.34), (sx*0.72, -0.61, 2.45), cloth(jc), 'Lowertorso', bev=0.02)  # pockets
    elif kind in ('suit', 'tux'):  # mob boss / mafia soldier
        jm = cloth(jc, 'wool'); _shell(ch, jm, open_gap=0.5); _lapels(ch, cloth(a.get('lapel', jc), 'silk')); _sleeves(ch, jm, cuff=cloth('#e8e4dc'))
        _b(ch, (0.5, 0.08, 1.95), (0, -0.53, 3.0), cloth('#e8e4dc'), 'Uppertorso', bev=0.01)
        if a.get('tiec', '#7a0e12'): _b(ch, (0.2, 0.08, 1.55), (0, -0.6, 3.05), cloth(a.get('tiec', '#7a0e12'), 'silk'), 'Uppertorso', bev=0.02)
        _b(ch, (0.3, 0.05, 0.14), (0.68, -0.62, 3.55), cloth(a.get('pocket', '#c8a040'), 'silk'), 'Uppertorso', bev=0.01)
        _buttons(ch, '#101012', (0.32, -0.32), (2.35, 2.7))
        if kind == 'tux': _b(ch, (0.36, 0.08, 0.16), (0, -0.62, 3.92), cloth('#0a0a0a', 'silk'), 'Uppertorso', bev=0.03)
    elif kind == 'coat':          # trench / long coat with flaps over the legs
        jm = cloth(jc, 'wool'); _shell(ch, jm, open_gap=0.0); _collar(ch, jm); _lapels(ch, jm); _sleeves(ch, jm, cuff=jm)
        _b(ch, (2.18, 1.18, 0.18), (0, 0, 2.22), cloth(a.get('beltc', jc)), 'Lowertorso', bev=0.03)
        _buttons(ch, '#2a2018', (0.4, -0.4), (2.55, 2.85, 3.2))
        for x, s in ((-0.5, 'L'), (0.5, 'R')):
            _b(ch, (1.1, 0.1, 1.1), (x, -0.56, 1.45), jm, f'Upperleg.{s}'); _b(ch, (1.1, 0.1, 1.1), (x, 0.56, 1.45), jm, f'Upperleg.{s}')
            _b(ch, (0.1, 1.2, 1.1), (x*2.06, 0, 1.45), jm, f'Upperleg.{s}')
    elif kind == 'hoodie':
        hm = cloth(jc if a.get('jacket') else shirt, 'knit'); _shell(ch, hm); _sleeves(ch, hm, cuff=hm)
        _b(ch, (1.5, 0.45, 0.7), (0, 0.62, 4.05), hm, 'Uppertorso', (math.radians(20), 0, 0), 0.12, 3)              # hood on the back
        _b(ch, (1.3, 0.08, 0.6), (0, -0.62, 2.45), hm, 'Lowertorso', bev=0.04)                                    # pocket
        for sx in (-1, 1): _b(ch, (0.05, 0.05, 0.7), (sx*0.22, -0.62, 3.6), cloth('#f0ece4'), 'Uppertorso', bev=0.0)  # strings
        _b(ch, (2.14, 1.14, 0.2), (0, 0, 2.08), hm, 'Lowertorso', bev=0.04)
    elif kind == 'vest':          # shopkeeper / bartender: vest over long-sleeve shirt
        sm = cloth(shirt); vm = cloth(jc, 'wool'); _sleeves(ch, sm, cuff=sm); _collar(ch, sm, up=False)
        for z0, z1, bone in ((2.0, 3.0, 'Lowertorso'), (3.0, 3.85, 'Uppertorso')):
            for sx in (-1, 1): _b(ch, (0.78, 0.1, z1-z0), (sx*0.66, -0.55, (z0+z1)/2), vm, bone)
            _b(ch, (2.12, 0.1, z1-z0), (0, 0.54, (z0+z1)/2), vm, bone)
        _buttons(ch, '#d8c080', (-0.3,), (2.3, 2.6, 2.9))
    elif kind == 'police':
        sm = cloth(shirt); _collar(ch, sm, up=False); _sleeves(ch, sm, short=True)
        _b(ch, (0.3, 0.06, 0.36), (-0.55, -0.56, 3.5), mat('badge', '#d8b048', 0.25, 1), 'Uppertorso', bev=0.03)
        for sx in (-1, 1): _b(ch, (0.6, 0.06, 0.4), (sx*0.55, -0.55, 3.0), sm, 'Uppertorso', bev=0.02)
    elif kind == 'dress':
        dm = cloth(a.get('dressc', shirt), 'cotton'); _sleeves(ch, dm, short=True); _collar(ch, dm, up=False)
        bpy.ops.mesh.primitive_cone_add(radius1=1.55, radius2=1.12, depth=1.1, vertices=24, location=(0, 0, 1.55)); o = bpy.context.object
        o.data.materials.append(dm); soft(o, 0.04); bone_attach(ch, o, 'Lowertorso')
    elif kind == 'puffer':        # winter puffer jacket (reference look): quilted bands, high collar, zip, puffy sleeves
        jm = cloth(jc, 'cotton'); dark = cloth(a.get('trim', '#1c1c22'))
        for z0, z1, bone in ((2.0, 3.0, 'Lowertorso'), (3.0, 4.06, 'Uppertorso')):
            for zz in [z0+(z1-z0)*k/3 for k in range(3)]:   # quilted bands = slightly fatter rings
                _b(ch, (2.3, 1.3, (z1-z0)/3-0.03), (0, 0, zz+(z1-z0)/6), jm, bone, bev=0.12, seg=3)
        _b(ch, (1.9, 0.9, 0.34), (0, 0.3, 4.16), jm, 'Uppertorso', bev=0.14, seg=3)          # collar at the back/sides only: never over the face
        _b(ch, (0.06, 0.08, 2.0), (0, -0.68, 3.0), mat('zip', '#c8c0b0', 0.3, 1), 'Uppertorso', bev=0.0)
        for x, s_ in ((-1.5, 'L'), (1.5, 'R')):
            _b(ch, (1.24, 1.24, 1.1), (x, 0, 3.5), jm, f'Upperarm.{s_}', bev=0.16, seg=3)
            _b(ch, (1.2, 1.2, 0.76), (x, 0, 2.66), jm, f'Lowerarm.{s_}', bev=0.16, seg=3)
            _b(ch, (1.16, 1.16, 0.14), (x, 0, 2.26), dark, f'Lowerarm.{s_}', bev=0.04)
        _b(ch, (2.3, 1.3, 0.16), (0, 0, 2.02), dark, 'Lowertorso', bev=0.05)
    elif kind == 'chef':
        am = cloth('#f2efe8'); _shell(ch, am); _sleeves(ch, am, cuff=am); _buttons(ch, '#2a2a2a', (0.35, -0.35), (2.5, 2.9, 3.3))
    if kind not in ('dress',) and a.get('belt', kind in ('tee', 'vest', 'police', 'jacket', 'suit', 'tux')): belt(ch, a)

# ---------------- hair ----------------
def hair(ch, a):
    st = a.get('hair');
    if not st or st == 'bald': return
    m = hairmat(a.get('hairc', '#2a1a10'), gloss=st in ('slick', 'bun'))
    B = lambda sz, loc, rot=(0, 0, 0), bev=0.08: _b(ch, sz, loc, m, 'Head', rot, bev, 3)
    if st == 'buzz': B((1.26, 1.26, 0.16), (0, 0.02, 5.03), bev=0.06); B((1.26, 0.12, 0.7), (0, 0.6, 4.65), bev=0.04); return
    # rounded Roblox-style hair cap: top dome + back block + temples; front edge stays above the eyes (face decal eyes ~z 4.55-4.75)
    R4 = lambda sz, loc, rot=(0, 0, 0), bev=0.18: _b(ch, sz, loc, m, 'Head', rot, bev, 4)
    flat = st == 'slick'
    R4((1.36, 1.38, 0.42 if not flat else 0.34), (0, 0.03, 5.12 if not flat else 5.1), bev=0.17)
    R4((1.36, 0.56, 1.1 if st not in ('bob', 'long') else 1.3), (0, 0.42, 4.62 if st not in ('bob', 'long') else 4.5), bev=0.2)
    for sx in (-1, 1): R4((0.2, 0.95, 0.58), (sx*0.64, 0.12, 4.82), bev=0.08)
    if st in ('short', 'spiky', 'curly', 'bun', 'ponytail'): R4((1.26, 0.3, 0.26), (0, -0.52, 5.0), (math.radians(10), 0, 0), 0.1)   # fringe
    if st == 'slick':
        R4((1.26, 0.55, 0.36), (0, -0.36, 5.2), (math.radians(-12), 0, 0), 0.16)                       # swept-back quiff
    elif st == 'spiky':
        r = random.Random(3)
        for k in range(8):
            x = -0.5+k*0.143; bpy.ops.mesh.primitive_cone_add(radius1=0.24, depth=0.55, vertices=4, location=(x, r.uniform(-0.4, 0.35), 5.42), rotation=(r.uniform(-0.45, 0.15), r.uniform(-0.3, 0.3), 0.78))
            o = bpy.context.object; o.data.materials.append(m); soft(o, 0.03); bone_attach(ch, o, 'Head')
    elif st == 'curly':
        r = random.Random(5)
        for k in range(18): R4((0.44, 0.44, 0.38), (r.uniform(-0.5, 0.5), r.uniform(-0.48, 0.52), 5.26+r.uniform(-0.04, 0.12)), bev=0.18)
    elif st == 'bob':
        for sx in (-1, 1): R4((0.24, 1.15, 1.05), (sx*0.68, 0.1, 4.52), bev=0.1)
        R4((1.32, 0.3, 0.3), (0, -0.55, 5.0), bev=0.12)                                                  # bangs
    elif st == 'ponytail':
        R4((0.46, 0.46, 1.25), (0, 0.92, 4.4), (math.radians(-25), 0, 0), 0.2); R4((0.36, 0.36, 0.16), (0, 0.72, 4.9), bev=0.06)
    elif st == 'bun':
        R4((0.66, 0.66, 0.54), (0, 0.32, 5.45), bev=0.24)
    elif st == 'long':
        for sx in (-1, 1): R4((0.24, 1.05, 1.6), (sx*0.68, 0.15, 4.25), bev=0.1)
        R4((1.36, 0.3, 1.8), (0, 0.66, 4.15), bev=0.12); R4((1.32, 0.3, 0.3), (0, -0.55, 5.0), bev=0.12)

def brows(ch, a):
    """optional 3D brows above the decal face (angry / sad / up). Only use with faces that have no painted brows."""
    k = a.get('brows')
    if not k: return
    m = hairmat(a.get('hairc', '#2a1a10'))
    ang = {'angry': 16, 'sad': -16, 'up': -6, 'flat': 0}.get(k, 0)
    for sx in (-1, 1): _b(ch, (0.32, 0.05, 0.08), (sx*0.24, -0.62, 4.82), m, 'Head', (0, sx*math.radians(ang), 0), 0.02)

# ---------------- character factory (wraps bt_lib.make_char) ----------------
_mk = bt_lib.make_char
def make_char(base, name, spec, face=None, light=False):
    ch = _mk(base, name, spec, face, light)
    for p in ch['parts'].values():
        for m in p.data.materials: plastic(m, 0.62 if spec.get('grime') else 0.5)
    if light and not spec.get('hero'):          # crowds: keep it cheap, only hair + shoes
        hair(ch, spec); shoes(ch, spec) if spec.get('outfit') else None; return ch
    fs = spec.get('faceScale', 1.0)
    if fs != 1.0: ch['face'].scale = (fs, fs, fs); ch['face'].location.z += (fs-1)*0.05
    outfit(ch, spec); hair(ch, spec); brows(ch, spec)
    if spec.get('shoes', True): shoes(ch, spec)
    if spec.get('cuffs'): pants_cuffs(ch, spec)
    return ch
bt_lib.make_char = make_char

# ---------------- look-at (head turns toward a target) ----------------
HEAD_SIGN = -1   # measured: Head bone yaw = rotation Y, +Y turns the face to the character's LEFT (+X at rz 0)
def look_at(ch, target, strength=1.0, limit=1.1):
    """target: Vector world point. Adds head yaw (and a little torso yaw) so the face points at it."""
    arm = ch['arm']; rz = arm.rotation_euler.z; loc = arm.location
    d = Vector(target)-(loc+Vector((0, 0, 4.4)))
    front = Vector((math.sin(rz), -math.cos(rz), 0)); right = Vector((-math.cos(rz), -math.sin(rz), 0))
    yaw = math.atan2(d.dot(right), max(1e-4, d.dot(front))) if d.dot(front) > -0.2 else math.copysign(limit, d.dot(right))
    yaw = max(-limit, min(limit, yaw))*strength
    pitch = max(-0.35, min(0.35, math.atan2(d.z, max(1e-4, Vector((d.x, d.y)).length))))*strength
    pb = arm.pose.bones; h = pb['Head']; h.rotation_mode = 'XYZ'
    h.rotation_euler = (h.rotation_euler[0]+pitch, h.rotation_euler[1]+HEAD_SIGN*yaw*0.8, h.rotation_euler[2])
    u = pb['Uppertorso']; u.rotation_mode = 'XYZ'; u.rotation_euler = (u.rotation_euler[0], u.rotation_euler[1]+HEAD_SIGN*yaw*0.2, u.rotation_euler[2])

# ---------------- camera-relative rim light ----------------
RIM = {'pov_warm': ((1.0, 0.75, 0.45), 1500), 'pov_cold': ((0.62, 0.76, 1.0), 1300), 'army_golden': ((1.0, 0.72, 0.42), 1700), 'army_day': ((1.0, 0.95, 0.85), 1100), 'army_blue': ((0.6, 0.76, 1.0), 2100), 'horror': ((0.55, 0.8, 1.0), 2200), 'night': ((0.6, 0.75, 1.0), 2000), 'day': ((1.0, 0.92, 0.8), 1200), 'sunset': ((1.0, 0.6, 0.3), 1800)}
def rim_light(look):
    col, e = RIM.get(look, ((1, 1, 1), 1400))
    L = bpy.data.lights.new('rimcam', 'AREA'); L.energy = e; L.size = 5; L.color = col; L.use_shadow = False; L.specular_factor = 0.12  # no big white blob in wet puddles
    o = bpy.data.objects.new('rimcam', L); bpy.context.scene.collection.objects.link(o); return o
KEY_E = {'pov_warm': 320, 'pov_cold': 420, 'tiny_day': 320, 'army_blue': 1100, 'army_golden': 380, 'army_day': 300, 'rail_night': 1100, 'night': 900, 'horror': 800, 'mafia': 900, 'toon_night': 700, 'winter_night': 800}
def key_light(look, e=None):
    """Dec 10 (Tunnel Nine faces were unreadable in the dark): a soft camera-side key on the main faces, like a film
    set's key light. Warm-neutral, soft, low specular; strength by look (night sets get more)."""
    L = bpy.data.lights.new('keycam', 'AREA'); L.energy = e or KEY_E.get(look, 450); L.size = 6; L.color = (1.0, 0.95, 0.88)
    L.specular_factor = 0.08; L.use_shadow = True
    o = bpy.data.objects.new('keycam', L); bpy.context.scene.collection.objects.link(o); o.visible_glossy = False; return o
def place_key(o, hero_loc, cam_loc, side=1, dist=8, h=3.0):
    """35 deg to the side of the camera axis, a bit above the eyes, aimed at the head."""
    d = Vector((cam_loc.x-hero_loc.x, cam_loc.y-hero_loc.y, 0))
    d = d.normalized() if d.length > 1e-3 else Vector((0, -1, 0))
    a = math.radians(35*side); r = Vector((d.x*math.cos(a)-d.y*math.sin(a), d.x*math.sin(a)+d.y*math.cos(a), 0))
    o.location = Vector(hero_loc)+r*dist+Vector((0, 0, 4.4+h))
    o.rotation_euler = (Vector(hero_loc)+Vector((0, 0, 4.0))-o.location).to_track_quat('-Z', 'Y').to_euler()

def place_rim(o, hero_loc, cam_loc, dist=9, h=7):
    """put the rim light behind the hero, opposite the camera, aimed at the head."""
    d = Vector((hero_loc.x-cam_loc.x, hero_loc.y-cam_loc.y, 0))
    d = d.normalized() if d.length > 1e-3 else Vector((0, 1, 0))
    o.location = Vector(hero_loc)+d*dist+Vector((0, 0, h))
    o.rotation_euler = (Vector(hero_loc)+Vector((0, 0, 3.6))-o.location).to_track_quat('-Z', 'Y').to_euler()

# ---------------- winter accessories (reference look) ----------------
from bt_lib import ACC, attach, _cube as _c3, mat as _m3
def acc_beanie(ch, a):
    m = cloth(a.get('beaniec', '#c8302a'), 'knit'); band = cloth(a.get('beanieb', '#f0ece4'), 'knit')
    dz = a.get('beanieZ', 0.0)   # lift it off the eyes (big toon faces)
    o = _c3((1.34, 1.3, 0.62), (0, 0, 5.1+dz), m); soft(o, 0.22, 3); attach(ch, o)
    o = _c3((1.38, 1.34, 0.22), (0, 0, 4.82+dz), band); soft(o, 0.08, 2); attach(ch, o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.26, location=(0, 0, 5.55+dz), segments=16, ring_count=8); o = bpy.context.object; o.data.materials.append(band); attach(ch, o)
def acc_scarf(ch, a):
    m = cloth(a.get('scarfc', '#d8a020'), 'knit')
    o = _c3((1.45, 1.4, 0.26), (0, 0, 4.0), m); soft(o, 0.12, 3); attach(ch, o)   # sits below the face
    o = _c3((0.36, 0.14, 1.0), (0.4, -0.72, 3.45), m, (0.12, 0, 0.1)); soft(o, 0.06, 2); attach(ch, o)
def acc_mittens(ch, a):
    m = cloth(a.get('mittc', a.get('scarfc', '#d8a020')), 'knit')
    for x, s_ in ((-1.5, 'L'), (1.5, 'R')): _b(ch, (0.95, 0.95, 0.5), (x, 0, 1.95), m, f'Lowerarm.{s_}', bev=0.14, seg=3)
def acc_earmuffs(ch, a):
    m = cloth(a.get('muffc', '#f0a0c0'), 'knit')
    for x in (-0.68, 0.68):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=(x, 0, 4.45), segments=16, ring_count=8); o = bpy.context.object; o.scale = (0.6, 1, 1); o.data.materials.append(m); attach(ch, o)
ACC.update(beanie=acc_beanie, scarf=acc_scarf, mittens=acc_mittens, earmuffs=acc_earmuffs)


# sample-pack characters (cyber, street, lava knight, banana, nerd, zombie, mafia, devil) + hold/carry poses
import bt_cast

# ---------------- party accessories (toon "In this town" look) ----------------
def acc_partyhat(ch, a):
    cols = [a.get('hatc', '#ff4a8a'), a.get('hatc2', '#ffd040')]
    for k in range(4):   # striped cone
        r1 = 0.55-k*0.13; r2 = max(0.02, 0.55-(k+1)*0.13)
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r1, radius2=r2, depth=0.42, location=(0.15, 0, 5.05+k*0.42)); o = bpy.context.object
        o.rotation_euler = (0, math.radians(10), 0); o.data.materials.append(_m3(f'phat{k%2}{cols[k%2]}', cols[k % 2], 0.5)); attach(ch, o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(0.45, 0, 6.75), segments=10, ring_count=6); o = bpy.context.object; o.data.materials.append(_m3('phat_pom', '#ffffff', 0.7)); attach(ch, o)
ACC.update(partyhat=acc_partyhat)
