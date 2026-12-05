# bt_toon.py - low-poly cartoon suburb ("In this town" look, user's reference Dec 4 2026).
# Kenney City Kit (Suburban, CC0) houses/fences/trees in kenney/, plus code props: flat road + sidewalks, lamps, toy cars,
# moon, party house (bunting, balloons, bulbs), basketball hoop + ball. Used by bt_world.build('toon_street').
# Scale: Kenney 1 unit ~ one lot; S = 13 -> houses ~14 units tall (~3x the 5.1-unit kid rig).
import bpy, math, os, random
from mathutils import Vector
from bt_lib import AS, mat, hexc, _cube, _cyl
K = f'{AS}/kenney'
S = 13.0
_T = {}
PALETTE = ['#e8e2d4', '#f2c9a0', '#9cc3e6', '#e8a0a0', '#b8d8a8', '#d8c0e8', '#f0e0a0', '#a8b8d0']

def _col(name, var=None):
    """import a Kenney glb once (per colour variation) into a hidden collection for instancing"""
    key = (name, var)
    c = _T.get(key)
    if c and c.name in bpy.data.collections: return c
    path = f'{K}/{name}.glb'
    col = bpy.data.collections.new(f'k_{os.path.basename(name)}_{var}'); bpy.context.scene.collection.children.link(col)
    lc = bpy.context.view_layer.layer_collection.children[col.name]; prev = bpy.context.view_layer.active_layer_collection
    bpy.context.view_layer.active_layer_collection = lc
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.active_layer_collection = prev
    for o in new:
        o['world'] = 1
        if o.type != 'MESH': continue
        for i, m in enumerate(o.data.materials):
            if not m: continue
            m2 = m.copy(); o.data.materials[i] = m2
            for n in m2.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image: n.interpolation = 'Closest'   # crisp palette colours
                if n.type == 'TEX_IMAGE' and var:
                    p = f'{K}/{os.path.dirname(name)}/Textures/variation-{var}.png'
                    if os.path.exists(p): n.image = bpy.data.images.load(p, check_existing=True)
            b = m2.node_tree.nodes.get('Principled BSDF')
            if b: b.inputs['Roughness'].default_value = 0.8; b.inputs['Specular IOR Level'].default_value = 0.2
    bpy.context.scene.collection.children.unlink(col); _T[key] = col; return col

def kplace(name, loc, rz=0, s=S, var=None):
    o = bpy.data.objects.new('k_' + os.path.basename(name), None); o.instance_type = 'COLLECTION'; o.instance_collection = _col(name, var)
    bpy.context.scene.collection.objects.link(o); o.location = Vector(loc); o.scale = (s, s, s); o.rotation_euler = (0, 0, math.radians(rz)); o['world'] = 1
    return o

def flat(name, col, rough=0.9, emit=None, es=3):
    return bpy.data.materials.get(name) or mat(name, col, rough, 0, emit, es)

