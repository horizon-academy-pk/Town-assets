# iy_human.py - builds a realistic MakeHuman character in bpy from DATA files only
# (MakeHuman base mesh + targets + Mixamo rig/weights from the MPFB2 repo's data/ folder, CC0 asset packs).
# No MakeHuman/MPFB code is run: this file reads .obj / .target.gz / .mhclo / .mhmat / rig json itself.
#
#   from iy_human import build_human
#   arm = build_human(spec, MH_DATA, PACKS, name='guy')
# spec = {"macro":{"gender":1,"age":0.5,"muscle":0.55,"weight":0.5,"caucasian":0.8,"african":0.1,"asian":0.1},
#         "skin":"young_caucasian_male", "eyes":"brown", "eyebrows":"eyebrow001", "eyelashes":"eyelashes01",
#         "hair":"short02", "clothes":["male_casualsuit03","shoes01"], "teeth":true}
import bpy, os, gzip, json, glob, math
from mathutils import Vector, Matrix

def mh2b(v):      # MakeHuman (x, y up, z front) decimetres -> Blender (x, -z, y) metres
    return Vector((v[0] * 0.1, -v[2] * 0.1, v[1] * 0.1))

# ---------------------------------------------------------------- obj reading
def read_obj(path):
    V, VT, F, G = [], [], [], {}     # F: list of (group, [(vi, vti), ...])
    grp = 'default'
    for line in open(path, encoding='utf-8', errors='ignore'):
        if line.startswith('v '):   V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith('vt '): VT.append([float(x) for x in line.split()[1:3]])
        elif line.startswith('g '):  grp = line.split(None, 1)[1].strip()
        elif line.startswith('f '):
            idx = []
            for t in line.split()[1:]:
                p = t.split('/'); idx.append((int(p[0]) - 1, int(p[1]) - 1 if len(p) > 1 and p[1] else -1))
            F.append((grp, idx)); G.setdefault(grp, set()).update(i for i, _ in idx)
    return V, VT, F, G

def read_target(path):
    out = []
    with gzip.open(path, 'rt') if path.endswith('.gz') else open(path) as f:
        for line in f:
            p = line.split()
            if len(p) == 4 and not line.startswith('#'): out.append((int(p[0]), float(p[1]), float(p[2]), float(p[3])))
    return out

def macro_targets(m, T):
    """(path, weight) list for the MakeHuman macro sliders (gender 0..1 male, age 0.5 = 25 years, muscle, weight, ethnics)."""
    g = m.get('gender', 1.0); a = m.get('age', 0.5); mu = m.get('muscle', 0.5); we = m.get('weight', 0.5)
    eth = {k: m.get(k, 1/3) for k in ('african', 'asian', 'caucasian')}; s = sum(eth.values()) or 1
    eth = {k: v / s for k, v in eth.items()}
    gend = {'female': 1 - g, 'male': g}
    if a < 0.1875: ages = {'baby': 1 - a / 0.1875, 'child': a / 0.1875}
    elif a < 0.5: ages = {'child': (0.5 - a) / 0.3125, 'young': (a - 0.1875) / 0.3125}
    else: ages = {'young': (1 - a) / 0.5, 'old': (a - 0.5) / 0.5}
    mus = {'minmuscle': max(0, 0.5 - mu) * 2, 'averagemuscle': 1 - abs(mu - 0.5) * 2, 'maxmuscle': max(0, mu - 0.5) * 2}
    wei = {'minweight': max(0, 0.5 - we) * 2, 'averageweight': 1 - abs(we - 0.5) * 2, 'maxweight': max(0, we - 0.5) * 2}
    out = []
    for gk, gv in gend.items():
        for ak, av in ages.items():
            for ek, ev in eth.items():
                if gv * av * ev > 1e-4: out.append((f'{T}/macrodetails/{ek}-{gk}-{ak}.target.gz', gv * av * ev))
            for mk, mv in mus.items():
                for wk, wv in wei.items():
                    w = gv * av * mv * wv
                    if w > 1e-4: out.append((f'{T}/macrodetails/universal-{gk}-{ak}-{mk}-{wk}.target.gz', w))
    return out

