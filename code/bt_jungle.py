# bt_jungle.py - bright jungle for Long #2 'The Jungle Behind Our Town' (Dec 17 2026). Set "jungle".
# Looks: "jungle_day" (bright warm sun, saturated greens) | "jungle_storm" (grey-blue overcast, still readable) | "jungle_dawn" (golden).
# Layout (units, 1 m ~ 3.4), the whole trail runs along +Y:
#   TOWN EDGE  y < -20: lawn + white fence along y -20 (gate gap x -5..5); the FIRST TREE (blue ribbon) at (7, 4).
#   TRAIL      dirt path x -4..4 from y -20 to y 236; blue-ribbon trees at x -8 on y 34/64/94, FORK at y 120:
#              blue path keeps straight on; the RED path bends right to the trap glade (26, 160) (net trap NET_XY).
#   RIVER      water y 240..270 across x -160..160; flat stepping stones on x 0 (y 244..266), round stones beside them;
#              the BIG TREE stands on the far bank at (24, 280) and falls toward -Y across the river (opts treeFall/treeDown).
#   RAVINE     pit x -22..22, y 352..388, floor z -26 (RAV); Grandpa's rock (-7, 378), net + baby (5, 379); rope tree (9, 349).
#              The trail from the river to the ravine edge: x 0, y 276..350.
# Shot opts: ribbons (default on), netUp [t] (trap snaps up at t; -1 = already up), netTorn, flood (river high + brown),
#   treeFall [t0, dur], treeDown, ravineWater [t0, t1, z0, z1], rope (rope down the ravine wall), rain, babyNet (net in the ravine).
# Cameras: anywhere -200 < y < 520, |x| < 150; never inside the ravine walls (bt_check knows it).
import bpy, math, random, os, glob
from mathutils import Vector
import bt_world as W
from bt_lib import mat, hexc, _cube

FENCE_Y = -20.0; FIRST_TREE = (7.0, 4.0); FORK_Y = 120.0; NET_XY = (26.0, 160.0)
RIVER = (240.0, 270.0); STONES_X = 0.0; BIG_TREE = (24.0, 280.0)
RAV = dict(x0=-22.0, x1=22.0, y0=352.0, y1=388.0, z=-26.0)
ROCK_G = (-7.0, 378.0); BABY = (5.0, 379.0); ROPE_TREE = (9.0, 349.0)
STATE = {}
SF = f'{W.AS}/4k/models/sf'; PH = f'{W.AS}/4k/models/ph'

def _find(*keys):
    for k in keys:
        ws = k.lower().split()
        for d in (SF, PH):
            for f in sorted(glob.glob(f'{d}/*')):
                n = os.path.basename(f).lower()
                if all(w in n for w in ws): return f
    return None

def _m(name, col, rough=0.6, em=None, e=0.0, metal=0.0):
    m = mat(name, col, rough); b = m.node_tree.nodes.get('Principled BSDF')
    if b and em: b.inputs['Emission Color'].default_value = (*hexc(em), 1); b.inputs['Emission Strength'].default_value = e
    if b and metal: b.inputs['Metallic'].default_value = metal
    return m

def _tex(name, tex, scale, tint, rough=0.9):
    try: return W.pbr(name, tex, scale, tint, rough)
    except Exception: return mat(name, tint, rough)

def _w(o): o['world'] = 1; return o

# ---------------- vegetation ----------------
TREES = ['@glb/lite/island_tree_01.glb', '@glb/lite/island_tree_02.glb', '@glb/lite/mango_tree.glb', '@glb/lite/tree_small_02.glb']   # @ = repo path (decimated: full PH trees used 6+ GB)
PLANTS = ['fern_02', 'nettle_plant', 'wild_rooibos_bush']   # full PH plants (decimated ones lost their leaf alpha: black spikes)
def _pool(keys):
    out = []
    for k in keys:
        f = _repo(k[1:]) if k.startswith('@') else _find(k)
        if f and f not in out: out.append(f)
    return out or [f'{W.AS}/glb/lite/pine_sapling_medium.glb']

