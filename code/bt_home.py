# bt_home.py - cozy home interiors for In This Town POV Shorts (Dec 11 2026, reference: @rostoryofficial dinner Short).
# Set "pov_living": warm living room, a big window BEHIND the sofa (rain or golden sun outside), real Poly Haven furniture.
# Looks: "pov_cold" (grey-blue rainy day, phones light the faces) | "pov_warm" (low golden sun through the window, dust motes).
# Layout (units, 1 m ~ 3.4): back wall with the window at y -10 (opening x -9..9, z 3.2..13.5), side walls x +-17, front wall y 18,
# ceiling z 17. Sofa back to the window, seat front edge y ~ -4.6, seat top z SEAT; family sits at x -4.8/-1.6/1.6/4.8, y -5.6,
# "sit":true, "z":SIT_Z, facing +Y (the camera). Coffee table at (0, 0). Router on the side table (9.6, -6.4, 2.7).
# Cameras: y -3..16 inside, |x| < 15, z < 15.
import bpy, math, random
from mathutils import Vector
import bt_world as W
from bt_lib import mat, hexc, _cube

SEAT = 2.0; SIT_Z = 0.3
STATE = {}

def _emit(name, col, e):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*hexc(col), 1); b.inputs['Emission Color'].default_value = (*hexc(col), 1)
    b.inputs['Emission Strength'].default_value = e; return m

def _sky(col_top, col_bot, e):
    """gradient backdrop outside the window (emission), plus far tree line"""
    m = bpy.data.materials.new('pov_sky'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    N.remove(N['Principled BSDF']); em = N.new('ShaderNodeEmission'); tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*hexc(col_bot), 1); cr.color_ramp.elements[1].color = (*hexc(col_top), 1)
    L.new(tc.outputs['Generated'], sep.inputs[0]); L.new(sep.outputs['Z'], cr.inputs[0]); L.new(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = e
    L.new(em.outputs[0], N['Material Output'].inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -60, 20)); o = bpy.context.object; o.scale = (160, 60, 1); o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(m); o['world'] = 1

