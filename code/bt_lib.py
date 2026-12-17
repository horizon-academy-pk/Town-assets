# bt_lib.py - Blocky Town Blender library (Blender 5.x bpy). Roblox starter rig copies + HD faces,
# accessories, procedural poses, Mixamo retarget (damped-track), HDRI world, grounds, props, fx.
import bpy, math, os, json, random
from mathutils import Vector, Matrix
AS = os.environ.get('BT_ASSETS', '/home/claude/assets')
RIG = AS + '/rigs/Roblox Starter Rigs/Rigs/Starter_Blocky_Rig.blend'
FACES = AS + '/faces/Roblox HD Faces/'
S = 2.4  # mixamo metres -> rig units

def hexc(h):
    h = h.lstrip('#'); return tuple((int(h[i:i+2], 16)/255)**2.2 for i in (0, 2, 4))

def mat(name, color, rough=0.6, metal=0, emit=None, es=3):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*(hexc(color) if isinstance(color, str) else color), 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*hexc(emit), 1); b.inputs['Emission Strength'].default_value = es
    return m

def dirty(m):  # grime blotches for zombies
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; base = b.inputs['Base Color'].default_value[:]
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.5; nz.inputs['Detail'].default_value = 8; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = 0.58; e[1].position = 0.7; e[0].color = base; e[1].color = (0.09, 0.02, 0.015, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])

FC = {}
def facemat(face):
    if face in FC: return FC[face]
    p = FACES + face + '.png'
    if not os.path.exists(p): print('missing face', face); p = FACES + 'Angry Zombie.png' if 'ombie' in face else FACES + 'Cheerful Grin.png'
    m = bpy.data.materials.new('f_' + face); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(p); b = nt.nodes['Principled BSDF']
    nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 0.8
    FC[face] = m; return m

def setup():
    FC.clear(); bpy.ops.wm.open_mainfile(filepath=RIG)
    for o in list(bpy.data.objects):
        if o.hide_render: bpy.data.objects.remove(o)
    base = bpy.data.objects['Blocky Rig']; base.hide_render = True
    for c in base.children: c.hide_render = True
    base.location = (0, 0, -500)
    return base

def attach(ch, obj, part='Head'):
    """Bone-parent obj to the bone a body part follows, keeping its world transform (update first!)."""
    bpy.context.view_layer.update(); mw = obj.matrix_world.copy(); arm = ch['arm']; p = ch['parts'][part]
    if p.parent_type == 'BONE': obj.parent = arm; obj.parent_type = 'BONE'; obj.parent_bone = p.parent_bone
    else: obj.parent = p
    bpy.context.view_layer.update(); obj.matrix_world = mw

def bone_attach(ch, obj, bone):
    bpy.context.view_layer.update(); mw = obj.matrix_world.copy(); arm = ch['arm']
    obj.parent = arm; obj.parent_type = 'BONE'; obj.parent_bone = bone; bpy.context.view_layer.update(); obj.matrix_world = mw

def _cube(sz, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = sz; o.data.materials.append(m); return o
def _cyl(r, d, loc, m, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v); o = bpy.context.object; o.data.materials.append(m); return o

# ---------------- accessories (all built at rest pose with the char at origin) ----------------
def acc_goggles(ch, a):
    objs = []; bpy.ops.mesh.primitive_torus_add(major_radius=0.64, minor_radius=0.05, location=(0, 0, 4.92)); s = bpy.context.object
    s.data.materials.append(mat('strap', '#4a2c1a')); objs.append(s)
    for x in (-0.25, 0.25):
        objs.append(_cyl(0.17, 0.16, (x, -0.64, 4.95), mat('brass', '#c8963a', 0.3, 1), (math.pi/2, 0, 0)))
        objs.append(_cyl(0.13, 0.17, (x, -0.65, 4.95), mat('lens', '#7ff0ff', 0.05, 0, '#40d0ff', 1.2), (math.pi/2, 0, 0)))
    for o in objs: attach(ch, o)
def acc_headphones(ch, a):
    m = mat('hp', a.get('hp', '#e8384f'), 0.35); objs = []
    bpy.ops.mesh.primitive_torus_add(major_radius=0.7, minor_radius=0.06, location=(0, 0, 4.45), rotation=(math.pi/2, 0, 0)); objs.append(bpy.context.object)
    for x in (-0.66, 0.66): objs.append(_cyl(0.27, 0.2, (x, 0, 4.4), m, (0, math.pi/2, 0)))
    bpy.context.view_layer.update()
    objs[0].data.materials.append(m)
    for o in objs: attach(ch, o)
def acc_cap(ch, a):
    m = mat('cap', a.get('cap', '#2a4a8a'), 0.6)
    for o in (_cube((1.3, 1.25, 0.35), (0, 0, 5.0), m), _cube((1.0, 0.6, 0.08), (0, -0.85, 4.85), m)): attach(ch, o)
def acc_keffiyeh(ch, a):
    m = mat('kf', a.get('kf', '#f2efe6'), 0.9); band = mat('agal', '#111111', 0.6)
    for o in (_cube((1.32, 1.28, 0.42), (0, 0.02, 5.02), m), _cube((1.34, 0.3, 1.25), (0, 0.55, 4.35), m)): attach(ch, o)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.06, location=(0, 0, 5.1)); o = bpy.context.object; o.data.materials.append(band); attach(ch, o)
def acc_helmet(ch, a):
    m = mat('helm', '#8a8e96', 0.25, 1); attach(ch, _cyl(0.66, 0.35, (0, 0, 4.9), m))
    bpy.ops.mesh.primitive_cone_add(radius1=0.64, depth=0.75, location=(0, 0, 5.42), vertices=16); o = bpy.context.object; o.data.materials.append(m); attach(ch, o)
def acc_beard(ch, a):
    attach(ch, _cube((0.86, 0.1, 0.2), (0, -0.62, 3.93), mat('beard', a.get('beard', '#1a1410'), 0.9)))
def acc_sword(ch, a):  # in right hand (rig Hand.L, x=-1.5)
    met = mat('blade', '#c8c8d0', 0.25, 1); gold = mat('guard', '#c8963a', 0.3, 1); piv = Vector((-1.5, -0.45, 1.8))
    parts = [_cube((0.12, 0.26, 3.2), (-1.5, -0.45, 3.55), met), _cube((0.12, 0.7, 0.12), (-1.5, -0.45, 1.95), gold), _cyl(0.07, 0.5, (-1.5, -0.45, 1.65), mat('grip', '#3a2414'))]
    R = Matrix.Rotation(math.radians(-80), 3, 'X')
    for o in parts: o.location = piv + R @ (o.location - piv); o.rotation_euler = (math.radians(-80), 0, 0); bone_attach(ch, o, 'Hand.L')
