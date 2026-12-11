# bt_scan.py - the director's eye INSIDE the real Blender scene (runs per shot, before its frames render).
# Why: bt_check.py works on a hand-written map of each set and cannot see lights or materials. Snowman ep.1
# stills still had a camera inside a pine (face hidden by needles), subjects cut at the frame edge, rim-light
# squares mirrored in the ice, and a flat blue curtain shot. This pass looks at the actual geometry:
#   1. rays from the camera to every subject's face (3 moments of the shot): what blocks it is named
#   2. camera inside a mesh / something right in front of the lens / forbidden zone of the set
#   3. framing with the real camera: face out of frame, subject cut at the left/right edge
#   4. AUTO-FIX: tries dolly in/out, raise, small orbits (and r/h for orbit shots) and keeps the first clean camera
#   5. tiny preview render: too dark / too bright / blown highlights -> per-shot exposure correction
# Result per shot: <SCAN_OUT>/sNN.json + one line in the log. With 2 GPU processes the first one scans and the
# other reuses its json (same camera + exposure in every frame, no flicker).
import bpy, math, os, json, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import bt_check

SKIP = ('flake_', 'fx_', 'fogbox', 'rimcam', 'dust', 'snowfall')
SAMPLES_U = (0.1, 0.5, 0.9)

def _top(o):
    while o.parent: o = o.parent
    return o
def _skip(o): return o is None or o.name.startswith(SKIP) or o.hide_render

def first_block(scene, dg, a, b, targets):
    """first object between a and b that is not a subject or a see-through helper; None when clear"""
    d = b-a; L = d.length; dv = d.normalized(); o = a.copy(); gone = 0.0
    for _ in range(16):
        hit, loc, nrm, _i, obj, _m = scene.ray_cast(dg, o, dv, distance=max(0.01, L-gone))
        if not hit: return None
        if _top(obj).name in targets: return None
        if _skip(obj): step = (loc-o).length+0.03; gone += step; o = loc+dv*0.03; continue
        return obj
    return None

def inside_mesh(scene, dg, p):
    back = 0
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        d = Vector(d); hit, loc, nrm, _i, obj, _m = scene.ray_cast(dg, p, d, distance=80)
        if hit and not _skip(obj) and nrm.dot(d) > 0: back += 1; last = obj
    return last if back >= 3 else None

def subjects(actors, snowmen):
    """(name, target root names, face point fn, half width) for everything the viewer must see"""
    out = []
    for ch in actors:
        e = ch['e']
        if e.get('bg') or e.get('back') or e.get('anim') == 'crowd' or str(e.get('id', '')).startswith('crowd') or ch['arm'].name.startswith('watcher'): continue
        if not ch.get('face'): continue
        out.append((e.get('id', ch['arm'].name), {ch['arm'].name}, lambda ch=ch: ch['face'].matrix_world.translation.copy(), 1.25, lambda ch=ch: ch['arm'].scale.x > 0.01))
    for root, parts, sp in snowmen:
        if sp.get('scenery'): continue   # snow03: snowmen that are set dressing, not subjects (scan reframed shots onto them)
        s = sp.get('s', 1.0)
        out.append((sp.get('id', 'snowman'), {root.name}, lambda parts=parts: parts['head'].matrix_world.translation.copy(), 2.3*s,
                    lambda root=root: root.scale.x > 0.3 and root.location.z > -3))
    return out

