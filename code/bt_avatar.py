# bt_avatar.py - real Roblox avatars (avatars/<name>/avatar.obj from kaggle/roblox_avatar.py / roblox_outfit.py)
# rigged as R15 in Blender and driven by Roblox emote animations (anims/raw/*_anim0.rbxm via rbxm.py).
#   av = load('pinkgirl', loc=(0,0,0), rz=0, scale=1.0)   -> dict(arm=..., meshes=[...], J=joint positions)
#   pose(av, anim, t, speed=1.0)                          -> sets every bone for time t (loops)
#   anim = emote('floss_dance')                           -> parsed + cached CurveAnimation
# Axes: Roblox (x right, y up, -z forward) -> Blender A(x,y,z) = (-x, z, y): character faces -Y like the rest
# of the pipeline, character's LEFT = +X. Roblox joints (Motor6D C0/C1) have identity rotation in R15, so each
# bone is a joint frame: F_child = F_parent * Offset(J_child - J_parent) * Transform(curve).
import bpy, os, json, math, re
import numpy as np
from mathutils import Matrix, Vector
import rbxm

ROOT = os.environ.get('BT_ASSETS', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))   # Roblox -> Blender (det +1)
AT = A.transposed()
PARENT = {'LowerTorso': None, 'UpperTorso': 'LowerTorso', 'Head': 'UpperTorso',
          'LeftUpperArm': 'UpperTorso', 'LeftLowerArm': 'LeftUpperArm', 'LeftHand': 'LeftLowerArm',
          'RightUpperArm': 'UpperTorso', 'RightLowerArm': 'RightUpperArm', 'RightHand': 'RightLowerArm',
          'LeftUpperLeg': 'LowerTorso', 'LeftLowerLeg': 'LeftUpperLeg', 'LeftFoot': 'LeftLowerLeg',
          'RightUpperLeg': 'LowerTorso', 'RightLowerLeg': 'RightUpperLeg', 'RightFoot': 'RightLowerLeg'}
ORDER = list(PARENT)

def _read_obj(path):
    """own OBJ reader (keeps vertex order + groups): -> V (Roblox axes), faces [(vi..)], fuv [(ti..)], fmat, groups{g: set(vi)}, uv, mats, mtl"""
    V, UV, F, FT, FM, G = [], [], [], [], [], {}; mats = []; cur_m = 0; g = None; mtl = None
    for line in open(path, errors='replace'):
        if line.startswith('v '): V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith('vt '): UV.append([float(x) for x in line.split()[1:3]])
        elif line.startswith('f '):
            vs, ts = [], []
            for tok in line.split()[1:]:
                pr = tok.split('/'); vi = int(pr[0]); vi = vi-1 if vi > 0 else len(V)+vi; vs.append(vi)
                ti = int(pr[1]) if len(pr) > 1 and pr[1] else 0; ts.append((ti-1 if ti > 0 else len(UV)+ti) if ti else -1)
            F.append(vs); FT.append(ts); FM.append(cur_m)
            if g: G.setdefault(g, set()).update(vs)
        elif line.startswith('g '): g = line.split()[1]
        elif line.startswith('usemtl '):
            m = line.split()[1]
            if m not in mats: mats.append(m)
            cur_m = mats.index(m)
        elif line.startswith('mtllib '): mtl = line.split(None, 1)[1].strip()
    return np.array(V), F, FT, FM, G, UV, mats, mtl or 'avatar.mtl'   # Roblox OBJs have no mtllib line