def acc_shield(ch, a):
    c = a.get('shield', '#6a3a20'); gold = mat('boss', '#c8963a', 0.3, 1); R = (0, math.radians(90), 0)
    for o in (_cyl(0.95, 0.12, (1.95, -0.1, 2.8), mat('shield', c, 0.6), R, 24), _cyl(0.25, 0.16, (2.03, -0.1, 2.8), gold, R), _cyl(0.98, 0.08, (1.97, -0.1, 2.8), gold, R, 24)):
        bone_attach(ch, o, 'Lowerarm.R')
def acc_phone(ch, a):
    o = _cube((0.36, 0.06, 0.66), (-1.6, -0.5, 2.0), mat('phone', '#111111', 0.3, 0, '#3aa0ff', 0.6)); bone_attach(ch, o, 'Hand.L')
ACC = dict(goggles=acc_goggles, headphones=acc_headphones, cap=acc_cap, keffiyeh=acc_keffiyeh, helmet=acc_helmet, beard=acc_beard, sword=acc_sword, shield=acc_shield, phone=acc_phone)

def make_char(base, name, spec, face=None, light=False):
    """spec: cast entry {skin,shirt,pants,face,acc[],grime,hp,...}. light=True drops subsurf (crowds)."""
    arm = base.copy(); arm.data = base.data.copy(); arm.name = name; arm.hide_render = False; arm.location = (0, 0, 0)
    bpy.context.scene.collection.objects.link(arm)
    cols = {'Head': spec.get('skin', '#e8b894'), 'Left Arm': spec.get('skin', '#e8b894'), 'Right Arm': spec.get('skin', '#e8b894'),
            'Torso': spec.get('shirt', '#888888'), 'Left Leg': spec.get('pants', '#333333'), 'Right Leg': spec.get('pants', '#333333')}
    parts = {}
    for c in base.children:
        n = c.copy(); n.data = c.data.copy(); n.hide_render = False; bpy.context.scene.collection.objects.link(n)
        n.parent = arm; n.parent_type = c.parent_type; n.parent_bone = c.parent_bone; n.matrix_parent_inverse = c.matrix_parent_inverse.copy()
        for md in n.modifiers:
            if md.type == 'ARMATURE': md.object = arm
            if md.type == 'SUBSURF' and light: md.show_render = False
        n.data.materials.clear(); mm = mat(name + c.name, cols.get(c.name, '#cccccc'), 0.8)
        if spec.get('grime'): dirty(mm)
        n.data.materials.append(mm); parts[c.name] = n
    ch = {'arm': arm, 'parts': parts, 'name': name}
    bpy.context.view_layer.update()
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, -0.605, 4.43), rotation=(math.pi/2, 0, 0)); d = bpy.context.object
    d.name = name + '_face'; d.data.materials.append(facemat(face or spec.get('face', 'Cheerful Grin'))); attach(ch, d); ch['face'] = d
    for a in spec.get('acc', []):
        if a in ACC: ACC[a](ch, spec)
    return ch

def set_face(ch, face): ch['face'].data.materials[0] = facemat(face)

# ---------------- procedural poses (X = forward swing; Head X<0 nods down) ----------------
BONES = ['Upperarm.L', 'Upperarm.R', 'Upperleg.L', 'Upperleg.R', 'Head', 'Uppertorso']
def pose(kind, t, ph=0):
    s_ = math.sin; P = {}
    if kind == 'idle': P = {'Upperarm.L': (0, 0, s_(t*2+ph)*0.05), 'Upperarm.R': (0, 0, -s_(t*2+ph)*0.05), 'Head': (0, 0, s_(t*1.1+ph)*0.15)}
    elif kind in ('walk', 'run', 'zwalk'):
        f = {'walk': 7, 'run': 12, 'zwalk': 4.5}[kind]; a = {'walk': 0.6, 'run': 1.0, 'zwalk': 0.45}[kind]; s = s_(t*f+ph)
        P = {'Upperleg.L': (s*a, 0, 0), 'Upperleg.R': (-s*a, 0, 0)}
        if kind == 'zwalk': P.update({'Upperarm.L': (-1.45+s_(t*3+ph)*0.08, 0, 0.05), 'Upperarm.R': (-1.5+s_(t*3+ph+1)*0.08, 0, -0.05),
                                      'Head': (-0.15, 0.3+s_(t*1.5+ph)*0.12, 0), 'Uppertorso': (0.12, s*0.08, 0)})
        else: P.update({'Upperarm.L': (-s*a, 0, 0), 'Upperarm.R': (s*a, 0, 0), 'Uppertorso': (0.15 if kind == 'run' else 0, s*0.1, 0)})
    elif kind == 'zstand': P = {'Upperarm.L': (-1.45+s_(t*3+ph)*0.06, 0, 0), 'Upperarm.R': (-1.5+s_(t*3+ph+1)*0.06, 0, 0), 'Head': (-0.15, 0.3+s_(t*1.4+ph)*0.15, 0)}
    elif kind == 'point': P = {'Upperarm.R': (-1.55, 0, 0)}
    elif kind == 'cheer': P = {'Upperarm.L': (-2.9+s_(t*12)*0.15, 0, 0), 'Upperarm.R': (-2.9+s_(t*12+1)*0.15, 0, 0)}
    elif kind == 'scared': P = {'Upperarm.L': (-2.3, 0, -0.5), 'Upperarm.R': (-2.3, 0, 0.5), 'Uppertorso': (-0.1, 0, 0), 'Head': (0.1, 0, s_(t*25)*0.05)}
    elif kind == 'sing': P = {'Upperarm.R': (-1.2, 0, 0.4), 'Upperarm.L': (-2.6+s_(t*6)*0.2, 0, -0.4), 'Head': (0.25+s_(t*5)*0.08, 0, s_(t*3)*0.1)}
    elif kind == 'dance':
        s = s_(t*9+ph); P = {'Upperarm.L': (-1.6+s*1.2, 0, 0), 'Upperarm.R': (-1.6-s*1.2, 0, 0), 'Uppertorso': (0, s*0.25, 0), 'Head': (0, 0, s*0.3),
                              'Upperleg.L': (max(0, s)*-0.6, 0, 0), 'Upperleg.R': (max(0, -s)*-0.6, 0, 0)}
    elif kind == 'freeze': P = {'Upperarm.L': (-1.45, 0, 0), 'Upperarm.R': (-1.5, 0, 0), 'Head': (0.15, 0, 0)}
    elif kind == 'sad': P = {'Head': (-0.45, 0, 0), 'Uppertorso': (0.15, 0, 0)}
    return P