def _clear(x, y):
    """True where nothing may grow: the paths, the river, the ravine, the town side"""
    if y < FENCE_Y+6: return False
    if abs(x) < 15 and -24 < y < 360: return False                                  # main trail + camera lanes on both sides
    if FORK_Y-4 < y < NET_XY[1]+14 and abs(x-(0+(y-FORK_Y)*0.62)) < 10: return False  # red path
    if math.hypot(x-NET_XY[0], y-NET_XY[1]) < 16: return False                       # trap glade
    if RIVER[0]-14 < y < RIVER[1]+12: return False                                    # river + banks
    if RAV['x0']-12 < x < RAV['x1']+12 and RAV['y0']-12 < y < RAV['y1']+12: return False
    return True

def _plant(path, xy, rz, h, name, lite, k):
    if not lite: W.place(path, (xy[0], xy[1], 0), rz, height=h, name=name, snow=False); return
    leaf = _m(f'jg_bush{k % 3}', ['#4a9a32', '#3a8a2a', '#5aaa3a'][k % 3], 0.8)   # animatic: leaf alpha is lost in WORKBENCH (black spikes) -> green blobs
    bpy.ops.mesh.primitive_ico_sphere_add(radius=h*0.45, subdivisions=1, location=(xy[0], xy[1], h*0.3)); o = _w(bpy.context.object); o.data.materials.append(leaf); o.scale.z = 0.7

def leaf_alpha():
    """the 4K pack stores PH leaf textures as JPG (alpha lost -> black cards round every leaf): cut the black back out"""
    for m in bpy.data.materials:
        n = m.name.lower()
        if not m.use_nodes or not any(w in n for w in ('fern', 'nettle', 'rooibos', 'leaf', 'leaves', 'plant', 'bush')): continue
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); tx = next((x for x in nt.nodes if x.type == 'TEX_IMAGE' and x.image and 'diff' in x.image.name.lower()), None)
        if not b or not tx or b.inputs['Alpha'].is_linked: continue
        bw = nt.nodes.new('ShaderNodeRGBToBW'); gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.035
        nt.links.new(tx.outputs['Color'], bw.inputs['Color']); nt.links.new(bw.outputs['Val'], gt.inputs[0]); nt.links.new(gt.outputs['Value'], b.inputs['Alpha'])
        try: m.blend_method = 'HASHED'
        except Exception: pass

def _repo(rel):
    for root in (W.AS, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')):
        if os.path.exists(f'{root}/{rel}'): return f'{root}/{rel}'
    return None

def _simple_tree(xy, h, k):
    bark = _m('jg_bark_s', '#6a4a30', 0.9); leaf = _m(f'jg_leaf_s{k % 3}', ['#3f8f2a', '#4aa032', '#357a26'][k % 3], 0.8)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.2, depth=h, vertices=8, location=(xy[0], xy[1], h/2)); _w(bpy.context.object).data.materials.append(bark)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=h*0.2, subdivisions=1, location=(xy[0], xy[1], h)); c = _w(bpy.context.object); c.data.materials.append(leaf); c.scale.z = 0.6

