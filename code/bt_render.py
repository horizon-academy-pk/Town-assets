# bt_render.py - render a Blocky Town story.json with Blender (bpy).
# usage: python3 -I bt_render.py <story.json> [--shots 0,3] [--still]
#   frames -> <work>/fr/sNN_FFFF.png (resumes: existing frames are skipped)
#   --still -> one frame per shot (60%) in <work>/stills/ + sheet.jpg
# Needs durs.json next to the story (list of shot durations in s); falls back to 2.5 s per shot.
import sys, os, json, math, time, subprocess, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bt_lib import *
from bt_lib import _cube
from bt_style import *   # v3 look: outfits, hair, shoes, look-at, rim light (overrides make_char)
import bt_cast, bt_lib, bt_avatar
import bt_orient   # computed facing / travel / poses (no more hand-guessed rz)
import bt_scan    # in-scene director's check + auto camera/exposure fixes
import bt_world   # photoreal sets from the 4K pack (elm_street, frozen_lake, max_room)
import bt_act, bt_perform, bt_face   # acting: word-timed beats, gestures, drawn faces (Dec 5 2026)

argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
SP = os.path.abspath(argv[0]); WORK = os.path.dirname(SP); JS = json.load(open(SP))
from mathutils import Quaternion
JS['_work'] = WORK
import bt_cam; bt_cam.prepare(JS)   # named camera presets, chain, path, whips (Dec 9 2026) + pace limiter (Dec 10)
STILL = '--still' in argv or os.environ.get('MID')
ONLY = [int(x) for x in argv[argv.index('--shots')+1].split(',')] if '--shots' in argv else None
PART = tuple(int(v) for v in argv[argv.index('--part')+1].split('/')) if '--part' in argv else (0, 1)   # k/n: this process renders frames with f % n == k (one process per GPU)
EXT = 'jpg' if os.environ.get('BT_EXT') == 'jpg' else 'png'
FPS = JS.get('fps', 12); OUT = os.environ.get('OUT') or os.path.join(WORK, 'stills' if STILL else 'fr'); os.makedirs(OUT, exist_ok=True)
DP = os.path.join(WORK, 'durs.json'); DURS = json.load(open(DP)) if os.path.exists(DP) else [2.5]*len(JS['shots'])
CLOSE = 1.15; WIDE = 1.8
SCAN = os.environ.get('BT_SCAN', '1') != '0' and not JS.get('noScan'); SCAN_OUT = os.environ.get('SCAN_OUT') or os.path.join(WORK, 'scan')

def envelope(idx):
    p = os.path.join(WORK, 'audio', f's{idx:02d}.wav')
    if not os.path.exists(p): return None
    import soundfile as sf, numpy as np
    x, sr = sf.read(p); x = x.mean(1) if x.ndim > 1 else x; hop = int(sr/FPS/2); e = np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0, len(x), hop)])
    return (e/(e.max()+1e-9), FPS*2)
def mouth_open(env, t):
    if not env: return False
    e, r = env; i = int((t-0.05)*r)
    return 0 <= i < len(e) and e[i] > 0.28 and (i % 3 != 2 or e[i] > 0.6)

def lerp(a, b, u): return Vector(a).lerp(Vector(b), max(0, min(1, u)))

def crowd_list(cr):
    n = cr.get('n', 8); mode = cr.get('mode', 'grid'); out = []
    for k in range(n):
        if mode == 'ring':
            a = k/n*2*math.pi; r = cr.get('r', 4.2); out.append(dict(x=math.cos(a)*r, y=math.sin(a)*r, rz=math.degrees(a)-90, back=True))
        elif mode == 'line':
            out.append(dict(x=cr.get('x0', -6)+(cr.get('x1', 6)-cr.get('x0', -6))*k/max(1, n-1), y=cr.get('y0', 6), rz=cr.get('rz', 0)))
        else:
            cols = cr.get('cols', 4); r, c = divmod(k, cols); x0, x1 = cr.get('x0', -5), cr.get('x1', 5); y0, y1 = cr.get('y0', 6), cr.get('y1', 14)
            rows = max(1, math.ceil(n/cols)); out.append(dict(x=x0+(x1-x0)*c/max(1, cols-1)+(r % 2)*0.8, y=y0+(y1-y0)*r/max(1, rows-1), rz=cr.get('rz', 0)))
        o = out[-1]; o.update(pose=cr.get('pose', 'zstand'), cast=cr.get('cast', 'z'), anim=cr.get('anim'))
        if 'to_dy' in cr or 'to_dx' in cr: o['to'] = [o['x']+cr.get('to_dx', 0), o['y']+cr.get('to_dy', 0)]
        if 'face' in cr: o['face'] = cr['face']
    return out

FACES = bt_face.FaceCache(os.path.join(WORK, 'facecache'))
def avatar_actor(spec, tag, cid):
    """a bt_avatar character dressed up as an actor dict (arm + a 'face' marker on the head for bt_scan/rim)"""
    av = bt_avatar.load(spec['avatar'], tag=tag, scale=spec.get('scale', 1.0), eyewear=spec.get('eyewear'))
    fm = bpy.data.objects.new(tag+'_face', None); bpy.context.scene.collection.objects.link(fm)
    hb = av['arm'].data.bones['Head']; fm.parent = av['arm']
    fm.location = (hb.head_local+hb.tail_local)/2+Vector((0, -0.45, 0))   # rest head centre, toward the face (-Y); close enough for rays + rim
    ch = {'arm': av['arm'], 'av': av, 'face': fm}
    if spec.get('silhouette'):   # Dec 10 (reference: the black stalker with a white outline): mystery figure, no face
        silhouette(av['mesh']); return ch
    if spec.get('facekit', True) is not False:   # drawn expressive face replaces the avatar's fixed one
        fk = spec.get('facekit') if isinstance(spec.get('facekit'), dict) else {}
        bt_face.FACESTYLES[cid] = fk; ch['facedecal'] = bt_avatar.add_face(av, FACES.folder, cid)
    return ch

