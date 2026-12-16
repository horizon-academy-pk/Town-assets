# bt_track.py - school running track / Sports Day stadium for the long 16:9 stories (Dec 16 2026, Long #1 'The Slowest Kid').
# Set "school_track". Looks: "pov_sun" (bright clear day, warm sun, saturated: the POV colour scheme outdoors) |
#                          "pov_dawn" (low golden morning sun) | "pov_warm" (late golden afternoon).
# Layout (units, 1 m ~ 3.4). Counter-clockwise 6-lane oval:
#   straights along X from x -XS..XS (XS 60); curve centres (+-60, 0); lane 1 inner edge radius R0 40, lane width LW 4.2,
#   outer edge R1 65.2. HOME straight = south side (y -40..-65), BACK straight = north (y +40..+65).
#   lane k centre: radius lane_r(k) = R0 + LW*(k-0.5) -> on the home straight y = -lane_r(k).
#   FINISH line x +30 on the home straight (runners go east there). Exchange zones: E1 (+60, +r) east end of the back
#   straight, E2 (-60, +r) west end of the back straight, E3 (-60, -r) start of the home straight (anchor leg -> finish).
#   GRANDSTAND south of the home straight: rows y -76..-104 rising to z 13, facing north (+Y). Front rail y -72.
#   SCHOOL building north at (0, 150) facing south. SCOREBOARD (-24, 96) facing south. Infield = grass + football pitch.
#   Sports Day dressing (shot/story key "sportsday": true): tents east (x 100..140), bunting, flags, banners, crowd, podium.
# Cameras: anywhere |x| < 165, -120 < y < 135 except inside the grandstand block (-110 < x < 110, -104 < y < -74, z < height)
#          and the tents. bt_check knows these limits.
import bpy, math, random, os, glob
from mathutils import Vector
import bt_world as W
import bt_home as H
from bt_lib import mat, hexc, _cube

XS = 60.0; R0 = 40.0; LW = 4.2; NL = 6; R1 = R0+LW*NL
FINISH_X = 30.0
GS = dict(x0=-110, x1=110, y0=-104, y1=-74, z1=13.0, rows=7)   # grandstand block
SCHOOL = (0, 150); BOARD = (-24, 96)
SF = '4k/models/sf'; PH = '4k/models/ph'
STATE = {}

def lane_r(k): return R0+LW*(k-0.5)

def lane_pt(k, s):
    """point on lane k at arc length s (units) measured counter-clockwise from the FINISH line; returns (x, y, heading deg)"""
    r = lane_r(k); L1 = 2*XS; Lc = math.pi*r; P = 2*L1+2*Lc
    s = s % P; x0 = FINISH_X
    # home straight east from FINISH to +XS
    segs = [('s', XS-x0)]
    a = XS-x0
    if s < a: return (x0+s, -r, 90.0)
    s -= a
    if s < Lc:   # east curve: angle -90 -> +90 around (+XS, 0)
        t = -math.pi/2+s/r; return (XS+r*math.cos(t), r*math.sin(t), math.degrees(t)+180)
    s -= Lc
    if s < L1: return (XS-s, r, -90.0)
    s -= L1
    if s < Lc:   # west curve: +90 -> 270 around (-XS, 0)
        t = math.pi/2+s/r; return (-XS+r*math.cos(t), r*math.sin(t), math.degrees(t)+180)
    s -= Lc
    return (-XS+s, -r, 90.0)

def lane_path(k, s0, s1, step=12.0):
    """waypoints [[x,y],...] along lane k from arc length s0 to s1 (for 'to' + 'via' runs)"""
    n = max(1, int(abs(s1-s0)/step)); pts = [lane_pt(k, s0+(s1-s0)*i/n) for i in range(n+1)]
    return [[round(p[0], 2), round(p[1], 2)] for p in pts]

def _find(*keys, d='sf'):
    """first file in the 4K pack whose name contains every word of one of the keys (picked in order)"""
    base = f'{W.AS}/4k/models/{d}'
    for k in keys:
        ws = k.lower().split()
        for f in sorted(glob.glob(f'{base}/*')):
            n = os.path.basename(f).lower()
            if all(w in n for w in ws): return f
    return None

