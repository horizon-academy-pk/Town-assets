"""bt_rail.py - Army Secret Missions sets (Dec 9 2026, episode 1 'Tunnel Nine').

Sets (shot/story "set"):
  rail_station : night railway station. Track along +Y in a cutting (rails at x -2, trench floor z -3.4, trench x -8..4),
                 platform top z 0 for x >= 4 (edge at x 4), far side top z 0 for x <= -8. Station building at x ~44.
                 Platform lamps x 9, y -90..90. Tunnel Nine portal at y 238 (hill y 240..460), red light deep inside.
                 Characters stand on the platform (x 6..30) or the far side; cameras stay x -30..40, y < 232.
  rail_tunnel  : inside the tunnel. Arched tunnel along +Y, floor z 0, width ~24 (x -12..12), height ~16, y -40..380.
                 opts {"service":true} = the narrow brick service tunnel (x -7..7, height 11), no rails, puddles.
Props (shot "props"):
  train      {y, x, to:[x,y], toDur, toAt, lights:true, wagons:2}   loco nose toward +Y, wheels on the rails
  clock      {x, y, z, time:"11:58", s, rz}                         station clock on a post (insert-friendly)
  radio      {x, y, z, rz, s, screen:"CH 9", led:[t..]}             walkie-talkie (PROP_INSERT at its position)
  birds      {x, y, z, dir:[dx,dy,dz], t0, n, speed, spread}       pigeons bursting out (flapping)
  logs       {y, x, w, rz}                                          log barricade across the rails
  crates     {x, y, n, rz}                                          white medicine crates with a red cross
  redblink   {x, y, z, t:[..] | every}                              small blinking red light (deep in the tunnel)
  bulb       {x, y, z, flicker:[t0,t1]}                             hanging work bulb
  bomb       {x, y, z, s, rz, off:t}                                dynamite bundle + timer box, LED blinks until 'off'
  wire       {pts:[[x,y],..], z, r}                                 black cable lying on the floor along the points
  rope       {pts:[[x,y],..], z, r}                                 rope ring round each tied character + rope between them
  detonator  {x, y, z, fly:[t, [x,y,z], dur], off:t}               hand detonator (red LED); flies out of the hand and lands
  boots      {x, y, n, dy, rz, s}                                   n pairs of boots lined up along +Y
  prints     {p0:[x,y], p1:[x,y], z, tracks, gap, step}             wet bare footprints, several tracks
"""
import bpy, math, os, random
from mathutils import Vector
import bt_world as W

AS = W.AS; SF = W.SF
LOCO = 'locomotive_d89f7d.glb'; WAGON = 'train_wagon_42875c.glb'; TANK = 'railway_tank_c87b96.glb'
STATION = 'geungnakgang_station_dfe97d.glb'; LAMP = 'victorian_street_lamp_b7cebc.glb'
TUNNEL = 'urban_series_subway_section_train_tunnel_266680.glb'
TRACK_X = -2.0; FLOOR = -3.4; GAUGE = 4.9

def _hex(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def noise_mat(name, col, col2=None, scale=3.0, rough=0.85, bump=0.4, metal=0.0, emit=None, es=0.0):
    """procedural material (works without the 4K textures: same look locally and on Kaggle)"""
    key = ('nm', name)
    try:
        if key in W._CACHE and W._CACHE[key].name in bpy.data.materials: return W._CACHE[key]
    except ReferenceError: W._CACHE.pop(key, None)   # a new .blend per shot
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*_hex(col), 1); ramp.color_ramp.elements[1].color = (*_hex(col2 or col), 1)
    L.new(nz.outputs['Fac'], ramp.inputs[0]); L.new(ramp.outputs[0], b.inputs['Base Color'])
    if bump:
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.1
        L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*_hex(emit), 1); b.inputs['Emission Strength'].default_value = es
    W._CACHE[key] = m; return m