def pov_living(look='pov_cold', opts=None):
    opts = opts or {}; warm = look == 'pov_warm'; STATE.clear(); STATE['look'] = look
    wall = W.pbr('pov_wall', 'painted_plaster_wall', 0.12, '#cfa98a' if warm else '#8f9db0')
    accent = W.pbr('pov_wall2', 'painted_plaster_wall', 0.12, '#6f9a8a' if warm else '#55707a')
    floor = W.pbr('pov_floor', 'wood_floor', 0.08)
    W.plane((40, 34), (0, 4, 0), floor, 'floor')
    # back wall around the window opening (x -9..9, z 3.2..13.5)
    for sz, loc in (((8, 0.6, 17), (-13, -10.3, 8.5)), ((8, 0.6, 17), (13, -10.3, 8.5)), ((18, 0.6, 3.2), (0, -10.3, 1.6)), ((18, 0.6, 3.5), (0, -10.3, 15.25))):
        o = _cube(sz, loc, accent); o['world'] = 1
    for sz, loc in (((0.6, 30, 17), (-17, 4.7, 8.5)), ((0.6, 30, 17), (17, 4.7, 8.5)), ((34, 0.6, 17), (0, 19.5, 8.5)), ((34, 30, 0.5), (0, 4.7, 17.2))):
        o = _cube(sz, loc, wall); o['world'] = 1
    trim = mat('pov_trim', '#f2ece2', 0.5)
    for sz, loc in (((19.2, 0.9, 0.5), (0, -10.1, 13.6)), ((19.2, 0.9, 0.6), (0, -9.9, 3.05)), ((0.5, 0.9, 10.8), (-9.35, -10.1, 8.35)), ((0.5, 0.9, 10.8), (9.35, -10.1, 8.35)),
                    ((0.25, 0.7, 10.3), (0, -10.2, 8.35)), ((18.4, 0.7, 0.25), (0, -10.2, 8.4))):
        o = _cube(sz, loc, trim); o['world'] = 1
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -10.25, 8.35)); g = bpy.context.object; g.scale = (18.4, 10.3, 1); g.rotation_euler = (math.radians(90), 0, 0)
    gm = bpy.data.materials.new('pov_glass'); gm.use_nodes = True; b = gm.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.8, 0.88, 0.95, 1); b.inputs['Roughness'].default_value = 0.05; b.inputs['Alpha'].default_value = 0.12
    try: gm.surface_render_method = 'BLENDED'
    except Exception: pass
    g.data.materials.append(gm); g['world'] = 1
    # curtains (open, both sides)
    cur = mat('pov_curtain', '#e8c27a' if warm else '#7a8aa6', 0.9)
    for x in (-11.2, 11.2):
        for k in range(5):
            o = _cube((0.7, 0.5, 13.5), (x+(k-2)*0.62, -9.4+0.18*(k % 2), 7.6), cur); o['world'] = 1
    # outside: sky + trees + (cold) rain
    if warm: _sky('#5aa8ff', '#ffb85a', 1.5)
    else: _sky('#7d8a9c', '#aab4c0', 1.1)
    for k, (x, y) in enumerate(((-30, -34), (-12, -40), (8, -36), (26, -42), (40, -33))):
        W.place(f'{W.AS}/glb/lite/pine_sapling_medium.glb', (x, y, -2), k*50, height=26+k*3, name=f'tree{k}', snow=False)
    W.plane((200, 60), (0, -40, -2.5), mat('pov_lawn', '#5f9a3a' if warm else '#4a6a48', 0.9), 'lawn')
    if not warm: rain()
    # furniture (real Poly Haven models)
    so = W.place(f'{W.PH}/sofa_02', (0, -7.2, 0), 180, s=1.0, name='sofa', snow=False)
    if so: so.scale = (8.2, 5.5, 5.0)   # Roblox-proportioned: 14.8 long (4 seats at x +-1.45/+-4.35), seat top z ~2.0, front edge y ~-5
    rug = mat('pov_rug', '#c0504a' if warm else '#6a5a7a', 0.95); o = _cube((16, 10, 0.12), (0, -0.5, 0.06), rug); o['world'] = 1
    wood = mat('pov_wood', '#7a5434', 0.55)
    for sz, loc in (((7, 3.6, 0.35), (0, 0, 1.6)), ((0.35, 0.35, 1.45), (-3.2, -1.5, 0.72)), ((0.35, 0.35, 1.45), (3.2, -1.5, 0.72)), ((0.35, 0.35, 1.45), (-3.2, 1.5, 0.72)), ((0.35, 0.35, 1.45), (3.2, 1.5, 0.72))):
        o = _cube(sz, loc, wood); o['world'] = 1
    for sz, loc in (((3, 3, 2.6), (9.6, -6.4, 1.3)), ((3, 3, 2.6), (-9.6, -6.4, 1.3))):
        o = _cube(sz, loc, wood); o['world'] = 1
    W.place(f'{W.PH}/Television_01', (0, 18.6, 3.2), 180, height=5, name='tv', snow=False)
    W.place(f'{W.PH}/Shelf_01', (-14.8, 8, 0), 90, height=12, name='shelf', snow=False)
    W.place(f'{W.PH}/wooden_bookshelf_worn', (14.8, 9, 0), -90, height=14, name='books', snow=False)
    # frames on the side walls
    for x, rz in ((-16.6, 90), (16.6, -90)):
        for k, (y, z, c) in enumerate(((-2, 9, '#e0a050'), (3, 10.5, '#5aa0d0'))):
            o = _cube((0.15, 3.0, 2.4), (x, y, z), mat(f'pov_frame{k}', c, 0.6)); o['world'] = 1
    router((9.6, -6.4, 2.6))
    lights(look)
    if warm: dust()