def _materials(d, mtl, names):
    """Principled materials from the MTL (map_Kd textures, Kd colours)"""
    spec = {}; cur = None
    if mtl and os.path.exists(f'{d}/{mtl}'):
        for line in open(f'{d}/{mtl}', errors='replace'):
            t = line.split()
            if not t: continue
            if t[0] == 'newmtl': cur = t[1]; spec[cur] = {}
            elif cur and t[0] == 'Kd': spec[cur]['Kd'] = [float(x) for x in t[1:4]]
            elif cur and t[0] == 'map_Kd': spec[cur]['tex'] = t[1]
            elif cur and t[0] == 'd': spec[cur]['d'] = float(t[1])
    out = []
    plain = False   # Dec 9: with no classic shirt/pants Roblox paints its default teal shirt into the body texture -> use the body colours (Max style)
    try:
        oj = json.load(open(f'{d}/outfit.json')); plain = not any(it[2] in (2, 11, 12) for it in oj.get('items', []))
    except Exception: pass
    for n in names:
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
        sp = spec.get(n, {}); kd = sp.get('Kd', [1, 1, 1]); bs.inputs['Base Color'].default_value = (*kd, 1); bs.inputs['Roughness'].default_value = 0.55
        if plain and n.startswith('Player'):
            bs.inputs['Base Color'].default_value = (*(c**2.2 for c in kd), 1); bs.inputs['Roughness'].default_value = 0.42   # smooth toy plastic
            out.append(m); continue
        if sp.get('tex') and os.path.exists(f"{d}/{sp['tex']}"):
            tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(f"{d}/{sp['tex']}", check_existing=True)
            nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])
            try: m.blend_method = 'HASHED'
            except Exception: pass
        out.append(m)
    return out

def _build_mesh(name, d, path):
    V, F, FT, FM, G, UV, mats, mtl = _read_obj(path)
    VB = np.stack([-V[:, 0], V[:, 2], V[:, 1]], 1)   # Roblox -> Blender (A)
    me = bpy.data.meshes.new(name); me.from_pydata(VB.tolist(), [], F)
    if UV:
        uvl = me.uv_layers.new(name='UV'); flat = [UV[t] if t >= 0 else (0, 0) for ts in FT for t in ts]
        uvl.data.foreach_set('uv', [c for uv in flat for c in uv])
    for m in _materials(d, mtl, mats): me.materials.append(m)
    me.polygons.foreach_set('material_index', FM); me.update()
    for p in me.polygons: p.use_smooth = False
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob, VB, G

def _bounds(P):
    return P.min(0), P.max(0), P.mean(0)

def _estimate_joints(groups, V):
    """joint positions (Blender axes, model units) from the body part groups"""
    body = {g: V[sorted(ix)] for g, ix in groups.items() if g.startswith('Player') and ix}
    allb = np.concatenate(list(body.values())) if body else V
    zf = float(V[:, 2].min())   # feet: lowest point of everything (legs may be hidden under clothing)
    heads = {g: b for g, b in body.items() if abs(b[:, 0].mean()) < 0.6}
    head_g = max(heads, key=lambda g: heads[g][:, 2].mean()) if heads else None
    zn = float(body[head_g][:, 2].min()) if head_g else zf+0.77*(V[:, 2].max()-zf); zt = float(body[head_g][:, 2].max()) if head_g else float(V[:, 2].max())
    Hn = zn-zf; cy = float(np.median(V[:, 1]))
    band = V[(V[:, 2] > zf+0.55*Hn) & (V[:, 2] < zf+0.85*Hn)]; mx = float(np.abs(band[:, 0]).max()) if len(band) else 2.0
    arms = [b for g, b in body.items() if abs(b[:, 0].mean()) > 0.55*mx and b[:, 2].mean() > zf+0.3*Hn and g != head_g]
    arm_x = float(np.mean([abs(b[:, 0].mean()) for b in arms])) if arms else mx-0.125*Hn
    arm_bot = float(min(b[:, 2].min() for b in arms)) if arms else zn-0.6*Hn
    lb = V[(V[:, 2] > zf+0.08*Hn) & (V[:, 2] < zf+0.3*Hn)]
    leg_x = float(np.abs(lb[:, 0]).mean()) if len(lb) else 0.35*arm_x
    hip = zf+0.5*Hn; waist = zf+0.6*Hn; sh = zn-0.1*Hn; L = max(0.3, sh-arm_bot)
    J = {'LowerTorso': (0, cy, hip), 'UpperTorso': (0, cy, waist), 'Head': (0, cy, zn),
         'LeftUpperArm': (arm_x, cy, sh), 'LeftLowerArm': (arm_x, cy, sh-0.45*L), 'LeftHand': (arm_x, cy, sh-0.82*L),
         'LeftUpperLeg': (leg_x, cy, hip), 'LeftLowerLeg': (leg_x, cy, zf+0.25*Hn), 'LeftFoot': (leg_x, cy, zf+0.07*Hn)}
    for k in list(J):
        if k.startswith('Left'): x, y, z = J[k]; J['Right'+k[4:]] = (-x, y, z)
    tails = {'Head': (0, cy, zt), 'LeftHand': (arm_x, cy, sh-L), 'RightHand': (-arm_x, cy, sh-L),
             'LeftFoot': (leg_x, cy-0.35, zf), 'RightFoot': (-leg_x, cy-0.35, zf)}
    return {k: Vector(v) for k, v in J.items()}, {k: Vector(v) for k, v in tails.items()}, dict(zf=zf, zn=zn, zt=zt)

