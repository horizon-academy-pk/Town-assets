# bt_world.py - photoreal sets built from the 4K pack (Dec 2026 reference look): snowy Elm Street, frozen lake, Max's room.
# Used by bt_render.py when a shot's "set" is one of WORLDS. Scale: rig ~5.1 units = a 1.5 m kid -> 1 m ~ 3.4 units.
import bpy, math, os, random, json
from mathutils import Vector
from bt_lib import AS, mat, hexc, _cube, _cyl
M = 3.4   # units per metre
WORLDS = ('school_track', 'pov_lunch', 'pov_home', 'pov_living', 'elm_street', 'frozen_lake', 'max_room', 'toon_street', 'rail_station', 'rail_tunnel', 'tiny_sink', 'jungle')
SF = f'{AS}/4k/models/sf'; PH = f'{AS}/4k/models/ph'; TX = f'{AS}/4k/tex'
_CACHE = {}

# ---------------- helpers ----------------
def _imp(path):
    """import a glb/gltf once per shot; returns its top-level objects"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new: o.rotation_mode = 'XYZ'
    return new
def _bbox(objs):
    bpy.context.view_layer.update(); lo = Vector((1e9,)*3); hi = Vector((-1e9,)*3)
    for o in objs:
        if o.type != 'MESH': continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi
def _resolve(path):
    if not os.path.isabs(path): path = f'{AS}/{path}'
    if os.path.isdir(path): path = next((os.path.join(a, b) for a, _, bs in os.walk(path) for b in sorted(bs) if b.endswith(('.gltf', '.glb'))), None)
    return path if path and os.path.exists(path) else None
def _template(path, snow=True):
    """import a model ONCE per shot into a hidden collection; every placement is a collection instance (cheap in RAM and in Cycles)"""
    col = _CACHE.get(('tpl', path))
    if col and col.name in bpy.data.collections: return col
    col = bpy.data.collections.new('tpl_' + os.path.basename(path)[:40]); bpy.context.scene.collection.children.link(col)
    lc = bpy.context.view_layer.layer_collection.children[col.name]; prev = bpy.context.view_layer.active_layer_collection
    bpy.context.view_layer.active_layer_collection = lc
    objs = _imp(path); bpy.context.view_layer.active_layer_collection = prev
    lo, hi = _bbox(objs); col['lo'] = list(lo); col['hi'] = list(hi)
    col.instance_offset = ((lo.x+hi.x)/2, (lo.y+hi.y)/2, lo.z)
    for o in objs:
        if o.type == 'MESH':
            o['world'] = 1
            if snow: o['snowy'] = 1
    bpy.context.scene.collection.children.unlink(col)
    _CACHE[('tpl', path)] = col; return col
def place(path, loc=(0, 0, 0), rz=0, height=None, length=None, s=None, name='w', snow=True):
    """place a model scaled to a target height (or length) in units, standing on loc.z, centred on loc, turned rz degrees"""
    p = _resolve(path)
    if not p: print('MISSING', path); return None
    col = _template(p, snow); lo, hi = Vector(col['lo']), Vector(col['hi']); size = hi-lo
    k = s or (height/max(size.z, 1e-6) if height else length/max(size.x, size.y, 1e-6) if length else 1.0)
    o = bpy.data.objects.new(name, None); o.instance_type = 'COLLECTION'; o.instance_collection = col
    bpy.context.scene.collection.objects.link(o); o.location = Vector(loc); o.scale = (k, k, k); o.rotation_euler = (0, 0, math.radians(rz)); o['world'] = 1
    return o

def pbr(name, tex, scale=1.0, tint=None, rough=None):
    """Poly Haven PBR material from 4k/tex/<id>/ (Diffuse, nor_gl, Rough); falls back to a plain colour"""
    key = (name, tex, scale)
    if key in _CACHE and _CACHE[key].name in bpy.data.materials: return _CACHE[key]
    d = f'{TX}/{tex}'; m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); L.new(tc.outputs['Object'], mp.inputs[0])
    def img(fn, col):
        p = next((f'{d}/{fn}.{e}' for e in ('jpg', 'png', 'exr') if os.path.exists(f'{d}/{fn}.{e}')), None)
        if not p: return None
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True)
        if not col: t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs[0], t.inputs[0]); return t
    dif = img('Diffuse', True)
    if dif:
        if tint:
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
            L.new(dif.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*hexc(tint), 1); L.new(mx.outputs[2], b.inputs['Base Color'])
        else: L.new(dif.outputs[0], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*hexc(tint or '#d8dde4'), 1)
    r = img('Rough', False)
    if r and rough is None: L.new(r.outputs[0], b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rough if rough is not None else 0.7
    n = img('nor_gl', False)
    if n: nm = N.new('ShaderNodeNormalMap'); L.new(n.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], b.inputs['Normal'])
    _CACHE[key] = m; return m

def snow_cover(amount=0.62):
    """reference look: every upward-facing surface of the set models gets a layer of snow (roofs, cars, fences, trees)"""
    done = set()
    for o in bpy.data.objects:   # includes hidden template objects
        if o.type != 'MESH' or not o.get('snowy'): continue
        for slot in o.material_slots:
            m = slot.material
            if not m or m.name in done or not m.use_nodes: continue
            done.add(m.name); nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
            if not out or not out.inputs['Surface'].links: continue
            src = out.inputs['Surface'].links[0].from_socket
            g = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'], sep.inputs[0])
            nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6
            add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; nt.links.new(sep.outputs['Z'], add.inputs[0]); nt.links.new(nz.outputs['Fac'], add.inputs[1])
            ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = amount+0.3; ramp.color_ramp.elements[1].position = amount+0.42
            nt.links.new(add.outputs[0], ramp.inputs[0])
            sn = nt.nodes.new('ShaderNodeBsdfPrincipled'); sn.inputs['Base Color'].default_value = (0.86, 0.9, 0.96, 1); sn.inputs['Roughness'].default_value = 0.55
            try: sn.inputs['Subsurface Weight'].default_value = 0.15
            except Exception: pass
            mix = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(ramp.outputs[0], mix.inputs[0]); nt.links.new(src, mix.inputs[1]); nt.links.new(sn.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs['Surface'])

def plane(size, loc, m, name='plane'):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.scale = (size[0], size[1], 1); o.name = name; o.data.materials.append(m); o['world'] = 1
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)   # object-space textures in real units (the 18x700 road was stretched into streaks)
    return o

def ice_mat():
    m = bpy.data.materials.new('ice'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.12, 0.2, 0.28, 1); b.inputs['Roughness'].default_value = 0.08
    try: b.inputs['Coat Weight'].default_value = 0.6
    except Exception: pass
    v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 0.08
    tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], v.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.02
    L.new(v.outputs['Distance'], cr.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['Factor'].default_value = 1
    inv = N.new('ShaderNodeInvert'); L.new(cr.outputs[0], inv.inputs['Color']); L.new(inv.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (0.12, 0.2, 0.28, 1); mx.inputs[7].default_value = (0.75, 0.85, 0.95, 1); L.new(mx.outputs[2], b.inputs['Base Color'])
    bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.25; L.new(cr.outputs[0], bm.inputs['Height']); L.new(bm.outputs[0], b.inputs['Normal'])
    return m

def warm_light(loc, energy=600, color=(1, 0.62, 0.3), r=0.4, shadow=True, name='warm'):
    bpy.ops.object.light_add(type='POINT', location=loc); L = bpy.context.object; L.name = name; L.data.energy = energy; L.data.color = color
    L.data.shadow_soft_size = r; L.data.use_shadow = shadow; return L

def bulbs(p0, p1, n=14, sag=1.2, col=(1, 0.72, 0.35)):
    """string of warm bulbs between two points (porch / street lights)"""
    m = mat('bulb', '#ffd9a0', 0.4, 0, '#ffc070', 25); p0, p1 = Vector(p0), Vector(p1)
    for i in range(n):
        u = i/(n-1); p = p0.lerp(p1, u); p.z -= math.sin(u*math.pi)*sag
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=p, segments=8, ring_count=6); b = bpy.context.object; b.data.materials.append(m); b['world'] = 1
    warm_light(((p0+p1)/2)-Vector((0, 0, sag)), 300, col, 3, False, 'bulbs')

def snowman(loc, rz=0, scarf=True, goggles=False, hat=True, s=1.0, name='snowman'):
    """code-built snowman (small prop, allowed in code): 3 snow balls, coal eyes/buttons, carrot, twig arms, red scarf"""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.location = Vector(loc); root.rotation_euler = (0, 0, math.radians(rz)); root.scale = (s, s, s)
    snow = bpy.data.materials.get('snowball') or mat('snowball', '#e8eef5', 0.6)
    try: snow.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.3
    except Exception: pass
    coal = mat('coal', '#0c0c0e', 0.5); carrot = mat('carrot', '#e8661a', 0.5); twig = mat('twig', '#3a2614', 0.8); red = mat('scarf_red', '#b01818', 0.85)
    parts = {}
    def add(o, nm):
        o.parent = root; o['world'] = 1; parts[nm] = o; return o
    for nm, r, z in (('b0', 1.55, 1.35), ('b1', 1.15, 3.6), ('head', 0.85, 5.25)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, z), segments=32, ring_count=16); o = bpy.context.object; o.data.materials.append(snow)
        bpy.ops.object.shade_smooth(); o.scale = (1, 1, 0.94); add(o, nm)
    head = parts['head']
    def on_head(o): o.parent = head; o.location = o.location-Vector((0, 0, 5.25)); o['world'] = 1
    for x in (-0.3, 0.3):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(x, -0.76, 5.45), segments=8, ring_count=6); o = bpy.context.object; o.data.materials.append(coal); on_head(o)
    for i in range(5):
        a = math.radians(-50+i*25); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(math.sin(a)*0.55, -0.72+abs(math.sin(a))*0.15, 5.0-abs(math.cos(a))*0.25+0.25), segments=8, ring_count=6)
        o = bpy.context.object; o.data.materials.append(coal); on_head(o)
    bpy.ops.mesh.primitive_cone_add(radius1=0.12, depth=0.8, location=(0, -1.15, 5.25), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.data.materials.append(carrot); on_head(o)
    for z in (3.2, 3.8, 1.2, 1.8):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(0, -1.12 if z > 3 else -1.5, z), segments=8, ring_count=6); o = bpy.context.object; o.data.materials.append(coal); add(o, f'btn{z}')
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=2.6, location=(sx*1.9, 0, 4.1), rotation=(0, math.radians(sx*-60), 0)); o = bpy.context.object; o.data.materials.append(twig); add(o, f'arm{sx}')
    if scarf:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.82, minor_radius=0.2, location=(0, 0, 4.55)); o = bpy.context.object; o.data.materials.append(red); add(o, 'scarf')
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.45, -0.75, 3.95)); o = bpy.context.object; o.scale = (0.28, 0.08, 0.6); o.rotation_euler = (0.15, 0, -0.2); o.data.materials.append(red); add(o, 'tail')
    if hat:
        hm = mat('hat_black', '#121214', 0.55)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.95, depth=0.08, location=(0, 0, 5.95)); o = bpy.context.object; o.data.materials.append(hm); on_head(o)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=1.0, location=(0, 0, 6.45)); o = bpy.context.object; o.data.materials.append(hm); on_head(o)
    if goggles:
        gm = mat('gog', '#2a2a2a', 0.4, 0.6); lens = mat('goglens', '#9ad8ff', 0.05, 0, '#6ac8ff', 1.5)
        for x in (-0.32, 0.32):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.24, depth=0.14, location=(x, -0.8, 5.55), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.data.materials.append(lens); on_head(o)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.87, minor_radius=0.06, location=(0, 0, 5.55)); o = bpy.context.object; o.data.materials.append(gm); on_head(o)
    root['parts'] = list(parts.keys()); return root, parts

def snowfall(cam, t, n=160, seed=7, wind=(0.6, 0.0), near=4.0, far=40):
    """falling flakes in front of the camera. Made ONCE per shot (one mesh, instanced), then only moved each frame:
    creating objects every frame forced Cycles to rebuild the scene each frame (the 7 h+ render)."""
    rnd = random.Random(seed); cam = Vector(cam)
    fl = [o for o in bpy.data.objects if o.name.startswith('flake_')]
    if len(fl) != n:
        for o in fl: bpy.data.objects.remove(o)
        m = bpy.data.materials.get('flake') or mat('flake', '#ffffff', 0.4, 0, '#f2f6ff', 1.2)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=1); base = bpy.context.object; base.data.materials.append(m); me = base.data; bpy.data.objects.remove(base)
        fl = []
        for i in range(n):
            o = bpy.data.objects.new(f'flake_{i:03d}', me); bpy.context.scene.collection.objects.link(o); fl.append(o)
    for i, o in enumerate(sorted(fl, key=lambda o: o.name)):
        d = rnd.uniform(near, far); x = rnd.uniform(-0.7, 0.7)*d; z0 = rnd.uniform(-0.9, 0.9)*d; sp = rnd.uniform(1.2, 2.2); r = rnd.uniform(0.025, 0.055)*(0.6+d/far)
        z = ((z0-t*sp*3.4+40) % 80)-40
        o.location = cam+Vector((x+math.sin(t*1.3+i)*0.4+wind[0]*t, d, z)); o.scale = (r, r, r)

# ---------------- sets ----------------
HOUSES = ['american_house_798ffa.glb', 'suburban_house_efcc22.glb', 'suburban_shabby_house_low_poly_f46783.glb', 'lp_americans_house_mobile_bdd246.glb']
def elm_street(look='winter_night', opts=None):
    """Elm Street: snowy road along +Y, houses both sides behind picket fences, pines, lamps, parked classic cars.
    Road x -9..9, sidewalks/yards to |x| 26, house fronts at |x| ~30. Max's house = first house on the right (x +32, y 10)."""
    if look.startswith('pov') or (opts or {}).get('summer'): return elm_summer(look, opts)
    snow = pbr('snow_ground', 'snow_02', 0.06); road = pbr('road_snow', 'asphalt_02', 0.08, '#c2c8d2')   # packed snow over asphalt, not a black strip
    plane((900, 900), (0, 0, 0), snow, 'snowfield')
    r = plane((18, 700), (0, 60, 0.02), road, 'road')
    for sx in (-1, 1):   # snow banks along the curb
        for k in range(26):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=random.Random(k*7+sx).uniform(1.2, 2.2), location=(sx*10.2, -140+k*12+random.Random(k).uniform(-3, 3), -0.6), segments=16, ring_count=8)
            o = bpy.context.object; o.scale = (1.3, 4.5, 0.55); o.data.materials.append(snow); o['world'] = 1
    rnd = random.Random(11); i = 0
    for sx in (-1, 1):
        for y in (-110, -60, -10, 40, 90, 140):
            h = HOUSES[(i := i+1) % len(HOUSES)]
            place(f'{SF}/{h}', (sx*44, y+rnd.uniform(-4, 4), 0), 90 if sx < 0 else -90, height=rnd.uniform(26, 32), name=f'house{i}')
            warm_light((sx*31, y, 9), 1800, name=f'win{i}'); warm_light((sx*31, y+6, 20), 900, name=f'win{i}b'); warm_light((sx*20, y-8, 6), 700, (1, 0.6, 0.3), 2, True, f'porch{i}')
            place(f'{SF}/fence_pack_low_poly_game_ready_f2ed9f.glb', (sx*24, y, 0), 90, length=34, name=f'fence{i}')
            place(f'{AS}/glb/lite/pine_sapling_medium.glb', (sx*rnd.uniform(52, 70), y+rnd.uniform(-20, 20), 0), rnd.uniform(0, 360), height=rnd.uniform(38, 55), name=f'pine{i}')
            place(f'{AS}/glb/lite/pine_sapling_medium.glb', (sx*rnd.uniform(18, 22), y+22+rnd.uniform(-3, 3), 0), rnd.uniform(0, 360), height=rnd.uniform(16, 24), name=f'fir{i}')
        for y in (-85, -35, 15, 65, 115):
            place(f'{SF}/victorian_street_lamp_b7cebc.glb', (sx*11.5, y, 0), 0, height=16, name='lamp', snow=False)
            warm_light((sx*11.5, y, 15.2), 1600, (1, 0.7, 0.4), 0.5, True, 'lamp_')
    for (x, y, rz, car) in ((-6.5, -30, 0, 'low_poly_car_chrysler_saratoga_1960_3fa89e.glb'), (6.5, 55, 180, 'low_poly_car_chevrolet_c10_pickup_1963_679354.glb'), (-6.5, 100, 0, 'low_poly_car_chrysler_saratoga_1960_3fa89e.glb')):
        place(f'{SF}/{car}', (x, y, 0), rz, length=17, name='car')
    place(f'{PH}/fire_hydrant', (11, 28, 0), 0, height=2.8, name='hydrant')
    bulbs((-24, 6, 9), (-24, 30, 9)); bulbs((24, -40, 9), (24, -16, 9)); bulbs((24, -16, 9), (24, 8, 9))
    for sx in (-1, 1): drifts((sx*17, 0), 0, 1, 1, 9)
    for y0 in range(-120, 140, 30):
        for sx in (-1, 1): drifts((sx*16, y0), 1, 7, 6, y0+sx*100, avoid=((16, -6, 4), (18, -2, 3), (14, -10, 3)))
    footprints((12, -14), (17, -4)); footprints((2, -40), (12, -14), seed=3)
    sled((20, -14), 60)
    snow_cover()