def vegetation(seed=21):
    rnd = random.Random(seed); trees = _pool(TREES); plants = _pool(PLANTS); n = 0
    lite = os.environ.get('BT_ENGINE') == 'WORKBENCH'   # animatic on free CPU runners: a lighter jungle (millions of leaf polys made 1 min/frame)
    NT, NP, NE = (90, 140, 40) if lite else (110, 420, 70)   # Dec 17: 260 real trees = dark canopy + 50 s/frame on CPU
    for k in range(NT):   # canopy trees, dense near the path so every shot has leaves around the kids
        x = rnd.choice([-1, 1])*(26+abs(rnd.gauss(0, 34))); y = rnd.uniform(-10, 470)   # trees stand back: sunlight reaches the path
        if abs(x) > 150 or not _clear(x, y): continue
        hh = rnd.uniform(34, 62)
        if lite: _simple_tree((x, y), hh, k)   # animatic: coded stand-in trees (real leafy trees = 40 s/frame on CPU WORKBENCH)
        else: W.place(trees[k % len(trees)], (x, y, 0), rnd.uniform(0, 360), height=hh*0.8, name=f'jtree{k}', snow=False)
        n += 1
    for k in range(NP):   # undergrowth: ferns, banana leaves, bushes
        x = rnd.uniform(-120, 120); y = rnd.uniform(-14, 470)
        if not _clear(x, y): continue
        _plant(plants[k % len(plants)], (x, y), rnd.uniform(0, 360), rnd.uniform(3.5, 8), f'jplant{k}', lite, k)
    for k in range(NE):    # path-side plants hug the trail edge (|x| 5.5..8) so the path reads as cut through
        y = rnd.uniform(-12, 350); x = rnd.choice([-1, 1])*rnd.uniform(15.5, 18.0)
        if RIVER[0]-12 < y < RIVER[1]+10 or (y > FORK_Y-4 and x > 0 and y < NET_XY[1]): continue
        _plant(plants[k % len(plants)], (x, y), rnd.uniform(0, 360), rnd.uniform(2.5, 4.5), f'jedge{k}', lite, k)
    leaf_alpha()
    rocks = _repo('glb/lite/rock_moss_set_01.glb') or _find('rock_moss_set_01', 'mossy rock')
    if rocks:
        for k in range(26):
            x = rnd.uniform(-90, 90); y = rnd.uniform(0, 460)
            if _clear(x, y): W.place(rocks, (x, y, 0), rnd.uniform(0, 360), height=rnd.uniform(2, 5), name=f'jrock{k}', snow=False)
    # hanging vines: thin green curves from the canopy over the path
    vine = _m('vine', '#3f7a2a', 0.7)
    for k in range(0):   # Dec 17: the coded vines read as green sticks hanging from the sky - off
        y = rnd.uniform(0, 340); x = rnd.choice([-1, 1])*rnd.uniform(4, 11); L = rnd.uniform(8, 18)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=L, vertices=6, location=(x, y, 34-L/2)); o = _w(bpy.context.object); o.data.materials.append(vine)
        o.rotation_euler = (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 0)
    print('jungle trees', n)

# ---------------- ground, path, river, ravine ----------------
def ground():
    soil = _tex('jg_ground', 'forrest_ground_01', 0.05, '#7a9a4a', 0.95)
    mud = _tex('jg_path', 'brown_mud_leaves_01', 0.08, '#9a7a52', 0.95)
    lawn = _tex('jg_lawn', 'leafy_grass', 0.05, '#6aaa44', 0.92)
    # ground in pieces around the ravine hole
    r = RAV
    W.plane((340, r['y0']-FENCE_Y), (0, (r['y0']+FENCE_Y)/2, 0), soil, 'jg_g1')
    W.plane((340, 540-r['y1']), (0, (540+r['y1'])/2, 0), soil, 'jg_g2')
    W.plane((170-r['x1'], r['y1']-r['y0']), ((170+r['x1'])/2, (r['y0']+r['y1'])/2, 0), soil, 'jg_g3')
    W.plane((170+r['x0'], r['y1']-r['y0']), ((-170+r['x0'])/2, (r['y0']+r['y1'])/2, 0), soil, 'jg_g4')
    W.plane((400, 200), (0, FENCE_Y-100, 0.01), lawn, 'jg_lawn')
    # dirt paths
    W.plane((8, RIVER[0]-FENCE_Y), (0, (RIVER[0]+FENCE_Y)/2, 0.03), mud, 'jg_path1')
    W.plane((8, r['y0']-RIVER[1]), (0, (r['y0']+RIVER[1])/2, 0.03), mud, 'jg_path2')
    dx, dy = NET_XY[0], NET_XY[1]-FORK_Y; L = math.hypot(dx, dy)
    o = W.plane((7, L), (dx/2, FORK_Y+dy/2, 0.035), mud, 'jg_redpath');
    if o: o.rotation_euler.z = -math.atan2(dx, dy)
    bpy.ops.mesh.primitive_circle_add(radius=12, vertices=32, fill_type='NGON', location=(NET_XY[0], NET_XY[1], 0.036)); g = _w(bpy.context.object); g.data.materials.append(mud)

