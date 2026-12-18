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

def rel(p):
    """image paths in a story are relative to the story json's folder (jobs/<slug>/img/...), so they work on Modal too"""
    import os, sys
    if not p or os.path.isabs(p): return p
    js = next((a for a in sys.argv if a.endswith('.json')), None)
    return os.path.join(os.path.dirname(os.path.abspath(js)) if js else os.getcwd(), p)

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

def router(loc, face=1, model=False):
    """WiFi router: white box, two antennas, 3 LEDs (green -> red at STATE['routerRed']; off from STATE['routerOff'])"""
    wh = mat('pov_router', '#eeeeea', 0.4)
    if not model:
        o = _cube((1.6, 1.0, 0.32), (loc[0], loc[1], loc[2]+0.16), wh); o['world'] = 1
        for dx in (-0.6, 0.6):
            o = _cube((0.09, 0.09, 1.2), (loc[0]+dx, loc[1]-0.35, loc[2]+0.9), wh); o['world'] = 1
    leds = []
    for k in range(3):
        m = _emit(f'pov_led{k}', '#2aff5a', 6.0); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(loc[0]-0.4+k*0.4, loc[1]+(0.62 if model else 0.52)*face, loc[2]+(0.14 if model else 0.18)))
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
    sp = PROPS.get('studio_prop')
    if sp is not None and sp.get('spin'): sp.rotation_euler.z = math.radians(sp['spin0']+sp['spin']*min(1.0, t/max(0.5, (opts or {}).get('dur', 2.0))))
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