def elm_summer(look='pov_dawn', opts=None):
    """Elm Street in summer (Dec 16 2026, Long #1): same geography as the winter version (road x -9..9 along +Y, fences |x| 24,
    houses |x| 44, lamps x +-11.5 at y -85/-35/15/65/115, cars at (-6.5,-30) (6.5,55) (-6.5,100), hydrant (11,28)), but green lawns,
    clean asphalt, leafy trees, flower beds, mailboxes, trash bins at the curb. Leo's house = right side y -10 (porch ~ (30,-10)).
    opts: 'bins' list of [x,y,fallT] for trash bins (fallT = time the bin tips over, null = stands)."""
    opts = opts or {}
    lawn = pbr('lawn', 'leafy_grass', 0.05, '#6aaa44', 0.92); road = pbr('road', 'asphalt_02', 0.08, '#8a8c92')
    side = pbr('sidewalk', 'concrete_floor_02', 0.08, '#d8d4cc', 0.8)
    plane((900, 900), (0, 0, 0), lawn, 'lawn'); plane((18, 700), (0, 60, 0.02), road, 'road')
    for sx in (-1, 1): plane((4.0, 700), (sx*11.0, 60, 0.05), side, 'sidewalk')
    yel = mat('roadline', '#f2c23a', 0.6)
    for y in range(-280, 400, 14): o = _cube((0.35, 7, 0.02), (0, y, 0.04), yel); o['world'] = 1
    rnd = random.Random(11); i = 0
    trees = [f'{PH}/tree_small_02', f'{PH}/island_tree_01', f'{PH}/jacaranda_tree', f'{PH}/island_tree_02']
    for sx in (-1, 1):
        for y in (-110, -60, -10, 40, 90, 140):
            h = HOUSES[(i := i+1) % len(HOUSES)]
            place(f'{SF}/{h}', (sx*44, y+rnd.uniform(-4, 4), 0), 90 if sx < 0 else -90, height=rnd.uniform(26, 32), name=f'house{i}', snow=False)
            place(f'{SF}/fence_pack_low_poly_game_ready_f2ed9f.glb', (sx*24, y, 0), 90, length=34, name=f'fence{i}', snow=False)
            tp = trees[i % len(trees)]
            if not place(tp if tp.startswith('/') else f'{AS}/{tp}', (sx*rnd.uniform(18, 22), y+22+rnd.uniform(-3, 3), 0), rnd.uniform(0, 360), height=rnd.uniform(18, 26), name=f'tree{i}', snow=False):
                place(f'{AS}/glb/lite/pine_sapling_medium.glb', (sx*rnd.uniform(18, 22), y+22, 0), 0, height=20, name=f'tree{i}', snow=False)
            place(f'{AS}/glb/lite/pine_sapling_medium.glb', (sx*rnd.uniform(52, 70), y+rnd.uniform(-20, 20), 0), rnd.uniform(0, 360), height=rnd.uniform(38, 55), name=f'pine{i}', snow=False)
            fl = mat(f'flower{i}', ['#e8483a', '#f2c23a', '#f06aa8', '#ffffff'][i % 4], 0.7)
            for k in range(10):   # flower bed along the fence
                bpy.ops.mesh.primitive_ico_sphere_add(radius=0.55, subdivisions=1, location=(sx*23.0, y-8+k*1.6, 0.5)); o = bpy.context.object; o.data.materials.append(fl); o['world'] = 1
            mailbox((sx*13.6, y-6, 0), 90 if sx < 0 else -90, 0.9, name=f'mbox{i}')
        for y in (-85, -35, 15, 65, 115):
            place(f'{SF}/victorian_street_lamp_b7cebc.glb', (sx*11.5, y, 0), 0, height=16, name='lamp', snow=False)
    for (x, y, rz, car) in ((-6.5, -30, 0, 'low_poly_car_chrysler_saratoga_1960_3fa89e.glb'), (6.5, 55, 180, 'low_poly_car_chevrolet_c10_pickup_1963_679354.glb'), (-6.5, 100, 0, 'low_poly_car_chrysler_saratoga_1960_3fa89e.glb')):
        place(f'{SF}/{car}', (x, y, 0), rz, length=17, name='car', snow=False)
    place(f'{PH}/fire_hydrant', (11, 28, 0), 0, height=2.8, name='hydrant', snow=False)
    import bt_track as T
    for k, b in enumerate(opts.get('bins', [])):   # curb trash bins (real model when the pack has one)
        o = T._place([T._find('wheelie bin'), T._find('garbage bin')], (b[0], b[1], 0), b[3] if len(b) > 3 else 0, h=4.2, name=f'bin{k}')
        if not o:
            o = _cube((2.6, 2.6, 4.0), (b[0], b[1], 2.0), mat('bin', '#2e6a3a', 0.5)); o['world'] = 1
        o['fallT'] = b[2] if len(b) > 2 and b[2] is not None else -1; o['bin'] = 1
    porch = opts.get('porch')   # Leo's porch: rocking chair + grandpa spot
    if porch: place(f'{PH}/Rockingchair_01', (porch[0], porch[1], 0), porch[2] if len(porch) > 2 else -90, height=5.2, name='rocker', snow=False)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(90-(14 if look == 'pov_dawn' else 40)), 0, math.radians(70 if look == 'pov_dawn' else -35)))
    s = bpy.context.object; s.data.energy = 3.6 if look == 'pov_dawn' else 4.4; s.data.color = (1.0, 0.76, 0.5) if look == 'pov_dawn' else (1.0, 0.94, 0.85); s.data.angle = math.radians(1.2)