def plane(sx, sy, loc, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.scale = (sx, sy, 1); o.data.materials.append(m); o['world'] = 1; return o

def lamp(x, y, side, look):
    pole = flat('t_pole', '#3a3e48', 0.5)
    _cyl(0.22, 12, (x, y, 6), pole, v=10)['world'] = 1
    a = _cube((3.2, 0.3, 0.3), (x-side*1.5, y, 11.9), pole); a['world'] = 1
    head = _cube((1.4, 0.9, 0.35), (x-side*3.0, y, 11.7), flat('t_lamphead', '#2a2e36', 0.5)); head['world'] = 1
    if 'night' in look or 'dusk' in look:
        g = _cube((1.1, 0.7, 0.08), (x-side*3.0, y, 11.5), flat('t_lampglow', '#fff2c0', 0.4, '#ffe0a0', 12)); g['world'] = 1
        bpy.ops.object.light_add(type='SPOT', location=(x-side*3.0, y, 11.3)); L = bpy.context.object; L.name = 'lamp_t'
        L.data.energy = 2600; L.data.spot_size = math.radians(95); L.data.spot_blend = 0.6; L.data.color = (1, 0.85, 0.6); L.data.shadow_soft_size = 0.6

CAR_COLS = ['#d83030', '#2f9a4a', '#3a6ad0', '#e8c030', '#f0f0f0']
def car(x, y, rz=0, col='#d83030', lights=False):
    """toy low-poly car like the reference (body, cabin, round wheels)"""
    root = bpy.data.objects.new('toycar', None); bpy.context.scene.collection.objects.link(root); root.location = (x, y, 0); root.rotation_euler = (0, 0, math.radians(rz))
    body = flat(f't_car{col}', col, 0.45); glass = flat('t_glass', '#2a3448', 0.15); tyre = flat('t_tyre', '#18181c', 0.8); hub = flat('t_hub', '#c8c8c8', 0.4)
    parts = [_cube((4.2, 9.0, 1.9), (0, 0, 1.55), body), _cube((3.8, 4.6, 1.7), (0, 0.6, 3.25), body), _cube((3.9, 4.0, 1.2), (0, 0.6, 3.3), glass)]
    for wx in (-2.05, 2.05):
        for wy in (-2.9, 2.9):
            parts.append(_cyl(0.95, 0.7, (wx, wy, 0.95), tyre, (0, math.pi/2, 0), 16)); parts.append(_cyl(0.45, 0.74, (wx, wy, 0.95), hub, (0, math.pi/2, 0), 12))
    if lights:
        for lx in (-1.4, 1.4): parts.append(_cube((0.8, 0.1, 0.4), (lx, -4.52, 1.9), flat('t_head', '#fff4d0', 0.3, '#fff0c0', 10)))
    for p in parts: p.parent = root; p['world'] = 1
    return root

def moon(look):
    if 'night' not in look: return
    bpy.ops.mesh.primitive_uv_sphere_add(radius=9, location=(-60, 420, 150), segments=24, ring_count=12); o = bpy.context.object
    o.data.materials.append(flat('t_moon', '#ffffff', 1, '#fffbe8', 6)); o['world'] = 1
    rnd = random.Random(3)
    for k in range(70):   # a few stars
        bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(0.6, 1.3), subdivisions=1, location=(rnd.uniform(-500, 500), rnd.uniform(380, 480), rnd.uniform(110, 330)))
        s = bpy.context.object; s.data.materials.append(flat('t_star', '#ffffff', 1, '#ffffff', 4)); s['world'] = 1

def bunting(p0, p1, n=16, sag=1.2):
    cols = ['#e83030', '#f0b020', '#30a0e0', '#40c060', '#b050d0', '#f07030']
    p0, p1 = Vector(p0), Vector(p1); line = flat('t_rope', '#e8e8e8', 0.8)
    for i in range(n):
        u = (i+0.5)/n; p = p0.lerp(p1, u); p.z -= math.sin(u*math.pi)*sag
        m = flat(f't_flag{i%6}', cols[i % 6], 0.7, cols[i % 6], 0.35)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.55, depth=0.08, location=p-Vector((0, 0, 0.55)), rotation=(math.pi/2, 0, math.atan2((p1-p0).y, (p1-p0).x))); f = bpy.context.object
        f.scale = (1, 1.4, 1); f.rotation_euler.y = math.pi; f.data.materials.append(m); f['world'] = 1
    d = p1-p0; mid = (p0+p1)/2-Vector((0, 0, sag*0.6))
    o = _cyl(0.04, d.length, mid, line, (0, math.pi/2, math.atan2(d.y, d.x)), 6); o['world'] = 1

def balloons(x, y, z=6.5, n=5, seed=1):
    rnd = random.Random(seed); cols = ['#ff4a6a', '#ffd040', '#4ab0ff', '#9a60ff', '#50d080']; s = flat('t_string', '#f0f0f0', 0.8)
    for i in range(n):
        p = Vector((x+rnd.uniform(-1.2, 1.2), y+rnd.uniform(-0.6, 0.6), z+rnd.uniform(0, 2.2)))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.75, location=p, segments=16, ring_count=10); b = bpy.context.object; b.scale = (1, 1, 1.18)
        b.data.materials.append(flat(f't_bal{i%5}', cols[i % 5], 0.25, cols[i % 5], 0.25)); b['world'] = 1
        o = _cyl(0.025, p.z-1.0, (x, y, (p.z)/2), s, v=4); o['world'] = 1