def _seg_dist(P, a, b):
    ab = b-a; t = np.clip(((P-a) @ ab)/max(1e-9, ab @ ab), 0, 1); return np.linalg.norm(P-(a+np.outer(t, ab)), axis=1)

def _seg_weights(P, segs, side, H):
    """rigid-ish: the nearest bone segment wins; blend with the 2nd only within 0.04*H of it (no balloon between bones)"""
    D = np.stack([_seg_dist(P, *segs[b]) for b in ORDER], 1); mid = 0.12*H
    bad = ((side[None, :] > 0) & (P[:, 0:1] < -mid*0.3)) | ((side[None, :] < 0) & (P[:, 0:1] > mid*0.3))
    D = np.where(bad, 1e6, D)
    w = np.exp(-(D-D.min(1, keepdims=True))/(0.015*H)); cut = np.sort(w, 1)[:, -2][:, None]; w[w < cut] = 0
    return w/np.maximum(w.sum(1, keepdims=True), 1e-9)

def load(name, loc=(0, 0, 0), rz=0.0, scale=1.0, tag=None, eyewear=None):
    d = f'{ROOT}/avatars/{name}'; path = f'{d}/avatar.obj'; tag = tag or name
    me, V, groups = _build_mesh(f'{tag}_mesh', d, path)
    zf0 = V[:, 2].min(); ctr = np.array([V[:, 0].mean(), np.median(V[:, 1]), zf0])
    V -= ctr; me.data.transform(Matrix.Translation(Vector((-ctr[0], -ctr[1], -zf0))))
    J, T, info = _estimate_joints(groups, V)
    body = {g: V[sorted(ix)] for g, ix in groups.items() if g.startswith('Player') and ix}
    heads = {g: b for g, b in body.items() if abs(b[:, 0].mean()) < 0.6}
    head_g = max(heads, key=lambda g: heads[g][:, 2].mean()) if heads else None
    if eyewear == 'forehead' and head_g:   # goggles/shades over the eyes hide every expression: move them up onto the forehead/hair
        Hh = info['zt']-info['zn']; ez = info['zn']+0.555*Hh
        for g, ix in groups.items():
            if g.startswith('Player') or not ix: continue
            P = V[sorted(ix)]
            if P[:, 2].min() > info['zn']-0.1 and P[:, 2].max() < info['zt']+0.1 and P[:, 2].min() < ez+0.1 < P[:, 2].max() and np.ptp(P[:, 2]) < 0.7*Hh:
                ixs = np.array(sorted(ix)); dz = (info['zn']+0.80*Hh)-P[:, 2].min()
                c = np.array([0.0, float(np.median(V[:, 1])), 0.0])
                Q = V[ixs].copy(); Q[:, 0] = (Q[:, 0]-c[0])*1.07+c[0]; Q[:, 1] = (Q[:, 1]-c[1])*1.07+c[1]; Q[:, 2] += dz
                V[ixs] = Q
                for i in ixs: me.data.vertices[int(i)].co = Vector(V[int(i)])
                print('eyewear', name, g, 'lifted', round(float(dz), 2))
    # armature: each bone = R15 part, head at its joint
    ad = bpy.data.armatures.new(f'{tag}_rig'); arm = bpy.data.objects.new(f'{tag}_rig', ad); bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for b in ORDER:
        eb = ad.edit_bones.new(b); eb.head = J[b]
        kids = [k for k, p in PARENT.items() if p == b and not k.startswith(('LeftU', 'RightU', 'Head'))] if b != 'LowerTorso' else ['UpperTorso']
        tail = T.get(b) or (J[kids[0]] if kids else J[b]+Vector((0, 0, -0.4)))
        if b == 'UpperTorso': tail = J['Head']
        if (tail-eb.head).length < 1e-3: tail = eb.head+Vector((0, 0, 0.3))
        eb.tail = tail
    for b in ORDER:
        if PARENT[b]: ad.edit_bones[b].parent = ad.edit_bones[PARENT[b]]
    bpy.ops.object.mode_set(mode='OBJECT')
    # weights: body parts rigid (nearest bone to the part centre), clothing smooth (distance to bone segments), hair/hats -> Head
    segs = {b: (np.array(ad.bones[b].head_local), np.array(ad.bones[b].tail_local)) for b in ORDER}
    W = np.zeros((len(V), len(ORDER)), dtype=np.float32)
    H = info['zn']-info['zf']; J0 = J
    side = np.array([1 if b.startswith('Left') else -1 if b.startswith('Right') else 0 for b in ORDER])
    cloth = []; bodyP = []; bodyB = []
    for g, ix in groups.items():
        ix = np.array(sorted(ix), dtype=int)
        if not len(ix): continue
        P = V[ix]; c = P.mean(0); zr = np.ptp(P[:, 2])
        if g.startswith('Player') or (zr < 0.22*H and c[2] < info['zn']):
            k = int(np.argmin(np.stack([_seg_dist(c[None], *segs[b]) for b in ORDER], 1)[0])); W[ix, k] = 1.0
            bodyP.append(P); bodyB.append(np.full(len(ix), k))
        elif c[2] >= info['zn']-0.05*H and P[:, 2].min() > info['zn']-0.35*H:
            W[ix, ORDER.index('Head')] = 1.0
        else: cloth.append(ix)
    # layered clothing / long hair: copy weights from the body under it (skin-transfer), so cloth moves
    # exactly like the limb it covers instead of ballooning between bone segments (dance01 feedback, Dec 4)
    if cloth and bodyP:
        from scipy.spatial import cKDTree
        BP = np.concatenate(bodyP); BB = np.concatenate(bodyB); tree = cKDTree(BP); mid = 0.12*H
        for ix in cloth:
            P = V[ix]; d, nn = tree.query(P, k=12)
            w = np.zeros((len(ix), len(ORDER)), dtype=np.float32)
            wd = 1.0/np.power(d+0.02, 4)
            bad = ((side[BB[nn]] > 0) & (P[:, 0:1] < -mid*0.3)) | ((side[BB[nn]] < 0) & (P[:, 0:1] > mid*0.3))
            wd[bad] = 0
            for j in range(nn.shape[1]): np.add.at(w, (np.arange(len(ix)), BB[nn[:, j]]), wd[:, j])
            # no body under the cloth here (bundles export only the clothing, e.g. police legs): bone segments, sharp falloff
            empty = (w.sum(1) < 1e-9) | (d[:, 0] > 0.06*H)
            if empty.any(): w[empty] = _seg_weights(P[empty], segs, side, H)
            cut = np.sort(w, 1)[:, -2][:, None]; w[w < cut] = 0   # max 2 bones per vertex
            W[ix] = w/np.maximum(w.sum(1, keepdims=True), 1e-9)
    elif cloth:
        for ix in cloth: W[ix] = _seg_weights(V[ix], segs, side, H)
    if cloth:   # smooth cloth weights over mesh edges: removes single stray vertices (spikes/sheets in dance01)
        cix = np.concatenate(cloth); isc = np.zeros(len(V), bool); isc[cix] = True
        E = np.zeros(len(me.data.edges)*2, dtype=np.int64); me.data.edges.foreach_get('vertices', E); E = E.reshape(-1, 2)
        E = E[isc[E[:, 0]] & isc[E[:, 1]]]
        for _ in range(4):
            S = W.copy(); cnt = np.ones(len(V))
            np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]])
            np.add.at(cnt, E[:, 0], 1); np.add.at(cnt, E[:, 1], 1)
            W[cix] = (S[cix]/cnt[cix, None])
        w = W[cix]; cut = np.sort(w, 1)[:, -2][:, None]; w[w < cut] = 0; W[cix] = w/np.maximum(w.sum(1, keepdims=True), 1e-9)
    for k, b in enumerate(ORDER):
        vg = me.vertex_groups.new(name=b); nz = np.nonzero(W[:, k] > 1e-3)[0]
        for i in nz: vg.add([int(i)], float(W[i, k]), 'REPLACE')
    me.parent = arm; md = me.modifiers.new('rig', 'ARMATURE'); md.object = arm
    for m in me.data.materials:   # Roblox plastic look: soft, slightly glossy
        if m and m.node_tree:
            bs = m.node_tree.nodes.get('Principled BSDF')
            if bs: bs.inputs['Roughness'].default_value = 0.55
    arm.location = loc; arm.rotation_euler = (0, 0, math.radians(rz)); arm.scale = (scale,)*3
    rest = {b: ad.bones[b].matrix_local.copy() for b in ORDER}
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    return dict(name=name, arm=arm, mesh=me, J=J, rest=rest, info=info, head_ix=set(groups.get(head_g, ())), V=V)

