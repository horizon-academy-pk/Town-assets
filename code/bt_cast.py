# bt_cast.py - "sample pack" characters (Dec 2026, from the user's two reference images), loaded by bt_style.
# Outfits:  cyber (neon-circuit hoodie) | armor (lava knight) | cardigan (nerd) | zombie (torn tee) | puffer + yoke (street)
# Hair:     mohawk (two-tone anime spikes, hairc + hairc2) | emo (side fringe) | messy
# Acc:      visor robotarm katana capback bandana goldchain backpack controller pet (petkind cat|imp|brain|dog)
#           hornhelm cape lavasword bananasuit chicken roundglasses halo books badge brain hoodup horns
#           tommygun watch chesttext (text on the chest: "chest":"TROUBLE")
# Pants:    "stripes":[colours] (rainbow costume pants), "ripped":true (torn knees), "cargo":true (side pockets + chain),
#           "pinstripe":true (suit + pants with thin stripes)
# Poses:    hold (books / box in front of the chest), holdwalk, carry (gun across the chest), crossed (arms crossed)
# Ready presets: CAST_PRESETS (copy into story.json "cast" or reference with "preset":"<name>").
import bpy, math, random
from mathutils import Vector
import bt_lib, bt_style
from bt_lib import mat, hexc, bone_attach, attach, ACC, _cube, _cyl
from bt_style import cloth, hairmat, soft, _b, _shell, _sleeves, _collar, _buttons, belt

def glow(col, s=3.5, name=None):
    """emissive that stays saturated under AgX (strength > ~5 turns pale pink/white)"""
    s = min(s, 4.5)*0.45; return mat(name or f'glow_{col}_{s}', col, 0.3, 0, col, s)
def fy(a):
    """front surface y of the chest for this outfit (chains, badges, text sit on it)"""
    return {'puffer': -0.74, 'armor': -0.84, 'cyber': -0.64, 'hoodie': -0.64}.get(a.get('outfit'), -0.64)
def metal(col, rough=0.4): return mat(f'metal_{col}_{rough}', col, rough, 0.85)
def sph(r, loc, m, scale=(1, 1, 1), seg=20):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=max(8, seg//2)); o = bpy.context.object
    o.scale = scale; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def cone(r1, r2, d, loc, m, rot=(0, 0, 0), v=12):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=d, vertices=v, location=loc, rotation=rot); o = bpy.context.object; o.data.materials.append(m); return o
def torus(R, r, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=32, minor_segments=8); o = bpy.context.object; o.data.materials.append(m); return o
def ab(ch, o, bone): bone_attach(ch, o, bone); return o