def evaluate(scene, C, state, n, subs, set_name):
    """run the shot at 3 moments -> (errors, warnings) lists of text"""
    dg = None; E, W = [], []
    for u in SAMPLES_U:
        f = int(round(u*(n-1))); p, l = state(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        why = bt_check.cam_forbidden(set_name, tuple(p))
        if why: E.append(f'camera {why} (u={u})')
        o = inside_mesh(scene, dg, p)
        if o: E.append(f'camera inside {o.name} (u={u})')
        fwd = (Vector(l)-p).normalized(); hit, loc, _n, _i, obj, _m = scene.ray_cast(dg, p, fwd, distance=1.4)
        if hit and not _skip(obj) and _top(obj).name not in {t for s in subs for t in s[1]}: E.append(f'{obj.name} right in front of the lens (u={u})')
        right = C.matrix_world.to_3x3() @ Vector((1, 0, 0))
        for name, tg, face, half, alive in subs:
            if not alive(): continue
            fp = face(); v = world_to_camera_view(scene, C, fp)
            if v.z <= 0 or not (0.0 < v.x < 1.0 and 0.0 < v.y < 1.0):
                (E if u == 0.5 else W).append(f'{name}: face out of frame (u={u})'); continue
            blk = first_block(scene, dg, p, fp, tg)
            if blk: E.append(f'{name}: face hidden by {blk.name} (u={u})')
            if u == 0.5:
                for sgn in (-1, 1):
                    q = world_to_camera_view(scene, C, fp+right*sgn*half-Vector((0, 0, 1.2)))
                    if q.z > 0 and not (-0.02 < q.x < 1.02): W.append(f'{name}: cut by the frame edge'); break
                top = world_to_camera_view(scene, C, fp+Vector((0, 0, 1.0)))
                if top.z > 0 and top.y > 1.0 and v.y < 0.8: W.append(f'{name}: top of the head cut')
    return sorted(set(E)), sorted(set(W))

def candidates(cam, center=None):
    """camera changes to try, most conservative first: (label, fn(P, Ls, cam) mutating P/cam)"""
    def dolly(k):
        def f(P, Ls, c):
            for j in (0, 1): P[j] = Ls[j]+(P[j]-Ls[j])*k
            if c.get('orbit'): c['r'] = c.get('r', 10)*k
        return (f'dolly x{k}', f)
    def raise_(dz):
        def f(P, Ls, c):
            for j in (0, 1): P[j] = P[j]+Vector((0, 0, dz))
            if c.get('orbit'): c['h'] = c.get('h', 2)+dz
        return (f'raise +{dz}', f)
    def orbit(deg, dz=0):
        def f(P, Ls, c):
            a = math.radians(deg)
            for j in (0, 1):
                d = P[j]-Ls[j]; P[j] = Ls[j]+Vector((d.x*math.cos(a)-d.y*math.sin(a), d.x*math.sin(a)+d.y*math.cos(a), d.z+dz))
            if c.get('orbit'): c['orbit'] = [c['orbit'][0]+deg, c['orbit'][1]+deg]; c['h'] = c.get('h', 2)+dz
        return (f'orbit {deg:+d}' + (f' raise +{dz}' if dz else ''), f)
    def reframe(extra=None):
        def f(P, Ls, c):
            if center is None: return
            d = Vector((center.x-(Ls[0].x+Ls[1].x)/2, center.y-(Ls[0].y+Ls[1].y)/2, 0))
            for j in (0, 1): P[j] = P[j]+d; Ls[j] = Ls[j]+d; c[f'l{j}'] = list(Ls[j])
            if extra: extra[1](P, Ls, c)
        return ('reframe on the subjects' + (f' + {extra[0]}' if extra else ''), f)
    def wider(k):
        def f(P, Ls, c): c['lens'] = round(c.get('lens', 30)*k, 1)
        return (f'lens x{k}', f)
    return [dolly(0.85), dolly(1.2), orbit(15), orbit(-15), reframe(), dolly(0.7), raise_(2.5), orbit(30), orbit(-30), dolly(1.4),
            reframe(dolly(1.25)), wider(0.8), orbit(20, 2.5), orbit(-20, 2.5), dolly(0.55), raise_(5), orbit(45), orbit(-45), reframe(wider(0.8))]

def preview_stats(scene, path, look):
    """render a tiny frame, return mean luminance, dark and blown fractions"""
    r = scene.render; keep = (r.resolution_percentage, r.filepath, getattr(scene.cycles, 'samples', None), r.image_settings.file_format)
    r.resolution_percentage = max(10, int(2000/max(r.resolution_x, 1))); r.filepath = path; r.image_settings.file_format = 'PNG'
    if r.engine == 'CYCLES': scene.cycles.samples = 12
    bpy.ops.render.render(write_still=True)
    r.resolution_percentage, r.filepath = keep[0], keep[1]; r.image_settings.file_format = keep[3]
    if keep[2] is not None and r.engine == 'CYCLES': scene.cycles.samples = keep[2]
    img = bpy.data.images.load(path, check_existing=False); px = list(img.pixels); bpy.data.images.remove(img)
    lum = [0.2126*px[i]+0.7152*px[i+1]+0.0722*px[i+2] for i in range(0, len(px), 4)]; N = max(1, len(lum))
    return sum(lum)/N, sum(1 for v in lum if v < 0.03)/N, sum(1 for v in lum if v > 0.96)/N

MIN_MEAN = {'winter_night': 0.17, 'night': 0.16, 'horror': 0.13, 'mafia': 0.15, 'winter_day': 0.32, 'day': 0.32, 'sunset': 0.26}   # below -> brighten
MAX_MEAN = 0.62   # above -> tame (washed out)

def scan_shot(idx, sh, js, state, actors, snowmen, C, n, P, cam, look, out_dir):
    os.makedirs(out_dir, exist_ok=True); jp = f'{out_dir}/s{idx:02d}.json'; lock = jp+'.lock'
    scene = bpy.context.scene; set_name = sh.get('set', js.get('set'))
    def apply(res):
        for j in (0, 1): P[j] = Vector(res['P'][j])
        cam.update(res.get('cam', {})); C.data.lens = cam.get('lens', 30); scene.view_settings.exposure = res.get('exposure', scene.view_settings.exposure)
    key = json.dumps([sh, js.get('set'), js.get('look'), n], sort_keys=True, default=str)   # cached result only for the same shot json
    def cached():
        try:
            res = json.load(open(jp))
            if res.get('key') == key: return res
        except Exception: pass
    res = cached()
    if res: apply(res); return res
    if os.path.exists(lock) and time.time()-os.path.getmtime(lock) > 1200: os.remove(lock)   # stale lock of a dead run
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.close(fd); mine = True
    except FileExistsError: mine = False
    if not mine:      # the other GPU process scans this shot: wait for its result and reuse it (same camera + exposure)
        for _ in range(900):
            res = cached()
            if res: apply(res); return res
            time.sleep(1)
    T0 = time.time(); subs = subjects(actors, snowmen); Ls = [Vector(cam['l0']), Vector(cam['l1'])]
    E, W = evaluate(scene, C, state, n, subs, set_name); E0, W0 = E, W; fix = None
    if (E or any('cut' in w for w in W)) and not sh.get('noFix'):
        best = (len(E)*10+len(W), [P[0].copy(), P[1].copy()], json.loads(json.dumps({k: cam[k] for k in ('orbit', 'r', 'h', 'l0', 'l1', 'lens') if k in cam})), None, E, W)
        base_P = [P[0].copy(), P[1].copy()]; base_c = json.loads(json.dumps(cam))
        state(int(n*0.5)); bpy.context.view_layer.update(); pts = [sb[2]() for sb in subs if sb[4]()]
        center = sum(pts, Vector((0, 0, 0)))/len(pts) if pts else None
        for label, fn in candidates(cam, center):
            P[0], P[1] = base_P[0].copy(), base_P[1].copy(); cam.clear(); cam.update(json.loads(json.dumps(base_c)))
            Lc = [Vector(base_c['l0']), Vector(base_c['l1'])]; fn(P, Lc, cam); C.data.lens = cam.get('lens', 30); e2, w2 = evaluate(scene, C, state, n, subs, set_name); sc = len(e2)*10+len(w2)
            if sc < best[0]: best = (sc, [P[0].copy(), P[1].copy()], json.loads(json.dumps({k: cam[k] for k in ('orbit', 'r', 'h', 'l0', 'l1', 'lens') if k in cam})), label, e2, w2)
            if not e2 and not any('cut' in w for w in w2): break
        P[0], P[1] = best[1]; cam.clear(); cam.update(json.loads(json.dumps(base_c))); cam.update(best[2]); fix = best[3]; E, W = best[4], best[5]
        C.data.lens = cam.get('lens', 30)
    exp0 = scene.view_settings.exposure; exposure = exp0; stats = None
    if not sh.get('noExposure') and not js.get('noExposure'):
        try:
            f = int(n*0.6); state(f); bpy.context.view_layer.update()
            mean, dark, blown = preview_stats(scene, f'{out_dir}/p{idx:02d}.png', look); stats = dict(mean=round(mean, 3), dark=round(dark, 3), blown=round(blown, 4))
            lo = MIN_MEAN.get(look, 0.2)
            if mean < lo*0.85: exposure = exp0+min(1.2, math.log2(lo/max(1e-4, mean))*0.8)
            elif mean > MAX_MEAN: exposure = exp0-min(0.8, math.log2(mean/0.52)*0.8)
            if blown > 0.03: W.append(f'{blown*100:.1f}% blown-out pixels (glowing light/plane in view?)')
            if dark > 0.6 and mean < 0.08: W.append(f'{dark*100:.0f}% of the frame near black')
            scene.view_settings.exposure = exposure
        except Exception as ex: W.append(f'preview failed: {ex}')
    res = dict(shot=idx, P=[list(P[0]), list(P[1])], cam={k: cam[k] for k in ('orbit', 'r', 'h', 'l0', 'l1', 'lens') if k in cam}, exposure=round(exposure, 3),
               errors=E, warnings=W, before=dict(errors=E0, warnings=W0), fix=fix, preview=stats, sec=round(time.time()-T0, 1), key=key)
    json.dump(res, open(jp+'.tmp', 'w'), indent=1); os.replace(jp+'.tmp', jp)
    try: os.remove(lock)
    except OSError: pass
    msg = f'SCAN shot {idx}: ' + ('OK' if not E else f'{len(E)} ERROR') + (f', fixed by {fix}' if fix else '') + (f', exposure {exposure-exp0:+.2f}' if abs(exposure-exp0) > 1e-3 else '')
    print(msg + ''.join(f'\n   ERROR {x}' for x in E) + ''.join(f'\n   warn  {x}' for x in W), flush=True)
    return res

def summary(out_dir, nshots):
    """text report of all shots (for the release / the user)"""
    L = []; ne = 0; nf = 0
    for i in range(nshots):
        p = f'{out_dir}/s{i:02d}.json'
        if not os.path.exists(p): continue
        r = json.load(open(p)); ne += len(r['errors']); nf += bool(r.get('fix'))
        bits = [f"fixed: {', '.join(r['before']['errors'][:2])} -> {r['fix']}"] if r.get('fix') else []
        bits += [f'ERROR {e}' for e in r['errors']] + [f'warn {w}' for w in r['warnings']]
        if r.get('preview'): bits.append(f"exposure {r['exposure']:+.2f} (mean {r['preview']['mean']})")
        L.append(f'shot {i}: ' + ('; '.join(bits) if bits else 'ok'))
    L.insert(0, f'{ne} unresolved ERROR, {nf} shots auto-fixed')
    open(f'{out_dir}/scan.txt', 'w').write('\n'.join(L)+'\n'); return ne, '\n'.join(L)