def studio(xy, model, h=3.0, rz=0, l=None, col=(0.78, 0.78, 0.8), spin=0):
    """seamless cyclorama (floor curving up into a back wall) + big soft area light, with one model standing in the middle.
    Put it far from the set (e.g. x 80) so nothing else shows; the camera looks from -Y toward +Y."""
    import bmesh
    x, y = xy; me = bpy.data.meshes.new('cyc'); bm = bmesh.new(); W_, R = 30.0, 6.0
    prof = [(-20.0, 0.0)] + [(R*math.sin(a), R-R*math.cos(a)) for a in [i*math.pi/2/10 for i in range(11)]] + [(R, 24.0)]
    for side in (-W_/2, W_/2):
        for (py, pz) in prof: bm.verts.new((x+side, y+py, pz))
    bm.verts.ensure_lookup_table(); n = len(prof)
    for i in range(n-1): bm.faces.new((bm.verts[i], bm.verts[i+1], bm.verts[n+i+1], bm.verts[n+i]))
    bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('cyc', me); bpy.context.scene.collection.objects.link(ob)
    for f in ob.data.polygons: f.use_smooth = True
    m = bpy.data.materials.new('cyc_m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.9; ob.data.materials.append(m); m.diffuse_color = (*col, 1)
    ld = bpy.data.lights.new('cyc_key', 'AREA'); ld.energy = 6000; ld.size = 14; lo = bpy.data.objects.new('cyc_key', ld)
    lo.location = (x-3, y-6, 18); lo.rotation_euler = (math.radians(35), 0, math.radians(-10)); bpy.context.scene.collection.objects.link(lo)
    ld2 = bpy.data.lights.new('cyc_fill', 'AREA'); ld2.energy = 1500; ld2.size = 10; lo2 = bpy.data.objects.new('cyc_fill', ld2)
    lo2.location = (x+8, y-8, 7); lo2.rotation_euler = (math.radians(70), 0, math.radians(45)); bpy.context.scene.collection.objects.link(lo2)
    if model:
        o = _m(model, (x, y, 0), rz, h=h, l=l, name='studio_prop')
        if o and spin:   # slow turntable: degrees over the whole shot, driven by the frame hook
            o['spin'] = spin; o['spin0'] = rz
    return ob

def _m(path, loc, rz, h=None, l=None, name='p'):
    import os
    for p in (path if isinstance(path, (list, tuple)) else [path]):
        o = W.place(p if p.startswith('/') else f'{W.AS}/{p}', loc, rz, height=h, length=l, name=name, snow=False)
        if o: PROPS[name] = o; return o
    return None

def _mn(path, loc, rz, size, name='p'):
    """place a downloaded model stretched to an exact size (sx, sy, sz units, before rz): Roblox proportions (short legs, low tables)"""
    o = W.place(path if path.startswith('/') else f'{W.AS}/{path}', loc, rz, height=1.0, name=name, snow=False)
    if not o: return None
    col = o.instance_collection; sz = [max(1e-6, a-b) for a, b in zip(col['hi'], col['lo'])]
    o.scale = tuple(t/v for t, v in zip(size, sz)); PROPS[name] = o; return o

PH = '4k/models/ph'

def pov_home(look='pov_cold', opts=None):
    opts = opts or {}; warm = look == 'pov_warm'; STATE.clear(); STATE['look'] = look; PROPS.clear()
    midnight = opts.get('midnightMix', False)
    if midnight: HOME['table'] = (15, 15)
    wall = W.pbr('pov_wall', 'painted_plaster_wall', 0.12, '#e8c9a0' if warm else '#b4bfcc')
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
    if opts.get('noGlass'): g.hide_render = True
    cur = mat('pov_curtain', '#f0c27a' if warm else '#7a8aa6', 0.9)
    for x in (-11.2, 11.2):
        for k in range(5):
            o = _cube((0.7, 0.5, 13.5), (x+(k-2)*0.62, -9.4+0.18*(k % 2), 7.6), cur); o['world'] = 1
    if midnight: _sky('#070d36', '#343780', 0.68)
    elif warm: _sky('#5aa8ff', '#ffb85a', 1.5)
    else: _sky('#7d8a9c', '#aab4c0', 1.1)
    for k, (x, y) in enumerate(((-32, -40), (-12, -48), (14, -46), (30, -44), (44, -38))):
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
    rt = _m(f'{SF}/router_ac86d8.glb', (HOME['router'][0], HOME['router'][1], 2.62), 180, l=2.0, name='router_m')
    router(HOME['router'], face=1, model=bool(rt))
    cable(pulled=opts.get('cablePulled', False), held=opts.get('cableHeld'))
    _m('4k/models/ph/Television_01', (0, 23.8, 3.2), 180, h=5, name='tv')
    _m(f'{SF}/monstera_deliciosa_potted_mid_century_pl_1ab9bf.glb', (-13.2, -8.0, 0), 20, h=7.0, name='plant1')
    _m(f'{SF}/free_pothos_potted_plant_money_plant_e9832f.glb', (21.5, 21.0, 0), 0, h=4.5, name='plant2')
    _m(f'{PH}/potted_plant_02', (-22.5, 21.5, 0), 0, h=6.0, name='plant3')
    for x, rz in ((-5.2, 15), (3.2, -10)):
        _m(f'{PH}/throw_pillows_01', (x, -6.9, 2.2), 180+rz, l=2.6, name=f'pillow{x}')
    _m('4k/models/ph/wooden_bookshelf_worn', (-24.2, 12, 0), -90, h=13, name='books')
    # kitchen corner
    o = _cube((12, 2.8, 3.1), (17, -8.4, 1.55), white); o['world'] = 1
    o = _cube((12.4, 3.1, 0.25), (17, -8.3, 3.2), mat('pov_counter', '#3a3a40', 0.3)); o['world'] = 1
    for x in (12.5, 15.5, 18.5, 21.5):
        o = _cube((2.7, 0.08, 2.4), (x, -6.98, 1.55), mat('pov_cab', '#e8e2d6', 0.4)); o['world'] = 1
    for x in (12.5, 15.5, 18.5, 21.5):
        o = _cube((2.7, 1.6, 3.0), (x, -9.2, 10.5), mat('pov_cab2', '#5f9c8c' if warm else '#55707a', 0.45)); o['world'] = 1
    _mn(f'{SF}/old_fridge_6b2862.glb', (HOME['fridge'][0], HOME['fridge'][1], 0), -90, (4.6, 4.4, 10.5), name='fridge')
    _m(f'{PH}/vintage_electric_kettle', (17.5, -8.4, 3.32), 160, h=1.4, name='kettle')
    if 'fridge' not in PROPS:
        o = _cube((3.4, 3.4, 10.5), (HOME['fridge'][0], HOME['fridge'][1], 5.25), mat('pov_fridge', '#dfe3e6', 0.25)); o['world'] = 1
    picture('pov_drawing_fridge', opts.get('drawingImg'), (HOME['fridge'][0]-2.25, HOME['fridge'][1], 6.4), 2.2, 1.65, -90, show=opts.get('drawingOnFridge', False))
    _m([f'{SF}/fruit_bowl_0.glb'], (14, -8.3, 3.32), 0, h=0.9, name='fruit')
    # dad's desk corner
    if not _mn(f'{PH}/metal_office_desk', (HOME['desk'][0], HOME['desk'][1], 0), 0, (7.0, 3.2, 2.75), name='desk'):
        o = _cube((7, 3.2, 0.3), (HOME['desk'][0], HOME['desk'][1], 2.6), wood); o['world'] = 1
    _mn(f'{PH}/modern_arm_chair_01', (HOME['dad'][0], HOME['dad'][1]-0.5, 0), 180, (3.2, 3.6, 4.0), name='dchair')
    _m(f'{PH}/desk_lamp_arm_01', (HOME['desk'][0]-2.7, HOME['desk'][1]+0.6, 2.75), 200, h=2.8, name='dlamp')
    laptop((HOME['desk'][0]+0.3, HOME['desk'][1]+0.2, 2.76), opts.get('laptopImg'))
    # dining table + chairs
    tx, ty = HOME['table']
    if not _mn(f'{PH}/wooden_table_02', (tx, ty, 0), 0, (8.5, 5.5, 2.75), name='dtable'):
        o = _cube((8.5, 5.5, 0.35), (tx, ty, 2.6), wood); o['world'] = 1
    for (cx, cy, rz) in ((tx, ty-3.0, 0), (tx, ty+3.0, 180), (tx-4.6, ty, -90), (tx+4.6, ty, 90)):
        if not _mn(f'{PH}/GreenChair_01', (cx, cy, 0), rz+180, (2.5, 2.5, 4.6), name=f'chair{rz}'): chair((cx, cy), rz, wood)
    table_items(opts)
    # walls: family photo, clock, frames
    _m(f'{PH}/fancy_picture_frame_01', (-24.5, 3, 7.8), -90, l=4.4, name='frame1')
    _m(f'{PH}/fancy_picture_frame_01', (24.5, 6, 8.2), 90, l=3.6, name='frame2')
    _m(f'{SF}/old_wall_clock_8e920e.glb', (-14.0, -9.8, 9.0), 0, h=3.4, name='clock')
    for pr in opts.get('props', []):   # shot props this set draws itself
        if pr.get('type') == 'picture':
            picture('pic', pr['img'], (pr['x'], pr['y'], pr['z']), pr.get('w', 2), pr.get('h', 1.5), pr.get('rz', 0), tilt=pr.get('tilt', 90))   # tilt 0 = flat on a table (Dec 17)
        if pr.get('type') == 'studio':   # Dec 17 (YourNoobDude ref): product shot - the key prop alone on a light-grey seamless sweep, soft top light
            studio((pr['x'], pr['y']), pr.get('model'), pr.get('h', 3.0), pr.get('rz', 0), pr.get('l'), pr.get('col', (0.78, 0.78, 0.8)), pr.get('spin', 0))
        if pr.get('type') == 'phone':   # a phone in close-up with real screen content (img)
            k = 1.15; ob = bpy.data.objects.new('phone_ins', None); bpy.context.scene.collection.objects.link(ob)
            ph = _m(f'{SF}/apple_iphone_13_pro_max_4328de.glb', (0, 0, -0.6*k), 180, h=1.2*k, name='phone_m')   # real iPhone, screen toward -Y
            if ph: ph.parent = ob
            else:
                body = _cube((0.62*k, 0.07*k, 1.15*k), (0, 0, 0), mat('pov_phone', '#15151a', 0.3)); body.parent = ob
            bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.045*k, 0)); sc = bpy.context.object; sc.scale = (0.54*k, 1.1*k, 1); sc.rotation_euler = (math.radians(90), 0, 0)
            m = bpy.data.materials.new('pov_screen'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage')
            t.image = bpy.data.images.load(rel(pr['img']), check_existing=True); nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[0], b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value = 1.4; sc.data.materials.append(m); sc.parent = ob
            ob.location = (pr['x'], pr['y'], pr['z']); ob.rotation_euler = (math.radians(-pr.get('tilt', 50)), 0, math.radians(pr.get('rz', 0)))
    if midnight:
        # Blue window bounce, warm soft key, coloured rim on the dance break.
        party = opts.get('beatDrop', False)
        for loc,col,energy,radius in [
            ((0,-7,9),(.22,.41,1),3800,4),
            ((0,7,10),(1,.77,.58),3150,5),
            ((-10,0,7),(1,.09,.36) if party else (1,.53,.28),2900 if party else 1650,3),
            ((11,0,8),(.12,.68,1) if party else (.45,.62,1),3000 if party else 1600,3)]:
            bpy.ops.object.light_add(type='POINT', location=loc)
            lamp=bpy.context.object.data
            lamp.energy=energy; lamp.color=col; lamp.shadow_soft_size=radius
    else: lights_home(look)
    if warm: dust()

def chair(xy, rz, wood):
    """simple wooden dining chair (seat top z 2.0, back on the far side), turned rz (0 = sitter faces +Y)"""
    import mathutils
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    def P(dx, dy, z): return (xy[0]+dx*c-dy*s, xy[1]+dx*s+dy*c, z)
    parts = [((2.2, 2.2, 0.25), (0, 0, 1.9))] + [((0.25, 0.25, 1.8), (dx, dy, 0.9)) for dx in (-0.95, 0.95) for dy in (-0.95, 0.95)] + [((2.2, 0.22, 2.4), (0, -1.0, 3.2))]
    for sz, (dx, dy, z) in parts:
        o = _cube(sz, P(dx, dy, z), wood); o.rotation_euler = (0, 0, math.radians(rz)); o['world'] = 1

def picture(name, img, loc, w, h, rz, col='#ffffff', show=True, tilt=90):
    """flat picture (kid's drawing / photo) on a wall or fridge door"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.scale = (w, h, 1)
    o.rotation_euler = (math.radians(tilt), 0, math.radians(rz)); m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.8
    if img:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(rel(img), check_existing=True); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*hexc(col), 1)
    o.data.materials.append(m); o['world'] = 1
    if not show: o.hide_render = True; o.hide_viewport = True
    PROPS[name] = o; return o

def table_items(opts):
    """cards deck / dealt cards / glasses / jug on the dining table, per shot keys"""
    tx, ty = HOME['table']; z = 2.78
    if opts.get('deck'):
        _m(f'{SF}/52_card_deck_dc2e11.glb', (tx+0.6, ty-1.2, z), 200, h=1.0, name='deck')
        if 'deck' not in PROPS:
            o = _cube((0.62, 0.9, 0.3), (tx+0.6, ty-1.2, z+0.15), mat('pov_deck', '#c03030', 0.4)); o['world'] = 1
    if opts.get('dealt'):
        red, wh = mat('pov_card_r', '#d83a3a', 0.4), mat('pov_card_w', '#f6f4ee', 0.4)
        for k, (dx, dy, r) in enumerate(((-2.2, -1.6, 10), (2.2, -1.4, -8), (-2.4, 1.5, 170), (2.3, 1.6, 190), (0.1, 0.1, 35), (0.5, 0.25, -20))):
            o = _cube((0.62, 0.9, 0.03), (tx+dx, ty+dy, z+0.02*k), wh if k % 2 else red); o.rotation_euler = (0, 0, math.radians(r)); o['world'] = 1
    if opts.get('glasses'):
        for k, (dx, dy) in enumerate(((-2.6, -1.9), (2.6, -1.9), (-2.6, 1.9), (2.6, 1.9))):
            g = _m(f'{SF}/orange_juice_jar_b951b3.glb', (tx+dx, ty+dy, z), 30*k, h=1.05, name=f'glass{k}')
            if not g:
                bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.8, location=(tx+dx, ty+dy, z+0.4)); g = bpy.context.object
                g.data.materials.append(mat('pov_juice', '#ffa030', 0.2)); g['world'] = 1
    if opts.get('jug'):
        _m(f'{PH}/jug_01', (tx-1.2, ty+0.6, z), 0, h=1.4, name='jug')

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
        bpy.ops.object.light_add(type='AREA', location=(0, -12, 9)); a = bpy.context.object; a.data.energy = 11000; a.data.size = 18; a.data.color = (0.66, 0.77, 1.0)
        a.rotation_euler = (math.radians(-90), 0, 0)
        for x, y in ((-14, 8), (14, 8), (0, 16)):   # brighter grey daylight bounce (user: bright, not gloomy; first GPU stills mean 0.16)
            bpy.ops.object.light_add(type='POINT', location=(x, y, 14)); p = bpy.context.object; p.data.energy = 3200; p.data.color = (0.78, 0.84, 1.0); p.data.shadow_soft_size = 6
        bpy.ops.object.light_add(type='POINT', location=(HOME['desk'][0]-2.6, HOME['desk'][1]+0.6, 4.6)); p = bpy.context.object; p.data.energy = 300; p.data.color = (1.0, 0.8, 0.55)
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT': o['world'] = 1


def laptop(loc, img=None):
    """laptop on the desk, screen toward the sitter (-Y side); coded (no good CC model in the pack yet: queue 'macbook laptop')"""
    al = mat('pov_alu', '#b8bcc2', 0.3)
    b = _cube((1.8, 1.2, 0.08), (loc[0], loc[1]-0.1, loc[2]+0.04), al); b['world'] = 1
    l = _cube((1.8, 0.06, 1.15), (loc[0], loc[1]+0.52, loc[2]+0.62), al); l.rotation_euler = (math.radians(-12), 0, 0); l['world'] = 1
    bpy.ops.mesh.primitive_plane_add(size=1, location=(loc[0], loc[1]+0.48, loc[2]+0.63)); sc = bpy.context.object; sc.scale = (1.65, 1.0, 1)
    sc.rotation_euler = (math.radians(90-12), 0, 0); m = bpy.data.materials.new('pov_lapscreen'); m.use_nodes = True; bb = m.node_tree.nodes['Principled BSDF']
    if img:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(rel(img), check_existing=True); m.node_tree.links.new(t.outputs[0], bb.inputs['Base Color']); m.node_tree.links.new(t.outputs[0], bb.inputs['Emission Color'])
    else:
        bb.inputs['Base Color'].default_value = (0.4, 0.62, 1.0, 1); bb.inputs['Emission Color'].default_value = (0.4, 0.62, 1.0, 1)
    bb.inputs['Emission Strength'].default_value = 2.0; sc.data.materials.append(m); sc['world'] = 1
