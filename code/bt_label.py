"""bt_label.py - floating 3D name tags over characters with a decode/scramble reveal (Dec 9 2026, 'levels world' reference).

Shot char key "tag":
  {"name":"Tom","role":"Farmer","level":"4","hidden":"Demon King. Waiting.","at":"w:farmer" | 0.6,"reveal":1.0,
   "hiddenAt":"w:secret","color":"#cfe8ff","size":1.0,"until":9}
  - line 1 "Tom. Farmer." (small), line 2 "Level 4." (big), line 3 "Hidden: Demon King. Waiting." (small, own time)
  - army: {"name":"HAWK","role":"Scout"} or {"name":"Captain Reed","level":"Rank: Captain"}; "lines":[...] = free text lines
  - "tag":"random" = a background NPC with 'Level N.' only (crowds: shot "crowdTags":true)
  - 'at'/'hiddenAt' accept seconds or word timings ("w:word") like the acting layer.
Billboarded toward the camera every frame, emissive pale blue with a dark drop shadow so it reads on bright sky.
"""
import bpy, math, os, random
from mathutils import Vector

GLYPHS = 'ABCDEFGHJKLMNPQRSTUVWXYZ#%&@$0123456789?!'
_FONT = {}

def _font():
    try:
        if _FONT.get('f') is not None: _FONT['f'].name
    except ReferenceError: _FONT.clear()   # every shot opens a new .blend
    if 'f' not in _FONT:
        p = os.path.join(os.environ.get('BT_ASSETS', '/home/claude/town-assets'), 'fonts', 'Poppins-Bold.ttf')
        _FONT['f'] = bpy.data.fonts.load(p) if os.path.exists(p) else None
    return _FONT['f']

def _mat(name, col, glow):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    c = tuple(int(col[i:i+2], 16)/255 for i in (1, 3, 5))
    b.inputs['Base Color'].default_value = (*c, 1)
    if glow: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = glow
    b.inputs['Roughness'].default_value = 0.6
    return m

def _text(name, body, size, mat):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    f = _font()
    if f: cu.font = f
    cu.extrude = 0.01; o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat)
    o.visible_shadow = False
    return o

def _when(v, W, D, default=0.0):
    if v is None: return default
    if isinstance(v, (int, float)): return float(v)
    import bt_act; return bt_act.when(v, W, D, default)

def make(spec, tag, W, D, seed=0):
    """spec: the char 'tag' value; W: word timings of the line (bt_act.words). returns a label dict"""
    if spec == 'random': spec = {'level': str(random.Random(seed).randint(1, 60))}
    sz = spec.get('size', 1.0); col = spec.get('color', '#cfe8ff')
    lines = list(spec.get('lines', []))
    if not lines:
        nr = '. '.join(x for x in (spec.get('name'), spec.get('role')) if x)
        if nr: lines.append((nr+'.', 0.48))
        if spec.get('level'): lines.append((('Level ' + spec['level'] if spec['level'][:1].isdigit() else spec['level']) + '.', 0.95))
    else: lines = [(l, 0.6) for l in lines]
    at = _when(spec.get('at'), W, D, 0.1); rv = spec.get('reveal', 0.5)   # Dec 9: 1.0 s left junk letters on screen for most of a 1.5 s shot
    L = {'items': [], 'until': spec.get('until', 1e9), 'h': 0.0}
    mt = _mat(f'{tag}_tagm', col, 2.2); ms = _mat(f'{tag}_tags', '#06101c', 0)
    rows = [(txt, s*sz, at+i*0.12, rv) for i, (txt, s) in enumerate(lines)]
    if spec.get('hidden'): rows.append(('Hidden: ' + spec['hidden'], 0.46*sz, _when(spec.get('hiddenAt'), W, D, at+0.6), spec.get('hiddenReveal', 0.8)))
    y = 0.0
    for i, (txt, s, t0, dur) in enumerate(reversed(rows)):   # stack bottom-up
        o = _text(f'{tag}_tag{i}', txt, s, mt); sh = _text(f'{tag}_tagsh{i}', txt, s, ms)
        L['items'].append(dict(o=o, sh=sh, txt=txt, t0=t0, dur=dur, dz=y+s*0.5, s=s)); y += s*1.18
    L['h'] = y
    return L

def _scramble(txt, k, rnd):
    n = len(txt); keep = int(n*max(0.0, min(1.0, k)))
    return txt[:keep] + ''.join(c if c in ' .:' else rnd.choice(GLYPHS) for c in txt[keep:])

def frame(L, top, cam_p, t, f):
    """top: world point just above the head; cam_p: camera location (Vector); t: shot seconds; f: frame number (scramble seed)"""
    cam_p = Vector(cam_p); top = Vector(top)
    d = (cam_p - top); d.z = 0
    right = Vector((d.y, -d.x, 0)).normalized() if d.length > 1e-3 else Vector((1, 0, 0))
    for i, it in enumerate(L['items']):
        o, sh = it['o'], it['sh']; vis = t >= it['t0'] and t < L['until']
        if not vis:
            o.scale = sh.scale = (0.001,)*3; continue
        k = (t - it['t0'])/max(0.05, it['dur']); body = it['txt'] if k >= 1 else _scramble(it['txt'], k, random.Random(f*97+i))
        pop = min(1.0, (t - it['t0'])/0.12)   # tiny grow-in
        g = max(0.38, min(1.0, (cam_p - top).length/13.0))*pop   # same size on screen-ish: small in close-ups, readable in wides
        o.data.body = body; sh.data.body = body; o.scale = sh.scale = (g,)*3
        p = top + Vector((0, 0, it['dz']*g))
        q = (cam_p - p).to_track_quat('Z', 'Y')
        o.location = p; o.rotation_euler = q.to_euler()
        back = (p - cam_p).normalized()
        sh.location = p + back*0.04 + (right*0.022 - Vector((0, 0, 0.026)))*it['s']*g; sh.rotation_euler = q.to_euler()   # tight drop shadow (a big offset read as double text)
