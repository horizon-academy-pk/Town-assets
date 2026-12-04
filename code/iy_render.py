# iy_render.py <story.json> [--still] [--shots 0,3] [--part k/n]
# Inside You renderer: realistic MakeHuman cast + bone-fitted anatomy + x-ray, sets from downloaded models, Mixamo motion.
# Paths: IY_HOME (folder holding chars/, sets), BT_ASSETS (town-assets: 4k/, mixamo/). GPU: BT_GPU=1 [BT_GPU_ID], BT_SIZE=WxH, BT_EXT=jpg
import bpy, sys, os, json, math, re, glob, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from iy_anim import load_fbx, retarget
from iy_xray import key_scene

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SP = os.path.abspath(ARGS[0]); WD = os.path.dirname(SP); S = json.load(open(SP))
STILL = '--still' in ARGS
SHOTS = [int(x) for x in ARGS[ARGS.index('--shots') + 1].split(',')] if '--shots' in ARGS else None
PART = tuple(map(int, ARGS[ARGS.index('--part') + 1].split('/'))) if '--part' in ARGS else (0, 1)
TA = os.environ.get('BT_ASSETS', '/home/claude/town-assets'); IYH = os.environ.get('IY_HOME', os.path.dirname(HERE))
FPS = S.get('fps', 30); EXT = os.environ.get('BT_EXT', 'jpg')
W_, H_ = map(int, os.environ.get('BT_SIZE', 'x'.join(map(str, S.get('size', [1080, 1920])))).split('x'))
DURS = json.load(open(f'{WD}/durs.json')) if os.path.exists(f'{WD}/durs.json') else [3.0] * len(S['shots'])

def find(*cands):
    for c in cands:
        h = sorted(glob.glob(c, recursive=True))
        if h: return h[0]
    return None

# ------------------------------------------------------------------ scene, render settings
def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.render.resolution_percentage = 100
    gpu = os.environ.get('BT_GPU') == '1'
    sc.cycles.samples = S.get('gpuSamples', 64) if gpu else S.get('samples', 16)
    sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 16; sc.cycles.transmission_bounces = 2
    sc.cycles.adaptive_threshold = 0.05; sc.render.use_persistent_data = True
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.blur_glossy = 1.0
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'JPEG' if EXT == 'jpg' else 'PNG'; sc.render.image_settings.quality = 92
    if gpu:
        p = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA'):
            try:
                p.compute_device_type = kind; p.refresh_devices()
                devs = [d for d in p.devices if d.type == kind]
                if devs: break
            except Exception: devs = []
        gid = os.environ.get('BT_GPU_ID')
        for j, d in enumerate(devs): d.use = gid is None or j == int(gid)
        sc.cycles.device = 'GPU'
    return sc

# ------------------------------------------------------------------ sets
def set_living_room(sc):
    p = find(f'{TA}/4k/models/sf/white_modern_living_room*.glb', f'{IYH}/dev/4k/models/sf/white_modern_living_room*.glb')
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p)
    for o in set(bpy.data.objects) - before:
        if o.parent is None: o.location.z += 0.21          # floor of this model sits at z -0.21
        if o.type == 'LIGHT': bpy.data.objects.remove(o)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.62, 0.72, 0.9, 1); bg.inputs[1].default_value = 0.9
    def light(name, kind, loc, look, e, size=1.0, col=(1, 1, 1)):
        L = bpy.data.lights.new(name, kind); L.energy = e; L.color = col
        if kind == 'AREA': L.size = size
        o = bpy.data.objects.new(name, L); o.location = loc; sc.collection.objects.link(o)
        o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
    light('sun', 'SUN', (0, -6, 6), (0.4, 1.2, 0.8), 3.2, col=(1.0, 0.93, 0.82)).data.angle = 0.08
    light('window', 'AREA', (0, -2.3, 1.4), (0.4, 1.2, 1.2), 380, 2.4, (0.85, 0.92, 1.0))
    light('ceiling', 'AREA', (0.4, 0.8, 2.75), (0.4, 0.8, 0), 140, 2.0, (1.0, 0.85, 0.7))
    light('lamp', 'POINT', (-1.84, 1.98, 1.55), (-1.84, 1.98, 0), 25, col=(1.0, 0.7, 0.4)).data.shadow_soft_size = 0.15
    if not os.environ.get("NODIM"): xray_dim(sc)