def bounce(kind, t, ph=0):
    return {'walk': abs(math.cos(t*7+ph))*0.12, 'run': abs(math.cos(t*12+ph))*0.25, 'dance': abs(math.sin(t*9+ph))*0.2,
            'cheer': abs(math.sin(t*6))*0.4, 'zwalk': abs(math.cos(t*4.5+ph))*0.06}.get(kind, 0)
def apply_pose(ch, kind, t, ph=0):
    pb = ch['arm'].pose.bones; P = pose(kind, t, ph)
    for b in BONES: pb[b].rotation_mode = 'XYZ'; pb[b].rotation_euler = P.get(b, (0, 0, 0))

# ---------------- Mixamo retarget (baked joint json -> damped-track empties) ----------------
ANIM = {}
def anim(n):
    if n not in ANIM: ANIM[n] = json.load(open(f'{AS}/bk/{n}.json'))['frames']
    return ANIM[n]
def sample(n, t, loop=False):
    F = anim(n); x = t*30
    if loop: x %= len(F)-1
    x = max(0, min(len(F)-1.001, x)); i = int(x); a = x-i; A, B = F[i], F[min(i+1, len(F)-1)]
    return {k: [A[k][q]*(1-a)+B[k][q]*a for q in range(3)] for k in A if k in B}
MAP = [('Upperarm.R', 'LeftArm', 'LeftForeArm'), ('Lowerarm.R', 'LeftForeArm', 'LeftHand'), ('Hand.R', 'LeftHand', 'LeftHandMiddle1'),
       ('Upperarm.L', 'RightArm', 'RightForeArm'), ('Lowerarm.L', 'RightForeArm', 'RightHand'), ('Hand.L', 'RightHand', 'RightHandMiddle1'),
       ('Upperleg.R', 'LeftUpLeg', 'LeftLeg'), ('Lowerleg.R', 'LeftLeg', 'LeftFoot'), ('Upperleg.L', 'RightUpLeg', 'RightLeg'),
       ('Lowerleg.L', 'RightLeg', 'RightFoot'), ('Uppertorso', 'Spine2', 'Neck'), ('Head', 'Head', 'HeadTop_End')]
def rig(ch):
    if 'em' in ch: return
    em = {}
    for b, _, _ in MAP:
        e = bpy.data.objects.new(ch['name']+'_t_'+b, None); bpy.context.scene.collection.objects.link(e)
        c = ch['arm'].pose.bones[b].constraints.new('DAMPED_TRACK'); c.target = e; c.track_axis = 'TRACK_Y'; em[b] = e
    ch['em'] = em
def mute(ch, on):
    for b, _, _ in MAP:
        for c in ch['arm'].pose.bones[b].constraints: c.mute = on
def drive(ch, j, base, rz, root=True):
    """Pose the rig from mixamo joints j at world pos base, facing rz degrees (0 = -Y)."""
    rig(ch); mute(ch, False); R = Matrix.Rotation(math.radians(rz), 3, 'Z')
    for b in BONES: ch['arm'].pose.bones[b].rotation_euler = (0, 0, 0)
    d = {b: (R @ (Vector(j[q])-Vector(j[p]))).normalized() for b, p, q in MAP if p in j and q in j}
    v = Vector(j['LeftUpLeg'])-Vector(j['RightUpLeg']); yaw = math.atan2(v.y, v.x)
    fz = [1.99+d[u].z*1.0+d[l].z*0.8-0.2 for u, l in (('Upperleg.R', 'Lowerleg.R'), ('Upperleg.L', 'Lowerleg.L')) if u in d and l in d]
    off = R @ Vector((j['Hips'][0], j['Hips'][1], 0))*S if root else Vector((0, 0, 0))
    loc = Vector(base)+off; loc.z = -min(fz) if fz else 0
    ch['arm'].location = loc; ch['arm'].rotation_euler = (0, 0, math.radians(rz)+yaw)
    for b, e in ch['em'].items():
        if b in d: e.location = loc+d[b]*1000

# ---------------- world, grounds, props, fx ----------------
def world(hdr, rot=0, strength=1.0):
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    p = f'{AS}/hdr/{hdr}.exr' if hdr and not hdr.endswith(('.exr', '.hdr')) else hdr
    if p and not os.path.isabs(p) and '/' in p: p = f'{AS}/{p}'   # e.g. "4k/hdri/blaubeuren_night.hdr" from the Kaggle 4K pack
    if p and not os.path.exists(p) and hdr and '/' not in hdr:   # GPU pack keeps 4K versions of the same names
        for alt in (f'{AS}/4k/hdri/{hdr}.hdr', f'{AS}/4k/hdri/{hdr}.exr'):
            if os.path.exists(alt): p = alt; break
    if GPU and hdr and '/' not in hdr:
        for alt in (f'{AS}/4k/hdri/{hdr}.hdr', f'{AS}/4k/hdri/{hdr}.exr'):
            if os.path.exists(alt): p = alt; break
    if p and os.path.exists(p):
        e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(p)
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
        nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], bg.inputs[0])
    else: bg.inputs[0].default_value = (0.4, 0.55, 0.8, 1)
    bg.inputs[1].default_value = strength

def ground(kind='asphalt'):
    if kind == 'none': return
    bpy.ops.mesh.primitive_plane_add(size=400); g = bpy.context.object; m = bpy.data.materials.new('gr'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']
    col = {'asphalt': ('#050506', '#121110', 0.3, 0.6), 'sand': ('#b88a58', '#e0bc86', 0.85, 0.98), 'grass': ('#2a4a1a', '#4a6a2a', 0.8, 0.95), 'concrete': ('#3a3a3c', '#6a6a6a', 0.6, 0.9)}[kind]
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6; nz.inputs['Detail'].default_value = 10
    L.new(tc.outputs['Object'], nz.inputs['Vector']); cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (*hexc(col[0]), 1); cr.color_ramp.elements[1].color = (*hexc(col[1]), 1)
    L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], b.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = col[2]; rr.inputs['To Max'].default_value = col[3]
    L.new(nz.outputs['Fac'], rr.inputs[0]); L.new(rr.outputs[0], b.inputs['Roughness']); g.data.materials.append(m)

