# bt_city.py - builds the Hollowmere town set (sharp, Roblox-meets-film look) and saves it to $BT_ASSETS/sets/hollowmere.blend
# usage: python3 -I bt_city.py [out.blend]
# Layout (rig = 5.1 units tall, 1 unit ~ 0.36 m): Main Street runs along +Y through the origin.
#  road x -7..7, sidewalks 7..10.5, facades at |x| = 10.5. Cross street at y 44..58. Clock tower closes the street at y ~150.
#  Old Garage on the left after the cross street, Collins General Store on the right near the origin.
import bpy, bmesh, math, os, random, sys
from mathutils import Vector
AS = os.environ.get('BT_ASSETS', '/home/claude/assets')
OUT = sys.argv[-1] if sys.argv[-1].endswith('.blend') else f'{AS}/sets/hollowmere.blend'
F = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
R = random.Random(7)

def hexc(h):
    h = h.lstrip('#'); return tuple((int(h[i:i+2], 16)/255)**2.2 for i in (0, 2, 4))

MATS = {}
def M(key, fn):
    if key not in MATS: MATS[key] = fn(key)
    return MATS[key]

def basic(name, col, rough=0.6, metal=0, emit=None, es=0):
    def mk(k):
        m = bpy.data.materials.new(k); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*hexc(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        if emit: b.inputs['Emission Color'].default_value = (*hexc(emit), 1); b.inputs['Emission Strength'].default_value = es
        return m
    return M(name, mk)

def _uv(nt, orient):
    """vector for textures on a facade plane: orient 'x' -> plane YZ, 'y' -> plane XZ, 'z' -> plane XY"""
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(tc.outputs['Object'], sp.inputs[0])
    a, b = {'x': ('Y', 'Z'), 'y': ('X', 'Z'), 'z': ('X', 'Y')}[orient]
    nt.links.new(sp.outputs[a], cb.inputs['X']); nt.links.new(sp.outputs[b], cb.inputs['Y']); return cb.outputs[0]

def wall(kind, col, orient):
    """kind: brick | stone | plaster | wood. Procedural, sharp at 1080p."""
    def mk(k):
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
        v = _uv(nt, orient); c1 = hexc(col); c2 = tuple(min(1, x*1.25) for x in c1); dk = tuple(x*0.55 for x in c1)
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 6; L.new(v, nz.inputs['Vector'])
        if kind in ('brick', 'stone'):
            br = nt.nodes.new('ShaderNodeTexBrick'); L.new(v, br.inputs['Vector'])
            br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1)
            br.inputs['Mortar'].default_value = (0.32, 0.3, 0.28, 1) if kind == 'brick' else (0.2, 0.2, 0.2, 1)
            br.inputs['Scale'].default_value = 0.55 if kind == 'brick' else 0.28; br.inputs['Mortar Size'].default_value = 0.03
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.35
            L.new(br.outputs['Color'], mx.inputs[6]); L.new(nz.outputs['Color'], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color'])
            bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.25; L.new(br.outputs['Fac'], bm.inputs['Height']); L.new(bm.outputs[0], b.inputs['Normal'])
        elif kind == 'wood':
            wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 0.35; wv.bands_direction = 'Y'; L.new(v, wv.inputs['Vector'])
            cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*dk, 1); cr.color_ramp.elements[1].color = (*c1, 1)
            L.new(wv.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], b.inputs['Base Color'])
        else:
            cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*tuple(x*0.8 for x in c1), 1); cr.color_ramp.elements[1].color = (*c1, 1)
            L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.85; return m
    return M(f'wall_{kind}_{col}_{orient}', mk)

def window_mat(lit):
    def mk(k):
        m = bpy.data.materials.new(k); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (0.03, 0.04, 0.05, 1); b.inputs['Roughness'].default_value = 0.05; b.inputs['Metallic'].default_value = 0.6
        b.inputs['Emission Color'].default_value = (*hexc(lit), 1); b.inputs['Emission Strength'].default_value = 0; return m
    return M(f'win_{lit}', mk)  # night: Emission Strength set by bt_lib.city()

def asphalt(wet=True):
    def mk(k):
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
        v = _uv(nt, 'z'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 12; L.new(v, nz.inputs['Vector'])
        cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.018, 0.018, 0.02, 1); cr.color_ramp.elements[1].color = (0.06, 0.058, 0.055, 1)
        L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], b.inputs['Base Color'])
        pd = nt.nodes.new('ShaderNodeTexNoise'); pd.inputs['Scale'].default_value = 0.12; L.new(v, pd.inputs['Vector'])  # puddles
        rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = 0.48; rr.inputs['From Max'].default_value = 0.56
        rr.inputs['To Min'].default_value = 0.65; rr.inputs['To Max'].default_value = 0.08; L.new(pd.outputs['Fac'], rr.inputs[0]); L.new(rr.outputs[0], b.inputs['Roughness'])
        return m
    return M('asphalt', mk)

