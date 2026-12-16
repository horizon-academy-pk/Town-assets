# bt_school.py - school cafeteria for In This Town POV Shorts (Dec 16 2026, 'Change of Seat' / Lunch Table).
# Set "pov_lunch". Looks "pov_cold" (rainy blue windows, flat fluorescent light) | "pov_warm" (golden sun beams, dust).
# Layout (units, 1 m ~ 3.4):
#   back wall with 3 tall windows at y -12 (x -18..-8, -5..5, 8..18; z 3..14), side walls x +-26, front wall y 30, ceiling 17
#   lockers along the left wall (x -25), bulletin board + posters right wall, serving counter along the front wall (y 27)
#   TABLES (long axis X, top z 2.75, 9 x 3.6) with benches (seat top 2.0) at y = cy -+ 2.4:
#     T1 'sam'   (-7, 0)   T2 'cool' (7, 0)   T3 (-9, -8.6) and T4 (9, -8.6) background near the windows
#   far-side diners sit at y = cy-2.45 facing +Y ("sit":true, "z":0.3), near side y = cy+2.45 facing -Y (backs to camera)
# Cameras: |x| < 24, -10 < y < 28, z < 15.
import bpy, math, random
from mathutils import Vector
import bt_world as W
import bt_home as H
from bt_lib import mat, hexc, _cube

TABLES = {'T1': (-7, 0), 'T2': (7, 0), 'T3': (-9, -8.6), 'T4': (9, -8.6)}
TOP = 2.75; SEATZ = 2.0; SIT_Z = 0.3   # real table model stretched to top 2.75 (its bench 1.64 gets a seat board on top at 2.0: Roblox proportions)
SF = '4k/models/sf'; PH = '4k/models/ph'
STATE = {}

def seat(table, side, dx):
    """position of a diner: side -1 = far side (faces the camera, +Y), +1 = near side (back to the camera)"""
    cx, cy = TABLES[table]; return [round(cx+dx, 2), round(cy+side*2.45, 2)]

def _first(paths):
    import os
    for p in paths:
        if os.path.exists(f'{W.AS}/{p}'): return p
    return None

def _model(cands, loc, rz, size=None, h=None, l=None, name='m'):
    for p in cands:
        o = H._mn(p, loc, rz, size, name=name) if size else H._m(p, loc, rz, h=h, l=l, name=name)
        if o: return o
    return None

def table(name, cx, cy, wood, metal):
    """long cafeteria table + two benches. Real 'School Cafeteria Table' model when the pack has it (stretched to Roblox
    proportions), coded otherwise."""
    o = _model([f'{SF}/school_cafeteria_table_e0a0be.glb'], (cx, cy, 0), 0, size=(9.2, 6.24, TOP), name=f'tab_{name}')
    if o and STATE.get('model_tables', True):
        for side, yy in ((-1, cy-2.3), (1, cy+2.4)):   # seat boards on the model's benches: seat top 2.0 like every POV set
            _cube((9.0, 1.55, 0.36), (cx, yy, SEATZ-0.18), wood)['world'] = 1
        return
    top = mat('lunch_top', '#e9e4d8', 0.35)
    _cube((9.2, 3.6, 0.22), (cx, cy, TOP-0.11), top)['world'] = 1
    _cube((9.2, 3.7, 0.08), (cx, cy, TOP-0.26), metal)['world'] = 1
    for sx in (-3.9, 3.9):
        _cube((0.22, 3.0, TOP-0.3), (cx+sx, cy, (TOP-0.3)/2), metal)['world'] = 1
    for side in (-1, 1):
        _cube((9.0, 1.3, 0.2), (cx, cy+side*2.45, SEATZ-0.1), wood)['world'] = 1
        for sx in (-3.8, 3.8):
            _cube((0.18, 0.9, SEATZ-0.2), (cx+sx, cy+side*2.45, (SEATZ-0.2)/2), metal)['world'] = 1