def lights(look):
    """look: horror (cold sun + blue rim + red accent) | day | sunset | night"""
    cfg = {'horror': (1.6, (0.6, 0.75, 1.0)), 'day': (4.0, (1, 0.95, 0.88)), 'sunset': (2.5, (1, 0.5, 0.25)), 'night': (0.6, (0.5, 0.6, 1))}.get(look, (3, (1, 1, 1)))
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(40), 0, math.radians(30))); sun = bpy.context.object
    sun.data.energy = cfg[0]; sun.data.color = cfg[1]; sun.data.angle = 0.05
    try: sun.data.shadow_maximum_resolution = 0.03  # 2x faster in big sets
    except Exception: pass
    if look in ('horror', 'night'):
        bpy.ops.object.light_add(type='AREA', location=(0, 9, 7)); r = bpy.context.object; r.data.energy = 1800; r.data.size = 6
        r.data.color = (0.5, 0.8, 1.0); r.rotation_euler = (math.radians(-60), 0, 0); r.data.use_shadow = False
        bpy.ops.object.light_add(type='POINT', location=(-5, 2, 3)); p = bpy.context.object; p.data.energy = 500; p.data.color = (1, 0.15, 0.1); p.data.use_shadow = False; p.data.specular_factor = 0.25

def glb(path, loc, s=1, rz=0, recolor=None):
    if not os.path.isabs(path): path = f'{AS}/glb/{path}'
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = list(set(bpy.data.objects)-before)
    for r in [o for o in new if o.parent is None]:
        r.rotation_mode = 'XYZ'; r.location = loc; r.scale = (s, s, s); r.rotation_euler = (0, 0, math.radians(rz))
    if recolor:
        for o in new:
            if o.type == 'MESH':
                for ms in o.material_slots:
                    k = ms.material.name.split('.')[0]
                    if k in recolor: m = ms.material.copy(); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*hexc(recolor[k]), 1); ms.material = m
    return new

def speakers(y=3, x=4.5):
    for sx in (-x, x):
        _cube((1.6, 1.4, 2.6), (sx, y, 1.3), mat('spk', '#1a1a20', 0.4))
        for z, r in ((0.8, 0.5), (1.9, 0.32)): _cyl(r, 0.1, (sx, y-0.72, z), mat('cone', '#30ff9a', 0.3, 0, '#20ff80', 3), (math.pi/2, 0, 0))
    for px, c in ((-3, (1, 0.2, 0.6)), (3, (0.2, 0.6, 1)), (0, (1, 0.8, 0.2))):
        bpy.ops.object.light_add(type='POINT', location=(px, 1, 5)); l = bpy.context.object; l.data.energy = 900; l.data.color = c; l.data.use_shadow = False

def sparks(t0, pos, t, life=0.35):
    """call every frame; spawns temporary spark objects named 'fx_' (delete with clear_fx)."""
    k = t-t0
    if k < 0 or k > life: return
    rnd = random.Random(int(t0*1000)); m = mat('fx_spk', '#ffd070', 0.3, 0, '#ffb030', 8)
    for i in range(14):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1.2))).normalized()*rnd.uniform(3, 7)
        p = Vector(pos)+d*k+Vector((0, 0, -4.9*k*k))
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.07*(1-k/life)+0.02, location=p, subdivisions=1); o = bpy.context.object; o.name = 'fx_s'; o.data.materials.append(m)
    bpy.ops.object.light_add(type='POINT', location=pos); l = bpy.context.object; l.name = 'fx_l'; l.data.energy = 4000*(1-k/life); l.data.color = (1, 0.7, 0.3)
def clear_fx():
    for o in [o for o in bpy.data.objects if o.name.startswith('fx_')]: bpy.data.objects.remove(o)

GPU = bool(os.environ.get('BT_GPU'))   # final render on Kaggle: Cycles + GPU at full size (see kaggle/town_render.py)
_DEV = []
def cycles_gpu(s, js):
    """Cycles on the GPU named by BT_GPU_ID (one process per GPU), OptiX if it is there, else CUDA, else CPU."""
    s.render.engine = 'CYCLES'; c = s.cycles; pr = bpy.context.preferences.addons['cycles'].preferences
    kind = None
    for k in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = k; pr.refresh_devices()
            if [d for d in pr.devices if d.type == k]: kind = k; break
        except Exception: pass
    gid = os.environ.get('BT_GPU_ID')
    if kind:
        gpus = [d for d in pr.devices if d.type == kind]
        for d in pr.devices: d.use = False
        for i, d in enumerate(gpus): d.use = gid is None or str(i) == gid
        c.device = 'GPU'
    if not _DEV: _DEV.append(kind); print('cycles device', kind, 'gpu id', gid, [d.name for d in pr.devices if d.use], flush=True)
    c.samples = js.get('gpuSamples', 48); c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
    c.use_denoising = True
    try: c.denoiser = 'OPENIMAGEDENOISE'   # OptiX denoiser needs /usr/share/nvidia/nvoptix.bin, missing on Kaggle; OIDN runs on the GPU too
    except Exception: pass
    try: c.denoising_use_gpu = True
    except Exception: pass
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6; c.volume_bounces = 0; c.transparent_max_bounces = 8
    c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 1.0; c.sample_clamp_indirect = 8
    for k, v in (js.get('bounces') or {}).items(): setattr(c, k+'_bounces' if k != 'max' else 'max_bounces', v)   # water/glass stories need more (tiny01: black blotches in the tap stream)
    c.volume_step_rate = 4; c.volume_max_steps = 96; c.use_fast_gi = False
    s.render.use_persistent_data = True