def pinstripe(col, stripe='#8a8a90', every=3.2):
    key = f'pin_{col}_{stripe}'
    m = bpy.data.materials.get(key)
    if m: return m
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_profile = 'SAW'; wv.inputs['Scale'].default_value = every
    L.new(tc.outputs['Object'], wv.inputs['Vector'])   # bands along X = vertical stripes
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.955; ramp.color_ramp.elements[0].color = (*hexc(col), 1)
    ramp.color_ramp.elements[1].position = 0.965; ramp.color_ramp.elements[1].color = (*hexc(stripe), 1); ramp.color_ramp.interpolation = 'CONSTANT'
    L.new(wv.outputs['Fac'], ramp.inputs[0]); L.new(ramp.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8
    try: b.inputs['Sheen Weight'].default_value = 0.3
    except Exception: pass
    return m

# ---------------- outfits ----------------
def outfit_cyber(ch, a):
    """black hoodie with glowing circuit lines (sample 1, left)"""
    bt_style.outfit(ch, dict(a, outfit='hoodie'))
    n1, n2 = glow(a.get('neon', '#00d0ff'), 4), glow(a.get('neon2', '#a020ff'), 4)
    for x, s, m in ((-1.5, 'L', n1), (1.5, 'R', n2)):          # sleeve circuits (front faces of the arms)
        for z, w, dx in ((3.75, 0.7, 0), (3.3, 0.5, 0.15), (2.85, 0.75, 0), (2.5, 0.45, -0.15)): _b(ch, (w, 0.04, 0.06), (x+dx, -0.58, z), m, f'Upperarm.{s}' if z > 3.0 else f'Lowerarm.{s}', bev=0)
        for z in (3.5, 2.7): _b(ch, (0.06, 0.04, 0.45), (x+0.32, -0.58, z), m, f'Upperarm.{s}' if z > 3.0 else f'Lowerarm.{s}', bev=0)
    for (x, z, w, h) in ((-0.55, 3.55, 0.6, 0.05), (-0.25, 3.3, 0.05, 0.5), (0.55, 2.4, 0.7, 0.05), (0.2, 2.65, 0.05, 0.5)):
        _b(ch, (w, 0.04, h), (x, -0.61, z), n1 if x < 0 else n2, 'Uppertorso' if z > 3 else 'Lowertorso', bev=0)
    for x in (-0.5, 0.5): _b(ch, (0.05, 0.04, 1.9), (x*2.05, -0.5, 1.0), n2, 'Upperleg.L' if x < 0 else 'Upperleg.R', bev=0)   # pant side seams
def outfit_armor(ch, a):
    """dark plate armour with glowing lava cracks (sample 1, right)"""
    pm = metal(a.get('plate', '#2a2628'), 0.45); lava = glow(a.get('lava', '#ff3c00'), 4, 'lava'); cl = cloth(a.get('skirt', '#5a1a14'), 'wool')
    _shell(ch, pm); _sleeves(ch, pm, cuff=pm)
    _b(ch, (2.3, 0.3, 1.0), (0, -0.62, 3.55), pm, 'Uppertorso', bev=0.12, seg=3)                    # breastplate
    for sx in (-1, 1):
        _b(ch, (0.08, 0.05, 0.95), (sx*0.38, -0.79, 3.45), lava, 'Uppertorso', (0, sx*0.5, 0), 0)   # V crack
        _b(ch, (0.06, 0.05, 0.7), (sx*0.75, -0.79, 3.6), lava, 'Uppertorso', (0, -sx*0.3, 0), 0)
        _b(ch, (0.06, 0.05, 0.6), (sx*0.45, -0.68, 2.5), lava, 'Lowertorso', (0, sx*0.4, 0), 0)
        for z, w in ((4.25, 1.55), (3.95, 1.4)): _b(ch, (w, 1.6, 0.42), (sx*1.55, 0, z), pm, 'Upperarm.L' if sx < 0 else 'Upperarm.R', (0, sx*0.25, 0), 0.14, 3)   # pauldrons
        _b(ch, (0.9, 0.05, 0.06), (sx*1.55, -0.85, 4.1), lava, 'Upperarm.L' if sx < 0 else 'Upperarm.R', bev=0)
        _b(ch, (1.2, 1.2, 0.6), (sx*1.5, 0, 2.3), pm, 'Lowerarm.L' if sx < 0 else 'Lowerarm.R', bev=0.1)                 # gauntlets
        _b(ch, (1.12, 1.15, 0.75), (sx*0.5, 0, 0.55), pm, 'Lowerleg.L' if sx < 0 else 'Lowerleg.R', bev=0.1)              # greaves
        _b(ch, (0.06, 0.05, 0.5), (sx*0.5, -0.6, 0.6), lava, 'Lowerleg.L' if sx < 0 else 'Lowerleg.R', bev=0)
        _b(ch, (0.6, 0.06, 0.3), (sx*0.5, -0.6, 1.15), pm, 'Upperleg.L' if sx < 0 else 'Upperleg.R', bev=0.05)          # knee cops
        _b(ch, (1.0, 0.08, 1.0), (sx*0.5, -0.56, 1.45), cl, 'Upperleg.L' if sx < 0 else 'Upperleg.R', bev=0.02)          # tasset cloth
    sph(0.2, (0, -0.84, 3.35), glow('#ff6a00', 4.5, 'lavagem'), (1, 0.5, 1.3), 12); ab(ch, bpy.context.object, 'Uppertorso')
    _b(ch, (2.2, 1.2, 0.26), (0, 0, 2.08), pm, 'Lowertorso', bev=0.04); _b(ch, (0.36, 0.08, 0.3), (0, -0.64, 2.08), lava, 'Lowertorso', bev=0.03)
def outfit_cardigan(ch, a):
    """nerd: brown cardigan open over a white shirt + tie (sample 2)"""
    cm = cloth(a.get('jacket', '#7a4a2a'), 'knit'); sm = cloth(a.get('shirt', '#f2efe8'))
    _shell(ch, cm, open_gap=0.7); _sleeves(ch, cm, cuff=cm); _collar(ch, sm, up=False)
    _b(ch, (0.7, 0.06, 1.95), (0, -0.52, 3.0), sm, 'Uppertorso', bev=0.01)
    _b(ch, (0.2, 0.08, 1.4), (0, -0.6, 3.15), cloth(a.get('tiec', '#2a4a9a'), 'silk'), 'Uppertorso', bev=0.02)
    for z in (3.6, 3.2, 2.8): _b(ch, (0.22, 0.09, 0.05), (0, -0.62, z), cloth('#e8e4dc', 'silk'), 'Uppertorso' if z > 3 else 'Lowertorso', bev=0)  # tie stripes
    _buttons(ch, '#c8a060', (0.42,), (2.3, 2.7, 3.1, 3.5))
    for sx in (-1, 1): _b(ch, (0.4, 0.06, 0.36), (sx*0.72, -0.6, 2.4), cm, 'Lowertorso', bev=0.03)
    _b(ch, (2.18, 1.18, 0.18), (0, 0, 2.08), cm, 'Lowertorso', bev=0.04)
def outfit_zombie(ch, a):
    """torn tee with skin showing through + jagged sleeve ends (sample 2)"""
    sm = cloth(a.get('shirt', '#5a3a6a')); sk = mat('zskin_'+a.get('skin', '#5fb8a0'), a.get('skin', '#5fb8a0'), 0.6)
    _shell(ch, sm); _sleeves(ch, sm, short=True)
    for x, s in ((-1.5, 'L'), (1.5, 'R')):
        for k, dz in enumerate((0.0, 0.18, 0.06)): _b(ch, (0.36, 1.12, 0.3), (x-0.36+k*0.36, 0, 2.86-dz), sm, f'Upperarm.{s}', bev=0.02)   # ragged hem
    hole = mat('zhole_'+a.get('skin', '#5fb8a0'), a.get('holec', '#3c7a68'), 0.7)
    for (x, z, w, bone) in ((-0.42, 3.45, 0.5, 'Uppertorso'), (0.48, 2.55, 0.42, 'Lowertorso'), (0.55, 3.7, 0.3, 'Uppertorso')):
        for r in (0.35, -0.5): _b(ch, (w, 0.05, w*0.55), (x, -0.61, z), hole, bone, (0, r, 0), 0.03)          # ragged holes
    for x, z, r in ((-0.6, 2.0, 0.4), (0.45, 1.92, -0.5), (0.05, 1.98, 0.2)): _b(ch, (0.38, 0.08, 0.45), (x, -0.55, z), sm, 'Lowertorso', (0, r, 0), 0.02)
OUTFITS = dict(cyber=outfit_cyber, armor=outfit_armor, cardigan=outfit_cardigan, zombie=outfit_zombie)
_outfit_prev = bt_style.outfit
def outfit(ch, a):
    k = a.get('outfit')
    if k in OUTFITS: OUTFITS[k](ch, a)
    else: _outfit_prev(ch, a)
    if k == 'puffer' and a.get('yoke'):   # two-tone street puffer: dark yoke + upper sleeves + hem
        ym = cloth(a['yoke'])
        _b(ch, (2.34, 1.34, 0.36), (0, 0, 3.92), ym, 'Uppertorso', bev=0.12, seg=3)
        for x, s_ in ((-1.5, 'L'), (1.5, 'R')): _b(ch, (1.28, 1.28, 0.5), (x, 0, 3.8), ym, f'Upperarm.{s_}', bev=0.16, seg=3)
bt_style.outfit = outfit

# ---------------- legs ----------------
def legs(ch, a):
    if a.get('stripes'):
        cols = a['stripes']
        for lx, s in ((-0.5, 'L'), (0.5, 'R')):
            for k, c in enumerate(cols[:5]):
                x = lx-0.4+k*0.2; m = cloth(c)
                for zc, bone in ((1.5, 'Upperleg'), (0.62, 'Lowerleg')): _b(ch, (0.2, 1.05, 0.95 if bone == 'Upperleg' else 0.8), (x, 0, zc), m, f'{bone}.{s}', bev=0.0)
    if a.get('ripped'):
        sk = mat('rip_'+a.get('skin', '#e8b894'), a.get('skin', '#e8b894'), 0.6); th = cloth('#e8e4dc')
        for lx, s in ((-0.5, 'L'), (0.5, 'R')):
            _b(ch, (0.55, 0.04, 0.3), (lx, -0.52, 1.05), sk, f'Lowerleg.{s}', bev=0.03)
            for dz in (-0.17, 0.17): _b(ch, (0.6, 0.05, 0.05), (lx, -0.53, 1.05+dz), th, f'Lowerleg.{s}', bev=0)
            if a.get('ripped') == 2: _b(ch, (0.35, 0.04, 0.2), (lx+0.1, -0.52, 1.6), sk, f'Upperleg.{s}', bev=0.03)
    if a.get('cargo'):
        pm = cloth(a.get('pants', '#1a1a1e')); strap = cloth('#0a0a0c')
        for lx, s in ((-0.5, 'L'), (0.5, 'R')):
            _b(ch, (0.18, 0.62, 0.55), (lx*2.06, 0, 1.4), pm, f'Upperleg.{s}', bev=0.04)
            _b(ch, (1.06, 1.06, 0.08), (lx, 0, 1.2), strap, f'Upperleg.{s}', bev=0.0)
        ab(ch, torus(0.32, 0.035, (0.9, -0.3, 1.6), metal('#c8c8cc', 0.2), (0, math.pi/2, 0)), 'Lowertorso')    # hip chain
    if a.get('pinstripe'):
        pm = pinstripe(a.get('pants', a.get('jacket', '#1e1e26')))
        for nm in ('Left Leg', 'Right Leg'): ch['parts'][nm].data.materials[0] = pm

# ---------------- hair ----------------
_hair_prev = bt_style.hair
def hair(ch, a):
    st = a.get('hair')
    if st not in ('mohawk', 'emo', 'messy'): return _hair_prev(ch, a)
    m = hairmat(a.get('hairc', '#2a1a10')); m2 = hairmat(a.get('hairc2', a.get('hairc', '#2a1a10')))
    R4 = lambda sz, loc, rot=(0, 0, 0), bev=0.18, mm=m: _b(ch, sz, loc, mm, 'Head', rot, bev, 4)
    R4((1.36, 1.38, 0.4), (0, 0.03, 5.1), bev=0.17); R4((1.36, 0.56, 1.1), (0, 0.42, 4.62), bev=0.2)
    for sx in (-1, 1): R4((0.2, 0.95, 0.55), (sx*0.64, 0.12, 4.84), bev=0.08)
    r = random.Random(11)
    if st == 'mohawk':            # tall swept anime spikes, two colours
        for k in range(11):
            x = -0.55+k*0.11; y = r.uniform(-0.45, 0.45)
            o = cone(0.3, 0.0, r.uniform(0.9, 1.35), (x, y, 5.55), m if k % 2 else m2, (r.uniform(-0.55, 0.1), r.uniform(-0.45, 0.45), r.uniform(0, 1)), 5)
            soft(o, 0.02); ab(ch, o, 'Head')
        for sx in (-1, 1):
            o = cone(0.26, 0, 0.8, (sx*0.45, -0.45, 5.3), m2, (0.9, sx*0.4, 0), 5); ab(ch, o, 'Head')
    elif st == 'emo':             # long side-swept fringe above one eye
        R4((1.1, 0.3, 0.34), (0.18, -0.55, 5.06), (0.15, 0.22, 0), 0.12); R4((0.32, 0.25, 0.42), (0.6, -0.55, 4.86), (0, 0.15, 0), 0.1)
        for sx in (-1, 1): R4((0.24, 0.9, 0.95), (sx*0.66, 0.15, 4.5), bev=0.1)
    else:                         # messy: chunky tufts
        for k in range(10): R4((0.42, 0.42, 0.34), (r.uniform(-0.5, 0.5), r.uniform(-0.45, 0.45), 5.25+r.uniform(0, 0.1)), (r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), 0), 0.14)
        R4((1.2, 0.3, 0.3), (0, -0.53, 5.0), (0.2, 0, 0), 0.1)