def frozen_lake(look='winter_night', opts=None):
    """frozen lake: ice disc r 120 at the origin, open snowy shore r 120-150 (keep cameras inside r 148), pine forest r 152-230."""
    snow = pbr('snow_ground', 'snow_02', 0.06); plane((900, 900), (0, 0, -0.05), snow, 'snowfield')
    bpy.ops.mesh.primitive_circle_add(radius=120, vertices=96, fill_type='NGON', location=(0, 0, 0.03)); ice = bpy.context.object; ice.name = 'ice'; ice.data.materials.append(ice_mat()); ice['world'] = 1
    rnd = random.Random(5)
    for k in range(90):
        a = rnd.uniform(0, 2*math.pi); r = rnd.uniform(152, 230)
        place(f'{SF}/snowy_pine_trees_pack_ps1_low_poly_6c588e.glb' if k % 3 == 0 else f'{AS}/glb/lite/pine_sapling_medium.glb', (math.cos(a)*r, math.sin(a)*r, 0), rnd.uniform(0, 360), height=rnd.uniform(40, 70), name=f'pine{k}')
    for k in range(18):   # snow mounds on the shore
        a = rnd.uniform(0, 2*math.pi); r = rnd.uniform(124, 148)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rnd.uniform(3, 6), location=(math.cos(a)*r, math.sin(a)*r, -1), segments=16, ring_count=8); o = bpy.context.object; o.scale = (1.6, 1.6, 0.45); o.data.materials.append(snow); o['world'] = 1
    place(f'{SF}/snowy_fallen_tree_65f7df.glb', (44, -138, 0), 20, length=40, name='log')
    place(f'{PH}/painted_wooden_bench', (22, -132, 0), 180, length=10, name='bench')
    place(f'{SF}/victorian_street_lamp_b7cebc.glb', (14, -134, 0), 0, height=16, name='lamp', snow=False); warm_light((14, -134, 15.2), 2200, (1, 0.7, 0.4), 0.5, True, 'lamp_')
    place(f'{SF}/victorian_street_lamp_b7cebc.glb', (-18, -134, 0), 0, height=16, name='lamp2', snow=False); warm_light((-18, -134, 15.2), 2200, (1, 0.7, 0.4), 0.5, True, 'lamp_2')
    bulbs((-18, -134, 13), (14, -134, 13), n=20, sag=2.5)
    drifts((0, 0), 122, 146, 70, 4, avoid=((0, -128, 8), (-2, -130, 4)))
    footprints((-2, -148), (0, -121)); footprints((6, -146), (6, -119), seed=2)
    sled((-13, -123), 30)
    snow_cover()