def silhouette(me):
    """pure black figure with a thin bright rim (Fresnel), like the horror reveal silhouettes of the big story channels"""
    m = bpy.data.materials.new('silhouette'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); fr = nt.nodes.new('ShaderNodeLayerWeight')
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.82; ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = 0.9; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(fr.outputs['Facing'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = 2.0
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    for i in range(len(me.data.materials)): me.data.materials[i] = m

def ghostify(me, col):
    """see-through glowing ghost: every material gets alpha + a cool emission tint (Henry the mailman)"""
    out = []
    for i, m in enumerate(list(me.data.materials)):
        if not m: continue
        g = m.copy(); g.name = m.name+'_ghost'; me.data.materials[i] = g
        bs = g.node_tree.nodes.get('Principled BSDF')
        if not bs: continue
        bs.inputs['Emission Color'].default_value = (*bt_lib.hexc(col), 1); bs.inputs['Alpha'].default_value = 0.82; bs.inputs['Emission Strength'].default_value = 0.35
        try: g.surface_render_method = 'BLENDED'
        except Exception: pass
        out.append(g)
    return out

def shot(idx):
    sh = JS['shots'][idx]; base = setup(); s = bpy.context.scene; random.seed(idx); FACES.imgs = {}   # new .blend per shot: old image datablocks are gone
    bt_world._CACHE.clear()   # model templates/materials of the last shot died with its .blend (props use them even without a set)
    look = sh.get('look', JS.get('look', 'day'))
    look = {'mafia': 'night'}.get(look, look)   # 'mafia' = night set + warm noir grade in bt_post
    SET = sh.get('set', JS.get('set')); WSET = SET in bt_world.WORLDS
    NOSET = os.environ.get('BT_NOSET') and SET != 'tiny_sink'   # the coded tiny set is cheap: keep it in previews
    if NOSET: world(None, 0, 1.0)
    else: world(sh.get('hdr', JS.get('hdr') if WSET else None), sh.get('hdrRot', JS.get('hdrRot', 0)), sh.get('hdrStrength', JS.get('hdrStrength', {'horror': 0.65, 'night': 0.4, 'winter_night': 0.35}.get(look, 1.0))))
    if NOSET:   # acting preview: characters + props only (the CPU can't raster the 4K set fast)
        bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, 0)); bpy.context.object.data.materials.append(mat('pvg', '#d8dce6', 0.9))
        bpy.ops.object.light_add(type='SUN'); bpy.context.object.data.energy = 3.0; bpy.context.object.rotation_euler = (0.9, 0.15, 0.6)
    elif WSET: bt_world.build(SET, look, sh); bt_world.winter_lights(look)
    elif SET: city(look, SET, sh.get('fog'))
    else: ground(sh.get('ground', 'asphalt' if look in ('horror', 'night') else 'sand'))
    if SET in ('school_track', 'elm_street', 'pov_home', 'pov_living', 'jungle') and (sh.get('banners') or sh.get('batons') or sh.get('medalBox')):
        import bt_track; bt_track.world_props(sh)   # Dec 16 Long #1 props (also in NOSET acting previews)
    if not WSET and not NOSET: lights(look)
    TROT = []   # trotting animal props
    MOVERS = []   # props that drive: (obj, start, end, dur, t0)
    MAILBOXES = []; GSTEPS = []; PORCH = []; BALLS = []; MONSTERS = []; TEDDIES = []; RAIL = []; VFX = []
    HOLES = []
    SNOWMEN = []  # (root, parts, spec): spec may have to/toDur/toAt, turn [t, deg], sink [t, dur], wobble
    RIMO = rim_light(look) if sh.get('rim', JS.get('rim', True)) else None
    if RIMO: RIMO.visible_glossy = False   # the rim area light showed as white squares mirrored in ice/wet floors
    import bt_style as _bs
    KEYO = _bs.key_light(look, sh.get('keyE', JS.get('keyE'))) if sh.get('key', JS.get('key', True)) else None
    for p in sh.get('props', []):
        if p.get('type') == 'speakers': speakers(p.get('y', 3), p.get('x', 4.5))
        elif p.get('type') == 'rule_board': rule_board(p.get('text', 'NEW RULE'), p.get('num', 'RULE #01'), (p.get('x', 3), p.get('y', 2), 0), p.get('rz', -20), p.get('s', 1))
        elif p.get('type') == 'cap':
            m = mat('capp', p.get('c', '#2a6ad8'), 0.6); _cube((1.3, 1.25, 0.35), (p['x'], p['y'], 0.18), m); _cube((1.0, 0.6, 0.08), (p['x']-0.1, p['y']-0.85, 0.05), m)
        elif p.get('type') == 'box': _cube((p['sx'], p['sy'], p['sz']), (p['x'], p['y'], p.get('z', p['sz']/2)), mat('box', p.get('c', '#4a3020'), p.get('r', 0.6)))
        elif p.get('type') == 'redlight':
            bpy.ops.object.light_add(type='POINT', location=(p['x'], p['y'], p.get('z', 4))); L = bpy.context.object; L.data.energy = p.get('e', 1500); L.data.color = (1, 0.1, 0.08); L.data.use_shadow = False
        elif p.get('type') == 'car':
            o = black_car(p.get('x', 0), p.get('y', 0), p.get('rz', 0), p.get('c', '#0b0b0e'), p.get('lights', False))
            if p.get('to'): MOVERS.append((o, Vector((p.get('x', 0), p.get('y', 0), 0)), Vector((p['to'][0], p['to'][1], 0)), p.get('toDur', 2.0), p.get('toAt', 0.0)))
        elif p.get('type') == 'envelope': envelope_prop(p.get('x', 0), p.get('y', 0), p.get('z', 0.02), p.get('rz', 0), True, p.get('s', 1))
        elif p.get('glb'): glb(p['glb'], (p.get('x', 0), p.get('y', 0), p.get('z', 0)), p.get('s', 1), p.get('rz', 0), p.get('recolor'))
        elif p.get('type') == 'model':
            o = bt_world.place(p['path'], (p.get('x', 0), p.get('y', 0), p.get('z', 0)), p.get('rz', 0), p.get('height'), p.get('length'), name=p.get('name', 'model'), snow=p.get('snow', True))
            if o and (p.get('to') or p.get('trot')):   # Dec 17 Long #2: a dog that trots along a path (hop + sway), turns where it goes
                pts = [(p.get('x', 0), p.get('y', 0))]+[tuple(v) for v in p.get('via', [])]+([tuple(p['to'])] if p.get('to') else [])
                TROT.append((o, pts, p.get('toDur', 2.0), p.get('toAt', 0.0), p.get('z', 0), p.get('face', 90), p.get('hop', 0.35), p.get('z1')))
        elif p.get('type') == 'hole':
            objs = bt_world.ice_hole((p.get('x', 0), p.get('y', 0)), p.get('r', 4.5))
            if p.get('at') is not None:   # Dec 11: the ice breaks open at t (scales out from the centre)
                hr = bpy.data.objects.new('holeroot', None); s.collection.objects.link(hr); hr.location = (p.get('x', 0), p.get('y', 0), 0); bpy.context.view_layer.update()
                for o in objs: mw = o.matrix_world.copy(); o.parent = hr; o.matrix_world = mw
                HOLES.append((hr, p))
        elif p.get('type') == 'thinice':   # Dec 11: darker, glassy thin-ice patch with white cracks
            r_ = p.get('r', 10); bpy.ops.mesh.primitive_circle_add(radius=r_, vertices=40, fill_type='NGON', location=(p.get('x', 0), p.get('y', 0), 0.045)); o = bpy.context.object
            o.data.materials.append(mat('thinice', p.get('c', '#3f6688'), 0.04)); o['world'] = 1; cm = mat('icecrack', '#f2f8ff', 0.3)
            for k_ in range(int(p.get('cracks', 9))):
                a_ = k_*2.39996; L_ = r_*random.Random(k_).uniform(0.45, 0.95)
                o = _cube((0.12, L_, 0.03), (p.get('x', 0)+math.cos(a_)*L_/2, p.get('y', 0)+math.sin(a_)*L_/2, 0.06), cm); o.rotation_euler = (0, 0, a_-math.pi/2); o['world'] = 1
        elif p.get('type') == 'bprints': bt_world.back_prints(p['p0'], p['p1'], p.get('step', 1.5), p.get('s', 1.0))
        elif p.get('type') == 'scarf': bt_world.scarf_prop((p.get('x', 0), p.get('y', 0), p.get('z', 0.12)), p.get('rz', 0), p.get('s', 1.0))
        elif p.get('type') == 'snowman':
            root, parts = bt_world.snowman((p.get('x', 0), p.get('y', 0), p.get('z', 0)), p.get('rz', 0), p.get('scarf', True), p.get('goggles', False), p.get('hat', True), p.get('s', 1.0))
            SNOWMEN.append((root, parts, p))
        elif p.get('type') == 'mailbox':   # flag [t] rises, glow [t, dur] lights it blue
            root, parts = bt_world.mailbox((p.get('x', 0), p.get('y', 0), p.get('z', 0)), p.get('rz', 0), p.get('s', 1.0)); MAILBOXES.append((parts, p))
        elif p.get('type') == 'ghoststeps':   # footprints appearing one by one from t0 at 'rate' prints/s
            GSTEPS.append((bt_world.ghost_steps(p['p0'], p['p1']), p))
        elif p.get('type') == 'porchlight':   # off: t when it switches off
            PORCH.append((bt_world.porch_light((p.get('x', 0), p.get('y', 0))), p))
        elif p.get('type') == 'ball':   # basketball: dribble at (x,y) until 'shot' [t, dur] flies it into 'to' (rim), then drops
            import bt_toon; BALLS.append((bt_toon.ball(), p))
        elif p.get('type') == 'bike':   # parked / dropped bicycle (bt_ride)
            import bt_ride; b = bt_ride.bike(p.get('c', '#e83a3a')); o = b['root']; k = p.get('s', 1.0)
            o.location = (p.get('x', 0), p.get('y', 0), p.get('z', 0)+(0.18*k if p.get('fall') else 0)); o.scale = (k, k, k)
            o.rotation_euler = (0, math.radians(84) if p.get('fall') else 0, math.radians(p.get('rz', 0)))
            if p.get('to'): MOVERS.append((o, Vector((p.get('x', 0), p.get('y', 0), o.location.z)), Vector((p['to'][0], p['to'][1], o.location.z)), p.get('toDur', 2.0), p.get('toAt', 0.0)))
        elif p.get('type') == 'monster':
            import bt_ride; R = bt_ride.monster((p.get('x', 0), p.get('y', 0), p.get('z', 0)), p.get('rz', 0) if isinstance(p.get('rz'), (int, float)) else 0, p.get('s', 1.0))
            if p.get('hold'): bt_ride.monster_hold(R, p['hold'])
            if p.get('bike'):
                b = bt_ride.bike('#40b0ff', 'mo_bike'); b['root'].parent = R['root']; b['root'].scale = (4.2, 4.2, 4.2); b['root'].location = (0, 0, -6.6)
                R['bike'] = b
            MONSTERS.append((R, p))
        elif p.get('type') == 'teddy':
            import bt_ride; o = bt_ride.teddy((p.get('x', 0), p.get('y', 0), p.get('z', 0)), p.get('rz', 0), p.get('s', 1.0))
            if p.get('fall'): o.rotation_euler = (math.radians(-80), 0, math.radians(p.get('rz', 0)))
            TEDDIES.append((o, p))
        elif p.get('type') == 'boot': bt_world.boot((p.get('x', 0), p.get('y', 0), p.get('z', 0)), p.get('rz', 0), p.get('s', 1.0))
        elif p.get('type') == 'train':   # bt_rail: loco + wagons, drives along +Y with 'to'
            import bt_rail; o = bt_rail.train(p)
            if p.get('to'): MOVERS.append((o, o.location.copy(), Vector((p['to'][0], p['to'][1], o.location.z)), p.get('toDur', 2.0), p.get('toAt', 0.0)))
        elif p.get('type') in ('clock', 'radio', 'birds', 'logs', 'crates', 'redblink', 'bulb', 'bomb', 'wire', 'rope', 'boots', 'detonator', 'prints'):
            import bt_rail; r = bt_rail.make_prop(p)
            if r: RAIL.append(r)
        elif p.get('type') == 'vdb':   # bt_vfx: real CC0 explosion / fire / smoke VDB sequence
            import bt_vfx; r = bt_vfx.vdb(p)
            if r: VFX.append(r)
        elif p.get('type') == 'letter':
            o = bt_lib.envelope_prop(p.get('x', 0), p.get('y', 0), p.get('z', 0.02), p.get('rz', 0), p.get('glow', False), p.get('s', 1))
    cast = dict(JS.get('cast', {})); cast.setdefault('watcher', WATCHER); actors = []
    entries = [dict(c) for c in sh.get('chars', [])]
    if sh.get('crowd'): entries += crowd_list(sh['crowd'])
    many = len(entries) > 6
    for k, e in enumerate(entries):
        cid = e.get('cast', e.get('id', 'max')); spec = bt_cast.resolve(dict(cast.get(cid, {})))
        if 'pose' not in e and spec.get('pose'): e['pose'] = spec['pose']   # cast default pose (nerd holds books, mafia carries the gun)
        if spec.get('variants') and k:  # vary zombie colours a little
            rnd = random.Random(k); f = lambda h, d: '#%02x%02x%02x' % tuple(max(0, min(255, int(h[i:i+2], 16)+rnd.randint(-d, d))) for i in (1, 3, 5))
            spec['skin'] = f(spec.get('skin', '#9aa88a'), 14); spec['shirt'] = f(spec.get('shirt', '#5a5048'), 30)
            if spec.get('faces'): spec['face'] = spec['faces'][k % len(spec['faces'])]
        if spec.get('avatar'):   # real Roblox avatar (bt_avatar): acting comes from Roblox animations, faces are the avatar's own
            ch = avatar_actor(spec, f'{cid}{k}', cid); ch['e'] = e; ch['ph'] = k*0.7; actors.append(ch)
            if e.get('ride'):
                import bt_ride; bt_ride.attach_rider(ch, e['ride'])
            if spec.get('ghost'):
                ch['ghostmat'] = ghostify(ch['av']['mesh'], spec.get('ghostc', '#8fd0ff'))
                fd = ch.get('facedecal')
                if fd: fd['bsdf'].inputs['Emission Strength'].default_value = 0.35
            continue
        ch = make_char(base, f'{cid}{k}', spec, e.get('face'), light=many and k > 1); ch['e'] = e; ch['ph'] = k*0.7; actors.append(ch)
        if spec.get('variants') and k:
            sc = random.Random(k*7).uniform(0.9, 1.08); ch['arm'].scale = (sc, sc, sc)
            if e.get('pose') == 'zstand' and k % 3 == 1: e['pose'] = 'zstand2'
        if e.get('talk'):
            mo = e.get('mouth', spec.get('mouth', ['Cheerful Grin', 'Happy D Face'])); ch['mouth'] = mo; ch['env'] = envelope(idx)
    if sh.get('watcher'):
        w = sh['watcher']; ch = make_char(base, 'watcher', cast['watcher'], light=True); ch['e'] = dict(x=w[0], y=w[1], rz=w[2] if len(w) > 2 else 0, pose='idle', back=True); ch['ph'] = 0; actors.append(ch)
    D = DURS[idx]; WAV = os.path.join(WORK, 'audio', f's{idx:02d}.wav'); W = bt_act.words(sh.get('line', ''), WAV, D)
    ids = [a['e'].get('id') for a in actors if a['e'].get('id')]; ENV = bt_perform.envelope(WAV, FPS)
    for k, ch in enumerate(actors):
        if ch.get('av'):
            ch['perf'] = bt_perform.Performer({'av': ch['av'], 'face': ch.get('facedecal')}, ch['e'], sh, idx, W, D, ids, ENV, FACES,
                                              ch['e'].get('cast', ch['e'].get('id', 'x')), seed=idx*31+k)
    import bt_label   # floating name / level / hidden tags (Dec 9 2026)
    for k, ch in enumerate(actors):
        tg = ch['e'].get('tag') or ('random' if sh.get('crowdTags') and not ch['e'].get('id') else None)
        if tg:
            av = ch.get('av'); ch['tagtop'] = (av['info']['zt']*ch['e'].get('scale', 1.0) if av else 5.4)+0.7
            ch['label'] = bt_label.make(tg, f'lb{k}', W, D, seed=idx*101+k)
    cam = sh['cam']; C = render_setup(JS)
    for o in bpy.data.objects:   # helper fill/rim lights light the actors but never appear as reflections
        if o.type == 'LIGHT' and o.name.startswith(('rimcam', 'Spot')): o.visible_glossy = False
    if SET: C.data.dof.aperture_fstop = cam.get('fstop', 5.6); C.data.clip_end = 1500
    C.data.lens = cam.get('lens', 30)
    K = cam.get('dist', CLOSE if cam.get('lens', 30) >= 34 else WIDE)
    P = []
    for j in (0, 1):
        L = Vector(cam['l%d' % j]); p = L+(Vector(cam['p%d' % j])-L)*K; p.z = max(cam.get('floorZ', 0.0)+0.7, p.z); P.append(p)
    lamps = sorted([o for o in bpy.data.objects if o.type == 'LIGHT' and o.name.startswith('lamp_')], key=lambda o: (o.location-P[0]).length)
    for o in lamps[sh.get('maxLamps', 24 if GPU else 6):]: bpy.data.objects.remove(o)   # EEVEE cost grows with every light (Cycles copes with many)
    n = max(1, round(D*FPS))
    STEP = int(os.environ.get('BT_STEP', '1'))   # acting preview: every STEP-th frame
    if os.environ.get('BT_ENGINE') == 'WORKBENCH': bt_lib.wb_colors()   # Dec 17: real colours in the animatic
    frames = [int(n*0.6)] if STILL else [f for f in range(n) if f % PART[1] == PART[0] and f % STEP == 0]; T0 = time.time(); done = 0
    def cam_pose(f):
        """camera position, look point and roll at (possibly fractional) frame f: preset/path/orbit + ease + handheld + shake + whips"""
        tr = f/FPS; t = tr*sh.get('slow', 1.0); u = f/max(1, n-1); e_ = bt_cam.ease(cam, u)
        if cam.get('path'): p, l = bt_cam.path_at(cam, e_); p = Vector(p); l = Vector(l)
        else: p = lerp(P[0], P[1], e_); l = lerp(cam['l0'], cam['l1'], e_)
        if cam.get('orbit') and not cam.get('path'):
            a = math.radians(cam['orbit'][0]+(cam['orbit'][1]-cam['orbit'][0])*e_); r = cam.get('r', 10); L0 = Vector(l)
            p = L0+Vector((math.sin(a)*r, -math.cos(a)*r, cam.get('h', 2)))
        hh = cam.get('hand', 0.07 if look in ('horror', 'night') else 0.03)
        if hh: p = p+Vector((math.sin(tr*1.3+idx)*1.0+math.sin(tr*3.1)*0.4, 0, math.sin(tr*1.7+idx*2)*0.8+math.sin(tr*2.9)*0.3))*hh; l = Vector(l)+Vector((math.sin(tr*1.1)*0.5, 0, math.sin(tr*1.5)*0.4))*hh
        for ts in cam.get('shake', []):
            k = t-ts
            if 0 < k < 0.3: p = p+Vector((math.sin(k*80)*0.15, 0, math.cos(k*90)*0.12))*(1-k/0.3)
        l = Vector(bt_cam.whip(cam, list(p), list(l), tr, D))
        return p, l, bt_cam.roll_at(cam, e_)
    def put_cam(p, l, rl):
        aim(C, p, l)
        if rl: C.rotation_euler = (C.rotation_euler.to_quaternion() @ Quaternion((0, 0, 1), math.radians(rl))).to_euler()
    BLUR = bt_cam.wants_blur(cam) if cam.get('blur') is not False else False
    if cam.get('blur') is None and not BLUR:   # auto: fast camera (> 0.9 units/frame) gets motion blur
        BLUR = any((cam_pose(f+1)[0]-cam_pose(f)[0]).length > 0.9 for f in range(0, n, max(1, n//12)))
    if BLUR: s.render.use_motion_blur = True; s.render.motion_blur_shutter = cam.get('shutter', 0.5)
    def state(f, extras=True):
        """put the whole scene (camera, actors, snowmen, cars, fx) at frame f; returns camera position + look point"""
        tr = f/FPS; t = tr*sh.get('slow', 1.0); clear_fx()
        p, l, rl = cam_pose(f)
        others = dict(sh.get('_offscreen', {}))   # off-screen characters (targets of aims / looks / points)
        for ch in actors:
            e = ch['e']
            if e.get('id'): x_, y_, *_ = bt_orient.travel(e, t); others[e['id']] = [x_, y_, 4.4]
        for ch in actors:
            e = ch['e']; st = bt_orient.actor_state(e, t, list(p), others); x, y, rz = st['x'], st['y'], st['rz']
            face = None
            for at, fc in e.get('faceAt', []):
                if t >= at: face = fc
            if ch.get('mouth'): face = ch['mouth'][1] if mouth_open(ch['env'], tr) else (face or ch['mouth'][0])
            if ch.get('av'):   # Roblox avatar: word-timed acting (bt_act plan -> bt_perform), drawn face, gaze, lip flap
                av = ch['av']; av['arm'].location = (x, y, 0); av['arm'].rotation_euler = (0, 0, math.radians(rz))
                if e.get('emote'): bt_avatar.pose(av, bt_avatar.emote(e['emote']), t*st['ts']+ch['ph'], speed=e.get('animSpeed', 1.0))
                else: ch['perf'].frame(t, st, list(p), others)
                if e.get('z') or e.get('sink'):   # Dec 11: stand lower (in water) / sink through broken ice [t, dur, depth]
                    dz = e.get('z', 0.0)
                    if e.get('sink'):
                        sk = list(e['sink'])+[3.2]; kk = max(0, min(1, (t-sk[0])/max(0.05, sk[1]))); dz -= sk[2]*kk*kk*(3-2*kk)
                        if kk >= 1: dz += math.sin(t*4.2+ch['ph'])*0.12
                    av['arm'].location.z += dz
                if ch.get('bike'):
                    import bt_ride; _x, _y, _m, kk, dd = bt_orient.travel(e, t); dist = kk*math.hypot(dd[0], dd[1]) if dd else 0.0
                    bt_ride.spin(ch['bike'], dist+t*e.get('pedal', 0), ch['bike']['k'])
                continue
            if face: set_face(ch, face)
            a = e.get('anim')
            if a:
                ta = t-e.get('animStart', 0)+ch['ph']*0.3*bool(e.get('loop', True))
                drive(ch, sample(a, max(0, ta), loop=e.get('loop', True)), (x, y, 0), rz, root=not e.get('loop', True))
            else:
                if 'em' in ch: mute(ch, True)
                pz = st['pose']; tp = t*st['ts']; ch['arm'].location = (x, y, bt_lib.bounce(pz, tp, ch['ph'])); ch['arm'].rotation_euler = (0, 0, math.radians(rz)); bt_lib.apply_pose(ch, pz, tp, ch['ph'])
        for root, parts, sp in SNOWMEN:   # a snowman that comes alive: head turns, it glides/walks, sinks through the ice
            x0, y0 = sp.get('x', 0), sp.get('y', 0); x, y, z = x0, y0, sp.get('z', 0)
            if sp.get('to'):
                k = max(0, min(1, (t-sp.get('toAt', 0))/max(0.1, sp.get('toDur', 2.0)))); k = k*k*(3-2*k); x, y = x0+(sp['to'][0]-x0)*k, y0+(sp['to'][1]-y0)*k
                if 0 < k < 1 and sp.get('hop', True): z += abs(math.sin(t*9))*0.35
            if sp.get('sink'):
                k = max(0, min(1, (t-sp['sink'][0])/sp['sink'][1])); z -= k*k*9; root.rotation_euler.y = math.radians(k*18)
            root.location = (x, y, z)
            mv = sp.get('to') and 0 < (t-sp.get('toAt', 0))/max(0.1, sp.get('toDur', 2.0)) < 1
            if mv and math.hypot(sp['to'][0]-x0, sp['to'][1]-y0) > 0.3 and not sp.get('backwards'): srz = bt_orient.ang_to([x0, y0, 0], [sp['to'][0], sp['to'][1], 0])
            else: srz, _ = bt_orient.target_rz(sp, [x, y, 0], list(p), others)
            root.rotation_euler.z = math.radians(srz)   # snowmen face the camera unless told otherwise (ep.1 showed only backs)
            if sp.get('appear'):   # pops into existence (scale up with a little overshoot)
                k = max(0, min(1, (t-sp['appear'][0])/sp['appear'][1])); k = 1+math.sin(k*math.pi)*0.12 if k < 1 and k > 0.6 else k/0.6 if k <= 0.6 else 1; root.scale = (max(1e-3, k*sp.get('s', 1)),)*3
            if sp.get('turn'):
                k = max(0, min(1, (t-sp['turn'][0])/0.6)); parts['head'].rotation_euler = (0, 0, math.radians(sp['turn'][1]*k*k*(3-2*k)))
            if sp.get('wobble'): root.rotation_euler.x = math.radians(math.sin(t*7)*sp['wobble'])
            for ts_ in sp.get('sneeze', []):   # Dec 11: a big comic sneeze (whole body jolts, head snaps forward)
                k = t-ts_
                if 0 <= k < 0.6: root.rotation_euler.x += math.radians(math.sin(k*30)*16*(1-k/0.6)); root.location.z += math.sin(min(k, 0.25)/0.25*math.pi)*0.8
            if sp.get('burst'):   # Dec 11: the snow falls off (balls roll/fall outwards) and the snowman is gone
                k = (t-sp['burst'][0])/max(0.05, sp['burst'][1])
                if '_b' not in sp: sp['_b'] = {nm: tuple(o.location) for nm, o in parts.items()}
                for j_, (nm, o) in enumerate(parts.items()):
                    bx, by, bz = sp['_b'][nm]; kk = max(0, min(1, k))
                    a_ = j_*2.4; o.location = (bx+math.cos(a_)*kk*2.6, by+math.sin(a_)*kk*2.6, max(0.4 if nm in ('b0', 'b1', 'head') else 0.1, bz-kk*kk*bz))
                    o.scale = (max(1e-3, 1-kk*0.55),)*3
                if k >= 1.6: root.scale = (1e-3,)*3
            if not sp.get('turn') and not sp.get('still'): parts['head'].rotation_euler = (0, math.radians(math.sin(t*1.7+x0)*4), math.radians(math.sin(t*0.9+y0)*8))   # alive: slow head sway
        for R, sp in MONSTERS:
            import bt_ride; bt_ride.monster_frame(R, sp, t, list(p), others)
            if R.get('bike'): bt_ride.spin(R['bike'], t*20, 4.2)
        for o, sp in TEDDIES:   # appear at 'at', gone at 'until'
            vis = t >= sp.get('at', -1) and t < sp.get('until', 1e9); o.scale = (sp.get('s', 1.0),)*3 if vis else (0.001,)*3
        for parts, sp in MAILBOXES:
            k = 0 if 'flag' not in sp else max(0, min(1, (t-sp['flag'])/0.5)); k = k*k*(3-2*k)
            parts['flag'].rotation_euler.x = math.radians(-90+90*k)
            g = sp.get('glow'); kg = 0 if not g else max(0, min(1, (t-g[0])/max(0.05, g[1] if len(g) > 1 else 0.6)))
            if g: kg *= 0.85+0.15*math.sin(t*9)
            bs = parts['mat'].node_tree.nodes.get('Principled BSDF')
            if bs: bs.inputs['Emission Strength'].default_value = 0.7*kg
            parts['light'].data.energy = 450*kg
        for b, sp in BALLS:
            x0, y0 = sp.get('x', 0), sp.get('y', 0); h = sp.get('h', 2.2); rate = sp.get('rate', 2.6)
            sh_ = sp.get('shot'); tgt = Vector(sp.get('to', [19.9, -16, 12.2]))
            if sh_ and t >= sh_[0]:
                k = (t-sh_[0])/max(0.1, sh_[1]); a = Vector((x0, y0, 6.2))
                if k <= 1: q = a.lerp(tgt, k); q.z += math.sin(k*math.pi)*sp.get('arc', 7)*(1 if sp.get('make', True) else 1.15); b.location = q; b.rotation_euler = (k*9, 0, 0)
                else:
                    u = min(1, (k-1)*sh_[1]/0.6); b.location = tgt+Vector((0, 0, -u*u*11.6)) if sp.get('make', True) else tgt+Vector((1.5*u, -2*u, -u*u*11.6)); b.location.z = max(0.62, b.location.z)
            else:
                ph = (t*rate) % 1.0; z = 0.62+(1-(2*ph-1)**2)*h; b.location = (x0, y0, z); b.rotation_euler = (t*6, 0, 0)
        for hr, hp_ in HOLES:
            kk = max(0, min(1, (t-hp_['at'])/0.22)); hr.scale = (max(1e-3, kk), max(1e-3, kk), 1)
        for (bulb, L), sp in PORCH:
            k = 1.0 if 'off' not in sp else 1-max(0, min(1, (t-sp['off'])/0.35))
            L.data.energy = 900*k; bs = bulb.node_tree.nodes.get('Principled BSDF')   # bulb = its material
            if bs: bs.inputs['Emission Strength'].default_value = 6.0*k
        for steps, sp in GSTEPS:
            for i, o in enumerate(steps): o.scale = ((0.32, 0.75, 1) if t >= sp.get('t0', 0)+i/sp.get('rate', 2.5) else (0.001,)*3)
        for ch in actors:   # ghosts fade in/out (alpha + glow)
            gm = ch.get('ghostmat')
            if not gm: continue
            e = ch['e']; a = 1.0
            if e.get('appear'): a = min(a, max(0, min(1, (t-e['appear'][0])/e['appear'][1])))
            if e.get('fade'): a = min(a, 1-max(0, min(1, (t-e['fade'][0])/e['fade'][1])))
            for m in gm:
                bs = m.node_tree.nodes.get('Principled BSDF')
                bs.inputs['Alpha'].default_value = 0.82*a; bs.inputs['Emission Strength'].default_value = 0.35*a
            fd = ch.get('facedecal')
            if fd: fd['mul'].inputs[1].default_value = 0.9*a; fd['bsdf'].inputs['Emission Strength'].default_value = 0.35*a
        if RAIL:
            import bt_rail; bt_rail.frame(RAIL, t)
        if VFX:
            import bt_vfx; bt_vfx.frame(VFX, t)
        if SET == 'tiny_sink':
            import bt_tiny; bt_tiny.frame(t, actors)
        if SET in ('pov_living', 'pov_home') and not NOSET:
            import bt_home; bt_home.frame(t, sh)
        if SET in ('school_track', 'elm_street', 'pov_home'):   # Dec 16 Long #1: baton drop, tipping bins, medal box lid, scoreboard flash
            import bt_track; bt_track.frame(t, sh)
        if SET == 'jungle' and not NOSET:   # Dec 17 Long #2: ribbons, trap net, falling tree, ravine water, rain
            import bt_jungle; bt_jungle.frame(t, sh)
        if SET == 'pov_lunch':   # rain/dust + the juice squirt (the squirt also shows in NOSET previews)
            import bt_school
            if NOSET: bt_school.frame_fx(t, sh)
            else: bt_school.frame(t, sh)
        for o, pts, dd, t0, z0, rz0, hop, z1 in TROT:
            u = max(0.0, min(1.0, (t-t0)/max(0.1, dd))); moving = 0 < (t-t0) < dd and len(pts) > 1
            if len(pts) > 1:
                L = [math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1]) for i in range(len(pts)-1)]; d = u*sum(L); i = 0
                while i < len(L)-1 and d > L[i]: d -= L[i]; i += 1
                k = d/max(1e-6, L[i]); x = pts[i][0]+(pts[i+1][0]-pts[i][0])*k; y = pts[i][1]+(pts[i+1][1]-pts[i][1])*k
                o.location.x, o.location.y = x, y; o.rotation_euler.z = math.atan2(pts[i+1][1]-pts[i][1], pts[i+1][0]-pts[i][0])+math.radians(rz0)
            zb = z0+((z1-z0)*u if z1 is not None else 0.0)   # lifted (out of the water)
            o.location.z = zb+(abs(math.sin(t*9.0))*hop if moving and z1 is None else abs(math.sin(t*2.2))*0.04)
            o.rotation_euler.x = math.sin(t*9.0)*0.06 if moving else 0.0
        for o, a0, a1, dd, t0 in MOVERS:   # cars ease out to a stop at 'to'
            k = max(0, min(1, (t-t0)/max(0.1, dd))); k = 1-(1-k)**2; o.location = a0.lerp(a1, k)
        for fx in (sh.get('fx', []) if extras else []):
            if fx['type'] == 'sparks': sparks(fx['t'], fx['pos'], t)
            if fx['type'] == 'flicker': lamp_state(1, tr, fx.get('t0', 0) <= tr <= fx.get('t1', 99))
            if fx['type'] == 'lightsout': lamp_state(1-max(0, min(1, (tr-fx.get('t', 0))/fx.get('dur', 1.0))))
            if fx['type'] == 'dark': lamp_state(0)
            if fx['type'] == 'lightson': lamp_state(max(0, min(1, (tr-fx.get('t', 0))/fx.get('dur', 1.0))))
            if fx['type'] == 'muzzle':
                for q, ch in enumerate(actors):
                    if ch.get('tip'): muzzle(ch, t, [x+q*fx.get('stagger', 0.07) for x in fx['times']])
            if fx['type'] == 'impact':
                for x in fx['times']: sparks(x, fx['pos'], t)
        put_cam(p, l, rl)
        LZ = lambda ff: bt_cam.lens_at(cam, bt_cam.ease(cam, ff/max(1, n-1)))   # Dec 16: 'lens1' = zoom inside the shot
        if cam.get('lens1') is not None: C.data.lens = LZ(f)
        if BLUR and extras:   # camera keys at the neighbouring frames so the renderer blurs the move (scene frame never changes)
            F0 = s.frame_current; C.animation_data_clear()
            if cam.get('lens1') is not None: C.data.animation_data_clear()
            for df in (-1, 1, 0):
                q, lq, rq = cam_pose(f+df); put_cam(q, lq, rq); C.keyframe_insert('location', frame=F0+df); C.keyframe_insert('rotation_euler', frame=F0+df)
                if cam.get('lens1') is not None: C.data.lens = LZ(f+df); C.data.keyframe_insert('lens', frame=F0+df)
        ids = {ch['e'].get('id'): ch for ch in actors if ch['e'].get('id')}
        for ch in actors:
            tg = ch['e'].get('look')
            if not tg or ch['e'].get('anim') or ch.get('av'): continue
            if tg == 'cam': tp = p
            elif isinstance(tg, str) and tg in ids: tp = ids[tg]['arm'].location+Vector((0, 0, 4.4))
            elif isinstance(tg, (list, tuple)): tp = Vector((tg[0], tg[1], tg[2] if len(tg) > 2 else 4.4))
            else: continue
            look_at(ch, tp, ch['e'].get('lookAmt', 1.0))
        for ch in actors:
            if ch.get('label'): bt_label.frame(ch['label'], ch['arm'].location+Vector((0, 0, ch['tagtop'])), p, t, f)
        if RIMO and actors:
            grp = actors[:3]; cen = sum((c['arm'].location for c in grp), Vector((0, 0, 0)))/len(grp); place_rim(RIMO, cen, p)
        if KEYO and actors:
            grp = actors[:3]; cen = sum((c['arm'].location for c in grp), Vector((0, 0, 0)))/len(grp); _bs.place_key(KEYO, cen, p, side=1 if idx % 2 else -1)
        if extras and sh.get('dust', JS.get('dust')): dust(p, tr)
        if extras and not NOSET and sh.get('snow', JS.get('snow')): bt_world.snowfall(p, tr+idx*3.1, sh.get('snowN', JS.get('snowN', 160)))
        if actors: C.data.dof.focus_distance = max(1, (actors[0]['arm'].location+Vector((0, 0, 3))-p).length)
        return p, l
    if SCAN: bt_scan.scan_shot(idx, sh, JS, lambda f: state(f, extras=False), actors, SNOWMEN, C, n, P, cam, look, SCAN_OUT)
    for f in frames:
        fn = f'{OUT}/s{idx:02d}_{f:04d}.{EXT}'
        if os.path.exists(fn) and not STILL: continue
        state(f)
        bpy.context.view_layer.update(); s.render.filepath = fn; bpy.ops.render.render(write_still=True); done += 1
    if done: print(f'shot {idx}: {done} frames, {(time.time()-T0)/done:.1f}s/frame', flush=True)

for i in (ONLY if ONLY is not None else range(len(JS['shots']))): shot(i)
if SCAN and (ONLY is None) and PART[0] == 0:
    ne, txt = bt_scan.summary(SCAN_OUT, len(JS['shots'])); print('SCAN SUMMARY\n' + txt, flush=True)
if STILL:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-pattern_type', 'glob', '-i', f'{OUT}/s*.{EXT}', '-vf',
                    f"scale=216:-1,drawtext=text='%{{n}}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=5x{-(-len(JS['shots'])//5)}", f'{OUT}/sheet.jpg'])
    print('sheet', f'{OUT}/sheet.jpg')