def fence():
    f = _find('fence_pack')
    for x in range(-150, 151, 34):
        if -6 < x < 6: continue
        if f: W.place(f, (x+(17 if x < 0 else -17)*0, FENCE_Y, 0), 0, length=34, name=f'jfence{x}', snow=False)
        else: _w(_cube((34, 0.6, 4), (x, FENCE_Y, 2), _m('fencew', '#f4f2ea', 0.6)))
    h = _find('american_house_798ffa', 'suburban_house')
    if h: W.place(h, (-46, FENCE_Y-70, 0), 0, height=30, name='jhouse', snow=False)
    if h: W.place(h, (40, FENCE_Y-78, 0), 0, height=28, name='jhouse2', snow=False)

def river(flood=False):
    y0, y1 = RIVER
    if flood: y0, y1 = y0-8, y1+8
    wm = _m('river_flood' if flood else 'river', '#7a5a34' if flood else '#2f8f9a', 0.08)
    bs = wm.node_tree.nodes['Principled BSDF']
    if 'Transmission Weight' in bs.inputs and not flood: bs.inputs['Transmission Weight'].default_value = 0.35
    o = W.plane((340, y1-y0), (0, (y0+y1)/2, 3.4 if flood else 0.55), wm, 'river')
    # banks: darker mud strips
    bank = _tex('jg_bank', 'brown_mud_dry', 0.08, '#6a5034', 0.95)
    for yy in (RIVER[0]-4, RIVER[1]+4): W.plane((340, 8), (0, yy, 0.04), bank, 'bank')
    if not flood:
        st = _tex('jg_stone', 'rocky_terrain_02', 0.3, '#8a8a80', 0.9); rs = _m('round_stone', '#6a7a70', 0.15)
        for k, y in enumerate(range(int(RIVER[0])+4, int(RIVER[1]), 4)):
            bpy.ops.mesh.primitive_cylinder_add(radius=1.7, depth=1.2, vertices=14, location=(STONES_X+(0.6 if k % 2 else -0.6), y, 0.6)); s = _w(bpy.context.object); s.data.materials.append(st); s.name = f'flatstone{k}'
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1.3, segments=12, ring_count=8, location=(STONES_X+4.2*(1 if k % 2 else -1), y+1.5, 0.7)); s = _w(bpy.context.object); s.data.materials.append(rs); s.scale.z = 0.8; s.name = f'roundstone{k}'
        foam = _m('foam', '#e8f4f4', 0.4, '#ffffff', 0.15)
        for k in range(40):
            rnd = random.Random(k); bpy.ops.mesh.primitive_plane_add(size=1, location=(rnd.uniform(-60, 60), rnd.uniform(RIVER[0]+2, RIVER[1]-2), 0.58)); f = _w(bpy.context.object)
            f.scale = (rnd.uniform(2, 6), 0.25, 1); f.data.materials.append(foam); f.name = f'foam{k}'