_WBC = {}
def wb_colors():
    """WORKBENCH animatic: give every material its real colour (Principled base colour, or the mean of the
    image feeding it) and make that image the active node, so the preview is not a grey clay world."""
    import numpy as np
    w = bpy.context.scene.world
    if w: w.color = (0.42, 0.62, 0.9)   # sky blue instead of grey
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree: continue
        nt = m.node_tree; bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf: continue
        inp = bsdf.inputs['Base Color']; col = None
        if inp.is_linked:
            src = inp.links[0].from_node; seen = 0
            while src and src.type != 'TEX_IMAGE' and seen < 6:
                ins = [i for i in src.inputs if i.is_linked]; src = ins[0].links[0].from_node if ins else None; seen += 1
            if src is not None and src.type == 'TEX_IMAGE' and src.image:
                nt.nodes.active = src; im = src.image
                if im.name not in _WBC:
                    try:
                        w, h = im.size; px = np.empty(w*h*4, np.float32); im.pixels.foreach_get(px) if w*h <= 4096*4096 else None
                        _WBC[im.name] = tuple(px.reshape(-1, 4)[::97, :3].mean(0)) + (1,) if w*h <= 4096*4096 else None
                    except Exception: _WBC[im.name] = None
                col = _WBC[im.name]
            elif src is not None and src.type == 'RGB': col = tuple(src.outputs[0].default_value)
        else: col = tuple(inp.default_value)
        if col: m.diffuse_color = col
def render_setup(js):
    s = bpy.context.scene
    if GPU: cycles_gpu(s, js)
    elif os.environ.get('BT_ENGINE') == 'WORKBENCH':   # fast acting preview (motion + faces, no lighting)
        s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'
        sh.show_shadows = True; sh.show_cavity = False; s.display.render_aa = 'FXAA'
    else: s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = js.get('samples', 4)
    sz = os.environ.get('BT_SIZE')   # e.g. 1080x1920 for the final GPU render
    s.render.resolution_x, s.render.resolution_y = [int(v) for v in sz.split('x')] if sz else js.get('size', [540, 960])
    land = str(js.get('aspect', '9:16')).replace(' ', '') in ('16:9', 'landscape', 'wide')   # Dec 16: 16:9 videos on request
    if land != (s.render.resolution_x > s.render.resolution_y):   # job/env sizes are written portrait: swap for 16:9
        s.render.resolution_x, s.render.resolution_y = s.render.resolution_y, s.render.resolution_x
    s.render.resolution_percentage = 100
    if os.environ.get('BT_EXT') == 'jpg': s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    for k, v in (('shadow_ray_count', 1), ('shadow_step_count', 2), ('use_raytracing', False), ('shadow_resolution_scale', 0.5)):
        if GPU: break
        try: setattr(s.eevee, k, v)
        except Exception: pass
    bpy.ops.object.camera_add(); C = bpy.context.object; s.camera = C; C.data.sensor_width = 24
    C.data.dof.use_dof = True; C.data.dof.aperture_fstop = 2.8
    bpy.ops.object.light_add(type='SPOT', location=(0, 0, 0)); f = bpy.context.object; f.data.energy = js.get('fill', 250)*1.8; f.data.spot_size = 0.55; f.data.spot_blend = 0.7; f.data.shadow_soft_size = 1.5  # narrow cone: lights faces, not the ground in front of the lens
    f.data.color = (1, 0.95, 0.9); f.data.use_shadow = False; f.data.specular_factor = 0.0; f.parent = C; f.location = (0.6, 1.2, 0)  # camera fill keeps faces readable
    return C
def aim(C, p, l): C.location = p; C.rotation_euler = (Vector(l)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()

# ---------------- signature props for the "Rule Town" format ----------------
def _text_png(lines, path, w=1024, h=768, bg=(236, 222, 190), fg=(40, 24, 16), num=None):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); F = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
    for i in range(0, h, 9): d.line([(0, i), (w, i+ (i % 3))], fill=(bg[0]-12, bg[1]-12, bg[2]-14))  # paper grain
    y = 40
    if num: f = ImageFont.truetype(F, 120); d.text((w/2, y), num, font=f, fill=(150, 20, 20), anchor='mt'); y += 170
    for ln in lines:
        size = 92 if len(ln) < 16 else 70; f = ImageFont.truetype(F, size)
        d.text((w/2, y), ln, font=f, fill=fg, anchor='mt'); y += size*1.25
    im.save(path); return path
def rule_board(text, num='RULE #01', loc=(3, 2, 0), rz=-20, s=1.0):
    """Wooden town notice board with the episode's rule nailed on it (hero object of every episode)."""
    wood = mat('rb_wood', '#5a3a22', 0.85); dark = mat('rb_dark', '#2e1d12', 0.9); iron = mat('rb_iron', '#3a3a3e', 0.4, 1)
    objs = [_cyl(0.18, 6.5, (-2.2, 0, 3.25), wood, v=8), _cyl(0.18, 6.5, (2.2, 0, 3.25), wood, v=8), _cube((5.2, 0.35, 3.6), (0, 0, 4.2), dark),
            _cube((5.6, 0.5, 0.35), (0, 0, 6.15), wood), _cube((5.6, 0.5, 0.25), (0, 0, 2.3), wood)]
    p = _text_png([w for w in text.split('|')], f'/tmp/rule_{abs(hash(text))}.png', num=num)
    m = bpy.data.materials.new('rb_paper'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p)
    nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.2, 4.2), rotation=(math.pi/2, 0, 0)); pp = bpy.context.object; pp.scale = (4.4, 3.2, 1); pp.data.materials.append(m)
    bpy.ops.object.mode_set(mode='OBJECT'); objs.append(pp)
    for x in (-2.0, 2.0):
        for z in (2.75, 5.65): objs.append(_cyl(0.07, 0.1, (x, -0.24, z), iron, (math.pi/2, 0, 0), 8))
    bpy.ops.object.light_add(type='SPOT', location=(0, -3, 8)); L = bpy.context.object; L.data.energy = 900; L.data.spot_size = 0.9; L.data.color = (1, 0.85, 0.6)
    L.rotation_euler = (math.radians(35), 0, 0); objs.append(L)
    root = bpy.data.objects.new('rule_board', None); bpy.context.scene.collection.objects.link(root)
    for o in objs: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rz)); root.scale = (s, s, s); return root
WATCHER = {'skin': '#0c0c10', 'shirt': '#141418', 'pants': '#0e0e12', 'face': 'Classic Scared Noob', 'acc': ['hood']}
def acc_hood(ch, a):
    m = mat('hood', '#121216', 0.95)
    for o in (_cube((1.4, 1.3, 1.4), (0, 0.12, 4.6), m), _cube((1.5, 0.4, 2.0), (0, 0.55, 3.8), m)): attach(ch, o)
    e = mat('eyes', '#000000', 0.5, 0, '#ffd23a', 6)
    for x in (-0.22, 0.22): attach(ch, _cube((0.16, 0.05, 0.07), (x, -0.62, 4.5), e))
    ch['face'].hide_render = True
