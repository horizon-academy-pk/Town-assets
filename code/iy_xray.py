# iy_xray.py - the "Inside You" signature: a real anatomy set (Z-Anatomy / BodyParts3D, CC BY-SA) fitted inside an
# iy_human character and bone-parented so it moves with him, plus x-ray materials driven by scene["xray"] (0 = normal, 1 = glass body).
import bpy, re
from mathutils import Vector, Matrix

LIMB = re.compile(r'humer|radius|ulna|carp|metacarp|phalan|scaphoid|lunate|triquetr|pisiform|trapez|capitate|hamate|sesamoid|'
                  r'femur|patella|tibia|fibula|tars|talus|calcane|navicular|cuneiform|cuboid', re.I)
SIDE = lambda n: 'Left' if n.endswith('.l') or ' left ' in n.lower() else ('Right' if n.endswith('.r') or ' right ' in n.lower() else None)

def _attr(nt, name):
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_type = 'VIEW_LAYER'; a.attribute_name = name; return a.outputs['Fac']

def xray_material(mat, kind='skin', tint=(0.35, 0.75, 1.0)):
    """wraps the material: mix(original, x-ray) by scene['xray']. kind skin = glass with a glowing rim; cloth/hair = vanish."""
    if mat.get('iy_xray'): return
    nt = mat.node_tree; N = nt.nodes; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    src = out.inputs['Surface'].links[0].from_socket
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6
    nt.links.new(lw.outputs['Facing'], pw.inputs[0])
    tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*tint, 1); em.inputs['Strength'].default_value = 2.2 if kind == 'skin' else 0.6
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.15
    rim = N.new('ShaderNodeMath'); rim.operation = 'MULTIPLY'; nt.links.new(pw.outputs[0], rim.inputs[0])
    rim.inputs[1].default_value = 0.85 if kind == 'skin' else 0.25
    m1 = N.new('ShaderNodeMixShader'); nt.links.new(rim.outputs[0], m1.inputs['Fac']); nt.links.new(tr.outputs[0], m1.inputs[1]); nt.links.new(em.outputs[0], m1.inputs[2])
    m2 = N.new('ShaderNodeMixShader'); m2.inputs['Fac'].default_value = 0.06 if kind == 'skin' else 0.0
    nt.links.new(m1.outputs[0], m2.inputs[1]); nt.links.new(gl.outputs[0], m2.inputs[2])
    mx = N.new('ShaderNodeMixShader'); nt.links.new(_attr(nt, 'xray'), mx.inputs['Fac'])
    nt.links.new(src, mx.inputs[1]); nt.links.new(m2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    try: mat.surface_render_method = 'DITHERED'
    except Exception: pass
    mat['iy_xray'] = 1

ORGAN_COL = {'stomach': (0.78, 0.2, 0.22), 'oesophag': (0.75, 0.2, 0.22), 'duoden': (0.8, 0.32, 0.25), 'jejun': (0.85, 0.38, 0.32),
             'ileum': (0.85, 0.38, 0.32), 'colon': (0.7, 0.32, 0.22), 'caecum': (0.78, 0.48, 0.4), 'rectum': (0.75, 0.42, 0.38),
             'liver': (0.45, 0.12, 0.1), 'gall': (0.3, 0.45, 0.15), 'pancrea': (0.9, 0.7, 0.5), 'spleen': (0.4, 0.08, 0.15),
             'lung': (0.85, 0.5, 0.55), 'bronch': (0.9, 0.75, 0.7), 'trachea': (0.9, 0.75, 0.7), 'heart': (0.6, 0.08, 0.08),
             'atri': (0.6, 0.08, 0.08), 'ventric': (0.6, 0.08, 0.08), 'aort': (0.75, 0.1, 0.1), 'vena': (0.2, 0.2, 0.6),
             'tongue': (0.8, 0.35, 0.38), 'pharyn': (0.8, 0.4, 0.4), 'bladder': (0.85, 0.7, 0.5)}

def anat_material(name, col, kind):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = 0.42 if kind == 'bone' else 0.28
    b.inputs['Subsurface Weight'].default_value = 0.25; b.inputs['Subsurface Scale'].default_value = 0.01
    b.inputs['Subsurface Radius'].default_value = (1.0, 0.4, 0.3)
    b.inputs['Coat Weight'].default_value = 0.0 if kind == 'bone' else 0.5
    if kind == 'bone':   # bones turn ghostly (scene['bones'] 0..1) so the organs behind them read
        nt = m.node_tree; N = nt.nodes; out = N['Material Output']
        tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.75, 0.88, 1.0, 1); em.inputs['Strength'].default_value = 0.18
        ad = N.new('ShaderNodeAddShader'); nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
        f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY_ADD'; f.inputs[1].default_value = -0.92; f.inputs[2].default_value = 1.0
        nt.links.new(_attr(nt, 'bones'), f.inputs[0])
        mx = N.new('ShaderNodeMixShader'); nt.links.new(f.outputs[0], mx.inputs['Fac']); nt.links.new(ad.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs['Surface'])
    # highlight glow (scene["hl"] for organs tagged iy_hl) - added per object later via a second material copy
    return m