def max_room(look='winter_night', opts=None):
    """Max's bedroom at night (coded shell, last resort) dressed with real props. Window opening x -6..6, z 6.8..17.2 in the back wall (y 14);
    the snowy yard is outside (snowman spot (0, 40)). opts: curtains 'open'|'closed'."""
    opts = opts or {}
    wall = pbr('room_wall', 'painted_plaster_wall', 0.12, '#5a6a8a'); floor = pbr('room_floor', 'wood_floor', 0.1)
    plane((44, 40), (0, -6, 0), floor, 'floor')
    for (sz, loc) in (((16, 0.5, 26), (-14, 14.25, 13)), ((16, 0.5, 26), (14, 14.25, 13)), ((12, 0.5, 6.8), (0, 14.25, 3.4)), ((12, 0.5, 8.8), (0, 14.25, 21.6)),
                      ((0.5, 40, 26), (-22, -6, 13)), ((0.5, 40, 26), (22, -6, 13)), ((44, 40, 0.5), (0, -6, 26))):
        o = _cube(sz, loc, wall); o['world'] = 1
    fr = mat('winframe', '#e8e4dc', 0.5)
    for sz, loc in (((12.6, 0.8, 0.5), (0, 14, 17.2)), ((12.6, 0.8, 0.5), (0, 14, 6.8)), ((0.5, 0.8, 10.8), (-6.2, 14, 12)), ((0.5, 0.8, 10.8), (6.2, 14, 12)), ((0.3, 0.8, 10.8), (0, 14, 12)), ((12, 0.8, 0.3), (0, 14, 12))):
        o = _cube(sz, loc, fr); o['world'] = 1
    cur = mat('curtain', '#2a3a6a', 0.9)
    closed = opts.get('curtains', 'open') == 'closed'
    if closed:   # moonlit curtains with the snowman's shadow on them
        cur = mat('curtain_lit', '#3a4f86', 0.9, 0, '#2c4a90', 0.55)
        sil = mat('silhouette', '#05070d', 1.0)
        for r, z in ((1.6, 9.4), (1.2, 12.0), (0.9, 14.1)):
            bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.05, location=(1.2, 13.05, z), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.data.materials.append(sil); o['world'] = 1
    for x in ((-3.2, 3.2) if closed else (-8.4, 8.4)): o = _cube((6.4 if closed else 4.2, 0.6, 15), (x, 13.4, 13.5), cur); o['world'] = 1
    bed = mat('bedsheet', '#3a5aa0', 0.85); wood = mat('bedwood', '#6a4a30', 0.7)
    _cube((10, 16, 2.2), (-14, -2, 1.6), wood); _cube((9.6, 15.4, 1.4), (-14, -2, 3.3), bed); _cube((7, 3, 1.2), (-14, 4.5, 4.4), mat('pillow', '#e8e8f0', 0.8))
    place(f'{PH}/wooden_bookshelf_worn', (17, 4, 0), -90, height=18, name='shelf', snow=False)
    place(f'{PH}/Television_01', (16, -14, 6), -90, height=4, name='tv', snow=False)
    warm_light((-14, 6, 9), 260, (1, 0.6, 0.3), 1.0, True, 'nightlamp')
    # outside: snowy yard, fence, pines, moonlight
    snow = pbr('snow_ground', 'snow_02', 0.06); plane((400, 300), (0, 165, -2), snow, 'yard')
    place(f'{SF}/fence_pack_low_poly_game_ready_f2ed9f.glb', (0, 70, -2), 0, length=60, name='fence')
    for k, (x, y) in enumerate(((-40, 90), (30, 110), (-10, 140), (55, 80), (-70, 120))):
        place(f'{AS}/glb/lite/pine_sapling_medium.glb', (x, y, -2), k*40, height=40+k*4, name=f'pine{k}')
    bpy.ops.object.light_add(type='AREA', location=(0, 30, 30)); L = bpy.context.object; L.data.energy = 9000; L.data.size = 30; L.data.color = (0.55, 0.7, 1.0); L.rotation_euler = (math.radians(-35), 0, 0)
    snow_cover()

