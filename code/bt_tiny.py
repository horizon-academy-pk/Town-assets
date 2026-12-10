"""bt_tiny.py - 'Tiny Blocks' sets (Dec 10 2026): 3 cm blocky people living in a real-size human world.

Scale: Jake (rig ~5.1 units) is 3 cm tall -> 1 cm = 1.7 units. Everything human-sized is HUGE.

Set "tiny_sink" (kitchen sink, coded so it looks the same locally and on the GPU):
  basin floor z 0, inner walls x +-36, y +-30 (rounded corners r 7), rim / counter top z 32.
  drain at (0, 0). faucet column at (0, 44) on the counter, spout over (0, 12) at z ~78.
  counter x -150..150, y -95..62, backsplash tiles at y 62, window above the faucet (z 110-200).
  Characters stand on the basin floor (|x| < 30, |y| < 24). Cameras inside the basin or above the counter.

Shot / story key "tiny" (all optional):
  water  : [[t, z], ...]            water level in the basin over time (linear)
  stream : {"on": t, "off": t}      tap water: the front falls from the spout at 'on' (on < 0 = already running)
  lever  : [[t, deg], ...]          tap lever lift angle over time
  sponge : {"x","y","rz"}           yellow sponge with green scrub (10 x 6 x 3.5 cm)
  lid    : {"x","y","rz","drift":[dx,dy]}  upside-down jam jar lid, floats on the water
  spoon  : [[t, [x,y,z], [rx,ry,rz]], ...]  giant steel teaspoon keyframes (smoothstep between keys)
  drops  : true                     little water drops on the steel (default true)
Character keys used here: "float":"lid" (stands in the lid, rides the water), "z": extra height.
"""
import bpy, bmesh, math, random
from mathutils import Vector
import bt_world as W

CM = 1.7
IX, IY, IR, DEPTH = 36.0, 30.0, 7.0, 32.0
SPOUT = (0.0, 12.0, 77.0)
STATE = {}