# ---------------------------------------------------------------- materials
def find_tex(d, name):
    if not name: return None
    for p in (os.path.join(d, name), os.path.join(d, os.path.basename(name))):
        if os.path.exists(p): return p
    hits = glob.glob(os.path.join(d, '**', os.path.basename(name)), recursive=True)
    return hits[0] if hits else None

def read_mhmat(path):
    M = {}
    for line in open(path, encoding='utf-8', errors='ignore'):
        p = line.strip().split(None, 1)
        if len(p) == 2 and not line.startswith('#'): M[p[0]] = p[1]
    M['_dir'] = os.path.dirname(path); return M

def make_mat(name, mh, kind='cloth'):
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; N = nt.nodes; bsdf = N['Principled BSDF']
    d = mh.get('_dir', '')
    tx = find_tex(d, mh.get('diffuseTexture')); nm = find_tex(d, mh.get('normalmapTexture'))
    if tx:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tx, check_existing=True)
        nt.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
        if kind in ('hair', 'brow', 'lash') or mh.get('transparent', 'False') == 'True':
            nt.links.new(t.outputs['Alpha'], bsdf.inputs['Alpha'])
    else:
        c = [float(x) for x in mh.get('diffuseColor', '0.8 0.8 0.8').split()[:3]]
        bsdf.inputs['Base Color'].default_value = (*c, 1)
    if nm:
        n = N.new('ShaderNodeNormalMap'); t2 = N.new('ShaderNodeTexImage'); t2.image = bpy.data.images.load(nm, check_existing=True)
        t2.image.colorspace_settings.name = 'Non-Color'; n.inputs['Strength'].default_value = 0.6
        nt.links.new(t2.outputs['Color'], n.inputs['Color']); nt.links.new(n.outputs['Normal'], bsdf.inputs['Normal'])
    rough = {'skin': 0.48, 'cloth': 0.78, 'hair': 0.42, 'eye': 0.05, 'brow': 0.7, 'lash': 0.7, 'teeth': 0.25}.get(kind, 0.7)
    bsdf.inputs['Roughness'].default_value = rough
    if kind == 'skin':
        bsdf.inputs['Subsurface Weight'].default_value = 0.18
        bsdf.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        bsdf.inputs['Subsurface Scale'].default_value = 0.012
        bsdf.inputs['Specular IOR Level'].default_value = 0.45
    if kind == 'eye':
        bsdf.inputs['Coat Weight'].default_value = 1.0; bsdf.inputs['Coat Roughness'].default_value = 0.02
    if kind in ('hair', 'brow', 'lash'):
        try: mat.surface_render_method = 'DITHERED'
        except Exception: pass
        mat.use_backface_culling = False
    return mat

# ---------------------------------------------------------------- proxies (.mhclo)
def read_mhclo(path):
    H = {'refs': [], 'delete': set()}; seen = False; mode = None
    def ranges(toks):
        toks = ' '.join(toks).replace('-', ' - ').split(); i = 0
        while i < len(toks):
            if i + 2 < len(toks) and toks[i + 1] == '-': H['delete'].update(range(int(toks[i]), int(toks[i + 2]) + 1)); i += 3
            else: H['delete'].add(int(toks[i])); i += 1
    for line in open(path, encoding='utf-8', errors='ignore'):
        s = line.strip()
        if not s or s.startswith('#'): continue
        p = s.split()
        if seen and (len(p) == 1 and p[0].isdigit()):
            H['refs'].append(((int(p[0]), int(p[0]), int(p[0])), (1.0, 0, 0), (0, 0, 0))); continue
        if seen and len(p) >= 9:
            try: H['refs'].append(((int(p[0]), int(p[1]), int(p[2])), tuple(map(float, p[3:6])), tuple(map(float, p[6:9])))); continue
            except ValueError: pass
        if mode == 'delete':
            try: ranges(p); continue
            except ValueError: mode = None
        k = p[0]
        if k == 'verts': seen = True; mode = None
        elif k == 'delete_verts':
            mode = 'delete'
            try: ranges(p[1:])
            except ValueError: pass
        else:
            mode = None
            if k in ('x_scale', 'y_scale', 'z_scale'): H[k] = (int(p[1]), int(p[2]), float(p[3]))
            elif k in ('obj_file', 'material', 'name', 'z_depth') and len(p) > 1: H[k] = p[1]
    H['_dir'] = os.path.dirname(path); return H