def drive(idb, path, sc, expr):
    """driver on idb.path from scene['xray'] (x)"""
    fc = idb.driver_add(path); d = fc.driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = 'x'; v.type = 'SINGLE_PROP'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = sc; v.targets[0].data_path = '["xray"]'
    d.expression = expr

def xray_dim(sc):
    """x-ray mode: the room dims to a cool dark blue and a blue rim light picks the body out (all driven by scene['xray'])"""
    sc['xray'] = 0.0
    for o in sc.objects:
        if o.type == 'LIGHT': e = o.data.energy; drive(o.data, 'energy', sc, f'{e}*(1-0.9*x)')
    drive(sc.view_settings, 'exposure', sc, '-0.45*x')
    bg = sc.world.node_tree.nodes['Background']; e = bg.inputs[1].default_value
    drive(sc.world.node_tree, 'nodes["Background"].inputs[1].default_value', sc, f'{e}*(1-0.93*x)')
    for nm, loc, e in (('xrim', (-0.6, 2.9, 1.9), 220), ('xfill', (1.4, -0.9, 1.5), 90)):
        L = bpy.data.lights.new(nm, 'AREA'); L.size = 1.5; L.color = (0.45, 0.7, 1.0); L.energy = 0
        o = bpy.data.objects.new(nm, L); o.location = loc; sc.collection.objects.link(o)
        o.rotation_euler = (Vector((0.4, 1.3, 1.2)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        drive(L, 'energy', sc, f'{e}*x')

def set_xray_void(sc):
    """dark lab background for close inside shots"""
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.01, 0.025, 0.05, 1); bg.inputs[1].default_value = 1.0

SETS = {'living_room': set_living_room, 'xray_void': set_xray_void}

# ------------------------------------------------------------------ characters
CHAR_CACHE = {}
def add_char(cid, blend):
    path = blend if os.path.isabs(blend) else find(f'{WD}/{blend}', f'{IYH}/{blend}', f'{TA}/insideyou/{blend}')
    if not path: raise FileNotFoundError(f'character blend not found: {blend} (looked in job folder, IY_HOME, BT_ASSETS/insideyou)')
    with bpy.data.libraries.load(path, link=False) as (src, dst): dst.collections = [c for c in src.collections if c.startswith('CHAR_')]
    col = dst.collections[0]; bpy.context.scene.collection.children.link(col)
    arm = next(o for o in col.objects if o.type == 'ARMATURE' and o.parent is None)
    anat = [o for o in col.objects if o.get('za')]
    return arm, anat

def mixamo(name):
    return find(f'{TA}/mixamo/**/{name}.fbx', f'{IYH}/mixamo/**/{name}.fbx')

def char_points(arm, anat):
    """named look points for a character (world, at the current frame)"""
    W = arm.matrix_world; pb = arm.pose.bones
    def bmid(n, t=0.5): return W @ (pb[n].head.lerp(pb[n].tail, t))
    def org(n):
        o = next((a for a in anat if a.get('za') == n), None)
        if not o: return None
        return o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)
    pts = {'head': bmid('mixamorig:Head', 0.35), 'eyes': bmid('mixamorig:Head', 0.55) + W.to_3x3() @ Vector((0, -0.08, 0)),
           'neck': bmid('mixamorig:Neck'), 'chest': bmid('mixamorig:Spine2', 0.3), 'belly': bmid('mixamorig:Spine', 0.5),
           'hips': bmid('mixamorig:Hips', 0.0), 'feet': W @ pb['mixamorig:Hips'].head * Vector((1, 1, 0))}
    for k, n in (('stomach', 'Stomach'), ('mouth', 'Tongue'), ('heart', 'Left ventricle'), ('liver', 'Liver'), ('throat', 'Laryngopharynx'),
                 ('gut', 'Jejunum'), ('colon', 'Transverse colon')):
        v = org(n)
        if v: pts[k] = v
    return pts