def router(loc, face=1):
    """WiFi router: white box, two antennas, 3 LEDs (green -> red at STATE['routerRed']; off from STATE['routerOff'])"""
    wh = mat('pov_router', '#eeeeea', 0.4)
    o = _cube((1.6, 1.0, 0.32), (loc[0], loc[1], loc[2]+0.16), wh); o['world'] = 1
    for dx in (-0.6, 0.6):
        o = _cube((0.09, 0.09, 1.2), (loc[0]+dx, loc[1]-0.35, loc[2]+0.9), wh); o['world'] = 1
    leds = []
    for k in range(3):
        m = _emit(f'pov_led{k}', '#2aff5a', 6.0); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(loc[0]-0.4+k*0.4, loc[1]+0.52*face, loc[2]+0.18))
        bpy.context.object.data.materials.append(m); leds.append(m)
    STATE['leds'] = leds

def rain(n=420):
    """rain streaks outside the window, looping fall (set per frame in frame())"""
    m = _emit('pov_rain', '#cfdcec', 1.4); rnd = random.Random(7); drops = []
    for i in range(n):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(rnd.uniform(-14, 14), rnd.uniform(-30, -11), rnd.uniform(-2, 22)))
        o = bpy.context.object; o.scale = (0.03, 0.03, 0.9); o.rotation_euler = (0, math.radians(8), 0); o.data.materials.append(m); o['world'] = 1
        drops.append((o, o.location.z, rnd.uniform(0, 1)))
    STATE['rain'] = drops

def dust(n=90):
    """golden dust motes in the sun beams (slow drift, per frame)"""
    m = _emit('pov_dust', '#ffe3a0', 6.0); rnd = random.Random(3); ds = []
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.03, subdivisions=1, location=(rnd.uniform(-12, 12), rnd.uniform(-9, -2), rnd.uniform(2.5, 13)))
        o = bpy.context.object; o.data.materials.append(m); ds.append((o, Vector(o.location), rnd.uniform(0, 6.28)))
    STATE['dust'] = ds

def lights(look):
    warm = look == 'pov_warm'
    if warm:
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(66), 0, math.radians(16))); s = bpy.context.object   # light travels from the window (-Y) into the room (+Y)
        s.data.energy = 9.0; s.data.color = (1.0, 0.74, 0.45); s.data.angle = 0.05
        bpy.ops.object.light_add(type='AREA', location=(0, -12, 9)); a = bpy.context.object; a.data.energy = 9000; a.data.size = 18; a.data.color = (1.0, 0.82, 0.6)
        a.rotation_euler = (math.radians(-90), 0, 0)
        bpy.ops.object.light_add(type='POINT', location=(-13, 12, 10)); p = bpy.context.object; p.data.energy = 2500; p.data.color = (1.0, 0.7, 0.45); p.data.shadow_soft_size = 3
        bpy.ops.object.light_add(type='AREA', location=(0, 10, 7)); f = bpy.context.object; f.data.energy = 2600; f.data.size = 14; f.data.color = (1.0, 0.78, 0.55)
        f.rotation_euler = (math.radians(70), 0, math.radians(180))   # warm bounce from the room onto the faces
    else:
        bpy.ops.object.light_add(type='AREA', location=(0, -12, 9)); a = bpy.context.object; a.data.energy = 6500; a.data.size = 18; a.data.color = (0.62, 0.74, 1.0)
        a.rotation_euler = (math.radians(-90), 0, 0)
        bpy.ops.object.light_add(type='POINT', location=(0, 8, 14)); p = bpy.context.object; p.data.energy = 1400; p.data.color = (0.7, 0.78, 1.0); p.data.shadow_soft_size = 6
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT': o['world'] = 1