def tray(x, y, rz=0, food=True, name='tray', color='#e8823a', z=TOP):
    """lunch tray with food (downloaded tray model when the pack has one, coded fallback)"""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(rz))
    m = _model(STATE.get('tray_models', []), (0, 0, 0), 0, l=1.9, name=name+'_m')
    parts = []
    if m: m.parent = root; parts.append(m)
    else:
        b = _cube((1.9, 1.3, 0.08), (0, 0, 0.04), mat('tray_'+color, color, 0.4)); b.parent = root; parts.append(b)
        for dx, dy, sx, sy in ((-0.45, 0.0, 0.85, 1.1), (0.45, 0.28, 0.85, 0.55), (0.45, -0.28, 0.85, 0.5)):
            c = _cube((sx, sy, 0.03), (dx, dy, 0.09), mat('tray_in_'+color, color, 0.5)); c.parent = root; parts.append(c)
    if food:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(0.5, 0.3, 0.3)); ap = bpy.context.object; ap.data.materials.append(mat('apple', '#c8202a', 0.25)); ap.parent = root
        s = _cube((0.7, 0.5, 0.22), (-0.45, 0.05, 0.22), mat('bread', '#e8b870', 0.8)); s.parent = root
        s2 = _cube((0.72, 0.52, 0.06), (-0.45, 0.05, 0.2), mat('lettuce', '#5ab040', 0.7)); s2.parent = root
        bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.14, location=(0.45, -0.3, 0.17)); pu = bpy.context.object; pu.data.materials.append(mat('pudding', '#7a4a2a', 0.3)); pu.parent = root
        mk = _cube((0.32, 0.32, 0.5), (-0.95, -0.55, 0.25), mat('milk', '#f4f4f0', 0.5)); mk.parent = root
        mb = _cube((0.33, 0.12, 0.2), (-0.95, -0.72, 0.3), mat('milkblue', '#2a62c8', 0.5)); mb.parent = root
    for c in root.children_recursive: c['world'] = 1
    return root

def juicebox(x, y, z=TOP, rz=0, name='juice'):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(rz))
    m = _model(STATE.get('juice_models', []), (0, 0, 0), 0, h=0.7, name=name+'_m')
    if m: m.parent = root
    else:
        b = _cube((0.36, 0.24, 0.6), (0, 0, 0.3), mat('juicebox', '#ff8a1a', 0.45)); b.parent = root
        lab = _cube((0.37, 0.25, 0.22), (0, 0, 0.32), mat('juicelab', '#ffd23a', 0.45)); lab.parent = root
        bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.35, location=(0.08, 0, 0.75)); st = bpy.context.object; st.data.materials.append(mat('straw', '#f0f0f0', 0.3)); st.parent = root
    for c in root.children_recursive: c['world'] = 1
    return root

def poster(x, y, z, w, h, rz, col, text=None):
    o = _cube((w, 0.06, h), (x, y, z), mat('poster'+col, col, 0.7)); o.rotation_euler = (0, 0, math.radians(rz)); o['world'] = 1
    return o

def _scan_models():
    """downloaded props from the Dec 16 queries (lunch tray, juice box, ...), whatever names the pack gave them"""
    import os, glob
    d = f'{W.AS}/{SF}'; STATE['tray_models'] = []; STATE['juice_models'] = []
    for f in sorted(glob.glob(d+'/*.glb')):
        b = os.path.basename(f).lower(); rel = f'{SF}/{os.path.basename(f)}'
        if 'tray' in b and 'ashtray' not in b: STATE['tray_models'].append(rel)
        if 'juice_box' in b or 'juicebox' in b: STATE['juice_models'].append(rel)

