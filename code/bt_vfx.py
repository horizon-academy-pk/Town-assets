"""bt_vfx.py - real CC0 VFX in Blender (Dec 9 2026, intense army series).
VDB sequences (JangaFX EmberGen, Modal Volume town-vfx mounted at /vfx) and Quaternius gun models.
story prop: {"type":"vdb","name":"ground_explosion","x":0,"y":20,"z":0,"t":1.2,"height":18,"speed":1.0,
             "density":1.0,"fire":6.0,"rz":0,"hold":true,"light":True}
  name: ground_explosion | gasoline_explosion | fire | campfire (loop:true for fires)
  t: when the blast starts (s, in the shot); before t it is hidden; hold = keep the last frame (smoke stays).
char key: "prop":"gun:AssaultRifle_1" + "propShow":"always" (gun in the right hand), gestures aim / fire."""
import os, re, glob, math
import bpy
from mathutils import Vector, Matrix

ROOT = os.environ.get('BT_VFX') or ('/vfx' if os.path.isdir('/vfx') else os.path.join(os.environ.get('BT_ASSETS', ''), 'vfx'))
_SEQ = {}

def _num(p):
    m = re.findall(r'(\d+)', os.path.basename(p)); return int(m[-1]) if m else 0

def seq(name):
    if name not in _SEQ:
        fs = sorted(glob.glob(os.path.join(ROOT, name, '**', '*.vdb'), recursive=True), key=_num)
        _SEQ[name] = fs
    return _SEQ[name]

def _mat(fire, density, heat='flames', smoke_col=(0.22, 0.2, 0.18)):
    """smoke = density grid; fire = flames/temperature grid (EmberGen stores them 0..~1) -> colour ramp + emission"""
    m = bpy.data.materials.new('vdb_m'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); pv = nt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Color'].default_value = (*smoke_col, 1)
    pv.inputs['Density'].default_value = density
    pv.inputs['Density Attribute'].default_value = 'density'
    pv.inputs['Blackbody Intensity'].default_value = 0.0
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'GEOMETRY'; at.attribute_name = heat
    ramp = nt.nodes.new('ShaderNodeValToRGB'); el = ramp.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0, 0, 0, 1); el[1].position = 1.0; el[1].color = (1.0, 0.92, 0.7, 1)
    for pos, col in ((0.12, (0.35, 0.03, 0.0, 1)), (0.35, (1.0, 0.25, 0.02, 1)), (0.65, (1.0, 0.6, 0.15, 1))):
        e = el.new(pos); e.color = col
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = fire
    nt.links.new(at.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], pv.inputs['Emission Color'])
    nt.links.new(at.outputs['Fac'], mul.inputs[0]); nt.links.new(mul.outputs['Value'], pv.inputs['Emission Strength'])
    nt.links.new(pv.outputs['Volume'], out.inputs['Volume'])
    return m, pv, at

def vdb(p):
    fs = seq(p.get('name', 'ground_explosion'))
    if not fs:
        print('bt_vfx: no VDB files for', p.get('name'), 'under', ROOT, '(skipped)'); return None
    vol = bpy.data.volumes.new('vdb_' + p.get('name', 'x')); vol.filepath = fs[0]
    try: vol.grids.load()
    except Exception as ex: print('bt_vfx: grid load', ex)
    names = [g.name for g in vol.grids]
    ob = bpy.data.objects.new('vdb_' + p.get('name', 'x'), vol); bpy.context.scene.collection.objects.link(ob)
    heat = next((g for g in ('flames', 'temperature', 'heat', 'fire', 'flame') if g in names), 'flames')
    m, pv, at = _mat(p.get('fire', 6.0), p.get('density', 3.0), heat)
    if 'density' not in names:
        for alt in ('smoke', 'dens'):
            if alt in names: pv.inputs['Density Attribute'].default_value = alt; break
    vol.materials.append(m)
    # size: fit the LAST quarter frame's bounds (the grown blast) to 'height' units
    mid = fs[min(len(fs)-1, int(len(fs)*0.6))]
    vol.filepath = mid; bpy.context.view_layer.update()
    bb = [Vector(c) for c in ob.bound_box]; h = max(0.01, max(c.z for c in bb)-min(c.z for c in bb))
    zmin = min(c.z for c in bb); s = p.get('height', 16)/h
    ob.scale = (s, s, s); ob.rotation_euler = (0, 0, math.radians(p.get('rz', 0)))
    ob.location = (p.get('x', 0), p.get('y', 0), p.get('z', 0)-zmin*s)
    vol.filepath = fs[0]
    L = None
    if p.get('light', True):
        ld = bpy.data.lights.new('vdb_flash', 'POINT'); ld.color = (1.0, 0.55, 0.22); ld.shadow_soft_size = 3.0; ld.energy = 0
        L = bpy.data.objects.new('vdb_flash', ld); bpy.context.scene.collection.objects.link(L)
        L.location = (p.get('x', 0), p.get('y', 0), p.get('z', 0)+p.get('height', 16)*0.3)
    print(f'bt_vfx: {p.get("name")} {len(fs)} frames grids={names} scale={s:.3f}')
    return {'ob': ob, 'vol': vol, 'fs': fs, 'p': p, 'L': L, 'cur': None}