def _place(cands, loc, rz=0, h=None, l=None, size=None, name='m'):
    for c in cands:
        if not c: continue
        p = c if c.startswith('/') else f'{W.AS}/{c}'
        if not os.path.exists(p): continue
        o = H._mn(p, loc, rz, size, name=name) if size else H._m(p, loc, rz, h=h, l=l, name=name)
        if o: return o
    return None

def _tex(*ids):
    for t in ids:
        if os.path.isdir(f'{W.TX}/{t}'): return t
    return ids[-1]

def _mat_tex(name, tex, scale, tint=None, rough=None):
    try: return W.pbr(name, tex, scale, tint, rough)
    except Exception: return mat(name, tint or '#808080', rough or 0.8)

def track_surface():
    """red rubber oval with white lane lines, start/finish line, lane numbers and exchange-zone marks (painted markings)"""
    red = _mat_tex('trk_rubber', _tex('rubberized_track', 'rubber_tiles', 'concrete_floor_worn_001'), 0.12, '#e06a4c', 0.88)
    white = mat('trk_line', '#f6f4ee', 0.6)
    # surface: two straights + two curve rings (meshes built from verts so the oval is exact)
    def ring(cx, a0, a1, r0, r1, z, m, name, n=48):
        me = bpy.data.meshes.new(name); vs = []; fs = []
        for i in range(n+1):
            t = a0+(a1-a0)*i/n; c, s = math.cos(t), math.sin(t)
            vs += [(cx+r0*c, r0*s, z), (cx+r1*c, r1*s, z)]
            if i: j = 2*i; fs.append((j-2, j-1, j+1, j))
        me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(m); o['world'] = 1; return o
    ring(XS, -math.pi/2, math.pi/2, R0-1.2, R1+1.2, 0.03, red, 'trk_east')
    ring(-XS, math.pi/2, 3*math.pi/2, R0-1.2, R1+1.2, 0.03, red, 'trk_west')
    for sy in (-1, 1):
        o = _cube((2*XS, R1-R0+2.4, 0.06), (0, sy*(R0+R1)/2, 0.0), red); o['world'] = 1
    # lane lines (7 lines incl. edges)
    for k in range(NL+1):
        r = R0+LW*k
        ring(XS, -math.pi/2, math.pi/2, r-0.12, r+0.12, 0.07, white, f'lnE{k}', 64)
        ring(-XS, math.pi/2, 3*math.pi/2, r-0.12, r+0.12, 0.07, white, f'lnW{k}', 64)
        for sy in (-1, 1):
            o = _cube((2*XS, 0.24, 0.02), (0, sy*r, 0.07), white); o['world'] = 1
    # finish line (thick) + lane numbers painted before it
    o = _cube((0.9, R1-R0, 0.02), (FINISH_X, -(R0+R1)/2, 0.075), white); o['world'] = 1
    chk = mat('trk_check', '#111114', 0.6)
    for i in range(int((R1-R0)/0.9)):
        if i % 2 == 0: o = _cube((0.45, 0.9, 0.02), (FINISH_X+0.22, -R0-0.45-i*0.9, 0.08), chk); o['world'] = 1
    for k in range(1, NL+1): _paint_text(str(k), (FINISH_X-6, -lane_r(k), 0.08), 2.6, 90, white)
    # exchange zones: coloured bands across each lane
    yel = mat('trk_zone', '#f2c23a', 0.6)
    for (x, sy) in ((XS, 1), (-XS, 1), (-XS, -1)):
        for dx in (-8, 8):
            o = _cube((0.35, R1-R0, 0.02), (x+dx, sy*(R0+R1)/2, 0.08), yel); o['world'] = 1
    # kerb on the inside edge
    kerb = mat('trk_kerb', '#eceae4', 0.5)
    ring(XS, -math.pi/2, math.pi/2, R0-1.6, R0-1.0, 0.25, kerb, 'kerbE', 64); ring(-XS, math.pi/2, 3*math.pi/2, R0-1.6, R0-1.0, 0.25, kerb, 'kerbW', 64)
    for sy in (-1, 1): o = _cube((2*XS, 0.6, 0.5), (0, sy*(R0-1.3), 0.0), kerb); o['world'] = 1