def winter_lights(look):
    """moonlit night: cool sun + soft sky; warm practicals come from the sets"""
    if look.startswith(('toon', 'tiny', 'pov', 'jungle')): return   # bt_toon / bt_tiny light their own sets
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(-35))); s = bpy.context.object; s.data.energy = 0.75 if 'night' in look else 3.5
    s.data.color = (0.72, 0.8, 1.0) if 'night' in look else (1, 0.96, 0.9); s.data.angle = 0.03
    if look.startswith('rail'): s.data.energy = 0.35 if 'night' in look else 2.5   # army night sets: moon only as a soft rim, lamps carry the light
    if look.startswith('army'):   # Dec 10 bright army looks: golden hour (default), clear day, readable blue night
        cfg = {'army_golden': (4.2, (1.0, 0.78, 0.52), 22), 'army_day': (4.8, (1.0, 0.97, 0.92), 50), 'army_blue': (1.6, (0.62, 0.76, 1.0), 40)}
        e, col, elev = cfg.get(look, cfg['army_golden'])
        s.data.energy = e; s.data.color = col; s.data.angle = 0.06; s.rotation_euler = (math.radians(90-elev), 0, math.radians(-35))

def build(name, look='winter_night', opts=None):
    _CACHE.clear()   # setup() opened a new .blend: old materials/collections are gone
    if name == 'jungle':   # Long #2 'The Jungle Behind Our Town' (bt_jungle, Dec 17 2026)
        import bt_jungle; bt_jungle.jungle(look, opts); return
    if name == 'school_track':   # Long #1 'The Slowest Kid': running track / Sports Day stadium (bt_track, Dec 16 2026)
        import bt_track; bt_track.school_track(look, opts); return
    if name == 'pov_lunch':   # POV 'Change of Seat' school cafeteria (bt_school, Dec 16 2026)
        import bt_school; bt_school.pov_lunch(look, opts); return
    if name == 'pov_home':   # POV v2 open-plan home (bt_home, Dec 12 2026)
        import bt_home; bt_home.pov_home(look, opts); return
    if name == 'pov_living':   # In This Town POV Shorts (bt_home, Dec 11 2026)
        import bt_home; bt_home.pov_living(look, opts); return
    if name == 'toon_street':
        import bt_toon; bt_toon.toon_street(look, opts); return
    if name == 'tiny_sink':   # Tiny Blocks (bt_tiny, Dec 10 2026)
        import bt_tiny; bt_tiny.tiny_sink(look, opts); return
    if name in ('rail_station', 'rail_tunnel'):   # Army Secret Missions (bt_rail, Dec 9 2026)
        import bt_rail; getattr(bt_rail, name)(look, opts); return
    {'elm_street': elm_street, 'frozen_lake': frozen_lake, 'max_room': max_room}[name](look, opts)