def big_tree(fall=None, down=False):
    """the far-bank tree that the gorilla pushes over: a pivot empty at its base (falls toward -Y across the river)"""
    piv = bpy.data.objects.new('bigtree_pivot', None); bpy.context.scene.collection.objects.link(piv); piv.location = (BIG_TREE[0], BIG_TREE[1], 2.4)   # lying trunk rests ON the bank/water (top z 4.8)
    bark = _tex('jg_bark', 'bark_brown_02', 0.2, '#6a4a30', 0.9) if os.path.isdir(f'{W.TX}/bark_brown_02') else _m('jg_bark', '#6a4a30', 0.9)
    bpy.ops.mesh.primitive_cylinder_add(radius=2.4, depth=58, vertices=16, location=(0, 0, 26.6)); t = _w(bpy.context.object); t.data.materials.append(bark); t.parent = piv; t.name = 'bigtree_trunk'
    leaf = _m('jg_crown', '#3f8f2a', 0.8)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 58, 10), (5, 3, 54, 7), (-5, -2, 55, 7), (2, -5, 60, 6))):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=2, location=(dx, dy, dz)); c = _w(bpy.context.object); c.data.materials.append(leaf); c.parent = piv; c.scale.z = 0.7
    for k, a in enumerate((0, 120, 240)):   # root flares
        bpy.ops.mesh.primitive_cone_add(radius1=1.6, depth=5, location=(math.cos(math.radians(a))*2.2, math.sin(math.radians(a))*2.2, 1.6)); r = _w(bpy.context.object); r.data.materials.append(bark); r.parent = piv; r.rotation_euler = (0, math.radians(60), math.radians(a)); r.name = f'root{k}'
    STATE['tree'] = (piv, fall, down)
    if down: piv.rotation_euler.x = math.radians(88)   # +X rotation tips the top toward -Y = across the river

def ravine(water=None, rope=False, baby_net=True):
    r = RAV; cliff = _tex('jg_cliff', 'cliff_side', 0.06, '#8a7a62', 0.95)
    D = -r['z']; W_ = r['x1']-r['x0']; Hh = r['y1']-r['y0']
    for (sz, loc) in (((W_+2, 2, D), (0, r['y0']-1, -D/2)), ((W_+2, 2, D), (0, r['y1']+1, -D/2)), ((2, Hh, D), (r['x0']-1, (r['y0']+r['y1'])/2, -D/2)), ((2, Hh, D), (r['x1']+1, (r['y0']+r['y1'])/2, -D/2))):
        _w(_cube(sz, loc, cliff))
    W.plane((W_, Hh), (0, (r['y0']+r['y1'])/2, r['z']), _tex('jg_rfloor', 'rocky_trail', 0.1, '#8a7a5a', 0.95), 'rav_floor')
    rk = _repo('glb/lite/rock_moss_set_02.glb') or _find('rock_moss_set_02', 'rock_moss_set_01', 'mossy rock')
    if rk:
        W.place(rk, (ROCK_G[0], ROCK_G[1], r['z']), 30, height=3.2, name='grock', snow=False)
        for k, (x, y) in enumerate(((-16, 360), (15, 384), (-14, 386), (17, 358))): W.place(rk, (x, y, r['z']), k*70, height=4+k, name=f'rrock{k}', snow=False)
    else: _w(_cube((4, 3, 3), (ROCK_G[0], ROCK_G[1], r['z']+1.5), _m('grock', '#7a7a70', 0.9)))
    pl = _pool(PLANTS)
    for k, (x, y) in enumerate(((-18, 356), (18, 362), (-10, 386), (12, 355), (0, 386))): W.place(pl[k % len(pl)], (x, y, r['z']), k*50, height=5, name=f'rplant{k}', snow=False)
    if baby_net: net_obj((BABY[0], BABY[1], r['z']), 'rav_net', torn=False, s=1.0)
    if rope:
        rp = _m('rope', '#c8a868', 0.9)
        x, y = ROPE_TREE; pts = [(x, y, 7), (x-1.5, r['y0']+0.8, 0.4), (x-2.2, r['y0']+1.6, r['z']*0.5), (x-2.6, r['y0']+2.2, r['z']+0.2)]
        cu = bpy.data.curves.new('ropecurve', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.18; sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
        o = bpy.data.objects.new('rope', cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(rp); _w(o)
    if water:
        wm = _m('rav_water', '#7a5a34', 0.08); o = W.plane((W_, Hh), (0, (r['y0']+r['y1'])/2, water[2]), wm, 'rav_water'); o.name = 'rav_water'
        STATE['ravwater'] = water

def net_obj(loc, name='net', torn=False, s=1.0, up=False):
    """hunter's net: a dome of rope mesh (wireframe) with a red ribbon on its rope"""
    nm = _m('net', '#b89a6a', 0.9)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=2.6*s, segments=14, ring_count=8, location=(loc[0], loc[1], loc[2]+(1.3*s if not up else 0)))
    o = _w(bpy.context.object); o.name = name; o.data.materials.append(nm); o.scale.z = 0.55 if not up else 0.9
    wf = o.modifiers.new('wire', 'WIREFRAME'); wf.thickness = 0.08*s
    if torn:   # a big ripped hole: delete a wedge of faces
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data)
        kill = [f for f in bm.faces if f.calc_center_median().x > 0.6*s and f.calc_center_median().z > -0.5]
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
    return o