def frame(t, opts=None):
    """per frame: rain fall, dust drift, router LEDs"""
    for o, z0, ph in STATE.get('rain', []):
        o.location.z = 22-((22-z0)+t*28+ph*24) % 24
    for o, p0, ph in STATE.get('dust', []):
        o.location = p0+Vector((math.sin(t*0.4+ph)*0.6, math.cos(t*0.3+ph)*0.4, math.sin(t*0.25+ph*1.3)*0.5))
    off = (opts or {}).get('routerOff')
    if off is not None and t >= off:
        for m in STATE.get('leds', []):
            b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value = 0.0; b.inputs['Base Color'].default_value = (0.2, 0.2, 0.2, 1)
        return
    red = (opts or {}).get('routerRed')
    for k, m in enumerate(STATE.get('leds', [])):
        b = m.node_tree.nodes['Principled BSDF']
        if red is not None and t >= red + k*0.08:
            c = (1.0, 0.03, 0.02, 1); e = 3.0 if (k == 0 or int(t*4) % 2 == 0) else 0.6
        else: c = (0.1, 1.0, 0.25, 1); e = 2.5
        b.inputs['Base Color'].default_value = c; b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = e


# ======================= pov_home (Dec 12, POV v2 'No Signal Today' remake) =======================
# Open-plan family home, ONE room so geography reads in every wide (user: 'logically weak' -> the staging tells the story:
# everyone in a different corner at the start, everyone around one table at the end).
# Back wall + window y -10 (window x -9..9). Side walls x +-25, front wall y 24, ceiling 17.
#   SOFA (3 seats) centre (-1, -5.6) facing +Y, seat top ~2.0, seats x -4.6 / -1 / 2.6, y -4.4; gap behind it (y -9..-7.9) for sneaking
#   ROUTER side table (-9.6, -7.0), router top (-9.6, -7.0, 2.65); wall socket (-10.6, -9.7, 0.9); cable behind the sofa
#   LEO's window spot (6.4, -8.2) facing -Y (looks out) or +Y
#   KITCHEN counter x 11..23, y -9.8..-7.0, top z 3.1; FRIDGE (22.2, -2.5) door facing -X; MOM stands (15, -5.4)
#   DESK (-18.5, -1.0) along the left side, top z 2.6; DAD sits behind it at (-18.5, -3.6) facing +Y; laptop on the desk
#   DINING TABLE (0, 7) top z 2.6, chairs: N (0, 4.0) faces +Y, S (0, 10.0) faces -Y, W (-4.6, 7) faces +X, E (4.6, 7) faces -X
# Cameras: y -8.5..22, |x| < 23, z < 15 (outside the window: y -16..-12 looks in through the rain).
HOME = {'sofa': (-1, -5.6), 'router': (-9.6, -7.0, 2.65), 'socket': (-10.6, -9.7, 0.9), 'window': (6.4, -8.2), 'mom': (15, -5.4),
        'fridge': (22.2, -2.5), 'desk': (-18.5, -1.0), 'dad': (-18.5, -3.6), 'table': (0, 7)}
SF = '4k/models/sf'
PROPS = {}   # name -> object (cards deck, glasses, laptop ...), for shots to move/hide

def _m(path, loc, rz, h=None, l=None, name='p'):
    import os
    for p in (path if isinstance(path, (list, tuple)) else [path]):
        o = W.place(p if p.startswith('/') else f'{W.AS}/{p}', loc, rz, height=h, length=l, name=name, snow=False)
        if o: PROPS[name] = o; return o
    return None