# ------------------------------------------------------------------ gum / food bolus along the digestive tract
def tract_points(anat, kind):
    """list of (object, local point) along the tract; evaluated per frame so it follows the body."""
    by = {o.get('za'): o for o in anat}
    def ctr(o): return sum((Vector(c) for c in o.bound_box), Vector()) / 8
    pts = []
    tg = by.get('Tongue')
    if tg: pts.append((tg, ctr(tg) + Vector((0, 0.008, 0.012))))
    if kind == 'mouth': return pts
    for n in ('Oropharynx', 'Laryngopharynx'):
        if by.get(n): pts.append((by[n], ctr(by[n])))
    oe = by.get('Oesophagus')
    if oe:   # centreline: mean of vertices in z slices (top -> bottom)
        vs = [v.co.copy() for v in oe.data.vertices]; z0 = max(v.z for v in vs); z1 = min(v.z for v in vs); nb = 14
        for i in range(nb):
            za = z0 - (z0 - z1) * i / nb; zb = z0 - (z0 - z1) * (i + 1) / nb
            sl = [v for v in vs if zb <= v.z <= za]
            if sl: pts.append((oe, sum(sl, Vector()) / len(sl)))
    st = by.get('Stomach')
    if st:
        c = ctr(st); bb = [Vector(x) for x in st.bound_box]; zmin = min(v.z for v in bb)
        pts.append((st, c + Vector((0.0, 0.0, 0.015)))); pts.append((st, Vector((c.x + 0.01, c.y, zmin + 0.035))))
    return pts

def eval_path(pts):
    w = [o.matrix_world @ p for o, p in pts]
    L = [0.0]
    for a, b in zip(w, w[1:]): L.append(L[-1] + (b - a).length)
    return w, L

def path_at(pts, t):
    w, L = eval_path(pts); tot = L[-1] or 1; d = max(0, min(1, t)) * tot
    for i in range(1, len(w)):
        if L[i] >= d:
            u = (d - L[i - 1]) / max(L[i] - L[i - 1], 1e-9); return w[i - 1].lerp(w[i], u)
    return w[-1]

def make_gum(r=0.016):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r); g = bpy.context.object; g.name = 'gum'
    tex = bpy.data.textures.new('gumn', 'CLOUDS'); tex.noise_scale = 0.4
    d = g.modifiers.new('d', 'DISPLACE'); d.texture = tex; d.strength = r * 0.35
    g.scale = (1.25, 0.9, 0.8); bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new('gum'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (1.0, 0.32, 0.62, 1); b.inputs['Roughness'].default_value = 0.35
    b.inputs['Subsurface Weight'].default_value = 0.3; b.inputs['Subsurface Scale'].default_value = 0.005
    b.inputs['Emission Color'].default_value = (1.0, 0.3, 0.6, 1); b.inputs['Emission Strength'].default_value = 3.0
    g.data.materials.append(m); return g

def interp(keys, t):
    """keys [[t, v], ...] (t in 0..1 of the shot) -> value"""
    if not isinstance(keys, list): return keys
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            u = (t - a) / max(b - a, 1e-9); u = u * u * (3 - 2 * u); return va + (vb - va) * u
    return keys[-1][1]

def make_bubbles(st, n=28, seed=3):
    """acid bubbles rising inside the stomach (object-parented, so they follow it)"""
    random.seed(seed); bb = [Vector(x) for x in st.bound_box]
    lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
    m = bpy.data.materials.new('acid'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.75, 1.0, 0.3, 1); b.inputs['Emission Color'].default_value = (0.6, 1.0, 0.2, 1)
    b.inputs['Emission Strength'].default_value = 2.0; b.inputs['Roughness'].default_value = 0.1; b.inputs['Alpha'].default_value = 0.8
    out = []
    for i in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=random.uniform(0.002, 0.0045)); o = bpy.context.object
        o.data.materials.append(m); o.parent = st
        c = lo.lerp(hi, 0.5); p0 = Vector((random.uniform(lo.x * 0.6 + c.x * 0.4, hi.x * 0.6 + c.x * 0.4), random.uniform(lo.y * 0.5 + c.y * 0.5, hi.y * 0.5 + c.y * 0.5), lo.z + 0.02))
        out.append((o, p0, random.uniform(0.04, 0.09), random.uniform(0, 1)))
    return out, lo, hi