def _paint_text(txt, loc, size, rz, m, name='txt'):
    bpy.ops.object.text_add(location=loc); t = bpy.context.object; t.data.body = txt; t.data.size = size; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
    t.rotation_euler = (0, 0, math.radians(rz)); t.data.materials.append(m); t['world'] = 1; return t

def infield():
    """grass inside the oval with mowing stripes + a football pitch (lines + two goals)"""
    g1 = _mat_tex('grass_a', _tex('grass', 'leafy_grass'), 0.05, '#7cbc4c', 0.9)
    g2 = _mat_tex('grass_b', _tex('grass', 'leafy_grass'), 0.05, '#64a23e', 0.9)
    for i in range(-10, 10):
        o = _cube((6.0, 2*R0-2.6, 0.04), (i*6+3, 0, 0.0), g1 if i % 2 else g2); o['world'] = 1
    for sx in (-1, 1):   # the two half-discs of grass inside the curves
        bpy.ops.mesh.primitive_circle_add(radius=R0-1.3, vertices=64, fill_type='NGON', location=(sx*XS, 0, 0.01)); o = bpy.context.object; o.data.materials.append(g2); o['world'] = 1
    w = mat('pitch_line', '#f6f4ee', 0.6)
    for (sz, loc) in (((100, 0.35, 0.02), (0, -30, 0.06)), ((100, 0.35, 0.02), (0, 30, 0.06)), ((0.35, 60, 0.02), (-50, 0, 0.06)), ((0.35, 60, 0.02), (50, 0, 0.06)), ((0.35, 60, 0.02), (0, 0, 0.06))):
        o = _cube(sz, loc, w); o['world'] = 1
    for sx in (-1, 1):
        g = _place([f'{SF}/football_goal_modern_b6934d.glb'], (sx*50, 0, 0), 90 if sx > 0 else -90, l=24, name=f'goal{sx}')
        if not g:   # coded goal frame (fallback)
            for dy in (-12, 12): o = _cube((0.5, 0.5, 8), (sx*50, dy, 4), w); o['world'] = 1
            o = _cube((0.5, 24.5, 0.5), (sx*50, 0, 8), w); o['world'] = 1

def grandstand(opts):
    """concrete stepped stand with plastic seats (real bleacher/grandstand model when the pack has one), roof canopy"""
    model = None   # coded stepped stand (crowd rows depend on its exact steps); the bleacher models in the pack are 5-row benches
    conc = _mat_tex('gs_conc', _tex('concrete_floor_02'), 0.08, '#e2ddd2', 0.8)
    seat_cols = ['#1f5fc8', '#f2c23a', '#e8483a', '#1f5fc8', '#f2f0ea', '#1f5fc8', '#f2c23a']
    if not model:
        n = GS['rows']; d = (GS['y1']-GS['y0'])/n; hz = GS['z1']/n
        for i in range(n):   # step i: front (y1) is lowest
            y = GS['y1']-d*(i+0.5); z = hz*(i+1)
            o = _cube((GS['x1']-GS['x0'], d, z), (0, y, z/2), conc); o['world'] = 1
            sm = mat(f'gs_seat{i}', seat_cols[i % len(seat_cols)], 0.4)
            for xx in range(int(GS['x0'])+3, int(GS['x1'])-2, 3):   # bucket seats
                o = _cube((2.2, 1.4, 0.8), (xx, y+0.6, z+0.4), sm); o['world'] = 1
                o = _cube((2.2, 0.35, 1.6), (xx, y-0.35, z+1.2), sm); o['world'] = 1
        for x in range(-108, 109, 36):   # stairs aisles
            for i in range(n):
                y = GS['y1']-d*(i+0.5); z = hz*(i+1); o = _cube((2.4, d, 0.05), (x, y, z+0.03), mat('gs_aisle', '#a8a39a', 0.8)); o['world'] = 1
        # back wall of the stand with the school name (open-air stand: no roof, so aerial shots see the crowd)
        o = _cube((GS['x1']-GS['x0'], 1.0, 6.0), (0, GS['y0']-0.5, GS['z1']+3.0), mat('gs_back', '#1f5fc8', 0.5)); o['world'] = 1
        tt = _paint_text('MAPLE WOOD SCHOOL', (0, GS['y0']+0.05, GS['z1']+3.0), 3.4, 0, mat('gs_txt', '#ffffff', 0.4)); tt.rotation_euler = (math.radians(90), 0, math.radians(180))   # faces the track (+Y)
    # front rail + low wall with advertising boards
    rail = mat('gs_rail', '#d0d4da', 0.3)
    o = _cube((GS['x1']-GS['x0'], 0.6, 3.0), (0, -72.5, 1.5), mat('gs_wall', '#1f5fc8', 0.5)); o['world'] = 1
    o = _cube((GS['x1']-GS['x0'], 0.25, 0.25), (0, -72.6, 5.0), rail); o['world'] = 1
    for x in range(-108, 109, 6): o = _cube((0.18, 0.18, 2.0), (x, -72.6, 4.0), rail); o['world'] = 1
    signs = [('GO MAPLE WOOD!', '#f2c23a'), ('SPORTS DAY', '#e8483a'), ('RUN FOR IT', '#2ea86a'), ('BE BRAVE', '#f2c23a'), ('7A  7B  7C  7D', '#ffffff')]
    for i, (t, c) in enumerate(signs):
        x = -88+i*44; o = _cube((36, 0.1, 2.4), (x, -72.2, 1.5), mat(f'ad{i}', '#163f8c' if i % 2 else '#0f2f6a', 0.5)); o['world'] = 1
        tt = _paint_text(t, (x, -72.1, 1.5), 1.5, 0, mat(f'adt{i}', c, 0.4)); tt.rotation_euler = (math.radians(90), 0, math.radians(180))   # faces the track (+Y)