def _hex(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def _link(o): bpy.context.scene.collection.objects.link(o); o['world'] = 1; return o

def rrect(hx, hy, r, n=8):
    """rounded rectangle outline (counter-clockwise) as a list of (x, y)"""
    pts = []
    for cx, cy, a0 in ((hx-r, hy-r, 0), (-hx+r, hy-r, 90), (-hx+r, -hy+r, 180), (hx-r, -hy+r, 270)):
        for k in range(n+1):
            a = math.radians(a0+90*k/n); pts.append((cx+r*math.cos(a), cy+r*math.sin(a)))
    return pts

def prism(name, outline, z0, z1, top=True, bottom=True):
    bm = bmesh.new(); lo = [bm.verts.new((x, y, z0)) for x, y in outline]; hi = [bm.verts.new((x, y, z1)) for x, y in outline]
    n = len(outline)
    for i in range(n):
        j = (i+1) % n; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    if bottom: bm.faces.new(list(reversed(lo)))
    if top: bm.faces.new(hi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return _link(bpy.data.objects.new(name, me))

# ---------------- materials ----------------
def _m(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']
def _set(b, key, v):
    try: b.inputs[key].default_value = v
    except Exception: pass

def steel():
    m, N, L, b = _m('steel'); b.inputs['Base Color'].default_value = (0.74, 0.75, 0.77, 1); b.inputs['Metallic'].default_value = 1.0
    _set(b, 'Anisotropic', 0.55)
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.18; nz.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = 0.14; r.inputs['To Max'].default_value = 0.34   # water spots / wiped areas
    L.new(nz.outputs['Fac'], r.inputs['Value']); L.new(r.outputs['Result'], b.inputs['Roughness'])
    wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 0.6; wv.inputs['Distortion'].default_value = 1.5; wv.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], wv.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.04; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m

def chrome():
    m, N, L, b = _m('chrome'); b.inputs['Base Color'].default_value = (0.9, 0.91, 0.93, 1); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.05
    return m

def water_mat(name='water', foam=True):
    m, N, L, b = _m(name)
    b.inputs['Base Color'].default_value = (0.85, 0.95, 1.0, 1); b.inputs['Roughness'].default_value = 0.02; b.inputs['IOR'].default_value = 1.33
    _set(b, 'Transmission Weight', 1.0)
    out = N['Material Output']
    if not foam: return m, None   # drops / stream / splash: open or tiny meshes, no volume (EEVEE fills the bounding box)
    va = N.new('ShaderNodeVolumeAbsorption'); va.inputs['Color'].default_value = (0.55, 0.85, 0.9, 1); va.inputs['Density'].default_value = 0.03
    L.new(va.outputs[0], out.inputs['Volume'])
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 3; nz.name = 'wnoise'
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    # ripple rings around the stream impact
    sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (SPOUT[0], SPOUT[1], 0); L.new(tc.outputs['Object'], sub.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(sub.outputs[0], ln.inputs[0])
    wv = N.new('ShaderNodeMath'); wv.operation = 'MULTIPLY'; wv.inputs[1].default_value = 1.6; L.new(ln.outputs['Value'], wv.inputs[0])
    ph = N.new('ShaderNodeMath'); ph.operation = 'SUBTRACT'; ph.name = 'wphase'; L.new(wv.outputs[0], ph.inputs[0])
    sn = N.new('ShaderNodeMath'); sn.operation = 'SINE'; L.new(ph.outputs[0], sn.inputs[0])
    att = N.new('ShaderNodeMath'); att.operation = 'DIVIDE'; att.inputs[0].default_value = 6.0; L.new(ln.outputs['Value'], att.inputs[1])
    att2 = N.new('ShaderNodeMath'); att2.operation = 'MINIMUM'; att2.inputs[1].default_value = 1.0; L.new(att.outputs[0], att2.inputs[0])
    rip = N.new('ShaderNodeMath'); rip.operation = 'MULTIPLY'; L.new(sn.outputs[0], rip.inputs[0]); L.new(att2.outputs[0], rip.inputs[1])
    amp = N.new('ShaderNodeMath'); amp.operation = 'MULTIPLY'; amp.name = 'wamp'; amp.inputs[1].default_value = 0.0; L.new(rip.outputs[0], amp.inputs[0])
    hsum = N.new('ShaderNodeMath'); hsum.operation = 'ADD'; L.new(amp.outputs[0], hsum.inputs[0]); L.new(nz.outputs['Fac'], hsum.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.4
    L.new(hsum.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    # white foam around the impact
    fr = N.new('ShaderNodeMapRange'); fr.name = 'wfoam'; fr.inputs['From Min'].default_value = 0.0; fr.inputs['From Max'].default_value = 9.0
    fr.inputs['To Min'].default_value = 1.0; fr.inputs['To Max'].default_value = 0.0; L.new(ln.outputs['Value'], fr.inputs['Value'])
    fz = N.new('ShaderNodeTexNoise'); fz.noise_dimensions = '4D'; fz.name = 'fnoise'; fz.inputs['Scale'].default_value = 1.2; fz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], fz.inputs['Vector'])
    fm = N.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; L.new(fr.outputs['Result'], fm.inputs[0]); L.new(fz.outputs['Fac'], fm.inputs[1])
    fk = N.new('ShaderNodeMath'); fk.operation = 'MULTIPLY'; fk.name = 'wfoamk'; fk.inputs[1].default_value = 0.0; L.new(fm.outputs[0], fk.inputs[0])
    st = N.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = 0.35; st.inputs['From Max'].default_value = 0.55; L.new(fk.outputs[0], st.inputs['Value'])
    fb = N.new('ShaderNodeBsdfPrincipled'); fb.inputs['Base Color'].default_value = (0.95, 0.97, 1, 1); fb.inputs['Roughness'].default_value = 0.5
    mx = N.new('ShaderNodeMixShader'); L.new(st.outputs['Result'], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(fb.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    return m, m

def quartz():
    m, N, L, b = _m('quartz'); b.inputs['Roughness'].default_value = 0.12; _set(b, 'Coat Weight', 0.3)
    tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 0.9; L.new(tc.outputs['Object'], v.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.05; nz.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.0; r.color_ramp.elements[0].color = (*_hex('#4a4038'), 1)
    r.color_ramp.elements[1].position = 0.09; r.color_ramp.elements[1].color = (*_hex('#e2cfae'), 1)
    L.new(v.outputs['Distance'], r.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.25
    L.new(r.outputs[0], mx.inputs[6]); L.new(nz.outputs['Color'], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color'])
    return m

def tiles():
    m, N, L, b = _m('tiles'); b.inputs['Roughness'].default_value = 0.08; _set(b, 'Coat Weight', 0.5)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.radians(90), 0, 0)
    L.new(tc.outputs['Object'], mp.inputs[0])
    br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 0.04; br.inputs['Mortar Size'].default_value = 0.015
    br.inputs['Color1'].default_value = (*_hex('#5cc2b4'), 1); br.inputs['Color2'].default_value = (*_hex('#4fb3a6'), 1); br.inputs['Mortar'].default_value = (*_hex('#e8efe8'), 1)
    br.offset = 0.5; L.new(mp.outputs[0], br.inputs['Vector']); L.new(br.outputs['Color'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; bp.invert = True; L.new(br.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m

def plain(name, col, rough=0.5, sss=0.0, trans=0.0, metal=0.0, emit=None, es=0.0):
    m, N, L, b = _m(name); b.inputs['Base Color'].default_value = (*_hex(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss: _set(b, 'Subsurface Weight', sss); _set(b, 'Subsurface Radius', (1.0, 0.6, 0.3))
    if trans: _set(b, 'Transmission Weight', trans)
    if emit: b.inputs['Emission Color'].default_value = (*_hex(emit), 1); b.inputs['Emission Strength'].default_value = es
    return m

def sponge_mat():
    m, N, L, b = _m('sponge'); b.inputs['Base Color'].default_value = (*_hex('#f2c230'), 1); b.inputs['Roughness'].default_value = 0.9
    _set(b, 'Subsurface Weight', 0.25); _set(b, 'Subsurface Radius', (1.0, 0.7, 0.2))
    tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 2.2; L.new(tc.outputs['Object'], v.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9; L.new(v.outputs['Distance'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*_hex('#a87a10'), 1); r.color_ramp.elements[1].position = 0.35; r.color_ramp.elements[1].color = (*_hex('#f6c835'), 1)
    L.new(v.outputs['Distance'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
    return m

def gingham():
    m, N, L, b = _m('gingham'); b.inputs['Roughness'].default_value = 0.35; _set(b, 'Coat Weight', 0.6)
    tc = N.new('ShaderNodeTexCoord'); ch = N.new('ShaderNodeTexChecker'); ch.inputs['Scale'].default_value = 0.6
    ch.inputs['Color1'].default_value = (*_hex('#d62a2a'), 1); ch.inputs['Color2'].default_value = (*_hex('#f4ece4'), 1)
    L.new(tc.outputs['Object'], ch.inputs['Vector']); L.new(ch.outputs['Color'], b.inputs['Base Color'])
    return m

# ---------------- pieces ----------------
def basin(ms):
    o = prism('basin', rrect(IX, IY, IR), 0, DEPTH, top=False, bottom=True)
    for p in o.data.polygons: p.flip()   # normals point INTO the basin so solidify grows outward
    bv = o.modifiers.new('bv', 'BEVEL'); bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(60); bv.width = 3.5; bv.segments = 5
    so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = 1.5; so.offset = 1.0; so.use_even_offset = True
    o.data.materials.append(ms); return o

def counter(mq):
    lo, hi = Vector((-150, -95, 0)), Vector((150, 62, 32))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(lo+hi)/2); c = bpy.context.object; c.name = 'counter'; c.scale = hi-lo
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); c['world'] = 1
    cut = prism('cut', rrect(IX+1.5, IY+1.5, IR+1.5), -5, 40)
    bo = c.modifiers.new('hole', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
    bpy.context.view_layer.objects.active = c; bpy.ops.object.modifier_apply(modifier='hole'); bpy.data.objects.remove(cut)
    bv = c.modifiers.new('bv', 'BEVEL'); bv.width = 0.6; bv.segments = 2; bv.limit_method = 'ANGLE'
    c.data.materials.append(mq); return c

def drain(ms):
    m_dark = plain('drainhole', '#0b0c0e', 0.6, metal=0.6)
    bpy.ops.mesh.primitive_torus_add(major_radius=6.6, minor_radius=0.55, location=(0, 0, 0.12)); t = bpy.context.object; t.data.materials.append(ms); t['world'] = 1
    for p in t.data.polygons: p.use_smooth = True
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=6.2, depth=0.12, location=(0, 0, 0.04)); d = bpy.context.object; d['world'] = 1
    m, N, L, b = _m('grate'); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.25; b.inputs['Base Color'].default_value = (0.7, 0.71, 0.73, 1)
    tc = N.new('ShaderNodeTexCoord'); gr = N.new('ShaderNodeTexGradient'); gr.gradient_type = 'RADIAL'; L.new(tc.outputs['Object'], gr.inputs['Vector'])
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 16; L.new(gr.outputs['Fac'], mm.inputs[0])
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(mm.outputs[0], fr.inputs[0])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.55; L.new(fr.outputs[0], gt.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0])
    ring = N.new('ShaderNodeMath'); ring.operation = 'LESS_THAN'; ring.inputs[1].default_value = 5.2; L.new(ln.outputs['Value'], ring.inputs[0])
    ring2 = N.new('ShaderNodeMath'); ring2.operation = 'GREATER_THAN'; ring2.inputs[1].default_value = 1.4; L.new(ln.outputs['Value'], ring2.inputs[0])
    a1 = N.new('ShaderNodeMath'); a1.operation = 'MULTIPLY'; L.new(gt.outputs[0], a1.inputs[0]); L.new(ring.outputs[0], a1.inputs[1])
    a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY'; L.new(a1.outputs[0], a2.inputs[0]); L.new(ring2.outputs[0], a2.inputs[1])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(a2.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = (0.7, 0.71, 0.73, 1); mx.inputs[7].default_value = (0.01, 0.01, 0.012, 1)
    L.new(mx.outputs[2], b.inputs['Base Color'])
    d.data.materials.append(m)

def faucet(mc):
    cu = bpy.data.curves.new('neck', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 3.0; cu.bevel_resolution = 6; cu.use_fill_caps = True
    pts = [(0, 44, 32), (0, 44, 70), (0, 44, 92), (0, 36, 102), (0, 24, 103), (0, 14, 96), (0, 12, 86), (0, 12, 79)]
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.order_u = 4; sp.use_endpoint_u = True; sp.resolution_u = 24
    n = _link(bpy.data.objects.new('neck', cu)); n.data.materials.append(mc)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=5.2, depth=4, location=(0, 44, 34)); b = bpy.context.object; b.data.materials.append(mc); b['world'] = 1
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=3.5, depth=3.0, location=(0, 12, 78.2)); a = bpy.context.object; a.data.materials.append(mc); a['world'] = 1
    # single lever on the side of the column: pivot at the column, lever along +x
    pv = bpy.data.objects.new('lever_pivot', None); _link(pv); pv.location = (3.2, 44, 52)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=3.2, depth=5, location=(0, 0, 0), rotation=(0, math.radians(90), 0)); hub = bpy.context.object; hub.data.materials.append(mc)
    hub.parent = pv; hub.location = (1.5, 0, 0); hub['world'] = 1
    bpy.ops.mesh.primitive_cube_add(size=1); lv = bpy.context.object; lv.scale = (16, 2.2, 1.6); lv.location = (11, 0, 0.6); lv.parent = pv; lv.data.materials.append(mc); lv['world'] = 1
    bv = lv.modifiers.new('bv', 'BEVEL'); bv.width = 0.6; bv.segments = 3
    for p in lv.data.polygons: p.use_smooth = True
    return pv

def wall(mt):
    for name, lo, hi in (('wall_l', (-200, 62, 32), (-62, 66, 260)), ('wall_r', (62, 62, 32), (200, 66, 260)),
                         ('wall_lo', (-62, 62, 32), (62, 66, 112)), ('wall_hi', (-62, 62, 205), (62, 66, 260))):
        lo, hi = Vector(lo), Vector(hi)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(lo+hi)/2); o = bpy.context.object; o.name = name; o.scale = hi-lo
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mt); o['world'] = 1
    frame = plain('frame', '#f4f4f0', 0.4)
    for lo, hi in (((-64, 58, 110), (64, 68, 114)), ((-64, 58, 203), (64, 68, 207)), ((-64, 58, 110), (-60, 68, 207)), ((60, 58, 110), (64, 68, 207)), ((-2, 60, 110), (2, 66, 207))):
        lo, hi = Vector(lo), Vector(hi)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(lo+hi)/2); o = bpy.context.object; o.scale = hi-lo; o.data.materials.append(frame); o['world'] = 1
    # bright garden view behind the window (soft, out of focus anyway)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 260, 160), rotation=(math.radians(90), 0, 0)); g = bpy.context.object; g.scale = (900, 500, 1)
    g.data.materials.append(plain('garden', '#9cc86a', 0.9, emit='#b8e08a', es=2.2)); g['world'] = 1
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 330)); c = bpy.context.object; c.scale = (700, 700, 1); c.data.materials.append(plain('ceiling', '#f2efe8', 0.9)); c['world'] = 1
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -330, 160), rotation=(math.radians(90), 0, 0)); f = bpy.context.object; f.scale = (700, 400, 1)
    f.data.materials.append(plain('backwall', '#e8dcc8', 0.9)); f['world'] = 1

def counter_props():
    # dish soap bottle (green, see-through), a mug, a tea towel roll, a small plant pot: out-of-focus life on the counter
    soap = plain('soap', '#3fbf5a', 0.05, trans=0.9)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=7.5, depth=34, location=(-62, 44, 49)); o = bpy.context.object; o.data.materials.append(soap); o['world'] = 1
    o.scale = (1, 0.65, 1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=2.2, depth=7, location=(-62, 44, 69)); o = bpy.context.object; o.data.materials.append(plain('cap', '#f4f4f4', 0.3)); o['world'] = 1
    mug = plain('mug', '#2a7ad8', 0.15); _cyl_shell('mug', (70, 40, 32), 7.0, 16, mug)
    bpy.ops.mesh.primitive_torus_add(major_radius=4.0, minor_radius=1.1, location=(78, 40, 41), rotation=(math.radians(90), 0, 0)); h = bpy.context.object; h.data.materials.append(mug); h['world'] = 1
    pot = plain('pot', '#d07a4a', 0.7); bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=9, radius2=12, depth=18, location=(118, 46, 41)); o = bpy.context.object; o.data.materials.append(pot); o['world'] = 1
    leaf = plain('leaf', '#3a8a2a', 0.5, sss=0.2)
    rnd = random.Random(4)
    for k in range(9):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(118+rnd.uniform(-6, 6), 46+rnd.uniform(-6, 6), 54+rnd.uniform(0, 14)))
        o = bpy.context.object; o.scale = (rnd.uniform(4, 6), rnd.uniform(1.5, 2.5), 0.6); o.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 6.3)); o.data.materials.append(leaf); o['world'] = 1