def ribbon(loc, col, name='ribbon', trunk_r=1.4):
    """a cloth ribbon knotted round a trunk at loc (x,y,z) with two tails that flutter (frame hook)"""
    m = _m(f'rib_{col}', col, 0.6, col, 0.25)
    bpy.ops.mesh.primitive_torus_add(major_radius=trunk_r+0.08, minor_radius=0.16, location=loc); t = _w(bpy.context.object); t.data.materials.append(m); t.name = name; t.scale.z = 2.2
    tails = []
    for k, ang in enumerate((-12, 14)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(loc[0]-trunk_r-0.3, loc[1], loc[2]-1.4)); p = _w(bpy.context.object); p.data.materials.append(m)
        p.scale = (0.35, 1, 1.6); p.rotation_euler = (math.radians(90), math.radians(ang), math.radians(90)); p.name = f'{name}_tail{k}'; tails.append(p)
    STATE.setdefault('tails', []).extend(tails)

def ribbon_tree(xy, col, h=48, name='rtree'):
    """a tree right at the path with a ribbon at eye level (coded trunk so the ribbon always sits on it)"""
    bark = _m('jg_bark2', '#6a4a30', 0.9)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.4, depth=h, vertices=14, location=(xy[0], xy[1], h/2)); _w(bpy.context.object).data.materials.append(bark)
    leaf = _m('jg_crown2', '#4a9a32', 0.8)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, h, 9), (4, 2, h-4, 6), (-4, -2, h-3, 6))):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=2, location=(xy[0]+dx, xy[1]+dy, dz)); c = _w(bpy.context.object); c.data.materials.append(leaf); c.scale.z = 0.7
    ribbon((xy[0], xy[1], 7.2), col, name=f'{name}_rib')

def ribbons():
    ribbon_tree(FIRST_TREE, '#2f7bff', 56, 'first')
    for y in (34, 64, 94): ribbon_tree((-8.0, y), '#2f7bff', 50, f'blue{y}')
    ribbon_tree((-8.5, FORK_Y+6), '#2f7bff', 50, 'forkblue')
    ribbon_tree((9.0, FORK_Y+6), '#e83030', 50, 'forkred')
    ribbon_tree((NET_XY[0]+8, NET_XY[1]-3), '#e83030', 46, 'netred')
    for y in (190, 222, 300, 330): ribbon_tree((-8.0, y), '#2f7bff', 50, f'blue{y}')

def rain_streaks(n=220):
    m = _m('rain', '#cfe0ee', 0.2, '#dfefff', 0.6)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=1.4, vertices=4); b = bpy.context.object; me = b.data; me.materials.append(m); bpy.data.objects.remove(b)
    STATE['rain'] = [bpy.data.objects.new(f'rain_{i:03d}', me) for i in range(n)]
    for o in STATE['rain']: bpy.context.scene.collection.objects.link(o)