def school():
    sc = _place([f'{SF}/school_building_d34ac0.glb', _find('school building')], (SCHOOL[0], SCHOOL[1], 0), 180, l=150, name='school')
    if not sc:
        brick = _mat_tex('sch_brick', _tex('red_brick_03'), 0.08, '#d07a5a', 0.85)
        o = _cube((150, 30, 34), (SCHOOL[0], SCHOOL[1]+10, 17), brick); o['world'] = 1
    # chain-link fence + trees around the ground
    fence = [_find('chain link fence'), f'{PH}/modular_chainlink_fence']
    for x in range(-150, 151, 30):
        _place(fence, (x, 128, 0), 0, l=30, name=f'fn{x}')
    rnd = random.Random(4)
    trees = [f'{PH}/tree_small_02', f'{PH}/island_tree_01', f'{PH}/island_tree_02', f'{PH}/jacaranda_tree']
    for k in range(26):
        side = k % 4
        if side == 0: x, y = rnd.uniform(-170, 170), rnd.uniform(132, 140)
        elif side == 1: x, y = rnd.uniform(-175, -165), rnd.uniform(-115, 125)
        elif side == 2: x, y = rnd.uniform(165, 175), rnd.uniform(-115, 125)
        else: x, y = rnd.choice((-1, 1))*rnd.uniform(120, 170), rnd.uniform(-118, -112)
        _place([trees[k % len(trees)], f'{W.AS}/glb/lite/pine_sapling_medium.glb'], (x, y, 0), rnd.uniform(0, 360), h=rnd.uniform(30, 46), name=f'tr{k}')
    # stadium light towers at the four corners
    for (x, y) in ((-150, -110), (150, -110), (-150, 120), (150, 120)):
        if not _place([_find('stadium light'), _find('floodlight')], (x, y, 0), 0, h=70, name=f'lt{x}{y}'):
            pm = mat('lt_pole', '#8a9099', 0.4); o = _cube((1.4, 1.4, 66), (x, y, 33), pm); o['world'] = 1
            o = _cube((12, 1.2, 7), (x, y, 66), mat('lt_head', '#e8eaee', 0.3)); o.rotation_euler = (0, 0, math.atan2(-y, -x)+math.pi/2); o['world'] = 1