def party_table(x, y, rz=0):
    cloth = flat('t_tablecloth', '#f05a8a', 0.8); w = flat('t_tableleg', '#e8e8e8', 0.6)
    t = _cube((6, 3, 0.3), (x, y, 3.0), cloth); t['world'] = 1
    for lx in (-2.6, 2.6):
        for ly in (-1.2, 1.2): o = _cyl(0.12, 3.0, (x+lx, y+ly, 1.5), w, v=6); o['world'] = 1
    cake = _cyl(0.9, 0.9, (x, y, 3.6), flat('t_cake', '#fff0f4', 0.7), v=20); cake['world'] = 1
    top = _cyl(0.92, 0.15, (x, y, 4.1), flat('t_icing', '#ff5090', 0.5), v=20); top['world'] = 1
    for k, c in enumerate(['#4ab0ff', '#ffd040', '#50d080']):
        o = _cyl(0.35, 0.6, (x-1.8+k*1.8+(0 if k != 1 else 0.001), y-0.6, 3.45), flat(f't_cup{k}', c, 0.4), v=12); o['world'] = 1

def hoop(x, y, rz=0):
    """driveway basketball hoop: pole, white backboard with red square, orange rim, net"""
    root = bpy.data.objects.new('hoop', None); bpy.context.scene.collection.objects.link(root); root.location = (x, y, 0); root.rotation_euler = (0, 0, math.radians(rz))
    pole = flat('t_hpole', '#2a2e36', 0.5); white = flat('t_board', '#f4f4f4', 0.6); red = flat('t_bred', '#d82020', 0.6); rim = flat('t_rim', '#ff6a10', 0.4); net = flat('t_net', '#f0f0f0', 0.9)
    parts = [_cyl(0.3, 13, (0, 0.6, 6.5), pole, v=10), _cube((0.3, 1.6, 0.3), (0, -0.1, 12.6), pole), _cube((5.2, 0.25, 3.4), (0, -0.9, 13.2), white),
             _cube((2.1, 0.27, 1.5), (0, -0.92, 12.6), red), _cube((1.7, 0.28, 1.1), (0, -0.93, 12.6), white)]
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.08, location=(0, -2.1, 12.0)); r = bpy.context.object; r.data.materials.append(rim); parts.append(r)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=1.0, radius2=0.6, depth=1.3, location=(0, -2.1, 11.3), end_fill_type='NOTHING'); n_ = bpy.context.object; n_.data.materials.append(net)
    md = n_.modifiers.new('w', 'WIREFRAME'); md.thickness = 0.06; parts.append(n_)
    for p in parts: p.parent = root; p['world'] = 1
    return root, Vector((x, y, 0))+Vector((0, -2.1, 12.0)).copy()

def ball(name='basketball'):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.62, segments=20, ring_count=12); b = bpy.context.object; b.name = name
    b.data.materials.append(flat('t_ball', '#e8741c', 0.65)); b['world'] = 1
    for rot in ((0, 0, 0), (math.pi/2, 0, 0), (0, math.pi/2, 0)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.625, minor_radius=0.03, rotation=rot); s = bpy.context.object; s.data.materials.append(flat('t_seam', '#1a1210', 0.8)); s.parent = b; s['world'] = 1
    return b

def sky(look):
    w = bpy.context.scene.world; nt = w.node_tree; bg = nt.nodes['Background']
    for n in list(nt.nodes):
        if n.type not in ('BACKGROUND', 'OUTPUT_WORLD'): nt.nodes.remove(n)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Window'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
    top, bot, st = {'toon_night': ('#16224a', '#3a4c80', 1.6), 'toon_dusk': ('#6a78b8', '#f0b090', 1.0), 'toon_day': ('#6aa8f0', '#cfe6fa', 1.0)}.get(look, ('#121a33', '#2c3a62', 1.0))
    e = ramp.color_ramp.elements; e[0].position = 0.35; e[0].color = (*hexc(bot), 1); e[1].position = 0.95; e[1].color = (*hexc(top), 1)
    bg.inputs[1].default_value = st