def decal(d, k=0):
    """flat image on the ground [x, y, img, w, h, rz, z]: handprints, boot prints in the mud (PNG with alpha)"""
    x, y, img, w, h = d[:5]; rz = d[5] if len(d) > 5 else 0; z = d[6] if len(d) > 6 else 0.06
    import bt_home; p = bt_home.rel(img)
    if not os.path.exists(p): print('MISSING decal', p); return
    m = bpy.data.materials.new(f'decal{k}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(p)
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color']); nt.links.new(tx.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 0.9
    try: m.blend_method = 'HASHED'
    except Exception: pass
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)); o = _w(bpy.context.object); o.scale = (w, h, 1); o.rotation_euler.z = math.radians(rz); o.data.materials.append(m); o.name = f'decal{k}'

def lights(look):
    cfg = {'jungle_day': (5.2, (1.0, 0.93, 0.78), 55, -30), 'jungle_dawn': (4.4, (1.0, 0.74, 0.48), 16, 60), 'jungle_storm': (1.6, (0.78, 0.86, 1.0), 50, -30)}
    e, col, elev, az = cfg.get(look, cfg['jungle_day'])
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(90-elev), 0, math.radians(az))); s = bpy.context.object
    s.data.energy = e; s.data.color = col; s.data.angle = math.radians(2.5); s.name = 'sun'
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(20), 0, math.radians(az+180))); f = bpy.context.object
    f.data.energy = 1.6 if look != 'jungle_storm' else 1.1; f.data.color = (0.75, 0.95, 0.7); f.data.angle = math.radians(30); f.name = 'fill'   # green bounce from the leaves
    try: f.data.cycles.cast_shadow = False
    except Exception: pass

def jungle(look='jungle_day', opts=None):
    opts = opts or {}; STATE.clear(); STATE['opts'] = opts
    ground(); fence()
    if not os.environ.get('BT_NOVEG'): vegetation()
    if opts.get('ribbons', True): ribbons()
    river(bool(opts.get('flood')))
    big_tree(opts.get('treeFall'), bool(opts.get('treeDown')))
    ravine(opts.get('ravineWater'), bool(opts.get('rope')), opts.get('babyNet', True))
    nu = opts.get('netUp'); nu = nu[0] if isinstance(nu, list) else nu
    if nu is not None or opts.get('netTorn') or opts.get('netTrap'):
        o = net_obj((NET_XY[0], NET_XY[1], 0), 'trapnet', torn=bool(opts.get('netTorn')), up=nu is not None)
        STATE['net'] = (o, nu)
    for k, d in enumerate(opts.get('decals', [])): decal(d, k)
    if opts.get('rain'): rain_streaks()
    lights(look)