def pov_lunch(look='pov_cold', opts=None):
    opts = opts or {}; warm = look == 'pov_warm'; STATE.clear(); H.STATE.clear(); H.STATE['look'] = look; H.PROPS.clear()
    STATE['model_tables'] = opts.get('modelTables', True); _scan_models()
    wall = W.pbr('lunch_wall', 'painted_plaster_wall', 0.12, '#f0dcb8' if warm else '#c4ccd6')
    lower = W.pbr('lunch_wall2', 'painted_plaster_wall', 0.12, '#3f8f9a' if warm else '#4d6a78')
    floor = W.pbr('lunch_floor', 'floor_tiles_06', 0.14, '#b9b2a6' if warm else '#9aa2ac')
    W.plane((54, 44), (0, 9, 0), floor, 'floor')
    # back wall with three window openings (x -18..-8, -5..5, 8..18; z 3..14)
    for sz, loc in (((8, 0.6, 17), (-22, -12.3, 8.5)), ((3, 0.6, 17), (-6.5, -12.3, 8.5)), ((3, 0.6, 17), (6.5, -12.3, 8.5)), ((8, 0.6, 17), (22, -12.3, 8.5)),
                    ((36, 0.6, 3), (0, -12.3, 1.5)), ((36, 0.6, 3), (0, -12.3, 15.5))):
        _cube(sz, loc, wall)['world'] = 1
    for sz, loc in (((0.6, 44, 17), (-26, 9, 8.5)), ((0.6, 44, 17), (26, 9, 8.5)), ((54, 0.6, 17), (0, 30.5, 8.5)), ((54, 44, 0.5), (0, 9, 17.2))):
        _cube(sz, loc, wall)['world'] = 1
    for sz, loc in (((0.3, 42, 3.4), (-25.6, 9, 1.7)), ((0.3, 42, 3.4), (25.6, 9, 1.7)), ((52, 0.3, 3.4), (0, 30.1, 1.7))):   # wainscot band
        _cube(sz, loc, lower)['world'] = 1
    trim = mat('lunch_trim', '#f4f0e8', 0.45); frame = mat('lunch_frame', '#e8e6e0', 0.35)
    for cx in (-13, 0, 13):
        for sz, loc in (((10.6, 0.8, 0.5), (cx, -12.1, 14.2)), ((10.6, 0.9, 0.5), (cx, -11.9, 2.85)), ((0.45, 0.8, 11), (cx-5.1, -12.1, 8.5)), ((0.45, 0.8, 11), (cx+5.1, -12.1, 8.5)),
                        ((0.22, 0.6, 11), (cx, -12.15, 8.5)), ((10.2, 0.6, 0.22), (cx, -12.15, 8.6))):
            _cube(sz, loc, frame)['world'] = 1
        bpy.ops.mesh.primitive_plane_add(size=1, location=(cx, -12.25, 8.5)); g = bpy.context.object; g.scale = (10, 11, 1); g.rotation_euler = (math.radians(90), 0, 0)
        gm = bpy.data.materials.new('lunch_glass'); gm.use_nodes = True; b = gm.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (0.8, 0.88, 0.95, 1); b.inputs['Roughness'].default_value = 0.05; b.inputs['Alpha'].default_value = 0.1
        try: gm.surface_render_method = 'BLENDED'
        except Exception: pass
        g.data.materials.append(gm); g['world'] = 1
    # outside: sky, trees, school yard, rain
    if warm: H._sky('#3f8fff', '#ffa040', 0.85)
    else: H._sky('#76849a', '#a8b2c0', 1.0)
    for k, (x, y) in enumerate(((-34, -42), (-16, -50), (4, -46), (20, -52), (38, -40))):
        W.place(f'{W.AS}/glb/lite/pine_sapling_medium.glb', (x, y, -2), k*50, height=24+k*3, name=f'tree{k}', snow=False)
    W.plane((220, 70), (0, -45, -0.5), mat('lunch_yard', '#6aa244' if warm else '#4c6a4c', 0.9), 'yard')
    if not warm:
        H.rain(520)
        for o, _, _ in H.STATE.get('rain', []): o.location.x *= 1.35
    wood = mat('lunch_bench', '#b07a48', 0.5); metal = mat('lunch_metal', '#8a9098', 0.35)
    for nm, (cx, cy) in TABLES.items(): table(nm, cx, cy, wood, metal)
    # lockers on the left wall, posters, clock
    for k, y in enumerate((3, 15)):
        if not _model([f'{SF}/worn_school_lockers_977c17.glb'], (-24.2, y, 0), 90, h=11.0, name=f'lockers{k}'):
            for j in range(4):
                _cube((1.6, 1.9, 9), (-24.9, y-3+j*2, 4.5), mat('locker', '#3a6ac8' if j % 2 else '#3462b8', 0.4))['world'] = 1
    for k, (y, z, c) in enumerate(((-3, 9.5, '#ff6a3a'), (24, 10, '#3ab0ff'))):
        poster(-25.6, y, z, 3.2, 4.2, 90, c)
    board = mat('lunch_board', '#b88a5a', 0.8); _cube((0.2, 12, 6), (25.7, 6, 9), board)['world'] = 1
    for k, (y, z, c) in enumerate(((2, 10.5, '#ffe04a'), (5, 8.2, '#ff7ab0'), (8.5, 10.2, '#7ad070'), (10.5, 7.8, '#ffffff'), (3.8, 7.4, '#6ab8ff'))):
        poster(25.55, y, z, 2.0, 2.4, 90, c)
    H._m(f'{SF}/old_wall_clock_8e920e.glb', (0, -11.9, 15.4), 0, h=1.6, name='clock') or None
    # serving counter along the front wall + tray stack + register
    _cube((30, 3, 3.2), (0, 27.2, 1.6), mat('counter', '#b8c0c8', 0.3))['world'] = 1
    _cube((30.4, 3.3, 0.2), (0, 27.2, 3.3), mat('countertop', '#e8ecee', 0.2))['world'] = 1
    for k in range(6): tray(-10+0.05*k, 27.0, 0, food=False, name=f'stack{k}', z=3.4+0.1*k)
    H._m(f'{PH}/CashRegister_01', (9, 27.0, 3.4), 180, h=1.6, name='register')
    _cube((30, 0.4, 7), (0, 29.8, 9.5), mat('menuboard', '#2a3a34', 0.8))['world'] = 1
    for k, x in enumerate((-15, 15)):
        H._m(f'{PH}/potted_plant_02', (x+(-6 if x < 0 else 6), 24.5, 0), 0, h=5.5, name=f'plant{k}')
    H._m(f'{PH}/WetFloorSign_01', (20, 18, 0), 30, h=2.6, name='wetsign')
    # fluorescent ceiling panels
    em = H._emit('lunch_panel', '#fff6e8' if warm else '#e8f0ff', 4.0 if warm else 6.0)
    for x in (-14, 0, 14):
        for y in (-4, 8, 20):
            bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, 16.9)); p = bpy.context.object; p.scale = (6, 1.6, 1); p.rotation_euler = (math.radians(180), 0, 0); p.data.materials.append(em); p['world'] = 1
    # trays / juice on the tables (story keys)
    for tr in opts.get('trays', []):
        tray(tr[0], tr[1], tr[2] if len(tr) > 2 else 0, name=f'tr{tr[0]}_{tr[1]}', color=tr[3] if len(tr) > 3 else '#e8823a')
    for jb in opts.get('juices', []):
        juicebox(jb[0], jb[1], rz=jb[2] if len(jb) > 2 else 0, name=f'jb{jb[0]}_{jb[1]}')
    lights_lunch(look)
    if warm:   # golden dust only in the window beams (far from the lenses), tiny and soft
        H.dust(70)
        for o, p0, _ in H.STATE.get('dust', []): o.scale = (0.6, 0.6, 0.6)
        for m in bpy.data.materials:
            if m.name.startswith('pov_dust'): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.5