_ANIMS = {}
def emote(slug):
    """CurveAnimation from anims/raw/<slug>_anim0.rbxm (cached as anims/<slug>.json)"""
    if slug in _ANIMS: return _ANIMS[slug]
    js = f'{ROOT}/anims/{slug}.json'
    if os.path.exists(js): a = json.load(open(js))
    else:
        a = rbxm.any_animation(f'{ROOT}/anims/raw/{slug}_anim0.rbxm')
        if a.get('kind') == 'kfs': a = _kfs_to_curves(a)
        try: json.dump(a, open(js, 'w'))
        except OSError: pass
    _ANIMS[slug] = a; return a

def _kfs_to_curves(a):
    """KeyframeSequence poses -> the same per-bone euler/position key lists as a CurveAnimation (linear keys)"""
    bones = {}
    for b, ks in a['keys'].items():
        rot = [[], [], []]; pos = [[], [], []]; prev = None
        for t, r9, p, _e in ks:
            M3 = Matrix((r9[0:3], r9[3:6], r9[6:9])); e = M3.to_euler('ZYX', prev) if prev else M3.to_euler('ZYX'); prev = e   # 'ZYX' = Rx@Ry@Rz like _rot order 0
            for k in range(3): rot[k].append((t, 1, e[k], 0, 0)); pos[k].append((t, 1, p[k], 0, 0))
        bones[b] = {'parent': a['parent'].get(b), 'pos': pos, 'rot': rot, 'order': 0}
    return dict(name=a['name'], loop=a['loop'], length=a['length'], bones=bones)