def fit_proxy(H, coords):
    """MakeHuman proxy fitting: each proxy vertex = weighted ref verts + offset scaled by the body's current proportions."""
    sc = []
    for ax, k in enumerate(('x_scale', 'y_scale', 'z_scale')):
        if k in H:
            a, b, den = H[k]; sc.append(abs(coords[a][ax] - coords[b][ax]) / den)
        else: sc.append(1.0)
    out = []
    for (i, j, k), (wi, wj, wk), (dx, dy, dz) in H['refs']:
        ci, cj, ck = coords[i], coords[j], coords[k]
        out.append([wi * ci[n] + wj * cj[n] + wk * ck[n] + (dx, dy, dz)[n] * sc[n] for n in range(3)])
    return out

def mesh_from(name, verts_b, VT, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts_b], [], [[i for i, _ in f] for f in faces])
    if VT and all(t >= 0 for f in faces for _, t in f):
        uv = me.uv_layers.new(name='UVMap'); k = 0
        for f in faces:
            for _, t in f: uv.data[k].uv = VT[t]; k += 1
    for p in me.polygons: p.use_smooth = True
    me.update(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

# ---------------------------------------------------------------- the human
def find_asset(PACKS, sub, key, ext):
    """first file <PACKS>/*/<sub>/**/<key>*.<ext> (key may also be a direct path)"""
    if key and os.path.exists(key): return key
    for pat in (f'{PACKS}/*/{sub}/{key}/{key}.{ext}', f'{PACKS}/*/{sub}/{key}/*.{ext}', f'{PACKS}/*/{sub}/**/{key}.{ext}', f'{PACKS}/*/{sub}/**/{key}*.{ext}'):
        h = sorted(glob.glob(pat, recursive=True))
        if h: return h[0]
    return None

def build_human(spec, MH, PACKS, name='human', loc=(0, 0, 0)):
    V, VT, F, G = read_obj(f'{MH}/3dobjs/base.obj')
    co = [list(v) for v in V]
    tl = macro_targets(spec.get('macro', {}), f'{MH}/targets')
    for path, w in tl + [(f'{MH}/targets/{p}', w) for p, w in spec.get('targets', [])]:
        if not os.path.exists(path): continue
        for i, dx, dy, dz in read_target(path): co[i][0] += w * dx; co[i][1] += w * dy; co[i][2] += w * dz
    zmin = min(co[i][1] for i in G['body']); [c.__setitem__(1, c[1] - zmin) for c in co]   # feet on the floor
    body_faces = [f for g, f in F if g == 'body']
    VB = [mh2b(c) for c in co]
    body = mesh_from(name + '_body', VB, VT, body_faces)
    skin = find_asset(PACKS, 'skins', spec.get('skin', 'young_caucasian_male'), 'mhmat')
    body.data.materials.append(make_mat(name + '_skin', read_mhmat(skin) if skin else {}, 'skin'))
    # ---- armature (Mixamo bone names -> Mixamo FBX animations apply by name)
    R = json.load(open(f'{MH}/rigs/standard/rig.mixamo.json'))['bones']
    def pos(d):
        if d['strategy'] == 'CUBE': ids = G.get(d['cube_name'])
        else: ids = d.get('vertex_indices')
        if not ids: return Vector(d['default_position'])
        s = Vector(); [s.__iadd__(VB[i]) for i in ids]; return s / len(ids)
    ad = bpy.data.armatures.new(name + '_rig'); arm = bpy.data.objects.new(name, ad)
    bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT'); eb = {}
    for bn, d in R.items():
        b = ad.edit_bones.new(bn); b.head = pos(d['head']); b.tail = pos(d['tail'])
        if (b.tail - b.head).length < 1e-4: b.tail = b.head + Vector((0, 0, 0.02))
        b.roll = d.get('roll', 0); eb[bn] = b
    for bn, d in R.items():
        if d.get('parent') in eb: eb[bn].parent = eb[d['parent']]; eb[bn].use_connect = d.get('use_connect', False)
    bpy.ops.object.mode_set(mode='OBJECT')
    W = json.load(open(f'{MH}/rigs/standard/weights.mixamo.json'))['weights']
    VW = {}
    for bn, lst in W.items():
        vg = body.vertex_groups.new(name=bn)
        for i, w in lst:
            vg.add([i], w, 'REPLACE'); VW.setdefault(i, []).append((bn, w))
    def skin_obj(ob, refs):
        for vi, ((i, j, k), (wi, wj, wk), _) in enumerate(refs):
            acc = {}
            for r, wr in ((i, wi), (j, wj), (k, wk)):
                for bn, w in VW.get(r, []): acc[bn] = acc.get(bn, 0) + w * wr
            for bn, w in acc.items():
                if w > 0.01: (ob.vertex_groups.get(bn) or ob.vertex_groups.new(name=bn)).add([vi], w, 'REPLACE')
        ob.parent = arm; m = ob.modifiers.new('rig', 'ARMATURE'); m.object = arm
    body.parent = arm; m = body.modifiers.new('rig', 'ARMATURE'); m.object = arm
    # ---- proxies
    hide = set(); parts = []
    def add_proxy(sub, key, kind, mat_key=None):
        p = find_asset(PACKS, sub, key, 'mhclo')
        if not p: print('iy_human: missing', sub, key); return None
        H = read_mhclo(p)
        if not H['refs']: print('iy_human: no verts in', p); return None
        hide.update(H['delete'])
        pv, pvt, pf, _ = read_obj(os.path.join(H['_dir'], H['obj_file']))
        fit = fit_proxy(H, co)
        ob = mesh_from(f'{name}_{key}', [mh2b(c) for c in fit], pvt, [f for _, f in pf])
        mp = None
        if mat_key: mp = find_asset(PACKS, sub, mat_key, 'mhmat') or find_asset(PACKS, sub + '/materials', mat_key, 'mhmat')
        if not mp and H.get('material'): mp = os.path.join(H['_dir'], H['material'])
        ob.data.materials.append(make_mat(f'{name}_{key}_mat', read_mhmat(mp) if mp and os.path.exists(mp) else {}, kind))
        skin_obj(ob, H['refs']); parts.append(ob); return ob
    add_proxy('eyes', spec.get('eyes_mesh', 'high-poly'), 'eye', spec.get('eyes', 'brown'))
    if spec.get('eyebrows', 'eyebrow001'): add_proxy('eyebrows', spec.get('eyebrows', 'eyebrow001'), 'brow')
    if spec.get('eyelashes', 'eyelashes01'): add_proxy('eyelashes', spec.get('eyelashes', 'eyelashes01'), 'lash')
    if spec.get('teeth', True): add_proxy('teeth', 'teeth_base', 'teeth'); add_proxy('tongue', 'tongue01', 'teeth')
    if spec.get('hair'): add_proxy('hair', spec['hair'], 'hair', spec.get('hair_mat'))
    for c in spec.get('clothes', []):
        key, mk = (c, None) if isinstance(c, str) else (c[0], c[1])
        add_proxy('clothes', key, 'cloth', mk)
    if hide:   # body under clothes is masked so it never pokes through
        vg = body.vertex_groups.new(name='iy_hide'); vg.add(sorted(hide), 1.0, 'REPLACE')
        mk = body.modifiers.new('hide', 'MASK'); mk.vertex_group = 'iy_hide'; mk.invert_vertex_group = True
        body.modifiers.move(len(body.modifiers) - 1, 0)
    # loose helper verts never render, but keep the body clean
    used = set(i for f in body_faces for i, _ in f); vgl = body.vertex_groups.new(name='iy_loose'); vgl.add(sorted(set(range(len(VB))) - used), 1.0, 'REPLACE')
    sub = body.modifiers.new('subd', 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
    arm.location = loc; arm['iy_height'] = max(v.z for v in VB)
    body['iy_role'] = 'skin'
    return arm