ACC['hood'] = acc_hood

# ---------------- Hollowmere 3D town set (bt_city.py builds it) ----------------
LAMP_E = 1400   # street lamp energy at night (brightness rule: faces and street always readable)
def city(look='horror', name='hollowmere', fog=None):
    """Append the coded town. Night looks: lit windows, street lamps, signs glow, dark sky with stars, fog."""
    p = f'{AS}/sets/{name}.blend'
    with bpy.data.libraries.load(p, link=False) as (src, dst): dst.collections = ['City']
    c = dst.collections[0]; bpy.context.scene.collection.children.link(c)
    night = look in ('horror', 'night')
    for m in bpy.data.materials:
        b = m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
        if not b: continue
        if m.name.startswith('win_'): b.inputs['Emission Strength'].default_value = (2.2 if night else 0.0) if 'ffd7a0' not in m.name else (3.0 if night else 0.4)
        if m.get('sign'): b.inputs['Emission Strength'].default_value = 1.6 if night else 0.15
    for o in c.objects:
        if o.type == 'LIGHT' and o.name.startswith('lamp_'): o.data.energy = LAMP_E if night else 0
    sky(look)
    f = fog if fog is not None else {'horror': 0.0022, 'night': 0.0016, 'day': 0.0003, 'sunset': 0.0006}.get(look, 0.0)
    if f: world_fog(f, (0.3, 0.36, 0.48) if night else (0.9, 0.85, 0.8))
    return c