bt_style.hair = hair

# ---------------- accessories ----------------
def acc_visor(ch, a):
    g = mat('visor', a.get('visorc', '#9a7aff'), 0.05, 0.3, a.get('visorc', '#9a7aff'), 2.5); f = metal('#d8d8e0', 0.25)
    attach(ch, soft(_cube((1.32, 0.12, 0.34), (0, -0.66, 4.62), g), 0.05)); attach(ch, _cube((1.38, 0.1, 0.06), (0, -0.67, 4.81), f)); attach(ch, _cube((1.38, 0.1, 0.06), (0, -0.67, 4.43), f))
    for sx in (-1, 1): attach(ch, _cube((0.08, 0.9, 0.14), (sx*0.68, -0.2, 4.62), f))
def acc_robotarm(ch, a):
    mm = metal('#b8bcc4', 0.25); dk = metal('#3a3c44', 0.35); n = glow(a.get('neon', '#30e8ff'), 8)
    _b(ch, (1.16, 1.16, 1.04), (1.5, 0, 3.5), mm, 'Upperarm.R', bev=0.15, seg=3); _b(ch, (1.22, 1.22, 0.14), (1.5, 0, 3.05), dk, 'Upperarm.R', bev=0.04)
    _b(ch, (1.0, 1.0, 0.75), (1.5, 0, 2.62), mm, 'Lowerarm.R', bev=0.15, seg=3); _b(ch, (1.24, 0.05, 0.06), (1.5, -0.62, 2.95), n, 'Lowerarm.R', bev=0)
    for z in (2.15, 2.05):
        for k in range(3): _b(ch, (0.2, 0.3, 0.42), (1.18+k*0.3, -0.2, z-0.15), dk, 'Hand.R', bev=0.05)