def ice_hole(loc, r=4.5):
    """broken ice: black water disc with jagged white ice chunks around it (returns the objects)"""
    _n0 = set(bpy.data.objects.keys())
    w = mat('blackwater', '#02060c', 0.02); bpy.ops.mesh.primitive_circle_add(radius=r, vertices=14, fill_type='NGON', location=(loc[0], loc[1], 0.06)); o = bpy.context.object; o.data.materials.append(w); o['world'] = 1
    rnd = random.Random(int(loc[0]*7+loc[1])); ice = mat('icechunk', '#c8dcec', 0.1)
    for k in range(10):
        a = k/10*2*math.pi+rnd.uniform(-0.2, 0.2); rr = r+rnd.uniform(-0.3, 0.6)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(loc[0]+math.cos(a)*rr, loc[1]+math.sin(a)*rr, 0.15)); c = bpy.context.object
        c.scale = (rnd.uniform(0.8, 1.8), rnd.uniform(0.6, 1.4), 0.25); c.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), a); c.data.materials.append(ice); c['world'] = 1
    return [o for k, o in bpy.data.objects.items() if k not in _n0]

def scarf_prop(loc, rz=0, s=1.0):
    """the red scarf lying / floating (a long flat strip with a fold)"""
    red = bpy.data.materials.get('scarf_red') or mat('scarf_red', '#b01818', 0.85)
    for k, (dx, dy, a) in enumerate(((0, 0, 0), (1.4, 0.5, 35), (-1.2, 0.3, -25))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(loc[0]+dx*s, loc[1]+dy*s, loc[2] if len(loc) > 2 else 0.12)); o = bpy.context.object
        o.scale = (1.6*s, 0.55*s, 0.08*s); o.rotation_euler = (0, 0, math.radians(rz+a)); o.data.materials.append(red); o['world'] = 1