def frame(V, t, fps=24):
    for v in V:
        p = v['p']; t0 = p.get('t', 0.0); fs = v['fs']; n = len(fs)
        i = int((t-t0)*p.get('vfps', 24)*p.get('speed', 1.0))
        if p.get('loop'): i %= n
        if i < 0 or (i >= n and not p.get('hold', True)):
            v['ob'].hide_render = True; v['ob'].hide_viewport = True
        else:
            i = min(i, n-1); v['ob'].hide_render = False; v['ob'].hide_viewport = False
            if v['cur'] != i: v['vol'].filepath = fs[i]; v['cur'] = i
        if v['L']:   # bright flash at ignition, decays with the fireball
            dt = t-t0; e = 0.0 if dt < 0 else (math.exp(-dt*2.2) if not p.get('loop') else 0.6+0.4*math.sin(t*9))
            v['L'].data.energy = p.get('flash', 2.5e5)*e*(p.get('height', 16)/16)**2

# ---------------- guns (Quaternius Ultimate Gun Pack, CC0) ----------------
def gun(name, length=2.9):
    hits = glob.glob(os.path.join(ROOT, 'guns_quaternius', '**', 'Blends', '**', name + '.blend'), recursive=True)
    if not hits:
        print('bt_vfx: gun not found', name); return None
    with bpy.data.libraries.load(hits[0], link=False) as (src, dst):
        dst.objects = [o for o in src.objects]
    meshes = [o for o in dst.objects if o and o.type == 'MESH']
    if not meshes: return None
    root = bpy.data.objects.new('gun_' + name, None); bpy.context.scene.collection.objects.link(root)
    for o in meshes:
        bpy.context.scene.collection.objects.link(o); o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts)))
    hi = Vector((max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts)))
    ext = hi-lo; ax = max(range(3), key=lambda k: ext[k]); c = (lo+hi)/2
    for o in meshes: o.location -= c
    s = length/max(0.01, ext[ax]); root.scale = (s, s, s)
    # long axis -> -Y (the character's front); Quaternius guns point along -X or +Y in their files
    rot = {0: Matrix.Rotation(math.radians(-90), 4, 'Z'), 1: Matrix.Rotation(math.radians(180), 4, 'Z'), 2: Matrix.Rotation(math.radians(90), 4, 'X')}[ax]
    if os.environ.get('BT_GUNFLIP'): rot = Matrix.Rotation(math.radians(180), 4, 'Z') @ rot
    bpy.context.view_layer.update(); root.matrix_world = rot @ root.matrix_world; bpy.context.view_layer.update()
    # muzzle flash at the front end (-Y): emissive star + orange point light, toggled by muzzle(root, on)
    me = bpy.data.meshes.new('mflash'); r = length*0.09
    v = [(0, 0, 0)]+[(r*math.cos(a)*(1 if i % 2 else 0.4), -r*1.6*(1 if i % 2 else 0.5), r*math.sin(a)*(1 if i % 2 else 0.4)) for i, a in enumerate([k*math.pi/4 for k in range(8)])]
    f = [(0, 1+i, 1+(i+1) % 8) for i in range(8)]
    me.from_pydata(v, [], f); fl = bpy.data.objects.new('mflash', me); bpy.context.scene.collection.objects.link(fl)
    m = bpy.data.materials.new('mflash_m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (1, 0.7, 0.3, 1); b.inputs['Emission Color'].default_value = (1, 0.42, 0.08, 1); b.inputs['Emission Strength'].default_value = 22
    me.materials.append(m)
    ld = bpy.data.lights.new('mflash_l', 'POINT'); ld.color = (1, 0.6, 0.25); ld.energy = 0; ld.shadow_soft_size = 0.3
    li = bpy.data.objects.new('mflash_l', ld); bpy.context.scene.collection.objects.link(li)
    for o in (fl, li):
        o.location = (0, -length/2-0.05, length*0.03); bpy.context.view_layer.update()
        mw = o.matrix_world.copy(); o.parent = root; bpy.context.view_layer.update(); o.matrix_world = mw
    fl.scale = (0.001, 0.001, 0.001); root['flash'] = fl.name; root['flashl'] = li.name
    # Dec 10 exact aim: remember the barrel and up axes in the gun's own space, so the gun can be pointed at a target
    inv = root.matrix_world.inverted().to_3x3()
    root['_barrel'] = list((inv @ Vector((0, -1, 0))).normalized()); root['_upv'] = list((inv @ Vector((0, 0, 1))).normalized())
    root['_ws'] = root.matrix_world.to_scale()[0]; root['_len'] = length
    return root

def point_gun(root, hand, target):
    """set the gun's WORLD transform: grip at the hand, barrel exactly on the target, gun upright (no roll).
    The rifle is the thing the viewer reads; arms only have to be near it."""
    lb = Vector(root['_barrel']).normalized(); lu = Vector(root['_upv']); lu = (lu-lu.dot(lb)*lb).normalized(); lc = lb.cross(lu)
    d = (Vector(target)-Vector(hand))
    if d.length < 0.5: return
    wb = d.normalized(); z = Vector((0, 0, 1)); wu = (z-z.dot(wb)*wb)
    wu = wu.normalized() if wu.length > 1e-4 else Vector((0, 1, 0)); wc = wb.cross(wu)
    F = Matrix((wb, wu, wc)).transposed(); L = Matrix((lb, lu, lc))
    R = (F @ L).to_4x4(); ws = root['_ws']
    centre = Vector(hand)+wb*(0.22*root['_len'])-wu*(0.06*root['_len'])
    root.matrix_world = Matrix.Translation(centre) @ R @ Matrix.Diagonal((ws, ws, ws, 1.0))

def muzzle(root, on, t=0.0):
    fl = bpy.data.objects.get(root.get('flash', '')); li = bpy.data.objects.get(root.get('flashl', ''))
    if not fl: return
    k = 1.0 if on else 0.0
    if on:   # ~9 shots/s: bright on the kick, off between
        ph = (t*9) % 1.0; k = 1.0 if ph < 0.35 else 0.0
        fl.rotation_euler = (0, (t*137) % 6.28, 0)
    s = 0.38+0.3*k if k else 0.001; fl.scale = (s, s, s)
    if li: li.data.energy = 4000*k


def tracer(root, target, on, t, hit=False, seed=0):
    """Dec 10 (user: 'gun kis par chali pata chale'): a hot bullet streak flies from the muzzle to the target on every
    shot pulse (same 9/s rhythm as the muzzle flash) and an impact flash lands there. Misses scatter within ~1 unit."""
    import random
    tr = bpy.data.objects.get(root.get('tracer', ''))
    if not tr:
        me = bpy.data.meshes.new('tracer'); r = 0.045; L = 1.0
        v = [(r*math.cos(a*math.pi/3), r*math.sin(a*math.pi/3), z) for z in (0, L) for a in range(6)]
        f = [(i, (i+1) % 6, 6+(i+1) % 6, 6+i) for i in range(6)]
        me.from_pydata(v, [], f); tr = bpy.data.objects.new('tracer', me); bpy.context.scene.collection.objects.link(tr)
        m = bpy.data.materials.new('tracer_m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Emission Color'].default_value = (1.0, 0.75, 0.35, 1); b.inputs['Emission Strength'].default_value = 40
        me.materials.append(m)
        im = bpy.data.objects.new('impact', bpy.data.meshes.new('impact')); bpy.context.scene.collection.objects.link(im)
        bm = im.data; pts = [(math.sin(j*math.pi/4)*(0.5 if j % 2 else 0.18), 0, math.cos(j*math.pi/4)*(0.5 if j % 2 else 0.18)) for j in range(8)]
        bm.from_pydata([(0, 0, 0)]+pts, [], [(0, 1+j, 1+(j+1) % 8) for j in range(8)]); bm.materials.append(m)
        ld = bpy.data.lights.new('impact_l', 'POINT'); ld.color = (1, 0.7, 0.35); ld.energy = 0; li = bpy.data.objects.new('impact_l', ld); bpy.context.scene.collection.objects.link(li)
        root['tracer'] = tr.name; root['impact'] = im.name; root['impactl'] = li.name
    im = bpy.data.objects.get(root['impact']); li = bpy.data.objects.get(root['impactl'])
    def off():
        tr.hide_render = tr.hide_viewport = True; im.hide_render = im.hide_viewport = True; li.data.energy = 0
    if not on or target is None: off(); return
    ph = (t*9) % 1.0; n = int(t*9)
    fl = bpy.data.objects.get(root.get('flash', ''))
    bpy.context.view_layer.update(); m0 = (fl.matrix_world.translation.copy() if fl else root.matrix_world.translation.copy())
    rnd = random.Random(seed*31+n)
    end = Vector(target)+(Vector((0, 0, 0)) if hit else Vector((rnd.uniform(-1, 1), rnd.uniform(-0.4, 0.4), rnd.uniform(-0.6, 0.9))))
    seg = end-m0; Ltot = seg.length
    if Ltot < 0.5: off(); return
    u = ph/0.3   # the streak crosses the gap in 0.3 of a pulse (~33 ms), then the impact shows
    if u < 1.0:
        sl = min(3.5, Ltot*0.35); head = m0+seg*min(1.0, u+0.15); tail = head-seg.normalized()*sl
        tr.location = tail; tr.rotation_euler = seg.to_track_quat('Z', 'Y').to_euler(); tr.scale = (1, 1, sl)
        tr.hide_render = tr.hide_viewport = False
    else: tr.hide_render = tr.hide_viewport = True
    if 0.85 < u < 2.2:
        k = 1-abs(u-1.4)/0.8; im.location = end; im.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); s = 0.4+0.6*k
        im.scale = (s, s, s); im.hide_render = im.hide_viewport = False; li.location = end; li.data.energy = 2500*k
    else: im.hide_render = im.hide_viewport = True; li.data.energy = 0