def _along(ch, pieces, pivot, deg, bone='Uppertorso'):
    """pieces [(size, u, mat)] laid along an axis tilted deg around Y through pivot (swords on the back)"""
    th = math.radians(deg); ax = Vector((math.sin(th), 0, math.cos(th)))
    for sz, u, m in pieces:
        o = _cube(sz, tuple(Vector(pivot)+ax*u), m); o.rotation_euler = (0, th, 0); soft(o, 0.03); ab(ch, o, bone)
def acc_katana(ch, a):
    n = glow(a.get('neon', '#00c8ff'), 3.5); h = metal('#2a2c34', 0.4)
    _along(ch, [((0.3, 0.06, 5.2), 0.0, n), ((0.62, 0.2, 0.12), -2.7, h), ((0.17, 0.17, 1.1), -3.3, h)], (0, 0.82, 3.6), 142)
def acc_capback(ch, a):
    m = cloth(a.get('capc', '#2a2a30')); st = cloth(a.get('capb', '#d82a3a'))
    o = _cube((1.36, 1.32, 0.5), (0, 0.02, 5.12), m); soft(o, 0.2, 3); attach(ch, o)
    attach(ch, soft(_cube((1.05, 0.7, 0.08), (0, 0.9, 4.95), m, (math.radians(-8), 0, 0)), 0.04))   # brim at the back
    attach(ch, _cube((0.9, 0.06, 0.12), (0, -0.67, 5.0), st))                                            # strap over the forehead
def acc_bandana(ch, a):
    m = cloth(a.get('bandc', '#141418'))
    attach(ch, soft(_cube((1.34, 1.3, 0.5), (0, -0.01, 4.18), m), 0.08))
    o = cone(0.5, 0.0, 0.55, (0, -0.66, 3.75), m, (math.radians(-90), 0, math.radians(45)), 4); o.scale = (1.2, 1, 0.12); attach(ch, o)
    r = random.Random(4)
    for k in range(9): attach(ch, _cube((0.06, 0.03, 0.06), (r.uniform(-0.5, 0.5), -0.66, r.uniform(3.98, 4.38)), mat('bdot', '#c8c8c8', 0.6)))
def acc_goldchain(ch, a):
    g = mat('gold_chain', '#e0b040', 0.2, 1.0)
    for sx in (-1, 1):
        for k in range(9):
            u = k/8; x = sx*(0.5-0.5*u); z = 4.02-0.95*u
            _b(ch, (0.13, 0.08, 0.13), (x, fy(a)+0.02-0.04*u, z), g, 'Uppertorso', (0, math.radians(45*(k % 2)), 0), 0.02)
    _b(ch, (0.34, 0.07, 0.42), (0, fy(a)-0.03, 2.92), g, 'Uppertorso', bev=0.04)