def pov_home(look='pov_cold', opts=None):
    opts = opts or {}; warm = look == 'pov_warm'; STATE.clear(); STATE['look'] = look; PROPS.clear()
    wall = W.pbr('pov_wall', 'painted_plaster_wall', 0.12, '#e8c9a0' if warm else '#9aa6b6')
    accent = W.pbr('pov_wall2', 'painted_plaster_wall', 0.12, '#5f9c8c' if warm else '#56707c')
    floor = W.pbr('pov_floor', 'wood_floor', 0.08)
    W.plane((52, 36), (0, 7, 0), floor, 'floor')
    for sz, loc in (((16, 0.6, 17), (-17, -10.3, 8.5)), ((16, 0.6, 17), (17, -10.3, 8.5)), ((18, 0.6, 3.2), (0, -10.3, 1.6)), ((18, 0.6, 3.5), (0, -10.3, 15.25))):
        o = _cube(sz, loc, accent); o['world'] = 1
    for sz, loc in (((0.6, 36, 17), (-25, 7, 8.5)), ((0.6, 36, 17), (25, 7, 8.5)), ((50, 0.6, 17), (0, 24.5, 8.5)), ((50, 36, 0.5), (0, 7, 17.2))):
        o = _cube(sz, loc, wall); o['world'] = 1
    trim = mat('pov_trim', '#f2ece2', 0.5)
    for sz, loc in (((19.2, 0.9, 0.5), (0, -10.1, 13.6)), ((19.2, 0.9, 0.6), (0, -9.9, 3.05)), ((0.5, 0.9, 10.8), (-9.35, -10.1, 8.35)), ((0.5, 0.9, 10.8), (9.35, -10.1, 8.35)),
                    ((0.25, 0.7, 10.3), (0, -10.2, 8.35)), ((18.4, 0.7, 0.25), (0, -10.2, 8.4)), ((49.4, 0.3, 0.5), (0, -9.95, 0.25))):
        o = _cube(sz, loc, trim); o['world'] = 1
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -10.25, 8.35)); g = bpy.context.object; g.scale = (18.4, 10.3, 1); g.rotation_euler = (math.radians(90), 0, 0)
    gm = bpy.data.materials.new('pov_glass'); gm.use_nodes = True; b = gm.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.8, 0.88, 0.95, 1); b.inputs['Roughness'].default_value = 0.05; b.inputs['Alpha'].default_value = 0.1
    try: gm.surface_render_method = 'BLENDED'
    except Exception: pass
    g.data.materials.append(gm); g['world'] = 1
    cur = mat('pov_curtain', '#f0c27a' if warm else '#7a8aa6', 0.9)
    for x in (-11.2, 11.2):
        for k in range(5):
            o = _cube((0.7, 0.5, 13.5), (x+(k-2)*0.62, -9.4+0.18*(k % 2), 7.6), cur); o['world'] = 1
    if warm: _sky('#5aa8ff', '#ffb85a', 1.5)
    else: _sky('#7d8a9c', '#aab4c0', 1.1)
    for k, (x, y) in enumerate(((-30, -34), (-12, -40), (8, -36), (26, -42), (40, -33))):
        W.place(f'{W.AS}/glb/lite/pine_sapling_medium.glb', (x, y, -2), k*50, height=26+k*3, name=f'tree{k}', snow=False)
    W.plane((200, 60), (0, -40, -2.5), mat('pov_lawn', '#5f9a3a' if warm else '#4a6a48', 0.9), 'lawn')
    if not warm: rain()
    wood = mat('pov_wood', '#8a5f3a', 0.5); dark = mat('pov_dark', '#2a2a30', 0.6); white = mat('pov_white', '#f4f2ee', 0.35)
    # living corner
    so = W.place(f'{W.PH}/sofa_02', (HOME['sofa'][0], HOME['sofa'][1], 0), 180, s=1.0, name='sofa', snow=False)
    if so: so.scale = (6.0, 5.5, 5.0)
    rug = mat('pov_rug', '#d0604a' if warm else '#6a5a7a', 0.95); o = _cube((14, 8, 0.1), (-1, -1.5, 0.05), rug); o['world'] = 1
    for sz, loc in (((3, 3, 2.6), (-9.6, -7.0, 1.3)),):
        o = _cube(sz, loc, wood); o['world'] = 1
    router(HOME['router'], face=1)
    cable(pulled=opts.get('cablePulled', False), held=opts.get('cableHeld'))
    _m('4k/models/ph/Television_01', (0, 23.8, 3.2), 180, h=5, name='tv')
    _m([f'{SF}/potted_plant_indoor_1.glb', f'{SF}/potted_plant_indoor_0.glb', '4k/models/ph/potted_plant_01'], (-12.6, -8.0, 0), 0, h=6.5, name='plant1')
    _m('4k/models/ph/wooden_bookshelf_worn', (-24.2, 12, 0), -90, h=13, name='books')
    # kitchen corner
    o = _cube((12, 2.8, 3.1), (17, -8.4, 1.55), white); o['world'] = 1
    o = _cube((12.4, 3.1, 0.25), (17, -8.3, 3.2), mat('pov_counter', '#3a3a40', 0.3)); o['world'] = 1
    for x in (12.5, 15.5, 18.5, 21.5):
        o = _cube((2.7, 0.08, 2.4), (x, -6.98, 1.55), mat('pov_cab', '#e8e2d6', 0.4)); o['world'] = 1
    for x in (12.5, 15.5, 18.5, 21.5):
        o = _cube((2.7, 1.6, 3.0), (x, -9.2, 10.5), mat('pov_cab2', '#5f9c8c' if warm else '#55707a', 0.45)); o['world'] = 1
    _m([f'{SF}/refrigerator_0.glb', f'{SF}/refrigerator_1.glb'], (HOME['fridge'][0], HOME['fridge'][1], 0), -90, h=10.5, name='fridge')
    if 'fridge' not in PROPS:
        o = _cube((3.4, 3.4, 10.5), (HOME['fridge'][0], HOME['fridge'][1], 5.25), mat('pov_fridge', '#dfe3e6', 0.25)); o['world'] = 1
    picture('pov_drawing_fridge', opts.get('drawingImg'), (HOME['fridge'][0]-1.76, HOME['fridge'][1], 6.8), 2.2, 1.65, -90, show=opts.get('drawingOnFridge', False))
    _m([f'{SF}/fruit_bowl_0.glb'], (14, -8.3, 3.32), 0, h=0.9, name='fruit')
    # dad's desk corner
    o = _cube((7, 3.2, 0.3), (HOME['desk'][0], HOME['desk'][1], 2.6), wood); o['world'] = 1
    for dx in (-3.2, 3.2):
        o = _cube((0.3, 3.0, 2.5), (HOME['desk'][0]+dx, HOME['desk'][1], 1.25), wood); o['world'] = 1
    _m([f'{SF}/office_desk_chair_0.glb', f'{SF}/office_desk_chair_1.glb'], (HOME['dad'][0], HOME['dad'][1]-0.6, 0), 0, h=5.2, name='dchair')
    _m([f'{SF}/desk_lamp_0.glb', f'{SF}/desk_lamp_1.glb'], (HOME['desk'][0]-2.6, HOME['desk'][1]+0.4, 2.75), 30, h=2.6, name='dlamp')
    if not opts.get('laptopHeld'):
        _m([f'{SF}/laptop_0.glb', f'{SF}/laptop_1.glb', f'{SF}/laptop_2.glb'], (HOME['desk'][0], HOME['desk'][1]+0.1, 2.75), 180, l=2.4, name='laptop')
    # dining table + chairs
    tx, ty = HOME['table']
    o = _cube((8.5, 5.5, 0.35), (tx, ty, 2.6), wood); o['world'] = 1
    for dx, dy in ((-3.8, -2.3), (3.8, -2.3), (-3.8, 2.3), (3.8, 2.3)):
        o = _cube((0.35, 0.35, 2.45), (tx+dx, ty+dy, 1.22), wood); o['world'] = 1
    for (cx, cy, rz) in ((tx, ty-3.0, 0), (tx, ty+3.0, 180), (tx-4.6, ty, -90), (tx+4.6, ty, 90)):
        chair((cx, cy), rz, wood)
    table_items(opts)
    # walls: family photo, clock, frames
    picture('pov_photo', None, (-24.6, 2, 9), 3.4, 2.6, 90, col='#c89060')
    _m([f'{SF}/wall_clock_0.glb'], (-6, -9.9, 14.2), 0, h=1.6, name='clock')
    for pr in opts.get('props', []):   # shot props this set draws itself
        if pr.get('type') == 'picture':
            picture('pic', pr['img'], (pr['x'], pr['y'], pr['z']), pr.get('w', 2), pr.get('h', 1.5), pr.get('rz', 0))
        if pr.get('type') == 'phone':   # a phone in close-up with real screen content (img)
            k = 1.15; ob = bpy.data.objects.new('phone_ins', None); bpy.context.scene.collection.objects.link(ob)
            ph = _m([f'{SF}/smartphone_0.glb', f'{SF}/smartphone_1.glb', f'{SF}/smartphone_2.glb'], (0, 0, 0), 0, h=None, name='phone_m')
            body = _cube((0.62*k, 0.07*k, 1.15*k), (0, 0, 0), mat('pov_phone', '#15151a', 0.3)); body.parent = ob
            bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.04*k, 0)); sc = bpy.context.object; sc.scale = (0.56*k, 1.07*k, 1); sc.rotation_euler = (math.radians(90), 0, 0)
            m = bpy.data.materials.new('pov_screen'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage')
            t.image = bpy.data.images.load(pr['img'], check_existing=True); nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[0], b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value = 1.4; sc.data.materials.append(m); sc.parent = ob
            if ph: ph.parent = ob; ph.hide_render = True   # (downloaded phone kept for hand props; the insert needs an exact screen)
            ob.location = (pr['x'], pr['y'], pr['z']); ob.rotation_euler = (math.radians(-pr.get('tilt', 50)), 0, math.radians(pr.get('rz', 0)))
    lights_home(look)
    if warm: dust()

def chair(xy, rz, wood):
    """simple wooden dining chair (seat top z 2.0, back on the far side), turned rz (0 = sitter faces +Y)"""
    import mathutils
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    def P(dx, dy, z): return (xy[0]+dx*c-dy*s, xy[1]+dx*s+dy*c, z)
    parts = [((2.2, 2.2, 0.25), (0, 0, 1.9))] + [((0.25, 0.25, 1.8), (dx, dy, 0.9)) for dx in (-0.95, 0.95) for dy in (-0.95, 0.95)] + [((2.2, 0.22, 2.4), (0, -1.0, 3.2))]
    for sz, (dx, dy, z) in parts:
        o = _cube(sz, P(dx, dy, z), wood); o.rotation_euler = (0, 0, math.radians(rz)); o['world'] = 1

def picture(name, img, loc, w, h, rz, col='#ffffff', show=True):
    """flat picture (kid's drawing / photo) on a wall or fridge door"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.scale = (w, h, 1)
    o.rotation_euler = (math.radians(90), 0, math.radians(rz)); m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.8
    if img:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*hexc(col), 1)
    o.data.materials.append(m); o['world'] = 1
    if not show: o.hide_render = True; o.hide_viewport = True
    PROPS[name] = o; return o

def table_items(opts):
    """cards deck / dealt cards / glasses / jug on the dining table, per shot keys"""
    tx, ty = HOME['table']; z = 2.78
    if opts.get('deck'):
        _m([f'{SF}/playing_cards_deck_0.glb', f'{SF}/playing_cards_deck_1.glb', f'{SF}/playing_cards_deck_2.glb'], (tx+0.6, ty-1.2, z), 20, l=0.9, name='deck')
        if 'deck' not in PROPS:
            o = _cube((0.62, 0.9, 0.3), (tx+0.6, ty-1.2, z+0.15), mat('pov_deck', '#c03030', 0.4)); o['world'] = 1
    if opts.get('dealt'):
        red, wh = mat('pov_card_r', '#d83a3a', 0.4), mat('pov_card_w', '#f6f4ee', 0.4)
        for k, (dx, dy, r) in enumerate(((-2.2, -1.6, 10), (2.2, -1.4, -8), (-2.4, 1.5, 170), (2.3, 1.6, 190), (0.1, 0.1, 35), (0.5, 0.25, -20))):
            o = _cube((0.62, 0.9, 0.03), (tx+dx, ty+dy, z+0.02*k), wh if k % 2 else red); o.rotation_euler = (0, 0, math.radians(r)); o['world'] = 1
    if opts.get('glasses'):
        for k, (dx, dy) in enumerate(((-2.6, -1.9), (2.6, -1.9), (-2.6, 1.9), (2.6, 1.9))):
            g = _m([f'{SF}/drinking_glass_juice_0.glb', f'{SF}/drinking_glass_juice_1.glb'], (tx+dx, ty+dy, z), 0, h=0.85, name=f'glass{k}')
            if not g:
                bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.8, location=(tx+dx, ty+dy, z+0.4)); g = bpy.context.object
                g.data.materials.append(mat('pov_juice', '#ffa030', 0.2)); g['world'] = 1
    if opts.get('jug'):
        _m([f'{SF}/juice_pitcher_0.glb', f'{SF}/juice_pitcher_1.glb'], (tx-1.2, ty+0.6, z), 0, h=1.6, name='jug')

def cable(pulled=False, held=None):
    """router -> wall socket power cable behind the sofa; pulled = plug lying on the floor behind the sofa"""
    bk = mat('pov_cable', '#111114', 0.5)
    r = HOME['router']; s = HOME['socket']
    end = (-8.0, -3.9, 0.12) if pulled else s
    pts = [(r[0]+0.6, r[1]-0.7, r[2]-0.1), (r[0]+0.8, r[1]-1.4, 1.2), ((r[0]+end[0])/2, -9.2, 0.15), end]
    cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.07; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('cable', cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(bk); o['world'] = 1
    o2 = _cube((0.35, 0.5, 0.3), end, mat('pov_plug', '#e8e8e8', 0.4)); o2['world'] = 1
    if held: o.hide_render = True; o2.hide_render = True

def lights_home(look):
    warm = look == 'pov_warm'
    if warm:
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(64), 0, math.radians(14))); s = bpy.context.object
        s.data.energy = 9.0; s.data.color = (1.0, 0.72, 0.42); s.data.angle = 0.05
        bpy.ops.object.light_add(type='AREA', location=(0, -12, 9)); a = bpy.context.object; a.data.energy = 9000; a.data.size = 18; a.data.color = (1.0, 0.8, 0.58)
        a.rotation_euler = (math.radians(-90), 0, 0)
        for x in (-14, 14):
            bpy.ops.object.light_add(type='AREA', location=(x, 14, 10)); f = bpy.context.object; f.data.energy = 2200; f.data.size = 12; f.data.color = (1.0, 0.8, 0.6)
            f.rotation_euler = (math.radians(60), 0, math.radians(180))
        bpy.ops.object.light_add(type='POINT', location=(0, 7, 12)); p = bpy.context.object; p.data.energy = 1800; p.data.color = (1.0, 0.75, 0.5); p.data.shadow_soft_size = 2
    else:
        bpy.ops.object.light_add(type='AREA', location=(0, -12, 9)); a = bpy.context.object; a.data.energy = 6500; a.data.size = 18; a.data.color = (0.62, 0.74, 1.0)
        a.rotation_euler = (math.radians(-90), 0, 0)
        for x, y in ((-14, 8), (14, 8)):
            bpy.ops.object.light_add(type='POINT', location=(x, y, 14)); p = bpy.context.object; p.data.energy = 1500; p.data.color = (0.72, 0.8, 1.0); p.data.shadow_soft_size = 6
        bpy.ops.object.light_add(type='POINT', location=(HOME['desk'][0]-2.6, HOME['desk'][1]+0.6, 4.6)); p = bpy.context.object; p.data.energy = 300; p.data.color = (1.0, 0.8, 0.55)
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT': o['world'] = 1