def sky(look='horror'):
    """Night sky: dark blue gradient + stars + moon glow, no HDRI blur."""
    s = bpy.context.scene; w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links; bg = N['Background']
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
    if look in ('day', 'sunset'):
        cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = 0.5; e[1].position = 0.8
        e[0].color = (0.55, 0.72, 0.98, 1) if look == 'day' else (1.0, 0.55, 0.3, 1); e[1].color = (0.18, 0.38, 0.85, 1) if look == 'day' else (0.25, 0.2, 0.45, 1)
        L.new(sp.outputs['Z'], cr.inputs[0]); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nz.inputs['Detail'].default_value = 8
        L.new(tc.outputs['Generated'], nz.inputs['Vector']); cl = N.new('ShaderNodeMapRange'); cl.inputs['From Min'].default_value = 0.55; cl.inputs['From Max'].default_value = 0.75
        L.new(nz.outputs['Fac'], cl.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cl.outputs[0], mx.inputs['Factor'])
        L.new(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (1, 1, 1, 1) if look == 'day' else (1, 0.75, 0.6, 1)
        L.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0 if look == 'day' else 0.8; return
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = 0.5; e[1].position = 0.85
    e[0].color = (0.035, 0.045, 0.07, 1) if look == 'horror' else (0.03, 0.04, 0.09, 1); e[1].color = (0.004, 0.006, 0.014, 1); L.new(sp.outputs['Z'], cr.inputs[0])
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 420; L.new(tc.outputs['Generated'], vo.inputs['Vector'])
    st = N.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = 0.03; st.inputs['From Max'].default_value = 0.0; st.inputs['To Max'].default_value = 0.6
    L.new(vo.outputs['Distance'], st.inputs[0]); ad = N.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs['Factor'].default_value = 1
    L.new(cr.outputs[0], ad.inputs[6]); L.new(st.outputs[0], ad.inputs[7]); L.new(ad.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    bpy.ops.mesh.primitive_uv_sphere_add(radius=14, location=(-160, 420, 230)); mo = bpy.context.object
    mo.data.materials.append(mat('moon', '#e8eef8', 0.9, 0, '#dfe8ff', 6))

def world_fog(density, col):
    """fog as a big volume box around the street (a world volume blacks out the sun in Blender 5 EEVEE)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 60, 40)); o = bpy.context.object; o.name = 'fogbox'; o.scale = (500, 500, 82)
    m = bpy.data.materials.new('fog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = density; v.inputs['Color'].default_value = (*col, 1); v.inputs['Anisotropy'].default_value = 0.4
    nt.links.new(v.outputs[0], nt.nodes['Material Output'].inputs['Volume']); o.data.materials.append(m)
    e = bpy.context.scene.eevee
    for k, val in (('use_volumetric_shadows', False), ('volumetric_end', 260.0), ('volumetric_samples', 48), ('volumetric_tile_size', '4')):
        try: setattr(e, k, val)
        except Exception as ex: print('fog opt', k, ex)

# ---------------- v2: acting poses, breathing, new accessories, FX ----------------
_pose_v1 = pose
def pose(kind, t, ph=0):
    s_ = math.sin; P = None
    if kind == 'laugh':      # bent over, belly shaking, head thrown back in beats
        k = s_(t*22+ph); P = {'Uppertorso': (-0.1+k*0.05, 0, 0), 'Head': (0.35+k*0.08, 0, 0), 'Upperarm.L': (-0.6, 0, 0.5+k*0.05), 'Upperarm.R': (-0.6, 0, -0.5-k*0.05)}
    elif kind == 'talk':     # hand gestures on a slow loop
        a = s_(t*3.2+ph); b = s_(t*2.1+ph+1); P = {'Upperarm.R': (-0.9-0.5*max(0, a), 0, 0.25), 'Upperarm.L': (-0.3-0.4*max(0, b), 0, -0.15), 'Head': (s_(t*2.5)*0.06, 0, s_(t*1.3)*0.15)}
    elif kind == 'lookaround':
        P = {'Head': (0, s_(t*1.6+ph)*0.8, 0), 'Uppertorso': (0, s_(t*1.6+ph)*0.15, 0), 'Upperarm.L': (-0.15, 0, 0.1), 'Upperarm.R': (-0.15, 0, -0.1)}
    elif kind == 'cower':    # arms over head
        P = {'Upperarm.L': (-2.6, 0, -0.7), 'Upperarm.R': (-2.6, 0, 0.7), 'Uppertorso': (0.35, 0, 0), 'Head': (0.3, 0, s_(t*30)*0.04)}
    elif kind == 'holdbreath':  # hands over mouth, cheeks puffed (pair with face "Hold It In")
        P = {'Upperarm.L': (-2.0, 0, -0.55), 'Upperarm.R': (-2.0, 0, 0.55), 'Head': (0.05, 0, s_(t*14)*0.03)}
    elif kind == 'shrug':
        P = {'Upperarm.L': (-0.4, 0, 0.6), 'Upperarm.R': (-0.4, 0, -0.6), 'Head': (0, 0.2, 0)}
    elif kind == 'zlaugh':   # zombie laughing: arms out, head bobbing
        k = s_(t*16+ph); P = {'Upperarm.L': (-1.3, 0, 0.1), 'Upperarm.R': (-1.3, 0, -0.1), 'Uppertorso': (-0.05+k*0.06, 0, 0), 'Head': (0.3+k*0.12, 0.2, 0)}
    elif kind == 'zstand2':  # one arm dangling (zombie variety)
        P = {'Upperarm.L': (-1.45+s_(t*3+ph)*0.06, 0, 0), 'Upperarm.R': (0.1, 0, -0.15+s_(t*2+ph)*0.05), 'Head': (-0.2, 0.45, 0), 'Uppertorso': (0.08, 0.1, 0)}
    if P is None: P = dict(_pose_v1(kind, t, ph))
    br = s_(t*2.4+ph)*0.025                       # breathing on every pose
    ut = P.get('Uppertorso', (0, 0, 0)); P['Uppertorso'] = (ut[0]+br, ut[1], ut[2])
    return P
def bounce(kind, t, ph=0, _b=bounce):
    if kind == 'laugh': return abs(math.sin(t*11+ph))*0.12
    if kind == 'zlaugh': return abs(math.sin(t*8+ph))*0.08
    if kind == 'cower': return -0.25
    return _b(kind, t, ph)

def acc_bow(ch, a):
    m = mat('bow', a.get('bowc', '#e0306a'), 0.45)
    for o in (_cube((0.42, 0.22, 0.32), (0.32, 0.1, 5.18), m, (0, 0.5, 0)), _cube((0.42, 0.22, 0.32), (0.78, 0.1, 5.18), m, (0, -0.5, 0)), _cube((0.18, 0.24, 0.2), (0.55, 0.1, 5.18), m)): attach(ch, o)
def acc_tophat(ch, a):
    m = mat('tophat', '#141418', 0.5); band = mat('hatband', '#8a1a1a', 0.5)
    attach(ch, _cyl(0.95, 0.08, (0, 0, 4.95), m, v=20)); attach(ch, _cyl(0.55, 1.3, (0, 0, 5.62), m, v=20)); attach(ch, _cyl(0.57, 0.22, (0, 0, 5.12), band, v=20))
def acc_apron(ch, a):
    attach(ch, _cube((1.7, 0.08, 2.3), (0, -0.53, 2.0), mat('apron', a.get('apronc', '#e8e2d4'), 0.8)), 'Torso')
def acc_eyeglow(ch, a):
    e = mat('zeyes', '#000000', 0.5, 0, a.get('eyec', '#c8ff60'), 5)
    for x in (-0.24, 0.24): attach(ch, _cube((0.14, 0.04, 0.08), (x, -0.63, 4.58), e))
def acc_torn(ch, a):  # ripped shirt flaps
    m = mat('torn', a.get('shirt', '#5a5048'), 0.9)
    for x, z, r in ((-0.6, 1.2, 0.4), (0.5, 1.05, -0.5), (0.1, 1.15, 0.2)): attach(ch, _cube((0.35, 0.08, 0.5), (x, -0.52, z), m, (0, r, 0)), 'Torso')
ACC.update(bow=acc_bow, tophat=acc_tophat, apron=acc_apron, eyeglow=acc_eyeglow, torn=acc_torn)

def lamp_state(on_frac, t=0, flicker=False):
    """street lamps / windows: on_frac 1 = all on, 0 = all off; lamps switch off in order of distance along +Y."""
    lamps = sorted([o for o in bpy.data.objects if o.type == 'LIGHT' and o.name.startswith('lamp_')], key=lambda o: o.location.y)
    n = len(lamps); cut = int(round(n*on_frac))
    for i, o in enumerate(lamps):
        e = LAMP_E if i < cut else 0
        if flicker and e and random.Random(int(t*12)*31+i).random() < 0.35: e = 60
        o.data.energy = e
    g = bpy.data.materials.get('lampglow')
    if g: g.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 6*on_frac*(0.3 if flicker and random.Random(int(t*12)).random() < 0.35 else 1)
    for m in bpy.data.materials:
        if m.name.startswith('win_') and m.node_tree: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.2*max(0, on_frac*1.2-0.2)

def dust(cam_loc, t, n=40, seed=3):
    """floating dust specks in front of the camera (fx_ objects, cleared every frame)."""
    rnd = random.Random(seed); m = mat('fx_dust', '#ffffff', 0.5, 0, '#ffe8c8', 2.5)
    for i in range(n):
        p = Vector((rnd.uniform(-4, 4), rnd.uniform(2, 12), rnd.uniform(0.5, 7))); p.z += math.sin(t*0.6+i)*0.4; p.x += math.sin(t*0.4+i*1.7)*0.5
        bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(0.012, 0.03), location=Vector(cam_loc)+p, subdivisions=1); o = bpy.context.object; o.name = 'fx_d'; o.data.materials.append(m)

# ================= MAFIA EXTENSION (Rule #04) =================
def acc_fedora(ch, a):
    m = mat('fedora', a.get('hatc', '#08080a'), 0.8); band = mat('fband', a.get('bandc', '#5a0e0e'), 0.5)
    attach(ch, _cyl(1.08, 0.06, (0, 0, 4.97), m, v=24)); attach(ch, _cyl(0.66, 0.5, (0, 0, 5.24), m, v=24)); attach(ch, _cyl(0.675, 0.14, (0, 0, 5.07), band, v=24))
def acc_shades(ch, a):
    g = mat('shades', '#050505', 0.05, 0.6)
    for x in (-0.25, 0.25): attach(ch, _cube((0.36, 0.06, 0.2), (x, -0.64, 4.6), g))
    attach(ch, _cube((0.9, 0.05, 0.05), (0, -0.64, 4.66), g))
def acc_tie(ch, a):
    attach(ch, _cube((0.55, 0.06, 2.0), (0, -0.53, 2.6), mat('shirtw', '#d8d4cc', 0.7)), 'Torso')
    attach(ch, _cube((0.22, 0.08, 1.6), (0, -0.56, 2.75), mat('tie', a.get('tiec', '#8a0e0e'), 0.5)), 'Torso')
def acc_ring(ch, a):
    o = _cube((0.22, 0.22, 0.12), (-1.5, -0.32, 1.6), mat('gold', '#d8a840', 0.2, 1)); bone_attach(ch, o, 'Hand.L')
def acc_gun(ch, a):
    gm = mat('gunm', '#16161a', 0.3, 0.9)
    parts = [_cube((0.2, 0.28, 0.5), (-1.5, -0.3, 1.75), gm), _cube((0.18, 0.22, 1.0), (-1.5, -0.42, 1.35), gm)]
    for o in parts: bone_attach(ch, o, 'Hand.L')
    tip = bpy.data.objects.new(ch['name']+'_tip', None); bpy.context.scene.collection.objects.link(tip); tip.location = (-1.5, -0.42, 0.75); bone_attach(ch, tip, 'Hand.L'); ch['tip'] = tip
ACC.update(fedora=acc_fedora, shades=acc_shades, tie=acc_tie, ring=acc_ring, gun=acc_gun)

_pose_prev = pose
def pose(kind, t, ph=0):
    s_ = math.sin
    if kind == 'aim':   P = {'Upperarm.L': (-1.55+s_(t*2+ph)*0.02, 0, 0.05), 'Head': (0.05, 0, 0), 'Uppertorso': (0, 0.05, 0)}
    elif kind == 'shoot':  # recoil kicks
        k = max(0, s_(t*9+ph))**8; P = {'Upperarm.L': (-1.55-k*0.35, 0, 0.05), 'Head': (0.05, 0, 0)}
    elif kind == 'stand':  P = {'Upperarm.L': (0.05, 0, 0.08), 'Upperarm.R': (0.05, 0, -0.08), 'Head': (0, 0, s_(t*0.7+ph)*0.06)}
    elif kind == 'knock':  P = {'Upperarm.L': (-1.4+max(0, s_(t*14))*0.35, 0, 0)}
    elif kind == 'hatoff': u = min(1, t/0.8); P = {'Upperarm.L': (-2.6*u, 0, 0.3*u), 'Head': (-0.3*u, 0, 0)}
    elif kind == 'clean': P = {'Upperarm.L': (-0.9, 0, 0.3+s_(t*6)*0.35), 'Head': (-0.25, 0, 0)}
    else: return _pose_prev(kind, t, ph)
    br = s_(t*2.4+ph)*0.025; ut = P.get('Uppertorso', (0, 0, 0)); P['Uppertorso'] = (ut[0]+br, ut[1], ut[2]); return P

def black_car(x, y, rz=0, col='#0b0b0e', lights=False):
    body = mat('bcar', col, 0.18, 0.7); gl = mat('bglass', '#05070a', 0.03, 0.9); ty = mat('btyre', '#0a0a0a', 0.9); ch = mat('chrome', '#c8c8cc', 0.15, 1)
    hl = mat('hlamp', '#ffffff', 0.2, 0, '#fff2c8', 12 if lights else 0.2)
    objs = [_cube((3.0, 7.0, 1.4), (0, 0, 1.25), body), _cube((2.7, 3.6, 1.2), (0, 0.6, 2.5), body), _cube((2.75, 3.3, 1.0), (0, 0.6, 2.5), gl),
            _cube((3.05, 0.15, 0.3), (0, -3.55, 0.85), ch), _cube((0.6, 0.1, 0.35), (-1.0, -3.52, 1.45), hl), _cube((0.6, 0.1, 0.35), (1.0, -3.52, 1.45), hl)]
    for wx in (-1.45, 1.45):
        for wy in (-2.3, 2.3): objs.append(_cyl(0.65, 0.5, (wx, wy, 0.65), ty, (0, math.pi/2, 0)))
    root = bpy.data.objects.new('bcar', None); bpy.context.scene.collection.objects.link(root)
    for o in objs: o.parent = root
    if lights:
        for lx in (-1.0, 1.0):
            bpy.ops.object.light_add(type='SPOT', location=(lx, -3.7, 1.45)); L = bpy.context.object; L.data.energy = 2500; L.data.spot_size = 0.9; L.rotation_euler = (math.radians(95), 0, 0); L.parent = root
    root.location = (x, y, 0); root.rotation_euler = (0, 0, math.radians(rz)); return root

def envelope_prop(x, y, z=0.02, rz=0, red=True, s=1.0):
    from PIL import Image, ImageDraw, ImageFont
    p = '/tmp/env_max.png'
    if not os.path.exists(p):
        im = Image.new('RGB', (512, 320), (214, 196, 160)); d = ImageDraw.Draw(im); F = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
        d.polygon([(0, 0), (256, 170), (512, 0)], fill=(196, 176, 138)); d.text((256, 230), 'MAX', font=ImageFont.truetype(F, 90), fill=(170, 10, 10), anchor='mm'); im.save(p)
    m = bpy.data.materials.new('envm'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p)
    b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.85
    if red: b.inputs['Emission Color'].default_value = (1, 0.9, 0.8, 1); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.35
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (1.3*s, 0.8*s, 1); o.rotation_euler = (0, 0, math.radians(rz)); o.data.materials.append(m)
    bpy.ops.object.light_add(type='SPOT', location=(x, y-1, 5)); L = bpy.context.object; L.data.energy = 300; L.data.spot_size = 0.5; L.data.color = (1, 0.8, 0.6); L.rotation_euler = (math.radians(12), 0, 0)
    return o

def muzzle(ch, t, times, life=0.09):
    tip = ch.get('tip')
    if not tip: return False
    for t0 in times:
        k = t-t0
        if 0 <= k < life:
            bpy.context.view_layer.update(); p = tip.matrix_world.translation.copy()
            m = mat('fx_mz', '#ffd080', 0.3, 0, '#ffb040', 40)
            bpy.ops.mesh.primitive_ico_sphere_add(radius=0.45, location=p, subdivisions=1); o = bpy.context.object; o.name = 'fx_mz'; o.data.materials.append(m); o.scale = (0.6, 1.6, 0.6)
            bpy.ops.object.light_add(type='POINT', location=p); l = bpy.context.object; l.name = 'fx_ml'; l.data.energy = 9000; l.data.color = (1, 0.65, 0.3); l.data.use_shadow = False
            return True
    return False