def acc_watch(ch, a): _b(ch, (1.14, 1.14, 0.16), (-1.5, 0, 2.3), mat('gold_chain', '#e0b040', 0.2, 1.0), 'Lowerarm.L', bev=0.03)
def acc_backpack(ch, a):
    m = cloth(a.get('packc', '#6a4a2a'), 'leather' if a.get('packc') in (None, '#6a4a2a') else 'cotton'); st = cloth(a.get('strapc', '#2a2420'))
    _b(ch, (1.7, 0.8, 1.6), (0, 0.95, 3.1), m, 'Uppertorso', bev=0.18, seg=3); _b(ch, (1.3, 0.3, 0.6), (0, 1.38, 2.75), m, 'Uppertorso', bev=0.1)
    for sx in (-1, 1): _b(ch, (0.22, 0.08, 1.4), (sx*0.62, fy(a)+0.02, 3.35), st, 'Uppertorso', bev=0.02); _b(ch, (0.22, 1.1, 0.12), (sx*0.62, 0, 4.06), st, 'Uppertorso', bev=0.02)
    if a.get('packitems') == 'fireworks':
        for k, c in enumerate(('#d82a2a', '#2a6ad8', '#2ad86a')):
            _b(ch, (0.3, 0.3, 1.2), (-0.5+k*0.45, 0.95, 4.1+k*0.1), cloth(c), 'Uppertorso', (0, (k-1)*0.2, 0), 0.05)
def acc_controller(ch, a):
    m = mat('pad', '#1a1a20', 0.35); n = glow('#40a0ff', 6)
    for o in (_cube((0.9, 0.3, 0.5), (-1.5, -0.55, 1.75), m), _cube((0.3, 0.32, 0.55), (-1.85, -0.55, 1.45), m), _cube((0.3, 0.32, 0.55), (-1.15, -0.55, 1.45), m), _cube((0.4, 0.05, 0.08), (-1.5, -0.72, 1.85), n)):
        soft(o, 0.06); ab(ch, o, 'Hand.L')
def acc_pet(ch, a):
    k = a.get('petkind', 'cat'); x, z = 1.5, 4.1; B = lambda o: ab(ch, o, 'Uppertorso')
    if k == 'cat':
        body = mat('catbody', '#1a1c26', 0.5); ey = glow(a.get('neon', '#30e8ff'), 10)
        B(sph(0.42, (x, 0.1, z+0.35), body, (0.8, 1.1, 0.8))); B(sph(0.36, (x, -0.3, z+0.85), body))
        for sx in (-1, 1): B(cone(0.14, 0, 0.3, (x+sx*0.2, -0.3, z+1.22), body, (0, sx*0.3, 0), 4)); B(sph(0.07, (x+sx*0.14, -0.62, z+0.9), ey, seg=8))
        B(_cube((0.08, 0.08, 0.7), (x+0.2, 0.55, z+0.65), body, (0.5, 0, 0)))
    elif k == 'imp':
        red = mat('imp', '#6a0e14', 0.45); ey = glow('#ffa000', 4); wing = mat('impwing', '#3a080c', 0.6); hn = mat('horn', '#1a1014', 0.4)
        B(sph(0.42, (x, 0.05, z+0.6), red))
        for sx in (-1, 1):
            B(cone(0.13, 0, 0.5, (x+sx*0.24, 0.0, z+1.1), hn, (0, sx*0.45, 0), 8)); B(_cube((0.16, 0.05, 0.07), (x+sx*0.15, -0.38, z+0.7), ey, (0, -sx*0.4, 0)))
            B(_cube((0.9, 0.05, 0.6), (x+sx*0.7, 0.25, z+0.85), wing, (0, sx*0.55, sx*0.35))); B(cone(0.05, 0, 0.3, (x+sx*0.1, -0.38, z+0.42), mat('fang', '#f2f2f2', 0.3), (math.pi, 0, 0), 4))
        B(_cube((0.08, 0.08, 0.7), (x, 0.45, z+0.3), red, (0.8, 0, 0)))
    elif k == 'brain':
        p = mat('brainpink', '#f08aa0', 0.5); ey = mat('eyew', '#ffffff', 0.3); pu = mat('pupil', '#101010', 0.3)
        r = random.Random(2)
        for i in range(7): B(sph(0.22, (x+r.uniform(-0.2, 0.2), r.uniform(-0.15, 0.2), z+0.45+r.uniform(-0.12, 0.15)), p))
        for sx in (-1, 1): B(sph(0.09, (x+sx*0.12, -0.32, z+0.55), ey, seg=10)); B(sph(0.045, (x+sx*0.12, -0.4, z+0.55), pu, seg=8))
def acc_hornhelm(ch, a):
    pm = metal(a.get('plate', '#2a2628'), 0.4); lava = glow(a.get('lava', '#ff3c00'), 4, 'lava'); hm = mat('hornm', '#1a1416', 0.4)
    for sz, loc in (((1.42, 1.42, 0.3), (0, 0, 5.22)), ((1.42, 0.3, 1.4), (0, 0.64, 4.55)), ((0.22, 1.4, 1.35), (-0.72, 0, 4.6)), ((0.22, 1.4, 1.35), (0.72, 0, 4.6)),
                    ((1.42, 0.16, 0.24), (0, -0.7, 5.02))):
        attach(ch, soft(_cube(sz, loc, pm), 0.06))
    attach(ch, cone(0.22, 0.0, 0.7, (0, -0.55, 5.55), pm, (0.3, 0, 0), 4)); attach(ch, sph(0.11, (0, -0.8, 5.05), glow('#ff6a00', 4.5, 'lavagem2'), (1, 0.5, 1.4), 10))
    for sx in (-1, 1):
        attach(ch, cone(0.22, 0.06, 1.1, (sx*0.95, 0, 5.55), hm, (0, sx*0.75, 0), 10)); attach(ch, cone(0.06, 0, 0.6, (sx*1.25, 0, 6.25), lava, (0, -sx*0.2, 0), 8))
        attach(ch, _cube((0.05, 0.05, 0.9), (sx*0.83, -0.3, 4.6), lava))
