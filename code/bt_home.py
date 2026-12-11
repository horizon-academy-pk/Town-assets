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

def router(loc):
    """WiFi router: white box, two antennas, 3 LEDs (green -> red at STATE['routerRed'])"""
    wh = mat('pov_router', '#eeeeea', 0.4)
    o = _cube((1.6, 1.0, 0.32), (loc[0], loc[1], loc[2]+0.16), wh); o['world'] = 1
    for dx in (-0.6, 0.6):
        o = _cube((0.09, 0.09, 1.2), (loc[0]+dx, loc[1]-0.35, loc[2]+0.9), wh); o['world'] = 1
    leds = []
    for k in range(3):
        m = _emit(f'pov_led{k}', '#2aff5a', 6.0); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(loc[0]-0.4+k*0.4, loc[1]+0.52, loc[2]+0.18))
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
    red = (opts or {}).get('routerRed')
    for k, m in enumerate(STATE.get('leds', [])):
        b = m.node_tree.nodes['Principled BSDF']
        if red is not None and t >= red + k*0.08:
            c = (1.0, 0.03, 0.02, 1); e = 3.0 if (k == 0 or int(t*4) % 2 == 0) else 0.6
        else: c = (0.1, 1.0, 0.25, 1); e = 2.5
        b.inputs['Base Color'].default_value = c; b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = e