def _cyl_shell(name, loc, r, h, m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=h, location=(loc[0], loc[1], loc[2]+h/2)); o = bpy.context.object; o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data); top = max(bm.faces, key=lambda f: f.calc_center_median().z); bmesh.ops.delete(bm, geom=[top], context='FACES'); bm.to_mesh(o.data); bm.free()
    so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = 0.8
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m); o['world'] = 1; return o

def sponge(sp):
    root = bpy.data.objects.new('sponge', None); _link(root); root.location = (sp.get('x', 16), sp.get('y', -14), 0); root.rotation_euler = (0, 0, math.radians(sp.get('rz', 0)))
    for lo, hi, m in (((-8.5, -5, 0), (8.5, 5, 4.4), sponge_mat()), ((-8.5, -5, 4.4), (8.5, 5, 6.0), W_scrub())):
        lo, hi = Vector(lo), Vector(hi)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(lo+hi)/2); o = bpy.context.object; o.scale = hi-lo
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = 0.5; bv.segments = 3
        o.data.materials.append(m); o.parent = root; o['world'] = 1
    return root

def W_scrub():
    m, N, L, b = _m('scrub'); b.inputs['Base Color'].default_value = (*_hex('#1f6a2a'), 1); b.inputs['Roughness'].default_value = 1.0
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 12
    L.new(tc.outputs['Object'], nz.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m

def lid(sp):
    root = bpy.data.objects.new('lid', None); _link(root); root.rotation_mode = 'XYZ'
    gold = plain('lidgold', '#d9a640', 0.18, metal=1.0); top = gingham()
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=6.4, depth=0.5, location=(0, 0, 0.25)); b = bpy.context.object; b.data.materials.append(top); b.parent = root; b['world'] = 1
    ring = _cyl_shell('lidring', (0, 0, 0), 6.6, 2.4, gold); ring.parent = root
    for p in b.data.polygons: p.use_smooth = True
    return root