def box(name, lo, hi, m):
    lo, hi = Vector(lo), Vector(hi)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(lo+hi)/2); o = bpy.context.object; o.name = name; o.scale = hi-lo
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m); o['world'] = 1; return o
def cyl(name, loc, r, depth, m, rot=(0, 0, 0), v=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=depth, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.data.materials.append(m); o['world'] = 1; return o
def light(loc, energy, col=(1, 0.62, 0.3), r=0.5, name='lamp_', kind='POINT'):
    bpy.ops.object.light_add(type=kind, location=loc); o = bpy.context.object; o.name = name; o.data.energy = energy; o.data.color = col
    if kind == 'POINT': o.data.shadow_soft_size = r
    return o
def pil_tex(name, draw, w=512, h=512):
    """image texture drawn with PIL (clock face, radio screen, signs)"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fp = os.path.join(AS, 'fonts', 'Poppins-Bold.ttf')
    font = lambda s: ImageFont.truetype(fp, s) if os.path.exists(fp) else ImageFont.load_default()
    draw(d, font, w, h)
    p = f'/tmp/bt_rail_{name}.png'; im.save(p); img = bpy.data.images.load(p, check_existing=False); img.pack(); return img
def img_mat(name, img, emit=0.0, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Roughness'].default_value = rough
    if emit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m

def rails(y0, y1, z, m_rail, m_sleeper, x=TRACK_X, step=2.4):
    for sx in (-1, 1): box('rail', (x+sx*GAUGE/2-0.18, y0, z), (x+sx*GAUGE/2+0.18, y1, z+0.55), m_rail)
    n = int((y1-y0)/step)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y0, z-0.05)); s = bpy.context.object; s.scale = (8.2, 0.9, 0.35)
    bpy.ops.object.transform_apply(scale=True); s.data.materials.append(m_sleeper); s.name = 'sleepers'; s['world'] = 1
    mod = s.modifiers.new('arr', 'ARRAY'); mod.count = n; mod.relative_offset_displace = (0, step/0.9, 0)

# ---------------- outdoor station ----------------
BRIGHT = {   # Dec 10 (user: 'andhera andhera sa feel'): army_* looks use a sunlit, saturated palette (competitor look)
    'dirt': ('#7a6448', '#9a8160'), 'grass': ('#4f7d2a', '#6e9a38'), 'platform': ('#7b756a', '#928b7e'), 'ballast': ('#8c8478', '#aaa294'),
    'rock': ('#7a6e5e', '#958774'), 'portal': ('#b0a898', '#cbc3b2'), 'sleeper': ('#6e4c30', '#8a6440'), 'wall': ('#8a7f70', '#a89c8a')}
def _pal(look, name, a, b):
    if look.startswith('army') and name in BRIGHT: return BRIGHT[name]
    return a, b
from bt_dress import DRESS
def dress_station():
    for d in DRESS:
        path, x, y, rz, h = d[:5]; z = d[5] if len(d) > 5 else 0
        if isinstance(h, tuple): W.place(path, (x, y, z), rz, length=h[1], name='dress', snow=False)
        else: W.place(path, (x, y, z), rz, height=h, name='dress', snow=False)

def rail_station(look='rail_night', opts=None):
    opts = opts or {}; rnd = random.Random(9)
    P = lambda n, a, b: _pal(look, n, a, b)
    dirt = noise_mat('dirt', *P('dirt', '#1e1b16', '#2c2a22'), 0.15, 0.95, 0.5); grass = noise_mat('grass', *P('grass', '#1d2a16', '#2f3d1e'), 0.08, 0.95, 0.3)
    conc = noise_mat('platform', *P('platform', '#3e3d3a', '#55534e'), 0.4, 0.8, 0.25); ballast = noise_mat('ballast', *P('ballast', '#3b3833', '#5a554c'), 2.5, 0.95, 0.9)
    rock = noise_mat('rock', *P('rock', '#24231f', '#3e3a33'), 0.05, 0.9, 0.8); stone = noise_mat('portal', *P('portal', '#55524c', '#7a756b'), 0.6, 0.85, 0.6)
    steel = noise_mat('rail', '#5a5650', '#8a847a', 8, 0.35, 0.1, 0.9); wood = noise_mat('sleeper', *P('sleeper', '#2e2218', '#4a3828'), 3, 0.9, 0.4)
    yellow = noise_mat('edge', '#c89a1a', '#e0b030', 2, 0.6, 0.1)
    W.plane((1400, 1400), (0, 0, FLOOR-0.02), dirt, 'lowland')
    box('trench', (-8, -420, FLOOR-0.6), (4, 236, FLOOR), ballast)
    box('platform', (4, -420, FLOOR), (120, 236, 0), conc); box('edge', (4, -420, 0), (4.9, 236, 0.03), yellow)
    box('farside', (-200, -420, FLOOR), (-30, 236, 0), grass); box('field', (120, -420, FLOOR), (400, 236, 0), grass)
    # Dec 10: a real FAR PLATFORM across the tracks (concrete + yellow edge + lamps), so 'the far platform' reads on screen
    box('farplat', (-30, -420, FLOOR), (-8, 236, 0), conc); box('faredge', (-8.9, -420, 0), (-8, 236, 0.03), yellow)
    for i, y in enumerate(range(-90, 120, 30)):
        W.place(f'{SF}/{LAMP}', (-24, y, 0), 180, height=15, name='lamp', snow=False); light((-24, y+0.6, 14.4), 1500, (1, 0.66, 0.34), 0.6, 'lamp_')
    if look.startswith('army') and opts.get('dress', True): dress_station()
    rails(-420, 470, FLOOR, steel, wood)
    # station building on the platform, facing the track
    W.place(f'{SF}/{STATION}', (52, 10, 0), opts.get('stationRz', 0), length=64, name='station', snow=False)
    for i, y in enumerate((-30, -5, 20, 45)): light((38, y, 7), 900, (1, 0.7, 0.4), 2, f'win{i}')
    for i, y in enumerate(range(-90, 120, 30)):
        W.place(f'{SF}/{LAMP}', (9, y, 0), 0, height=15, name='lamp', snow=False); light((9, y-0.6, 14.4), 1500, (1, 0.66, 0.34), 0.6, 'lamp_')
    # hill with the tunnel bore + stone portal
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=(0, 350, -20)); hill = bpy.context.object; hill.name = 'hill'
    hill.scale = (170, 120, 80); bpy.ops.object.transform_apply(scale=True); hill.data.materials.append(rock); hill['world'] = 1
    bore = cyl('bore', (TRACK_X, 350, 3.0), 13, 300, rock, rot=(math.pi/2, 0, 0), v=48)
    b = hill.modifiers.new('bore', 'BOOLEAN'); b.object = bore; b.operation = 'DIFFERENCE'
    bpy.context.view_layer.objects.active = hill; bpy.ops.object.modifier_apply(modifier='bore'); bpy.data.objects.remove(bore)
    box('borefloor', (-16, 232, FLOOR-0.6), (12, 480, FLOOR), ballast)
    bpy.ops.mesh.primitive_torus_add(major_radius=14.2, minor_radius=1.6, location=(TRACK_X, 236, 3.0), rotation=(math.pi/2, 0, 0)); ring = bpy.context.object
    ring.name = 'portal'; ring.data.materials.append(stone); ring['world'] = 1
    box('wingL', (-40, 233, FLOOR), (-15.8, 239, 16), stone); box('wingR', (11.8, 233, FLOOR), (40, 239, 16), stone)
    box('lintel', (-40, 233, 16), (40, 239, 21), stone)
    sign = pil_tex('t9', lambda d, f, w, h: (d.rectangle([0, 0, w, h], fill=(30, 28, 26, 255)), d.text((w/2, h/2), 'TUNNEL 9', font=f(150), fill=(235, 225, 200, 255), anchor='mm')), 1024, 256)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(TRACK_X, 232.8, 18.5), rotation=(math.pi/2, 0, 0)); sp = bpy.context.object; sp.scale = (18, 4.5, 1)
    sp.data.materials.append(img_mat('t9sign', sign, 0.4)); sp['world'] = 1
    # trees around the hill and the far side
    for i in range(46):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(80, 200)
        x, y = math.cos(a)*r*1.2, 330+math.sin(a)*r*0.8
        if y < 240 and abs(x) < 70: continue
        W.place(f'{AS}/glb/lite/pine_sapling_medium.glb', (x, y, max(0, 40-abs(y-350)*0.25)), rnd.uniform(0, 360), height=rnd.uniform(30, 55), name='pine', snow=False)
    for i in range(18):
        W.place(f'{AS}/glb/lite/pine_sapling_medium.glb', (rnd.uniform(-160, -30), rnd.uniform(-300, 220), 0), rnd.uniform(0, 360), height=rnd.uniform(26, 44), name='pine', snow=False)
    # deep red light inside the tunnel is a prop (redblink) so shots can time it

# ---------------- tunnel interior ----------------
def rail_tunnel(look='rail_night', opts=None):
    opts = opts or {}; svc = opts.get('service')
    P = lambda n, a, b: _pal(look, n, a, b)
    wet = noise_mat('wetstone', *P('wall', '#2a2b2c', '#45464a'), 0.5, 0.35, 0.6); brick = noise_mat('brick', *(('#8a5440', '#a86a50') if look.startswith('army') else ('#4a2e24', '#6a4434')), 1.2, 0.8, 0.7)
    ballast = noise_mat('ballast', *P('ballast', '#3b3833', '#5a554c'), 2.5, 0.95, 0.9); steel = noise_mat('rail', '#5a5650', '#8a847a', 8, 0.35, 0.1, 0.9)
    wood = noise_mat('sleeper', *P('sleeper', '#2e2218', '#4a3828'), 3, 0.9, 0.4); water = noise_mat('puddle', '#0c1214', '#1a2428', 2, 0.05, 0.05)
    R = 7.5 if svc else 12.5; H = 11 if svc else 16; m = brick if svc else wet
    # vault: half cylinder shell + walls, built in code (clean, any length); floor z 0
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=R, depth=440, location=(0, 170, H-R), rotation=(math.pi/2, 0, 0)); v = bpy.context.object
    v.name = 'vault'; v.data.materials.append(m); v['world'] = 1
    sol = v.modifiers.new('shell', 'SOLIDIFY'); sol.thickness = 1.2; sol.offset = 1
    bpy.ops.object.modifier_apply(modifier='shell')
    box('floor', (-R-1, -50, -0.4), (R+1, 390, 0), ballast if not svc else noise_mat('svcfloor', '#2c2a28', '#3e3a36', 1.0, 0.7, 0.5))
    box('wallL', (-R-1.2, -50, 0), (-R, 390, H-R), m); box('wallR', (R, -50, 0), (R+1.2, 390, H-R), m)
    box('endwall', (-R-1, 388, 0), (R+1, 390, H+1), m)
    if not svc: rails(-50, 390, 0.1, steel, wood, x=0)
    else:
        for i, y in enumerate((10, 60, 115, 170)): box(f'puddle{i}', (-3+i % 2*2, y, 0.01), (1+i % 2*2, y+7, 0.03), water)
    rnd = random.Random(4)
    for i, y in enumerate(range(0, 380, 24)):   # dim work bulbs along the wall
        light((R-1.5 if i % 2 else -R+1.5, y, H-R+2), (650 if svc else 520)*(2.8 if look.startswith('army') else 1), (1, 0.7, 0.4), 0.4, 'lamp_')
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(R-1.5 if i % 2 else -R+1.5, y, H-R+2)); bb = bpy.context.object
        bb.data.materials.append(noise_mat('bulbglass', '#ffd08a', None, 1, 0.3, 0, emit='#ffb060', es=8)); bb['world'] = 1
    for i in range(3):   # cable runs along the wall
        cyl('cable', (-R+0.4, 170, H-R+0.6+i*0.25), 0.12, 440, noise_mat('cablem', '#111111', '#222222', 1, 0.6, 0), rot=(math.pi/2, 0, 0), v=8)

# ---------------- props ----------------
def train(p):
    """loco + wagons as one movable root; returns root"""
    root = bpy.data.objects.new('train', None); bpy.context.scene.collection.objects.link(root)
    x = p.get('x', TRACK_X); y = p.get('y', 0); z = FLOOR+0.55 if not p.get('inside') else 0.65
    parts = [(LOCO, 50, 90)] + [(WAGON, 66, 0), (TANK, 40, 0)][:p.get('wagons', 2)]
    yy = 0.0
    for i, (f, L, rz) in enumerate(parts):
        o = W.place(f'{SF}/{f}', (0, yy-L/2, 0), rz, length=L, name=f'train{i}', snow=False)
        if o: o.parent = root
        yy -= L+2.5
    root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(p.get('rz', 0)))   # rz 180 = nose to -Y, wagons back into the tunnel
    if p.get('lights', True):
        bpy.ops.object.light_add(type='SPOT', location=(0, 1.0, 9.5)); L = bpy.context.object; L.name = 'headlight'; L.data.energy = 60000; L.data.spot_size = math.radians(40)
        L.data.color = (1, 0.9, 0.7); L.rotation_euler = (math.radians(86), 0, 0); L.parent = root   # spot -Z turned to +Y, slightly down
        bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=0.3, location=(0, 1.2, 9.5), rotation=(math.pi/2, 0, 0)); g = bpy.context.object
        g.data.materials.append(noise_mat('headglass', '#fff4d0', None, 1, 0.2, 0, emit='#fff0c0', es=25)); g.parent = root
    return root

def clock(p):
    t = p.get('time', '11:58'); hh, mm = (int(v) for v in t.split(':'))
    def dr(d, f, w, h):
        d.ellipse([8, 8, w-8, h-8], fill=(245, 240, 225, 255), outline=(20, 20, 20, 255), width=18)
        for k in range(12):
            a = math.radians(k*30); r0, r1 = w*0.38, w*0.45
            d.line([(w/2+math.sin(a)*r0, h/2-math.cos(a)*r0), (w/2+math.sin(a)*r1, h/2-math.cos(a)*r1)], fill=(20, 20, 20, 255), width=14 if k % 3 == 0 else 7)
        am = math.radians(mm*6); ah = math.radians((hh % 12)*30+mm*0.5)
        d.line([(w/2, h/2), (w/2+math.sin(ah)*w*0.22, h/2-math.cos(ah)*w*0.22)], fill=(15, 15, 15, 255), width=22)
        d.line([(w/2, h/2), (w/2+math.sin(am)*w*0.36, h/2-math.cos(am)*w*0.36)], fill=(15, 15, 15, 255), width=12)
        d.ellipse([w/2-16, h/2-16, w/2+16, h/2+16], fill=(170, 20, 20, 255))
    img = pil_tex(f'clock{hh}{mm}', dr, 512, 512); s = p.get('s', 1.0); x, y, z = p.get('x', 12), p.get('y', 30), p.get('z', 11)
    iron = noise_mat('iron', '#1a1a1c', '#2a2a2e', 4, 0.4, 0.1, 0.8)
    cyl('clockpost', (x, y, z/2), 0.35*s, z, iron, v=12)
    cyl('clockbody', (x, y, z+2.2*s), 2.4*s, 0.9*s, iron, rot=(math.pi/2, 0, math.radians(p.get('rz', 0))), v=40)
    for sgn in (-1, 1):
        bpy.ops.mesh.primitive_circle_add(vertices=48, radius=2.05*s, fill_type='NGON', location=(x, y+sgn*0.47*s, z+2.2*s), rotation=(math.pi/2, 0, math.radians(p.get('rz', 0))+(math.pi if sgn > 0 else 0)))
        f = bpy.context.object; f.data.materials.append(img_mat('clockface', img, 0.6)); f['world'] = 1
        _disc_uv(f)
    light((x, y-2.5, z+2.2*s), 120, (1, 0.85, 0.6), 0.5, 'clocklight')

def _disc_uv(o):
    me = o.data; uv = me.uv_layers.active or me.uv_layers.new(); lo = Vector((1e9, 1e9)); hi = Vector((-1e9, -1e9))
    pts = [v.co for v in me.vertices]; xs = [p.x for p in pts]; ys = [p.y for p in pts]
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = ((co.x-min(xs))/(max(xs)-min(xs)+1e-9), (co.y-min(ys))/(max(ys)-min(ys)+1e-9))

def _face_uv(o):
    me = o.data; uv = me.uv_layers.active or me.uv_layers.new()
    for poly in me.polygons:
        for k, li in enumerate(poly.loop_indices): uv.data[li].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[k % 4]

def radio(p):
    s = p.get('s', 1.0); x, y, z = p.get('x', 0), p.get('y', 0), p.get('z', 3.2); rz = math.radians(p.get('rz', 0))
    body = noise_mat('radiobody', '#1c1d1f', '#2a2b2e', 6, 0.55, 0.15)
    root = bpy.data.objects.new('radio', None); bpy.context.scene.collection.objects.link(root); root.location = (x, y, z); root.rotation_euler = (0, 0, rz)
    def add(o): o.parent = root; return o
    b = box('radio_b', (-0.42*s, -0.2*s, -0.95*s), (0.42*s, 0.2*s, 0.75*s), body); b.location -= Vector((x, y, z)) * 0; add(b)
    a = cyl('radio_ant', (0.25*s, 0, 1.45*s), 0.07*s, 1.4*s, body, v=10); add(a)
    scr = pil_tex('radioscr', lambda d, f, w, h: (d.rectangle([0, 0, w, h], fill=(120, 190, 140, 255)), d.text((w/2, h/2), p.get('screen', 'CH 9'), font=f(110), fill=(20, 40, 25, 255), anchor='mm')), 512, 256)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.205*s, 0.38*s), rotation=(math.pi/2, 0, 0)); sc = bpy.context.object; sc.scale = (0.6*s, 0.3*s, 1)
    sc.data.materials.append(img_mat('radioscreen', scr, 1.2)); add(sc)
    keys = pil_tex('radiokeys', lambda d, f, w, h: (d.rectangle([0, 0, w, h], fill=(30, 31, 34, 255)), [d.rounded_rectangle([40+c*150, 30+r*120, 150+c*150, 120+r*120], 14, fill=(70, 72, 76, 255)) for r in range(4) for c in range(3)]), 512, 512)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.205*s, -0.45*s), rotation=(math.pi/2, 0, 0)); kp = bpy.context.object; kp.scale = (0.62*s, 0.7*s, 1)
    kp.data.materials.append(img_mat('radiokeyp', keys, 0.0)); add(kp)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07*s, location=(-0.25*s, -0.1*s, 0.8*s)); led = bpy.context.object
    lm = noise_mat('radioled', '#ff2a1a', None, 1, 0.3, 0, emit='#ff2010', es=0.0); led.data.materials.append(lm); add(led)
    root.location = (x, y, z)
    return {'root': root, 'ledmat': lm, 'p': p}

def birds(p):
    rnd = random.Random(p.get('seed', 3)); out = []
    grey = noise_mat('pigeon', '#9a9ca4', '#c8cad0', 3, 0.8, 0.1, emit='#8a8c94', es=0.25); wingm = noise_mat('pigeonwing', '#8a8c94', '#b8bac2', 3, 0.8, 0.1, emit='#7a7c84', es=0.25)
    for i in range(p.get('n', 24)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5*p.get('size', 1.8), segments=10, ring_count=6); b = bpy.context.object; b.scale = (0.45, 1.0, 0.45); b.data.materials.append(grey); b['world'] = 1
        wings = []
        for sx in (-1, 1):
            k_ = p.get('size', 1.8); bpy.ops.mesh.primitive_plane_add(size=1, location=(sx*0.65*k_, 0, 0.1)); w = bpy.context.object; w.scale = (1.1*k_, 0.55*k_, 1); w.data.materials.append(wingm)
            w.parent = b; wings.append((w, sx))
        out.append({'b': b, 'w': wings, 'off': Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 1)))*p.get('spread', 7), 'ph': rnd.uniform(0, 6), 'v': rnd.uniform(0.8, 1.25), 'd': rnd.uniform(0, 0.5)})
    return {'birds': out, 'p': p}

def logs(p):
    bark = noise_mat('bark', '#3a2a1c', '#5a4028', 1.5, 0.9, 0.8); y = p.get('y', 150); x = p.get('x', 0); w = p.get('w', 22)
    rnd = random.Random(5)
    for row, z in enumerate((0.9, 2.6, 4.3)):
        for k in range(3-row//2):
            cyl('log', (x+rnd.uniform(-0.6, 0.6), y+k*1.9-1.9+row*0.4, z), 0.95, w-row*2.5, bark, rot=(0, math.pi/2, math.radians(rnd.uniform(-4, 4))), v=14)

def crates(p):
    def dr(d, f, w, h):
        d.rectangle([0, 0, w, h], fill=(236, 236, 230, 255)); d.rectangle([w*0.38, h*0.18, w*0.62, h*0.82], fill=(200, 20, 30, 255)); d.rectangle([w*0.18, h*0.38, w*0.82, h*0.62], fill=(200, 20, 30, 255))
    img = pil_tex('medcrate', dr, 256, 256); m = img_mat('medcrate', img, 0.0, 0.6); rnd = random.Random(2)
    for i in range(p.get('n', 4)):
        x = p.get('x', 0)+(i % 2)*2.6; y = p.get('y', 0)+(i//2)*2.6; z = 0
        o = box('crate', (x-1.2, y-1.2, z), (x+1.2, y+1.2, z+2.2), m); _face_uv(o)
        o.rotation_euler.z = math.radians(rnd.uniform(-8, 8)+p.get('rz', 0))

def redblink(p):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=p.get('r', 0.8), location=(p.get('x', TRACK_X), p.get('y', 420), p.get('z', 2))); o = bpy.context.object
    m = noise_mat('redblinkm', '#ff2010', None, 1, 0.3, 0, emit='#ff1008', es=30); o.data.materials.append(m)
    L = light((p.get('x', TRACK_X), p.get('y', 420)-1.5, p.get('z', 2)), p.get('e', 250), (1, 0.05, 0.03), 0.3, 'redblinkL')
    return {'m': m, 'L': L, 'p': p}

def bulb(p):
    L = light((p['x'], p['y'], p.get('z', 9)), p.get('e', 500), (1, 0.64, 0.32), 0.3, 'bulbL')
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(p['x'], p['y'], p.get('z', 9))); o = bpy.context.object
    m = noise_mat('bulbm', '#ffd08a', None, 1, 0.3, 0, emit='#ffb060', es=8); o.data.materials.append(m)
    return {'L': L, 'm': m, 'p': p}

def bomb(p):
    s = p.get('s', 1.0); x, y, z = p.get('x', 0), p.get('y', 0), p.get('z', 0); rz = math.radians(p.get('rz', 0))
    root = bpy.data.objects.new('bomb', None); bpy.context.scene.collection.objects.link(root)
    red = noise_mat('dynamite', '#c8281e', '#e04030', 4, 0.6, 0.1); tape = noise_mat('bombtape', '#151515', '#262626', 6, 0.5, 0.1)
    for r in range(3):
        for k in range(6 - r):
            c = cyl('dyn', ((k - (5 - r)/2)*0.62*s, 0, (0.32 + r*0.56)*s), 0.3*s, 2.4*s, red, rot=(math.pi/2, 0, 0), v=14); c.parent = root
    for yy in (-0.7, 0.7):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, yy*s, 0.95*s)); t = bpy.context.object; t.scale = (4.0*s, 0.22*s, 1.9*s); t.data.materials.append(tape); t.parent = root
    bx = box('bombbox', (-0.9*s, -1.45*s, 1.9*s), (0.9*s, -0.45*s, 2.7*s), tape); bx.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16*s, location=(0, -1.48*s, 2.35*s)); led = bpy.context.object
    lm = noise_mat('bombled', '#ff2010', None, 1, 0.3, 0, emit='#ff1008', es=30); led.data.materials.append(lm); led.parent = root
    L = light((0, -2.0*s, 2.4*s), p.get('e', 150), (1, 0.05, 0.03), 0.3, 'bombL'); L.parent = root
    root.location = (x, y, z); root.rotation_euler = (0, 0, rz)
    for o in root.children: o['world'] = 1
    return {'m': lm, 'L': L, 'p': dict(p, every=p.get('every', 0.6))}

def _seg(name, a, b, r, m, v=8):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b)/2, vertices=v); o = bpy.context.object
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m); o['world'] = 1; return o

def wire(p):
    m = noise_mat('wirem', '#0c0c0c', '#1e1e1e', 4, 0.5, 0); z = p.get('z', 0.12); pts = p['pts']
    for a, b in zip(pts, pts[1:]): _seg('wire', (a[0], a[1], z), (b[0], b[1], z), p.get('r', 0.09), m)

def rope(p):
    m = noise_mat('ropem', '#b08850', '#d0ac70', 8, 0.9, 0.5); z = p.get('z', 3.0); R = p.get('r', 1.75)
    for x, y in p['pts']:
        for dz in (0, -0.55):
            bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.1, location=(x, y, z + dz), major_segments=28, minor_segments=8); o = bpy.context.object
            o.scale = (1.0, 0.62, 1.0); o.rotation_euler = (0, 0, math.radians(p.get('rz', 0))); o.data.materials.append(m); o['world'] = 1
    for a, b in zip(p['pts'], p['pts'][1:]): _seg('ropel', (a[0], a[1], z - 0.3), (b[0], b[1], z - 0.3), 0.09, m)

def detonator(p):
    root = bpy.data.objects.new('detonator', None); bpy.context.scene.collection.objects.link(root)
    body = noise_mat('detbody', '#1a1a1a', '#303030', 6, 0.5, 0.1); yel = noise_mat('detyel', '#e8c020', '#f0d040', 4, 0.5, 0)
    b = box('det_b', (-0.28, -0.14, -0.45), (0.28, 0.14, 0.45), yel); b.parent = root
    a = cyl('det_ant', (0.17, 0, 0.75), 0.05, 0.6, body, v=8); a.parent = root
    bt = cyl('det_btn', (0, -0.16, 0.15), 0.13, 0.08, body, rot=(math.pi/2, 0, 0), v=12); bt.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(-0.12, -0.15, 0.33)); led = bpy.context.object
    lm = noise_mat('detled', '#ff2010', None, 1, 0.3, 0, emit='#ff1008', es=30); led.data.materials.append(lm); led.parent = root
    L = light((0, -0.6, 0.4), p.get('e', 60), (1, 0.05, 0.03), 0.2, 'detL'); L.parent = root
    s = p.get('s', 1.0); root.scale = (s, s, s); root.location = (p.get('x', 0), p.get('y', 0), p.get('z', 3)); root.rotation_euler = (math.radians(p.get('tilt', 0)), 0, math.radians(p.get('rz', 0)))
    return {'root': root, 'm': lm, 'L': L, 'p0': root.location.copy(), 'p': dict(p, every=p.get('every', 0.5))}

def prints(p):
    """wet bare footprints (dark glossy sole + 5 toes), several tracks side by side from p0 to p1"""
    m = noise_mat('wetprint', '#2a2420', '#3a3028', 6, 0.15, 0.1); z = p.get('z', 0.03); rnd = random.Random(11)
    p0, p1 = Vector((*p['p0'], 0)), Vector((*p['p1'], 0)); d = p1 - p0; L = d.length; dn = d.normalized(); side = Vector((-dn.y, dn.x, 0))
    ang = math.atan2(dn.y, dn.x) - math.pi/2; step = p.get('step', 1.3); n = p.get('tracks', 6)
    for k in range(n):
        off = side*((k - (n - 1)/2)*p.get('gap', 0.9)) + dn*rnd.uniform(0, step)
        for i in range(int(L/step)):
            c = p0 + off + dn*i*step + side*(0.22 if i % 2 else -0.22) + side*rnd.uniform(-0.06, 0.06)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.02, location=(c.x, c.y, z), vertices=12); o = bpy.context.object
            o.scale = (1.0, 1.9, 1.0); o.rotation_euler = (0, 0, ang); o.data.materials.append(m); o['world'] = 1
            for t in range(5):
                tx = (t - 2)*0.075; tp = c + dn*(0.4 - abs(t - 2)*0.03) + side*tx
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055 if t else 0.075, location=(tp.x, tp.y, z), segments=8, ring_count=4); q = bpy.context.object
                q.scale = (1, 1, 0.25); q.data.materials.append(m); q['world'] = 1

def boots(p):
    x, y, s = p.get('x', 6), p.get('y', 200), p.get('s', 0.42); dy = p.get('dy', 1.5); rz = p.get('rz', 90); rnd = random.Random(7)
    for i in range(p.get('n', 20)):
        for j, dx in enumerate((-0.32, 0.32)):
            W.boot((x + dx*s*2.2 + rnd.uniform(-0.03, 0.03), y + i*dy, 0), rz + rnd.uniform(-4, 4), s)

def _blink(obj, t):
    p = obj['p']; off = p.get('off')
    on = (off is None or t < off) and ((t % p.get('every', 0.6)) < 0.3)
    obj['m'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 30 if on else 0.3
    obj['L'].data.energy = p.get('e', 150) if on else 0

# ---------------- per-frame ----------------
def frame(state, t):
    for kind, obj in state:
        p = obj['p']
        if kind == 'radio':
            on = any(0 <= t-tt < 0.25 for tt in p.get('led', [])) or (p.get('ledEvery') and (t % p['ledEvery']) < 0.2)
            obj['ledmat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 12.0 if on else 0.0
        elif kind == 'birds':
            for b in obj['birds']:
                k = max(0.0, t-p.get('t0', 0)-b['d']); v = p.get('speed', 14)*b['v']; dv = Vector(p.get('dir', (0, -1, 0.35))).normalized()
                pos = Vector((p.get('x', TRACK_X), p.get('y', 238), p.get('z', 6)))+b['off']+dv*v*k+Vector((math.sin(k*2+b['ph'])*1.5, 0, math.sin(k*3+b['ph'])*0.8))
                b['b'].location = pos if k > 0 or not p.get('hideBefore', True) else Vector((0, 0, -500))
                b['b'].rotation_euler = (0, 0, math.atan2(-dv.x, dv.y)); fl = math.sin(t*22*b['v']+b['ph'])*0.9
                for w, sx in b['w']: w.rotation_euler = (0, sx*fl, 0)
        elif kind == 'redblink':
            on = any(0 <= t-tt < 0.3 for tt in p.get('t', [])) or ((t % p.get('every', 0.9)) < 0.35 if 'every' in p or not p.get('t') else False)
            obj['m'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 30 if on else 0.5
            obj['L'].data.energy = p.get('e', 250) if on else 0
        elif kind == 'bomb': _blink(obj, t)
        elif kind == 'detonator':
            _blink(obj, t); fl = p.get('fly')
            if fl:
                t0, to, du = fl[0], Vector(fl[1]), fl[2] if len(fl) > 2 else 0.6; k = min(1.0, max(0.0, (t - t0)/du))
                q = obj['p0'].lerp(to, k); q.z += math.sin(k*math.pi)*2.2; obj['root'].location = q
                obj['root'].rotation_euler = (k*9.0, k*4.0, math.radians(p.get('rz', 0)) + k*3.0) if k < 1 else (math.pi/2, 0, 0.6)
        elif kind == 'bulb':
            fl = p.get('flicker'); e = p.get('e', 500)
            if fl and fl[0] <= t <= fl[1]: e *= 0.15 if (int(t*13) % 3 == 0) else 1.0
            obj['L'].data.energy = e

def make_prop(p):
    k = p.get('type')
    if k == 'clock': clock(p); return None
    if k == 'logs': logs(p); return None
    if k == 'crates': crates(p); return None
    if k == 'radio': return ('radio', radio(p))
    if k == 'birds': return ('birds', birds(p))
    if k == 'redblink': return ('redblink', redblink(p))
    if k == 'bulb': return ('bulb', bulb(p))
    if k == 'bomb': return ('bomb', bomb(p))
    if k == 'wire': wire(p); return None
    if k == 'rope': rope(p); return None
    if k == 'boots': boots(p); return None
    if k == 'prints': prints(p); return None
    if k == 'detonator': return ('detonator', detonator(p))
    return None