def acc_cape(ch, a):
    m = cloth(a.get('capec', '#4a1210'), 'wool'); r = random.Random(7)
    _b(ch, (2.3, 0.1, 3.6), (0, 0.72, 2.25), m, 'Uppertorso', (math.radians(8), 0, 0), 0.02)
    for k in range(6): _b(ch, (0.38, 0.1, r.uniform(0.3, 0.8)), (-0.95+k*0.38, 0.86, 0.3), m, 'Uppertorso', (math.radians(8), 0, r.uniform(-0.2, 0.2)), 0.02)
    for k in range(8): _b(ch, (0.06, 0.06, 0.06), (r.uniform(-1, 1), 0.82, r.uniform(0.5, 3.5)), glow('#ff5000', 4), 'Uppertorso', bev=0)   # embers
def acc_lavasword(ch, a):
    lava = glow(a.get('lava', '#ff3c00'), 3.5, 'lavablade'); dk = metal('#1e1a1c', 0.4)
    _along(ch, [((0.95, 0.12, 4.6), 1.2, lava), ((0.35, 0.16, 4.2), 1.1, dk), ((1.5, 0.3, 0.3), -1.25, dk), ((0.3, 0.3, 1.1), -1.95, dk)], (0, 0.95, 3.3), 30)
def acc_bananasuit(ch, a):
    y = mat('banana', '#f2d21a', 0.45); br = mat('bananatip', '#5a3a14', 0.6)
    o = sph(1.0, (0, 0.62, 3.75), y, (1.55, 1.0, 3.55), 32); o.rotation_euler = (0, 0.1, 0); ab(ch, o, 'Uppertorso')
    ab(ch, cone(0.34, 0.12, 0.6, (0.35, 0.58, 7.4), br, (0.15, 0.25, 0)), 'Uppertorso'); ab(ch, sph(0.3, (-0.3, 0.6, 0.35), br, (1, 1, 0.6), 12), 'Uppertorso')
    for sx in (-1, 1): ab(ch, sph(0.3, (sx*1.25, 0.25, 4.6), y, (0.5, 1.6, 2.6), 16), 'Uppertorso')   # peel edges framing the face
def acc_chicken(ch, a):
    y = mat('rubberchicken', '#f2c21a', 0.3); rd = mat('comb', '#d82020', 0.4); og = mat('beak', '#f08a10', 0.4)
    for o in (sph(0.3, (-1.5, -0.75, 1.3), y, (0.8, 0.8, 1.9), 16), sph(0.24, (-1.5, -0.75, 2.05), y, seg=14), cone(0.1, 0, 0.3, (-1.5, -1.0, 2.0), og, (math.radians(-90), 0, 0), 8),
              _cube((0.06, 0.25, 0.22), (-1.5, -0.75, 2.33), rd), _cube((0.06, 0.12, 0.2), (-1.5, -0.93, 1.88), rd)):
        ab(ch, o, 'Hand.L')
def acc_roundglasses(ch, a):
    g = metal('#121214', 0.3)
    for x in (-0.27, 0.27): attach(ch, torus(0.2, 0.03, (x, -0.65, 4.63), g, (math.pi/2, 0, 0)))
    attach(ch, _cube((0.16, 0.04, 0.04), (0, -0.65, 4.66), g))
    for sx in (-1, 1): attach(ch, _cube((0.04, 0.7, 0.04), (sx*0.5, -0.32, 4.66), g))
def acc_halo(ch, a): attach(ch, torus(0.48, 0.05, (0, 0, 5.95), glow('#ffc400', 3, 'halo'), (0.15, 0, 0)))
def acc_books(ch, a):
    """stack carried on the forearms (pose 'hold'): lunchbox under, books on top, all below the face"""
    _b(ch, (1.3, 0.8, 0.4), (0, -1.0, 2.86), metal('#8a909a', 0.4), 'Uppertorso', bev=0.06)
    z = 3.12
    for k, (c, h) in enumerate((('#2a5ab0', 0.2), ('#b03a2a', 0.18), ('#3a8a4a', 0.2))):
        _b(ch, (1.5-k*0.1, 1.0, h), (0.04*(k-1), -1.0, z+h/2), cloth(c), 'Uppertorso', (0, 0, 0.06*(k-1)), 0.03); z += h
def acc_badge(ch, a): _b(ch, (0.32, 0.05, 0.32), (0.6, fy(a), 3.5), mat('badgey', a.get('badgec', '#f2c21a'), 0.4), 'Uppertorso', bev=0.12, seg=3)
def acc_brain(ch, a):
    p = mat('brainpink', '#f08aa0', 0.5); r = random.Random(9)
    for i in range(8): attach(ch, sph(0.2, (-0.3+r.uniform(-0.2, 0.2), r.uniform(-0.25, 0.25), 5.05+r.uniform(0, 0.06)), p, seg=12))