def drifts(center, r0, r1, n=40, seed=3, avoid=()):
    """lumpy snow drifts and broken twigs so the foreground is never flat white"""
    rnd = random.Random(seed); snow = bpy.data.materials.get('snow_ground') or pbr('snow_ground', 'snow_02', 0.06); twig = mat('twig', '#3a2614', 0.8)
    for k in range(n):
        a = rnd.uniform(0, 2*math.pi); r = rnd.uniform(r0, r1); x, y = center[0]+math.cos(a)*r, center[1]+math.sin(a)*r
        if any(math.hypot(x-ax, y-ay) < ar for ax, ay, ar in avoid): continue
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rnd.uniform(0.6, 2.2), location=(x, y, -0.35), segments=16, ring_count=8); o = bpy.context.object
        o.scale = (rnd.uniform(1, 2.2), rnd.uniform(1, 2.2), rnd.uniform(0.25, 0.5)); o.data.materials.append(snow); o['world'] = 1
        if k % 3 == 0:
            bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=rnd.uniform(1.2, 2.6), location=(x+1, y, 0.25), rotation=(math.radians(85), 0, rnd.uniform(0, 3))); t = bpy.context.object; t.data.materials.append(twig); t['world'] = 1
def footprints(p0, p1, step=1.3, seed=1):
    """a trail of dark boot prints in the snow from p0 to p1"""
    m = bpy.data.materials.get('print') or mat('print', '#aeb9cb', 0.9); p0, p1 = Vector((*p0, 0)), Vector((*p1, 0)); d = p1-p0; n = int(d.length/step); side = Vector((-d.y, d.x, 0)).normalized()*0.45
    for i in range(n):
        p = p0+d*(i/max(1, n))+side*(1 if i % 2 else -1)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.04, location=(p.x, p.y, 0.05), vertices=12); o = bpy.context.object
        o.scale = (0.32, 0.75, 1); o.rotation_euler = (0, 0, math.atan2(d.y, d.x)-math.pi/2); o.data.materials.append(m); o['world'] = 1
def sled(loc, rz=0):
    wood = mat('sledwood', '#8a4a22', 0.6); metal = mat('sledrun', '#b02020', 0.35, 0.6)
    for x in (-0.5, 0, 0.5): o = _cube((0.35, 3.6, 0.12), (loc[0]+x, loc[1], 0.55), wood); o['world'] = 1; o['snowy'] = 1
    for x in (-0.65, 0.65): o = _cube((0.08, 4.0, 0.12), (loc[0]+x, loc[1], 0.12), metal); o['world'] = 1
    o = _cube((1.4, 0.12, 0.5), (loc[0], loc[1]+1.9, 0.6), wood); o['world'] = 1

def mailbox(loc, rz=0, s=1.0, name='mailbox'):
    """old blue street mailbox (code prop): rounded-top body, 4 legs, slot, red side flag that can rise, blue glow (material + light)"""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.location = Vector(loc); root.rotation_euler = (0, 0, math.radians(rz)); root.scale = (s, s, s)
    blue = mat(name+'_blue', '#1f4fa0', 0.45, 0.35, '#3aa0ff', 0.0); dark = mat('mb_dark', '#0d1420', 0.5, 0.4); red = mat('mb_red', '#c01818', 0.4, 0.2); white = mat('mb_white', '#e8ecf2', 0.5)
    parts = {}
    def add(o, nm): o.parent = root; o['world'] = 1; o['snowy'] = 1; parts[nm] = o; return o
    add(_cube((2.4, 2.0, 3.2), (0, 0, 3.0), blue), 'body')
    bpy.ops.mesh.primitive_cylinder_add(radius=1.2, depth=2.0, location=(0, 0, 4.6), rotation=(math.radians(90), 0, 0), vertices=32); o = bpy.context.object; o.data.materials.append(blue); add(o, 'top')
    add(_cube((1.5, 0.08, 0.28), (0, -1.03, 4.2), dark), 'slot')
    add(_cube((1.6, 0.06, 0.5), (0, -1.02, 2.6), white), 'label')
    for x in (-1.0, 1.0):
        for y in (-0.8, 0.8): add(_cube((0.22, 0.22, 1.4), (x, y, 0.7), dark), f'leg{x}{y}')
    piv = bpy.data.objects.new(name+'_flagpiv', None); bpy.context.scene.collection.objects.link(piv); piv.parent = root; piv.location = (1.25, 0.6, 3.0); parts['flag'] = piv
    o = _cube((0.08, 0.12, 1.6), (0, 0, 0.8), red); o.parent = piv; o.location = (0, 0, 0.8); o['world'] = 1
    o = _cube((0.08, 0.7, 0.45), (0, 0, 1.4), red); o.parent = piv; o.location = (0, 0.3, 1.45); o['world'] = 1
    piv.rotation_euler = (math.radians(-90), 0, 0)   # flag down (lying along the side)
    bpy.ops.object.light_add(type='POINT', location=(0, -1.8, 3.6)); L = bpy.context.object; L.data.color = (0.35, 0.65, 1.0); L.data.energy = 0; L.data.shadow_soft_size = 1.5; L.parent = root; L.location = (0, -2.0, 3.6); parts['light'] = L
    parts['mat'] = blue; return root, parts