def spoon(ms):
    root = bpy.data.objects.new('spoon', None); _link(root); root.rotation_mode = 'XYZ'
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1); bw = bpy.context.object; bw.scale = (7, 10.5, 2.2)
    bm = bmesh.new(); bm.from_mesh(bw.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.15], context='VERTS'); bm.to_mesh(bw.data); bm.free()
    so = bw.modifiers.new('so', 'SOLIDIFY'); so.thickness = 0.12
    for p in bw.data.polygons: p.use_smooth = True
    bw.data.materials.append(ms); bw.parent = root; bw['world'] = 1
    cu = bpy.data.curves.new('handle', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = 4
    sp = cu.splines.new('NURBS'); pts = [(0, 9.5, 0.2), (0, 16, 2.0), (0, 30, 4.5), (0, 46, 6.5)]; sp.points.add(len(pts)-1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.order_u = 3; sp.use_endpoint_u = True
    h = _link(bpy.data.objects.new('handle', cu)); h.data.materials.append(ms); h.parent = root; h.scale = (1.4, 1, 0.55)
    root.location = (0, 0, -500); return root

def droplets(mw, n=110, seed=3):
    rnd = random.Random(seed); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1, location=(0, 0, -900)); base = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(base.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.05], context='VERTS'); bm.to_mesh(base.data); bm.free()
    for p in base.data.polygons: p.use_smooth = True
    base.data.materials.append(mw)
    for k in range(n):
        o = bpy.data.objects.new('drop', base.data); _link(o); r = rnd.uniform(0.18, 0.75)
        if k < n*0.55:   # on the floor, away from the drain
            while True:
                x, y = rnd.uniform(-33, 33), rnd.uniform(-27, 27)
                if math.hypot(x, y) > 8: break
            o.location = (x, y, 0.0); o.scale = (r, r*rnd.uniform(0.8, 1.2), r*0.55)
        else:            # on the walls
            side = rnd.choice(('x', 'y')); s = rnd.choice((-1, 1)); z = rnd.uniform(3, 30)
            if side == 'x': o.location = (s*IX*0.999, rnd.uniform(-22, 22), z); o.rotation_euler = (0, math.radians(-90*s), 0)
            else: o.location = (rnd.uniform(-28, 28), s*IY*0.999, z); o.rotation_euler = (math.radians(90*s), 0, 0)
            o.scale = (r, r*1.3, r*0.5)
    base.location = (0, 0, -900)