def _rot(order, x, y, z):
    Rx, Ry, Rz = Matrix.Rotation(x, 3, 'X'), Matrix.Rotation(y, 3, 'Y'), Matrix.Rotation(z, 3, 'Z')
    seq = {0: (Rx, Ry, Rz), 1: (Rx, Rz, Ry), 2: (Ry, Rz, Rx), 3: (Ry, Rx, Rz), 4: (Rz, Rx, Ry), 5: (Rz, Ry, Rx)}.get(order, (Rx, Ry, Rz))
    return seq[0] @ seq[1] @ seq[2]

def sample(anim, t, speed=1.0, amount=1.0):
    """local joint transforms of an emote at time t: {bone: (R 3x3, P)} in ROBLOX axes (looping unless loop=False)"""
    L = max(0.05, anim['length']); tt = (t*speed) % L if anim.get('loop', True) else min(t*speed, L); out = {}
    for b in ORDER:
        c = anim['bones'].get(b)
        if c:
            p = Vector([rbxm.sample(c['pos'][k], tt) for k in range(3)])*amount; r = [rbxm.sample(c['rot'][k], tt)*amount for k in range(3)]
            out[b] = (_rot(c.get('order', 0), *r), p)
        else: out[b] = (Matrix.Identity(3), Vector((0, 0, 0)))
    return out

def apply(av, Lc):
    """set the pose bones from local joint transforms {bone: (R roblox 3x3, P roblox)}"""
    J, rest, arm = av['J'], av['rest'], av['arm']; F = {}
    for b in ORDER:
        R, p = Lc.get(b, (Matrix.Identity(3), Vector((0, 0, 0))))
        Tm = Matrix.Translation(A @ p) @ (A @ R @ AT).to_4x4()
        par = PARENT[b]
        F[b] = (F[par] @ Matrix.Translation(J[b]-J[par]) if par else Matrix.Translation(J[b])) @ Tm
    for b in ORDER:   # armature-space bone matrix -> pose basis
        M = F[b] @ rest[b].to_3x3().to_4x4(); par = PARENT[b]
        if par:
            Mp = F[par] @ rest[par].to_3x3().to_4x4()
            basis = rest[b].inverted() @ rest[par] @ Mp.inverted() @ M
        else: basis = rest[b].inverted() @ M
        arm.pose.bones[b].matrix_basis = basis