def lights(look):
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(-30))); s = bpy.context.object
    s.data.energy, s.data.color = {'toon_night': (2.4, (0.66, 0.76, 1.0)), 'toon_dusk': (3.0, (1.0, 0.78, 0.62)), 'toon_day': (4.2, (1, 0.97, 0.92))}.get(look, (1.3, (0.62, 0.72, 1.0)))
    s.data.angle = math.radians(3)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(60), 0, math.radians(150))); f = bpy.context.object; f.data.energy = s.data.energy*0.45; f.data.color = s.data.color; f.data.use_shadow = False   # soft fill: no black sides

def toon_street(look='toon_night', opts=None):
    """Main road along +Y (x -8..8, yellow dashes), sidewalks to |x| 11, lawns, Kenney houses at |x| ~30 facing the road.
    Max's house: right side y 0 (driveway x 11..22 at y -9, hoop at (22,-15) facing the road).
    Party house: left side y 26 (bunting, balloons, bulbs, table at (-18, 26)). Toy cars parked at the curb x +-6."""
    opts = opts or {}; look = look if look.startswith('toon') else 'toon_night'
    _T.clear(); sky(look); lights(look); moon(look)
    night = 'night' in look
    grass = flat('t_grass', '#4f8a3a' if not night else '#3a6a34', 0.95); road = flat('t_road', '#3a3d44', 0.85); walk = flat('t_walk', '#c8c8c4', 0.9); curb = flat('t_curb', '#a8a8a4', 0.9)
    yel = flat('t_yellow', '#f0c020', 0.7)
    plane(3000, 3000, (0, 0, 0), grass)
    plane(16, 700, (0, 60, 0.03), road)
    for sx in (-1, 1):
        plane(3.0, 700, (sx*9.5, 60, 0.12), walk); o = _cube((0.4, 700, 0.3), (sx*8.1, 60, 0.15), curb); o['world'] = 1
    for k in range(-30, 60):
        o = _cube((0.35, 3.2, 0.02), (0, k*8, 0.05), yel); o['world'] = 1
    rnd = random.Random(opts.get('seed', 5)); houses = [f'suburban/building-type-{c}' for c in 'abcdefghijklmnopqrstu']; i = 0
    for sx in (-1, 1):
        for y in range(-130, 170, 26):
            i += 1
            h = houses[rnd.randrange(len(houses))] if not (sx > 0 and y == 0) else 'suburban/building-type-c'
            kplace(h, (sx*31, y, 0), 90 if sx < 0 else -90, S, rnd.choice([None, 'a', 'b', 'c']))
            kplace('suburban/fence-1x4', (sx*20.5, y-9, 0), 0, S*0.9)
            if not (sx > 0 and -30 <= y <= 0): kplace('suburban/tree-large' if rnd.random() < 0.6 else 'suburban/tree-small', (sx*rnd.uniform(15, 19), y+rnd.uniform(6, 10), 0), rnd.uniform(0, 360), S*rnd.uniform(0.9, 1.2))
            kplace('suburban/driveway-long', (sx*16, y-9, 0.06), 90, S*1.4)
    for y in (-90, -40, 10, 60, 110):
        for sx in (-1, 1): lamp(sx*10.2, y+sx*12, sx, look)
    for (x, y, rz, c) in ((-5.6, -36, 0, 0), (5.6, 44, 180, 1), (-5.6, 70, 0, 2), (5.6, -70, 180, 3), (-5.6, 120, 0, 4)):
        car(x, y, rz, CAR_COLS[c], night)
    # party house (left, y 26)
    if opts.get('party', True):
        bunting((-12, 14, 8.5), (-24, 14, 9.5)); bunting((-12, 38, 8.5), (-24, 38, 9.5)); bunting((-12, 14, 8.5), (-12, 38, 8.5), 18)
        balloons(-12.6, 15, 6, 5, 1); balloons(-12.6, 37, 6, 5, 2); party_table(-20, 26, 0)
        from bt_world import bulbs
        bulbs((-24, 16, 10), (-24, 36, 10), 14, 1.0)
        if night:
            for yy in (18, 26, 34):
                bpy.ops.object.light_add(type='POINT', location=(-16, yy, 7)); L = bpy.context.object; L.data.energy = 900; L.data.color = (1, 0.55, 0.85); L.data.shadow_soft_size = 2
    # Max's driveway hoop (right, facing the road)
    if opts.get('hoop', True): hoop(22, -16, -90)   # rim at (19.9, -16, 12) facing the road