def ghost_steps(p0, p1, step=1.6, name='gstep'):
    """footprints that will appear one by one (returned list, hidden at scale 0)"""
    m = bpy.data.materials.get('print') or mat('print', '#aeb9cb', 0.9); p0, p1 = Vector((*p0, 0)), Vector((*p1, 0)); d = p1-p0; n = int(d.length/step); side = Vector((-d.y, d.x, 0)).normalized()*0.5
    out = []
    for i in range(n):
        p = p0+d*(i/max(1, n))+side*(1 if i % 2 else -1)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.05, location=(p.x, p.y, 0.06), vertices=12); o = bpy.context.object
        o.rotation_euler = (0, 0, math.atan2(d.y, d.x)-math.pi/2); o.data.materials.append(m); o['world'] = 1; o.scale = (0.001,)*3; out.append(o)
    return out

def back_prints(p0, p1, step=1.5, s=1.0):
    """Dec 11 (snow03 'The Second Snowman'): boot prints whose toes point to p1 (away from the base) but with a little
    pile of pushed snow BEHIND every heel = the walker came in backwards from p1 to p0"""
    m = bpy.data.materials.get('bprint') or mat('bprint', '#3a4250', 0.95); sn = bpy.data.materials.get('snowball') or mat('snowball', '#e8eef5', 0.6)
    a, b = Vector((*p0, 0)), Vector((*p1, 0)); d = b-a; n = int(d.length/step); dn = d.normalized(); side = Vector((-dn.y, dn.x, 0))
    ang = math.atan2(dn.y, dn.x)-math.pi/2
    for i in range(n):
        c = a+dn*(i*step)+side*(0.42*s if i % 2 else -0.42*s)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.3*s, depth=0.04, location=(c.x, c.y, 0.06), vertices=14); o = bpy.context.object   # heel
        o.scale = (1.0, 0.9, 1); o.rotation_euler = (0, 0, ang); o.data.materials.append(m); o['world'] = 1
        q = c+dn*0.62*s
        bpy.ops.mesh.primitive_cylinder_add(radius=0.36*s, depth=0.04, location=(q.x, q.y, 0.06), vertices=14); o = bpy.context.object   # toe (points to p1)
        o.scale = (1.0, 1.35, 1); o.rotation_euler = (0, 0, ang); o.data.materials.append(m); o['world'] = 1
        h = c-dn*0.52*s
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.24*s, location=(h.x, h.y, 0.05), segments=10, ring_count=6); o = bpy.context.object   # pushed-up snow behind the heel
        o.scale = (1.35, 0.6, 0.55); o.rotation_euler = (0, 0, ang); o.data.materials.append(sn); o['world'] = 1

def boot(loc, rz=0, s=1.0):
    br = mat('bootbr', '#5a3418', 0.7); so = mat('bootsole', '#1a1a1a', 0.8)
    a = _cube((0.9*s, 1.0*s, 1.5*s), (loc[0], loc[1], loc[2]+0.85*s), br); b = _cube((0.95*s, 1.9*s, 0.45*s), (loc[0], loc[1]-0.45*s, loc[2]+0.22*s), br); c = _cube((1.0*s, 2.0*s, 0.12*s), (loc[0], loc[1]-0.45*s, loc[2]+0.06*s), so)
    for o in (a, b, c): o['world'] = 1; o.rotation_euler = (0, 0, math.radians(rz))

def porch_light(loc, name='porchlight'):
    """Rose's porch light: wooden post + glowing lantern + warm light (can switch off)"""
    wood = mat('postwood', '#4a3424', 0.7); o = _cube((0.35, 0.35, 6.4), (loc[0], loc[1], 3.2), wood); o['world'] = 1; o['snowy'] = 1
    bulb = mat(name+'_bulb', '#ffd890', 0.3, 0, '#ffb050', 6.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(loc[0], loc[1], 6.9), segments=16, ring_count=8); b = bpy.context.object; b.data.materials.append(bulb); b['world'] = 1
    cap = _cube((1.0, 1.0, 0.18), (loc[0], loc[1], 7.45), mat('lampcap', '#1a1a1a', 0.5)); cap['world'] = 1
    L = warm_light((loc[0], loc[1]-0.8, 6.6), 900, (1, 0.62, 0.3), 0.6, True, name+'_L')
    return bulb, L