def scoreboard(opts):
    """scoreboard behind the back straight facing the grandstand; its screen shows an image (shot key 'board' = image path)"""
    x, y = BOARD
    m = None   # coded frame: the LED image must sit exactly on its screen
    if not m:
        fr = mat('sb_frame', '#1a1d24', 0.4)
        for dx in (-9, 9): o = _cube((1.6, 1.6, 18), (x+dx, y, 9), mat('sb_leg', '#7a808a', 0.4)); o['world'] = 1
        o = _cube((26, 2.0, 13), (x, y, 24), fr); o['world'] = 1
    img = opts.get('board')
    if img: _led(H.picture('sb_screen', img, (x, y-1.1, 24), 23.5, 11.0, 0), 'sb_screen')

def _led(o, name):
    """make a picture plane glow like an LED screen"""
    if not o: return o
    o.name = name; m = o.data.materials[0]; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tx = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None)
    if tx: nt.links.new(tx.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.3
    return o

def sportsday(opts):
    """tents, bunting, flags, banners, podium, water table: Sports Day dressing"""
    rnd = random.Random(9)
    cols = ['#e8483a', '#f2c23a', '#1f5fc8', '#2ea86a', '#f28a2a', '#ffffff']
    for i, x in enumerate((96, 118, 140)):   # event tents east of the track
        t = _place([f'{SF}/10ft_x_10ft_casita_canopy_tent_one_choic_ae30d7.glb', f'{SF}/one_choice_10ft_steel_casita_canopy_2fe8f3.glb'], (x, -86, 0), 0, h=13, name=f'tent{i}')
        if not t:
            tm = mat(f'tent{i}', cols[i % 4], 0.6); wm = mat('tentw', '#ffffff', 0.6)
            for (dx, dy) in ((-8, -8), (8, -8), (-8, 8), (8, 8)): o = _cube((0.4, 0.4, 9), (x+dx, -86+dy, 4.5), wm); o['world'] = 1
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=12.5, depth=4.5, location=(x, -86, 11.2)); o = bpy.context.object; o.rotation_euler = (0, 0, math.radians(45)); o.data.materials.append(tm); o['world'] = 1
            o = _cube((16.4, 16.4, 1.0), (x, -86, 8.6), tm); o['world'] = 1
    # bunting: strings of triangle flags across the grandstand front and along the home straight
    def bunting(p0, p1, n=40, sag=2.0, z0=0):
        a = Vector(p0); b = Vector(p1)
        for i in range(n):
            u = (i+0.5)/n; q = a.lerp(b, u); q.z -= sag*4*u*(1-u)
            bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.9, depth=0.05, location=q, rotation=(math.radians(90), 0, math.atan2(b.y-a.y, b.x-a.x)))
            o = bpy.context.object; o.scale = (1, 1.6, 1); o.data.materials.append(mat(f'bnt{i % 6}', cols[i % 6], 0.6)); o['world'] = 1
    for x0 in range(-104, 104, 26): bunting((x0, -74, 12), (x0+26, -74, 12), 16, 1.6)
    bunting((-150, -70, 14), (150, -70, 14), 90, 4.5)
    # flag poles with team flags behind the back straight
    for i, x in enumerate(range(-130, 131, 26)):
        if abs(x-BOARD[0]) < 16: continue   # keep the scoreboard clear
        if not _place([_find('flag pole'), _find('flagpole')], (x, 76, 0), 0, h=26, name=f'fp{i}'):
            o = _cube((0.35, 0.35, 26), (x, 76, 13), mat('pole', '#d8dce2', 0.3)); o['world'] = 1
            o = _cube((5.5, 0.08, 3.4), (x+2.9, 76, 23.8), mat(f'flag{i % 6}', cols[i % 6], 0.7)); o['world'] = 1
    # finish banner over the line + a podium + water table
    if not _place([f'{SF}/finish_line_70aecb.glb'], (FINISH_X, -(R0+R1)/2, 0), 90, l=R1-R0+3.0, name='finish_arch'):
        fm = mat('fin_post', '#ffffff', 0.4)
        for y in (-R0+0.6, -R1-0.6): o = _cube((0.6, 0.6, 14), (FINISH_X, y, 7), fm); o['world'] = 1
        o = _cube((0.4, R1-R0+1.8, 3.0), (FINISH_X, -(R0+R1)/2, 13.2), mat('fin_banner', '#e8483a', 0.6)); o['world'] = 1
        tt = _paint_text('FINISH', (FINISH_X-0.25, -(R0+R1)/2, 13.2), 2.3, 90, mat('fin_txt', '#ffffff', 0.4)); tt.rotation_euler = (math.radians(90), 0, math.radians(-90))
    for i, x in enumerate((-90, -40, 40, 90)):   # festival bunting on its own poles along the outer edge of the home straight
        _place([f'{SF}/colorful_festival_bunting_banner_f8f0f6.glb'], (x, -68.2, 0), 0, l=22, name=f'fbunt{i}')
    _place([_find('podium')], (20, -28, 0), 0, h=4, name='podium')
    tbl = _place([f'{PH}/wooden_table_02'], (-30, -28, 0), 0, size=(8, 3, 2.75), name='water_t')
    for k in range(6): _place([_find('water bottle')], (-33+k*1.2, -28, 2.8), 0, h=1.1, name=f'bt{k}')
    _place([f'{SF}/traffic_cones_e03b1d.glb'], (FINISH_X+14, -36, 0), 0, h=2.2, name='cone1')
    _place([f'{SF}/traffic_cones_e03b1d.glb'], (FINISH_X+20, -36, 0), 0, h=2.2, name='cone2')
    _place([f'{SF}/megaphone_737126.glb'], (-28.5, -27.6, 2.8), 30, l=1.6, name='mega')