def acc_hoodup(ch, a):
    m = cloth(a.get('jacket', a.get('shirt', '#3a2a5a')), 'knit')
    for sz, loc in (((1.6, 1.55, 0.28), (0, 0.04, 5.3)), ((1.6, 0.3, 1.7), (0, 0.75, 4.5)), ((0.24, 1.45, 1.5), (-0.79, 0.05, 4.5)), ((0.24, 1.45, 1.5), (0.79, 0.05, 4.5)),
                    ((1.6, 0.2, 0.22), (0, -0.7, 5.22))):
        attach(ch, soft(_cube(sz, loc, m), 0.1, 3))
def acc_horns(ch, a):
    hm = mat('hornd', a.get('hornc', '#2a1a2e'), 0.35)
    for sx in (-1, 1): attach(ch, cone(0.2, 0.05, 0.7, (sx*0.55, 0, 5.65), hm, (0, sx*0.45, 0), 10)); attach(ch, cone(0.06, 0, 0.45, (sx*0.7, 0.05, 6.15), hm, (0, -sx*0.4, 0), 8))
def acc_tommygun(ch, a):
    gm = metal('#1a1a1e', 0.3); wd = mat('gunwood', '#7a4420', 0.55)
    for o in (_cube((0.22, 0.3, 0.6), (-1.5, -0.3, 1.8), wd), _cube((0.2, 0.26, 1.9), (-1.5, -0.42, 0.95), gm), _cube((0.16, 0.16, 0.9), (-1.5, -0.45, -0.3), gm),
              _cyl(0.38, 0.22, (-1.5, -0.62, 1.15), gm, (math.pi/2, 0, 0)), _cube((0.22, 0.3, 0.5), (-1.5, -0.42, 2.25), wd)):
        ab(ch, o, 'Hand.L')
    tip = bpy.data.objects.new(ch['name']+'_tip', None); bpy.context.scene.collection.objects.link(tip); tip.location = (-1.5, -0.45, -0.8); bone_attach(ch, tip, 'Hand.L'); ch['tip'] = tip
def acc_chesttext(ch, a):
    txt = a.get('chest');
    if not txt: return
    F = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
    bpy.ops.object.text_add(location=(0, fy(a)-0.01, 3.2), rotation=(math.pi/2, 0, 0)); o = bpy.context.object; o.data.body = txt
    try: o.data.font = bpy.data.fonts.load(F, check_existing=True)
    except Exception: pass
    o.data.size = min(0.42, 2.6/max(4, len(txt))); o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.extrude = 0.015
    o.data.materials.append(mat('chestt_'+a.get('textc', '#101014'), a.get('textc', '#101014'), 0.6)); ab(ch, o, 'Uppertorso')
ACC.update(visor=acc_visor, robotarm=acc_robotarm, katana=acc_katana, capback=acc_capback, bandana=acc_bandana, goldchain=acc_goldchain, watch=acc_watch,
           backpack=acc_backpack, controller=acc_controller, pet=acc_pet, hornhelm=acc_hornhelm, cape=acc_cape, lavasword=acc_lavasword, bananasuit=acc_bananasuit,
           chicken=acc_chicken, roundglasses=acc_roundglasses, halo=acc_halo, books=acc_books, badge=acc_badge, brain=acc_brain, hoodup=acc_hoodup, horns=acc_horns,
           tommygun=acc_tommygun, chesttext=acc_chesttext)

def resolve(spec):
    """cast entry with \"preset\":\"<name>\" -> preset values overridden by the entry's own keys"""
    if spec.get('preset') in CAST_PRESETS: return dict(CAST_PRESETS[spec['preset']], **{k: v for k, v in spec.items() if k != 'preset'})
    return spec

# extend the factory: legs + chest text run after the outfit (outfit runs after acc)
_mk_prev = bt_style.make_char
def make_char(base, name, spec, face=None, light=False):
    spec = resolve(spec)
    ch = _mk_prev(base, name, spec, face, light)
    if not light or spec.get('hero'):
        legs(ch, spec)
        if spec.get('chest'): acc_chesttext(ch, spec)
    if spec.get('outfit') == 'suit' and spec.get('pinstripe'):
        pm = pinstripe(spec.get('jacket', '#1e1e26'))
        for o in ch['arm'].children:
            if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith(f"cl_wool_{spec.get('jacket', '#1e1e26')}"): o.data.materials[0] = pm
    return ch
bt_style.make_char = make_char; bt_lib.make_char = make_char