def tiles():
    def mk(k):
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
        v = _uv(nt, 'z'); br = nt.nodes.new('ShaderNodeTexBrick'); L.new(v, br.inputs['Vector']); br.inputs['Scale'].default_value = 0.4
        br.inputs['Color1'].default_value = (0.32, 0.31, 0.29, 1); br.inputs['Color2'].default_value = (0.4, 0.39, 0.37, 1)
        br.inputs['Mortar'].default_value = (0.12, 0.12, 0.12, 1); br.inputs['Mortar Size'].default_value = 0.02; br.offset = 0
        L.new(br.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.55; return m
    return M('tiles', mk)

def text_mat(text, bg='#1c2a3a', fg='#f2d58a', w=1024, h=200, emit=0.0):
    def mk(k):
        from PIL import Image, ImageDraw, ImageFont
        im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); s = 120
        while s > 30 and ImageFont.truetype(F, s).getlength(text) > w*0.9: s -= 6
        d.rectangle([8, 8, w-9, h-9], outline=fg, width=6); d.text((w/2, h/2), text, font=ImageFont.truetype(F, s), fill=fg, anchor='mm')
        p = f'/tmp/sign_{abs(hash(k))}.png'; im.save(p)
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.image.pack()
        b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit; b.inputs['Roughness'].default_value = 0.5; m['sign'] = 1; return m
    return M(f'sign_{text}_{bg}_{fg}', mk)