def practice_props(opts):
    """training props on a normal school day: cones, hurdles stacked, a bag of batons, the coach's bench"""
    for k in range(5): _place([f'{SF}/traffic_cones_e03b1d.glb'], (-50+k*8, -32, 0), 0, h=2.2, name=f'pc{k}')
    for k in range(3): _place([_find('hurdle')], (70+k*4, -30, 0), 90, l=4.5, name=f'hd{k}')
    _place([_find('sports bag'), _find('duffel'), _find('backpack')], (13, -30.5, 2.1), 20, l=2.4, name='bag')

def lights(look):
    """sun + sky fill. pov_sun = clear midday (high, warm-white), pov_dawn = low golden, pov_warm = late golden afternoon"""
    cfg = {'pov_sun': (4.6, (1.0, 0.95, 0.86), 48, -35), 'pov_dawn': (3.6, (1.0, 0.74, 0.48), 14, 70), 'pov_warm': (3.9, (1.0, 0.8, 0.56), 20, -55)}
    e, col, elev, az = cfg.get(look, cfg['pov_sun'])
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(90-elev), 0, math.radians(az))); s = bpy.context.object
    s.data.energy = e; s.data.color = col; s.data.angle = math.radians(1.2); s.name = 'sun'

def school_track(look='pov_sun', opts=None):
    opts = opts or {}; STATE.clear(); STATE['look'] = look; H.PROPS.clear()
    lawn = _mat_tex('outer_grass', _tex('grass', 'leafy_grass'), 0.05, '#74b44a', 0.92)
    W.plane((900, 900), (0, 0, -0.04), lawn, 'ground')
    # concrete apron between the track and the grandstand
    o = _cube((300, 6.5, 0.1), (0, -69, 0.0), _mat_tex('apron', _tex('concrete_floor_02'), 0.08, '#e0dcd2', 0.8)); o['world'] = 1
    track_surface(); infield(); grandstand(opts); school(); scoreboard(opts)
    if opts.get('sportsday', STATE.get('sportsday')): sportsday(opts)
    else: practice_props(opts)
    lights(look)

def frame(t, sh):
    pass

# ---------------- props (hand props are parented by bt_perform.hand_prop) ----------------
def _m2(name, col, rough=0.4, metal=0.0, em=None, e=0.0):
    m = mat(name, col, rough)
    b = m.node_tree.nodes.get('Principled BSDF')
    if b and metal: b.inputs['Metallic'].default_value = metal
    if b and em: b.inputs['Emission Color'].default_value = (*hexc(em), 1); b.inputs['Emission Strength'].default_value = e
    return m