def lights_lunch(look):
    warm = look == 'pov_warm'
    if warm:   # low golden sun through the windows, long beams into the room
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(62), 0, math.radians(12))); s = bpy.context.object
        s.data.energy = 8.5; s.data.color = (1.0, 0.74, 0.44); s.data.angle = 0.05
        bpy.ops.object.light_add(type='AREA', location=(0, -14, 9)); a = bpy.context.object; a.data.energy = 14000; a.data.size = 40; a.data.color = (1.0, 0.8, 0.56)
        a.rotation_euler = (math.radians(-90), 0, 0)
        for x in (-16, 0, 16):
            bpy.ops.object.light_add(type='AREA', location=(x, 22, 11)); f = bpy.context.object; f.data.energy = 2600; f.data.size = 12; f.data.color = (1.0, 0.84, 0.66)
            f.rotation_euler = (math.radians(58), 0, math.radians(180))
    else:      # grey rainy daylight + cool fluorescent ceiling: readable faces, blue mood
        bpy.ops.object.light_add(type='AREA', location=(0, -14, 9)); a = bpy.context.object; a.data.energy = 12000; a.data.size = 40; a.data.color = (0.64, 0.75, 1.0)
        a.rotation_euler = (math.radians(-90), 0, 0)
        for x in (-14, 0, 14):
            for y in (-2, 14):
                bpy.ops.object.light_add(type='AREA', location=(x, y, 16.5)); p = bpy.context.object; p.data.energy = 2400; p.data.size = 6; p.data.color = (0.82, 0.88, 1.0)
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT': o['world'] = 1

def frame(t, opts=None):
    """per frame: rain, dust (bt_home) + the juice squirt: opts 'squirt' = [t0, [x,y,z] from, [x,y,z] to]"""
    H.frame(t, {}); frame_fx(t, opts)

def frame_fx(t, opts=None):
    sq = (opts or {}).get('squirt')
    if not sq: return
    if 'drops' not in STATE:
        m = H._emit('juice_drop', '#ffa020', 1.2); ds = []
        for i in range(28):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07+0.04*(i % 3), segments=10, ring_count=6, location=(0, 0, -50)); o = bpy.context.object; o.data.materials.append(m); ds.append(o)
        STATE['drops'] = ds
    t0, a, b = sq[0], Vector(sq[1]), Vector(sq[2]); rnd = random.Random(11)
    for i, o in enumerate(STATE['drops']):
        ti = t0+i*0.012; u = (t-ti)/0.22
        if u < 0 or u > 2.0: o.location = (0, 0, -50); continue
        jit = Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.1, 0.1), rnd.uniform(-0.2, 0.25)))
        if u <= 1: p = a.lerp(b+jit, u); p.z += math.sin(u*math.pi)*0.6
        else: p = b+jit+Vector((0, -0.15*(u-1), -1.6*(u-1)**2))   # splash runs down the face
        o.location = p