# ---------------- poses ----------------
# Lowerarm facts (measured): forward elbow bend = NEGATIVE X, but the rig's LIMIT_ROTATION allows only 0..2.18 (backward),
# so the limit is muted while a pose bends the elbows. Upperarm Y < 0 on .L (and > 0 on .R) swings the forearm inward.
ARM_POSES = {
  'hold':     {'Upperarm.L': (-0.1, -0.45, 0), 'Upperarm.R': (-0.1, 0.45, 0), 'Lowerarm.L': (-1.5, 0, 0), 'Lowerarm.R': (-1.5, 0, 0)},
  'carry':    {'Upperarm.L': (-0.5, -0.3, 0), 'Lowerarm.L': (-1.2, 0, 0), 'Upperarm.R': (-0.8, 0.7, 0), 'Lowerarm.R': (-1.1, 0, 0)},
  'crossed':  {'Upperarm.L': (-0.35, -1.0, 0), 'Lowerarm.L': (-1.75, 0, 0), 'Upperarm.R': (-0.4, 1.0, 0), 'Lowerarm.R': (-1.65, 0, 0)},
}
_pose_prev = bt_lib.pose
def pose(kind, t, ph=0):
    s_ = math.sin; base = 'hold' if kind == 'holdwalk' else kind
    if base not in ARM_POSES: return _pose_prev(kind, t, ph)
    P = dict(ARM_POSES[base]); P['Head'] = (0.03, 0, s_(t*1.1+ph)*0.1)
    if kind == 'holdwalk': s = s_(t*7+ph); P.update({'Upperleg.L': (s*0.55, 0, 0), 'Upperleg.R': (-s*0.55, 0, 0)})
    br = s_(t*2.4+ph)*0.025; ut = P.get('Uppertorso', (0, 0, 0)); P['Uppertorso'] = (ut[0]+br, ut[1], ut[2]); return P
bt_lib.pose = pose
_apply_prev = bt_lib.apply_pose
def apply_pose(ch, kind, t, ph=0):
    _apply_prev(ch, kind, t, ph)
    pb = ch['arm'].pose.bones; P = pose(kind, t, ph)
    for b in ('Lowerarm.L', 'Lowerarm.R'):
        bend = b in P
        for c in pb[b].constraints:
            if c.type == 'LIMIT_ROTATION': c.mute = bend
        pb[b].rotation_mode = 'XYZ'; pb[b].rotation_euler = P.get(b, (0, 0, 0))
bt_lib.apply_pose = apply_pose
_bounce_prev = bt_lib.bounce
def bounce(kind, t, ph=0): return abs(math.cos(t*7+ph))*0.1 if kind == 'holdwalk' else _bounce_prev(kind, t, ph)
bt_lib.bounce = bounce

# ---------------- presets (the two sample images) ----------------
CAST_PRESETS = {
  'cyber':   dict(skin='#f0c8a0', shirt='#121216', pants='#141418', jacket='#121216', outfit='cyber', neon='#30e8ff', neon2='#b040ff', hair='mohawk', hairc='#3aa8ff', hairc2='#a04aff',
                  acc=['visor', 'headphones', 'robotarm', 'katana'], hp='#1a1a22', shoes='#1a1a24', sole='#b080ff', ripped=True, face='Chill', faceScale=1.15, hero=True),
  'street':  dict(skin='#f0c8a0', shirt='#141418', pants='#18181c', jacket='#d02a2a', outfit='puffer', yoke='#141418', trim='#141418', hair='messy', hairc='#6a4424',
                  acc=['capback', 'bandana', 'goldchain', 'backpack', 'controller', 'pet'], petkind='cat', cargo=True, shoes='#e8e4dc', sole='#d02a2a', face='Grr!', faceScale=1.15, hero=True),
  'lavaknight': dict(skin='#f0c8a0', shirt='#2a2628', pants='#1a1618', outfit='armor', plate='#2a2628', lava='#ff5a10', acc=['hornhelm', 'cape', 'lavasword'], hair='short', hairc='#141012',
                  shoes='#1a1618', face='Red Glowing Eyes', brows='angry', faceScale=1.1, hero=True),
  'banana':  dict(skin='#f0c8a0', shirt='#6ae03a', pants='#e040a0', jacket='#6ae03a', outfit='hoodie', stripes=['#e040a0', '#40c0e0', '#a0e040', '#a050e0', '#f0e040'],
                  acc=['bananasuit', 'chicken'], shoes='#f2f2f2', sole='#6ae03a', face='Xtreme Happy', faceScale=1.25, hero=True),
  'nerd':    dict(skin='#f0c8a0', shirt='#f2efe8', pants='#b89a70', jacket='#7a4a2a', outfit='cardigan', tiec='#2a4a9a', hair='short', hairc='#5a3420',
                  acc=['roundglasses', 'halo', 'books', 'badge', 'backpack'], packc='#3a6ab0', shoes='#4a2a18', pose='hold', face='Nervous', faceScale=1.15, hero=True),
  'zombie':  dict(skin='#5fb8a0', shirt='#5a3a6a', pants='#2a3a5a', outfit='zombie', grime=1, ripped=2, acc=['brain', 'eyeglow', 'pet'], petkind='brain', eyec='#ffe040', pose='zstand',
                  shoes=False, face='Angry Zombie', faceScale=1.1, hero=True),
  'mafia':   dict(skin='#e8b894', shirt='#e8e4dc', pants='#16161c', jacket='#16161c', outfit='suit', pinstripe=True, tiec='#a01818', pocket='#c81818', hair='slick', hairc='#141012',
                  acc=['fedora', 'shades', 'goldchain', 'watch', 'ring', 'tommygun'], bandc='#7a0e12', pose='stand', face='Smug', faceScale=1.1, hero=True),
  'devil':   dict(skin='#f0c8a0', shirt='#3a2258', pants='#141418', jacket='#3a2258', outfit='hoodie', chest='TROUBLE', textc='#0c0c10', hair='emo', hairc='#141016',
                  acc=['hoodup', 'horns', 'backpack', 'pet'], packitems='fireworks', packc='#3a3a40', petkind='imp', ripped=True, shoes='#2a2a30', face='Troublemaker', faceScale=1.15, hero=True),
}