def baton_obj(k=1.0, name='baton'):
    """relay baton: downloaded model when the pack has one, else an aluminium tube (red with gold bands), ~0.95 units long, vertical"""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.11*k, depth=0.95*k, vertices=20, location=(0, 0, 0)); c = bpy.context.object
    c.data.materials.append(_m2('baton_red', '#e8302a', 0.25, 0.6)); c.parent = root
    for dz in (-0.4, 0.4):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.115*k, depth=0.08*k, vertices=20, location=(0, 0, dz*k)); b = bpy.context.object
        b.data.materials.append(_m2('baton_gold', '#f2c23a', 0.2, 0.9)); b.parent = root
    return root

def medal_obj(k=1.0, name='medal'):
    """gold medal on a blue ribbon, the disc faces -Y (toward the camera when held up)"""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    mm = _place([f'{SF}/world_athletics_champs_participant_medal_e8a5a5.glb'], (0, 0, -0.55*k), 0, h=0.75*k, name=name+'_m')
    if mm: mm.parent = root; return root
    bpy.ops.mesh.primitive_cylinder_add(radius=0.34*k, depth=0.06*k, vertices=36, location=(0, 0, -0.3*k), rotation=(math.radians(90), 0, 0)); d = bpy.context.object
    d.data.materials.append(_m2('medal_gold', '#f2c23a', 0.18, 1.0, '#ffcc55', 0.4)); d.parent = root
    bpy.ops.mesh.primitive_cylinder_add(radius=0.24*k, depth=0.08*k, vertices=36, location=(0, -0.01*k, -0.3*k), rotation=(math.radians(90), 0, 0)); d2 = bpy.context.object
    d2.data.materials.append(_m2('medal_gold2', '#e0a82a', 0.3, 1.0)); d2.parent = root
    for sx in (-1, 1):
        o = _cube((0.12*k, 0.03*k, 0.5*k), (sx*0.1*k, 0, 0.0), _m2('ribbon', '#1f5fc8', 0.6)); o.rotation_euler = (0, math.radians(sx*-18), 0); o.parent = root
    return root

def clipboard_obj(k=1.0, name='clipboard'):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    o = _cube((0.7*k, 0.05*k, 0.95*k), (0, 0, 0), _m2('clip_board', '#8a5f3a', 0.6)); o.parent = root
    o = _cube((0.6*k, 0.02*k, 0.8*k), (0, -0.035*k, -0.03*k), _m2('clip_paper', '#f6f4ee', 0.8)); o.parent = root
    o = _cube((0.3*k, 0.06*k, 0.1*k), (0, -0.04*k, 0.44*k), _m2('clip_metal', '#c8ccd2', 0.2, 0.9)); o.parent = root
    return root

def banner_obj(img, w, h, name='banner'):
    """cloth banner on two poles (image printed on it, both sides), centred on the object origin"""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    cl = H.picture(name+'_cloth', img, (0, 0, 0), w, h, 0)
    if cl: cl.name = name+'_cloth'; cl.parent = root
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=h+2.2, vertices=12, location=(sx*(w/2+0.05), 0.02, -0.9)); p = bpy.context.object
        p.data.materials.append(_m2('banner_pole', '#d8b07a', 0.6)); p.parent = root
    return root