def _clear_cam():
    """v2 final review: leaves, rocks and tree crowns right in front of the lens filled whole shots (green/grey/black frames).
    Hide any set piece whose bounding sphere comes within 3.5 units of the camera, or that sits between the camera and the
    point it looks at within the first 40% of that distance (ground planes, walls and the path stay)."""
    import mathutils
    c = bpy.context.scene.camera
    if not c: return
    if 'clr' not in STATE:
        bpy.context.view_layer.update(); L = []
        for o in bpy.data.objects:
            if o.type not in ('MESH', 'EMPTY') or not o.get('world') and not o.name.startswith(('jtree', 'jplant', 'jedge', 'jrock', 'rrock', 'rplant', 'bigtree', 'root')): continue
            if o.name.startswith(('jg_', 'rav_floor', 'river', 'bank', 'jfence', 'jhouse', 'decal', 'flatstone', 'roundstone', 'foam', 'rope', 'trapnet', 'rav_net', 'grock', 'rain_')): continue
            if o.type == 'EMPTY' and o.instance_type == 'COLLECTION' and o.instance_collection:   # placed glb models (W.place): size from the instanced meshes
                pts = [ob.matrix_world @ mathutils.Vector(v) for ob in o.instance_collection.all_objects if ob.type == 'MESH' for v in ob.bound_box]
                if not pts: continue
            else: pts = [mathutils.Vector(v) for v in o.bound_box]
            lc = sum(pts, mathutils.Vector())/len(pts)
            bb = [o.matrix_world @ v for v in pts]; ctr = o.matrix_world @ lc; r = max((v-ctr).length for v in bb)
            if r > 40: continue
            L.append((o, lc, r))
        STATE['clr'] = L
    M = c.matrix_world; p = M.translation; fwd = (M.to_3x3() @ mathutils.Vector((0, 0, -1))).normalized()
    for o, lc, r in STATE['clr']:
        ctr = o.matrix_world @ lc; d = ctr-p; along = d.dot(fwd); off = (d-fwd*along).length
        hide = d.length-r < 3.5 or (0 < along < 14 and off < r*0.9+0.8)
        if o.name.startswith(('jtree', 'bigtree')) is False and o.name.startswith('jtree') or o.name.startswith('jtree'):   # a trunk in front of the lens (top-down test: trunk base inside a narrow cone, first 20 units)
            f2 = mathutils.Vector((fwd.x, fwd.y)); 
            if f2.length > 0.2:
                f2.normalize(); b = mathutils.Vector((o.location.x-p.x, o.location.y-p.y)); al = b.dot(f2); lat = abs(b.x*f2.y-b.y*f2.x)
                hide = hide or (0 < al < 20 and lat < 3.0+al*0.22)
        if o.hide_render != hide: o.hide_render = hide; o.hide_viewport = hide

def frame(t, sh, cam=None):
    _clear_cam()
    """ribbon tails flutter, trap net snaps up, the big tree falls, the ravine fills, rain falls in front of the camera"""
    for k, p in enumerate(STATE.get('tails', [])):
        p.rotation_euler.y = math.radians((-12 if k % 2 == 0 else 14)+math.sin(t*5.5+k)*10)
    if 'net' in STATE:
        o, nu = STATE['net']
        if nu is not None:
            u = 1.0 if nu < 0 else max(0.0, min(1.0, (t-nu)/0.25)); z = 0.0+u*u*9.0
            o.location.z = z+1.3; sw = math.sin(max(0, t-nu)*6)*math.exp(-max(0, t-nu)*1.2)*0.25 if nu >= 0 else math.sin(t*1.5)*0.05
            o.rotation_euler.x = sw
    if 'tree' in STATE:
        piv, fall, down = STATE['tree']
        if fall:
            u = max(0.0, min(1.0, (t-fall[0])/max(0.1, fall[1]))); u = u**2.2
            bounce = 0.0
            if t > fall[0]+fall[1]: v = t-fall[0]-fall[1]; bounce = math.sin(v*14)*math.exp(-v*5)*3
            piv.rotation_euler.x = math.radians(88*u-bounce)
    if 'ravwater' in STATE:
        t0, t1, z0, z1 = STATE['ravwater']; o = bpy.data.objects.get('rav_water')
        if o: u = max(0.0, min(1.0, (t-t0)/max(0.1, t1-t0))); o.location.z = z0+(z1-z0)*u
    if STATE.get('rain') and bpy.context.scene.camera:
        c = bpy.context.scene.camera; M = c.matrix_world; fwd = (M.to_3x3() @ Vector((0, 0, -1))).normalized()
        rt = (M.to_3x3() @ Vector((1, 0, 0))).normalized(); up = Vector((0, 0, 1)); rnd = random.Random(3)
        for i, o in enumerate(STATE['rain']):
            d = rnd.uniform(3, 30); x = rnd.uniform(-0.8, 0.8)*d; z0 = rnd.uniform(-0.6, 0.6)*d; sp = rnd.uniform(26, 34)
            z = ((z0-t*sp+30) % 60)-30
            o.location = c.location+fwd*d+rt*x+up*z; o.rotation_euler = (0.12, 0, 0)