def glow_copy(mat, col=(1.0, 0.45, 0.2)):
    """organ material with an emission pulse driven by scene['hl'] (0..1)."""
    g = mat.copy(); g.name = mat.name + '_hl'; nt = g.node_tree; N = nt.nodes
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); src = out.inputs['Surface'].links[0].from_socket
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 3.0
    nt.links.new(_attr(nt, 'hl'), mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Strength'])
    add = N.new('ShaderNodeAddShader'); nt.links.new(src, add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    # while highlighted the organ turns half see-through, so what travels inside it (gum, food) shows
    tr = N.new('ShaderNodeBsdfTransparent'); f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY_ADD'
    f.inputs[1].default_value = -0.55; f.inputs[2].default_value = 1.0; nt.links.new(_attr(nt, 'hl'), f.inputs[0])
    mx = N.new('ShaderNodeMixShader'); nt.links.new(f.outputs[0], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(add.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface']); return g

def _ends(ob, axis=2):
    vs = [ob.matrix_world @ v.co for v in ob.data.vertices]; vs.sort(key=lambda v: v[axis])
    k = max(1, len(vs) // 20); lo = sum(vs[:k], Vector()) / k; hi = sum(vs[-k:], Vector()) / k
    return hi, lo   # top, bottom

def _center(ob): return ob.matrix_world @ (sum((Vector(c) for c in ob.bound_box), Vector()) / 8)

def attach_anatomy(arm, anat_blend, highlight=(), only=None):
    """appends the anatomy, fits it in arm's body, parents every piece to the right bone. Returns the list of objects."""
    with bpy.data.libraries.load(anat_blend) as (src, dst): dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o and o.type == 'MESH']
    col = bpy.data.collections.new(arm.name + '_anat'); bpy.context.scene.collection.children.link(col)
    for o in obs: col.objects.link(o)
    if only: obs = [o for o in obs if re.search(only, o.get('za', o.name), re.I) or bpy.data.objects.remove(o)]
    body = next(c for c in arm.children if c.get('iy_role') == 'skin')
    hb = [arm.matrix_world @ v.co for v in body.data.vertices if v.co.z > 0.02]
    top = max(v.z for v in hb)
    skel = [o for o in obs if o.users_collection and 'SKELETAL' in (o.get('sys', '') or '')] or obs
    atop = max((_center(o).z + o.dimensions.z / 2) for o in obs)
    s = (top - 0.012) / atop
    # horizontal: pelvis + skull of the anatomy onto the Hips / Head bones
    def bone_head(n): return arm.matrix_world @ arm.data.bones[n].head_local
    piv = [o for o in obs if re.search(r'^hip bone|^sacrum', o.get('za', o.name), re.I)]
    sk = [o for o in obs if re.search(r'frontal bone|occipital bone|parietal', o.get('za', o.name), re.I)]
    ac = (sum((_center(o) for o in piv), Vector()) / max(1, len(piv))) * s
    hc = bone_head('mixamorig:Hips'); off = Vector((hc.x - ac.x, hc.y - ac.y, 0))
    if sk:
        kc = (sum((_center(o) for o in sk), Vector()) / len(sk)) * s; hh = bone_head('mixamorig:Head')
        off.y = 0.5 * off.y + 0.5 * (hh.y + 0.035 - kc.y)
    M = Matrix.Translation(off) @ Matrix.Scale(s, 4)
    for o in obs: o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
    # pose the arms/legs of the rig onto the anatomy's limb bones, parent, then go back to the rest pose
    byname = {o.get('za', o.name): o for o in obs}
    def ends_of(*names):
        os_ = [byname[n] for n in names if n in byname]
        if not os_: return None
        t = max((_ends(o)[0] for o in os_), key=lambda v: v.z); b = min((_ends(o)[1] for o in os_), key=lambda v: v.z); return t, b
    pb = arm.pose.bones; W = arm.matrix_world
    for p in pb: p.rotation_mode = 'QUATERNION'
    plan = []
    for side, s_ in (('Left', 'l'), ('Right', 'r')):
        plan += [(f'mixamorig:{side}Arm', ends_of(f'Humerus.{s_}')), (f'mixamorig:{side}ForeArm', ends_of(f'Radius.{s_}', f'Ulna.{s_}')),
                 (f'mixamorig:{side}UpLeg', ends_of(f'Femur.{s_}')), (f'mixamorig:{side}Leg', ends_of(f'Tibia.{s_}', f'Fibula.{s_}'))]
    for bn, e in plan:
        if not e or bn not in pb: continue
        bpy.context.view_layer.update()
        p = pb[bn]; cur = (W @ p.tail) - (W @ p.head); want = e[1] - e[0]
        q = cur.normalized().rotation_difference(want.normalized())
        mw = W @ p.matrix; R = q.to_matrix().to_4x4()
        head = mw.translation.copy(); nm = Matrix.Translation(head) @ R @ Matrix.Translation(-head) @ mw
        p.matrix = W.inverted() @ nm
    bpy.context.view_layer.update()
    axial = ['mixamorig:Hips', 'mixamorig:Spine', 'mixamorig:Spine1', 'mixamorig:Spine2', 'mixamorig:Neck', 'mixamorig:Head',
             'mixamorig:LeftShoulder', 'mixamorig:RightShoulder']
    limbs = [b.name for b in arm.data.bones if b.name not in axial]
    def seg_d(bn, c):
        a = W @ pb[bn].head; b = W @ pb[bn].tail; ab = b - a
        t = max(0, min(1, (c - a).dot(ab) / max(ab.length_squared, 1e-9))); return (a + ab * t - c).length
    for o in obs:
        n = o.get('za', o.name); c = _center(o)
        if LIMB.search(n):
            side = SIDE(n); cand = [b for b in limbs if not side or side in b]
        elif re.search(r'clavicle|scapula', n, re.I):
            side = SIDE(n); cand = [f'mixamorig:{side}Shoulder'] if side else ['mixamorig:Spine2']
        else:
            cand = [b for b in axial if 'Shoulder' not in b]
        bn = min(cand, key=lambda b: seg_d(b, c))
        mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bn
        bw = W @ pb[bn].matrix @ Matrix.Translation((0, pb[bn].length, 0))
        o.matrix_parent_inverse = bw.inverted(); o.matrix_basis = mw
        o['iy_bone'] = bn
    for p in pb: p.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    # materials
    bone_m = anat_material('iy_bone', (0.88, 0.84, 0.74), 'bone'); cache = {}
    for o in obs:
        n = o.get('za', o.name).lower(); o.data.materials.clear()
        key = next((k for k in ORGAN_COL if k in n), None)
        if key is None and o.get('sys') != 'VISCERAL' and o.get('sys') != 'CARDIOVASCULAR': m = bone_m
        else:
            key = key or 'heart'
            m = cache.get(key) or cache.setdefault(key, anat_material('iy_' + key, ORGAN_COL[key], 'organ'))
        if any(h.lower() in n for h in highlight): m = glow_copy(m)
        o.data.materials.append(m)
        for pgon in o.data.polygons: pgon.use_smooth = True
        o.visible_shadow = False
    return obs

def xray_character(arm):
    for ob in arm.children:
        if ob.type != 'MESH' or ob.parent_type == 'BONE': continue
        kind = 'skin' if ob.get('iy_role') == 'skin' else 'cloth'
        for m in ob.data.materials: xray_material(m, kind)

def key_scene(prop, pairs):
    """pairs [(frame, value), ...] keyframed on scene[prop] (read by the materials through the VIEW_LAYER attribute)"""
    sc = bpy.context.scene
    for f, v in pairs: sc[prop] = float(v); sc.keyframe_insert(f'["{prop}"]', frame=f)