def world_props(sh):
    """shot-level props for the track + summer street: 'banners' [[x,y,z,w,h,rz,img]], 'batons' [[x,y,rz]] lying on the track,
    'medalBox' [x,y,z,rz,open] (grandpa's box), returns animated things for frame()"""
    STATE.pop('lid', None)
    for i, b in enumerate(sh.get('banners', [])):
        ob = banner_obj(b[6], b[3], b[4], f'wbanner{i}'); ob.location = (b[0], b[1], b[2]); ob.rotation_euler = (0, 0, math.radians(b[5]))
    for i, b in enumerate(sh.get('batons', [])):
        ob = baton_obj(1.0, f'wbaton{i}'); ob.location = (b[0], b[1], 0.12); ob.rotation_euler = (0, math.radians(90), math.radians(b[2] if len(b) > 2 else 0))
    mb = sh.get('medalBox')
    if mb:
        x, y, z, rz, opened = mb[0], mb[1], mb[2], mb[3], (mb[4] if len(mb) > 4 else 0)
        root = bpy.data.objects.new('mbox', None); bpy.context.scene.collection.objects.link(root); root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(rz))
        m = _place([_find('wooden jewelry box'), _find('jewelry box')], (0, 0, 0), 0, size=(1.4, 0.95, 0.6), name='mbox_m')
        if mb[2] > 1.0:   # a little side table under the box
            tb = _place([f'{PH}/wooden_table_02'], (x, y, 0), rz, size=(4.6, 3.0, mb[2]), name='mbox_table')
            if not tb: o = _cube((4.6, 3.0, 0.25), (x, y, mb[2]-0.12), wood); o['world'] = 1
        wood = _m2('mbox_wood', '#7a4a2a', 0.55); vel = _m2('mbox_velvet', '#7a1424', 0.9)
        if m: m.parent = root
        else:
            o = _cube((1.4, 0.95, 0.5), (0, 0, 0.25), wood); o.parent = root
            o = _cube((1.25, 0.8, 0.05), (0, 0, 0.49), vel); o.parent = root
        lid = _cube((1.44, 0.99, 0.12), (0, 0.475, 0.06), wood)
        piv = bpy.data.objects.new('mbox_lid', None); bpy.context.scene.collection.objects.link(piv); piv.parent = root; piv.location = (0, 0.475, 0.52)
        lid.parent = piv; lid.location = (0, -0.475, 0.06)
        md = medal_obj(0.8, 'mbox_medal'); md.parent = root; md.location = (0, 0, 0.62); md.rotation_euler = (math.radians(-80), 0, 0)
        STATE['lid'] = (piv, opened)

def frame(t, sh):
    """animated bits: baton drop (bounce + roll), tipping trash bins, box lid, scoreboard flash"""
    bd = sh.get('batonDrop')   # [t0, [x,y,z] from, [x,y] land, rz]
    if bd:
        ob = bpy.data.objects.get('dropbaton')
        if ob is None: ob = baton_obj(1.0, 'dropbaton')
        t0, a, b = bd[0], Vector(bd[1]), Vector((bd[2][0], bd[2][1], 0.12)); u = t-t0
        if u < 0: ob.scale = (0.001,)*3
        else:
            ob.scale = (1, 1, 1); fall = 0.42
            if u < fall: k = u/fall; q = a.lerp(b, k); q.z = a.z+(b.z-a.z)*k*k; ob.location = q; ob.rotation_euler = (0, math.radians(90*k), math.radians(bd[3] if len(bd) > 3 else 0)+k*2)
            else:
                v = u-fall; hop = abs(math.sin(v*9))*0.9*math.exp(-v*4.5); roll = (1-math.exp(-v*2.5))*1.6
                d = (b-a); d.z = 0; d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))
                ob.location = b+d*roll+Vector((0, 0, hop)); ob.rotation_euler = (0, math.radians(90), math.radians(bd[3] if len(bd) > 3 else 0)+2+v*3*math.exp(-v))
    for o in bpy.data.objects:
        if o.get('bin') and o.get('fallT', -1) >= 0:
            if '_r0' not in o: o['_r0'] = o.rotation_euler.x; o['_z0'] = o.location.z
            k = max(0.0, min(1.0, (t-o['fallT'])/0.45)); k = k*k
            o.rotation_euler.x = o['_r0']+math.radians(-88*k); o.location.z = o['_z0']+0.0
    if 'lid' in STATE and bpy.data.objects.get('mbox_lid'):
        piv, opened = bpy.data.objects['mbox_lid'], STATE['lid'][1]
        k = 1.0 if opened is True else max(0, min(1, (t-opened)/0.8)) if isinstance(opened, (int, float)) and opened > 0 else (1.0 if opened else 0.0)
        k = k*k*(3-2*k); piv.rotation_euler.x = math.radians(-105*k)
    fl = sh.get('boardFlash')   # [t, img]: the scoreboard result appears (with a white flash)
    if fl:
        a = bpy.data.objects.get('sb_screen'); b = bpy.data.objects.get('sb_screen2')
        if b is None and a is not None:
            b = _led(H.picture('sb_screen2', fl[1], tuple(a.location), 23.5, 11.0, 0), 'sb_screen2')
            if b: b.location.y -= 0.05
        if b: b.hide_render = t < fl[0]