def lights():
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(38), 0, math.radians(180+20))); s = bpy.context.object; s.name = 'sun_window'
    s.data.energy = 4.2; s.data.color = (1.0, 0.92, 0.8); s.data.angle = math.radians(3)
    bpy.ops.object.light_add(type='AREA', location=(0, -40, 300)); a = bpy.context.object; a.name = 'ceiling_soft'; a.data.size = 260; a.data.energy = 9.0e4; a.data.color = (1.0, 0.97, 0.93)
    a.rotation_euler = (math.radians(12), 0, 0)
    bpy.ops.object.light_add(type='AREA', location=(0, 58, 160)); w = bpy.context.object; w.name = 'window_glow'; w.data.size = 120; w.data.energy = 4.0e4; w.data.color = (0.92, 0.97, 1.0)
    w.rotation_euler = (math.radians(-75), 0, 0)

# ---------------- build + per-frame ----------------
def tiny_sink(look='tiny_day', opts=None):
    opts = dict(opts or {}); T = opts.get('tiny', {})
    ms = steel(); mc = chrome(); mw, _ = water_mat('drop', foam=False); mwb, _ = water_mat('water')
    basin(ms); counter(quartz()); drain(ms); pv = faucet(mc); wall(tiles()); counter_props(); lights()
    if T.get('drops', True): droplets(mw)
    STATE.clear(); STATE['T'] = T; STATE['lever'] = pv
    wo = prism('waterbody', rrect(IX-0.05, IY-0.05, IR-0.05, 10), 0, 1.0); wo.data.materials.append(mwb); wo.scale = (1, 1, 0.001); STATE['water'] = wo; STATE['wmat'] = mwb
    # tap stream (origin at the spout, mesh hangs down 1 unit; scaled to length)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=1.9, radius2=1.6, depth=1.0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, -0.5)); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z) > 0.5], cuts=40)
    me = bpy.data.meshes.new('stream'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    so = _link(bpy.data.objects.new('stream', me)); so.data.materials.append(mw); so.location = SPOUT; so.scale = (1, 1, 0.001)
    tx = bpy.data.textures.new('streamnz', 'CLOUDS'); tx.noise_scale = 1.4
    em = bpy.data.objects.new('streamtex', None); _link(em)
    dm = so.modifiers.new('wob', 'DISPLACE'); dm.texture = tx; dm.texture_coords = 'OBJECT'; dm.texture_coords_object = em; dm.strength = 0.15; dm.mid_level = 0.5
    STATE['stream'] = so; STATE['stex'] = em
    # splash droplets (one shared mesh)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1, location=(0, 0, -900)); sd = bpy.context.object; sd.data.materials.append(mw)
    for p in sd.data.polygons: p.use_smooth = True
    rnd = random.Random(11); STATE['splash'] = []
    for k in range(70):
        o = bpy.data.objects.new('splash', sd.data); _link(o)
        a = rnd.uniform(0, 2*math.pi); v = rnd.uniform(18, 55); STATE['splash'].append((o, (math.cos(a)*v, math.sin(a)*v, rnd.uniform(40, 95)), rnd.uniform(0, 1), rnd.uniform(0.25, 0.7)))
    if T.get('sponge'): sponge(T['sponge'])
    if T.get('lid'): STATE['lid'] = lid(T['lid'])
    if T.get('spoon'): STATE['spoon'] = spoon(ms)

def _keys(keys, t, default):
    if not keys: return default
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = (t-t0)/max(1e-4, t1-t0); u = u*u*(3-2*u)
            if isinstance(a, (list, tuple)): return [x+(y-x)*u for x, y in zip(a, b)]
            return a+(b-a)*u
    return keys[-1][1]

def water_z(t):
    T = STATE.get('T', {}); return float(_keys(T.get('water'), t, 0.0))

def frame(t, actors=()):
    if not STATE: return
    T = STATE['T']; zw = water_z(t)
    wo = STATE['water']; wo.scale = (1, 1, max(0.001, zw))
    st = T.get('stream'); so = STATE['stream']; V = 260.0   # fall speed, units/s
    flowing = False; impact = False
    if st:
        on, off = st.get('on', -9), st.get('off', 1e9)
        top = SPOUT[2] if t < off else SPOUT[2]-V*(t-off)
        bot = max(zw, SPOUT[2]-V*(t-on)) if t >= on else SPOUT[2]
        L_ = top-bot
        if t >= on and L_ > 0.05:
            so.location = (SPOUT[0], SPOUT[1], top); so.scale = (1, 1, L_); flowing = True; impact = bot <= zw+0.01
        else: so.scale = (1, 1, 0.001)
        STATE['stex'].location = (0, 0, -t*140)
    n = STATE['wmat'].node_tree.nodes
    if 'wnoise' in n:
        n['wnoise'].inputs['W'].default_value = t*0.8; n['fnoise'].inputs['W'].default_value = t*3.0
        n['wphase'].inputs[1].default_value = t*14.0
        n['wamp'].inputs[1].default_value = 0.6 if impact else 0.05
        n['wfoamk'].inputs[1].default_value = 1.0 if impact else 0.0
    t_hit = (st.get('on', -9)+(SPOUT[2]-zw)/V) if st else 1e9
    for o, (vx, vy, vz), ph, life in STATE['splash']:
        if not impact: o.location = (0, 0, -900); continue
        tau = ((t-t_hit)+ph*life) % life
        if t-t_hit < ph*life*0.2: o.location = (0, 0, -900); continue
        g = 600.0; z = zw+vz*tau-0.5*g*tau*tau
        if z < zw: o.location = (0, 0, -900); continue
        r = 0.25+0.45*(1-tau/life); o.location = (SPOUT[0]+vx*tau*0.6, SPOUT[1]+vy*tau*0.6, z); o.scale = (r, r, r*1.3)
    lv = T.get('lever')
    if lv: STATE['lever'].rotation_euler = (0, -math.radians(_keys(lv, t, 0.0)), 0)
    lp = STATE.get('lid')
    if lp:
        sp = T['lid']; d = sp.get('drift', [0, 0]); dur = sp.get('dur', 4.0); u = min(1, max(0, t/dur))
        x, y = sp.get('x', 0)+d[0]*u, sp.get('y', 0)+d[1]*u
        bob = math.sin(t*3.1)*0.18 if zw > 0.9 else 0.0
        z = max(0.0, zw-0.8)+bob
        lp.location = (x, y, z); lp.rotation_euler = (math.radians(math.sin(t*2.3)*3*(zw > 0.9)), math.radians(math.sin(t*1.7)*3*(zw > 0.9)), math.radians(sp.get('rz', 0)+t*6*(zw > 0.9)))
        STATE['lidz'] = z+0.5
    spn = STATE.get('spoon')
    if spn:
        ks = T['spoon']; p = _keys([[k[0], k[1]] for k in ks], t, ks[0][1]); r = _keys([[k[0], k[2]] for k in ks], t, ks[0][2])
        spn.location = p; spn.rotation_euler = tuple(math.radians(v) for v in r)
    for ch in actors:   # characters riding the lid / standing on things
        e = ch.get('e', {}); arm = ch.get('arm')
        if not arm: continue
        if e.get('float') == 'lid' and 'lidz' in STATE:
            lpos = STATE['lid'].location; arm.location = (lpos.x+e.get('dx', 0), lpos.y+e.get('dy', 0), STATE['lidz'])
        elif e.get('z'): arm.location = (arm.location.x, arm.location.y, arm.location.z+e['z'])