def pose(av, anim, t, speed=1.0, amount=1.0):
    """drive every bone from the emote at time t (seconds, looping)"""
    apply(av, sample(anim, t, speed, amount))

# story acting: bt_orient pose names -> Roblox animation slugs (anims/acts.json; edit there, first existing wins)
_ACTS = None
def act(pose_name):
    global _ACTS
    if _ACTS is None:
        try: _ACTS = json.load(open(f'{ROOT}/anims/acts.json'))
        except Exception: _ACTS = {}
    have = lambda s_: os.path.exists(f'{ROOT}/anims/raw/{s_}_anim0.rbxm') or os.path.exists(f'{ROOT}/anims/{s_}.json')
    for s_ in _ACTS.get(pose_name, []) + _ACTS.get('idle', []):
        if have(s_): return s_
    return 'floss_dance'

def add_face(av, folder, style_key='default'):
    """wipe the avatar's own face (head -> plain skin) and put a drawn-face decal on the head front.
    -> dict(obj, tex, mul, emi, skin) ; per frame: tex.image = FaceCache.get(...)"""
    me = av['mesh']; mesh = me.data; H = av['head_ix']
    if not H: return None
    hp = [p for p in mesh.polygons if all(v in H for v in p.vertices)]
    if not hp: return None
    m0 = mesh.materials[hp[0].material_index]; bs0 = m0.node_tree.nodes.get('Principled BSDF') if m0 and m0.node_tree else None
    col = tuple(c**2.2 for c in bs0.inputs['Base Color'].default_value[:3]) if bs0 else (0.78, 0.48, 0.3)   # MTL Kd is sRGB
    sk = bpy.data.materials.new(av['arm'].name+'_skin'); sk.use_nodes = True; b = sk.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.55
    mesh.materials.append(sk); si = len(mesh.materials)-1
    for p in hp: p.material_index = si
    # decal = the forward-facing head polygons, pushed out a little, planar UVs over the head box
    V = av['V']; hv = np.array(sorted(H)); P = V[hv]
    x0, x1 = float(P[:, 0].min()), float(P[:, 0].max()); z0, z1 = float(P[:, 2].min()), float(P[:, 2].max())
    S = max(x1-x0, z1-z0); xc = (x0+x1)/2
    front = [p for p in hp if p.normal.y < -0.15]
    vmap = {}; verts = []; faces = []
    for p in front:
        f = []
        for vi in p.vertices:
            if vi not in vmap:
                v = mesh.vertices[vi]; vmap[vi] = len(verts); verts.append(v.co+v.normal*0.012*S)
            f.append(vmap[vi])
        faces.append(f)
    dm = bpy.data.meshes.new(av['arm'].name+'_facedecal'); dm.from_pydata([tuple(v) for v in verts], [], faces)
    uvl = dm.uv_layers.new(name='UV'); uv = []
    for p in dm.polygons:
        for li in p.loop_indices:
            co = dm.vertices[dm.loops[li].vertex_index].co; uv += [(co.x-xc)/S+0.5, (co.z-z0)/S]
    uvl.data.foreach_set('uv', uv)
    for p in dm.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(av['arm'].name+'_face', dm); bpy.context.scene.collection.objects.link(ob)
    vg = ob.vertex_groups.new(name='Head'); vg.add(list(range(len(verts))), 1.0, 'REPLACE')
    ob.parent = av['arm']; md = ob.modifiers.new('rig', 'ARMATURE'); md.object = av['arm']
    fm = bpy.data.materials.new(av['arm'].name+'_facemat'); fm.use_nodes = True; nt = fm.node_tree; bs = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.interpolation = 'Linear'; tx.extension = 'CLIP'
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 1.0
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); nt.links.new(tx.outputs['Alpha'], mul.inputs[0]); nt.links.new(mul.outputs[0], bs.inputs['Alpha'])
    nt.links.new(tx.outputs['Color'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 0.0
    bs.inputs['Roughness'].default_value = 0.5
    try: fm.surface_render_method = 'BLENDED'
    except Exception: pass
    dm.materials.append(fm)
    return dict(obj=ob, tex=tx, mul=mul, bsdf=bs, skin=sk, skincol='#%02x%02x%02x' % tuple(min(255, int(255*(c**(1/2.2)))) for c in col))