# ------------------------------------------------------------------ one shot
def setup_shot(i):
    sh = S['shots'][i]; sc = new_scene()
    nfr = max(1, round(DURS[i] * FPS)); sc.frame_start = 1; sc.frame_end = nfr
    SETS.get(sh.get('set', S.get('set', 'living_room')), set_living_room)(sc)
    chars = {}
    for c in sh.get('chars', []):
        arm, anat = add_char(c['id'], S['cast'][c.get('cast', c['id'])])
        arm.location = (c.get('x', 0), c.get('y', 0), c.get('z', 0)); arm.rotation_euler = (0, 0, math.radians(c.get('rz', 0)))
        if c.get('anim'):
            src = load_fbx(mixamo(c['anim'])); a0 = int(src.animation_data.action.frame_range[0]) + c.get('animStart', 0)
            a1 = int(src.animation_data.action.frame_range[1])
            if a0 >= a1: a0 = int(src.animation_data.action.frame_range[0])
            retarget(src, arm, start=1, frames=(a0, a1), loop_to=nfr + 2, speed=c.get('speed', 1.0) * 30 / FPS, root_motion=c.get('rootMotion', False))
            bpy.data.objects.remove(src)
        xr_any = sh.get('xray', 0); xr_any = max(v for _, v in xr_any) if isinstance(xr_any, list) else xr_any
        if not xr_any:   # no x-ray in this shot: the anatomy is not needed (and limb bones can poke through skin in motion)
            for o in anat: o.hide_render = True; o.hide_viewport = True
        if sh.get('hide'):
            rx = re.compile(sh['hide'], re.I)
            for o in anat:
                if rx.search(o.get('za', '')): o.hide_render = True; o.hide_viewport = True
        chars[c['id']] = (arm, anat)
    # x-ray + highlight
    xr = sh.get('xray', 0); hl = sh.get('hl', 0)
    if isinstance(xr, list): key_scene('xray', [(1 + round(t * (nfr - 1)) if t <= 1 else t, v) for t, v in [(a / max(DURS[i], 1e-6) if a > 1 else a, v) for a, v in xr]])
    else: sc['xray'] = float(xr)
    bo = sh.get('bones', 0.0)
    if isinstance(bo, list): key_scene('bones', [(1 + round(t * (nfr - 1)), v) for t, v in bo])
    else: sc['bones'] = float(bo)
    if isinstance(hl, list): key_scene('hl', [(1 + round(t * (nfr - 1)), v) for t, v in hl])
    else:   # steady highlight with a slow pulse
        if hl: key_scene('hl', [(f, hl * (0.75 + 0.25 * math.sin(f / FPS * 5.0))) for f in range(1, nfr + 1, 3)])
        else: sc['hl'] = 0.0
    # camera
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cs = sh.get('cam', {}); cam.data.lens = cs.get('lens', 35); cam.data.clip_start = 0.01
    tgt = bpy.data.objects.new('look', None); sc.collection.objects.link(tgt)
    tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
    cam.data.dof.use_dof = cs.get('dof', True); cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = cs.get('fstop', 2.8)
    first = next(iter(chars.values()))[0] if chars else None
    def to_world(p):
        if first is None or cs.get('space') == 'world': return Vector(p)
        return first.matrix_world @ Vector(p)
    def look_at(spec, f):
        if isinstance(spec, list): return to_world(spec)
        if spec == 'gum': return gum_pos.get(f, Vector())
        cid, name = spec.split(':'); arm, anat = chars[cid]
        return char_points(arm, anat)[name] + Vector(cs.get('loff', (0, 0, 0)))
    # gum path, baked per frame
    gum_pos = {}
    if sh.get('gum') and chars:
        arm, anat = next(iter(chars.values())); pts = tract_points(anat, sh['gum'].get('path', 'swallow'))
        g = make_gum(sh['gum'].get('r', 0.016))
        for f in range(1, nfr + 1):
            sc.frame_set(f); t = interp(sh['gum']['t'], (f - 1) / max(nfr - 1, 1))
            p = path_at(pts, t); gum_pos[f] = p; g.location = p; g.keyframe_insert('location', frame=f)
            g.rotation_euler = (f * 0.03, f * 0.05, 0); g.keyframe_insert('rotation_euler', frame=f)
    if sh.get('acid') and chars:
        arm, anat = next(iter(chars.values())); st = next((o for o in anat if o.get('za') == 'Stomach'), None)
        if st:
            bub, lo, hi = make_bubbles(st)
            for o, p0, sp, ph in bub:
                for f in range(1, nfr + 1, 2):
                    u = ((f / FPS) * sp / max(hi.z - lo.z, 0.01) + ph) % 1.0
                    o.location = Vector((p0.x + 0.004 * math.sin(f * 0.3 + ph * 6), p0.y, lo.z + 0.015 + u * (hi.z - lo.z) * 0.75))
                    o.keyframe_insert('location', frame=f)
    for f in range(1, nfr + 1):
        u = (f - 1) / max(nfr - 1, 1); e = u * u * (3 - 2 * u)
        sc.frame_set(f)
        l = look_at(cs.get('l0', 'guy:head'), f).lerp(look_at(cs.get('l1', cs.get('l0', 'guy:head')), f), e)
        p = to_world(cs['p0']).lerp(to_world(cs['p1']), e) if 'p0' in cs else l + Vector((0, -2, 0))
        if cs.get('follow') and gum_pos:   # camera keeps its offset to the moving target
            p = p + Vector((0, 0, (gum_pos[f].z - gum_pos[1].z) * cs['follow']))
        tgt.location = l; tgt.keyframe_insert('location', frame=f); cam.location = p; cam.keyframe_insert('location', frame=f)
    return sc, nfr