# ---------------- mesh builder ----------------
class MB:
    def __init__(s, name): s.name = name; s.v = []; s.f = []; s.mi = []; s.mats = []; s.uv = []
    def mat(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def box(s, c, sz, m):
        i = s.mat(m); cx, cy, cz = c; hx, hy, hz = sz[0]/2, sz[1]/2, sz[2]/2; o = len(s.v)
        for z in (-hz, hz):
            for y in (-hy, hy):
                for x in (-hx, hx): s.v.append((cx+x, cy+y, cz+z))
        for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            s.f.append(tuple(o+k for k in q)); s.mi.append(i)
    def quad(s, pts, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        i = s.mat(m); o = len(s.v); s.v += pts; s.f.append((o, o+1, o+2, o+3)); s.mi.append(i); s.uv.append((len(s.f)-1, uv))
    def cyl(s, c, r, h, m, n=12, axis='z'):
        i = s.mat(m); o = len(s.v)
        for z in (0, h):
            for k in range(n):
                a = 2*math.pi*k/n; p = (math.cos(a)*r, math.sin(a)*r, z)
                p = {'z': p, 'x': (p[2], p[0], p[1]), 'y': (p[0], p[2], p[1])}[axis]
                s.v.append((c[0]+p[0], c[1]+p[1], c[2]+p[2]))
        for k in range(n):
            s.f.append((o+k, o+(k+1) % n, o+n+(k+1) % n, o+n+k)); s.mi.append(i)
        s.f.append(tuple(o+k for k in range(n))[::-1]); s.mi.append(i); s.f.append(tuple(o+n+k for k in range(n))); s.mi.append(i)
    def build(s, coll):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f); me.update()
        for m in s.mats: me.materials.append(m)
        for p, i in zip(me.polygons, s.mi): p.material_index = i
        if s.uv:
            ul = me.uv_layers.new();
            for fi, uv in s.uv:
                for li, t in zip(me.polygons[fi].loop_indices, uv): ul.data[li].uv = t
        for p in me.polygons: p.use_smooth = False
        o = bpy.data.objects.new(s.name, me); coll.objects.link(o); return o

# ---------------- pieces ----------------
PAL = [('brick', '#7a3524'), ('brick', '#8a4a30'), ('plaster', '#d8cbb0'), ('stone', '#8a8478'), ('plaster', '#5f8a8a'), ('wood', '#6a4a30'),
       ('brick', '#5a3a30'), ('plaster', '#c9a25a'), ('plaster', '#9ab0c0'), ('stone', '#6a6a70')]
SHOPS = ['COLLINS GENERAL STORE', 'HOLLOWMERE BAKERY', 'PHARMACY', 'BARBER', 'DINER', 'HARDWARE', 'BOOKS', 'POST OFFICE', 'TOYS', 'CINEMA', 'CAFE', 'HOTEL']
BLD = []
AWN = ['#8a2020', '#1f5a3a', '#203a6a', '#6a3a1a', '#3a3a3a', '#a06a10']

def building(coll, side, y0, length, floors, style, shop=None, name='b', garage=False):
    """side -1 = west (x<0, facade faces +X), +1 = east. Facade plane at |x| = 10.5."""
    n = -side; xf = side*10.5; depth = 18; H = 8.5; top = floors*H + 1.0
    BLD.append(dict(side=side, y0=y0, L=length, floors=floors, kind=style[0], shop=shop, garage=garage))
    W = lambda v: xf + n*v  # local v (towards street) -> world x
    mb = MB(name); kind, col = style; wm = wall(kind, col, 'x'); trim = basic('trim_'+col, '#e8e2d4' if kind != 'plaster' else '#4a3a30', 0.6)
    dark = basic('frame_dark', '#1e1a18', 0.5); ym = y0 + length/2
    mb.box((W(-depth/2), ym, top/2), (depth, length, top), wm)
    mb.box((W(0.35), ym, top-0.4), (0.9, length+0.6, 0.9), trim)                       # cornice
    mb.box((W(0.15), ym, top+0.5), (0.4, length, 1.0), wm)                             # parapet
    for f in range(1, floors): mb.box((W(0.12), ym, f*H), (0.3, length, 0.35), trim)  # floor bands
    lit = window_mat('#ffc870'); litc = window_mat('#9ad8ff')
    nwin = max(2, int(length // 5.5)); step = length/nwin
    for f in range(1, floors):  # upper windows
        for k in range(nwin):
            y = y0 + step*(k+0.5); z = f*H + H*0.5
            mb.box((W(0.1), y, z), (0.25, 3.0, 4.6), trim); mb.box((W(0.18), y, z), (0.12, 2.5, 4.1), lit if R.random() < 0.6 else litc)
            mb.box((W(0.22), y, z), (0.12, 0.14, 4.1), trim); mb.box((W(0.22), y, z+0.4), (0.12, 2.5, 0.14), trim)
            mb.box((W(0.4), y, z-2.45), (0.7, 3.4, 0.25), trim)                          # sill
    if garage:
        mb.box((W(0.1), ym, 4.5), (0.3, length*0.7, 9.0), dark)
        for z in range(1, 8): mb.box((W(0.18), ym, z*1.1), (0.08, length*0.66, 0.12), basic('rust', '#5a3a2a', 0.8, 0.4))
        sm = text_mat(shop or 'OLD GARAGE', '#2a1a12', '#d0a060', emit=1.5)
        mb.quad([(W(0.6), ym-7, 10.2), (W(0.6), ym+7, 10.2), (W(0.6), ym+7, 13.0), (W(0.6), ym-7, 13.0)][::(1 if n > 0 else -1)] if n > 0 else
                [(W(0.6), ym+7, 10.2), (W(0.6), ym-7, 10.2), (W(0.6), ym-7, 13.0), (W(0.6), ym+7, 13.0)], sm)
    else:  # shop front
        mb.box((W(0.15), ym, 3.6), (0.3, length-2, 6.6), dark)
        mb.box((W(0.22), ym, 4.0), (0.12, length-4.5, 4.6), window_mat('#ffd7a0'))      # shop window
        mb.box((W(0.22), y0+length-2.6, 3.2), (0.14, 2.6, 5.6), basic('door', '#3a2418', 0.6))
        awc = AWN[R.randrange(len(AWN))]
        for k in range(int(length//1.2)):  # striped awning
            yy = y0+0.6+k*1.2
            if yy > y0+length-0.6: break
            mb.box((W(1.5), yy, 7.0), (3.0, 1.2, 0.18), basic('awn_'+awc+str(k % 2), awc if k % 2 else '#e8e2d0', 0.8))
        if shop:
            sm = text_mat(shop, '#15202b', '#f2d58a', emit=2.0)
            p = [(W(0.32), ym-length*0.4, 7.6), (W(0.32), ym+length*0.4, 7.6), (W(0.32), ym+length*0.4, 9.4), (W(0.32), ym-length*0.4, 9.4)]
            if n < 0: p = [p[1], p[0], p[3], p[2]]
            mb.box((W(0.2), ym, 8.5), (0.2, length*0.82, 2.0), dark); mb.quad(p, sm)
    # roof clutter
    if R.random() < 0.6: mb.cyl((W(-depth*0.6), ym, top+1), 1.6, 3.5, basic('tank', '#5a4636', 0.8))
    if R.random() < 0.7: mb.box((W(-depth*0.3), ym+R.uniform(-3, 3), top+0.9), (2.4, 2.0, 1.8), basic('ac', '#8a8a8a', 0.4, 0.5))
    return mb.build(coll)

def streetlamp(coll, x, y, k):
    mb = MB(f'lamppost{k}'); iron = basic('iron', '#16181a', 0.35, 0.8); glow = basic('lampglow', '#ffe0a0', 0.2, 0, '#ffd080', 6)
    s = 1 if x < 0 else -1; mb.cyl((x, y, 0), 0.22, 13.5, iron, 10); mb.cyl((x, y, 0), 0.45, 1.2, iron, 10)
    mb.box((x+s*1.4, y, 13.4), (3.0, 0.25, 0.25), iron); mb.box((x+s*2.7, y, 12.7), (1.1, 1.1, 1.2), iron); mb.box((x+s*2.7, y, 12.1), (0.8, 0.8, 0.4), glow)
    mb.build(coll); L = bpy.data.lights.new(f'lamp_{k}', 'POINT'); L.energy = 900; L.color = (1, 0.78, 0.5); L.shadow_soft_size = 0.4; L.use_shadow = False
    o = bpy.data.objects.new(f'lamp_{k}', L); o.location = (x+s*2.7, y, 11.6); coll.objects.link(o)

def car(coll, x, y, rz, col, k):
    mb = MB(f'car{k}'); body = basic('car_'+col, col, 0.25, 0.5); glass = basic('carglass', '#0a1018', 0.05, 0.8); tyre = basic('tyre', '#111111', 0.9)
    head = basic('headl', '#fff6d8', 0.1, 0, '#fff0c0', 4); tail = basic('taill', '#a01010', 0.2, 0, '#ff2020', 3); chrome = basic('chrome', '#cccccc', 0.15, 1)
    L, Wd = 11.0, 4.6
    mb.box((0, 0, 1.6), (Wd, L, 1.6), body); mb.box((0, -0.6, 3.1), (Wd-0.5, L*0.5, 1.5), body); mb.box((0, -0.6, 3.1), (Wd-0.4, L*0.46, 1.25), glass)
    for sx in (-1, 1):
        for sy in (-1, 1): mb.cyl((sx*(Wd/2-0.25), sy*L*0.32, 1.05), 1.05, 0.6, tyre, 14, 'x') if False else mb.cyl((sx*(Wd/2+0.05)-(0.6 if sx > 0 else 0), sy*L*0.32, 1.05), 1.05, 0.6, tyre, 14, 'x')
        mb.box((sx*1.5, -L/2-0.02, 1.9), (0.9, 0.1, 0.5), head); mb.box((sx*1.6, L/2+0.02, 1.9), (0.8, 0.1, 0.4), tail)
    mb.box((0, -L/2-0.05, 1.0), (Wd, 0.3, 0.4), chrome); mb.box((0, L/2+0.05, 1.0), (Wd, 0.3, 0.4), chrome)
    o = mb.build(coll); o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(rz)); return o

def tree(coll, x, y, k):
    mb = MB(f'tree{k}'); bark = basic('bark', '#3a2618', 0.9); leaf = basic(f'leaf{k % 3}', ['#2d4a1e', '#36552a', '#2a3f22'][k % 3], 0.8)
    mb.box((x, y, 4), (0.9, 0.9, 8), bark)
    for dx, dy, dz, s in ((0, 0, 9.5, 5.2), (1.6, 0.8, 8.2, 3.4), (-1.4, -1, 8.6, 3.6), (0.4, -1.4, 11.4, 3.2)): mb.box((x+dx, y+dy, dz), (s, s, s*0.85), leaf)
    mb.box((x, y, 0.15), (2.4, 2.4, 0.3), basic('soil', '#2a1e14', 1))
    mb.build(coll)

def street_bits(coll):
    mb = MB('streetbits'); red = basic('hydrant', '#b02018', 0.4); green = basic('bin', '#1f3a2a', 0.5); blue = basic('mailbox', '#1f3f8a', 0.4); wood = basic('bench', '#6a4428', 0.8); iron = basic('iron', '#16181a', 0.35, 0.8)
    for y in (-26, 18, 74, 112):
        x = 8.0 if y % 2 == 0 else -8.0; mb.cyl((x, y, 0.25), 0.4, 1.6, red, 10); mb.cyl((x, y, 1.85), 0.3, 0.4, red, 10)
    for y in (-14, 30, 96): mb.cyl((-9.6, y, 0.25), 0.7, 2.6, green, 12); mb.cyl((9.6, y+8, 0.25), 0.7, 2.6, green, 12)
    mb.box((9.4, 6, 1.9), (1.2, 1.4, 3.2), blue)
    for y in (-36, 64):
        for x in (-9.6, 9.6):
            mb.box((x, y, 1.3), (1.2, 4.0, 0.25), wood); mb.box((x + (0.55 if x > 0 else -0.55), y, 2.3), (0.2, 4.0, 1.2), wood)
            for yy in (-1.7, 1.7): mb.box((x, y+yy, 0.65), (1.0, 0.2, 1.3), iron)
    mb.build(coll)

def clock_tower(coll, y=150):
    mb = MB('clocktower'); st = wall('stone', '#7a7266', 'y'); st2 = wall('stone', '#7a7266', 'x'); trim = basic('trim_ct', '#d8d0c0', 0.6); roof = basic('roof_ct', '#2a3a44', 0.5, 0.3)
    mb.box((0, y+8, 18), (30, 16, 36), st)  # town hall base
    for xx in (-12, -6, 6, 12):
        for z in (8, 22): mb.box((xx, y-0.1, z), (3, 0.3, 5), window_mat('#ffc870')); mb.box((xx, y-0.2, z-2.8), (3.6, 0.6, 0.3), trim)
    mb.box((0, y-0.2, 5), (6, 0.4, 10), basic('door_th', '#2a1a10', 0.6))
    mb.box((0, y+8, 36.5), (31, 17, 1), trim)
    mb.box((0, y+8, 54), (12, 12, 36), st); mb.box((0, y+8, 72.5), (13, 13, 1), trim)
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (512, 512), (230, 222, 200)); d = ImageDraw.Draw(im); d.ellipse([6, 6, 506, 506], outline=(30, 24, 20), width=14)
    for h in range(12):
        a = math.radians(h*30); d.line([(256+math.sin(a)*200, 256-math.cos(a)*200), (256+math.sin(a)*235, 256-math.cos(a)*235)], fill=(30, 24, 20), width=12)
    d.line([(256, 256), (256+math.sin(math.radians(355))*190, 256-math.cos(math.radians(355))*190)], fill=(20, 16, 14), width=12)  # 11:58
    d.line([(256, 256), (256+math.sin(math.radians(-10))*130, 256-math.cos(math.radians(-10))*130)], fill=(20, 16, 14), width=18)
    im.save('/tmp/clock.png'); m = bpy.data.materials.new('clockface'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load('/tmp/clock.png'); t.image.pack(); b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0.3; m['sign'] = 1
    mb.quad([(-4.5, y+1.9, 56), (4.5, y+1.9, 56), (4.5, y+1.9, 65), (-4.5, y+1.9, 65)], m)
    o = mb.build(coll)
    bpy.ops.mesh.primitive_cone_add(radius1=9.2, depth=16, vertices=4, location=(0, y+8, 81), rotation=(0, 0, math.pi/4)); c = bpy.context.object; c.data.materials.append(roof)
    for cl in c.users_collection: cl.objects.unlink(c)
    coll.objects.link(c)

def ground_layer(coll):
    mb = MB('streets'); asp = asphalt(); tl = tiles(); curb = basic('curb', '#8a8680', 0.7); paint = basic('paint', '#d8c060', 0.6); white = basic('paintw', '#e0e0d8', 0.6)
    mb.box((0, 45, -0.05), (14, 330, 0.1), asp)                     # main street
    mb.box((0, 51, -0.05), (400, 14, 0.1), asp)                     # cross street
    for sx in (-1, 1):
        for a, b in ((-120, 43.5), (58.5, 220)):
            mb.box((sx*8.85, (a+b)/2, 0.12), (3.3, b-a, 0.35), tl); mb.box((sx*7.1, (a+b)/2, 0.14), (0.4, b-a, 0.38), curb)
    for y in range(-115, 215, 8):
        if not 40 < y < 62: mb.box((0, y, 0.005), (0.3, 4, 0.02), paint)
    for k in range(7): mb.box((-6+k*2, 40.5, 0.006), (1.1, 3.5, 0.02), white)   # zebra
    mb.box((0, 45, -0.3), (600, 600, 0.4), basic('dirt', '#2c2a24', 0.95))
    mb.build(coll)

def back_rows(coll):
    """taller skyline behind the street so high cameras never see empty land."""
    for side in (-1, 1):
        y = -120
        while y < 230:
            L = R.uniform(14, 24); h = R.choice([30, 38, 46, 54]); st = PAL[R.randrange(len(PAL))]
            mb = MB('back'); x0 = side*(10.5+18+2+10); wm = wall(st[0], st[1], 'x')
            mb.box((x0, y+L/2, h/2), (20, L, h), wm)
            lit = window_mat('#ffc870')
            for z in range(10, int(h)-4, 8):
                for k in range(int(L//6)):
                    if R.random() < 0.45: mb.box((x0-side*10.05, y+3+k*6, z), (0.2, 2.6, 3.6), lit)
            mb.build(coll); y += L+0.6

# ================= v3 detail pass (top-creator density: every frame full of story props) =================
NEON = [('LUCKY\'S', '#ff3a8a'), ('BAR', '#ff4040'), ('HOTEL', '#40d8ff'), ('PAWN', '#ffd040'), ('JAZZ', '#c060ff'), ('CLUB 7', '#ff6020'), ('DINER', '#40ffb0'), ('POOL', '#60a0ff')]
def neon_mat(text, col):
    return text_mat(text, '#0c0c10', col, 1024, 220, emit=3.0)
def blade_sign(mb, side, y, z, text, col):
    """neon sign sticking out of the facade (reads in every down-the-street shot)."""
    n = -side; x0 = side*10.5 + n*1.9; iron = basic('iron', '#16181a', 0.35, 0.8)
    mb.box((x0, y, z), (3.4, 0.4, 1.3), basic('signbox', '#101014', 0.5))
    m = neon_mat(text, col)
    for yy, flip in ((y-0.22, False), (y+0.22, True)):
        p = [(x0-1.6, yy, z-0.55), (x0+1.6, yy, z-0.55), (x0+1.6, yy, z+0.55), (x0-1.6, yy, z+0.55)]
        if flip ^ (side > 0): p = [p[1], p[0], p[3], p[2]]
        mb.quad(p, m)
    mb.box((side*10.5+n*0.2, y, z+0.9), (0.4, 0.12, 0.12), iron); mb.box((side*10.5+n*1.0, y, z+0.75), (1.8, 0.08, 0.08), iron)
def fire_escape(mb, b):
    """iron balconies + ladders on brick buildings (3+ floors)."""
    side = b['side']; n = -side; H = 8.5; iron = basic('fe_iron', '#1c1d20', 0.45, 0.85)
    yc = b['y0'] + b['L']*0.5; w = min(7.5, b['L']-3)
    for f in range(1, b['floors']):
        z = f*H + 0.6; xc = side*10.5 + n*0.95
        mb.box((xc, yc, z), (1.9, w, 0.12), iron)                                  # grate floor
        mb.box((side*10.5 + n*1.85, yc, z+1.3), (0.08, w, 0.08), iron)              # rail top
        for k in range(int(w//0.6)+1): mb.box((side*10.5 + n*1.85, yc-w/2+k*0.6, z+0.65), (0.05, 0.05, 1.3), iron)
        for sy in (-1, 1): mb.box((xc, yc+sy*w/2, z+0.65), (1.9, 0.06, 1.3), iron)
        if f < b['floors']-1:                                                         # ladder to next floor
            for k in range(9): mb.box((xc, yc+w/2-0.9, z+0.5+k*0.9), (0.9, 0.08, 0.06), iron)
            for dx in (-0.45, 0.45): mb.box((xc+dx, yc+w/2-0.9, z+H/2), (0.06, 0.08, H), iron)
def wires(coll):
    """sagging cables across the street + two spans of string bulbs."""
    mb = MB('wires'); cab = basic('cable', '#0a0a0a', 0.6); bulb = basic('bulb', '#fff0c0', 0.2, 0, '#ffd890', 8)
    for k, y in enumerate(range(-100, 140, 22)):
        if 40 < y < 62: continue
        z0 = 19 + (k % 3)*2.5; n = 14
        for i in range(n):
            t0, t1 = i/n, (i+1)/n; x0, x1 = -10.3+20.6*t0, -10.3+20.6*t1
            sag = lambda t: z0 - 2.2*4*t*(1-t)
            mb.box(((x0+x1)/2, y + 1.5*t0, (sag(t0)+sag(t1))/2), (x1-x0+0.05, 0.06, 0.06), cab)
            if y in (-12, 76) and i % 2 == 0: mb.box((x0, y+1.5*t0, sag(t0)-0.35), (0.22, 0.22, 0.3), bulb)
    mb.build(coll)
def posters(coll):
    mb = MB('posters'); data = [('WANTED', '#d8c8a0', '#3a1a10'), ('MISSING', '#f0ece0', '#a01010'), ('VOTE MAYOR GRAVES', '#203a6a', '#f0e0a0'),
                              ('NO TALKING AFTER 9', '#e8d8b0', '#1a1a1a'), ('LUCKY\'S TONIGHT', '#1a1014', '#ff4a8a'), ('HOLLOWMERE FAIR', '#e8c040', '#2a1a10')]
    for i, b in enumerate(BLD):
        if b['garage'] or i % 2: continue
        t, bg, fg = data[i % len(data)]; m = text_mat(t, bg, fg, 512, 680)
        side = b['side']; x = side*10.5 - side*0.06; y = b['y0'] + 1.6; z = 3.2
        p = [(x, y-0.9, z-1.2), (x, y+0.9, z-1.2), (x, y+0.9, z+1.2), (x, y-0.9, z+1.2)]
        if side > 0: p = [p[1], p[0], p[3], p[2]]
        mb.quad(p, m)
    mb.build(coll)
def clutter(coll):
    """sidewalk life: trash bags, crates, newspaper boxes, phone booth, parking meters, planters, A-frame signs, traffic lights, manholes."""
    mb = MB('clutter'); bag = basic('trashbag', '#0c0d0e', 0.25); crate = wall('wood', '#7a5a38', 'x'); news = basic('newsbox', '#b02020', 0.4)
    meter = basic('meter', '#3a3e44', 0.3, 0.8); pot = basic('planter', '#5a4a3a', 0.8); leaf = basic('shrub', '#2f5426', 0.8)
    rnd = random.Random(11)
    for y in (-96, -60, -30, 10, 34, 70, 92, 118):
        side = -1 if (y//10) % 2 else 1; x = side*9.7
        for k in range(3): mb.box((x - side*rnd.uniform(0, 0.5), y+k*0.9, 0.55+0.0*k), (1.0, 0.9, 1.0), bag)
        mb.box((x, y-1.6, 0.6), (1.2, 1.2, 1.2), crate); mb.box((x+side*0.05, y-1.5, 1.75), (1.0, 1.0, 1.0), crate)
    for y in (-48, 20, 86):                                                          # newspaper boxes
        mb.box((9.3, y, 1.1), (0.9, 0.9, 2.2), news); mb.box((9.3, y-0.47, 1.6), (0.7, 0.05, 0.6), basic('newsglass', '#a8c0d0', 0.05, 0.3))
    for y in range(-104, 140, 12):                                                   # parking meters at the curb
        if 38 < y < 64 or abs(y) < 4: continue
        for sx in (-1, 1): mb.cyl((sx*7.6, y, 0.3), 0.08, 2.4, meter, 8); mb.box((sx*7.6, y, 2.85), (0.35, 0.3, 0.6), meter)
    for y in (-70, 4.5, 104):                                                        # planters by doors
        for sx in (-1, 1): mb.box((sx*9.9, y, 0.6), (0.9, 0.9, 1.2), pot); mb.box((sx*9.9, y, 1.6), (1.0, 1.0, 0.9), leaf)
    pb = basic('booth', '#8a1a14', 0.4); gl = basic('boothglass', '#9ab8c8', 0.05, 0.2)           # phone booth near the cross street
    mb.box((-9.4, 36, 3.2), (1.8, 1.8, 6.4), pb); mb.box((-8.48, 36, 3.4), (0.05, 1.4, 4.2), gl); mb.box((-9.4, 36, 6.55), (1.9, 1.9, 0.3), pb)
    for x, y in ((-8.0, 42.5), (8.0, 59.5)):                                         # traffic lights
        mb.cyl((x, y, 0), 0.18, 11, meter, 10); mb.box((x - (x/abs(x))*0.0, y, 10.4), (0.9, 0.9, 2.6), basic('tlbox', '#1a1a1a', 0.5))
        for z, c in ((11.3, '#ff2a20'), (10.4, '#ffb020'), (9.5, '#20ff70')):
            mb.box((x, y-0.47*(1 if x < 0 else -1), z), (0.5, 0.05, 0.5), basic('tl'+c, c, 0.2, 0, c, 4 if c == '#ff2a20' else 0.4))
    mh = basic('manhole', '#1c1c1a', 0.5, 0.6)
    for y in (-80, -24, 30, 96): mb.cyl((rnd.uniform(-3, 3), y, -0.02), 1.2, 0.05, mh, 20)
    crack = basic('crack', '#0a0a0a', 0.9)
    for k in range(60): mb.box((rnd.uniform(-6.5, 6.5), rnd.uniform(-110, 200), 0.004), (rnd.uniform(0.04, 0.09), rnd.uniform(1, 4), 0.01), crack)
    af = text_mat('OPEN', '#1a2a1a', '#f0e8c0', 512, 360)                             # A-frame signs
    for y in (-8.5, 64):
        mb.box((8.6, y, 1.2), (0.9, 0.12, 2.3), basic('aframe', '#3a2a1a', 0.7))
        mb.quad([(8.6+0.45, y-0.07, 0.4), (8.6-0.45, y-0.07, 0.4), (8.6-0.45, y-0.07, 2.0), (8.6+0.45, y-0.07, 2.0)][::-1][::-1], af)
    mb.build(coll)
def blinds_and_units(coll):
    """window blinds (lit slats) + AC units hanging under upper windows."""
    mb = MB('facadebits'); sl = basic('blind', '#d8ccb0', 0.7); ac = basic('acunit', '#9a9a96', 0.4, 0.4); rnd = random.Random(21)
    for b in BLD:
        side = b['side']; n = -side; nwin = max(2, int(b['L'] // 5.5)); step = b['L']/nwin
        for f in range(1, b['floors']):
            for k in range(nwin):
                y = b['y0'] + step*(k+0.5); z = f*8.5 + 4.25; r = rnd.random(); xw = side*10.5 + n*0.26
                if r < 0.3:
                    for q in range(6): mb.box((xw, y, z+1.6-q*0.38 - (0 if r < 0.15 else 1.0)), (0.04, 2.4, 0.12), sl)
                elif r < 0.42: mb.box((side*10.5 + n*0.7, y+0.6, z-3.1), (1.2, 1.6, 1.0), ac)
    mb.build(coll)
def detail_pass(coll):
    mb = MB('neon'); rnd = random.Random(5); used = 0
    for b in BLD:
        if b['garage'] or b['floors'] < 2: continue
        if rnd.random() < 0.45:
            t, c = NEON[used % len(NEON)]; used += 1
            blade_sign(mb, b['side'], b['y0'] + 1.3, 11.5, t, c)
    mb.build(coll)
    fe = MB('fireescapes')
    for b in BLD:
        if b['kind'] == 'brick' and b['floors'] >= 3 and not b['garage'] and b['L'] >= 12: fire_escape(fe, b)
    fe.build(coll)
    wires(coll); posters(coll); clutter(coll); blinds_and_units(coll)

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coll = bpy.data.collections.new('City'); bpy.context.scene.collection.children.link(coll)
    ground_layer(coll)
    k = 0
    for side in (-1, 1):
        y = -118
        while y < 140:
            if 42 < y + 8 and y < 58: y = 58.6; continue
            L = R.choice([12, 14, 16, 18, 20]);
            if y < 44 < y+L: L = max(8, 43.4-y)
            fl = R.choice([2, 3, 3, 4]); st = PAL[R.randrange(len(PAL))]
            garage = side == -1 and 58 <= y < 62; shop = None
            if side == 1 and y < 0 <= y+L: shop = 'COLLINS GENERAL STORE'; st = ('brick', '#7a3524')
            elif garage: shop = 'OLD GARAGE'; L = 22; fl = 2; st = ('brick', '#5a3a30')
            elif R.random() < 0.75: shop = SHOPS[R.randrange(2, len(SHOPS))]
            building(coll, side, y, L, fl, st, shop, f'bld{k}', garage); y += L+0.2; k += 1
    for i, y in enumerate(range(-110, 140, 18)):
        if 40 < y < 62: continue
        streetlamp(coll, -8.0, y, 2*i); streetlamp(coll, 8.0, y+9, 2*i+1)
    cols = ['#8a1a1a', '#1a3a6a', '#d8d0c0', '#2a5a3a', '#c88a20', '#3a3a3a']
    for i, (x, y, rz) in enumerate([(-5.2, -40, 0), (5.2, -20, 180), (-5.2, 24, 0), (5.2, 32, 180), (-5.2, 80, 0), (5.2, 96, 180), (-5.2, 120, 0)]):
        car(coll, x, y, rz, cols[i % len(cols)], i)
    for i, y in enumerate((-56, -4, 66, 104, 128)): tree(coll, 9.2 if i % 2 else -9.2, y, i)
    street_bits(coll); clock_tower(coll); back_rows(coll); detail_pass(coll)
    os.makedirs(os.path.dirname(OUT), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('saved', OUT, len(coll.objects), 'objects')

if __name__ == '__main__': build()