def render_shot(i, frames, outdir):
    sc, nfr = setup_shot(i)
    os.makedirs(outdir, exist_ok=True)
    for f in frames(nfr):
        fn = f'{outdir}/s{i:02d}_{f:04d}.{EXT}'
        if os.path.exists(fn): continue
        sc.frame_set(f); sc.render.filepath = fn + '.tmp.' + EXT
        bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.' + EXT, fn)
        print(f'FRAME s{i:02d} {f}/{nfr}', flush=True)

if __name__ == '__main__':
    shots = SHOTS if SHOTS is not None else range(len(S['shots']))
    if STILL:
        od = f'{WD}/stills'; os.makedirs(od, exist_ok=True)
        for i in shots:
            sh = S['shots'][i]
            ats = sh.get('stillAt', [0.5])
            render_shot(i, lambda n: sorted(set(max(1, min(n, round(a * n))) for a in ats)), od)
        from PIL import Image
        ims = sorted(glob.glob(f'{od}/s*.{EXT}')); th = [Image.open(p).resize((270, 480)) for p in ims]
        cols = min(6, len(th)); rows = (len(th) + cols - 1) // cols
        sheet = Image.new('RGB', (270 * cols, 480 * rows), 'black')
        for k, im in enumerate(th): sheet.paste(im, ((k % cols) * 270, (k // cols) * 480))
        sheet.save(f'{od}/sheet.jpg', quality=88)
    else:
        k, n = PART; od = f'{WD}/fr'
        for i in shots:
            base = sum(round(DURS[j] * FPS) for j in range(i))
            render_shot(i, lambda nf: [f for f in range(1, nf + 1) if (base + f) % n == k], od)
